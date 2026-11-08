# Quali bookmaker sono più precisi?

LogLoss = quanto sono giuste le probabilità (più basso = meglio). Margine = guadagno del bookmaker.

## 1X2 — 11777 partite con le quote di tutti (Bet365, Betway, Pinnacle, William Hill, Media, Massimo)

| Bookmaker | LogLoss allenamento (23-25) | LogLoss giudizio (25-27) | Margine medio |
|---|---|---|---|
| Bet365 | 0.9957 | nan | 6.4% |
| Betway | 0.9962 | nan | 7.4% |
| Pinnacle | 0.9950 | nan | 4.3% |
| William Hill | 0.9965 | nan | 8.1% |
| Media | 0.9953 | nan | 6.3% |
| Massimo | 0.9949 | nan | 1.8% |
| Mediana dei bookmaker | 0.9955 | nan | — |
| **Media pesata** (Bet365 0%, Betway 0%, Pinnacle 100%, William Hill 0%) | 0.9950 | **nan** | — |

Miglior bookmaker singolo in allenamento: **Pinnacle**. Differenza media → pesata sul giudizio: +nan (+nan%).

**Calibrazione sul giudizio (favorito)**

| Fascia | Partite | Media: detto → uscito | Pesata: detto → uscito |
|---|---|---|---|
| 40%-50% | 0 | 0.0% → 0.0% | 0.0% → 0.0% |
| 50%-60% | 0 | 0.0% → 0.0% | 0.0% → 0.0% |
| 60%-70% | 0 | 0.0% → 0.0% | 0.0% → 0.0% |
| 70%-80% | 0 | 0.0% → 0.0% | 0.0% → 0.0% |
| 80%-100% | 0 | 0.0% → 0.0% | 0.0% → 0.0% |

## Over/Under 2.5 — 18313 partite

| Bookmaker | LogLoss giudizio | Margine |
|---|---|---|
| Bet365 | 0.6820 | 5.4% |
| Pinnacle | 0.6818 | inf% |
| Media | 0.6817 | 6.2% |
| Massimo | 0.6818 | 2.7% |

## Quote presenti nel calendario delle prossime partite (160 partite)

Bet365 100% · Betway 97% · Interwetten 0% · Pinnacle 0% · William Hill 0% · VC Bet 0% · Media 100% · Massimo 100%