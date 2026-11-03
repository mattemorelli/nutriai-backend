import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import pytest

ROOT = Path(__file__).resolve().parents[2]
FOTO = ROOT / "banco/catalogo/2026-11-03-2F.json"


def richiesta(seme=101):
    profilo = next(p for p in json.loads((ROOT / "banco/profili.json").read_text()) if p["id"] == "P01")
    return {"profilo": profilo, "seme": seme, "kcal": 1500, "protein_g_min": 50, "fotografia": str(FOTO), "fotografia_sha256": hashlib.sha256(FOTO.read_bytes()).hexdigest()}


def avvia(req, codice=None):
    args = [sys.executable, "-B"] + (["-c", codice] if codice else ["-m", "quadrio_gen.main"])
    r = subprocess.run(args, input=json.dumps(req), text=True, capture_output=True, cwd=ROOT / "generatore-py", env={"PATH": os.environ["PATH"], "TZ": "Europe/Rome"})
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout)


def controlla(p):
    assert p["esito"] == "piano", p.get("motivo")
    assert p["versione_formato"] == 1 and len(p["giorni"]) == 7
    assert p["tempo_ms"] <= 10000
    foto = json.loads(FOTO.read_bytes())
    pesi = {}
    for i in foto["tabelle"]["dish_ingredients"]["righe"]:
        pesi[i["dish_id"]] = pesi.get(i["dish_id"], 0) + i["grams"]
    for g in p["giorni"]:
        assert 1350 <= g["totali"]["kcal"] <= 1650
        assert [m["tipo"] for m in g["pasti"]].count("colazione") == 1
        for m in g["pasti"]:
            if m["tipo"] in {"pranzo", "cena"}:
                assert m["modello"] in {"piatto_unico", "completo", "secondo_contorno"}
            for d in m["piatti"]:
                assert d["porzione_g"] > 0
                assert sum(i["grammi"] for i in d["ingredienti"]) == pytest.approx(d["porzione_g"], abs=1e-10)
                assert pesi[d["dish_id"]] / 2 <= d["porzione_g"] <= pesi[d["dish_id"]] * 2
                actual = sum(i["grammi"] * i["nutrienti_100g"]["kcal"] / 100 for i in d["ingredienti"])
                assert actual == pytest.approx(d["totali"]["kcal"], abs=1e-8)
    media = sum(g["totali"]["kcal"] for g in p["giorni"]) / 7
    assert 1425 <= media <= 1575


def test_f3_riproducibilita_e_formato_reale():
    a, b, c = avvia(richiesta()), avvia(richiesta()), avvia(richiesta(202))
    for p in [a, b, c]:
        controlla(p)
        del p["tempo_ms"]
    assert a == b
    assert a["giorni"] != c["giorni"]


def test_f5_assenza_letture_giudice_e_rete_bloccata():
    codice = '''
import json,sys,socket,os
from pathlib import Path
from quadrio_gen.main import blocca_rete,esegui
blocca_rete()
try:
    socket.socket()
    raise AssertionError('socket disponibile')
except PermissionError:
    pass
letti=[]
def audit(evento,args):
    if evento=='open' and isinstance(args[0],(str,bytes)):
        p=Path(os.fsdecode(args[0]))
        if p.name in {'soglie.json','criteri.js'}:
            raise PermissionError('lettura giudice proibita')
        letti.append(str(p))
sys.addaudithook(audit)
req=json.load(sys.stdin)
vietato=Path(req['fotografia']).parent.parent/'soglie.json'
try:
    vietato.read_bytes()
    raise AssertionError('audit non attivo')
except PermissionError:
    pass
p=esegui(req)
p['prova_test']={'letture':letti,'ambiente':sorted(os.environ)}
json.dump(p,sys.stdout)
'''
    p = avvia(richiesta(), codice)
    controlla(p)
    assert all(Path(x).name not in {"soglie.json", "criteri.js"} for x in p["prova_test"]["letture"])
    assert set(p["prova_test"]["ambiente"]) <= {"PATH", "TZ", "LC_CTYPE"}


@pytest.mark.parametrize("seme", [0, 2147483648, 4294967295])
def test_semi_uint32_alti_conservano_originale(seme):
    p = avvia(richiesta(seme))
    controlla(p)
    assert p["seme"] == seme
