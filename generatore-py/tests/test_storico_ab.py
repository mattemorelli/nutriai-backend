import copy
import pytest
from types import SimpleNamespace as NS
from ortools.sat.python import cp_model
from quadrio_gen.storico_ab import pesi, aggiungi, riepilogo


def test_storico_non_muta_input_e_non_trasforma_saltati_in_vietati():
    events = [{'dish_id': 'a', 'esito': 'cucinato'}, {'dish_id': 'b', 'esito': 'saltato'}]
    before = copy.deepcopy(events)
    assert pesi(events) == {'a': 1, 'b': -10} and events == before
    m = cp_model.CpModel(); a = m.new_bool_var('a'); b = m.new_bool_var('b'); m.add(a + b == 1)
    w = NS(profilo={'storico_esiti': events}, m=m, preferenze_ab=[], voci=[NS(scelta=x, ricetta=NS(riga={'id': rid})) for x, rid in [(a, 'a'), (b, 'b')]])
    constraints = tuple(str(c) for c in m.proto.constraints)
    aggiungi(w); m.minimize(sum(w.preferenze_ab)); s = cp_model.CpSolver()
    assert s.solve(m) == cp_model.OPTIMAL and s.value(a) == 1
    assert tuple(str(c) for c in m.proto.constraints) == constraints
    m.add(b == 1)
    assert s.solve(m) == cp_model.OPTIMAL and s.value(b) == 1


def test_preferenza_contraria_prevale_sul_premio_lieve_e_si_satura():
    events = [{'dish_id': 'a', 'esito': 'cucinato'}] * 100 + [{'dish_id': 'a', 'esito': 'cambiato'}]
    assert pesi(events)['a'] == -10
    assert pesi([{'dish_id': 'b', 'esito': 'saltato'}] * 100)['b'] == -30
    assert pesi([{'dish_id': 'c', 'esito': 'cucinato'}] * 100)['c'] == 3


@pytest.mark.parametrize('events', [None, {}, [{'dish_id': '', 'esito': 'saltato'}], [{'dish_id': 'x', 'esito': 'sconosciuto'}], [{'dish_id': 'x'}]])
def test_storico_malformato_non_viene_ignorato(events):
    with pytest.raises(ValueError):
        pesi(events)


def test_riepilogo_mostra_se_un_piatto_sgradito_e_necessario():
    plan = {'giorni': [{'pasti': [{'piatti': [{'dish_id': 'a'}, {'dish_id': 'c'}]}]}]}
    result = riepilogo(plan, {'a': -10, 'b': 1, 'c': 1})
    assert result['piatti_da_evitare_presenti'] == ['a']
    assert result['piatti_cucinati_presenti'] == ['c']


def test_colazione_componibile_impara_la_tripletta_non_il_singolo_frutto():
    import hashlib
    m = cp_model.CpModel(); choices = {fid: m.new_bool_var(fid) for fid in ['milk', 'base', 'apple', 'pear']}
    m.add(choices['milk'] == 1); m.add(choices['base'] == 1); m.add(choices['apple'] + choices['pear'] == 1)
    rid = 'colazione_composta:' + hashlib.sha256('|'.join(sorted(['milk', 'base', 'apple'])).encode()).hexdigest()[:20]
    componenti = [NS(giorno=1, scelta=x, ricetta=NS(riga={'id': 'componente:' + fid, '_ab_componente': fid})) for fid, x in choices.items()]
    w = NS(profilo={'storico_esiti': [{'dish_id': rid, 'esito': 'saltato'}]}, m=m, preferenze_ab=[], voci=componenti, componenti=componenti,
           catalogo=NS(classificazione={fid: {'gruppo': 'latte' if fid == 'milk' else 'cereali_colazione' if fid == 'base' else 'frutta_fresca'} for fid in choices}))
    aggiungi(w); m.minimize(sum(w.preferenze_ab)); solver = cp_model.CpSolver()
    assert solver.solve(m) == cp_model.OPTIMAL and solver.value(choices['pear']) == 1
    assert w.storico_non_riconosciuti == []
    m.add(choices['apple'] == 1)
    assert solver.solve(m) == cp_model.OPTIMAL


def test_id_sconosciuti_sono_dichiarati_senza_inventare_un_piatto():
    w = NS(profilo={'storico_esiti': [{'dish_id': 'assente', 'esito': 'saltato'}]}, m=cp_model.CpModel(), preferenze_ab=[], voci=[])
    aggiungi(w)
    assert w.storico_non_riconosciuti == ['assente'] and w.storico_termini == []


def _modello_rifiuti(eventi, **profilo):
    m = cp_model.CpModel(); a = m.new_bool_var('a'); b = m.new_bool_var('b'); m.add(a + b == 1); m.minimize(b)
    w = NS(profilo={'storico_esiti': eventi, **profilo}, m=m, preferenze_ab=[], voci=[
        NS(scelta=x, giorno=1, pasto='cena', ricetta=NS(riga={'id': rid})) for x, rid in [(a, 'a'), (b, 'b')]])
    aggiungi(w); solver = cp_model.CpSolver()
    return solver.solve(m), solver, a


def test_due_non_mi_piace_vietano_il_piatto_uno_solo_no():
    no = {'dish_id': 'a', 'esito': 'non_piaciuto'}
    stato, solver, a = _modello_rifiuti([no])
    assert stato == cp_model.OPTIMAL and solver.value(a) == 1
    stato, solver, a = _modello_rifiuti([no, no])
    assert stato == cp_model.OPTIMAL and solver.value(a) == 0


def test_piatto_rifiutato_resta_se_bloccato_o_gia_nel_piano():
    no = [{'dish_id': 'a', 'esito': 'non_piaciuto'}] * 2
    blocco = {'giorno': 1, 'pasto': 'cena', 'posizione': 0,
              'piatto': {'dish_id': 'a', 'ingredienti': [{'food_id': 'x', 'grammi': 1}]}}
    assert _modello_rifiuti(no, bloccati=[blocco])[1].value(_modello_rifiuti(no, bloccati=[blocco])[2]) == 1
    _, solver, a = _modello_rifiuti(no, _piatti_presenti=[(1, 'cena', 'a')])
    assert solver.value(a) == 1
    _, solver, a = _modello_rifiuti(no, _piatti_presenti=[(2, 'cena', 'a')])
    assert solver.value(a) == 0


def test_colazione_composta_rifiutata_due_volte():
    import hashlib
    m = cp_model.CpModel(); choices = {fid: m.new_bool_var(fid) for fid in ['milk', 'base', 'apple', 'pear']}
    m.add(choices['milk'] == 1); m.add(choices['base'] == 1); m.add(choices['apple'] == 1)
    rid = 'colazione_composta:' + hashlib.sha256('|'.join(sorted(['milk', 'base', 'apple'])).encode()).hexdigest()[:20]
    componenti = [NS(giorno=1, pasto='colazione', scelta=x, ricetta=NS(riga={'id': 'componente:' + fid, '_ab_componente': fid})) for fid, x in choices.items()]
    w = NS(profilo={'storico_esiti': [{'dish_id': rid, 'esito': 'non_piaciuto'}] * 2}, m=m, preferenze_ab=[], voci=componenti, componenti=componenti,
           catalogo=NS(classificazione={fid: {'gruppo': 'latte' if fid == 'milk' else 'cereali_colazione' if fid == 'base' else 'frutta_fresca'} for fid in choices}))
    aggiungi(w)
    assert cp_model.CpSolver().solve(m) == cp_model.INFEASIBLE
