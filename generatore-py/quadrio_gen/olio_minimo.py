"""Minimo d'olio e suo inviluppo,con lo stesso valore attivo della regola."""
from fractions import Fraction as F
from . import regole as R

def aggiungi(w,v,g,p,fid):
 m=w.m;proporzionale=sum((F(str(i['grams']))for i in v.ricetta.oli),F(0));den=proporzionale.denominator
 limite=R.OLIO_MINIMO_G*R.SCALA_OLIO*den
 minimo=m.new_int_var(0,limite,f'olio_minimo_{g}_{p}_{fid}')
 m.add_min_equality(minimo,[limite*v.scelta,proporzionale.numerator*v.fattore])
 w.regola('olio_minimo',sum(v.oli.values())*den>=minimo)
 if not w.diagnostica:
  hi=list(v.fattore.proto.domain)[-1];lo=500
  flo=min(limite,proporzionale.numerator*lo);fhi=min(limite,proporzionale.numerator*hi)
  if hi>lo:m.add(sum(v.oli.values())*den*(hi-lo)>=flo*(hi-lo)*v.scelta+(fhi-flo)*(v.fattore-lo*v.scelta))
