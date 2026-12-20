"""Protocollo JSON stdin/stdout; nessuna credenziale e rete disattivata."""
import json
import os
import socket
import sys
import time


ENV_CALENDARIO = "QUADRIO_CALENDARIO_SCELTA"


def applica_calendario_banco(richiesta, scelta):
    if scelta is None:
        return
    from .calendario import SCELTE, da_profilo_banco
    if scelta not in SCELTE:
        raise ValueError(f"{ENV_CALENDARIO}={scelta!r} non valida. Valori ammessi: {', '.join(SCELTE)}")
    profilo = richiesta["profilo"]
    if "calendario" not in profilo:
        profilo["calendario"] = da_profilo_banco(profilo, scelta=scelta).come_dict()


def pulisci_ambiente():
    # macOS/CoreFoundation può aggiungere __CF_USER_TEXT_ENCODING al processo.
    # L'ambiente del servizio resta quello minimo previsto dal contratto.
    ambiente = {k: os.environ[k] for k in ('PATH', 'TZ') if k in os.environ}
    os.environ.clear()
    os.environ.update(ambiente)


def blocca_rete():
    pulisci_ambiente()
    def vietato(*args, **kwargs):
        raise PermissionError("Rete disattivata nel generatore Python")
    class SocketVietato(socket.socket):
        def __new__(cls, *args, **kwargs):
            return vietato()
    socket.socket = SocketVietato
    socket.create_connection = vietato
    socket.getaddrinfo = vietato
    def audit(evento, args):
        if evento.startswith("socket."):
            vietato()
    sys.addaudithook(audit)


def esegui(richiesta):
    from .catalogo import carica
    from .modello import genera
    from .formato import piano
    inizio_limiti = time.perf_counter()
    pulisci_ambiente()
    from .limiti_input import controlla
    rifiuto = controlla(richiesta)
    if rifiuto is not None:
        rifiuto["tempo_ms"] = (time.perf_counter() - inizio_limiti) * 1000
        return rifiuto
    seme = richiesta["seme"]
    if isinstance(seme, bool) or not isinstance(seme, int) or not 0 <= seme <= 0xffffffff:
        raise ValueError("Seme fuori intervallo uint32 del formato v1")
    inizio = time.perf_counter()
    catalogo = carica(richiesta["fotografia"], richiesta["fotografia_sha256"])
    if catalogo.fotografia.get('origine_offline'):
        from .servizio_ab import esegui as esegui_ab
        out=esegui_ab(richiesta,catalogo,inizio=time.monotonic()-(time.perf_counter()-inizio))
        out.setdefault('diagnostica',{})['ricette_escluse_dati_non_verificabili']=catalogo.ricette_non_verificabili
        out['tempo_ms']=(time.perf_counter()-inizio)*1000
        return out
    # Ramo per fotografie senza origine_offline (catalogo vecchio, banco/catalogo/2026-11-0x): raggiungibile,
    # quindi anche qui vale il tetto di 5.000 kcal con avviso (il ramo offline lo applica in genera_due_fasi).
    from .limiti_input import limita_kcal
    richiesta, avviso_limite = limita_kcal(richiesta)
    giorni, esaurita, motivo, diagnostica = genera(catalogo, richiesta["kcal"], seme, richiesta["profilo"], richiesta["protein_g_min"])
    out = piano(catalogo, giorni, seme, richiesta["protein_g_min"], esaurita, motivo, diagnostica, richiesta["profilo"], richiesta["kcal"])
    if avviso_limite is not None:
        out["avvisi"] = [avviso_limite] + list(out.get("avvisi", []))
    out["tempo_ms"] = (time.perf_counter() - inizio) * 1000
    return out


def main():
    scelta = os.environ.get(ENV_CALENDARIO)
    blocca_rete()
    try:
        richiesta = json.load(sys.stdin)
        applica_calendario_banco(richiesta, scelta)
        out = esegui(richiesta)
        json.dump(out, sys.stdout, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
        sys.stdout.write("\n")
    except Exception as errore:
        print(f"{type(errore).__name__}: {errore}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
