"""Verifica offline sui piani salvati, oppure sulle richieste bersaglio del Blocco 3b."""
import argparse
from collections import Counter
from datetime import datetime, timedelta
import gzip
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'generatore-py'))

from quadrio_gen import ab, budget_ab, capacita_ab, due_fasi_calcio as df
from quadrio_gen.calendario import da_profilo, da_profilo_banco
from quadrio_gen.catalogo import carica

RISULTATI = ROOT / 'banco/risultati'
FOTO_LANCIO = {
    'file': 'banco/catalogo/2026-12-18-lancio-italia.json',
    # ba69906 ha aggiornato la sola impronta di fabbisogno.js nella fotografia.
    'sha256': '029f6ba91bc5979e824fd16be12038a56900c4f61cad92326a0a4aeae4f68edf',
}
DATA_BERSAGLI = '2026-12-14'
PROFILI_BUDGET = ('P06', 'P07', 'P09', 'P13', 'P20', 'P25', 'P34')
RIEPILOGO_SCELTE = RISULTATI / '2026-12-18-blocco3-pasti-scelti/riassunto-4-scelte.md'


def proteine_banco():
    # Stesso calcolo dell'adattatore Node, senza avviare il generatore.
    codice = """
        const {datiProfilo} = require('./banco/client-memoria');
        const profili = require('./banco/profili.json');
        const target = profili.map(p => [p.id, datiProfilo(p).energy_targets[0].protein_g_min]);
        process.stdout.write(JSON.stringify(Object.fromEntries(target)));
    """
    return json.loads(subprocess.check_output(['node', '-e', codice], cwd=ROOT, text=True))


def leggi(file):
    if file.suffix == '.gz':
        with gzip.open(file, 'rt', encoding='utf-8') as flusso:
            return json.load(flusso)
    return json.loads(file.read_text())


def archivi(radici):
    """Un checkpoint e il risultato finale della stessa cartella sono la stessa corsa."""
    for radice in radici:
        cartelle = {p.parent for nome in ('risultati.json', 'risultati.json.gz', 'checkpoint.json')
                    for p in radice.rglob(nome)}
        for cartella in sorted(cartelle):
            file = next(p for nome in ('risultati.json', 'risultati.json.gz', 'checkpoint.json')
                        if (p := cartella / nome).is_file())
            yield file, leggi(file)


def catalogo(meta):
    file = ROOT / meta['file']
    if hashlib.sha256(file.read_bytes()).hexdigest() == meta['sha256']:
        return carica(file, meta['sha256'])
    # Risultati vecchi: la fotografia aveva un'impronta diversa (cambia solo il blocco «codice»).
    # Si cerca nella storia di git la versione con l'impronta registrata, senza mascherare nulla.
    storia = subprocess.check_output(['git', 'log', '--format=%H', '--', meta['file']], cwd=ROOT, text=True).split()
    for commit in storia:
        grezzo = subprocess.check_output(['git', 'show', f'{commit}:{meta["file"]}'], cwd=ROOT)
        if hashlib.sha256(grezzo).hexdigest() == meta['sha256']:
            with tempfile.TemporaryDirectory() as cartella:
                copia = Path(cartella) / file.name
                copia.write_bytes(grezzo)
                return carica(copia, meta['sha256'])
    raise ValueError(f'Fotografia con impronta {meta["sha256"][:12]} non trovata nella storia di git')


def settimana_archivio(data):
    momento = datetime.fromisoformat(data)
    if momento.tzinfo is not None:
        momento = momento.astimezone(ZoneInfo('Europe/Rome'))
    giorno = momento.date()
    return (giorno - timedelta(days=giorno.weekday())).isoformat()


def profilo_corsa(base, piano, scelta=None):
    profilo = {k: v for k, v in base.items() if k not in ('esito', 'tempi')}
    if piano.get('inizio_settimana'):
        profilo['inizio_settimana'] = piano['inizio_settimana']
    copertura = piano.get('copertura')
    if copertura:
        cal = da_profilo_banco(profilo, scelta=copertura['scelta']).come_dict()
        for riga in copertura['giorni']:
            stati = cal['stati'][str(riga['giorno'])]
            for pasto in stati:
                stati[pasto] = 'a_casa'
            for stato in ('fuori', 'libero', 'non_richiesto', 'da_portare'):
                for pasto in riga.get(stato, []):
                    stati[pasto] = stato
        profilo['calendario'] = cal
    elif scelta is not None:
        profilo['calendario'] = da_profilo_banco(profilo, scelta=scelta).come_dict()
    if 'budget' in piano:
        # Usa il tetto storico esatto riportato dal piano anche se le fasce
        # correnti sono diverse.
        profilo.pop('budget_fascia', None)
        profilo['budget_settimanale_eur'] = piano['budget']['limite_eur']
    return profilo


