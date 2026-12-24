"""Calendario settimanale dei tre pasti principali, da lunedì (1) a domenica (7)."""
import json
from collections.abc import Mapping
from fractions import Fraction
from dataclasses import dataclass, replace
from pathlib import Path
from types import MappingProxyType

from .metadati import pranzo_fuori_il

GIORNI = tuple(range(1, 8))
FLAG_SPUNTINI_PASTI_SCELTI = '_spuntini_pasti_scelti'
FLAG_QUOTA_MINIMA = '_quota_minima'
PASTI = ("colazione", "pranzo", "cena")
FASCE_QUOTE = json.loads((Path(__file__).parents[1] / 'dati/quote-pasti.json').read_text())['fasce']
SCELTE = {
    "tutti": PASTI,
    "pranzo_e_cena": ("pranzo", "cena"),
    "solo_colazione": ("colazione",),
    "solo_pranzo": ("pranzo",),
    "solo_cena": ("cena",),
}
STATI = ("a_casa", "da_portare", "fuori", "non_richiesto", "libero")


def percentuali_pasti(kcal, minima=False):
    """Parte delle kcal di ogni pasto, misurata nelle settimane complete della stessa fascia."""
    if isinstance(kcal, bool) or kcal is None:
        raise ValueError("Per la quota dei pasti servono le kcal del profilo")
    kcal = Fraction(str(kcal))
    fascia = next(f for f in FASCE_QUOTE if kcal < f.get('kcal_sotto', kcal + 1)
                  and kcal <= f.get('kcal_fino_a', kcal))
    return fascia['minima' if minima else 'centrale']


def genera_piatti(stato: str) -> bool:
    if stato not in STATI:
        raise ValueError(f"Stato sconosciuto: {stato!r}")
    return stato in ("a_casa", "da_portare")


def _giorni(valori):
    if (not isinstance(valori, (list, tuple))
            or any(type(g) is not int or g not in GIORNI for g in valori)
            or len(set(valori)) != len(valori)):
        raise ValueError(f"Elenco giorni non valido: {valori!r}")
    return tuple(valori)


