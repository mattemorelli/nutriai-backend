"""Fotografia locale verificata e classificazione offline; nessun accesso al giudice."""
from dataclasses import dataclass
from fractions import Fraction
import hashlib,json,math
from pathlib import Path
from . import regole as R

CAMPI={'kcal':'kcal_100g','proteine_g':'protein_100g','saturi_g':'sat_fat_100g','sale_g':'salt_100g','fibra_g':'fibre_100g'}
PANE_SENZA_GLUTINE_CONTORNO = '950107bb-00a2-4b6b-9983-b01e4f8c779e'
PANE_SENZA_GLUTINE_SPUNTINO = 'c5f5ece7-1ad9-51cf-b400-27ab28557479'


def ricette_riservate(profilo):
    esclude_glutine = any(
        v.get('categoria') == 'glutine'
        and (v.get('tipo'), v.get('severita')) != ('non_gradito', 'preferibile')
        for v in profilo.get('vincoli', [])
    )
    return set() if esclude_glutine else {PANE_SENZA_GLUTINE_CONTORNO, PANE_SENZA_GLUTINE_SPUNTINO}


def canonica_categoria(c):
    """Codice categoria di un vincolo: accetta anche il nome dell'allergene ('latte', 'frutta a guscio')."""
    if not isinstance(c,str):return c
    k=' '.join(c.casefold().replace('_',' ').replace('-',' ').split())
    return R.ALIAS_VINCOLO.get(k,c)


def numero(x,contesto):
    if isinstance(x,bool) or not isinstance(x,(int,float)) or not math.isfinite(x) or x<0:raise ValueError('Numero mancante o non valido: '+contesto)
    return Fraction(str(x))

@dataclass(frozen=True)
class Ricetta:
    riga:dict
    ingredienti:tuple
    peso:Fraction
    kcal_grammo:Fraction
    pronto:bool
    gruppo_proteico:str|None
    gruppo_contorno:str|None
    nutrienti_base:dict
    oli:tuple

