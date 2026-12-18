"""Costruzione atomica OFFLINE della 2G; nessun modulo DB importato."""
import argparse,collections,copy,hashlib,json,math,re,sys
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--repo',type=Path,required=True);p.add_argument('--work',type=Path,required=True);a=p.parse_args();R=a.repo;W=a.work
sys.path.insert(0,str(R.resolve()/'generatore-py'))
from quadrio_gen.catalogo import carica
def read(p):return json.loads(p.read_text())
def write(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
source=R/'banco/catalogo/2026-11-03-2F.json';dest=R/'banco/catalogo/2026-11-05-2G.json'
assert not dest.exists(),'Non sovrascrivo una fotografia esistente'
base=read(source);foto=copy.deepcopy(base);tab=foto['tabelle'];foods={f['id']:f for f in tab['foods']['righe']}
it={d['id']for d in tab['dishes']['righe']if 'it'in(d.get('mercati')or[])};assert len(it)==487
grams=collections.Counter()
for i in tab['dish_ingredients']['righe']:
 if i['dish_id']in it:grams[i['food_id']]+=i['grams']
U={str(x['fdcId']):x for x in read(W/'fonti/usda-index.json')};stage=read(R/'generatore-py/fase-A/micronutrienti-staging.json')
fields={'calcium_mg_100g':'1087','iron_mg_100g':'1089','zinc_mg_100g':'1095','folate_ug_dfe_100g':'1190','vitamin_b12_ug_100g':'1178','iodine_ug_100g':'1100','vitamin_d_ug_100g':'1114'}
def find(text,exclude=()):
 xs=[k for k,x in U.items()if text.lower()in x['description'].lower()and not any(e in x['description'].lower()for e in exclude)]
 if not xs:raise ValueError('Scheda USDA non trovata: '+text)
 return xs[0]
def origin(code,nid):
 n=U[code]['nutrients'].get(nid)
 if n and isinstance(n.get('amount'),(int,float)):
  return float(n['amount']),{'fonte':'USDA SR Legacy2018-04','codice_origine':code,'alimento_origine':U[code]['description'],'nutriente_origine':nid,'url':'https://fdc.nal.usda.gov/food-details/'+code+'/nutrients','unita_origine':n['unit']}
 if nid=='1190':
  ns=U[code]['nutrients'];natural=ns.get('1187');acid=ns.get('1186')
  if natural and acid and acid.get('amount')==0:
   return float(natural['amount']),{'fonte':'USDA SR Legacy2018-04','codice_origine':code,'alimento_origine':U[code]['description'],'nutriente_origine':'1187+1186=0','conversione':'1ug folato naturale=1ugDFE;acido folico misurato0','unita_origine':'µg'}
 return None,None

# Categoria e stato prevalgono sempre sulla vicinanza numerica dei valori.
fallback={
 'aceto_vino_it':('172240','Aceto di vino generico, stessa categoria e stato.'),
 'anatra_petto_it':('172410','Petto crudo stimato da anatra solo carne cruda;nessuna scheda cotta.'),
 'couscous_integrale_it':('169699','Couscous integrale secco stimato da couscous generico secco.'),
 'crema_riso_it':('173900','Preparato secco di riso per colazione stimato da cream of rice secca;fortificazione della scheda esplicitamente stimata,non prova del prodotto reale.'),
 'fiocchi_mais_sg_it':('174648','Corn flakes SG stimati da corn flakes generici pronti;micronutrienti come stima,allergeni originali invariati.'),
 'cornflakes_it':('174648','Corn flakes generici pronti;nessuna scelta basata sui valori numerici.'),
 'friselle_it':('174981','Pane biscottato secco stimato da rusk toast,stessa famiglia commerciale e stato secco.'),
 'granchio_it':('174204','Granchio crudo generico stimato da granchio blue crudo,stessa famiglia commerciale.'),
 'kale_it':('168421','Cavolo riccio crudo corrispondente a Kale,raw.'),
 'manzo_magro_arg_it':('170838','Manzo magro crudo stimato da taglio magro bovino crudo;origine geografica non impiegata per inventare valori.'),
 'marmellata_it':('169641','Marmellata composta stimata dalla scheda generica jams and preserves.'),
 'pane_carasau_it':(find('Crackers, matzo, plain'),'Pane carasau cotto e secco stimato da pane croccante secco di frumento;ricetta diversa dichiarata.'),
 'pane_senza_glutine_it':('174100','Pane SG cotto stimato da pane SG a riso,mais,tapioca;scheda composta generica,non da pane di frumento.'),
 'platessa_it':('174196','Platessa cruda stimata da pesci piatti crudi,come autorizzato in chat.'),
 'scalogno_it':('170499','Scalogno crudo corrispondente a Shallots,raw.'),
 'scampi_it':('174208','Scampo crudo stimato da astice crudo,stessa famiglia commerciale dei crostacei decapodi a coda;non da granchio né pesce.'),
 'tacchino_macinato_it':('172850','Tacchino macinato93/7 crudo corrispondente alla scheda USDA93%lean7%fat,raw.'),
 'uvetta_it':('168165','Uvetta generica secca stimata da uvetta scura senza semi.'),
 'vino_bianco_it':(find('Alcoholic beverage, wine, table, white',''.split()),'Vino bianco da tavola stimato da vino bianco generico;varietà non dichiarata.'),
 'vitello_it':(find('Veal, composite of trimmed retail cuts, separable lean only, raw'),'Vitello crudo generico stimato da tagli magri di vitello crudo.'),
 'vitello_magro_it':('172643','Fesa di vitello cruda stimata da top round di vitello crudo,taglio della coscia.'),
 'zucca_delicata_it':('170489','Zucca delicata cruda stimata da zucca invernale cruda,stessa famiglia commerciale.'),
 'baccala_it':('171955','Baccalà ammollato crudo stimato da merluzzo crudo;minerali del prodotto reale possono differire,dato marcato stimato.'),
 'biscotti_secchi_it':('168014','Biscotti secchi stimati da tea biscuits pronti,stessa famiglia commerciale.'),
 'branzino_it':('175142','Branzino crudo stimato da sea bass crudo,stessa famiglia commerciale.'),
 'cinghiale_it':('168230','Cinghiale crudo stimato da suino magro crudo,stessa famiglia Suidae.'),
 'fagioli_cannellini_it':(find('Beans, white, mature seeds, cooked, boiled, without salt'),'Cannellini cotti stimati da fagioli bianchi cotti bolliti senza sale.'),
 'fave_it':('168574','Fave fresche crude corrispondenti a fava,in pod,raw.'),
 'fette_biscottate_it':('174981','Fette biscottate stimate da rusk toast,prodotto secco cotto.'),
 'farina_00_it':('169761','Farina00 secca stimata da farina bianca generica non arricchita.'),
 'funghi_porcini_it':('169251','Porcini freschi crudi stimati da funghi bianchi crudi,stessa famiglia commerciale;specie diversa dichiarata.'),
 'mascarpone_it':(find('Cheese, cream'),'Mascarpone fresco stimato da formaggio fresco cremoso,stessa famiglia commerciale.'),
 'nasello_it':('171955','Nasello crudo stimato da merluzzo crudo,stessa famiglia commerciale dei pesci bianchi.'),
 'orata_it':('175142','Orata cruda stimata da pesce bianco di mare crudo della stessa famiglia commerciale,non da pesce cotto.'),
 'pane_comune_crea':('172818','Pane comune cotto stimato da pane bianco generico;per folati si conserva la fortificazione della fonte come stima dichiarata.'),
 'pane_integrale_it':('172688','Pane integrale cotto stimato da pane integrale generico pronto.'),
 'pangrattato_it':('174925','Pangrattato secco stimato da pane bianco tostato e secco,stessa famiglia commerciale.'),
 'passata_pomodoro_it':(find('Tomato products, canned, puree, without salt added'),'Passata stimata da purea di pomodoro in conserva,stesso stato pronto.'),
 'pasta_integrale_it':('169738','Pasta integrale secca corrispondente a pasta whole-wheat,dry.'),
 'pecorino_it':('171249','Pecorino stagionato stimato da formaggio Romano,stessa famiglia commerciale.'),
 'polenta_it':('171672','Polenta cotta stimata da semola di mais cotta in acqua;per i folati si usa solo la quota naturale della fonte,senza acido folico aggiunto.'),
 'polenta_taragna_it':('169697','Farina di mais secca stimata da farina di mais integrale secca.'),
 'ricotta_it':('170851','Ricotta vaccina fresca stimata da ricotta di latte intero fresca.'),
 'riso_basmati_it':('169756','Basmati secco stimato da riso bianco lungo crudo non arricchito.'),
 'riso_venere_it':('169703','Riso Venere secco stimato da riso integrale lungo crudo;cultivar diversa dichiarata.'),
 'rombo_it':('174196','Rombo crudo stimato da pesci piatti crudi.'),
 'salvia_it':(find('Basil, fresh'),'Salvia fresca stimata da erba aromatica fresca;non da salvia secca.'),
 'maggiorana_it':('172232','Maggiorana fresca stimata da basilico fresco,stessa famiglia commerciale di erbe aromatiche fresche.'),
 'sardine_it':('174182','Sardina fresca cruda stimata da acciuga europea cruda,piccolo pesce azzurro;non da sardina in scatola con lische.'),
 'savoiardi_it':('172821','Savoiardi cotti corrispondenti alla famiglia ladyfingers.'),
 'scarola_it':('168412','Scarola cruda stimata da indivia cruda,stessa famiglia commerciale.'),
 'vongole_it':('174214','Vongole crude corrispondenti a clam,mixed species,raw.'),
}
# Componenti dichiarati: le percentuali sono una STIMA del composto,non una
# dichiarazione sulla ricetta commerciale. Nessun nutriente ignoto diventa0.
mixes={'frutti_bosco_it':[('167755',1/3),('171711',1/3),('173946',1/3)],'latte_mandorla_it':[('170567',.03)],'latte_soia_it':[('172446',1)],'yogurt_soia_it':[('172446',1)]}
for fid,row in stage.items():
 for field,nid in fields.items():
  replace=fid in {'latte_soia_it','yogurt_soia_it','latte_mandorla_it'}
  if row['valori'].get(field)is not None and not replace:continue
  v=None;pr=None
  if fid in mixes:
   terms=[(q,origin(c,nid),c)for c,q in mixes[fid]]
   if all(x[1][0]is not None for x in terms):
    v=sum(q*x[0]for q,x,c in terms);pr={'fonte':'USDA SR Legacy,media componenti dichiarata','componenti':[dict(peso_frazione=q,**x[1])for q,x,c in terms],'codice_origine':'+'.join(c for q,x,c in terms),'alimento_origine':'+'.join(U[c]['description']for q,x,c in terms),'motivazione':'Miscela in parti uguali di bacche fresche.'if fid=='frutti_bosco_it'else'Alternativa vegetale NON arricchita:3%mandorle e97%acqua per bevanda mandorla;soia da scheda non arricchita,fermentazione stimata senza accredito di fortificazione.'}
  elif fid in fallback:
   code,reason=fallback[fid];v,pr=origin(code,'1187'if fid=='polenta_it'and nid=='1190'else nid)
   if pr:pr['motivazione']=reason
  if v is not None:
   pr['stimato']=True;row['valori'][field]=v;row['provenienza'][field]=pr;row['mancanti'].pop(field,None)
  elif replace:row['valori'][field]=None;row['provenienza'].pop(field,None)
  row['valori'][field+'_stimato']=bool(pr and v is not None)

classes=carica(source,sha(source)).classificazione;cats=collections.defaultdict(set)
for c in tab['categorie_alimenti']['righe']:cats[c['food_id']].add(c['categoria'])
leaf=re.compile(r'spinac|biet|cicori|scarol|indivi|valerian|rucol|cavol|kale|crescione',re.I)
critical_groups={'carne_rossa','carne_bianca','pesce_fresco','pesce_conservato','crostacei_molluschi','legumi','farina_legumi','tofu_tempeh','formaggio_leggero','formaggio_grasso','latte','yogurt','pasta_riso','pane','farine_cereali','polenta','cereali_colazione','fette_biscottate','biscotti_secchi'}
total=sum(grams.values());mandatory={fid for fid,g in grams.items()if g>=total*.01 or classes[fid]['gruppo']in critical_groups or leaf.search(foods[fid].get('name_it')or'')}
coverage={}
for field in list(fields)[:4]:
 known={fid for fid in grams if stage[fid]['valori'].get(field)is not None};missing=mandatory-known
 pct=100*sum(grams[fid]for fid in known)/total
 coverage[field]={'grammi_totali':total,'grammi_noti':sum(grams[fid]for fid in known),'percentuale_grammi':pct,'alimenti_noti':len(known),'alimenti_totali':len(grams),'alimenti_obbligatori':len(mandatory),'obbligatori_mancanti':sorted(missing),'stato':'obbligatorio'if pct>=95 and not missing else'solo_misurato_con_avviso','grammi_mancanti_per_alimento':{fid:grams[fid]for fid in grams if fid not in known}}

for fid,f in foods.items():
 s=stage.get(fid)
 for field in [*fields,'epa_dha_mg_100g']:
  f[field]=s['valori'].get(field)if s else None
  pr=(s or{}).get('provenienza',{}).get(field)
  f[field+'_stimato']=bool(pr and pr.get('stimato'))
 f['micronutrienti_fonti']=copy.deepcopy(s['provenienza'])if s else{}
 gr=classes[fid]['gruppo'];name=(f.get('name_it')or f['name']).lower()
 # Zuccheri liberi: tetto prudente per dolci composti; latte bianco/frutta
 # intera a0 secondo la definizione,non secondo una mancanza di dati.
 sweet=gr in {'pane','fette_biscottate','cereali_colazione','miele','zucchero','marmellata','cioccolato','biscotti_secchi'}or bool(re.search(r'succo|sciropp|gelato|savoiard|torta|biscott|cornett|muffin|cola|tonica|energy drink',name))
 plain=gr in {'frutta_fresca','latte','yogurt'}and not sweet
 f['free_sugar_g_100g']=(float(f['sugar_100g'])if f['sugar_100g']is not None else None)if sweet else 0. if plain or gr not in {'cereali_colazione'}else float(f['sugar_100g'])
 f['free_sugar_g_100g_stimato']=bool(sweet or gr=='cereali_colazione')
 f['free_sugar_fonte']={'fonte':'OMS definizione;regola progetto5novembre2026','metodo':'100%zuccheri totali come limite prudente per composti dolci;frutta intera,latte e yogurt bianco0;altri senza zuccheri aggiunti dichiarati0.','precisazione':'Stima di zuccheri liberi,non analisi degli ingredienti di ogni prodotto.'}
 f['componente_colazione']=gr in {'latte','yogurt','cereali_colazione','fette_biscottate','biscotti_secchi','frutta_fresca'}or fid in {'gallette_riso_it','crema_riso_it','latte_mandorla_it','latte_soia_it','yogurt_soia_it'}

equipment={'forno':r'forno|\boven\b|\bbake\b|inforn|\broast\b','frullatore':r'frull|\bblender\b|\bblend\b|\bpur[eé]e\b','mixer':r'\bmixer\b|food processor|robot da cucina','piastra':r'piastra|griglia|\bgrill\b','microonde':r'microonde|microwave','friggitrice':r'friggitrice|air.fry','vaporiera':r'vaporiera|steamer|steam basket|cestello.*vapore','pressione':r'pressione|pressure cook'}
hot=re.compile(r'\b(?:cuoc|cuoci|cuocere|boll|less|frig|rosol|tosta|inforn|scalda|grigl|cook|boil|bake|fry|roast|heat|toast|sear|saut[eé]|simmer)\w*',re.I)
dubbi=[];breakfast=[]
for d in tab['dishes']['righe']:
 text=' '.join([d['name'],*map(str,d.get('steps')or[]),*map(str,d.get('steps_en')or[])])
 clean=re.sub(r'forno\s+a\s+microonde','microonde',text,flags=re.I)
 tags=[k for k,pat in equipment.items()if re.search(pat,clean,re.I)]
 d['attrezzi']=tags;d['attrezzi_stimato']=True
 # I passaggi per preriscaldare sono cottura;un alimento in scatola non lo è.
 steps=' '.join(map(str,(d.get('steps')or[])+(d.get('steps_en')or[])))
 fs=[foods[i['food_id']]for i in tab['dish_ingredients']['righe']if i['dish_id']==d['id']]
 unsafe_raw=any(classes[f['id']]['gruppo']in {'carne_bianca','carne_rossa','pesce_fresco','uova','pasta_riso','farine_cereali','farina_legumi'}and f.get('stato')=='crudo'and not re.search(r'scatola|canned|cotto|cooked|affumicat',f.get('name_it')or f['name'],re.I)for f in fs)
 d['freddo']=bool(d.get('prep_min',999)<=10 and not hot.search(steps)and not unsafe_raw and not tags and not re.search(r'forno|padella|pentola|griglia',d['name'],re.I));d['freddo_stimato']=True
 doubt=(not tags and not hot.search(steps)and not d['freddo'])or re.search(r'\bor\b|oppure|in alternativa',steps,re.I)
 d['attrezzi_da_controllare']=bool(doubt)
 if doubt and d['id']in it:dubbi.append({'dish_id':d['id'],'nome':d['name'],'attrezzi':tags,'freddo':d['freddo'],'motivo':'Nessun attrezzo esplicito oppure alternative nei passi;fornelli/pentole impliciti.'})
for fid,f in foods.items():
 if f['componente_colazione']:breakfast.append({'food_id':fid,'nome':f.get('name_it'),'gruppo':classes[fid]['gruppo'],'allergeni':sorted(cats[fid]),'diete':[diet for diet,excluded in {'onnivoro':set(),'pescetariano':{'carne_rossa','carne_bianca','maiale'},'vegetariano':{'carne_rossa','carne_bianca','maiale','pesce','crostacei','molluschi'},'vegano':{'carne_rossa','carne_bianca','maiale','pesce','crostacei','molluschi','latticini','lattosio','uova'}}.items()if not cats[fid]&excluded]})
for name,t in tab.items():
 t['colonne']=list(t['righe'][0])if t['righe']else t['colonne'];t['conteggio']=len(t['righe'])
foto['versione_formato']=1;foto['etichetta']='2G';foto['origine_offline']={'base':str(source.relative_to(R)),'sha256':sha(source),'database_modificato':False,'decisione':'Matteo5novembre2026:nessuna scritturaDB','copertura_micronutrienti':coverage}
backup=R/'banco/backup/catalogo-pre-2G-offline.json';assert not backup.exists();write(backup,base)
temp=dest.with_suffix('.tmp');write(temp,foto)
# Verifica indipendente di ogni campo preesistente e di ogni riga.
after=read(temp)
for name,t in base['tabelle'].items():
 for before,post in zip(t['righe'],after['tabelle'][name]['righe']):
  assert all(post[k]==v for k,v in before.items()),(name,before.get('id'))
 assert len(t['righe'])==len(after['tabelle'][name]['righe'])
temp.replace(dest)
A=R/'generatore-py/fase-A';write(A/'micronutrienti-staging-notte.json',stage);write(A/'copertura-micronutrienti-notte.json',coverage);write(A/'colazione-componenti.json',breakfast);write(A/'attrezzi-da-controllare.json',dubbi)
write(R/'banco/backup/verifica-2G-offline.json',{'base_sha256':sha(source),'backup_sha256':sha(backup),'nuova_sha256':sha(dest),'verifica_riga_per_riga_campi_preesistenti':True,'database_modificato':False,'tabelle':{k:len(t['righe'])for k,t in tab.items()}})
def mdlist(rows,cols):return '\n'.join(['| '+' | '.join(cols)+' |','| '+' | '.join('---'for _ in cols)+' |']+['| '+' | '.join(str(x.get(k,'')).replace('|','/')for k in cols)+' |'for x in rows])+'\n'
(A/'attrezzi-da-controllare.md').write_text('# Attrezzi e freddo: casi da controllare\n\nInferenze automatiche marcate stimate;fornelli/pentole impliciti come prototipo.\n\n'+mdlist(dubbi,['dish_id','nome','attrezzi','freddo','motivo']))
(A/'colazione.md').write_text('# Componenti colazione disponibili\n\nNessun alimento inventato. Alternative vegetali non arricchite;accessori miele/marmellata con tetto,non componenti obbligatori. Le diete si basano sulle categorie esistenti.\n\n'+mdlist(breakfast,['food_id','nome','gruppo','allergeni','diete']))
with(R/'generatore-py/resoconti/decisioni-notte.md').open('a')as f:
 f.write('| PARTE1.1 / alternative vegetali | Fortificazione non documentata | Usare valori fortificati oppure stima prudente | Soia da172446 non arricchita;mandorla3%+acqua97%;yogurt soia stimato da base soia non arricchita | Nessun credito di calcio da fortificazione non dichiarata;flag e motivazione per campo |\n')
 for k,c in coverage.items():
  if c['stato']!='obbligatorio':f.write(f'| PARTE1.1 / {k} | Copertura{c["percentuale_grammi"]:.3f}%,obbligatori mancanti{c["obbligatori_mancanti"]} | Bloccare o degradare solo il nutriente | Solo misurato con avviso | Regola notturna esplicita;altri nutrienti invariati |\n')
print(json.dumps({'fotografia':str(dest),'copertura':coverage,'componenti_colazione':len(breakfast),'dubbi_attrezzi':len(dubbi)},ensure_ascii=False,indent=2))