@dataclass(frozen=True)
class Calendario:
    stati: Mapping[int, Mapping[str, str]]
    giorni_cucina: tuple[int, ...] = GIORNI
    scelta: str = "tutti"
    # suggerimento.py legge anche il booleano originale del banco per ordinare i pasti.
    _pranzo_fuori_banco: bool | None = None
    # Servono solo quando manca qualche pasto: la quota dipende dalla fascia di calorie.
    kcal: object = None
    quota_minima: bool = False
    senza_spuntini: bool = False

    def __post_init__(self):
        if not isinstance(self.scelta, str) or self.scelta not in SCELTE:
            raise ValueError(f"Scelta sconosciuta: {self.scelta!r}")
        if (not isinstance(self.stati, Mapping) or self.stati.keys() != set(GIORNI)
                or any(type(g) is not int for g in self.stati)):
            raise ValueError("Il calendario deve contenere i giorni da 1 a 7")
        settimana = {}
        for g, pasti in self.stati.items():
            if not isinstance(pasti, Mapping) or pasti.keys() != set(PASTI):
                raise ValueError(f"Pasti non validi per il giorno {g}")
            giorno = {}
            for p, stato in pasti.items():
                if stato not in STATI:
                    raise ValueError(f"Stato sconosciuto per {g}, {p}: {stato!r}")
                if stato == "libero" and p not in SCELTE[self.scelta]:
                    raise ValueError(f"PASTO_NON_RICHIESTO: {p} del giorno {g} non fa parte dei pasti scelti.")
                giorno[p] = stato if p in SCELTE[self.scelta] else "non_richiesto"
            settimana[g] = MappingProxyType(giorno)
        object.__setattr__(self, "stati", MappingProxyType(settimana))
        object.__setattr__(self, "giorni_cucina", _giorni(self.giorni_cucina))

    def pasti_richiesti(self, giorno: int) -> tuple[str, ...]:
        if type(giorno) is not int or giorno not in GIORNI:
            raise ValueError(f"Giorno non valido: {giorno!r}")
        return tuple(p for p in PASTI if genera_piatti(self.stati[giorno][p]))

    def quota_pasto(self, pasto) -> Fraction:
        """Parte del fabbisogno giornaliero affidata a un pasto principale o agli «spuntini»."""
        parti = percentuali_pasti(self.kcal, self.quota_minima)
        if self.scelta == 'tutti' and self.senza_spuntini:
            return Fraction(0 if pasto == 'spuntini' else parti[pasto], sum(parti[p] for p in PASTI))
        return Fraction(parti[pasto], 100)

    def quota_kcal(self, giorno: int) -> float:
        """Frazione del fabbisogno giornaliero da coprire, da 0 a 1."""
        return float(self.quota(giorno))

    def come_dict(self):
        return {'scelta': self.scelta, 'giorni_cucina': list(self.giorni_cucina),
                'stati': {str(g): dict(self.stati[g]) for g in GIORNI}}

    def quota(self, giorno):
        richiesti = self.pasti_richiesti(giorno)
        if not richiesti or len(richiesti) == len(PASTI):
            return Fraction(bool(richiesti))
        # Con «tutti» il piano contiene anche gli spuntini. Con i pasti scelti restano alla persona.
        return sum(self.quota_pasto(p) for p in richiesti) + (
            self.quota_pasto('spuntini') if self.scelta == 'tutti' else 0)

    @property
    def D(self):
        return sum(self.quota(g) for g in GIORNI)

    @property
    def N(self):
        return sum(p != 'colazione' for g in GIORNI for p in self.pasti_richiesti(g))

    @property
    def parziale(self):
        return self.D != 7

    @property
    def ha_sgarri(self):
        return any('libero' in pasti.values() for pasti in self.stati.values())

    def copertura(self, kcal):
        if self.kcal is None:
            return replace(self, kcal=kcal).copertura(kcal)
        giorni = []
        stati = ('fuori', 'non_richiesto', 'da_portare')
        if self.ha_sgarri:
            stati += ('libero',)
        for g in GIORNI:
            giorno = {'giorno': g, 'richiesti': list(self.pasti_richiesti(g)),
                      'quota': float(self.quota(g))}
            for stato in stati:
                giorno[stato] = [p for p in PASTI if self.stati[g][p] == stato]
            giorni.append(giorno)
        out = {'scelta': self.scelta, 'D': float(self.D), 'N': self.N,
               'target_coperto_kcal': float(Fraction(str(kcal)) * self.D), 'giorni': giorni}
        if self.parziale:
            self._spiega(out, Fraction(str(kcal)))
        return out

    def _spiega(self, out, kcal):
        """Dice quante kcal coprono i pasti del piano e quante restano per il resto della giornata."""
        out['quota_pasti'] = 'minima' if self.quota_minima else 'centrale'
        for giorno in out['giorni']:
            quota = self.quota(giorno['giorno'])
            giorno.update(kcal_pasti_scelti=float(kcal*quota), kcal_resto_giornata=float(kcal*(1-quota)))
        quote = [q for g in GIORNI if (q := self.quota(g))]
        if not quote:
            return
        coperte = round(kcal*sum(quote)/len(quote)/10)*10
        resto = max(0, round(kcal/10)*10 - coperte)
        media, average = (' in media', ' on average') if len(set(quote)) > 1 else ('', '')
        out['frase'] = (f'I pasti di questo piano coprono{media} circa {coperte} kcal al giorno. '
                        f'Per il resto della giornata ne restano circa {resto}.')
        out['frase_en'] = (f'The meals in this plan cover{average} about {coperte} kcal a day. '
                           f'About {resto} kcal are left for the rest of the day.')

    def campi_profilo(self) -> dict:
        """Il profilo attuale rappresenta solo trasporto del pranzo e giorni di cucina."""
        giorni = [g for g in GIORNI if self.stati[g]["pranzo"] == "da_portare"]
        flag = self._pranzo_fuori_banco
        return {
            "pranzo_fuori_giorni": giorni,
            "pranzo_fuori": bool(giorni) if flag is None else flag,
            "giorni_cucina": list(self.giorni_cucina),
        }


def _settimana(pranzi_da_portare):
    return {
        g: {"colazione": "a_casa", "cena": "a_casa",
            "pranzo": "da_portare" if g in pranzi_da_portare else "a_casa"}
        for g in GIORNI
    }


