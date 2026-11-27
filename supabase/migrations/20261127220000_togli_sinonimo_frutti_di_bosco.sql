-- 2026-11-27 - Annulla il punto 3 di 20261127200100_sinonimi_campo_altro:
-- il sinonimo "frutti di bosco" su fragole, lamponi, mirtilli, more e
-- mirtilli rossi secchi faceva proporre alla Spesa una "Composta di frutti
-- di bosco" per le fragole (marchePer in spesa.js cerca i prodotti anche coi
-- sinonimi). Il significato di "frutti di bosco" per il campo "Other" ora
-- sta nel codice (SIGNIFICATI_FISSI in interpreta-vincolo.js).
UPDATE public.foods
   SET sinonimi = array_remove(sinonimi, 'frutti di bosco')
 WHERE id IN ('fragole_it', '167762', 'lamponi_it', '167755', 'mirtilli_it', 'more_it', '171723')
   AND 'frutti di bosco' = ANY(coalesce(sinonimi, '{}'));
