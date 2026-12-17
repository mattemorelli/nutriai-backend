"""Conteggio esatto delle combinazioni di colazione senza enumerarle."""
from itertools import combinations

def aggiungi(w):
 m=w.m;groups=[]
 for wanted in [('latte','yogurt'),('cereali_colazione','fette_biscottate','biscotti_secchi'),('frutta_fresca',)]:
  groups.append(sorted({v.ricetta.riga['_ab_componente']for v in w.componenti if w.catalogo.classificazione[v.ricetta.riga['_ab_componente']]['gruppo']in wanted}))
 weights={};stride=1
 for group in reversed(groups):
  for index,fid in enumerate(group,1):weights[fid]=index*stride
  stride*=len(group)+1
 codes={}
 for day in w.colazione_catalogo:
  code=m.new_int_var(-7,stride-1,'codice_colazione_'+str(day));codes[day]=code
  m.add(code==sum(weights[v.ricetta.riga['_ab_componente']]*v.scelta for v in w.componenti if v.giorno==day)-day*w.colazione_catalogo[day])
 return limita(m,codes,w.limite_colazioni,w.regola)

def limita(m,codes,maximum,regola):
 """Il codice negativo identifica un giorno senza combinazione componibile."""
 eq={}
 for a,b in combinations(codes,2):
  same=m.new_bool_var(f'colazioni_uguali_{a}_{b}');eq[a,b]=same
  m.add(codes[a]==codes[b]).only_enforce_if(same)
  m.add(codes[a]!=codes[b]).only_enforce_if(same.Not())
 return eq,limita_ripetizioni(eq,maximum,regola)

def limita_ripetizioni(eq,maximum,regola):
 days=sorted({day for pair in eq for day in pair})
 vincoli=[]
 for group in combinations(days,maximum+1):
  first,*others=group
  vincoli.append(regola('varieta_settimanale',sum(eq[first,other]for other in others)<=maximum-1).index)
 return vincoli