def da_dati_vecchi(pasti_casa, cook_days, lunch_away, *, scelta="tutti") -> Calendario:
    cucina = GIORNI if cook_days is None else _giorni(cook_days) or GIORNI
    if pasti_casa is None:
        if lunch_away is not None and not isinstance(lunch_away, bool):
            raise ValueError("lunch_away deve essere booleano o nullo")
        pranzi = GIORNI if lunch_away else ()
    else:
        if not isinstance(pasti_casa, dict) or pasti_casa.keys() != set(map(str, GIORNI)):
            raise ValueError("pasti_casa deve contenere le chiavi da '1' a '7'")
        for g, riga in pasti_casa.items():
            if (not isinstance(riga, dict) or riga.keys() != {"pranzo", "cena"}
                    or not all(isinstance(v, bool) for v in riga.values())):
                raise ValueError(f"pasti_casa non valido per il giorno {g}")
        pranzi = [g for g in GIORNI if not pasti_casa[str(g)]["pranzo"]]
        # Una cena falsa toglie la cucina, ma la cena resta nel piano.
        cucina = tuple(g for g in cucina if pasti_casa[str(g)]["cena"])
    return Calendario(_settimana(pranzi), cucina, scelta)


def da_profilo_banco(profilo, *, scelta="tutti") -> Calendario:
    if not isinstance(profilo, Mapping):
        raise ValueError("Profilo non valido")
    flag = profilo.get("pranzo_fuori", False)
    if not isinstance(flag, bool):
        raise ValueError("pranzo_fuori deve essere booleano")
    if profilo.get("pranzo_fuori_giorni") is not None:
        _giorni(profilo["pranzo_fuori_giorni"])
    elif "pranzo_fuori" not in profilo:
        raise ValueError("Manca pranzo_fuori")
    pranzi = [g for g in GIORNI if pranzo_fuori_il(profilo, g)]
    return Calendario(_settimana(pranzi), profilo.get("giorni_cucina", GIORNI), scelta, flag, **_quote(profilo))


def _quote(profilo):
    return {'kcal': profilo.get('kcal'), 'quota_minima': profilo.get(FLAG_QUOTA_MINIMA) is True,
            'senza_spuntini': profilo.get('numero_spuntini') == 0}


def con_quota_del_piano(profilo, piano):
    """Le modifiche tengono la quota, centrale o minima, con cui il piano è nato."""
    profilo = {k: v for k, v in profilo.items() if k != FLAG_QUOTA_MINIMA}
    if (piano.get('copertura') or {}).get('quota_pasti') == 'minima':
        profilo[FLAG_QUOTA_MINIMA] = True
    return profilo


def da_profilo(profilo):
    """Accetta anche il formato JSON, dove le chiavi dei giorni sono stringhe."""
    if 'calendario' not in profilo:
        return da_profilo_banco({'pranzo_fuori': False, **profilo})
    valore = profilo['calendario']
    if isinstance(valore, Calendario):
        return valore
    if not isinstance(valore, dict) or set(valore) - {'stati', 'scelta', 'giorni_cucina'}:
        raise ValueError('Calendario non valido, attesi stati, scelta e giorni_cucina')
    stati = valore.get('stati')
    if isinstance(stati, dict) and stati.keys() == set(map(str, GIORNI)):
        stati = {g: stati[str(g)] for g in GIORNI}
    try:
        return Calendario(stati, valore.get('giorni_cucina', profilo.get('giorni_cucina', GIORNI)),
                          valore.get('scelta', 'tutti'), **_quote(profilo))
    except ValueError as exc:
        raise ValueError(f'Calendario non valido. {exc}') from exc


def normalizza(profilo):
    if 'calendario' not in profilo:
        return profilo
    cal = da_profilo(profilo)
    campi = cal.campi_profilo()
    # Il suggerimento storico usa il booleano anche con la griglia esplicita.
    if all(pranzo_fuori_il({'pranzo_fuori': False, **profilo}, g) == pranzo_fuori_il(campi, g)
           for g in GIORNI):
        campi['pranzo_fuori'] = profilo.get('pranzo_fuori', campi['pranzo_fuori'])
    return {**profilo, **campi, 'calendario': cal.come_dict()}


def spuntini_pasti_scelti(profilo, cal):
    return cal.scelta != 'tutti' and profilo.get(FLAG_SPUNTINI_PASTI_SCELTI) is True
