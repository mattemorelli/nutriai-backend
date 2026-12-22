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
  )
);

-- Per leggere l'ultimo piano di una persona e per cancellare in cascata l'utente.
CREATE INDEX quadrio_piani_python_utente_idx
  ON public.quadrio_piani_python (user_id, salvato_il DESC);

ALTER TABLE public.quadrio_piani_python ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON public.quadrio_piani_python FROM PUBLIC, anon, authenticated;
GRANT SELECT, INSERT ON public.quadrio_piani_python TO service_role;

CREATE FUNCTION public.quadrio_salva_piano_python_v1(
  p_user_id uuid, p_contesto jsonb, p_fotografia_sha256 text, p_risultato jsonb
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

  INSERT INTO public.quadrio_piani_python (user_id, fotografia_sha256, risultato)
  VALUES (p_user_id, p_fotografia_sha256, p_risultato)
  RETURNING id INTO piano_id;

  RETURN jsonb_build_object('id', piano_id);
END;
$$;

REVOKE ALL ON FUNCTION public.quadrio_salva_piano_python_v1(uuid,jsonb,text,jsonb) FROM PUBLIC, anon, authenticated;
GRANT EXECUTE ON FUNCTION public.quadrio_salva_piano_python_v1(uuid,jsonb,text,jsonb) TO service_role;

COMMIT;
