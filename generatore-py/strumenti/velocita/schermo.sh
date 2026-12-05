#!/bin/zsh
# Uso: schermo.sh <nome> '<json manopole>' [casi...]   (default: 5 lenti + 5 controlli)
nome=$1; cfg=$2; shift 2
if (( $# )); then casi=($@); else casi=(P25-07 P25-10 P25-01 P25-04 P20-07 P06-01 P35-01 P19-07 P11-07 P20-01); fi
aqui=${0:A:h}; repo=${aqui:h:h:h}
M=/Users/matte/Progetti/nutriai-backend/banco/tracce-velocita/misure
echo "$cfg" > $repo/generatore-py/.sperimento.json
rm -rf $M/$nome; mkdir -p $M/$nome
cd $repo && $aqui/corri.sh $M/$nome $casi > $M/$nome.log 2>&1
echo '{}' > $repo/generatore-py/.sperimento.json
python3 $aqui/riassumi.py $M/$nome > $M/$nome.riassunto.txt
cut -c1-110 $M/$nome.riassunto.txt
