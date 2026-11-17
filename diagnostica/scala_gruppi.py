"""Scala rigida per gruppi e controprove delle coppie, in un'unica serie."""
import argparse
from collections import Counter
import csv
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import sys
from threading import Event, Thread
from time import monotonic

from ortools.sat.python import cp_model as cp
from elastico import ab, blocca_rete, costruisci, servizio_ab
from corse_elastiche import scrivi_atomico, ValoriOriginali
from serie_elastica_300 import ambiente
from gruppi_rigidi import GRUPPI, NOMI, FAMIGLIA_GRUPPO, costruisci_rigido, modello_gradino, piano_hint
from punto_iniziale import compila_verifica, verifica_compilata

LIMITE = 60
MARGINE = 10
WORKERS = 10
CASI = ['BR-A09','BR-A11','BR-A13','BR-A17','BR-A19','BR-C17','E05','E06','BR-E06']


def leggi(file):
    return json.loads(file.read_text())


def mappa_sospetti(vincoli):
    gruppi={c:set() for c in CASI}
    famiglie={c:set() for c in CASI}
    for r in csv.DictReader(vincoli.open()):
        if r['fase']!='B':continue
        if r['tipo']!='b' or r['caso'] not in gruppi:
            raise ValueError('Caso o tipo inatteso nel CSV precedente')
        f=r['famiglia']
        if f not in FAMIGLIA_GRUPPO:
            raise ValueError(f'Famiglia senza gruppo: {f}')
        gruppi[r['caso']].add(FAMIGLIA_GRUPPO[f]);famiglie[r['caso']].add(f)
    return {c:[g for g in GRUPPI if g in gruppi[c]] for c in CASI}, famiglie


def ordina(sospetti):
    return [g for g in GRUPPI if g not in sospetti]+[g for g in GRUPPI if g in sospetti]


def setup(directory, precedente, vincoli):
    directory.mkdir(parents=True,exist_ok=True)
    manifest=leggi(precedente/'manifest.json')
    if [r['caso'] for r in manifest]!=CASI:
        raise ValueError('Manifest precedente diverso dai nove casi autorizzati')
    sospetti,famiglie=mappa_sospetti(vincoli)
    scrivi_atomico(directory/'configurazione.json',{'precedente':str(precedente),'gruppi':GRUPPI,'sospetti':sospetti,
                                                   'famiglie_sospette':{c:sorted(ff) for c,ff in famiglie.items()},
                                                   'manifest':manifest})
    return sospetti,famiglie


def worker(directory):
    blocca_rete()
    m=cp.CpModel()
    if not m.proto.parse_text_format((directory/'modello.pbtxt').read_text()):
        raise ValueError('Modello del gradino non leggibile')
    if m.has_objective() or m.proto.assumptions:
        raise ValueError('Obiettivo o assumptions inattese nel solve rigido')
    s=cp.CpSolver()
    s.parameters.num_workers=WORKERS;s.parameters.random_seed=101
    s.parameters.max_time_in_seconds=LIMITE;s.parameters.stop_after_first_solution=True
    s.parameters.log_search_progress=True;s.parameters.log_to_stdout=False
    t0=monotonic();fine=Event()
    def log(msg):
        print(f'{monotonic()-t0:.6f} {msg.rstrip()}',file=sys.stderr,flush=True)
    s.log_callback=log
    def stop():
        while not fine.wait(.025):
            if (directory/'richiesta-stop').exists():
                s.stop_search();scrivi_atomico(directory/'stop-eseguito.json',{'solve_s':monotonic()-t0});return
    t=Thread(target=stop,daemon=True)
    class Pubblica(cp.CpSolverSolutionCallback):
        def on_solution_callback(self):
            r=self.response_proto
            scrivi_atomico(directory/'candidato.json',{'punti':list(r.solution),'secondi':self.wall_time,
                                                     'tempo_deterministico':r.deterministic_time})
    t.start()
    try:st=s.solve(m,Pubblica())
    finally:fine.set();t.join()
    if st==cp.MODEL_INVALID:raise ValueError(s.solution_info())
    if st in (cp.FEASIBLE,cp.OPTIMAL) and not (directory/'candidato.json').exists():
        scrivi_atomico(directory/'candidato.json',{'punti':list(s.response_proto.solution),'secondi':s.wall_time,
                                                 'tempo_deterministico':s.deterministic_time})
    scrivi_atomico(directory/'risposta.json',{'stato':s.status_name(st),'solve_s':s.wall_time,'parete_solve_s':monotonic()-t0})


