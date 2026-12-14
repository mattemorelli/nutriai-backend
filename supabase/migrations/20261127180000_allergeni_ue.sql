-- 2026-11-27 - I 14 allergeni del Regolamento UE 1169/2011 (allegato II)
-- piu' le proteine del latte, come categorie del catalogo.
--
-- Prima c'erano 9 allergeni (arachidi, crostacei, frutta_guscio, glutine,
-- lattosio, molluschi, pesce, soia, uova). Si aggiungono:
--   sedano          - allegato II n. 9: sedano e prodotti a base di sedano
--   senape          - n. 10: senape e prodotti a base di senape
--   sesamo          - n. 11: semi di sesamo e prodotti a base di semi di sesamo
--   solfiti         - n. 12: anidride solforosa e solfiti in concentrazioni
--                     superiori a 10 mg/kg o 10 mg/litro (espressi come SO2)
--   lupini          - n. 13: lupini e prodotti a base di lupini
--   proteine_latte  - n. 7 visto come allergia (latte e prodotti a base di
--                     latte, di qualunque animale): diversa dall'intolleranza
--                     al lattosio, che resta la categoria "lattosio"
-- e si completa "arachidi" con l'olio di arachide (l'allegato II non lo
-- esenta, a differenza dell'olio di soia raffinato).
--
-- Collegamenti in due livelli, entrambi salvati allo stesso modo (per chi
-- ha l'allergia valgono entrambi):
--   certo     - l'alimento E' l'allergene o lo contiene per ricetta;
--   prudenza  - lo contiene spesso nelle versioni in commercio (es. sedano
--               negli estratti di spezie del ketchup, senape nella maionese,
--               metabisolfito sui gamberetti). Regola gia' decisa il
--               2026-10-21: "in caso di dubbio si esclude".
--
-- Sicura da rieseguire: ON CONFLICT DO NOTHING ovunque; un food_id che non
-- esiste piu' fa fallire tutto (meglio di un'esclusione silenziosamente
-- incompleta).

INSERT INTO public.categorie(codice, nome_it, nome_en, tipo, sinonimi) VALUES
 ('sedano', 'Sedano', 'Celery', 'allergene', ARRAY['celery','sedano rapa','celeriac','semi di sedano','celery seed']),
 ('senape', 'Senape', 'Mustard', 'allergene', ARRAY['mustard','semi di senape','mustard seed','mostarda']),
 ('sesamo', 'Sesamo', 'Sesame', 'allergene', ARRAY['sesame','semi di sesamo','sesame seeds','tahina','tahini','gomasio']),
 ('solfiti', 'Solfiti', 'Sulphites', 'allergene', ARRAY['sulphites','sulfites','anidride solforosa','sulphur dioxide','metabisolfito','E220']),
 ('lupini', 'Lupini', 'Lupin', 'allergene', ARRAY['lupin','lupino','farina di lupini','lupin flour']),
 ('proteine_latte', 'Proteine del latte', 'Milk proteins', 'allergene', ARRAY['milk protein','milk proteins','allergia al latte','milk allergy','caseina','casein','siero di latte','whey','latte vaccino','cow''s milk'])
ON CONFLICT (codice) DO NOTHING;

INSERT INTO public.alias_categoria(alias, codice) VALUES
 ('sedano','sedano'), ('celery','sedano'), ('sedano rapa','sedano'), ('celeriac','sedano'), ('semi di sedano','sedano'),
 ('senape','senape'), ('mustard','senape'), ('semi di senape','senape'), ('mostarda','senape'),
 ('sesamo','sesamo'), ('sesame','sesamo'), ('semi di sesamo','sesamo'), ('tahina','sesamo'), ('gomasio','sesamo'),
 ('solfiti','solfiti'), ('solfito','solfiti'), ('sulphites','solfiti'), ('sulfites','solfiti'), ('anidride solforosa','solfiti'),
   ('sulphur dioxide','solfiti'), ('metabisolfito','solfiti'),
 ('lupino','lupini'), ('lupin','lupini'), ('lupins','lupini'), ('farina di lupini','lupini'),
 ('proteine del latte','proteine_latte'), ('proteine latte','proteine_latte'), ('milk protein','proteine_latte'),
   ('milk proteins','proteine_latte'), ('allergia al latte','proteine_latte'), ('milk allergy','proteine_latte'),
   ('caseina','proteine_latte'), ('casein','proteine_latte'), ('siero di latte','proteine_latte'), ('whey','proteine_latte'),
   ('latte vaccino','proteine_latte')
ON CONFLICT (alias) DO NOTHING;

