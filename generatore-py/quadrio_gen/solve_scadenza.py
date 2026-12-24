"""Scadenza esterna per CP-SAT e conservazione dei candidati pubblicati."""

from contextlib import contextmanager
from contextvars import ContextVar
import json
import os
from pathlib import Path
import re
import select
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Lock, Timer
from time import monotonic

# L’avvio precede anche il caricamento di OR-Tools nel processo isolato.
_AVVIO_PROCESSO = monotonic() if __name__ == '__main__' else None

from ortools.sat.python import cp_model, cp_model_helper

MAX_SOLVE_S = 30.0
MARGINE_STOP_S = 3.0
MARGINE_SEGNALE_S = .05
ENV_LOG_TEMPI = 'QUADRIO_LOG_TEMPI_CP_SAT'
_ENV_GRADINO = 'QUADRIO_LOG_GRADINO_CP_SAT'
THREAD_CP_SAT = 2
thread_per_solve = None  # impostato dal gradino (vedi due_fasi_calcio.thread_per_solve); se manca vale THREAD_CP_SAT
PREFISSO_PROVA_NON_VALIDA = 'cp-sat-non-valida-'
_LEGGI_WORKER = re.compile(r'^Starting (?:deterministic )?search at .*? with (\d+) workers?\b')
_contesto = ContextVar('scadenza_cp_sat', default=None)


@contextmanager
def entro(scadenza, scambio=None, *, log=None):
    traccia = []
    token = _contesto.set((scadenza, traccia, scambio, log))
    try:
        yield traccia
    finally:
        _contesto.reset(token)


def nuovo_solver(scadenza=None, *, thread=None):
    contesto = _contesto.get()
    if contesto is None:
        return cp_model.CpSolver()
    limite, traccia, scambio, log = contesto
    return SolverConScadenza(limite if scadenza is None else min(limite, scadenza),
                             traccia, scambio, log, thread=thread)


def registra_tempo(log, evento, *, istante=None, obbligatorio=False, **dati):
    """Traccia esterna al formato del piano. I marcatori d'audit non possono fallire in silenzio."""
    if log is None:
        return
    file, gradino = log
    riga = {'evento': evento, 'gradino': gradino, 'pid': os.getpid(),
            'istante': monotonic() if istante is None else istante, **dati}
    try:
        with open(file, 'ab', buffering=0) as flusso:
            flusso.write((json.dumps(riga, separators=(',', ':')) + '\n').encode())
    except OSError:
        if obbligatorio:
            raise


def tempo_gradino(evento):
    contesto = _contesto.get()
    if contesto is not None:
        registra_tempo(contesto[3], evento)


def _risposta(testo):
    risposta = cp_model_helper.CpSolverResponse()
    if not risposta.parse_text_format(testo):
        raise ValueError('Risposta CP-SAT non valida')
    return risposta


