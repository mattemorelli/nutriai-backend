-- Solo rollback dedicato della fase preparatoria, prima dei writer Fase 4.
-- Ripristinare prima il codice precedente. Se esistono grammi salvati,
-- il rollback si FERMA: conservare la colonna e fare un backup verificato.
BEGIN;
SET LOCAL lock_timeout='3s';
LOCK TABLE public.plan_items IN ACCESS EXCLUSIVE MODE;
DO $$ BEGIN
 IF EXISTS(SELECT 1 FROM public.plan_items WHERE ingredient_grams IS NOT NULL) THEN
  RAISE EXCEPTION 'Rollback fermato: grammi salvati presenti. Conservare la colonna e verificare il backup prima di decidere il ripristino.';
 END IF;
END; $$;
DROP TRIGGER quadrio_ingredient_grams ON public.plan_items;
ALTER TABLE public.plan_items DROP CONSTRAINT plan_items_ingredient_grams_validi;
ALTER TABLE public.plan_items DROP COLUMN ingredient_grams;
DROP FUNCTION quadrio_internal.proteggi_ingredient_grams();
DROP FUNCTION quadrio_internal.ingredient_grams_validi(jsonb,numeric);
NOTIFY pgrst,'reload schema';
COMMIT;
