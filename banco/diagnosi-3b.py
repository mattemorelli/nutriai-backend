"""Replay diagnostico offline dei 41 bersagli aperti del Blocco 3b."""
import argparse
from collections import defaultdict
import copy
from fractions import Fraction
import gzip
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
import re
import time

from ortools.sat.python import cp_model

_spec = importlib.util.spec_from_file_location('verifica_capacita', Path(__file__).with_name('verifica-capacita.py'))
banco = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(banco)

from quadrio_gen import ab, blocchi_ab, budget_ab, servizio_ab, testo_other, varieta_colazioni
from quadrio_gen.calendario import FLAG_SPUNTINI_PASTI_SCELTI

PASTI = 'pranzo_e_cena'
PROFILI_GIA_PROVATI = frozenset(('P04', 'P18', 'P28', 'P30'))
SOLUZIONI = frozenset(('FEASIBLE', 'OPTIMAL'))


def bersagli():
    scelte = re.findall(r'^\| pranzo_e_cena \| (P\d+) \| (\d+) \| esito Ricerca inconclusa',
                        banco.RIEPILOGO_SCELTE.read_text(), re.M)
    return ([(profilo, int(seme), PASTI) for profilo, seme in scelte if profilo not in PROFILI_GIA_PROVATI]
            + [(profilo, 101, fascia) for profilo in banco.PROFILI_BUDGET for fascia in ('bassa', 'media')])


class ModelloTracciato(ab.ModelloAB):
    """Costruisce il modello ordinario e ne conserva gli indici per la diagnosi."""

    def __init__(self, *args, **kwargs):
        self.gruppi = defaultdict(list)
        super().__init__(*args, **kwargs)
        if self.varieta_colazioni_metodo == 'tagli_validi':
            varieta_colazioni.aggiungi(self)
            self.varieta_colazioni_metodo = 'codice'
        budget_ab.applica(self)
        if hasattr(self, 'budget'):
            self.gruppi['tetto_costo'].append(self.budget.indice_tetto)
        self.m.clear_objective()

    def regola(self, gruppo, expr):
        vincolo = super().regola(gruppo, expr)
        self.gruppi[gruppo].append(vincolo.index)
        return vincolo


def risolvi(modello, seme, scadenza, *, workers=6, ordine_alternativo=False):
    solver = cp_model.CpSolver()
    parametri = solver.parameters
    parametri.num_workers = workers
    parametri.random_seed = seme
    if ordine_alternativo:
        parametri.randomize_search = True
        parametri.permute_variable_randomly = True
        parametri.linearization_level = 2
    residuo = scadenza - time.monotonic()
    if residuo < .05:
        return solver, {'stato': 'NON_TENTATO', 'solver_s': 0}
    parametri.max_time_in_seconds = residuo
    stato = solver.solve(modello)
    if stato == cp_model.MODEL_INVALID:
        raise ValueError(modello.validate() or solver.solution_info())
    return solver, {'stato': stato.name, 'solver_s': round(solver.wall_time, 3),
                    'conflitti': solver.num_conflicts, 'nodi': solver.num_branches,
                    'variabili': len(modello.proto.variables), 'vincoli': len(modello.proto.constraints),
                    'seme_solver': seme, 'ordine_alternativo': ordine_alternativo,
                    'worker': workers, 'limite_solver_s': round(residuo, 3)}


def impronta_integrale(modello):
    """Identifica gli stessi domini e vincoli anche con una ricerca diversa."""
    copia = modello.clone()
    copia.clear_hints()
    copia.clear_objective()
    return sha256(str(copia.proto).encode()).hexdigest()


def senza_regola(modello, indici):
    copia = modello.clone()
    copia.clear_hints()
    neutro = cp_model.CpModel().add_bool_and([])
    for indice in indici:
        copia.proto.constraints[indice].copy_from(neutro.proto)
    return copia


def nucleo(modello, gruppi, seme, scadenza):
    copia = modello.clone()
    copia.clear_hints()
    copia.clear_objective()
    nomi = {}
    for gruppo, indici in gruppi.items():
        vincoli = [copia.proto.constraints[i] for i in indici
                   if copia.proto.constraints[i].has_linear() or copia.proto.constraints[i].has_bool_or()]
        if vincoli:
            attivo = copia.new_bool_var('assumi_' + gruppo)
            copia.add_assumption(attivo)
            nomi[attivo.index] = gruppo
            for vincolo in vincoli:
                vincolo.enforcement_literal.append(attivo.index)
    solver, dato = risolvi(copia, seme, scadenza, workers=1)
    if dato['stato'] == 'INFEASIBLE':
        dato['regole'] = sorted(nomi[i] for i in solver.sufficient_assumptions_for_infeasibility())
    return dato


def suggerimento(w, piano):
    vista = copy.copy(w)
    giorni = [{'giorno': giorno['giorno'], 'pasti': giorno['pasti']} for giorno in piano['giorni']]
    vista.profilo = {**w.profilo, 'bloccati': giorni}
    vista.regola = lambda gruppo, expr: None
    try:
        blocchi_ab.aggiungi(vista)
    except ValueError:
        return {}
    return vista.hint_blocchi


