ALTER TABLE public.dishes
  ADD COLUMN stagione_piatto text,
  ADD CONSTRAINT dishes_stagione_piatto_check
    CHECK (stagione_piatto IN ('sempre', 'inverno', 'estate'));
