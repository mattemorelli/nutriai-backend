"""Servizio locale persistente JSONL su stdin/stdout, senza rete o database."""
import json
import sys
import time
from .main import blocca_rete,esegui


def esegui_linea(raw):
    start=time.monotonic()
    try:
        if len(raw.encode('utf8'))>4*1024*1024:raise ValueError('Richiesta oltre4MiB')
        request=json.loads(raw)
        if not isinstance(request,dict):raise ValueError('La richiesta deve essere un oggetto')
        operation=request.get('operazione','genera')
        if operation in ('genera','prepara_sostituzioni') and 'calendario' in request.get('profilo', {}):
            from .calendario import normalizza
            request['profilo'] = normalizza(request['profilo'])
        if operation=='genera':
            request.setdefault('prepara_sostituzioni',True)
            out=esegui(request)
        elif operation=='sostituisci':
            from .sostituzioni_ab import esegui_richiesta
            out=esegui_richiesta(request)
        elif operation=='prepara_sostituzioni':
            from .sostituzioni_ab import prepara_da_piano
            out=prepara_da_piano(request)
        else:raise ValueError('Operazione non riconosciuta')
    except Exception as error:
        out={'esito':'errore_richiesta','tipo':type(error).__name__,'messaggio':str(error)[:500]}
    out['tempo_ms']=(time.monotonic()-start)*1000
    return out


def main():
    blocca_rete()
    for line in sys.stdin:
        if not line.strip():continue
        out=esegui_linea(line)
        json.dump(out,sys.stdout,ensure_ascii=False,allow_nan=False,separators=(',',':'))
        sys.stdout.write('\n');sys.stdout.flush()
    return 0


if __name__=='__main__':
    raise SystemExit(main())
