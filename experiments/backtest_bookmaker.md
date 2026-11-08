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

## Over/Under 2.5 — 25328 partite

| Bookmaker | LogLoss giudizio | Margine |
|---|---|---|
| Bet365 | 0.6781 | 5.5% |
| Media | 0.6799 | 6.6% |
| Massimo | 0.6779 | 3.1% |

## Quote presenti nel calendario delle prossime partite (160 partite)

Bet365 100% · Betway 97% · Interwetten 0% · Pinnacle 0% · William Hill 0% · VC Bet 0% · Media 100% · Massimo 100%