-- Attrezzi di cucina dell'utente (risposta al passo "cosa hai in cucina" dell'onboarding).
-- Lista nello stesso formato che il generatore Python vuole in profilo.attrezzi:
-- 'piano cottura' (sempre presente) piu' i codici scelti, gli stessi della colonna dishes.attrezzi.
-- Default per gli utenti gia' esistenti: piano cottura e forno, come il confronto in ombra ha sempre dato per scontato.
ALTER TABLE public.users
  ADD COLUMN IF NOT EXISTS attrezzi text[] NOT NULL DEFAULT ARRAY['piano cottura','forno']::text[];

ALTER TABLE public.users DROP CONSTRAINT IF EXISTS users_attrezzi_check;
ALTER TABLE public.users
  ADD CONSTRAINT users_attrezzi_check
  CHECK (attrezzi <@ ARRAY['piano cottura','forno','frullatore','mixer','piastra','microonde','friggitrice','vaporiera','pressione']::text[]);

NOTIFY pgrst,'reload schema';
