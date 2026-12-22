-- Bozza per un futuro salvataggio remoto. Il Blocco 9 usa soltanto SQLite locale.
-- La RPC esistente resta per i piani Node. Una riga JSON conserva l'intera
-- settimana Python, inclusi giorni vuoti, colazioni composte e grammi esatti.
-- Prima di pubblicarla servono la lettura del nuovo formato nell'app e la
-- verifica che la fotografia locale corrisponda al catalogo remoto atteso.
BEGIN;

CREATE TABLE public.quadrio_piani_python (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id uuid NOT NULL REFERENCES public.users(id) ON DELETE CASCADE,
  salvato_il timestamptz NOT NULL DEFAULT now(),
  fotografia_sha256 text NOT NULL CHECK (fotografia_sha256 ~ '^[0-9a-f]{64}$'),
  risultato jsonb NOT NULL CHECK (
    jsonb_typeof(risultato) = 'object'
    AND risultato->>'esito' IS NOT DISTINCT FROM 'piano'
  ),
  -- Con cosa e' nato il piano: serve a ricontrollarlo dopo ogni modifica.
  contesto jsonb CHECK (contesto IS NULL OR jsonb_typeof(contesto) = 'object'),
  -- Cresce a ogni modifica: chi scrive su una versione vecchia viene respinto.
  versione bigint NOT NULL DEFAULT 1 CHECK (versione >= 1)
);

-- Gli esiti dei piatti Python: meal_outcomes punta a plan_items e non li puo' contenere.
CREATE TABLE public.quadrio_esiti_python (
  user_id uuid NOT NULL REFERENCES public.users(id) ON DELETE CASCADE,
  portata uuid NOT NULL,
  piano_id uuid NOT NULL REFERENCES public.quadrio_piani_python(id) ON DELETE CASCADE,
  dish_id text NOT NULL,
  status text NOT NULL CHECK (status IN ('cucinato','modificato','saltato')),
  skip_reason text CHECK (skip_reason IN ('tempo','gusto','ingredienti','fuori_casa','altro')),
  liked integer CHECK (liked BETWEEN 1 AND 5),
  quando timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (user_id, portata)
);
CREATE INDEX quadrio_esiti_python_piano_idx ON public.quadrio_esiti_python (piano_id);

-- Le proposte di cambio valgono solo per la versione del piano su cui sono nate.
CREATE TABLE public.quadrio_proposte_python (
  piano_id uuid NOT NULL REFERENCES public.quadrio_piani_python(id) ON DELETE CASCADE,
  portata uuid NOT NULL,
  versione bigint NOT NULL,
  dish_id text NOT NULL,
  risultato jsonb NOT NULL,
  PRIMARY KEY (piano_id, portata, dish_id)
);

-- Per leggere l'ultimo piano di una persona e per cancellare in cascata l'utente.
CREATE INDEX quadrio_piani_python_utente_idx
  ON public.quadrio_piani_python (user_id, salvato_il DESC);

ALTER TABLE public.quadrio_piani_python ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON public.quadrio_piani_python FROM PUBLIC, anon, authenticated;
GRANT SELECT, INSERT, UPDATE ON public.quadrio_piani_python TO service_role;

ALTER TABLE public.quadrio_esiti_python ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON public.quadrio_esiti_python FROM PUBLIC, anon, authenticated;
GRANT SELECT, INSERT, UPDATE ON public.quadrio_esiti_python TO service_role;
ALTER TABLE public.quadrio_proposte_python ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON public.quadrio_proposte_python FROM PUBLIC, anon, authenticated;
GRANT SELECT, INSERT, UPDATE, DELETE ON public.quadrio_proposte_python TO service_role;

-- Un esito cambia cio' che il prossimo piano puo' proporre, come meal_outcomes.
CREATE TRIGGER quadrio_generazione_esiti_python AFTER INSERT OR UPDATE OR DELETE ON public.quadrio_esiti_python
  FOR EACH ROW EXECUTE FUNCTION quadrio_internal.registra_contesto_generazione();