def richiesta(profilo, seme, proteine, meta):
    return {'profilo': profilo, 'kcal': profilo['kcal'], 'seme': int(seme),
            'protein_g_min': proteine, 'fotografia': str(ROOT / meta['file']),
            'fotografia_sha256': meta['sha256']}


def controllo(req, cat, *, secondi=capacita_ab.TEMPO_PROVA_S):
    inizio = time.monotonic()
    out = df._precontrollo_spuntini(req, cat, ab.ultimo_passo(req), inizio + secondi)
    return {**out, 'tempo_s': round(time.monotonic() - inizio, 3)}


def richieste_da_riepiloghi(profili):
    """Ricostruisce le richieste con esito PASSA dove sono rimasti solo i resoconti."""
    scelte = RIEPILOGO_SCELTE.read_text()
    fallite = {(s, p, int(seme)) for s, p, seme in
               re.findall(r'^\| (\w+) \| (P\d+) \| (\d+) \| esito Ricerca inconclusa', scelte, re.M)}
    for scelta, idp, piani, messaggi, _ in re.findall(
            r'^\| (\w+) \| (P\d+) \| (\d+) \| (\d+) \| (\d+) \|', scelte, re.M):
        if not int(piani):
            continue
        semi = [seme for seme in (101, 202, 303) if (scelta, idp, seme) not in fallite]
        if int(messaggi) or len(semi) != int(piani):
            raise ValueError(f'Esiti per seme non ricostruibili nel resoconto di {scelta}/{idp}')
        cal = da_profilo_banco(profili[idp], scelta=scelta).come_dict()
        for seme in semi:
            yield RIEPILOGO_SCELTE, idp, seme, 'pasti_scelti', cal

    cambi = RISULTATI / '2026-12-19-blocco4-cambio-pasto/riepilogo-prova.txt'
    for idp, seme, mercoledi, sabato in re.findall(r'^(P\d+) (\d+) piano (\S+) (\S+)', cambi.read_text(), re.M):
        for giorno, esito in ((3, mercoledi), (6, sabato)):
            if not esito.startswith('piano/'):
                continue
            cal = da_profilo_banco(profili[idp]).come_dict()
            cal['stati'][str(giorno)]['cena'] = 'fuori'
            yield cambi, idp, int(seme), 'fuori', cal

    sgarri = RISULTATI / '2026-12-19-blocco5-sgarro/riepilogo-prova.txt'
    testo = sgarri.read_text()
    gruppi = json.loads(re.search(r'\| Giorni (\[.*\])', testo)[1])
    for idp, seme, numero in re.findall(r'^(P\d+) \| (\d+) \| (\d+) sgarri? \| piano \|', testo, re.M):
        cal = da_profilo_banco(profili[idp]).come_dict()
        for giorno in gruppi[int(numero) - 1]:
            cal['stati'][str(giorno + 1)]['cena'] = 'libero'
        yield sgarri, idp, int(seme), 'libero', cal


