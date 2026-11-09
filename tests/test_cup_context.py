import datetime as dt
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch, Mock

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
import cup_context as CC
import coppe
import config as C
from db import connect


def competition(summary="Semifinals - 2nd Leg", state="pre"):
    return {"date": dt.date.today().isoformat() + "T20:00Z", "neutralSite": False,
            "notes": [{"headline": summary}], "status": {"type": {"state": state}},
            "competitors": [
                {"homeAway": "away", "team": {"displayName": "Away FC"}, "aggregateScore": "2"},
                {"homeAway": "home", "team": {"displayName": "Home FC"}, "aggregateScore": "1"}],
            "odds": [{"provider": {"name": "Test"}, "moneyline": {
                "home": {"close": {"odds": "+100"}}, "draw": {"close": {"odds": "+250"}},
                "away": {"close": {"odds": "+300"}}}}]}


class CupContextTests(unittest.TestCase):
    def test_observed_espn_phase_fields(self):
        final = CC.extract({"season": {"slug": "final"}},
                           {"altGameNote": "UEFA Champions League, Final"}, None)
        self.assertEqual(final["fase"], "Finale")
        semi = CC.extract({"season": {"slug": "semifinals"}},
                          {"series": {"title": "Semifinals"},
                           "notes": [{"headline": "2nd Leg"}]}, None)
        self.assertEqual((semi["fase"], semi["gara"]), ("Semifinale", 2))

    def test_return_aggregate_respects_home_away(self):
        c = CC.extract({"id": "123"}, competition(), "2026-11-09T20:00+00:00")
        self.assertEqual((c["fase"], c["gara"]), ("Semifinale", 2))
        self.assertEqual(c["aggregato_prepartita"], {"casa": 1, "ospite": 2})
        self.assertEqual(c["evento_id"], "123")

    def test_final_does_not_imply_neutral_site(self):
        source = competition("Final")
        del source["neutralSite"]
        c = CC.extract({}, source, None)
        self.assertEqual(c["fase"], "Finale")
        self.assertIsNone(c["campo_neutro"])
        self.assertIsNone(c["qualificazione"])

    def test_phases_and_legs(self):
        for text, phase, leg in [("Quarter-finals - 1st Leg", "Quarti di finale", 1),
                                 ("Semi-final - Second Leg", "Semifinale", 2),
                                 ("Round of 16", "Ottavi di finale", None),
                                 ("League Phase", "Fase campionato", None),
                                 ("Final", "Finale", None)]:
            with self.subTest(text=text):
                c = CC.extract({}, competition(text), None)
                self.assertEqual((c["fase"], c["gara"]), (phase, leg))

    def test_missing_values_never_become_zero_or_false(self):
        c = CC.extract({"season": {"slug": "regular-season"}}, {"notes": None}, None)
        self.assertIsNone(c["fase"])
        self.assertIsNone(c["campo_neutro"])
        self.assertIsNone(c["aggregato_prepartita"])

    def test_live_and_finished_aggregate_not_used_as_prematch(self):
        for state in ("in", "post"):
            self.assertIsNone(CC.extract({}, competition(state=state), None)["aggregato_prepartita"])

    def test_incomplete_aggregate_is_flagged(self):
        c = competition()
        del c["competitors"][0]["aggregateScore"]
        result = CC.extract({}, c, None)
        self.assertIsNone(result["aggregato_prepartita"])
        self.assertIn("aggregato", result["dati_mancanti"])

    def test_bad_scores_rejected(self):
        for value in (True, "-1", "nan", "1.5", "2-1", None):
            c = competition()
            c["competitors"][0]["aggregateScore"] = value
            self.assertIsNone(CC.extract({}, c, None)["aggregato_prepartita"])

    def test_zero_aggregate_valid(self):
        c = competition()
        for team in c["competitors"]:
            team["aggregateScore"] = {"value": 0}
        self.assertEqual(CC.extract({}, c, None)["aggregato_prepartita"], {"casa": 0, "ospite": 0})

    def test_ambiguous_leg_not_guessed(self):
        c = CC.extract({}, competition("1st leg 1-0; 2nd leg pending"), None)
        self.assertIsNone(c["gara"])

    def test_database_is_additive_and_keys_isolate_fixtures(self):
        with connect(":memory:") as con:
            con.executescript(CC.SCHEMA)
            context = CC.extract({}, competition(), "now")
            CC.save(con, "UCL", "2026-11-09", "H", "A", context)
            self.assertEqual(CC.load(con, "UCL", "2026-11-09", "H", "A"), context)
            self.assertIsNone(CC.load(con, "UEL", "2026-11-09", "H", "A")["fase"])
            self.assertIsNone(CC.load(con, "UCL", "2026-11-10", "H", "A")["fase"])
            self.assertEqual(len(con.execute("PRAGMA table_info(espn_soccer)").fetchall()), 18)

    def test_update_export_and_probabilities_unchanged_by_context(self):
        event = {"id": "test-event", "competitions": [competition()]}
        response = Mock(ok=True)
        response.json.return_value = {"events": [event]}
        history = pd.DataFrame(columns=["home", "away"])
        with connect(":memory:") as con, patch.object(C, "COPPE", {"UCL": {"espn": "test"}}), \
                patch.object(coppe, "DAYS", (0, 0)), patch.object(coppe.requests, "get", return_value=response), \
                patch.object(coppe.X, "load_manual", return_value={}):
            counts = coppe.update(con)
            self.assertEqual(counts, {"partite": 1, "con_quote": 1})
            first = coppe.export(con, history)[0]
            self.assertEqual(first["contesto_coppa"]["gara"], 2)
            self.assertEqual(first["ambito_pronostico"], "90_minuti")
            self.assertIsNone(first["probabilita_qualificazione"])
            self.assertAlmostEqual(sum(first["mercati"][k] for k in ("1", "X", "2")), 1)
            json.dumps(first, allow_nan=False)
            con.execute("DELETE FROM cup_context")
            second = coppe.export(con, history)[0]
            self.assertEqual(first["mercati"], second["mercati"])
            self.assertEqual(first["quote"], second["quote"])
            self.assertIsNone(second["contesto_coppa"]["fase"])


if __name__ == "__main__":
    unittest.main()
