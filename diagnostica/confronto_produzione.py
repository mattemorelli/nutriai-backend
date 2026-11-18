"""Misure isolate sulla pipeline originale, senza modificare i suoi sorgenti.

I processi dei gradini e dei solve sono instradati a questo stesso script per
applicare le sole sostituzioni dichiarate nella configurazione della prova.
"""
from time import monotonic
AVVIO = monotonic()
import json
from pathlib import Path
import subprocess
import sys
from threading import Event, Thread

from elastico import blocca_rete
from quadrio_gen import due_fasi_calcio as df, solve_scadenza as sc
from serie_elastica_300 import ambiente
from corse_elastiche import scrivi_atomico

RADICE = Path(__file__).resolve().parents[1]
SCRIPT = str(Path(__file__).resolve())
POPEN = subprocess.Popen


def installa(config, file_config):
    # Nessun parametro di ricerca è cambiato: questa prima prova varia solo
    # i tetti temporali (settimana e singola fase integrale).
    if config['fattore'] in ('tempo', 'hint'):
        df.TOT_S = config['settimana_s']
        df.FASE2_S = config['fase2_s']
        sc.MAX_SOLVE_S = config['fase2_s']
    if config['fattore'] == 'hint':
        fonte = json.loads(Path(config['hint']).read_text())
        vecchia = df._fase1
        def fase1(w, seme, scadenza):
            ottenuto = vecchia(w, seme, scadenza)
            if w.step != 7:
                return ottenuto
            # Il menu del PENULTIMO gradino, non il piano finale già valido.
            hint={var.index: fonte[var.name] for v in w.voci
                  for var in (v.scelta, v.fattore, *v.oli.values())
                  if var.name in fonte}
            sc.registra_tempo((config['log_tempi'],w.step),'hint_penultimo_importato',
                              decisioni=len(hint),seme_tentativo=seme)
            return hint
        df._fase1 = fase1

    def popen(comando, *args, **kw):
        if isinstance(comando, list) and '-m' in comando:
            i = comando.index('-m')
            modulo = comando[i+1]
            modo = {'quadrio_gen.due_fasi_calcio': 'gradino',
                    'quadrio_gen.solve_scadenza': 'solve'}.get(modulo)
            if modo:
                comando = [comando[0], '-B', SCRIPT, modo, str(file_config), *comando[i+2:]]
        return POPEN(comando, *args, **kw)
    subprocess.Popen = popen


def figlio(modo, file_config):
    config = json.loads(file_config.read_text())
    installa(config, file_config)
    if modo == 'solve':
        # Il lavoratore originale legge prima gli identificatori dei log,
        # quindi ripulisce da sé l'ambiente e disabilita la rete.
        sc._AVVIO_PROCESSO = AVVIO
        sc._lavoratore(Path(sys.argv[3]), float(sys.argv[4]))
        return
    blocca_rete()
    if modo == 'gradino':
        df._INIZIO_CLI = AVVIO
        out = df._lavoratore(json.load(sys.stdin))
    else:
        req = json.load(sys.stdin)
        out = df.genera_due_fasi(req, None, inizio=AVVIO,
                               log_tempi=config['log_tempi'])
    print(json.dumps(out, ensure_ascii=False, allow_nan=False), flush=True)


def serie(directory):
    config = json.loads((directory/'serie.json').read_text())
    for prova in config:
        folder = directory/prova['caso']; folder.mkdir()
        while True:
            ac, aperto, carico = ambiente()
            if ac and aperto and carico < 4: break
            Event().wait(3)
        prova['log_tempi'] = str(folder/'tempi.jsonl')
        scrivi_atomico(folder/'configurazione.json', prova)
        scrivi_atomico(folder/'ambiente_prima.json',{'corrente':ac,'coperchio_aperto':aperto,'carico_1m':carico})
        errori = []; fine = Event()
        def verifica_corrente():
            while not fine.wait(1.5):
                cc, aa, _ = ambiente()
                if not cc or not aa:
                    errori.append('Alimentazione o coperchio cambiati durante la prova'); return
        t = Thread(target=verifica_corrente, daemon=True); t.start()
        t0 = monotonic()
        with (folder/'stderr.log').open('w') as err:
            p = POPEN([sys.executable, '-B', SCRIPT, 'generazione', str(folder/'configurazione.json')],
                      stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=err, text=True,
                      start_new_session=True)
            try:
                stdout, _ = p.communicate(json.dumps(prova['richiesta']), timeout=prova['settimana_s']+15)
            finally:
                fine.set(); t.join()
        elapsed = monotonic()-t0
        scrivi_atomico(folder/'parete.json',{'tempo_parete_s':elapsed})
        ac2, aperto2, _ = ambiente()
        scrivi_atomico(folder/'ambiente_dopo.json',{'corrente':ac2,'coperchio_aperto':aperto2,'errori_monitor':errori})
        if p.returncode or errori or not ac2 or not aperto2:
            raise ValueError({'returncode':p.returncode, 'errori':errori, 'corrente_finale':ac2})
        out = json.loads(stdout)
        scrivi_atomico(folder/'risultato.json',out)
        giudice = None
        if out['esito']=='piano':
            g = subprocess.run(['node', str(RADICE/'diagnostica/giudica_gruppi.cjs'), str(folder/'risultato.json')],
                               input=json.dumps(prova['richiesta']), text=True, capture_output=True, check=True)
            giudice = json.loads(g.stdout)
            scrivi_atomico(folder/'giudice.json',giudice)
            inattese=[v for v in giudice['violazioni'] if not (
                prova['fattore'] in ('tempo','hint') and v.get('criterio')=='tempo'
                and 'Generazione oltre 60 s' in v.get('messaggio',v.get('dettaglio','')))]
            if inattese:
                # Non proseguire né alterare il tempo per aggirare il giudice.
                scrivi_atomico(folder/'misura.json',{'tempo_parete_s':elapsed,'giudice':giudice})
                raise ValueError(f'Piano non approvato: {prova["caso"]}: {giudice}')
        r = {'caso':prova['caso'],'fattore':prova['fattore'],'tempo_parete_s':elapsed,
             'tempo_interno_ms':out['tempo_ms'],'esito':out['esito'],'gradino':out.get('gradino'),
             'carico_1m':carico,'corrente_prima':ac,'corrente_dopo':ac2,'giudice':giudice,
             'stato':(out.get('motivo') or {}).get('status'), 'gradini':out['diagnostica']['gradini_paralleli']}
        scrivi_atomico(folder/'misura.json',r)
        with (directory/'risultati.jsonl').open('a') as f: f.write(json.dumps(r,ensure_ascii=False)+'\n')
    scrivi_atomico(directory/'FINE.json',{'prove':len(config)})


if __name__=='__main__':
    modo=sys.argv[1]; file=Path(sys.argv[2]).resolve()
    if modo=='serie':
        try: serie(file)
        except BaseException as e:
            scrivi_atomico(file/'ERRORE.json',{'errore':repr(e)}); raise
    else: figlio(modo,file)
