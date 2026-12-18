import hashlib
from pathlib import Path

from quadrio_gen.catalogo import carica

ROOT = Path(__file__).resolve().parents[2]
FOTO_2F = ROOT / 'banco/catalogo/2026-11-03-2F.json'


def carica_fotografia(percorso=FOTO_2F):
    digest = hashlib.sha256(percorso.read_bytes()).hexdigest()
    return carica(percorso, digest)