def esito_corsa(integrali, verifica):
    if verifica and verifica['esito'] == 'PASSA':
        return 'PIANO'
    if integrali and all(dato['stato'] == 'INFEASIBLE' for dato in integrali):
        return 'INFEASIBLE'
    return 'UNKNOWN'


def risposta_integrale(req, inizio, tipo, integrali, *, tetto=None, costo_testimone=None):
    """Collega una prova del replay al formato che l'app tratta come nessun_piano."""
    modalita = ('senza_spuntini', 'con_spuntini') if tipo == PASTI else ('con_tetto',)
    if tuple(dato['modalita'] for dato in integrali) != modalita:
        return None
    passo = ab.ultimo_passo(req)
    if any(dato['gradino'] != passo or dato['stato'] != 'INFEASIBLE' for dato in integrali):
        return None

    if tipo == PASTI:
        frase = 'Con i pasti e le regole che hai scelto non riusciamo a comporre un menu, anche aggiungendo spuntini.'
        frase_en = 'We cannot put together a menu that meets your meal choices and requirements, even with added snacks.'
        risposta = banco.df._senza_piano(req, inizio, 'INFEASIBLE')
        risposta.update(stato_ricerca='impossibilita_dimostrata', ricerca_esaurita=True)
        risposta['motivo'].update(codice='VINCOLI_INCOMPATIBILI', codice_app='VINCOLI_INCOMPATIBILI',
                                  frase=frase, frase_en=frase_en, spiegazione=[frase])
    elif tipo in budget_ab.FASCE and tetto is not None and costo_testimone is not None:
        tetto, costo_testimone = Fraction(str(tetto)), Fraction(str(costo_testimone))
        if costo_testimone <= tetto:
            return None
        risposta = budget_ab.esito_budget(req, inizio, tetto, costo_testimone, cp_model.FEASIBLE)
    else:
        return None

    risposta['motivo'].update(kcal_profilo=req['kcal'], gradino_provato=f'AB_{passo}')
    risposta['diagnostica']['prove_modello_integrale'] = integrali
    return risposta


def replay(req, cat, tipo, secondi, archivio, cartella):
    t0 = time.monotonic()
    fine = t0 + secondi - 3
    req = testo_other.espandi_profilo(req)[0]
    seme = req['seme']
    passo = ab.ultimo_passo(req)
    integrali, diagnosi, verifica = [], [], None
    piano_verificato = None
    costo = costo_testimone = None
    for spuntini in ((False, True) if tipo == PASTI else (False,)):
        profilo = {**req['profilo'], FLAG_SPUNTINI_PASTI_SCELTI: spuntini}
        cat_ab, profilo, componenti = servizio_ab.prepara_richiesta({**req, 'profilo': profilo}, cat)
        modalita = ('con_spuntini' if spuntini else 'senza_spuntini') if tipo == PASTI else 'con_tetto'
        with ab.contesto(profilo, passo, componenti):
            w = ModelloTracciato(cat_ab, profilo, seme, req['protein_g_min'], step=passo)
            storico = archivio.get(modalita)
            hint = suggerimento(w, storico) if storico else {}
            for indice, valore in hint.items():
                w.m.add_hint(w.m.get_int_var_from_proto_index(indice), valore)
            if hasattr(w, 'budget'):
                costo = float(w.budget.limite)
                w.m.minimize(w.budget.costo)
            solver, dato = risolvi(w.m, seme, min(fine, time.monotonic() + (21 if tipo == PASTI else 36)),
                                  ordine_alternativo=seme != 101)
            dato.update(modalita=modalita, gradino=passo, hint=len(hint),
                        impronta_modello=impronta_integrale(w.m))
            integrali.append(dato)
            if dato['stato'] in SOLUZIONI:
                piano = servizio_ab.verifica_e_formatta(req, w, t0, [], ab.scelte_risolte(w, solver),
                                                        solver, solver.response_proto.status)
                try:
                    budget_ab.annota_modello(piano, w)
                    verifica = banco.valida_piano_bersaglio(req, piano, tipo, (time.monotonic() - t0) * 1000)
                except budget_ab.RicontrolloBudget as exc:
                    verifica = {'esito': 'FALLISCE', 'violazioni': [str(exc)]}
                dato['verifica'] = verifica
                if verifica['esito'] == 'PASSA':
                    archivio[modalita] = piano_verificato = piano
                    break
            gruppo = 'tetto_costo' if hasattr(w, 'budget') else 'calorie'
            if dato['stato'] == 'INFEASIBLE':
                risultato = nucleo(w.m, w.gruppi, seme, min(fine, time.monotonic() + 8))
                diagnosi.append({**risultato, 'modalita': modalita, 'metodo': 'assumptions'})
            elif dato['stato'] in SOLUZIONI:
                continue
            if gruppo in w.gruppi and (dato['stato'] != 'INFEASIBLE' or gruppo == 'tetto_costo'):
                copia = senza_regola(w.m, w.gruppi[gruppo])
                copia.clear_objective()
                for indice, valore in hint.items():
                    copia.add_hint(copia.get_int_var_from_proto_index(indice), valore)
                sol, esito = risolvi(copia, seme, min(fine, time.monotonic() + 8))
                diagnosi.append({**esito, 'modalita': modalita, 'regola_tolta': gruppo})
                if esito['stato'] in SOLUZIONI and hasattr(w, 'budget'):
                    valore = Fraction(sol.value(w.budget.costo), w.budget.scala)
                    esito['costo_eur'] = float(valore)
                    if dato['stato'] == 'INFEASIBLE' and valore > w.budget.limite:
                        testimone = servizio_ab.verifica_e_formatta(
                            req, w, t0, [], ab.scelte_risolte(w, sol), sol, sol.response_proto.status,
                        )
                        try:
                            budget_ab._verifica_costo(testimone, valore, budget_ab.prezzi(), atteso=valore)
                            esito['verifica'] = banco.valida_piano_bersaglio(
                                req, testimone, 'tutti', (time.monotonic() - t0) * 1000,
                            )
                            if esito['verifica']['esito'] == 'PASSA':
                                costo_testimone = valore
                        except budget_ab.RicontrolloBudget as exc:
                            esito['verifica'] = {'esito': 'FALLISCE', 'violazioni': [str(exc)]}
    stato = esito_corsa(integrali, verifica)
    riga = {'profilo': req['profilo']['id'], 'seme': seme, 'tipo': tipo,
            'stato': stato, 'tempo_s': round(time.monotonic() - t0, 3),
            'integrali': integrali, 'diagnosi': diagnosi}
    if costo is not None:
        riga['tetto_eur'] = costo
    if stato == 'INFEASIBLE':
        risposta = risposta_integrale(req, t0, tipo, integrali, tetto=costo, costo_testimone=costo_testimone)
        if risposta is not None:
            riga['risposta'] = risposta
    if piano_verificato is not None:
        nome = f"{riga['profilo']}-{seme}-{tipo}.json.gz"
        with gzip.open(cartella / nome, 'wt', encoding='utf-8') as flusso:
            json.dump(piano_verificato, flusso, ensure_ascii=False)
        riga['piano'] = nome
        if costo is not None:
            riga['costo_eur'] = piano_verificato['budget']['costo_eur']
    return riga


