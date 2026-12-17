"""Capacità necessaria dei pasti senza cucina e senza avanzi ancora validi."""
from . import regole as R

def aggiungi(w):
 preparazioni={g for g,p in w.pasti if g in w.cucina and p in ("pranzo","cena")}
 late={g for g in range(1,8)if g not in w.cucina and not any(a in preparazioni for a in range(max(1,g-R.AVANZO_GIORNI),g))}
 required=sum(1 for g,p in w.pasti if g in late and p in('pranzo','cena'))
 if not required:return None
 mains=[r for r in w.catalogo.ricette if r.pronto and'proteina_principale'in(r.riga.get('ruoli_coperti')or[])and(r.riga['meal_slot']=='secondo'or r.riga['meal_slot']=='primo'and'base_amidacea'in(r.riga.get('ruoli_coperti')or[]))]
 all_ready={r.riga['id']for r in mains}
 ready={r.riga['id']for r in mains if'it'in(r.riga.get('mercati')or[])and(r.riga['paese']=='italia'or r.riga['paese']in R.GENERICI and r.riga['profilo']=='neutro')}
 capacity=len(ready)*R.RIPETIZIONI_PRINCIPALI;global_capacity=len(all_ready)*R.RIPETIZIONI_PRINCIPALI;premises=[]
 if required>global_capacity:premises=['avanzi_giorni_senza_cucina','ripetizioni']
 elif required>capacity:premises=['solo_italia','avanzi_giorni_senza_cucina','ripetizioni']
 if premises:w.conseguenza(premises,False)
 return {'giorni_senza_preparazioni_valide':sorted(late),'pasti_principali_richiesti':required,'capacita_massima_pronti_italiani':capacity,'capacita_massima_pronti_catalogo':global_capacity,'dish_id_pronti':sorted(ready),'contraddizione':bool(premises),'premesse':premises}
