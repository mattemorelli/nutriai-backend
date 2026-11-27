-- 2026-11-27 - Registro dei testi scritti nel campo "Other" dei vincoli
-- alimentari e di come sono stati capiti.
--
-- Il vincolo vero e proprio (user_constraints) salva solo gli alimenti o le
-- categorie del catalogo che il testo ha prodotto, mai il testo. Qui resta
-- il testo, per capire che cosa scrivono le persone e migliorare sinonimi e
-- catalogo:
--   esito = 'catalogo'          trovato da noi (nomi, sinonimi, categorie,
--                               singolare/plurale, un errore di battitura)
--           'ai'                tradotto da un modello AI, che puo' scegliere
--                               solo id gia' esistenti (il backend li ricontrolla)
--           'non_riconosciuto'  nessuno dei due: in app il chip lo dice e non
--                               si salva niente
-- Non si salva se era un'allergia o un "non mi piace": il testo da solo non
-- e' un dato sanitario. user_id serve solo per cancellare tutto insieme
-- all'account (ON DELETE CASCADE) e per limitare le richieste all'AI.
--
-- Solo il backend (chiave di servizio) legge e scrive: RLS attiva e nessuna
-- policy, quindi l'app con la chiave pubblica non vede niente.

CREATE TABLE IF NOT EXISTS public.vincoli_interpretazioni (
  id            uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id       uuid REFERENCES auth.users(id) ON DELETE CASCADE,
  testo         text NOT NULL CHECK (char_length(testo) BETWEEN 1 AND 80),
  esito         text NOT NULL CHECK (esito IN ('catalogo', 'ai', 'non_riconosciuto')),
  food_ids      text[] NOT NULL DEFAULT '{}',
  categorie     text[] NOT NULL DEFAULT '{}',
  modello       text,
  created_at    timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS vincoli_interpretazioni_utente_idx
  ON public.vincoli_interpretazioni (user_id, created_at DESC);

ALTER TABLE public.vincoli_interpretazioni ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON public.vincoli_interpretazioni FROM anon, authenticated;