def storici():
    listino = budget_ab.prezzi()
    piani = {}
    for _, dati in banco.archivi([banco.RISULTATI]):
        if dati.get('catalogo', {}).get('sha256') != banco.FOTO_LANCIO['sha256']:
            continue
        for g in dati.get('generazioni', []):
            profilo = g['profilo']
            piano = g.get('piano') or {}
            if (profilo not in banco.PROFILI_BUDGET or piano.get('esito') != 'piano'
                    or piano.get('inizio_settimana') != banco.DATA_BERSAGLI
                    or piano.get('copertura', {}).get('scelta', 'tutti') != 'tutti'):
                continue
            costo, mancanti = budget_ab.costo_piano(piano, listino)
            if not mancanti and (profilo not in piani or costo < piani[profilo][0]):
                piani[profilo] = costo, piano
    return {profilo: {'con_tetto': piano} for profilo, (_, piano) in piani.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--uscita', type=Path, required=True)
    parser.add_argument('--profili', nargs='+')
    parser.add_argument('--tipo', choices=(PASTI, 'budget'))
    parser.add_argument('--secondi', type=int, default=75, choices=range(5, 121), metavar='5..120')
    args = parser.parse_args()
    args.uscita.mkdir(parents=True, exist_ok=True)
    profili = {p['id']: p for p in banco.leggi(banco.ROOT / 'banco/profili.json')}
    proteine = banco.proteine_banco()
    cat = banco.catalogo(banco.FOTO_LANCIO)
    archivi = storici()
    archivi_pasti = defaultdict(dict)
    for idp, seme, tipo in bersagli():
        if args.profili and idp not in args.profili:
            continue
        if args.tipo and (tipo == PASTI) != (args.tipo == PASTI):
            continue
        profilo = {**profili[idp], 'inizio_settimana': banco.DATA_BERSAGLI}
        if tipo == PASTI:
            profilo['calendario'] = banco.da_profilo_banco(profilo, scelta=tipo).come_dict()
            hint = archivi_pasti[idp]
        else:
            profilo['budget_fascia'] = tipo
            hint = archivi.setdefault(idp, {})
        req = banco.richiesta(profilo, seme, proteine[idp], banco.FOTO_LANCIO)
        riga = replay(req, cat, tipo, args.secondi, hint, args.uscita)
        print(json.dumps(riga, ensure_ascii=False), flush=True)


if __name__ == '__main__':
    main()
