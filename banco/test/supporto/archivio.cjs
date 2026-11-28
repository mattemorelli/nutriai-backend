'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { gunzipSync } = require('node:zlib');

// Passaggi della revisione A-B (0dddf97), successivi agli archivi 2B–3b.
// Controllare entrambi i valori evita di escludere dal confronto regole cambiate.
const revisioniAB = {
    proteine_minime: [
        { g_kg: 0.9, bmi_correzione: 30, bmi_riferimento: 25 },
        { g_kg: 0.9, bmi_correzione: 30, bmi_riferimento: 25, g_kg_65_piu: 1.1, eta_anziani: 65 },
    ],
    pane: [
        { giorno_g: 150, colazione_g: 0 },
        { giorno_g_per_fascia: [125, 175, 225], confini_kcal: [1750, 2250], colazione_g: 0 },
    ],
    sale: [
        { media_g: 5, giorno_g: 6 },
        { giorno_g: 5, strettamente_inferiore: true },
    ],
    saturi: [
        { media_frazione_energia: 0.1, giorno_frazione_energia: 0.12 },
        { giorno_frazione_energia: 0.1 },
    ],
    modelli: [
        { ammessi: ['completo', 'piatto_unico', 'secondo_contorno'], completo_settimana_max: 2 },
        { ammessi: ['completo', 'piatto_unico', 'secondo_contorno', 'freddo_veloce'], completo_settimana_max: 2 },
    ],
    fibra: [{ min_g: 25, g_kcal: 0.014 }, { min_g: 25 }],
    attrezzi: [
        { attivo: false, motivo: 'Nessun dato strutturato sugli attrezzi necessari ai piatti' },
        { attivo: true, codici: ['forno', 'frullatore', 'mixer', 'piastra', 'microonde', 'friggitrice', 'vaporiera', 'pressione'],
            fornelli_pentole_impliciti: true },
    ],
};
const livello1 = new Set(['scelte_utente', 'tempo', 'solo_italia', 'attrezzi']);
const livello2 = new Set(['proteine_minime', 'sale', 'saturi', 'fibra']);
const allentabiliAB = new Set(['spuntini', 'modelli', 'amido_unico', 'olio_minimo',
    'ingrediente_giornaliero', 'varieta_settimanale']);

function leggiArchivio(file) {
    const dati = fs.readFileSync(path.resolve(__dirname, '../../risultati', file));
    return JSON.parse(file.endsWith('.gz') ? gunzipSync(dati) : dati);
}

function confrontaCriterio(nome, attuale, precedente) {
    // Gli archivi precedono i livelli e la dichiarazione esplicita delle concessioni.
    assert.equal(attuale.livello, livello1.has(nome) ? 1 : livello2.has(nome) ? 2 : 3, nome);
    assert.equal(attuale.allentabile, allentabiliAB.has(nome), nome);
    const descrittivi = ({ fonte, fonte_precedente, fonte_ufficiale, livello, allentabile, valore, tipo, ...regole }) => regole;
    assert.deepEqual(descrittivi(attuale), descrittivi(precedente), nome);
    const revisione = revisioniAB[nome];
    if (revisione) {
        assert.deepEqual(precedente.valore, revisione[0], nome + ' nell’archivio');
        assert.deepEqual(attuale.valore, revisione[1], nome + ' dopo la revisione A-B');
    } else {
        assert.deepEqual(attuale.valore, precedente.valore, nome);
    }
    if (nome === 'fibra' || nome === 'attrezzi') {
        assert.equal(precedente.tipo, 'registrato', nome);
        assert.equal(attuale.tipo, 'rigido', nome);
    } else {
        assert.equal(attuale.tipo, precedente.tipo, nome);
    }
}

module.exports = { leggiArchivio, confrontaCriterio };
