# Contesto coppe e finali

Le partite di coppa espongono `contesto_coppa` nel JSON dei pronostici: fase,
andata/ritorno, campo neutro e aggregato prepartita quando ESPN li fornisce.
La fonte, il suo testo descrittivo, l'ID evento e l'orario di acquisizione sono
conservati. I campi mancanti restano null e sono segnalati nel dettaglio partita.

Le diciture distinguono l'esito nei 90 minuti (recupero incluso) da qualificazione
e vincente del trofeo. Questi ultimi non sono calcolati. I mercati primo tempo
mantengono il proprio ambito. Le probabilità esistenti non vengono modificate:
nessuna riduzione automatica dei gol per le finali, nessuna ulteriore correzione
del campo neutro sopra le probabilità già ricavate dalle quote.

## Dati e compatibilità

- Tabella SQLite aggiuntiva `cup_context`, creata automaticamente da update/export;
  la tabella `espn_soccer` e i relativi inserimenti dei campionati restano compatibili.
- Turno letto da `altGameNote`, `series.title/summary`, `season.slug` e `notes.headline`.
  Descrizioni non riconosciute restano visibili senza inventare una fase.
- Campo neutro solo da `neutralSite` booleano: una finale non implica campo neutro.
- Aggregato da `competitors[].aggregateScore` solo per ritorni nello stato `pre`,
  con entrambi i valori validi e orientamento tramite `homeAway`. Non si ricava
  l'andata dai punteggi finali, né si usano aggregati live/post come dati prepartita.
- Record privi di contesto (e JSON precedenti) restano utilizzabili con dati mancanti.
- Le coppe senza quote continuano a non produrre pronostici, come prima.

## Verifica

```sh
pip install -r engine/requirements.txt
python -m unittest discover -s tests -v
node tests/test_cup_ui.cjs
```

Test con risposte ESPN simulate: fase, andata/ritorno, aggregato, dati mancanti,
compatibilità database, acquisizione → export e invarianza delle probabilità.
Test JavaScript: sintassi dell'interfaccia, etichette, retrocompatibilità ed escaping.
I campi del turno e degli aggregati sono stati confrontati anche con risposte reali
del feed UEFA Champions League del 30 maggio e del 6 maggio 2026. Questi esempi sono
partite concluse: non validano la copertura dei dati prepartita o tutte le coppe.

Questa modifica migliora la trasparenza, non dimostra maggiore precisione predittiva.
Prima di usare il contesto per correggere le probabilità occorre raccogliere snapshot
prepartita e confrontare, su eventi futuri separati dalla scelta dei parametri,
quote sole, modello attuale e modello con contesto. Qualificazione, supplementari
e rigori richiedono un modello e regole di mercato separati.
