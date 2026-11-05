"""Preferenze del solo suggerimento:nessun vincolo o candidato modificato."""
import hashlib

def peso(seme,rid):
 return int.from_bytes(hashlib.sha256(f'{seme}:{rid}'.encode()).digest()[:4],'big')%1_000_001

def applica(w,m,idx):
 recent=set(w.profilo.get('principali_recenti',[]));terms=[]
 for v in w.voci:
  d=v.ricetta.riga
  if v.pasto not in ('pranzo','cena')or d['meal_slot']not in ('primo','secondo')or'proteina_principale'not in(d.get('ruoli_coperti')or[]):continue
  # Pesi per ricetta,non per posizione:il seme cambia il menu,non soltanto l'ordine.
  coeff=peso(w.seme,d['id'])-(100_000_000 if d['id']in recent else 0)
  if any(i['food_id']in w.sgraditi for i in v.ricetta.ingredienti)or w.gruppi_quote[d['id']]in w.gruppi_non_graditi:coeff-=1_000_000_000
  terms.append(coeff*idx[v.scelta.index])
 for x,c in getattr(w,'storico_termini',[]):terms.append(-c*1000*idx[x.index])
 m.maximize(sum(terms))
