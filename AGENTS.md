# AGENTS.md

Leggi anche CLAUDE.md.

## Avanzamento del generatore (a fine di ogni lavoro)
Alla fine di ogni lavoro che tocca il generatore: aggiorna la nota "Generatore — avanzamento" nel vault. Chiudi le voci finite solo con una prova (commit o test). Aggiungi una voce nuova per ogni problema nuovo scoperto, anche se fa scendere la percentuale. Lancia strumenti/avanzamento-generatore.js e scrivi una riga nello Storico. Se non riesci a scrivere nel vault, metti l'aggiornamento proposto nel resoconto del lavoro.
- Nota: `/Users/matte/Desktop/claude/02 Aree/Generatore — avanzamento.md`
- Comando (dalla radice del backend): `node strumenti/avanzamento-generatore.js --da "Claude Code"` (o `--da Codex`; `--controlla` stampa la percentuale senza scrivere).
