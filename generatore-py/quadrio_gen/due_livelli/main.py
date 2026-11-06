"""Protocollo JSON stdin/stdout per il motore a due livelli (BLOCCO R2 PARTE3).

Stesso contratto di quadrio_gen/main.py (rete disattivata, ambiente
minimo), stesso formato di uscita v1, per rendere il motore a due livelli
misurabile dal banco congelato senza toccarlo. Il livello AB (ab.py) non è
collegato: questo entrypoint usa solo il motore di base (ciclo.py).
"""
import json
import sys
import time
from ..main import blocca_rete, pulisci_ambiente

DEADLINE_S = 25.0  # brief in chat, 6 novembre 2026: prima settimana entro 15-25s.


def esegui(richiesta):
    from ..catalogo import carica
    from .ciclo import genera
    pulisci_ambiente()
    seme = richiesta["seme"]
    if isinstance(seme, bool) or not isinstance(seme, int) or not 0 <= seme <= 0xffffffff:
        raise ValueError("Seme fuori intervallo uint32 del formato v1")
    inizio = time.perf_counter()
    catalogo = carica(richiesta["fotografia"], richiesta["fotografia_sha256"])
    risultato = genera(catalogo, richiesta["kcal"], seme, richiesta["profilo"], richiesta["protein_g_min"], deadline_s=DEADLINE_S)
    esito = risultato["esito"]
    if esito == "piano":
        out = risultato
    elif esito == "impossibile_dimostrato":
        out = {
            "versione_formato": 1, "esito": "impossibile", "ricerca_esaurita": True,
            "motivo": {"codice": "impossibile_dimostrato_livello_a", "dettaglio": "Livello A INFEASIBLE con soli tagli validi e condizioni necessarie (nucleo minimo, BLOCCO R2)."},
            "gradino": None, "concessioni": [], "tempo_ms": 0, "seme": seme, "protein_g_min": richiesta["protein_g_min"], "giorni": [],
        }
    else:  # ricerca_inconclusa
        out = {
            "versione_formato": 1, "esito": "impossibile", "ricerca_esaurita": False,
            "motivo": {"codice": "ricerca_non_conclusa", "dettaglio": f"{risultato['tentativi']} tentativi, {risultato['tagli']} tagli in {risultato['tempo_s']:.1f}s senza convergere (due_livelli, BLOCCO R2)."},
            "gradino": None, "concessioni": [], "tempo_ms": 0, "seme": seme, "protein_g_min": richiesta["protein_g_min"], "giorni": [],
        }
    out["tempo_ms"] = (time.perf_counter() - inizio) * 1000
    out["tentativi_due_livelli"] = risultato.get("tentativi")
    out["tagli_due_livelli"] = risultato.get("tagli")
    return out


def main():
    blocca_rete()
    try:
        richiesta = json.load(sys.stdin)
        out = esegui(richiesta)
        json.dump(out, sys.stdout, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
        sys.stdout.write("\n")
    except Exception as errore:
        print(f"{type(errore).__name__}: {errore}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
