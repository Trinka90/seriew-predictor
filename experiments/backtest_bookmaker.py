"""Quali bookmaker sono più precisi? Conviene pesarli invece di fare la media? (non modifica l'app)

Per ogni bookmaker presente nei file football-data (Bet365, Betway, Interwetten, Pinnacle, William Hill,
VC Bet, media, massimo) misura quanto sono giuste le sue probabilità (LogLoss, più basso = meglio), sulle
stesse partite. Poi cerca i pesi migliori sulle stagioni 23/24-24/25 e li giudica su 25/26-26/27 (mai viste).
Stesso esame per Over/Under 2.5. Controlla anche quali quote ci sono nel calendario delle prossime partite.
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

OUT = Path(__file__).resolve().parent
H = {"User-Agent": "Mozilla/5.0"}
BOOKS = {"Bet365": "B365", "Betway": "BW", "Interwetten": "IW", "Pinnacle": "PS", "William Hill": "WH",
         "VC Bet": "VC", "Media": "Avg", "Massimo": "Max"}
OU = {"Bet365": ("B365>2.5", "B365<2.5"), "Pinnacle": ("P>2.5", "P<2.5"), "Media": ("Avg>2.5", "Avg<2.5"),
      "Massimo": ("Max>2.5", "Max<2.5")}
TRAIN, TEST = ("2324", "2425"), ("2526", "2627")


def csv(url):
    r = requests.get(url, headers=H, timeout=60)
    r.raise_for_status()
    df = pd.read_csv(io.StringIO(r.content.decode("utf-8-sig", errors="replace")), on_bad_lines="skip")
    df.columns = [c.strip() for c in df.columns]
    return df


def num(df, c):
    return pd.to_numeric(df[c], errors="coerce") if c in df.columns else pd.Series(np.nan, index=df.index)


rows = []
for s in TRAIN + TEST:
    for lg in C.LEAGUES:
        try:
            df = csv(C.HIST_URL.format(season=s, league=lg))
        except Exception as e:
            print("  [!]", s, lg, e)
            continue
        df = df[df["FTR"].isin(["H", "D", "A"])] if "FTR" in df else df.iloc[0:0]
        if df.empty:
            continue
        d = pd.DataFrame({"season": s, "lg": lg, "res": df["FTR"].map({"H": 0, "D": 1, "A": 2}),
                          "goals": num(df, "FTHG") + num(df, "FTAG")})
        for nm, p in BOOKS.items():
            for k, x in zip("hda", "HDA"):
                d[f"{nm}_{k}"] = num(df, f"{p}{x}")
        for nm, (o, u) in OU.items():
            d[f"{nm}_o"], d[f"{nm}_u"] = num(df, o), num(df, u)
        rows.append(d)
        print(s, lg, len(d))
data = pd.concat(rows, ignore_index=True)


def probs(d, nm):
    q = 1 / d[[f"{nm}_h", f"{nm}_d", f"{nm}_a"]].to_numpy(float)
    return q / q.sum(1, keepdims=True), q.sum(1) - 1


def ll(p, y):
    return float(-np.log(np.clip(p[np.arange(len(y)), y], 1e-9, 1)).mean())


rep = ["# Quali bookmaker sono più precisi?", "",
       "LogLoss = quanto sono giuste le probabilità (più basso = meglio). Margine = guadagno del bookmaker.", ""]
out = {}
# --- 1X2: tutti i bookmaker sulle stesse partite
_t = data[data["season"].isin(TEST)]
cols = [n for n in BOOKS if _t[[f"{n}_h", f"{n}_d", f"{n}_a"]].notna().all(1).mean() > 0.5]   # ancora presenti oggi
m = data[[f"{n}_{k}" for n in cols for k in "hda"]].notna().all(1) & (data[[f"{n}_{k}" for n in cols for k in "hda"]] > 1).all(1)
D = data[m].reset_index(drop=True)
y = D["res"].to_numpy(int)
te = D["season"].isin(TEST).to_numpy()
tr = ~te
rep += [f"## 1X2 — {len(D)} partite con le quote di tutti ({', '.join(cols)})", "",
        "| Bookmaker | LogLoss allenamento (23-25) | LogLoss giudizio (25-27) | Margine medio |", "|---|---|---|---|"]
P = {}
for n in cols:
    P[n], mg = probs(D, n)
    rep.append(f"| {n} | {ll(P[n][tr], y[tr]):.4f} | {ll(P[n][te], y[te]):.4f} | {mg.mean()*100:.1f}% |")
    out[n] = ll(P[n][te], y[te])
books = [n for n in cols if n != "Media"]   # il massimo è un "bookmaker" a sé: la quota migliore sul mercato
# mediana e media semplice dei bookmaker veri
med = np.median(np.stack([P[n] for n in books]), 0)
med /= med.sum(1, keepdims=True)
rep.append(f"| Mediana dei bookmaker | {ll(med[tr], y[tr]):.4f} | {ll(med[te], y[te]):.4f} | — |")


# pesi ottimali (somma 1) stimati sull'allenamento: media pesata delle probabilità
def pool(w, idx):
    p = sum(wi * P[n][idx] for wi, n in zip(w, books))
    return p / p.sum(1, keepdims=True)


def fobj(z):
    w = np.exp(z) / np.exp(z).sum()
    return ll(pool(w, tr), y[tr])


z = minimize(fobj, np.zeros(len(books)), method="Nelder-Mead", options={"maxiter": 4000}).x
w = np.exp(z) / np.exp(z).sum()
pw = pool(w, te)
rep.append(f"| **Media pesata** ({', '.join(f'{n} {wi:.0%}' for n, wi in zip(books, w))}) | {fobj(z):.4f} | "
           f"**{ll(pw, y[te]):.4f}** | — |")
out["pesata"] = ll(pw, y[te])
out["pesi"] = dict(zip(books, [round(float(x), 3) for x in w]))
# Pinnacle se c'è, altrimenti media (copertura reale)
best1 = min(books, key=lambda n: ll(P[n][tr], y[tr]))
rep += ["", f"Miglior bookmaker singolo in allenamento: **{best1}**. "
        f"Differenza media → pesata sul giudizio: {(out['Media'] - out['pesata']):+.4f} "
        f"({(out['Media'] - out['pesata']) / out['Media'] * 100:+.2f}%).", ""]

# --- calibrazione per fasce del favorito: media vs pesata
rep += ["**Calibrazione sul giudizio (favorito)**", "", "| Fascia | Partite | Media: detto → uscito | Pesata: detto → uscito |", "|---|---|---|---|"]
for lo, hi in ((.4, .5), (.5, .6), (.6, .7), (.7, .8), (.8, 1.01)):
    row = []
    for p in (P["Media"][te], pw):
        f = p.argmax(1)
        pf = p.max(1)
        k = (pf >= lo) & (pf < hi)
        row.append((int(k.sum()), pf[k].mean() if k.sum() else 0, (f[k] == y[te][k]).mean() if k.sum() else 0))
    rep.append(f"| {lo:.0%}-{min(hi,1):.0%} | {row[0][0]} | {row[0][1]:.1%} → {row[0][2]:.1%} | {row[1][1]:.1%} → {row[1][2]:.1%} |")

# --- metodi per togliere il margine: proporzionale (oggi), potenza, Shin, additivo
from scipy.optimize import brentq


def m_prop(q):
    return q / q.sum(1, keepdims=True)


def m_power(q):
    out = np.empty_like(q)
    for i, r in enumerate(q):
        k = brentq(lambda k: (r ** k).sum() - 1, 0.5, 3.0) if r.sum() > 1 else 1.0
        out[i] = r ** k
    return out / out.sum(1, keepdims=True)


def m_shin(q):
    out = np.empty_like(q)
    for i, r in enumerate(q):
        S = r.sum()
        if S <= 1:
            out[i] = r / S
            continue
        def tot(z):
            return (np.sqrt(z * z + 4 * (1 - z) * r * r / S) - z).sum() / (2 * (1 - z)) - 1
        try:
            z = brentq(tot, 0.0, 0.4)
        except Exception:
            z = 0.0
        out[i] = (np.sqrt(z * z + 4 * (1 - z) * r * r / S) - z) / (2 * (1 - z))
    return out / out.sum(1, keepdims=True)


def m_add(q):
    p = q - (q.sum(1, keepdims=True) - 1) / q.shape[1]
    p = np.clip(p, 1e-4, None)
    return p / p.sum(1, keepdims=True)


rep += ["", "## Come togliere il margine (giudizio 25-27, 1X2)", "",
        "| Quote | Metodo | LogLoss | 60-70%: detto → uscito | 70-80%: detto → uscito | 80%+: detto → uscito |", "|---|---|---|---|---|---|"]
yt = y[te]
meth = {"proporzionale (oggi)": m_prop, "potenza": m_power, "Shin": m_shin, "additivo": m_add}
for bk in ("Media", "Massimo", "Bet365"):
    q = 1 / D[[f"{bk}_h", f"{bk}_d", f"{bk}_a"]].to_numpy(float)[te]
    for mn, fn in meth.items():
        p = fn(q)
        cells = []
        for lo, hi in ((.6, .7), (.7, .8), (.8, 1.01)):
            f, pf = p.argmax(1), p.max(1)
            k = (pf >= lo) & (pf < hi)
            cells.append(f"{pf[k].mean():.1%} → {(f[k] == yt[k]).mean():.1%} ({int(k.sum())})" if k.sum() else "—")
        out[f"{bk}_{mn}"] = ll(p, yt)
        rep.append(f"| {bk} | {mn} | {ll(p, yt):.4f} | " + " | ".join(cells) + " |")

# --- Over/Under 2.5
oc = [n for n in OU if (_t[[f"{n}_o", f"{n}_u"]] > 1).all(1).mean() > 0.5]
mo = data[[f"{n}_{k}" for n in oc for k in "ou"]].notna().all(1) & data["goals"].notna()
O = data[mo].reset_index(drop=True)
yo = (O["goals"] > 2.5).to_numpy(int)
teo = O["season"].isin(TEST).to_numpy()
rep += ["", f"## Over/Under 2.5 — {len(O)} partite", "", "| Bookmaker | LogLoss giudizio | Margine |", "|---|---|---|"]
PO = {}
for n in oc:
    q = 1 / O[[f"{n}_o", f"{n}_u"]].to_numpy(float)
    PO[n] = q[:, 0] / q.sum(1)
    for mn, fn in (("potenza", m_power), ("Shin", m_shin)):
        pp2 = np.clip(fn(q[teo])[:, 0], 1e-9, 1 - 1e-9)
        rep.append(f"| {n} ({mn}) | {-np.mean(yo[teo]*np.log(pp2)+(1-yo[teo])*np.log(1-pp2)):.4f} | — |")
    pp = np.clip(PO[n][teo], 1e-9, 1 - 1e-9)
    rep.append(f"| {n} | {-np.mean(yo[teo]*np.log(pp)+(1-yo[teo])*np.log(1-pp)):.4f} | {(q.sum(1)-1).mean()*100:.1f}% |")

# --- copertura nel calendario (quote delle prossime partite)
try:
    fx = csv(C.FIXTURES_URL)
    cov = {n: round(float(num(fx, f"{p}H").notna().mean()), 2) for n, p in BOOKS.items()}
    rep += ["", f"## Quote presenti nel calendario delle prossime partite ({len(fx)} partite)", "",
            " · ".join(f"{n} {v:.0%}" for n, v in cov.items())]
    out["copertura_calendario"] = cov
except Exception as e:
    rep += ["", f"Calendario non letto: {e}"]
(OUT / "backtest_bookmaker.md").write_text("\n".join(rep), encoding="utf-8")
(OUT / "backtest_bookmaker.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
print("\n".join(rep))