def verifica(radici, archivi_budget, profili, *, riepiloghi=False):
    conti = Counter()
    cache = {}
    cataloghi = {}
    offline = {}
    falsi = []
    mancanti = []

    def prova_richiesta(file, meta, idp, seme, p, proteine, sostenibili=False, ha_spuntini=None):
        if meta['sha256'] not in cataloghi:
            cataloghi[meta['sha256']] = catalogo(meta)
        cat = cataloghi[meta['sha256']]
        # Il seme influenza l'ordine della ricerca, non la prova.
        chiave = (meta['sha256'], json.dumps(p, sort_keys=True), proteine, sostenibili)
        if chiave not in cache:
            req = richiesta(p, seme, proteine, meta) | {'sostenibili': sostenibili}
            # Su tutti senza budget la prova estesa non è attiva nel
            # generatore. La esercitiamo comunque con una finestra breve.
            estesa_attiva = da_profilo(p).scelta != 'tutti' or budget_ab.richiesta(p) is not None
            cache[chiave] = controllo(req, cat, secondi=capacita_ab.TEMPO_PROVA_S if estesa_attiva else 1.2)
        verifica = cache[chiave]
        senza = verifica['limite_senza_spuntini']
        con = verifica['limite_con_spuntini']
        if (con or senza)['impossibile'] or con is not None and senza['impossibile'] and ha_spuntini is False:
            falsi.append({'file': str(file), 'profilo': idp, 'seme': seme, 'prova': verifica})

    def prova(file, meta, idp, seme, piano, profilo, scelta=None, sostenibili=False):
        if not piano or piano.get('esito') != 'piano':
            return
        if not piano.get('giorni'):
            mancanti.append(f'{file}: {idp}/{seme} senza giorni')
            return
        conti['piani_salvati'] += 1
        if meta['sha256'] not in offline:
            offline[meta['sha256']] = bool(leggi(ROOT / meta['file']).get('origine_offline'))
        if not offline[meta['sha256']]:
            conti['storici_fuori_da_ab'] += 1
            return
        if 'attrezzi' not in profilo:
            raise ValueError(f'{file}: attrezzi originali mancanti per {idp}')
        p = profilo_corsa(profilo, piano, scelta)
        ha_spuntini = any(m.get('tipo') == 'spuntino' for g in piano['giorni'] for m in g['pasti'])
        prova_richiesta(file, meta, idp, seme, p, piano.get('protein_g_min'), sostenibili, ha_spuntini)
        conti['verificati'] += 1
        cal = piano.get('copertura', {})
        conti['pasti_scelti' if cal.get('scelta', 'tutti') != 'tutti' else 'tutti'] += 1
        conti['budget'] += int('budget' in piano)
        for stato in ('fuori', 'libero'):
            conti[stato] += int(any(r.get(stato) for r in cal.get('giorni', [])))

    for file, d in archivi(radici):
        storici = {p['id']: p for p in d.get('profili', [])}
        meta = d.get('catalogo')
        if isinstance(meta, str):
            meta = {'file': meta, 'sha256': d['sha256']}
        for corsa in d.get('generazioni', d.get('corse', [])):
            idp, seme = corsa['profilo'], corsa['seme']
            profilo = storici.get(idp, profili.get(idp))
            if d.get('data') and 'inizio_settimana' not in profilo:
                profilo = {**profilo, 'inizio_settimana': settimana_archivio(d['data'])}
            piano = corsa.get('piano')
            if corsa.get('file'):
                riferimento = file.parent / corsa['file']
                if not riferimento.is_file():
                    mancanti.append(str(riferimento))
                    continue
                piano = leggi(riferimento)['piano']
            prova(file, meta, idp, seme, piano, profilo, corsa.get('scelta'),
                  sostenibili=bool(d.get('opzioni', {}).get('sostenibili')))
    for radice in archivi_budget:
        for file in sorted(radice.glob('P*.json')):
            m = re.fullmatch(r'(P\d+)-(bassa|media|alta)\.json', file.name)
            if m:
                idp = m[1]
                salvato = leggi(file)
                piano = salvato.get('out', salvato)
                p = {**profili[idp], 'inizio_settimana': DATA_BERSAGLI}
                prova(file, FOTO_LANCIO, idp, piano.get('seme', 101), piano, p)
    if riepiloghi:
        proteine = proteine_banco()
        for file, idp, seme, tipo, cal in richieste_da_riepiloghi(profili):
            profilo = {**profili[idp], 'inizio_settimana': DATA_BERSAGLI, 'calendario': cal}
            prova_richiesta(file, FOTO_LANCIO, idp, seme, profilo, proteine[idp])
            conti['da_riepilogo_' + tipo] += 1
    return {'conteggi': dict(conti), 'richieste_distinte': len(cache), 'falsi_impossibili': falsi,
            'file_mancanti': mancanti, 'massimo_s': max((v['tempo_s'] for v in cache.values()), default=0)}


def valida_piano_bersaglio(req, piano, tipo, parete_ms):
    js = """
        const fs = require('node:fs');
        const {carica} = require('./banco/util');
        const {req, piano, tipo, parete_ms} = JSON.parse(fs.readFileSync(0, 'utf8'));
        const foto = carica(req.fotografia);
        const verifica = tipo === 'pranzo_e_cena'
            ? require('./banco/criteri-calendario').valuta(req.profilo, tipo, piano, foto, parete_ms)
            : require('./banco/criteri-ab').valuta(piano, req.profilo, foto, {
                percorso_fotografia: req.fotografia, fotografia_sha256: req.fotografia_sha256,
            });
        Promise.resolve(verifica).then(esito => console.log(JSON.stringify(esito)));
    """
    out = subprocess.run(['node', '-e', js], cwd=ROOT, text=True, capture_output=True, check=True,
                         input=json.dumps({'req': req, 'piano': piano, 'tipo': tipo, 'parete_ms': parete_ms}))
    giudizio = json.loads(out.stdout.splitlines()[-1])
    if tipo in budget_ab.FASCE:
        budget_ab.verifica_originale(piano, req['profilo'], da_profilo(req['profilo']), req['kcal'])
    return {'esito': giudizio['esito'], 'violazioni': giudizio['violazioni']}


