'use strict';
const assert = require('node:assert/strict');
const { CAMPI, ricostruisci } = require('../../catalogo');

function piattoDaCatalogo(idx, ricetta, fattore = 1) {
    const peso = idx.ingredienti.get(ricetta.id).reduce((totale, ingrediente) => totale + ingrediente.grams, 0);
    return ricostruisci({ dish_id: ricetta.id, slot: ricetta.meal_slot, portion_g: peso * fattore }, idx);
}

function ricalcolaGiorno(giorno) {
    const piatti = giorno.pasti.flatMap(pasto => pasto.piatti);
    giorno.totali = Object.fromEntries(Object.keys(CAMPI).map(campo =>
        [campo, piatti.reduce((totale, piatto) => totale + piatto.totali[campo], 0)]));
}

function menuDaCatalogo(idx, principali, kcal) {
    const colazioni = [...idx.piatti.values()].filter(ricetta =>
        ricetta.meal_slot === 'colazione' && ricetta.mercati?.includes('it') &&
        !piattoDaCatalogo(idx, ricetta).ingredienti.some(ingrediente => ingrediente.gruppo === 'pane'));
    assert.ok(colazioni.length >= 7);
    const giorni = Array.from({ length: 7 }, (_, i) => {
        const ricette = [colazioni[i], ...principali(i)];
        const kcalBase = ricette.reduce((totale, ricetta) => totale + piattoDaCatalogo(idx, ricetta).totali.kcal, 0);
        const fattore = kcal === undefined ? 1 : kcal / kcalBase;
        const pasti = ['colazione', 'pranzo', 'cena'].map((tipo, j) => {
            const ricetta = ricette[j];
            const modello = tipo === 'colazione' ? tipo :
                ricetta.ruoli_coperti.includes('base_amidacea') ? 'piatto_unico' : 'secondo_contorno';
            return { id: tipo, tipo, modello, piatti: [piattoDaCatalogo(idx, ricetta, fattore)] };
        });
        const giorno = { giorno: i + 1, pasti };
        ricalcolaGiorno(giorno);
        return giorno;
    });
    return { versione_formato: 1, esito: 'piano', ricerca_esaurita: false, tempo_ms: 0,
        seme: 101, gradino: { id: 'AB_0' }, concessioni: [], giorni };
}

module.exports = { menuDaCatalogo, piattoDaCatalogo, ricalcolaGiorno };