def misura(m,folder):
    folder.mkdir(parents=True)
    m.export_to_file(str(folder/'modello.pbtxt'))
    while True:
        corrente,aperto,carico=ambiente()
        if corrente and aperto and carico<4:break
        Event().wait(3)
    t0=monotonic();morbido=rigido=None;fine=Event();errori=[]
    def corrente_durante():
        while not fine.wait(1.5):
            try:
                cc,aa,_=ambiente()
                if not cc or not aa:
                    errori.append('Alimentazione o coperchio cambiati');return
            except Exception as e:errori.append(str(e));return
    controllo=Thread(target=corrente_durante,daemon=True)
    with (folder/'progressi.log').open('w') as log:
        p=subprocess.Popen([sys.executable,'-B',__file__,'worker',str(folder)],stdout=subprocess.DEVNULL,stderr=log)
        controllo.start()
        try:
            while p.poll() is None:
                elapsed=monotonic()-t0
                if elapsed>=LIMITE and morbido is None:
                    (folder/'richiesta-stop').touch();morbido=elapsed
                if elapsed>=LIMITE+MARGINE:
                    p.kill();rigido=elapsed;break
                if errori:raise ValueError(errori[0])
                fine.wait(.025)
            p.wait()
        except BaseException:p.kill();p.wait();raise
        finally:fine.set()
    reale=monotonic()-t0;controllo.join()
    cc,aa,_=ambiente()
    if not cc or not aa:raise ValueError('Alimentazione o coperchio cambiati al termine del solve')
    if p.returncode!=0 and rigido is None:
        raise ValueError(f'Worker terminato ({p.returncode}), vedere {folder/"progressi.log"}')
    risposta=leggi(folder/'risposta.json') if (folder/'risposta.json').exists() else {}
    candidato=leggi(folder/'candidato.json') if (folder/'candidato.json').exists() else None
    stato=risposta.get('stato')
    if candidato and stato=='INFEASIBLE':raise ValueError('INFEASIBLE con candidato pubblicato')
    if candidato:
        verifica_compilata(compila_verifica(m.proto),candidato['punti'])
        esito='TROVATO'
    elif stato=='INFEASIBLE':esito='IMPOSSIBILE DIMOSTRATO'
    else:esito='NON TROVATO in 60 s'
    dati={'esito':esito,'stato_cp_sat':stato,'tempo_reale_s':reale,'solve_s':risposta.get('solve_s'),
          'prima_soluzione_s':candidato['secondi'] if candidato else None,
          'tipo_stop':'rigido' if rigido is not None else 'morbido' if morbido is not None else 'naturale',
          'stop_richiesto_s':morbido,'stop_rigido_s':rigido,'carico_1m':carico,'alla_corrente':cc,'worker':WORKERS}
    scrivi_atomico(folder/'esito.json',dati)
    # Il proto è ricostruibile da gruppi e script. I candidati e i log restano.
    (folder/'modello.pbtxt').unlink()
    return dati,candidato


def hint_precedente(req,step,precedente):
    originale,_,_=costruisci(req,step)
    c=leggi(precedente/req['profilo']['id']/'candidato-00000.json')
    if len(c['punti'])<len(originale.m.proto.variables):raise ValueError('Candidato zero incompleto')
    return {v.name:c['punti'][i] for i,v in enumerate(originale.m.proto.variables) if v.name}


def giudica(req,piano,folder):
    file=folder/'piano.json';scrivi_atomico(file,piano)
    p=subprocess.run(['node',str(Path(__file__).with_name('giudica_gruppi.cjs')),str(file)],
                     input=json.dumps(req),text=True,capture_output=True,check=True)
    risultato=json.loads(p.stdout)
    scrivi_atomico(folder/'giudice.json',risultato)
    return risultato


