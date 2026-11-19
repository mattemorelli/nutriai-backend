"""Sessioni di sostituzione nel processo che ha trovato il piano."""
import atexit
from collections import OrderedDict
from concurrent.futures import ThreadPoolExecutor, TimeoutError
import json
import os
import signal
import subprocess
import time


_processi = OrderedDict()
_sessioni = {}


def _raccogli(figlio):
    """Raccoglie un figlio considerato già terminato, senza mai bloccarsi."""
    try:
        figlio.wait(timeout=1)
    except subprocess.TimeoutExpired:
        figlio.kill()
        figlio.wait()


def interrompi(figlio, *, gruppo=False):
    try:
        if gruppo:
            os.killpg(figlio.pid, signal.SIGKILL)
        elif figlio.poll() is None:
            figlio.kill()
    except ProcessLookupError:
        if gruppo:
            _raccogli(figlio)
    except PermissionError:
        # macOS risponde EPERM a killpg quando il gruppo contiene solo il
        # processo guida già terminato (zombie): il gradino è già finito.
        if not gruppo:
            raise
        _raccogli(figlio)


def chiudi(figlio):
    interrompi(figlio)
    figlio.wait()
    for stream in (figlio.stdin, figlio.stdout, figlio.stderr):
        if stream is not None:
            try:
                stream.close()
            except BrokenPipeError:
                pass


def _rimuovi(figlio):
    _processi.pop(figlio, None)
    for token, processo in list(_sessioni.items()):
        if processo is figlio:
            del _sessioni[token]
    chiudi(figlio)


@atexit.register
def _chiudi_sessioni():
    for processo in list(_processi):
        _rimuovi(processo)


def registra(figlio, token):
    _processi[figlio] = OrderedDict()
    _associa(figlio, token)
    if len(_processi) > 8:
        _rimuovi(next(iter(_processi)))


def _associa(figlio, token):
    tokens = _processi[figlio]
    tokens[token] = None
    tokens.move_to_end(token)
    _sessioni[token] = figlio
    if len(tokens) > 8:
        rimosso, _ = tokens.popitem(last=False)
        del _sessioni[rimosso]


def _scambia(figlio, request):
    figlio.stdin.write(json.dumps(request, ensure_ascii=False, separators=(',', ':')) + '\n')
    figlio.stdin.flush()
    return json.loads(figlio.stdout.readline())


def esegui(token, request, scadenza):
    figlio = _sessioni.get(token)
    if figlio is None:
        return None
    _processi.move_to_end(figlio)
    _processi[figlio].move_to_end(token)
    with ThreadPoolExecutor(max_workers=1) as lettore:
        risposta = lettore.submit(_scambia, figlio, request)
        try:
            out = risposta.result(timeout=max(0, scadenza - time.monotonic()))
        except (TimeoutError, OSError, ValueError):
            # Chiudendo il lavoratore si sbloccano anche le pipe del lettore.
            interrompi(figlio)
            out = None
    if out is None:
        _rimuovi(figlio)
        return None
    for proposta in out.get('proposte', ()):
        _associa(figlio, proposta['sessione_sostituzioni'])
    return out
