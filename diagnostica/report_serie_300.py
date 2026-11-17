"""Verifica la serie conclusa e produce le tabelle della diagnosi a 300 s."""
import argparse
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path

from analisi_candidati import leggi
from elastico import ab,blocca_rete,costruisci
from modello_elastico import Elastico
from punto_iniziale import compila_verifica, verifica_compilata


def dec(v, n=3):
    return '—' if v is None else f'{v:.{n}f}'.replace('.',',')


def vincoli_tabella(righe):
    aggregati=defaultdict(list)
    for r in righe:
        aggregati[r['famiglia'],r['fonte'],r['tipo'],r['unita']].append(r)
    out=['| Famiglia | File e riga | Tipo | Righe | Scarto assoluto | Scarto percentuale |',
         '| --- | --- | --- | ---: | ---: | ---: |']
    for (famiglia,fonte,tipo,unita),rr in sorted(aggregati.items()):
        out.append(f'| {famiglia} | {fonte} | {tipo} | {len(rr)} | {dec(sum(v["assoluto"] for v in rr),6)} {unita} | {dec(sum(v["percento"] for v in rr),6)}% |')
    return '\n'.join(out)+'\n'


def genera(directory,outputs):
    blocca_rete()
    if not (directory/'FINE.json').exists() or (directory/'ERRORE.json').exists():
        raise ValueError('Serie incompleta o interrotta per errore')
    manifest=leggi(directory/'manifest.json')
    runs=[json.loads(r) for r in (directory/'run.jsonl').read_text().splitlines()]
    if len(runs)!=9 or [r['caso'] for r in runs] != [r['caso'] for r in manifest]:
        raise ValueError('Numero o ordine delle corse incoerente')
    porzioni=leggi(directory/'porzioni.json')
    dettagli_a=list(csv.DictReader((directory/'parte-a-vincoli.csv').open()))
    for r in dettagli_a:
        r['assoluto']=float(r['assoluto']);r['percento']=float(r['percento'])
    partea=leggi(directory/'parte-a.json')
    ris=[]
    dettagli=[]
    for run,meta in zip(runs,manifest,strict=True):
        nome=meta['caso']; folder=directory/nome
        w,tr,ids=costruisci(meta['richiesta'],meta['step'])
        with ab.contesto(w.profilo,meta['step'],ids):
            e=Elastico(w,tr,porzioni)
            if e.peso!=meta['peso'] or len(e.m.proto.variables)!=meta['variabili']:
                raise ValueError(f'Il modello di controllo è diverso per {nome}')
            filec=sorted(folder.glob('candidato-*.json'))
            if not filec or filec[0].name!='candidato-00000.json':
                raise ValueError(f'Candidato zero mancante per {nome}')
            if (folder/'soluzione-finale.json').exists():
                filec.append(folder/'soluzione-finale.json')
            candidati=[]
            for file in filec:
                c=leggi(file); p=c['punti']
                gruppi,score,obj=e.risultato(p)
                if obj!=c['obiettivo_ricostruito']:
                    raise ValueError(f'Obiettivo ricalcolato diverso per {nome} {file.name}')
                candidati.append((len(gruppi),score,obj,file,c,gruppi))
            n,score,obj,file,c,gruppi=min(candidati,key=lambda v:(v[0],v[1]))
            compilato=compila_verifica(e.m.proto)
            verifica_compilata(compilato,leggi(folder/'candidato-00000.json')['punti'])
            verifica_compilata(compilato,c['punti'])
            callbacks=sorted(f for f in folder.glob('candidato-*.json') if f.name!='candidato-00000.json')
            bounds=[json.loads(r)['bound'] for r in (folder/'bounds.jsonl').read_text().splitlines()] if (folder/'bounds.jsonl').exists() else []
            risposta=leggi(folder/'risposta-solver.json') if (folder/'risposta-solver.json').exists() else {}
            bound=max([0]+bounds+([risposta['bound']] if 'bound' in risposta else []))
            if bound>obj:
                raise ValueError(f'Bound maggiore del miglior candidato per {nome}: {bound}>{obj}')
            if risposta.get('stato')=='INFEASIBLE':
                raise ValueError(f'INFEASIBLE ma candidato zero verificato per {nome}')
            classe='RISOLVIBILE' if obj==0 else 'IMPOSSIBILE DIMOSTRATO' if bound>0 else 'ANCORA INDECISO'
            righe=[{'caso':nome,'candidato':file.name,'famiglia':fam,**v} for fam,vv in gruppi.items() for v in vv]
            dettagli.extend(righe)
            stop_eseguito=leggi(folder/'stop-eseguito.json') if (folder/'stop-eseguito.json').exists() else None
            if run['stop_richiesto_s'] is not None and stop_eseguito is None:
                raise ValueError(f'StopSearch non risulta chiamato per {nome}')
            row={**run,'seme':101,'stop_chiamato_solve_s':stop_eseguito['secondi'] if stop_eseguito else None,'classificazione':classe,'obiettivo_primario':n,'obiettivo_secondario':score,
                 'miglior_obiettivo':obj,'miglior_bound':bound,'candidato_usato':file.name,
                 'candidati_callback':len(callbacks),'candidato_0':1,
                 'primo_callback_s':leggi(callbacks[0])['secondi'] if callbacks else None,
                 'famiglie_iniziali':meta['famiglie_iniziali'],'scarti':gruppi,
                 'best_bound_positivo':bound>0}
            ris.append(row)
        print(f'Verificato {nome}',flush=True)
    outputs.mkdir(parents=True,exist_ok=True)
    campi=['caso','seme','step','esito','stato_cp_sat','classificazione','tempo_reale_s','tipo_stop','stop_richiesto_s','stop_rigido_s','stop_chiamato_solve_s',
           'candidato_0','candidati_callback','primo_callback_s','famiglie_iniziali','obiettivo_primario','obiettivo_secondario',
           'miglior_obiettivo','miglior_bound','candidato_usato','carico_1m','alla_corrente','worker','scarti']
    with (outputs/'Diagnostica elastica — risultati.csv').open('w',newline='') as f:
        wr=csv.DictWriter(f,campi,lineterminator='\n',extrasaction='ignore');wr.writeheader()
        wr.writerows({**r,'scarti':json.dumps(r['scarti'],ensure_ascii=False)} for r in ris)
    (directory/'verifica-finale.json').write_text(json.dumps(ris,ensure_ascii=False))
    fonte=outputs/'Diagnostica elastica — resoconto.md'
    vecchio=fonte.read_text()
    appendice=vecchio[vecchio.index('## Famiglie del gradino D'):vecchio.index('## BR-A09/D e i 153 secondi')]
    counts=Counter(r['classificazione'] for r in ris)
    out='# Diagnostica elastica A–B\n\n'
    out+='Serie da 300 s con candidato iniziale salvato prima di ogni avvio, seme 101 e 10 worker.\n'
    out+=f"Nove casi, {sum(r['candidati_callback'] for r in ris)} candidati pubblicati dal callback, oltre ai nove candidati iniziali.\n"
    out+='Classificazioni '+', '.join(f'{nome} {numero}' for nome,numero in counts.items())+'.\n'
    out+='La classe IMPOSSIBILE DIMOSTRATO si riferisce al modello diagnostico a zero scarti, con i margini proporzionali documentati sotto.\n'
    out+='CP-SAT ha ricevuto un hint completo e verificato contro ogni vincolo del proto. I tempi reali includono l’avvio e la rilettura del modello già preparato.\n\n'
    out+='## Parte A, candidati della serie precedente\n\n'
    out+='La selezione minimizza il primo obiettivo, cioè il numero di famiglie con scarto. A parità usa la somma degli scarti normalizzati. Il controllo ha letto tutti i 42 candidati della serie a 90 s, senza nuove corse.\n\n'
    out+='| Caso | Candidato | Primo obiettivo |\n| --- | --- | ---: |\n'
    for nome,file in partea['iniziali'].items():
        c=leggi(directory/Path(file).name);out+=f"| {nome}/101 | {Path(c['origine']).name} | {c['famiglie']} |\n"
    out+=f"\nPer BR-A09 il miglior limite inferiore leggibile nel log è **{partea['BR-A09_best_bound']}**.\n\n"
    out+='Le tabelle aggregano le righe con la stessa famiglia, origine e unità. Gli scarti e le percentuali sono sommati sulle righe indicate. Il CSV dei vincoli conserva ogni riga individuale con giorno, pasto e piatto. Tutti gli sforamenti osservati sono di tipo b. Le scelte utente di tipo a restano rigide.\n\n'
    for nome in partea['iniziali']:
        out+='### '+nome+'/101\n\n'+vincoli_tabella([r for r in dettagli_a if r['caso']==nome])+'\n'
    out+='## Parte B, serie con candidato iniziale\n\n'
    out+='| Caso | Gradino | Classificazione | Esito | Tempo reale (s) | Candidato 0 | Nuovi candidati | Famiglie iniziali → migliori | Miglior obiettivo | Miglior bound |\n'
    out+='| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |\n'
    for r in ris:
        out+=f"| {r['caso']}/101 | {'C' if r['step']==6 else 'D'} | {r['classificazione']} | {r['esito']} ({r['tipo_stop']}) | {dec(r['tempo_reale_s'])} | 1 | {r['candidati_callback']} | {r['famiglie_iniziali']} → {r['obiettivo_primario']} | {r['miglior_obiettivo']} | {r['miglior_bound']} |\n"
    out+='\nI nove candidati zero sono disponibili dall’avvio. Per i cinque casi senza candidati precedenti, il punto iniziale usa un piatto ammesso per casella e fattore di porzione 1 rispetto alla ricetta. Gli spuntini rispettano il numero effettivo imposto dalle scelte del profilo nel modello. Il punto è verificato contro tutte le righe elastiche prima di diventare hint. Nella verifica finale tutti gli obiettivi sono ricalcolati dal vettore restituito. Il candidato iniziale e il candidato migliore sono inoltre ricontrollati integralmente contro ogni dominio e ogni vincolo del proto. Ogni candidato migliorativo è salvato con il vettore completo e il suo obiettivo ricalcolato. I bound sono salvati durante la ricerca, anche se occorre terminare il processo.\n\n'
    out+='Il limite interno della diagnostica è 300 s. Il supervisore richiede StopSearch a 300 s reali e termina a 310 s il processo ancora vivo. Una ricerca interrotta con bound zero resta ANCORA INDECISO.\n\n'
    for r in ris:
        if r['classificazione']=='IMPOSSIBILE DIMOSTRATO':
            out+='### Vincoli del candidato migliore, '+r['caso']+'\n\n'+vincoli_tabella([v for v in dettagli if v['caso']==r['caso']])+'\n'
    out+='## Problemi aperti\n\n'
    out+='- CP-SAT può superare il proprio limite di tempo (153 s su 90 s); da verificare nel generatore vero rispetto al tetto di 45-60 s della prima settimana.\n'
    out+='- In 5 corse su 9 CP-SAT non si è fermato entro 10 s dalla richiesta di arresto (fino a 100,3 s con limite a 90 s).\n\n'
    out+=appendice
    out+='\n**Sintesi.** '+', '.join(f'{n} {k}' for k,n in counts.items())+'.\n'
    fonte.write_text(out)
    with (outputs/'Diagnostica elastica — vincoli.csv').open('w',newline='') as f:
        colonne=['fase','caso','candidato','famiglia','fonte','tipo','indice_proto','giorno','pasto','piatto','unita','assoluto','percento','regola']
        wr=csv.DictWriter(f,colonne,lineterminator='\n',extrasaction='ignore');wr.writeheader()
        wr.writerows({**v,'fase':'A'} for v in dettagli_a)
        wr.writerows({**v,'fase':'B'} for v in dettagli)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('directory',type=Path);p.add_argument('outputs',type=Path)
    a=p.parse_args();genera(a.directory.resolve(),a.outputs.resolve())


if __name__=='__main__':main()
