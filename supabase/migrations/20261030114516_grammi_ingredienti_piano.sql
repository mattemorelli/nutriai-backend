-- Fase preparatoria: i generatori esistenti non scrivono questa colonna.
-- Nessun backfill: NULL mantiene esattamente il calcolo da portion_g.
ALTER TABLE public.plan_items ADD COLUMN ingredient_grams jsonb;
COMMENT ON COLUMN public.plan_items.ingredient_grams IS
 'Grammi per persona, oggetto food_id -> grammi; completo rispetto alla ricetta. NULL = scalatura storica da portion_g.';

CREATE FUNCTION quadrio_internal.ingredient_grams_validi(p_grammi jsonb,p_porzione numeric)
RETURNS boolean LANGUAGE plpgsql IMMUTABLE SECURITY INVOKER SET search_path='' AS $$
DECLARE v jsonb; totale numeric:=0;
BEGIN
 IF p_grammi IS NULL THEN RETURN true; END IF;
 IF jsonb_typeof(p_grammi) IS DISTINCT FROM 'object' OR p_porzione IS NULL
  OR p_porzione<=0 OR p_porzione IN ('NaN'::numeric,'Infinity'::numeric,'-Infinity'::numeric) THEN RETURN false; END IF;
 FOR v IN SELECT value FROM jsonb_each(p_grammi) LOOP
  IF jsonb_typeof(v) IS DISTINCT FROM 'number' THEN RETURN false; END IF;
  IF v::text::numeric<0 THEN RETURN false; END IF;
  totale:=totale+v::text::numeric;
 END LOOP;
 RETURN totale>0 AND abs(totale-p_porzione)<=0.000001
  AND NOT EXISTS(SELECT 1 FROM jsonb_object_keys(p_grammi) k WHERE k='');
END;
$$;
REVOKE ALL ON FUNCTION quadrio_internal.ingredient_grams_validi(jsonb,numeric) FROM PUBLIC,anon,authenticated;
GRANT EXECUTE ON FUNCTION quadrio_internal.ingredient_grams_validi(jsonb,numeric) TO service_role;
ALTER TABLE public.plan_items ADD CONSTRAINT plan_items_ingredient_grams_validi
 CHECK(quadrio_internal.ingredient_grams_validi(ingredient_grams,portion_g));

CREATE FUNCTION quadrio_internal.proteggi_ingredient_grams()
RETURNS trigger LANGUAGE plpgsql SECURITY INVOKER SET search_path='' AS $$
DECLARE attesi text[]; ricevuti text[];
BEGIN
 IF TG_OP='UPDATE' THEN
  -- Compatibilita' anche con un server precedente: una nuova ricetta o
  -- porzione non eredita grammi specifici della portata sostituita.
  IF NEW.ingredient_grams IS NOT DISTINCT FROM OLD.ingredient_grams THEN
   IF (NEW.dish_id,NEW.portion_g,NEW.recipe_snapshot_id,NEW.kcal,NEW.protein_g,NEW.fibre_g,NEW.sat_fat_g,NEW.salt_g)
    IS DISTINCT FROM (OLD.dish_id,OLD.portion_g,OLD.recipe_snapshot_id,OLD.kcal,OLD.protein_g,OLD.fibre_g,OLD.sat_fat_g,OLD.salt_g) THEN
    NEW.ingredient_grams:=NULL;
   END IF;
   RETURN NEW;
  END IF;
 END IF;
 IF NEW.ingredient_grams IS NULL THEN RETURN NEW; END IF;
 IF NOT quadrio_internal.ingredient_grams_validi(NEW.ingredient_grams,NEW.portion_g) THEN
  RAISE EXCEPTION 'Grammi degli ingredienti non verificabili' USING ERRCODE='22023';
 END IF;
 SELECT array_agg(k ORDER BY k) INTO ricevuti FROM jsonb_object_keys(NEW.ingredient_grams) k;
 IF NEW.recipe_snapshot_id IS NOT NULL THEN
  SELECT array_agg(i->>'food_id' ORDER BY i->>'food_id') INTO attesi
   FROM public.recipe_snapshots s, jsonb_array_elements(s.ricetta->'ingredienti') i
   WHERE s.id=NEW.recipe_snapshot_id AND s.dish_id=NEW.dish_id;
 ELSE
  SELECT array_agg(i.food_id::text ORDER BY i.food_id::text) INTO attesi
   FROM public.dish_ingredients i WHERE i.dish_id=NEW.dish_id;
 END IF;
 IF attesi IS NULL OR attesi IS DISTINCT FROM ricevuti THEN
  RAISE EXCEPTION 'Ingredienti della portata non verificabili' USING ERRCODE='22023';
 END IF;
 RETURN NEW;
END;
$$;
REVOKE ALL ON FUNCTION quadrio_internal.proteggi_ingredient_grams() FROM PUBLIC,anon,authenticated;
GRANT EXECUTE ON FUNCTION quadrio_internal.proteggi_ingredient_grams() TO service_role;
CREATE TRIGGER quadrio_ingredient_grams BEFORE INSERT OR UPDATE ON public.plan_items
 FOR EACH ROW EXECUTE FUNCTION quadrio_internal.proteggi_ingredient_grams();

-- La nuova colonna eredita RLS e ACL dell'intera riga del piano: nessun
-- nuovo GRANT, nessun accesso diretto anon/authenticated. Il backend
-- ripete il controllo plans.user_id per ogni lettura/modifica.
DO $$ BEGIN
 IF NOT (SELECT relrowsecurity FROM pg_class WHERE oid='public.plan_items'::regclass)
  OR has_any_column_privilege('anon','public.plan_items','SELECT,INSERT,UPDATE')
  OR has_any_column_privilege('authenticated','public.plan_items','SELECT,INSERT,UPDATE') THEN
  RAISE EXCEPTION 'Permessi del piano diversi dal modello verificato';
 END IF;
END; $$;
NOTIFY pgrst,'reload schema';
