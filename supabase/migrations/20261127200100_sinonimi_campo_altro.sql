-- 2026-11-27 - Sinonimi per il campo "Other" dei vincoli alimentari.
--
-- 1. "noccioline" sono le arachidi (non le nocciole). Prima era solo un
--    sinonimo dell'alimento "Arachidi": chi lo scriveva escludeva le
--    arachidi crude ma non il burro di arachidi. Ora porta alla categoria.
UPDATE public.categorie
   SET sinonimi = array_append(coalesce(sinonimi, '{}'), 'noccioline')
 WHERE codice = 'arachidi' AND NOT ('noccioline' = ANY(coalesce(sinonimi, '{}')));

-- 2. Ogni nome e sinonimo delle categorie nuove (20261127180000) deve
--    risolvere anche tramite alias_categoria, come per le categorie di
--    prima (lo controlla test-vincoli-categorie.js).
INSERT INTO public.alias_categoria(alias, codice) VALUES
 ('noccioline', 'arachidi'),
 ('lupini', 'lupini'), ('lupin flour', 'lupini'),
 ('celery seed', 'sedano'),
 ('mustard seed', 'senape'),
 ('sesame seeds', 'sesamo'), ('tahini', 'sesamo'),
 ('e220', 'solfiti'),
 ('cow''s milk', 'proteine_latte')
ON CONFLICT (alias) DO NOTHING;

-- 3. "Frutti di bosco" nel catalogo era solo il mix surgelato: chi scrive
--    "frutti di bosco" intende anche fragole, lamponi, mirtilli e more.
UPDATE public.foods
   SET sinonimi = array_append(coalesce(sinonimi, '{}'), 'frutti di bosco')
 WHERE id IN ('fragole_it', '167762', 'lamponi_it', '167755', 'mirtilli_it', 'more_it', '171723')
   AND NOT ('frutti di bosco' = ANY(coalesce(sinonimi, '{}')));
