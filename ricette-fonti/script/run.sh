#!/bin/bash
# Riproduce tutto. Uso: bash ricette-fonti/script/run.sh   (dalla radice del repo)
# Il database si legge una sola volta (solo SELECT) per fare lo snapshot degli alimenti.
set -e
B="$(cd "$(dirname "$0")/.." && pwd)"
U="Mozilla/5.0 (research-client)"
mkdir -p "$B/grezzi/zen-granita" "$B/grezzi/gut-59047" "$B/grezzi/gut-65179" "$B/grezzi/gut-51857"
[ -f "$B/grezzi/zen-granita/granita.rar" ] || { curl -sA "$U" -o "$B/grezzi/zen-granita/granita.rar" "https://zenodo.org/api/records/21068569/files/italian%20gastronomic%20recipes%20dataset.rar/content"; mkdir -p "$B/grezzi/zen-granita/x"; bsdtar -xf "$B/grezzi/zen-granita/granita.rar" -C "$B/grezzi/zen-granita/x"; }
[ -f "$B/grezzi/gut-59047/artusi.txt" ] || curl -sLA "$U" -o "$B/grezzi/gut-59047/artusi.txt" https://www.gutenberg.org/cache/epub/59047/pg59047.txt
[ -f "$B/grezzi/gut-65179/t.txt" ] || curl -sLA "$U" -o "$B/grezzi/gut-65179/t.txt" https://www.gutenberg.org/cache/epub/65179/pg65179.txt
[ -f "$B/grezzi/gut-51857/t.txt" ] || curl -sLA "$U" -o "$B/grezzi/gut-51857/t.txt" https://www.gutenberg.org/cache/epub/51857/pg51857.txt
# snapshot alimenti Quadrio (gia' in dati/foods-quadrio-snapshot.json; per rifarlo:)
#   node db.js "select id, coalesce(name_it,name) as n from foods order by id" > ricette-fonti/dati/foods-quadrio-snapshot.json
F="$B/dati/foods-quadrio-snapshot.json"
python3 -I "$B/script/estrai.py" "$B"
python3 -I "$B/script/collega.py" "$B" "$F"
python3 -I "$B/script/conta.py" "$B" "$F"
python3 -I "$B/script/menu.py" "$B" "$F"
# il controllo a campione e' manuale: campiona.py <base> <seme> <round>, poi giudica.py