class SolverConScadenza(cp_model.CpSolver):
    def __init__(self, scadenza, traccia, scambio, log, *, thread=None):
        super().__init__()
        self.scadenza = scadenza
        self.traccia = traccia
        self.scambio = scambio
        self.log = log
        self.thread = thread
        self.diagnostica_stop = None
        self._risposta = None
        self._pubblicati = []

    @property
    def _checked_response(self):
        if self._risposta is None:
            raise RuntimeError('Solve non ancora eseguito')
        return self._risposta

    def status_name(self, status=None):
        return (self.response_proto.status if status is None else status).name

    @property
    def recupero_necessario(self):
        return bool(self._pubblicati)

    def candidati_recuperati(self):
        """Prova dal candidato più recente al primo, aggiornando la scelta in traccia."""
        for numero in range(len(self._pubblicati), 0, -1):
            self._seleziona(numero)
            yield self
        self.diagnostica_stop['candidato_usato'] = None

    def _seleziona(self, numero):
        self._risposta = _risposta(self._pubblicati[numero - 1]['risposta'])
        self._risposta.status = cp_model.FEASIBLE
        self._risposta.wall_time = self.diagnostica_stop['solve_s']
        self.diagnostica_stop['candidato_usato'] = numero

    def solve(self, model):
        self._pubblicati = []
        with TemporaryDirectory(prefix='solve-', dir=self.scambio) as temp:
            cartella = Path(temp)
            registra_tempo(self.log, 'supervisione_avvio', solve=cartella.name,
                           workers=self.parameters.num_workers or self.parameters.num_search_workers)
            if monotonic() < self.scadenza:
                if not model.export_to_file(str(cartella / 'modello.pbtxt')):
                    raise ValueError('Esportazione del modello CP-SAT fallita')
                (cartella / 'parametri').write_text(str(self.parameters))
                (cartella / 'thread').write_text(str(self.thread or thread_per_solve or THREAD_CP_SAT))
                registra_tempo(self.log, 'esportazione_fine', solve=cartella.name)
            if monotonic() < self.scadenza:
                inizio, termine, stop = _supervisiona(cartella, self.scadenza, self.log)
            else:
                inizio, termine, stop = None, monotonic(), 'budget_esaurito'
            eventi = _leggi_eventi(cartella / 'eventi.jsonl')

        finale = next((e for e in eventi if e['tipo'] == 'fine'), None)
        if stop == 'naturale' and finale is None:
            raise RuntimeError('Risposta finale del processo CP-SAT mancante')
        self._pubblicati = [e for e in eventi if e['tipo'] == 'candidato'
                            and inizio is not None and e['istante'] <= min(termine, inizio + MAX_SOLVE_S)]
        morbido = next((e for e in eventi if e['tipo'] == 'stop_morbido'), None)
        ricerca = next((e for e in eventi if e['tipo'] == 'thread_cp_sat'), None)
        if ricerca and ricerca['verifica'] == 'non_valida':
            raise RuntimeError(f"PROVA_NON_VALIDA: {ricerca['riga']}")
        self.diagnostica_stop = {
            'arresto': 'morbido' if stop == 'naturale' and morbido else stop,
            'stop_morbido_s': morbido['istante'] - inizio if morbido and inizio is not None else None,
            'solve_s': max(0., termine - inizio) if inizio is not None else 0.,
            'candidati_s': [e['istante'] - inizio for e in self._pubblicati],
            'candidato_usato': None,
            'thread_cp_sat': ricerca['thread'] if ricerca else None,
            'log_thread_cp_sat': ricerca['riga'] if ricerca else None,
            'verifica_thread_cp_sat': ricerca['verifica'] if ricerca else 'ricerca_non_avviata_o_non_osservata',
        }
        self.traccia.append(self.diagnostica_stop)
        if finale is not None and inizio is not None and finale['istante'] <= min(termine, inizio + MAX_SOLVE_S):
            self._risposta = _risposta(finale['risposta'])
            if self._risposta.status != cp_model.UNKNOWN or not self._pubblicati:
                self.diagnostica_stop['solve_s'] = self._risposta.wall_time
                if self._risposta.status in (cp_model.FEASIBLE, cp_model.OPTIMAL):
                    valori = list(self._risposta.solution)
                    self.diagnostica_stop['candidato_usato'] = 'risposta_finale'
                    for numero, evento in reversed(list(enumerate(self._pubblicati, 1))):
                        candidato = _risposta(evento['risposta'])
                        if list(candidato.solution) == valori:
                            self.diagnostica_stop['candidato_usato'] = numero
                            break
                self._pubblicati = []
                registra_tempo(self.log, 'supervisione_risposta', solve=cartella.name,
                               stato=self._risposta.status.name, arresto=self.diagnostica_stop['arresto'])
                return self._risposta.status
        if self._pubblicati:
            self._seleziona(len(self._pubblicati))
        else:
            self._risposta = cp_model_helper.CpSolverResponse()
            self._risposta.status = cp_model.UNKNOWN
            self._risposta.wall_time = self.diagnostica_stop['solve_s']
        registra_tempo(self.log, 'supervisione_risposta', solve=cartella.name,
                       stato=self._risposta.status.name, arresto=self.diagnostica_stop['arresto'])
        return self._risposta.status


def _leggi_eventi(file):
    if not file.exists():
        return []
    # SIGKILL può lasciare incompleto solo l'ultimo record. I precedenti sono già fuori dal solver.
    dati = file.read_bytes()
    return [json.loads(riga) for riga in dati.split(b'\n')[:-1]]


def _supervisiona(cartella, scadenza, log):
    ambiente = {k: os.environ[k] for k in ('PATH', 'TZ') if k in os.environ}
    if log is not None:
        ambiente.update({ENV_LOG_TEMPI: log[0], _ENV_GRADINO: str(log[1])})
        registra_tempo(log, 'processo_lancio', solve=cartella.name)
    comando = [sys.executable, '-B', '-m', __name__, str(cartella), str(scadenza)]
    with subprocess.Popen(comando, cwd=Path(__file__).resolve().parents[1], env=ambiente,
                          stdout=subprocess.PIPE) as figlio:
        inizio = None
        try:
            if select.select([figlio.stdout], [], [], max(0., scadenza - monotonic()))[0]:
                riga = os.read(figlio.stdout.fileno(), 128)
                if riga:
                    inizio = float(riga)
            limite = scadenza if inizio is None else min(scadenza, inizio + MAX_SOLVE_S)
            figlio.wait(timeout=max(0., limite - MARGINE_SEGNALE_S - monotonic()))
        except subprocess.TimeoutExpired:
            figlio.kill()
            termine = monotonic()
            registra_tempo(log, 'solve_arresto', istante=termine, solve=cartella.name)
            figlio.wait()
            return inizio, termine, 'rigido'
        except BaseException:
            figlio.kill()
            raise
        if figlio.returncode != 0:
            raise RuntimeError(f'Processo CP-SAT terminato ({figlio.returncode})')
        termine = monotonic()
        return inizio, termine, 'naturale' if inizio is not None else 'budget_esaurito'