def bersagli(profili, *, rigenera=False, filtro=None, seme_scelto=None, tipo_scelto=None):
    scelte = re.findall(r'^\| pranzo_e_cena \| (P\d+) \| (\d+) \| esito Ricerca inconclusa',
                        RIEPILOGO_SCELTE.read_text(), re.M)
    assert len(scelte) == 33 and len(set(scelte)) == 33
    casi = [(p, int(s), 'pranzo_e_cena') for p, s in scelte]
    casi += [(p, 101, fascia) for p in PROFILI_BUDGET for fascia in ('bassa', 'media')]
    cat = catalogo(FOTO_LANCIO)
    proteine = proteine_banco()
    cache = {}
    for idp, seme, tipo in casi:
        if filtro and idp not in filtro or seme_scelto is not None and seme != seme_scelto or tipo_scelto and tipo != tipo_scelto:
            continue
        p = {**profili[idp], 'inizio_settimana': DATA_BERSAGLI}
        if tipo in budget_ab.FASCE:
            p['budget_fascia'] = tipo
        else:
            p['calendario'] = da_profilo_banco(p, scelta=tipo).come_dict()
        req = richiesta(p, seme, proteine[idp], FOTO_LANCIO)
        chiave = (idp, tipo)
        if chiave not in cache:
            cache[chiave] = controllo(req, cat)
        prova = cache[chiave]
        risultato = {'profilo': idp, 'seme': seme, 'tipo': tipo, 'prova': prova}
        if rigenera:
            t0 = time.monotonic()
            try:
                cp = subprocess.run([sys.executable, '-B', '-m', 'quadrio_gen.due_fasi_calcio'],
                                    cwd=ROOT / 'generatore-py', input=json.dumps(req), text=True,
                                    capture_output=True, timeout=60, check=True)
                out = json.loads(cp.stdout)
                parete = (time.monotonic() - t0) * 1000
                risultato.update(esito=out['esito'], motivo=out.get('motivo'), gradino=out.get('gradino'),
                                 costo=out.get('costo_piano_euro_settimana'))
                if out['esito'] == 'piano':
                    risultato['verifica'] = valida_piano_bersaglio(req, out, tipo, parete)
            except (subprocess.SubprocessError, ValueError, budget_ab.RicontrolloBudget) as e:
                risultato.update(esito='errore', errore=str(e))
            risultato['parete_s'] = round(time.monotonic() - t0, 3)
        print(json.dumps(risultato, ensure_ascii=False), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--risultati', type=Path, action='append', help='Cartelle aggiuntive con risultati o checkpoint')
    parser.add_argument('--archivio-budget', type=Path, action='append', default=[])
    parser.add_argument('--solo-json', action='store_true', help='Escludi richieste ricostruite dai soli resoconti')
    parser.add_argument('--bersagli', action='store_true')
    parser.add_argument('--rigenera', action='store_true', help='Con --bersagli, rigenera in sequenza')
    parser.add_argument('--profili', help='Con --bersagli, selezione di profili separati da virgola')
    parser.add_argument('--seme', type=int, choices=(101, 202, 303))
    parser.add_argument('--tipo', choices=('pranzo_e_cena', *budget_ab.FASCE))
    args = parser.parse_args()
    profili = {p['id']: p for p in leggi(ROOT / 'banco/profili.json')}
    if args.bersagli:
        bersagli(profili, rigenera=args.rigenera, filtro=args.profili.split(',') if args.profili else None,
                 seme_scelto=args.seme, tipo_scelto=args.tipo)
        return 0
    out = verifica([RISULTATI, *(args.risultati or [])], args.archivio_budget, profili, riepiloghi=not args.solo_json)
    print(json.dumps(out, indent=2, ensure_ascii=False))
    return int(bool(out['falsi_impossibili'] or out['file_mancanti'] or not out['conteggi'].get('verificati')))


if __name__ == '__main__':
    sys.exit(main())