def serie(directory):
    blocca_rete()
    config=leggi(directory/'configurazione.json');precedente=Path(config['precedente'])
    if (directory/'run.jsonl').exists():raise ValueError('Serie già avviata')
    prove=[];riassunti=[]
    def registra(r):
        prove.append(r)
        with (directory/'run.jsonl').open('a') as f:f.write(json.dumps(r,ensure_ascii=False)+'\n');f.flush()
    for meta in config['manifest']:
        nome=meta['caso'];req=meta['richiesta'];step=meta['step'];folder=directory/nome;folder.mkdir()
        ordine=ordina(config['sospetti'][nome]);inizio=monotonic()
        hint=hint_precedente(req,step,precedente)
        w,traccia,ids=costruisci_rigido(req,step)
        costruzione=monotonic()-inizio
        attivi=[];ultimo='sole scelte utente';blocco=None;stato_blocco=None;hint_base=None;hint_ultimo=None
        with ab.contesto(w.profilo,step,ids):
            for k,gruppo in enumerate([None]+ordine):
                if gruppo:attivi.append(gruppo)
                m,rimossi=modello_gradino(w,traccia,attivi,hint)
                if gruppo is None:
                    punti_iniziali=[]
                    for v in m.proto.variables:
                        dom=tuple(v.domain);val=hint.get(v.name,0 if dom[0]<=0<=dom[-1] else dom[0])
                        punti_iniziali.append(val)
                    verifica_compilata(compila_verifica(m.proto),punti_iniziali)
                    m.clear_hints()
                    for j,val in enumerate(punti_iniziali):m.add_hint(m.get_int_var_from_proto_index(j),val)
                nome_step='00-base' if gruppo is None else f'{k:02d}-{gruppo}'
                r,c=misura(m,folder/nome_step)
                registra({'caso':nome,'step':step,'prova':'scala','numero':k,'aggiunto':gruppo,
                          'gruppi':list(attivi),'costruzione_caso_s':costruzione,**r})
                if not c:
                    if gruppo is None:
                        raise ValueError(f'{nome}: base con sole scelte utente {r["esito"]}; impossibile assegnare un gruppo appena aggiunto')
                    blocco=gruppo;stato_blocco=r['esito'];break
                hint={v.name:c['punti'][i] for i,v in enumerate(w.m.proto.variables) if v.name};hint_ultimo=hint
                if gruppo is None:hint_base=hint
                ultimo=nome_step
                if k==len(ordine):
                    solver=ValoriOriginali(c)
                    t=monotonic()
                    piano=servizio_ab.verifica_e_formatta(req,w,t,[],ab.scelte_risolte(w,solver),solver,cp.FEASIBLE)
                    piano['tempo_ms']=(r['prima_soluzione_s']+monotonic()-t)*1000
                    verdetto=giudica(req,piano,folder)
                    if verdetto.get('esito')!='PASSA':
                        # Conserva il risultato reale prima di segnalare il problema.
                        raise ValueError(f'{nome}: piano completo bocciato dal giudice: {verdetto}')
            coppie=[]
            if blocco:
                precedenti=attivi[:-1]
                for j,prima in enumerate(precedenti,1):
                    m,_=modello_gradino(w,traccia,[blocco,prima],hint_ultimo or hint_base)
                    rr,cc=misura(m,folder/f'coppia-{j:02d}-{prima}')
                    registra({'caso':nome,'step':step,'prova':'coppia','numero':j,'aggiunto':blocco,
                              'gruppi':[blocco,prima],**rr})
                    coppie.append({'gruppo':prima,**rr})
            riassunti.append({'caso':nome,'step':step,'ultimo_gradino_trovato':ultimo,'gruppo_blocca':blocco,
                              'esito':stato_blocco or 'RISOLVIBILE','coppie':coppie,
                              'gruppi_sospetti':config['sospetti'][nome],'ordine':ordine})
            scrivi_atomico(directory/'riepilogo.json',riassunti)
    scrivi_atomico(directory/'FINE.json',{'casi':len(riassunti),'prove':len(prove),'fine':datetime.now(timezone.utc).isoformat()})


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('modo',choices=('setup','serie','worker'));p.add_argument('cartella',type=Path)
    p.add_argument('--precedente',type=Path);p.add_argument('--vincoli',type=Path)
    a=p.parse_args();d=a.cartella.resolve()
    try:
        if a.modo=='setup':setup(d,a.precedente.resolve(),a.vincoli.resolve())
        elif a.modo=='worker':worker(d)
        else:serie(d)
    except BaseException as e:
        if a.modo=='serie':scrivi_atomico(d/'ERRORE.json',{'errore':repr(e)})
        raise


if __name__=='__main__':main()