class _Pubblica(cp_model.CpSolverSolutionCallback):
    def __init__(self, scrivi):
        super().__init__()
        self.scrivi = scrivi

    def on_solution_callback(self):
        self.scrivi('candidato', risposta=str(self.response_proto))


def _lavoratore(cartella, scadenza):
    file = os.environ.get(ENV_LOG_TEMPI)
    gradino = os.environ.get(_ENV_GRADINO, '')
    log = (file, int(gradino)) if file and gradino.isdecimal() else None
    registra_tempo(log, 'processo_avvio', istante=_AVVIO_PROCESSO, solve=cartella.name)
    from .main import blocca_rete
    blocca_rete()
    modello = cp_model.CpModel()
    solver = cp_model.CpSolver()
    registra_tempo(log, 'lettura_inizio', solve=cartella.name)
    if not modello.proto.parse_text_format((cartella / 'modello.pbtxt').read_text()):
        raise ValueError('Modello CP-SAT non leggibile')
    if not solver.parameters.parse_text_format((cartella / 'parametri').read_text()):
        raise ValueError('Parametri CP-SAT non leggibili')
    solver.parameters.num_search_workers = 0
    thread_solve = int((cartella / 'thread').read_text()) if (cartella / 'thread').exists() else THREAD_CP_SAT
    solver.parameters.num_workers = thread_solve
    if thread_solve > 1 and not solver.parameters.interleave_search:
        # Chi chiedeva un solo thread era ripetibile: con più thread in gara vincerebbe ogni volta uno diverso.
        solver.parameters.interleave_search = True
        solver.parameters.share_binary_clauses = False
    solver.parameters.log_search_progress = True
    solver.parameters.log_to_stdout = False
    registra_tempo(log, 'lettura_fine', solve=cartella.name)
    with (cartella / 'eventi.jsonl').open('w', buffering=1) as eventi:
        scrittura = Lock()
        def scrivi(tipo, **dati):
            with scrittura:
                eventi.write(json.dumps({'tipo': tipo, 'istante': monotonic(), **dati}) + '\n')

        def verifica_thread(messaggio):
            riga = messaggio.strip()
            riscontro = _LEGGI_WORKER.match(riga)
            if riscontro is None:
                if riga.startswith(('Starting CP-SAT solver v', 'Starting presolve at ')):
                    registra_tempo(log, 'prima_ricerca_cp_sat', solve=cartella.name,
                                   riga=riga, obbligatorio=True)
                elif riga.startswith(('Stopped after presolve', 'Problem closed by presolve')):
                    registra_tempo(log, 'chiusura_presolve_cp_sat', solve=cartella.name,
                                   riga=riga, obbligatorio=True)
                return
            thread = int(riscontro[1])
            verifica = 'valida' if thread == thread_solve else 'non_valida'
            if verifica == 'non_valida':
                (cartella.parent / (PREFISSO_PROVA_NON_VALIDA + cartella.name)).write_text(riga)
            # OR-Tools 9.15 invoca il callback sincrono prima di avviare i worker.
            # La riga di audit va scritta prima di ritornare al risolutore.
            registra_tempo(log, 'thread_cp_sat', solve=cartella.name,
                           thread=thread, riga=riga, verifica=verifica, obbligatorio=True)
            scrivi('thread_cp_sat', thread=thread, riga=riga, verifica=verifica)

        solver.log_callback = verifica_thread

        def ferma():
            solver.stop_search()
            scrivi('stop_morbido')

        inizio = monotonic()
        residuo = min(scadenza - inizio, MAX_SOLVE_S)
        if residuo <= 2 * MARGINE_SEGNALE_S:
            return
        print(inizio, flush=True)
        margine = min(MARGINE_STOP_S, residuo / 10)
        timer = Timer(residuo - margine, ferma)
        timer.start()
        try:
            registra_tempo(log, 'solve_inizio', solve=cartella.name)
            stato = solver.solve(modello, _Pubblica(scrivi))
            registra_tempo(log, 'solve_fine', solve=cartella.name,
                           stato=stato.name, wall_s=solver.wall_time)
        finally:
            timer.cancel()
            timer.join()
        scrivi('fine', risposta=str(solver.response_proto))
        registra_tempo(log, 'risposta_scritta', solve=cartella.name)


if __name__ == '__main__':
    _lavoratore(Path(sys.argv[1]), float(sys.argv[2]))
