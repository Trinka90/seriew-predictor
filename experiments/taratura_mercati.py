"""Taratura per singolo mercato (calcio): ogni pronostico che l'app consiglia è tarato bene?

Per ~22.000 partite storiche ricalcola le probabilità come fa l'app partendo dalle quote (margine tolto col
metodo a potenza, 1X2 dalla media, Over/Under 2.5 dalla quota migliore -> gol attesi -> tutti i mercati),
poi confronta "detto" e "uscito" per ogni mercato. Per ogni famiglia stima una correzione
p' = sigmoide(a*logit p + b) sulle stagioni 23/24-24/25 e la giudica su 25/26-26/27 (mai viste).
Le correzioni che migliorano davvero sul periodo di giudizio vengono salvate (ristimate su tutto lo storico)
in engine/taratura_mercati.json, che l'app può usare. Nota: nell'app le quote pesano il 90%; qui si misura
quella parte, che è quella che decide.
"""
import io
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import requests
from scipy.optimize import minimize

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "engine"))
import config as C  # noqa: E402
from markets import goal_markets  # noqa: E402
from model import implied_lambdas, market_probs, score_matrix  # noqa: E402
from pagella import CALCIO_KEYS, _calcio_ok  # noqa: E402

OUT = Path(__file__).resolve().parent
H = {"User-Agent": "Mozilla/5.0"}
TRAIN, TEST = ("2324", "2425"), ("2526", "2627")
RHO = -0.08
# famiglie: si tara il primo, gli altri si ricavano (coerenza: Over+Under = 1, 1+X+2 = 1, ...)
PAIRS = {"Over 1.5": "Under 1.5", "Over 2.5": "Under 2.5", "Over 3.5": "Under 3.5", "GG": "NG"}
SINGLES = ["Multigol 1-3", "Multigol 2-4", "Multigol 2-3", "1 + Over 1.5", "2 + Over 1.5", "1 + GG", "2 + GG",
           "GG + Over 2.5"]


def csv(url):
    r = requests.get(url, headers=H, timeout=60)
    r.raise_for_status()
    df = pd.read_csv(io.StringIO(r.content.decode("utf-8-sig", errors="replace")), on_bad_lines="skip")
    df.columns = [c.strip() for c in df.columns]
    return df


def num(df, *cols):
    for c in cols:
        if c in df.columns:
            v = pd.to_numeric(df[c], errors="coerce")
            if v.notna().mean() > 0.5:
                return v
    return pd.Series(np.nan, index=df.index)


rows = []
for s in TRAIN + TEST:
    for lg in C.LEAGUES:
        try:
            df = csv(C.HIST_URL.format(season=s, league=lg))
        except Exception as e:
            print("  [!]", s, lg, e)
            continue
        if "FTHG" not in df:
            continue
        d = pd.DataFrame({"season": s, "lg": lg, "hg": num(df, "FTHG"), "ag": num(df, "FTAG"),
                          "oh": num(df, "AvgH", "B365H"), "od": num(df, "AvgD", "B365D"), "oa": num(df, "AvgA", "B365A"),
                          "oo": num(df, "Max>2.5", "Avg>2.5", "B365>2.5"), "ou": num(df, "Max<2.5", "Avg<2.5", "B365<2.5")})
        rows.append(d.dropna(subset=["hg", "ag", "oh", "od", "oa"]))
data = pd.concat(rows, ignore_index=True)
print("partite", len(data))

P, Y, SEA = {k: [] for k in CALCIO_KEYS}, {k: [] for k in CALCIO_KEYS}, []
for r in data.itertuples():
    mp = market_probs(r.oh, r.od, r.oa, r.oo, r.ou)
    if not mp:
        continue
    lb, mb = implied_lambdas(mp, RHO)
    mk = goal_markets(score_matrix(lb, mb, RHO))
    h, a = int(r.hg), int(r.ag)
    for k in CALCIO_KEYS:
        P[k].append(mk[k])
        Y[k].append(1.0 if _calcio_ok(k, h, a) else 0.0)
    SEA.append(r.season)
P = {k: np.clip(np.array(v), 1e-6, 1 - 1e-6) for k, v in P.items()}
Y = {k: np.array(v) for k, v in Y.items()}
te = np.isin(np.array(SEA), TEST)
tr = ~te
print("calcolate", len(SEA))


def lg(p):
    return np.log(p / (1 - p))


def sig(x):
    return 1 / (1 + np.exp(-x))


