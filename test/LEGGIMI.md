# Prove della Sandbox

Le prove aprono le pagine vere in Chrome (Playwright) e controllano quello che si vede e quello che succede.

- Supabase non viene mai toccato: ogni chiamata riceve una risposta vuota, o una risposta finta scritta apposta, o passa da un Supabase finto in memoria (finto_supabase.py) che salva e rilegge come quello vero e si può far sbagliare.
- Il login vero non viene aggirato: dove serve stare dentro la Sandbox si usa una sessione finta, valida solo su localhost.
- Le pagine si provano a 1920, a metà monitor (960, e 960x900 / 940x860 nelle prove dello schermo) e a 820.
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
| test_esercizi.py | elenco attrezzi e pesi; attrezzi fuori elenco; contatore della ricerca; pannello del nuovo esercizio; scheda Attrezzi; famiglie di Move; colonne raggruppate per protocollo; spazio del nome; "Sandbox" in alto chiude la finestra |
| test_percorsi.py | percorsi di un cliente: passaggi, richieste, approvazioni, fine seduta, rientro |
| test_fuori_regola.py | clienti fuori regola per red flag accese dopo l'ingresso: elenco, quadro, timeline, Admin (Resta / Va cambiato) |
| test_storico.py, test_storici.py | storici dei protocolli coerenti con i Dettagli; collegamento ai Dettagli da ogni storico |
| test_uso_reale.py | coerenza e niente doppioni tra elenco, quadro, Dettagli e Admin (protocollo, red flag, fuori regola, fatti, sedute) |
| test_header.py | barra in alto con le finestre aperte sopra: percorso, chiusura, Esc, tasto Indietro |
| test_crescita.py | pagine stabili quando i dati crescono (tanti clienti, tanta storia) |
| test_meta_schermo.py | a metà monitor (960x900, 940x860) controllo dello schermo in ogni momento: niente che scorre di lato, esce, si copre, è troppo piccolo (regole in schermo.js) |
| test_modello.py | IL MODELLO DELLA SANDBOX: i concetti (stati del cliente, protocollo attuale, passaggi, red flag, fuori regola, Admin, storia, pagine coerenti, uscita) scritti come regole; clienti finti che vivono centinaia di passi a caso con le funzioni vere, e dopo ogni passo tutte le regole; la regola di ogni passaggio ricalcolata da zero dalle tabelle; guasti messi apposta che il modello deve vedere |
| test_protocolli.py | PROTOCOLLI: elenco unico (PROTOCOLLI in index.html) e, per ognuno, tutto quello che serve (regole da e verso, red flag, grafico, filtri, pagina Red Flags); nessun elenco scritto a mano altrove; un protocollo finto "Prova" aggiunto con protoAggiungi e trattato come gli altri ovunque; regole e red flag come decise da Paolo; invarianti su clienti a caso; red flag nuova senza valutazione = si blocca |
| test_date.py | il modello vale in tanti giorni dell'anno (orologio finto): inizio/fine mese e anno, febbraio bisestile, ora legale |
| test_grid_tempo.py | Grid a tempo: mesi da 1 a 5, scadenza, proroga 15 giorni prima (10 per un mese), sola lettura dopo la scadenza, riconferma dell'Admin ogni 6 mesi (Sì / No / dimenticata), uscita e rientro entro un mese senza azzerare il conto, tempo sempre visibile |
| test_frequenza_date.py | frequenza media a settimana nell'elenco, date a schermo giorno/mese/anno, clienti finti tanti e distribuiti (fedele, giro, saltuario) |
| test_reset.py | reset (stesso protocollo): Open a metà con richiesta e la progressione va in archivio, Self e Load liberi, altrove niente |
| test_grafico_rf.py | grafico: cornice di Grid intorno al piano, red flag accese sopra il piano con lo stesso conto dei passaggi |
| test_stati_cliente.py | ogni stato del cliente (nuovo, in attesa, da iniziare, attivo, fermo, uscito): riga, filtri, quadro, tasti e perché, Dettagli uguali al quadro, cosa fanno i tasti, niente testo fuori dalle caselle |
| test_rf_custom.py | red flag custom: il promemoria (solo condizioni rilevanti) scrivendola e confermandola, niente scritte grigie |
| test_grid_schede.py | Grid: una scheda alla volta (la nuova si usa da subito, la vecchia diventa passata), archivio con la tabella e che si apre, una seduta al giorno anche cambiando scheda, seduta mai persa senza scheda, strumenti spenti sulle passate |
| test_telefono.py | telefoni e tablet (iPhone SE/13/15 Pro Max, Pixel 7, Galaxy S8, orizzontale, iPad Mini, Galaxy Tab): Ore e Riunioni sullo schermo, ogni tasto si può toccare, niente scorre di lato; Ore: segnare, salvare, rileggere da un altro telefono, password, giornata vuota, fuori orario con motivo, annullare; Supabase che sbaglia o senza rete; Riunioni: Admin apre le ore, trainer risponde e conferma, errore che torna indietro |
| test_struttura.py | i file caricati esistono; le tabelle di Supabase usate dal codice esistono; problemi noti in attesa di decisione |
| test_resa.py | ogni apertura si vede in un colpo (al massimo due per le pagine in cornice) e nessuna scritta si riscrive da sola (misura in resa.py); Esercizi: ricarica nascosta, "caricamento" solo oltre 400 ms, nessun blocco sopra i 400 ms, salvataggio con una scritta sola; Open senza attesa fissa |

Ogni modifica alla Sandbox porta con sé le prove della novità, e prima di consegnare si esegue tutta la suite.

## Aggiungere un protocollo

1. Una riga in `PROTOCOLLI` (index.html): chiave, nome, colore, come si entra.
2. La sua riga e la sua colonna in `PAS_REGOLE`, e la sua colonna in `RF_PROTO`.
3. Il suo posto nel grafico dei protocolli (`#mappa`).
4. Le regole decise anche in `test_protocolli.py` (REGOLE_APPROVATE, RF_APPROVATE).

`bash test/esegui.sh test/test_protocolli.py test/test_modello.py` dice cosa manca.
