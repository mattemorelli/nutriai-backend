"""Interpretazione prudente del brief:frutta fresca e verdure,senza succhi.

Non cambia la fotografia o le categorie allergeniche. I pelati interi
conservati nel proprio succo restano verdura:si usa il nome italiano
principale,non una parola della descrizione del liquido di governo.
"""
import re

def succo(food):
 name=(food.get('name_it')or food.get('name')or'').split(',')[0]
 return bool(re.search(r'\b(succo|succhi|juice)\b',name,re.I))

def frutta_verdura(food,gruppo):
 return gruppo in('verdura','frutta_fresca')and not succo(food)
