# Quali bookmaker sono più precisi?

LogLoss = quanto sono giuste le probabilità (più basso = meglio). Margine = guadagno del bookmaker.

## 1X2 — 22255 partite con le quote di tutti (Bet365, Betway, Media, Massimo)

| Bookmaker | LogLoss allenamento (23-25) | LogLoss giudizio (25-27) | Margine medio |
|---|---|---|---|
| Bet365 | 0.9972 | 1.0006 | 7.0% |
| Betway | 0.9976 | 1.0016 | 7.5% |
| Media | 0.9967 | 1.0008 | 7.0% |
| Massimo | 0.9963 | 1.0003 | 2.6% |
| Mediana dei bookmaker | 0.9969 | 1.0005 | — |
| **Media pesata** (Bet365 0%, Betway 0%, Massimo 100%) | 0.9963 | **1.0003** | — |

Miglior bookmaker singolo in allenamento: **Massimo**. Differenza media → pesata sul giudizio: +0.0006 (+0.06%).

**Calibrazione sul giudizio (favorito)**

| Fascia | Partite | Media: detto → uscito | Pesata: detto → uscito |
|---|---|---|---|
| 40%-50% | 3931 | 44.5% → 45.8% | 44.6% → 45.5% |
| 50%-60% | 2242 | 54.4% → 55.9% | 54.5% → 55.4% |
| 60%-70% | 1012 | 64.4% → 68.6% | 64.4% → 67.2% |
| 70%-80% | 467 | 74.2% → 78.4% | 74.4% → 77.6% |
| 80%-100% | 110 | 83.0% → 87.3% | 83.6% → 86.1% |

## Come togliere il margine (giudizio 25-27, 1X2)

| Quote | Metodo | LogLoss | 60-70%: detto → uscito | 70-80%: detto → uscito | 80%+: detto → uscito |
|---|---|---|---|---|---|
| Media | proporzionale (oggi) | 1.0008 | 64.4% → 68.6% (1012) | 74.2% → 78.4% (467) | 83.0% → 87.3% (110) |
| Media | potenza | 0.9997 | 64.3% → 66.6% (1147) | 74.4% → 77.4% (563) | 84.3% → 82.9% (240) |
| Media | Shin | 0.9999 | 64.3% → 67.2% (1133) | 74.4% → 77.2% (535) | 83.8% → 85.4% (185) |
| Media | additivo | 0.9996 | 64.4% → 66.7% (1149) | 74.5% → 77.1% (563) | 84.2% → 83.9% (211) |
| Massimo | proporzionale (oggi) | 1.0003 | 64.4% → 67.2% (1085) | 74.4% → 77.6% (500) | 83.6% → 86.1% (151) |
| Massimo | potenza | 0.9999 | 64.3% → 66.5% (1149) | 74.4% → 77.3% (551) | 84.2% → 83.8% (197) |
| Massimo | Shin | 0.9999 | 64.3% → 67.0% (1138) | 74.3% → 77.1% (533) | 83.8% → 85.5% (186) |
| Massimo | additivo | 0.9999 | 64.3% → 66.7% (1152) | 74.4% → 77.5% (546) | 84.0% → 83.6% (195) |
| Bet365 | proporzionale (oggi) | 1.0006 | 64.3% → 68.7% (1083) | 74.4% → 79.7% (462) | 83.3% → 86.1% (115) |
| Bet365 | potenza | 0.9997 | 64.5% → 66.9% (1207) | 74.5% → 76.1% (532) | 84.5% → 83.5% (248) |
| Bet365 | Shin | 0.9998 | 64.2% → 67.6% (1182) | 74.4% → 77.1% (537) | 84.1% → 84.7% (189) |
| Bet365 | additivo | 0.9996 | 64.4% → 67.2% (1214) | 74.4% → 76.2% (537) | 84.2% → 83.3% (228) |

## Over/Under 2.5 — 25328 partite

| Bookmaker | LogLoss giudizio | Margine |
|---|---|---|
| Bet365 (potenza) | 0.6780 | — |
| Bet365 (Shin) | 0.6780 | — |
| Bet365 | 0.6781 | 5.5% |
| Media (potenza) | 0.6798 | — |
| Media (Shin) | 0.6798 | — |
| Media | 0.6799 | 6.6% |
| Massimo (potenza) | 0.6778 | — |
| Massimo (Shin) | 0.6778 | — |
| Massimo | 0.6779 | 3.1% |

## Quote presenti nel calendario delle prossime partite (160 partite)

Bet365 100% · Betway 97% · Interwetten 0% · Pinnacle 0% · William Hill 0% · VC Bet 0% · Media 100% · Massimo 100%