DO $$
DECLARE mancanti text;
BEGIN
  WITH attesi(categoria, food_id) AS (VALUES
    -- sedano
    ('sedano','sedano_it'),                                   -- certo
    ('sedano','168556'), ('sedano','wurstel_it'), ('sedano','171631'),   -- prudenza: ketchup, wurstel, salsiccia
    ('sedano','curry_it'), ('sedano','bbq_sauce_us'),         -- prudenza: curry in polvere, salsa BBQ
    -- senape
    ('senape','senape_it'), ('senape','172234'), ('senape','170929'), ('senape','salsa_senape_carolina_it'),  -- certo
    ('senape','maionese_it'), ('senape','curry_it'), ('senape','bbq_sauce_us'),            -- prudenza
    ('senape','ranch_dressing_us'), ('senape','italian_dressing_us'),                       -- prudenza
    -- sesamo
    ('sesamo','semi_sesamo_it'), ('sesamo','olio_sesamo_it'), ('sesamo','tahini_it'),      -- certo
    ('sesamo','hummus_it'), ('sesamo','167557'),                                            -- certo: hummus (tahina), gallette al sesamo
    ('sesamo','salsa_hoisin_it'), ('sesamo','salsa_teriyaki_it'),                           -- prudenza
    -- solfiti (oltre 10 mg/kg o 10 mg/l come SO2)
    ('solfiti','vino_bianco_it'), ('solfiti','vino_rosso_it'), ('solfiti','sidro_secco_it'),  -- certo
    ('solfiti','aceto_vino_it'), ('solfiti','172240'), ('solfiti','aceto_balsamico_it'),      -- certo
    ('solfiti','aceto_sherry_it'), ('solfiti','albicocche_secche_it'),                         -- certo
    ('solfiti','uvetta_it'), ('solfiti','birra_it'), ('solfiti','gamberetti_it'), ('solfiti','174206'),  -- prudenza
    ('solfiti','169279'), ('solfiti','168567'), ('solfiti','fichi_secchi_it'), ('solfiti','171723'),   -- prudenza
    ('solfiti','173469'), ('solfiti','salsa_bbq_aceto_it'), ('solfiti','senape_it'), ('solfiti','172234'), -- prudenza
    -- lupini
    ('lupini','lupini_it'), ('lupini','lupini_pronti_it'),                                     -- certo
    -- arachidi: completata
    ('arachidi','olio_arachide_it')                                                            -- certo
  )
  SELECT string_agg(a.food_id, ', ') INTO mancanti FROM attesi a
   WHERE NOT EXISTS (SELECT 1 FROM public.foods f WHERE f.id = a.food_id);
  IF mancanti IS NOT NULL THEN RAISE EXCEPTION 'Alimenti inesistenti: %', mancanti; END IF;

  INSERT INTO public.categorie_alimenti(categoria, food_id)
  SELECT categoria, food_id FROM (VALUES
    ('sedano','sedano_it'), ('sedano','168556'), ('sedano','wurstel_it'), ('sedano','171631'), ('sedano','curry_it'), ('sedano','bbq_sauce_us'),
    ('senape','senape_it'), ('senape','172234'), ('senape','170929'), ('senape','salsa_senape_carolina_it'), ('senape','maionese_it'),
    ('senape','curry_it'), ('senape','bbq_sauce_us'), ('senape','ranch_dressing_us'), ('senape','italian_dressing_us'),
    ('sesamo','semi_sesamo_it'), ('sesamo','olio_sesamo_it'), ('sesamo','tahini_it'), ('sesamo','hummus_it'), ('sesamo','167557'),
    ('sesamo','salsa_hoisin_it'), ('sesamo','salsa_teriyaki_it'),
    ('solfiti','vino_bianco_it'), ('solfiti','vino_rosso_it'), ('solfiti','sidro_secco_it'), ('solfiti','aceto_vino_it'), ('solfiti','172240'),
    ('solfiti','aceto_balsamico_it'), ('solfiti','aceto_sherry_it'), ('solfiti','albicocche_secche_it'), ('solfiti','uvetta_it'),
    ('solfiti','birra_it'), ('solfiti','gamberetti_it'), ('solfiti','174206'), ('solfiti','169279'), ('solfiti','168567'),
    ('solfiti','fichi_secchi_it'), ('solfiti','171723'), ('solfiti','173469'), ('solfiti','salsa_bbq_aceto_it'), ('solfiti','senape_it'),
    ('solfiti','172234'),
    ('lupini','lupini_it'), ('lupini','lupini_pronti_it'),
    ('arachidi','olio_arachide_it')
  ) AS v(categoria, food_id)
  ON CONFLICT (categoria, food_id) DO NOTHING;
END $$;

-- Proteine del latte: tutti gli alimenti gia' collegati a lattosio o
-- latticini (il catalogo non ha latticini senza lattosio esclusi da li').
-- I latti vegetali (soia, mandorla, avena, cocco) non sono in quelle
-- categorie e restano fuori.
INSERT INTO public.categorie_alimenti(categoria, food_id)
SELECT DISTINCT 'proteine_latte', food_id FROM public.categorie_alimenti
 WHERE categoria IN ('lattosio', 'latticini')
ON CONFLICT (categoria, food_id) DO NOTHING;
