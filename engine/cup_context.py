"""Contesto ESPN delle coppe, descrittivo: non altera le probabilità di mercato.

I dati assenti restano null. L'aggregato è utilizzabile solo prima del calcio
d'inizio e soltanto se entrambi i punteggi sono esplicitamente disponibili.
"""
import json
import re


SCHEMA = """
CREATE TABLE IF NOT EXISTS cup_context(
  league TEXT, date TEXT, home TEXT, away TEXT, payload TEXT NOT NULL,
  PRIMARY KEY(league, home, away, date));
"""


def _score(value):
    if isinstance(value, dict):
        value = value.get("value")
    if isinstance(value, bool) or value is None:
        return None
    text = str(value)
    return int(float(text)) if re.fullmatch(r"\d+(?:\.0+)?", text) else None


def extract(event, competition, observed_at):
    series = competition.get("series") or {}
    notes = [n.get("headline") for n in (competition.get("notes") or []) if isinstance(n, dict)]
    # ESPN espone il turno anche in altGameNote e season.slug (es. final).
    # Slug generici come regular-season restano senza una fase riconosciuta.
    slug = (event.get("season") or {}).get("slug")
    descriptions = [competition.get("altGameNote"), series.get("title"), series.get("summary"),
                    slug.replace("-", " ") if isinstance(slug, str) else None, *notes]
    descriptions = [x.strip() for x in descriptions if isinstance(x, str) and x.strip()]
    text = " · ".join(dict.fromkeys(descriptions))
    lower = text.lower()
    phase = None
    for pattern, label in (
        (r"\bsemi[- ]?finals?\b|\bsemifinali?\b", "Semifinale"),
        (r"\bquarter[- ]?finals?\b|\bquarti\b", "Quarti di finale"),
        (r"\bround of 16\b|\bottavi\b", "Ottavi di finale"),
        (r"\bround of 32\b|\bsedicesimi\b", "Sedicesimi di finale"),
        (r"\bfinals?\b|\bfinale\b", "Finale"),
        (r"\bleague phase\b|\bfase campionato\b", "Fase campionato"),
        (r"\bgroup stage\b|\bfase a gironi\b", "Fase a gironi"),
    ):
        if re.search(pattern, lower):
            phase = label
            break
    leg = None
    if re.search(r"\b(?:1st|first) leg\b|\bandata\b", lower):
        leg = 1
    if re.search(r"\b(?:2nd|second) leg\b|\britorno\b", lower):
        # Un testo che descrive entrambe le gare non identifica quella corrente.
        leg = 2 if leg is None else None
    neutral = competition.get("neutralSite")
    neutral = neutral if isinstance(neutral, bool) else None
    state = ((competition.get("status") or {}).get("type") or {}).get("state")
    competitors = {c.get("homeAway"): c for c in (competition.get("competitors") or [])}
    aggregate = None
    if state == "pre" and leg == 2:
        home = _score(competitors.get("home", {}).get("aggregateScore"))
        away = _score(competitors.get("away", {}).get("aggregateScore"))
        if home is not None and away is not None:
            aggregate = {"casa": home, "ospite": away}
    missing = []
    if phase is None:
        missing.append("fase")
    if leg is None and phase not in ("Finale", "Fase campionato", "Fase a gironi"):
        missing.append("andata_ritorno")
    if neutral is None:
        missing.append("campo_neutro")
    if leg == 2 and aggregate is None:
        missing.append("aggregato")
    return {"fase": phase, "gara": leg, "campo_neutro": neutral,
            "aggregato_prepartita": aggregate, "descrizione_fonte": text or None,
            "fonte": "ESPN", "evento_id": str(event.get("id")) if event.get("id") else None,
            "rilevato_il": observed_at, "dati_mancanti": missing,
            "ambito": "90_minuti", "qualificazione": None,
            "correzione_contesto_applicata": False}


def save(con, league, date, home, away, context):
    con.execute("INSERT OR REPLACE INTO cup_context VALUES(?,?,?,?,?)",
                (league, date, home, away, json.dumps(context, ensure_ascii=False)))


def load(con, league, date, home, away):
    row = con.execute("SELECT payload FROM cup_context WHERE league=? AND date=? AND home=? AND away=?",
                      (league, date, home, away)).fetchone()
    if row:
        return json.loads(row[0])
    context = extract({}, {}, None)
    context["fonte"] = None
    return context
