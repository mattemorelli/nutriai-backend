#!/bin/zsh
# Uso: corri.sh <cartella-uscita> <caso> [<caso>...]   con caso = P25-07 (profilo-mese)
# Esegue il coordinatore (TOT_S 60) con tracce dei tempi, un caso alla volta, come il banco.
set -u
out=$1; shift
aqui=${0:A:h}; repo=${aqui:h:h:h}   # .../generatore-py/strumenti/velocita -> repo
for run in "$@"; do
 id=${run%-*} m=${run#*-}
 dest="$out/$run"; mkdir -p "$dest"
 (cd "$repo" && node "$aqui/richiesta.cjs" "$repo" "$aqui/profili-$m.json" "$id" banco/catalogo/2026-12-03-2I.json) > "$dest/richiesta.json"
 cd "$repo/generatore-py"
 rc=0
 PYTHONPATH=. TZ=Europe/Rome ${CORRI_ENV:-} .venv/bin/python -B "$aqui/traccia.py" "$dest/traccia.jsonl" < "$dest/richiesta.json" > "$dest/risultato.json" 2> "$dest/rilancio.log" || rc=$?
 print -r -- "FINE $run ($rc) $(python3 -c "import json;d=json.load(open('$dest/risultato.json'));print(d['esito'],round(d['tempo_ms']/1000,1),[(g['id'],g['status']) for g in d['diagnostica']['gradini_paralleli']])" 2>&1 | tail -1)"
done
