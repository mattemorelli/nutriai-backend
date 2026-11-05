"""Vista del solo suggerimento:elimina scelte già vietate,non candidati del modello."""
import copy
from dataclasses import replace
from .metadati import minuti_pasto

def vista_compatibile(w):
 out=copy.copy(w);out.principali_recenti_hint=set(w.profilo.get('principali_recenti',[]))|{rid for rid,score in getattr(w,'storico_pesi',{}).items()if score<0};out.storico_pesi_hint=getattr(w,'storico_pesi',{});out.pasti={};out.voci=[];owned=set(w.profilo.get('attrezzi',[]));all_cook=w.cucina==set(range(1,8))
 for (g,pasto),rows in w.pasti.items():
  kept=[];kind='spuntino'if pasto.startswith('spuntino')else pasto
  budget=w.profilo.get('tempi_pasti',{}).get(str(g),{}).get(kind,minuti_pasto(kind,g,w.profilo))
  for v in rows:
   r=v.ricetta;d=r.riga
   if d.get('_ab_componente'):continue # Il vecchio algoritmo sceglie una sola colazione.
   if not isinstance(d.get('attrezzi'),list)or not set(d['attrezzi'])<=owned:continue
   if g<=5 and d.get('tecnica','semplice')!='semplice':continue
   if any(w.catalogo.foods[i['food_id']].get('free_sugar_g_100g')is None for i in r.ingredienti):continue
   if list(v.fattore.proto.domain)[-1]<500:continue
   minutes=0 if d.get('_ab_pronto_originale')or g not in w.cucina and not r.pronto else d['prep_min']
   if minutes>budget:continue
   # Quando si cucina ogni giorno,la vista può contare il tempo di assemblaggio
   # come gli altri tempi. Non cambia la disponibilità nei giorni senza cucina.
   if all_cook and r.pronto and not d.get('_ab_pronto_originale'):v=replace(v,ricetta=replace(r,pronto=False))
   kept.append(v)
  out.pasti[g,pasto]=kept;out.voci.extend(kept)
 return out

def prepara(w):
 from .suggerimento import prepara as aritmetico
 view=vista_compatibile(w);hint=aritmetico(view,rapido=True)
 w.suggerimento_ab={'voci_viste':len(view.voci),'voci_modello':len(w.voci),'candidati_modello_immutati':True}
 return hint
