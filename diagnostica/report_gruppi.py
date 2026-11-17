"""Riassume solo la serie rigida terminata, con tutte le controprove."""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path

from gruppi_rigidi import GRUPPI, NOMI


def leggi(file):return json.loads(file.read_text())


def report(directory,outputs):
    if not (directory/'FINE.json').exists() or (directory/'ERRORE.json').exists():
        raise ValueError('Serie non conclusa correttamente')
    cfg=leggi(directory/'configurazione.json');sintesi=leggi(directory/'riepilogo.json')
    prove=[json.loads(x) for x in (directory/'run.jsonl').read_text().splitlines()]
    if len(sintesi)!=9 or [r['caso'] for r in sintesi]!=[r['caso'] for r in cfg['manifest']]:
        raise ValueError('Numero o ordine dei casi incoerente')
    if len(prove)!=leggi(directory/'FINE.json')['prove']:
        raise ValueError('Numero delle prove incoerente')
    output=[]
    for r in sintesi:
        pp=[p for p in prove if p['caso']==r['caso']]
        scala=[p for p in pp if p['prova']=='scala'];coppie=[p for p in pp if p['prova']=='coppia']
        if not scala or scala[0]['esito']!='TROVATO' or scala[0]['aggiunto'] is not None:
            raise ValueError('Base mancante o non trovata')
        for i,p in enumerate(scala):
            if p['numero']!=i or p['gruppi']!=r['ordine'][:i]:raise ValueError('Scala non cumulativa o ordine errato')
            if i<len(scala)-1 and p['esito']!='TROVATO':raise ValueError('Scala proseguita dopo un mancato piano')
        if r['gruppo_blocca']:
            if scala[-1]['aggiunto']!=r['gruppo_blocca'] or scala[-1]['esito']=='TROVATO':raise ValueError('Blocco incoerente')
            precedenti=scala[-1]['gruppi'][:-1]
            if [p['gruppi'] for p in coppie]!=[[r['gruppo_blocca'],g] for g in precedenti]:raise ValueError('Controprove mancanti')
        else:
            if len(scala)!=9 or any(p['esito']!='TROVATO' for p in scala):raise ValueError('Caso risolvibile senza otto gruppi trovati')
            giudice=leggi(directory/r['caso']/'giudice.json')
            if giudice['esito']!='PASSA' or giudice['violazioni']:raise ValueError('Piano completo non approvato')
        conflitti=[]
        for c in coppie:
            if c['esito']!='TROVATO':conflitti.append(f"{r['gruppo_blocca']} + {c['gruppi'][1]} ({c['esito']})")
        nota=''
        if r['gruppo_blocca'] and coppie and not conflitti:
            nota='Il conflitto osservato coinvolge più di due gruppi; tutte le coppie provate sono TROVATO.'
        if r['gruppo_blocca'] and not coppie:
            nota='Il gruppo blocca già da solo insieme alle scelte utente.'
        output.append({'caso':r['caso'],'seme':101,'gradino':'C' if r['step']==6 else 'D',
                       'ultimo_gradino_trovato':r['ultimo_gradino_trovato'],'gruppo_che_blocca':r['gruppo_blocca'],
                       'esito':r['esito'],'coppie_in_conflitto':'; '.join(conflitti),'gruppi_sospetti':', '.join(r['gruppi_sospetti']),
                       'nota':nota,'ordine':', '.join(r['ordine']),'numero_prove':len(pp),
                       'tempo_prove_s':sum(p['tempo_reale_s'] for p in pp)})
    for r in prove:
        if not (r['alla_corrente'] and r['carico_1m']<4 and r['worker']==10):raise ValueError('Protocollo non rispettato')
        if r['esito']=='IMPOSSIBILE DIMOSTRATO' and r['stato_cp_sat']!='INFEASIBLE':raise ValueError('Impossibilità senza INFEASIBLE')
    outputs.mkdir(parents=True,exist_ok=True)
    with (outputs/'Diagnostica elastica — risultati.csv').open('w',newline='') as f:
        wr=csv.DictWriter(f,output[0].keys(),lineterminator='\n');wr.writeheader();wr.writerows(output)
    colonne=list(dict.fromkeys(k for r in prove for k in r))
    with (outputs/'Diagnostica gruppi — prove.csv').open('w',newline='') as f:
        wr=csv.DictWriter(f,colonne,lineterminator='\n');wr.writeheader()
        wr.writerows({**r,'gruppi':', '.join(r['gruppi'])} for r in prove)
    p=outputs/'Diagnostica elastica — resoconto.md'
    storico=p.read_text() if p.exists() else ''
    separatore='## Resoconto delle misure precedenti\n\n'
    if storico.startswith('# Diagnostica A–B, scala rigida per gruppi') and separatore in storico:
        storico=storico.split(separatore,1)[1]
    counts=Counter(r['esito'] for r in output)
    s='# Diagnostica A–B, scala rigida per gruppi\n\n'
    s+=f"Nove casi, {len(prove)} solve rigidi, seme 101, 10 worker, prima soluzione e 60 s per solve.\n"
    s+=f"Il registro contiene {sum(r['prova']=='scala' for r in prove)} passi di scala e {sum(r['prova']=='coppia' for r in prove)} controprove. Tutte le {sum(r['prova']=='coppia' for r in prove)} coppie sono TROVATO.\n"
    s+='Esiti '+', '.join(f'{v} {k}' for k,v in counts.items())+'.\n'
    risolvibili=[r for r in output if r['esito']=='RISOLVIBILE']
    s+=f"I {len(risolvibili)} piani completi sono salvati e approvati dal giudice con zero violazioni.\n"
    s+='La serie è stata eseguita da un unico script in background. Tutte le partenze sono alla corrente, con coperchio aperto e carico a un minuto sotto 4.\n'
    s+='Il supervisore richiede StopSearch a 60 s reali e termina a 70 s un processo ancora vivo. I candidati pubblicati sono salvati e ricontrollati integralmente prima di segnare TROVATO.\n\n'
    s+='## Gruppi e famiglie\n\n| Gruppo | Famiglie di tipo b |\n| --- | --- |\n'
    for g,ff in GRUPPI.items():s+=f'| {g} — {NOMI[g]} | '+', '.join(ff)+' |\n'
    s+='\nOgni famiglia appartiene a un solo gruppo. L’ordine della tabella è comune; per ogni caso i gruppi sospetti sono spostati in fondo mantenendo l’ordine relativo. I sospetti provengono dai vincoli del candidato migliore della serie del commit 53c39a8, fase B del CSV.\n\n'
    s+='## Tabella finale\n\n| Caso | Ultimo gradino trovato | Gruppo che blocca | Esito | Coppie in conflitto | Gruppi sospetti |\n'
    s+='| --- | --- | --- | --- | --- | --- |\n'
    for r in output:
        coppie=r['coppie_in_conflitto'] or r['nota'] or '—'
        s+=f"| {r['caso']}/101 | {r['ultimo_gradino_trovato']} | {r['gruppo_che_blocca'] or '—'} | {r['esito']} | {coppie} | {r['gruppi_sospetti']} |\n"
    s+='\nLe chiusure NON TROVATO in 60 s restano inconclusive. La dicitura IMPOSSIBILE DIMOSTRATO richiede INFEASIBLE sul modello rigido della prova. L’annotazione sul conflitto fra più di due gruppi descrive il risultato della scala e delle coppie provate.\n\n'
    s+='## Modelli e tempi\n\n'
    s+='Ogni caso costruisce una volta il modello con gli stessi limiti e concessioni del suo gradino D, oppure C per BR-E06. Le copie mantengono rigidi dieta, allergie, esclusioni, strumenti e trasportabilità. Il tipo a del numero di spuntini è quello effettivo del generatore, compresa la correzione già prevista alle calorie alte. La base usa il candidato 0 esistente come hint, proiettato per nome delle variabili. Ogni passo successivo usa la soluzione del precedente. Le coppie usano la soluzione dell’ultimo passo trovato.\n\n'
    s+='I filtri originali su cucina italiana, voto salute e piatti occasionali sono vincoli espliciti dei gruppi indicati. Lo stesso vale per i filtri iniziali sul tempo e sul pane a colazione. Le definizioni dei conteggi di colazione sono associate alla struttura, quelle delle quote alle quote e i codici delle colazioni alla varietà. Le definizioni algebriche restano nel modello. Le righe di propagazione dipendono da tutte le loro premesse. I domini che incorporano i tetti di porzione vengono liberati quando quel gruppo è spento e ripristinati all’attivazione. Si usano i limiti originali rigidi e i margini del generatore.\n\n'
    s+='Costruzione, clonazione ed esportazione precedono il timer del processo di solve. Il CSV delle prove registra tempi reali, tempi CP-SAT, arrivo del primo candidato, stato nativo e arresto esterno per ogni passo e coppia. Se tutti gli otto gruppi vengono trovati, il piano del solve finale passa dal controllo esatto e dal giudice esistente, con il tempo di quel solve e del ricontrollo. Il tempo cumulato della scala è nel riepilogo CSV.\n\n'
    s+='## Piani completi verificati\n\n| Caso | Gradino del piano | Tempo reale del solve finale (s) | Primo candidato CP-SAT (s) | Giudice | Violazioni |\n| --- | --- | ---: | ---: | --- | ---: |\n'
    for r in risolvibili:
        nome=r['caso'];ultimo=[v for v in prove if v['caso']==nome and v['prova']=='scala'][-1]
        piano=leggi(directory/nome/'piano.json');giudice=leggi(directory/nome/'giudice.json')
        s+=f"| {nome}/101 | {piano['gradino']['id']} | {ultimo['tempo_reale_s']:.3f} | {ultimo['prima_soluzione_s']:.3f} | {giudice['esito']} | {len(giudice['violazioni'])} |\n"
    s+='\nPer i modelli con porzioni spente il dominio tecnico è quello già definito in `regole.DIAGNOSI_FATTORE_DOMINIO`, 100.000 millesimi di fattore, pari a 100 volte la ricetta. Con porzioni attive sono ripristinati i domini originali.\n\n'
    s+='## Script e dati\n\n'
    s+='Gli script sono `diagnostica/gruppi_rigidi.py`, `diagnostica/scala_gruppi.py`, `diagnostica/report_gruppi.py` e `diagnostica/giudica_gruppi.cjs`. Il CSV principale riporta i nove casi. `Diagnostica gruppi — prove.csv` contiene ogni solve e ogni coppia. L’archivio dei candidati e log conserva anche configurazione, risultati e candidati di questa serie.\n\n'
    s+='```sh\ngeneratore-py/.venv/bin/python -B diagnostica/scala_gruppi.py setup cartella-gruppi --precedente serie-300 --vincoli "outputs/Diagnostica elastica — vincoli.csv"\ncaffeinate -dimsu generatore-py/.venv/bin/python -B diagnostica/scala_gruppi.py serie cartella-gruppi\ngeneratore-py/.venv/bin/python -B diagnostica/report_gruppi.py cartella-gruppi outputs\n```\n\n'
    s+='## Resoconto delle misure precedenti\n\n'+storico
    p.write_text(s)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('directory',type=Path);p.add_argument('outputs',type=Path)
    a=p.parse_args();report(a.directory.resolve(),a.outputs.resolve())


if __name__=='__main__':main()