def ll(p, y):
    p = np.clip(p, 1e-9, 1 - 1e-9)
    return float(-(y * np.log(p) + (1 - y) * np.log(1 - p)).mean())


def fit(p, y):
    x = lg(p)
    f = lambda b: ll(sig(b[0] * x + b[1]), y) + 1e-4 * ((b[0] - 1) ** 2 + b[1] ** 2)
    return minimize(f, [1.0, 0.0], method="Nelder-Mead").x


def apply_all(Pc, coef, idx):
    """Probabilità corrette e coerenti per tutti i mercati consigliabili."""
    out = {}
    for k in ("1", "X", "2"):
        a, b = coef.get(k, (1, 0))
        out[k] = sig(a * lg(Pc[k][idx]) + b)
    s = out["1"] + out["X"] + out["2"]
    for k in ("1", "X", "2"):
        out[k] = out[k] / s
    out["1X"], out["X2"], out["12"] = 1 - out["2"], 1 - out["1"], 1 - out["X"]
    for k, c in PAIRS.items():
        a, b = coef.get(k, (1, 0))
        out[k] = sig(a * lg(Pc[k][idx]) + b)
        out[c] = 1 - out[k]
    for k in SINGLES:
        a, b = coef.get(k, (1, 0))
        out[k] = sig(a * lg(Pc[k][idx]) + b)
    return out


fam = ["1", "X", "2"] + list(PAIRS) + SINGLES
coef_tr = {k: tuple(fit(P[k][tr], Y[k][tr])) for k in fam}
cor_te = apply_all(P, coef_tr, te)

rep = ["# Taratura per singolo mercato (calcio)", "",
       f"{len(SEA)} partite di 22 campionati. Correzione stimata su 23/24-24/25, giudicata su 25/26-26/27 ({int(te.sum())} partite).",
       "Le probabilità sono quelle che l'app ricava dalle quote (che pesano il 90%).", "",
       "| Mercato | LogLoss oggi | Con correzione | 60-70%: detto → uscito | 70-80%: detto → uscito | 80-90%: detto → uscito |",
       "|---|---|---|---|---|---|"]
keep = {}


def bands(p, y):
    cells = []
    for lo, hi in ((.6, .7), (.7, .8), (.8, .9)):
        m = (p >= lo) & (p < hi)
        cells.append(f"{p[m].mean():.1%} → {y[m].mean():.1%} ({int(m.sum())})" if m.sum() >= 30 else "—")
    return cells


for k in CALCIO_KEYS:
    p0, y = P[k][te], Y[k][te]
    l0, l1 = ll(p0, y), ll(cor_te[k], y)
    b0 = bands(p0, y)
    rep.append(f"| {k} | {l0:.4f} | {l1:.4f} ({(l1-l0)/l0*100:+.2f}%) | " + " | ".join(b0) + " |")
rep += ["", "**Dopo la correzione (fasce, periodo di giudizio)**", "",
        "| Mercato | 60-70% | 70-80% | 80-90% |", "|---|---|---|---|"]
for k in CALCIO_KEYS:
    rep.append(f"| {k} | " + " | ".join(bands(cor_te[k], Y[k][te])) + " |")

# famiglie che migliorano davvero sul giudizio -> ristima su tutto lo storico
members = {"1": ["1", "X2"], "X": ["X", "12"], "2": ["2", "1X"]}
members.update({k: [k, c] for k, c in PAIRS.items()})
members.update({k: [k] for k in SINGLES})
allidx = np.ones(len(SEA), bool)
for k in fam:
    ks = members[k]
    gain = sum(ll(P[m][te], Y[m][te]) - ll(cor_te[m], Y[m][te]) for m in ks)
    if gain > 0.0005 * len(ks):
        a, b = fit(P[k][allidx], Y[k][allidx])
        keep[k] = {"a": round(float(a), 4), "b": round(float(b), 4), "guadagno_logloss": round(float(gain / len(ks)), 5)}
rep += ["", "## Correzioni adottate (migliorano sul periodo di giudizio, ristimate su tutto lo storico)", "",
        "```", json.dumps(keep, indent=1, ensure_ascii=False), "```"]
(OUT / "taratura_mercati.md").write_text("\n".join(rep), encoding="utf-8")
(Path(__file__).resolve().parent.parent / "engine" / "taratura_mercati.json").write_text(
    json.dumps({"rho": RHO, "famiglie": keep, "note": "vedi experiments/taratura_mercati.md"}, indent=1, ensure_ascii=False))
print("\n".join(rep))
