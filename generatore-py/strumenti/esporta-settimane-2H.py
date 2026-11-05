"""Esporta soltanto i piani realmente approvati dal banco, senza rigenerarli."""
import argparse, hashlib, json
from pathlib import Path


def esporta(archive, destination):
    raw = archive.read_bytes()
    data = json.loads(raw)
    if not data.get('checkpoint', {}).get('completo', False) and 'riepilogo' not in data:
        raise ValueError('Il banco deve essere concluso prima di esportare il confronto')
    destination.mkdir(parents=True, exist_ok=True)
    profiles = {p['id']: p for p in data['profili']}
    selected = [g for g in data['generazioni'] if g['seme'] == 101]
    rows = []
    for g in selected:
        pid = g['profilo']; plan = g.get('piano', {}); result = g['valutazione']['esito']
        lines = [f'# {pid} — seme 101, fotografia 2H', '', profiles[pid]['descrizione'], '',
                 f'Esito del giudice: **{result}**. Archivio: `{archive.parent.name}`.', '',
                 f'SHA-256 fotografia: `{data["catalogo"]["sha256"]}`.', '',
                 f'Generazione: {plan.get("tempo_ms", 0) / 1000:.3f} s.', '']
        rows.append(f'| [{pid}]({pid}.md) | {result} | {plan.get("tempo_ms", 0) / 1000:.3f} |')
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
                lines += ['', f'Totali: {t["kcal"]:.1f} kcal; proteine {t["proteine_g"]:.2f} g; fibra {t["fibra_g"]:.2f} g; sale {t["sale_g"]:.3f} g; saturi {t["saturi_g"]:.2f} g.', '']
            lines += ['## Micronutrienti', '', 'Le medie includono soltanto i valori noti. Una quota ignota non vale zero.', '', '| Nutriente | Media minima nota al giorno | Grammi non verificabili |', '| --- | --- | --- |']
            for m in plan.get('micronutrienti', []):
                lines.append(f'| {m["campo"]} | {m["media_minima_nota"]:.3f} | {m["percentuale_grammi_non_verificabili"]:.3f}% |')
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
    lines = ['# Settimane sulla fotografia 2H', '', 'Esportazione del seme 101 dai dieci profili di confronto. I menu sono mostrati soltanto quando il giudice li approva. I casi inconclusi rimangono visibili e richiedono altro lavoro.', '', f'Archivio: `{archive.parent.name}`; codice: `{data["codice_commit"]}`.', '', f'SHA-256 archivio: `{hashlib.sha256(raw).hexdigest()}`.', '', f'SHA-256 fotografia: `{data["catalogo"]["sha256"]}`.', '', '| Profilo | Esito, seme 101 | Secondi |', '| --- | --- | --- |', *rows, '', 'Questo campione non sostituisce il banco completo di 36 profili e 52 estremi su tre semi. Le precedenti settimane sulla 2F rimangono nella cronologia Git; questa cartella presenta i risultati della 2H corrente.', '']
    (destination / 'README.md').write_text('\n'.join(lines))
    return {'profili': len(rows), 'piani_approvati': sum(g['valutazione']['esito'] == 'PASSA' for g in selected)}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('archivio', type=Path); parser.add_argument('destinazione', type=Path)
    args = parser.parse_args(); print(json.dumps(esporta(args.archivio, args.destinazione), ensure_ascii=False))
