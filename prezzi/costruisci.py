"""Costruisce tabella prezzi, coefficienti per catena e listino del generatore.

Legge soltanto i file di ricerca in prezzi/ricerca/ (nessun database, nessuna
rete). Scrive:
- prezzi/prezzi_alimenti.json e .csv: una riga per alimento con prezzo;
- prezzi/senza-prezzo.json: alimenti senza fonte (mai un prezzo inventato);
- prezzi/coefficienti_catena.json;
- migrazioni/2026-12-10-prezzi.sql: le due tabelle nuove con i dati;
- generatore-py/dati/prezzi-alimenti.json: euro al grammo alla MEDIA ITALIANA.

Uso: python3 prezzi/costruisci.py (dalla radice del worktree).
"""
import csv
import glob
import json
import statistics
from pathlib import Path

RADICE = Path(__file__).resolve().parents[1]
P = RADICE / 'prezzi'

# Densità (g/ml) per passare dal litro al grammo. Valori tipici della
# FAO/INFOODS Density Database v2.0 (2012): olio d'oliva 0,91-0,92, latte
# 1,03, aceto 1,01, vino 0,99, succo d'arancia 1,04. Le bevande vegetali
# sono assimilate al latte.
DENSITA = {
    '171413': 0.916,  # olio extravergine
    'aceto_vino_it': 1.01, '172240': 1.01, '173469': 1.01, 'aceto_balsamico_it': 1.01,
    'vino_bianco_it': 0.99, 'succo_arancia_it': 1.04, 'succo_limone_it': 1.03,
    'latte_ps_it': 1.03, '169868': 1.03, 'latte_capra_it': 1.03,
    'latte_soia_it': 1.03, 'latte_mandorla_it': 1.03,
}

# Prezzi derivati con un calcolo dichiarato (prezzo_stimato = true).
DERIVATI = {
    'lenticchie_rosse_cotte_it': {
        'prezzo_eur': round(3.30 / 2.5, 2), 'unita': 'kg',
        'nota': 'Derivato dal secco: lenticchie rosse secche 3,30 EUR/kg (media rilevazioni del '
                'ricercatore) diviso resa in cottura 2,5 (fonte debole, vedi note della ricerca).',
    },
}

# Indici Altroconsumo 2026, classifica "prodotti più economici" (la sola
# completa per le catene principali; la "spesa mista" è pubblica solo per
# 4-5 insegne). Sono gli stessi valori già in marche.fascia_indice
# (migrazione 2026-09-28) e, per Iper/Unes/Crai, la rilevazione Quadrio
# del 2026-09-29. Il nome è marche.nome, lo stesso usato dal voto.
FONTE_ALTRO = 'https://www.altroconsumo.it/alimentazione/fare-la-spesa/news/indagine-supermercati-convenienti-2026'
INDICI = {
    'Eurospin': (100, 'diretto', FONTE_ALTRO),
    'Lidl': (102, 'diretto', FONTE_ALTRO),
    'Aldi': (103, 'diretto', FONTE_ALTRO),
    'MD': (105, 'diretto', FONTE_ALTRO),
    'Penny': (108, 'diretto', FONTE_ALTRO),
    'Coop': (120.5, 'media formati: Coop 124, Ipercoop 117', FONTE_ALTRO),
    'Esselunga': (121, 'media formati: Esselunga 122, Superstore 120', FONTE_ALTRO),
    'Despar': (126, 'media formati: Interspar 118, Eurospar 134', FONTE_ALTRO),
    'Conad': (127.3, 'media formati: Conad 130, Spazio Conad 123, Superstore 129', FONTE_ALTRO),
    'Selex': (129.5, 'gruppo: indice di Famila (socio Selex)', FONTE_ALTRO),
    'Carrefour': (130, 'media formati: Carrefour 125, Market 135', FONTE_ALTRO),
    'Iper': (134.5, 'rilevazione Quadrio 2026-09-29 (tabella rilevazioni_prezzi)', 'migrazioni/2026-09-29-rilevazioni-prezzi.sql'),
    'Unes': (143.7, 'rilevazione Quadrio 2026-09-29 (tabella rilevazioni_prezzi)', 'migrazioni/2026-09-29-rilevazioni-prezzi.sql'),
    'Crai': (181.1, 'rilevazione Quadrio 2026-09-29 (tabella rilevazioni_prezzi)', 'migrazioni/2026-09-29-rilevazioni-prezzi.sql'),
}
# Media italiana = media semplice degli 11 indici Altroconsumo (stessa fonte e
# stesso paniere). Iper/Unes/Crai hanno un coefficiente ma non entrano nella
# media: sono misure nostre su un paniere diverso.
CATENE_MEDIA = [k for k, v in INDICI.items() if v[2] == FONTE_ALTRO]
# Indice delle catene da cui vengono le rilevazioni dei prezzi (per pesare
# il livello dei listini). Pam: 125 da Altroconsumo 2026 (file di ricerca).
INDICE_RILEVAZIONI = {k.lower(): v[0] for k, v in INDICI.items()}
INDICE_RILEVAZIONI.update({'pam': 125})