CREATE FUNCTION public.quadrio_salva_piano_python_v1(
  p_user_id uuid, p_contesto jsonb, p_fotografia_sha256 text, p_risultato jsonb,
  p_contesto_piano jsonb DEFAULT NULL
) RETURNS jsonb
LANGUAGE plpgsql SECURITY INVOKER SET search_path = '' AS $$
DECLARE
  versione_attuale bigint;
  piano_id uuid;
BEGIN
  -- Stesso ordine dei lock di quadrio_salva_generazione_v2.
  PERFORM 1 FROM quadrio_internal.catalogo_versione WHERE id = 1 FOR SHARE;
  IF NOT EXISTS (
    SELECT 1 FROM quadrio_internal.catalogo_versione c
    WHERE c.id = 1
      AND c.catalogo_id::text = p_contesto->>'catalogo_id'
      AND c.versione::text = p_contesto->>'catalogo_versione'
  ) THEN
    RAISE EXCEPTION 'Catalogo modificato' USING ERRCODE = 'PT410';
  END IF;

  PERFORM 1 FROM public.users WHERE id = p_user_id FOR UPDATE;
  IF NOT FOUND THEN
    RAISE EXCEPTION 'Utente non disponibile' USING ERRCODE = '42501';
  END IF;

  SELECT versione INTO versione_attuale
    FROM quadrio_internal.generazione_versioni WHERE user_id = p_user_id FOR UPDATE;
  IF COALESCE(versione_attuale, 0)::text IS DISTINCT FROM p_contesto->>'versione' THEN
    RAISE EXCEPTION 'Le scelte sono cambiate durante la generazione' USING ERRCODE = 'PT409';
  END IF;

  IF p_risultato->>'esito' IS DISTINCT FROM 'piano' THEN
    RAISE EXCEPTION 'Risultato non salvabile' USING ERRCODE = '22023';
  END IF;

  INSERT INTO public.quadrio_piani_python (user_id, fotografia_sha256, risultato, contesto)
  VALUES (p_user_id, p_fotografia_sha256, p_risultato, p_contesto_piano)
  RETURNING id INTO piano_id;

  RETURN jsonb_build_object('id', piano_id);
END;
$$;

REVOKE ALL ON FUNCTION public.quadrio_salva_piano_python_v1(uuid,jsonb,text,jsonb,jsonb) FROM PUBLIC, anon, authenticated;
GRANT EXECUTE ON FUNCTION public.quadrio_salva_piano_python_v1(uuid,jsonb,text,jsonb,jsonb) TO service_role;

-- Una modifica (cambio, salto, spostamento, blocco) riscrive il piano intero,
-- gia' ricontrollato dal generatore, solo se nessuno lo ha cambiato nel frattempo.
CREATE FUNCTION public.quadrio_modifica_piano_python_v1(
  p_user_id uuid, p_piano_id uuid, p_versione bigint, p_risultato jsonb
) RETURNS jsonb
LANGUAGE plpgsql SECURITY INVOKER SET search_path = '' AS $$
DECLARE
  nuova bigint;
BEGIN
  PERFORM 1 FROM public.users WHERE id = p_user_id FOR UPDATE;
  PERFORM 1 FROM public.quadrio_piani_python WHERE id = p_piano_id AND user_id = p_user_id FOR UPDATE;
  IF NOT FOUND THEN
    RAISE EXCEPTION 'Non autorizzato' USING ERRCODE = '42501';
  END IF;

  UPDATE public.quadrio_piani_python SET risultato = p_risultato, versione = versione + 1
    WHERE id = p_piano_id AND versione = p_versione
    RETURNING versione INTO nuova;
  IF nuova IS NULL THEN
    RAISE EXCEPTION 'Il piano e cambiato' USING ERRCODE = 'PT409';
  END IF;
  DELETE FROM public.quadrio_proposte_python WHERE piano_id = p_piano_id;

  RETURN jsonb_build_object('versione', nuova);
END;
$$;

REVOKE ALL ON FUNCTION public.quadrio_modifica_piano_python_v1(uuid,uuid,bigint,jsonb) FROM PUBLIC, anon, authenticated;
GRANT EXECUTE ON FUNCTION public.quadrio_modifica_piano_python_v1(uuid,uuid,bigint,jsonb) TO service_role;

COMMIT;
