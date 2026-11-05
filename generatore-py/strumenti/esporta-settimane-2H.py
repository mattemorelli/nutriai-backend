"""Esporta soltanto i piani realmente approvati dal banco, senza rigenerarli."""
import argparse, hashlib, json
from pathlib import Path


def esporta(archive, destination, profili=None, aggiungi=False):
    raw = archive.read_bytes()
    data = json.loads(raw)
    if not data.get('checkpoint', {}).get('completo', False) and 'riepilogo' not in data:
        raise ValueError('Il banco deve essere concluso prima di esportare il confronto')
    destination.mkdir(parents=True, exist_ok=True)
    profiles = {p['id']: p for p in data['profili']}
    selected = [g for g in data['generazioni'] if g['seme'] == 101 and (profili is None or g['profilo'] in profili)]
    if profili:
        if {g['profilo'] for g in selected} != set(profili):
            raise ValueError('Manca un profilo richiesto nel seme101')
        selected.sort(key=lambda g: profili.index(g['profilo']))
    manifest_path = destination / 'fonti.json'
    manifest = json.loads(manifest_path.read_text()) if aggiungi else {'fotografia_sha256': data['catalogo']['sha256'], 'casi': []}
    if manifest['fotografia_sha256'] != data['catalogo']['sha256']:
        raise ValueError('Le fotografie del confronto non coincidono')
    records = {r['profilo']: r for r in manifest['casi']}
    rows = []
    for g in selected:
        pid = g['profilo']; plan = g.get('piano', {}); result = g['valutazione']['esito']
        lines = [f'# {pid} — seme 101, fotografia 2H', '', profiles[pid]['descrizione'], '',
                 f'Esito del giudice, seme101: **{result}**. Archivio: `{archive.parent.name}`.', '', f'Esito del profilo sui tre semi: **{profiles[pid]["esito"]}**.', '',
                 f'SHA-256 fotografia: `{data["catalogo"]["sha256"]}`.', '',
                 f'Generazione: {plan.get("tempo_ms", 0) / 1000:.3f} s.', '']
        rows.append(pid)
        records[pid] = {'profilo': pid, 'esito_101': result, 'esito_tre_semi': profiles[pid]['esito'], 'tempo_s': plan.get('tempo_ms',0)/1000, 'archivio': str(archive), 'codice_commit': data['codice_commit'], 'archivio_sha256': hashlib.sha256(raw).hexdigest()}
        if result == 'PASSA' and plan.get('esito') == 'piano':
            for day in plan['giorni']:
                lines += [f'## Giorno {day["giorno"]}', '', '| Pasto | Piatti e quantità | Tempo totale |', '| --- | --- | --- |']
                for meal in day['pasti']:
                    dishes = []
                    for dish in meal['piatti']:
                        ingredienti = '; '.join(f'{i.get("nome", i.get("name", i["food_id"]))}: {i["grammi"]:.2f} g' for i in dish['ingredienti'])
                        dishes.append(f'**{dish["nome"]}** ({dish["porzione_g"]:.2f} g)' + (' — avanzo' if dish.get('avanzo') else '') + '<br>' + ingredienti)
                    minutes = sum(d['minuti'] for d in meal['piatti'])
                    lines.append(f'| {meal["id"]} ({meal["modello"]}) | ' + '<br><br>'.join(dishes).replace('|', '/') + f' | {minutes} min |')
                t = day['totali']
                lines += ['', f'Totali: {t["kcal"]:.1f} kcal; proteine {t["proteine_g"]:.2f} g; fibra {t["fibra_g"]:.2f} g; sale {t["sale_g"]:.3f} g; saturi {t["saturi_g"]:.2f} g ({900*t["saturi_g"]/t["kcal"]:.2f}% dell’energia).', '']
            lines += ['## Micronutrienti', '', 'Le medie includono soltanto i valori noti. Una quota ignota non vale zero.', '', '| Nutriente | Media minima nota al giorno | Grammi non verificabili |', '| --- | --- | --- |']
            for m in plan.get('micronutrienti', []):
                labels = {'calcium_mg_100g':'Calcio (mg)', 'iron_mg_100g':'Ferro (mg)', 'zinc_mg_100g':'Zinco (mg)', 'folate_ug_dfe_100g':'Folati (µg DFE)', 'vitamin_b12_ug_100g':'Vitamina B12 (µg)', 'iodine_ug_100g':'Iodio (µg)', 'vitamin_d_ug_100g':'Vitamina D (µg)', 'epa_dha_mg_100g':'EPA+DHA (mg)'}
                lines.append(f'| {labels.get(m["campo"], m["campo"])} | {m["media_minima_nota"]:.3f} | {m["percentuale_grammi_non_verificabili"]:.3f}% |')
            lines += ['', '## Avvisi e concessioni', '']
            for notice in plan.get('avvisi', []) + plan.get('concessioni', []):
                lines.append('- ' + (notice if isinstance(notice, str) else notice.get('frase', str(notice))))
            lines += ['', 'Le quantità sono arrotondate solo per lettura. I controlli usano i valori integrali conservati nell’archivio.', '']
        else:
            lines += ['Non è disponibile una settimana approvata da mostrare per questo caso.', '']
            if plan.get('stato_ricerca') == 'ricerca_inconclusa':
                lines += ['La ricerca non si è conclusa entro il tempo disponibile. Questo esito non dimostra che il profilo sia impossibile.', '']
            elif result == 'IMPOSSIBILE DICHIARATO':
                lines += ['L’impossibilità è dichiarata con le prove ricontrollate dal banco.', '']
            for message in plan.get('motivo', {}).get('spiegazione', []) if plan.get('motivo') else []:
                lines.append('- ' + message)
        (destination / f'{pid}.md').write_text('\n'.join(lines) + '\n')
    manifest['casi'] = list(records.values())
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')
    lines = ['# Settimane sulla fotografia 2H', '', 'Dieci settimane leggibili: i cinque profili ordinari richiesti e cinque estremi, seme101. Sono mostrate soltanto settimane realmente approvate dal giudice. L’esito sui tre semi è riportato separatamente: una settimana valida non certifica gli altri semi.', '', f'SHA-256 fotografia: `{data["catalogo"]["sha256"]}`.', '', '| Profilo | Esito seme101 | Esito su3semi | Secondi |', '| --- | --- | --- | --- |']
    for r in records.values():
        lines.append(f'| [{r["profilo"]}]({r["profilo"]}.md) | {r["esito_101"]} | {r["esito_tre_semi"]} | {r["tempo_s"]:.3f} |')
    lines += ['', '## Provenienza', '', 'I risultati originali non vengono modificati. Codice e hash di ciascun archivio sono conservati anche in fonti.json.', '']
    sources = {r['archivio']: r for r in records.values()}
    for name,r in sources.items():
        lines += [f'- Archivio `{name}`; codice `{r["codice_commit"]}`; SHA-256 `{r["archivio_sha256"]}`.']
    lines += ['', 'Questo campione non sostituisce il banco completo di36profili e52estremi su tre semi. K4 e K5 rimangono aperti. Le vecchie settimane sulla2F restano nella cronologia Git.', '']
    (destination / 'README.md').write_text('\n'.join(lines))
    return {'profili': len(rows), 'piani_approvati': sum(g['valutazione']['esito'] == 'PASSA' for g in selected)}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('archivio', type=Path); parser.add_argument('destinazione', type=Path); parser.add_argument('--profili'); parser.add_argument('--aggiungi', action='store_true')
    args = parser.parse_args(); print(json.dumps(esporta(args.archivio, args.destinazione, args.profili.split(',') if args.profili else None, args.aggiungi), ensure_ascii=False))
