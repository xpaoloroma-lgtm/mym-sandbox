# Prove della Sandbox

Le prove aprono le pagine vere in Chrome (Playwright) e controllano quello che si vede e quello che succede.

- Supabase non viene mai toccato: ogni chiamata riceve una risposta vuota.
- Il login vero non viene aggirato: dove serve stare dentro la Sandbox si usa una sessione finta, valida solo su localhost.
- Le pagine si provano a 1920, a metà monitor (960) e a 820.
- Una prova fallisce anche se la pagina scrive errori JavaScript.

Si lancia tutto con:

    bash test/esegui.sh

Un file solo: `bash test/esegui.sh test/test_self.py`. Una prova sola: `bash test/esegui.sh -k note`.

| File | Cosa prova |
|---|---|
| test_comune.py | tutte le pagine si aprono senza errori e senza uscire di lato; ombra del testo; grana; barra in alto: strumenti sempre, zona del cliente solo con un cliente, Dettagli dalla barra |
| test_self.py | Round 2 dopo il Round 1; regola posto 1 e 5; soglie del cambio; tasti cambia e togli; note che si salvano da sole (anche dentro la Sandbox); trascinare con il riquadro della descrizione |
| test_open.py | celle di Open come Self; cambia esercizio; riquadro solo sulla scritta e mai sopra i tasti; descrizione per ogni esercizio; due clienti con due storici |
| test_load.py | stazioni di Open in Load come le celle di Open; carico che va nello storico; nota; cambio esercizio; passaggio in ipertrofia |
| test_trainer.py | elenco unico dei trainer dalla tabella; solo gli attivi nelle scelte; nick; Self e Load con la lista della Sandbox; Admin: disattivare, riattivare, nick, aggiungere; Ore solo da leggere |
| test_avvisi.py | Sandbox come app (manifest, icone, sw.js); avviso all'admin quando nasce una richiesta di passaggio, non nella demo; sezione Avvisi in Admin; apertura su Admin dalla notifica |
| test_esercizi.py | elenco attrezzi e pesi; attrezzi fuori elenco; contatore della ricerca; pannello del nuovo esercizio; scheda Attrezzi |

Ogni modifica alla Sandbox porta con sé le prove della novità, e prima di consegnare si esegue tutta la suite.
