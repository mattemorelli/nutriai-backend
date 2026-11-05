"""Minimo condizionato dei soli conteggi finiti; non chiude K6."""
import gzip, hashlib, json, subprocess, re
from pathlib import Path
root = Path(__file__).resolve().parents[2]
previous_commit = '5a926b8'
raw = subprocess.check_output(['git','show', previous_commit + ':generatore-py/fase-A/copertura-filtri-AB.json.gz'], cwd=root)
before = json.loads(gzip.decompress(raw))
after_path = root/'generatore-py/fase-A/copertura-filtri-AB.json.gz'
after = json.loads(gzip.decompress(after_path.read_bytes()))
assert before['fotografia_sha256'] == 'a1d9f45b15afe4bb6f344449b5e34f52ef98ac1b80c84659ef0e0ddc1676649e'
assert after['fotografia_sha256'] == '03a11ee49a196ea4a8262ed5f4c1dd1c8ff4ffa22dddb9a49d7d5edde15017c6'
assert before['domini'] == after['domini'] and before['obiettivi'] == after['obiettivi']
assert all(all(n == 0 for n in row['mancano'].values()) for f in after['famiglie'] for row in f['intervalli'])
recipes = [r for path in sorted((root/'generatore-py/catalogo-nuovo').glob('lotto-*.json')) if re.fullmatch(r'lotto-\d{2}\.json', path.name) for r in json.loads(path.read_text())]

main = before['peggiori_carenze']['principali_cena']
breakfast = before['peggiori_carenze']['colazioni']
assert main['mancano'] == 26 and breakfast['mancano'] == 2
assert len(recipes) == 28
assert sum(r['meal_slot'] in ('primo', 'secondo') for r in recipes) == 26
assert sum(r['meal_slot'] == 'colazione' for r in recipes) == 2
result = {'versione': 1, 'minimo_condizionato': 28, 'limite_inferiore': 26+2,
          'testimone_superiore': len(recipes), 'sha256_fotografia_base': before['fotografia_sha256'],
          'sha256_fotografia_con_lotti': after['fotografia_sha256'],
          'sha256_censimento_base': hashlib.sha256(raw).hexdigest(),
          'sha256_censimento_con_lotti': hashlib.sha256(after_path.read_bytes()).hexdigest(),
          'commit_censimento_base': previous_commit, 'domini': before['domini'],
          'casi_limite': {'principali_cena': main, 'colazioni': breakfast},
          'ipotesi': ['Alimenti e componenti della colazione invariati.',
                      'Ricette esistenti invariate.',
                      'Ogni ricetta nuova ha un solo meal_slot.',
                      'Sono considerati soltanto gli otto conteggi dei quattro domini finiti.'],
          'prova': ['Il caso vegetariani, nessun allergene, nessun attrezzo opzionale, cena10min dispone di2principali contro28richiesti: almeno26nuove ricette principali.',
                    'Il caso onnivori, maschera allergie39, nessun opzionale dispone di6colazioni contro8richieste: almeno2nuove colazioni, con componenti invariati.',
                    'I due insiemi di ricette sono disgiunti per meal_slot, quindi servono almeno28aggiunte.',
                    'I28piatti validati producono una fotografia con zero deficit in tutte le famiglie e tutti gli intervalli del censimento: limite superiore28.'],
          'minimo_globale_K6': False,
          'esclusioni': ['Categorie e alimenti esclusi tramiteAPI, intolleranze distinte e altre coppie della0.2.',
                         'Calendari, quote su due settimane e AR su settimane reali.',
                         'Aggiunta di alimenti o modifica dei componenti e delle ricette esistenti.']}
print(json.dumps(result,ensure_ascii=False,indent=2))