def catena_di(r):
    s = (r.get('fonte', '') + ' ' + r.get('link', '')).lower()
    for n in ['carrefour', 'coop', 'conad', 'esselunga', 'despar', 'interspar', 'aldi', 'lidl',
              'bennet', 'pam', 'iper', 'crai', 'eurospin', 'md ', 'penny', 'unes']:
        if n in s:
            return 'despar' if n == 'interspar' else n.strip()
    return None


def data_iso(s):
    s = str(s or '')[:10]
    if len(s) == 7:
        s += '-01'
    return s if len(s) == 10 and s[4] == '-' else None


def main():
    elenco = {r['food_id']: r for r in json.load(open(P / 'alimenti-catalogo-italia.json'))}
    trovati, senza = {}, {}
    file_ricerca = sorted(glob.glob(str(P / 'ricerca/prezzi-*.json')))
    # il secondo giro viene letto per ultimo e prevale
    file_ricerca.sort(key=lambda f: 'secondo-giro' in f)
    for f in file_ricerca:
        d = json.load(open(f))
        for p in d['prezzi']:
            trovati[p['food_id']] = p
            senza.pop(p['food_id'], None)
        for s in d['senza_prezzo']:
            if s['food_id'] not in trovati:
                senza[s['food_id']] = s
    assert set(trovati) | set(senza) == set(elenco), 'copertura incompleta'

    righe, listino, pesi = [], {}, []
    for fid, p in sorted(trovati.items()):
        stimato = bool(p.get('prezzo_stimato'))
        note = p.get('note') or ''
        prezzo, unita = p.get('prezzo_eur'), p['unita']
        if prezzo is None:
            if fid not in DERIVATI:
                senza[fid] = {'food_id': fid, 'name_it': p['name_it'], 'motivo': 'prezzo da derivare senza calcolo dichiarato'}
                continue
            prezzo, unita = DERIVATI[fid]['prezzo_eur'], DERIVATI[fid]['unita']
            note = (DERIVATI[fid]['nota'] + ' ' + note).strip()
            stimato = True
        ril = p['rilevazioni']
        valori = [x['prezzo_eur'] for x in ril if isinstance(x.get('prezzo_eur'), (int, float))]
        if valori and p.get('prezzo_eur') is not None:
            assert abs(statistics.mean(valori) - prezzo) <= 0.011, (fid, prezzo, statistics.mean(valori))
        for x in ril:
            c = catena_di(x)
            if c in INDICE_RILEVAZIONI:
                pesi.append(INDICE_RILEVAZIONI[c])
        peso_pezzo = p.get('peso_pezzo_g')
        if unita == 'pezzo' and not peso_pezzo:
            # prezzo rilevato a pezzo senza peso dichiarato: peso del pezzo del catalogo
            peso_pezzo = elenco[fid]['peso_pezzo_g']
            note = (note + f' Peso del pezzo preso dal catalogo ({peso_pezzo} g).').strip()
        if unita == 'kg':
            eur_g = prezzo / 1000
        elif unita == 'litro':
            eur_g = prezzo / (1000 * DENSITA[fid])
        elif unita == 'pezzo':
            eur_g = prezzo / peso_pezzo
        else:
            raise ValueError((fid, unita))
        date = sorted(filter(None, [data_iso(x.get('data')) for x in ril] + [data_iso(p.get('data_rilevazione'))]))
        fonte = '; '.join(f"{x.get('fonte')} {x.get('link')}" for x in ril)
        if p.get('stagionale'):
            note = ('Stagionale. ' + note).strip()
        righe.append({
            'food_id': fid, 'name_it': elenco[fid]['name_it'], 'prezzo_eur': round(prezzo, 2), 'unita': unita,
            'peso_pezzo_g': peso_pezzo if unita == 'pezzo' else None, 'fonte': fonte,
            'data_rilevazione': date[-1] if date else None, 'prezzo_stimato': stimato,
            'note': note, 'rilevazioni': ril, 'eur_per_g_listini': eur_g,
        })

    i_media = statistics.mean(INDICI[k][0] for k in CATENE_MEDIA)
    i_listini = statistics.mean(pesi)
    fattore = i_media / i_listini  # listini rilevati -> media italiana
    for r in righe:
        listino[r['food_id']] = {'eur_per_g': round(r['eur_per_g_listini'] * fattore, 8), 'stimato': r['prezzo_stimato']}

    coeff = [{'catena': k, 'coefficiente': round(v[0] / i_media, 3), 'indice_altroconsumo': v[0],
              'fonte': v[2], 'anno': 2026,
              'note': f"Indice classifica 'prodotti più economici' 2026, {v[1]}. Coefficiente = indice / media degli 11 indici Altroconsumo ({i_media:.2f})."}
             for k, v in sorted(INDICI.items(), key=lambda x: x[1][0])]
    coeff.append({'catena': 'Listini rilevati', 'coefficiente': round(i_listini / i_media, 3), 'indice_altroconsumo': round(i_listini, 2),
                  'fonte': 'calcolo da prezzi/ricerca', 'anno': 2026,
                  'note': f"Livello dei listini da cui vengono i prezzi di prezzi_alimenti (media degli indici delle catene, pesata sulle {len(pesi)} rilevazioni con indice). prezzo medio italiano = prezzo_eur / questo coefficiente."})

    json.dump(righe, open(P / 'prezzi_alimenti.json', 'w'), ensure_ascii=False, indent=1)
    with open(P / 'prezzi_alimenti.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['food_id', 'name_it', 'prezzo_eur', 'unita', 'peso_pezzo_g', 'fonte', 'data_rilevazione', 'prezzo_stimato', 'note'], extrasaction='ignore')
        w.writeheader()
        w.writerows(righe)
    json.dump(sorted(senza.values(), key=lambda s: -elenco[s['food_id']]['grammi_totali']), open(P / 'senza-prezzo.json', 'w'), ensure_ascii=False, indent=1)
    json.dump(coeff, open(P / 'coefficienti_catena.json', 'w'), ensure_ascii=False, indent=1)
    gen = RADICE / 'generatore-py/dati/prezzi-alimenti.json'
    json.dump({'descrizione': 'Euro al grammo alla media italiana 2026 (prezzi_alimenti / coefficiente "Listini rilevati"). Fonte: prezzi/costruisci.py.',
               'fattore_listini_a_media': round(fattore, 6), 'prezzi': listino}, open(gen, 'w'), ensure_ascii=False, indent=1, sort_keys=True)

    q = lambda s: 'null' if s is None else "'" + str(s).replace("'", "''") + "'"
    sql = ["-- 2026-12-10 - Prezzi degli alimenti e coefficienti per catena (ramo quadrio/prezzi).",
           "-- Generato da prezzi/costruisci.py dai file di ricerca in prezzi/ricerca/. Solo dati:",
           "-- nessuna tabella esistente viene modificata. Sicuro da rilanciare (upsert).",
           "-- prezzo_eur e' il prezzo medio dei LISTINI rilevati (soprattutto supermercati);",
           "-- il prezzo alla media italiana e' prezzo_eur / coefficiente della riga 'Listini rilevati'.",
           "create table if not exists public.prezzi_alimenti (",
           "  food_id text primary key references public.foods(id),",
           "  prezzo_eur numeric not null check (prezzo_eur > 0),",
           "  unita text not null check (unita in ('kg', 'litro', 'pezzo')),",
           "  peso_pezzo_g numeric check (peso_pezzo_g is null or peso_pezzo_g > 0),",
           "  fonte text not null,",
           "  data_rilevazione date,",
           "  prezzo_stimato boolean not null default false,",
           "  note text,",
           "  rilevazioni jsonb not null,",
           "  check (unita <> 'pezzo' or peso_pezzo_g is not null)",
           ");",
           "create table if not exists public.coefficienti_catena (",
           "  catena text primary key,",
           "  coefficiente numeric not null check (coefficiente > 0),",
           "  indice_altroconsumo numeric,",
           "  fonte text not null,",
           "  anno smallint not null,",
           "  note text",
           ");",
           "-- Sicurezza come le altre tabelle del catalogo: RLS attiva. I prezzi si leggono",
           "-- come foods/marche/rilevazioni_prezzi; i coefficienti per catena (da",
           "-- Altroconsumo) restano leggibili solo dal server finché non è chiaro se",
           "-- possono essere usati in un'app a pagamento.",
           "alter table public.prezzi_alimenti enable row level security;",
           "alter table public.coefficienti_catena enable row level security;",
           "drop policy if exists quadrio_catalogo_lettura on public.prezzi_alimenti;",
           "create policy quadrio_catalogo_lettura on public.prezzi_alimenti for select to anon, authenticated using (true);",
           # una riga tolta dalla ricerca non resta in tabella con un prezzo vecchio
           "delete from public.prezzi_alimenti where food_id not in (" + ', '.join(q(r['food_id']) for r in righe) + ");",
           "delete from public.coefficienti_catena where catena not in (" + ', '.join(q(c['catena']) for c in coeff) + ");"]
    sql.insert(5, "begin;")
    for r in righe:
        sql.append("insert into public.prezzi_alimenti (food_id, prezzo_eur, unita, peso_pezzo_g, fonte, data_rilevazione, prezzo_stimato, note, rilevazioni) values ("
                   f"{q(r['food_id'])}, {r['prezzo_eur']}, {q(r['unita'])}, {r['peso_pezzo_g'] if r['peso_pezzo_g'] else 'null'}, {q(r['fonte'])}, "
                   f"{q(r['data_rilevazione'])}, {str(r['prezzo_stimato']).lower()}, {q(r['note'])}, {q(json.dumps(r['rilevazioni'], ensure_ascii=False))}::jsonb) "
                   "on conflict (food_id) do update set prezzo_eur = excluded.prezzo_eur, unita = excluded.unita, peso_pezzo_g = excluded.peso_pezzo_g, fonte = excluded.fonte, "
                   "data_rilevazione = excluded.data_rilevazione, prezzo_stimato = excluded.prezzo_stimato, note = excluded.note, rilevazioni = excluded.rilevazioni;")
    for c in coeff:
        sql.append("insert into public.coefficienti_catena (catena, coefficiente, indice_altroconsumo, fonte, anno, note) values ("
                   f"{q(c['catena'])}, {c['coefficiente']}, {c['indice_altroconsumo']}, {q(c['fonte'])}, {c['anno']}, {q(c['note'])}) "
                   "on conflict (catena) do update set coefficiente = excluded.coefficiente, indice_altroconsumo = excluded.indice_altroconsumo, fonte = excluded.fonte, anno = excluded.anno, note = excluded.note;")
    sql.append("commit;")
    (RADICE / 'migrazioni/2026-12-10-prezzi.sql').write_text('\n'.join(sql) + '\n')
    print(f"prezzi {len(righe)}, senza prezzo {len(senza)}, indice listini {i_listini:.2f}, media italiana {i_media:.2f}, fattore {fattore:.4f}")


if __name__ == '__main__':
    main()
