# Catalogo Italia — Banco prima del 10 dicembre 2026

- Ramo `quadrio/catalogo-ricette`, commit `950cab7aee47dc7a88f46b700321fd6d7fe15d65`. Worktree `nutriai-backend-allergeni`.
- Python 3.14.10, OR-Tools 9.15.6755, Node 24.20.0.
- Fotografia `banco/catalogo/2026-12-06-allergeni.json`, SHA-256 `b3c5e82c6a631b3b61fe23ddfc412b10e3c19c0c761b1b269f1f33a16b008df5`. Il filtro Italia passa 515 righe e il caricatore usa 481 piatti di catalogo.
- Adattatore `python-due-fasi`, 36 profili standard, semi 101, 202, 303, budget del ramo, settimana del 7 dicembre 2026.
- 106 piani trovati su 108 corse, 106 promossi. 35 profili promossi su 36.
- Tempo a parete sulle 108 corse, media 23,93 s e massimo 57,49 s (P25/303).
- P25 ha esaurito il tempo con i semi 101 e 202 e ha ottenuto un piano promosso con il seme 303.
- Il banco ha registrato tutte le corse nel checkpoint. La chiusura della telemetria di sistema ha restituito `spawn EPERM` su `ps`; il banco è uscito prima di scrivere i riepiloghi standard. Le misure a parete e i giudizi provengono dal checkpoint.
- Modello usato per il lavoro: Codex. Nessun subagente.