class Catalogo:
    def __init__(self,fotografia,classificazione):
        if classificazione is None:
            raise TypeError('classificazione obbligatoria')
        self.fotografia=fotografia;tab=fotografia['tabelle']
        self.foods={f['id']:f for f in tab['foods']['righe']}
        self.ricette_non_verificabili=[];esclusi_dati=set()
        for fid,f in self.foods.items():
            if f.get('escluso_dati_non_verificabili')is not True:continue
            reasons=f.get('macro_non_verificabili')
            missing={field for field in CAMPI.values()if f.get(field)is None}
            if not isinstance(reasons,dict)or not reasons or set(reasons)!=missing or not missing or any(not isinstance(v,dict)or not v.get('motivazione')for v in reasons.values()):raise ValueError('Esclusione dati non giustificata:'+fid)
            esclusi_dati.add(fid)
        self.classificazione=classificazione
        self.categorie_note={c['codice'] for c in tab.get('categorie',{}).get('righe',[])}
        self.categorie={}
        for c in tab['categorie_alimenti']['righe']:self.categorie.setdefault(c['food_id'],[]).append(c['categoria'])
        ingredienti={}
        for i in tab['dish_ingredients']['righe']:ingredienti.setdefault(i['dish_id'],[]).append(i)
        self.ricette=[]
        from .metadati import pronto,gruppo_proteico
        for d in sorted(tab['dishes']['righe'],key=lambda r:r['id']):
            if d['meal_slot'] not in {'colazione','primo','secondo','contorno','spuntino'}:continue
            righe=ingredienti.get(d['id'])
            if not righe:raise ValueError('Ricetta senza ingredienti: '+d['id'])
            bad={i['food_id']for i in righe}&esclusi_dati
            if bad:
                self.ricette_non_verificabili.append({'dish_id':d['id'],'nome':d['name'],'alimenti':{fid:self.foods[fid]['macro_non_verificabili']for fid in sorted(bad)}})
                continue
            peso=Fraction(0);nut={k:Fraction(0) for k in CAMPI};oli=[]
            for i in righe:
                g=numero(i['grams'],i['food_id']+'.grams');f=self.foods[i['food_id']]
                for k,c in CAMPI.items():nut[k]+=g*numero(f.get(c),f['id']+'.'+c)/100
                peso+=g
                if i['food_id'] not in self.classificazione:raise ValueError('Classificazione mancante: '+i['food_id'])
                if self.classificazione[i['food_id']]['gruppo']=='olio':oli.append(i)
            if peso<=0:raise ValueError('Peso ricetta nullo: '+d['id'])
            numero(d.get('prep_min'),d['id']+'.prep_min')
            gruppi={self.classificazione[i['food_id']]['gruppo'] for i in righe}
            ruoli=set(d.get('ruoli_coperti') or [])
            contorno='pane' if 'pane' in gruppi else 'base' if 'base_amidacea' in ruoli else 'verdura' if 'verdura' in ruoli else None
            self.ricette.append(Ricetta(d,tuple(righe),peso,nut['kcal']/peso,pronto(d,righe,self),gruppo_proteico(righe,self),contorno,nut,tuple(oli)))

    def vietati(self,profilo):
        dieta=profilo.get('dieta','onnivoro');cats=set(R.DIETE.get(dieta,[]));food=set(R.FOOD_DIETA.get(dieta,[]))
        for v in profilo.get('vincoli',[]):
            if v.get('tipo')=='non_gradito' and v.get('severita')=='preferibile':continue
            if bool(v.get('alimento'))==bool(v.get('categoria')):raise ValueError('Vincolo assoluto senza riferimento univoco')
            if v.get('alimento'):
                if v['alimento'] not in self.foods:raise ValueError('Alimento escluso sconosciuto')
                food.add(v['alimento'])
            else:
                c=canonica_categoria(v['categoria'])
                # Una categoria che esiste ma non ha alimenti nella fotografia (arachidi, lupini, carne processata)
                # non esclude nulla: nessun piano puo' violarla. Una categoria sconosciuta resta un errore.
                if not any(c in cc for cc in self.categorie.values()) and c not in self.categorie_note:raise ValueError('Categoria esclusa vuota: '+c)
                cats.add(c)
        cats|={c2 for c in list(cats) for c2 in R.CONTENUTE.get(c,[])}
        return food|{f for f,cc in self.categorie.items() if cats.intersection(cc)}

    def vincoli_senza_alimenti(self,profilo):
        """Categorie escluse dall'utente che non hanno alimenti nella fotografia: vincolo valido, nulla da togliere."""
        out=set()
        for v in profilo.get('vincoli',[]):
            if v.get('tipo')=='non_gradito' and v.get('severita')=='preferibile':continue
            c=canonica_categoria(v.get('categoria'))
            if c and not v.get('alimento') and not any(c in cc for cc in self.categorie.values()):out.add(c)
        return sorted(out)

    def ammesse(self,profilo):
        vietati=self.vietati(profilo)
        riservate=ricette_riservate(profilo)
        return [r for r in self.ricette if r.riga['id'] not in riservate and 'it' in (r.riga.get('mercati') or []) and (r.riga['paese']=='italia' or r.riga['paese'] in R.GENERICI and r.riga['profilo']=='neutro') and not any(i['food_id'] in vietati for i in r.ingredienti)]

def carica(percorso,sha256):
    if not isinstance(sha256,str) or len(sha256)!=64:raise ValueError('SHA-256 obbligatorio')
    raw=Path(percorso).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=sha256:raise ValueError('SHA-256 della fotografia non corrispondente')
    file_classificazione=Path(__file__).parents[1]/'dati'/('classificazione-'+sha256+'.json')
    try:
        dati=json.loads(file_classificazione.read_text())
    except FileNotFoundError as e:
        raise FileNotFoundError(f'Classificazione mancante: {file_classificazione}') from e
    if dati['fotografia_sha256']!=sha256:raise ValueError('Classificazione di una fotografia diversa')
    catalogo = Catalogo(json.loads(raw), dati['alimenti'])
    # Gli strumenti offline conservano anche i metadati della classificazione.
    catalogo.documento_classificazione = dati
    return catalogo
