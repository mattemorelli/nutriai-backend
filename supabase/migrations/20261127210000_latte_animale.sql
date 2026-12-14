-- 2026-11-27 - "latte" scritto nel campo "Other" vuol dire latte animale e
-- i suoi derivati: la categoria proteine_latte (63 alimenti: latte vaccino e
-- di capra, formaggi, yogurt, burro, panna...). I latti e gli yogurt
-- vegetali (soia, avena, mandorla, cocco) non sono in quella categoria.
-- Prima la ricerca di "Other" prendeva tutti gli alimenti il cui nome
-- comincia con "latte", compresi "latte soia" e "latte avena".
INSERT INTO public.alias_categoria(alias, codice) VALUES
 ('latte', 'proteine_latte')
ON CONFLICT (alias) DO NOTHING;
