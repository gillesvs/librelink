"""Tests for the glucose statistics and the stored history."""

import json
import unittest
from datetime import UTC, datetime
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from custom_components.librelink.history import GlucoseHistory
from custom_components.librelink.models import Patient, PatientDetails, Reading
from custom_components.librelink.privacy import display_name
from custom_components.librelink.stats import profile, range_index, summarize

COMPONENT = Path(__file__).resolve().parents[1] / "custom_components/librelink"
NOW = 1_800_000_000
SLOT = NOW // 300


def at(slot, second=0):
    return datetime.fromtimestamp(slot * 300 + second, UTC)


class StatisticsTests(unittest.TestCase):
    """Check the published formulas and range limits."""

    def test_range_limits(self):
        values = [53, 54, 69, 70, 180, 181, 250, 251]
        self.assertEqual(
            [range_index(value) for value in values], [0, 1, 1, 2, 2, 3, 3, 4]
        )

    def test_summary(self):
        summary = summarize({1: 100, 2: 200, 3: 50, 4: 250}, 5, 5)
        self.assertEqual(summary.coverage, 80)
        self.assertEqual(summary.mean, 150)
        self.assertAlmostEqual(summary.cv, 52.705, 3)
        self.assertAlmostEqual(summary.gmi, 3.31 + 0.02392 * 150)
        self.assertEqual(summary.ranges, (25, 0, 25, 50, 0))
        self.assertTrue(summary.reliable)
        self.assertFalse(summarize({1: 100}, 5, 5).reliable)
        self.assertIsNone(summarize({}, 5, 5))

    def test_profile_uses_local_time(self):
        result = profile({0: 100, 1: 200}, 1, 1, (0, 0.5, 1), lambda slot: 60)
        self.assertEqual([row[2] for row in result], [100, 150, 200])
        self.assertIsNone(result[0][0])


class HistoryTests(unittest.IsolatedAsyncioTestCase):
    """Check how live readings and graph points are combined."""

    def setUp(self):
        saves = []
        self.saves = saves
        store = SimpleNamespace(async_delay_save=lambda *args: saves.append(args))
        for target, value in (("Store", lambda *args: store), ("time", lambda: NOW)):
            patcher = patch(f"custom_components.librelink.history.{target}", value)
            patcher.start()
            self.addCleanup(patcher.stop)
        self.history = GlucoseHistory(None)

    def test_live_readings_are_averaged_once(self):
        for second, glucose in ((0, 100), (60, 110), (60, 500), (120, 120)):
            self.history.record("p", Reading(at(SLOT, second), glucose))
        self.assertEqual(self.history.slots("p"), {SLOT: 110})
        self.assertEqual(len(self.saves), 1)

    def test_backfill_joins_near_points_and_keeps_live_values(self):
        self.history.record("p", Reading(at(SLOT - 9), 300))
        self.history.backfill(
            "p",
            [
                Reading(at(SLOT - 10), 100),
                Reading(at(SLOT - 7), 130),
                Reading(at(SLOT - 3), 200),
            ],
        )
        self.assertEqual(
            self.history.slots("p"),
            {
                SLOT - 10: 100,
                SLOT - 9: 300,
                SLOT - 8: 120,
                SLOT - 7: 130,
                SLOT - 3: 200,
            },
        )
        self.history.backfill("p", [Reading(at(SLOT - 91 * 288), 100)])
        self.assertEqual(len(self.history.slots("p")), 5)
        self.assertEqual(self.history.change("p", Reading(at(SLOT), 150)), 150 - 200)

    def test_report_is_complete_and_serializable(self):
        self.assertIsNone(self.history.report("missing")["last_24h"])
        self.history.backfill(
            "p", [Reading(at(SLOT - index), 120) for index in range(4031, -1, -1)]
        )
        report = self.history.report("p")
        json.dumps(report)
        self.assertEqual(report["last_14d"]["coverage"], 100)
        self.assertEqual(report["last_14d"]["gmi"], 6.18)
        self.assertEqual(report["day"], [120] * 288)
        self.assertIsNone(report["weeks"][2])
        self.assertEqual(len(report["days"]), 14)
        self.assertEqual({len(row) for row in report["profile"]}, {48})


class ModelTests(unittest.TestCase):
    """Check optional fields and pseudonyms."""

    def test_thresholds_and_details(self):
        patient = Patient.from_connection(
            {
                "targetLow": 70,
                "targetHigh": 0,
                "alarmRules": {"h": {"th": 240}, "l": None, "f": {"th": 55}},
                "patientDevice": {"v": "3.6.1"},
                "glucoseAlarm": None,
            }
        )
        self.assertEqual((patient.target_low, patient.target_high), (70, None))
        self.assertEqual((patient.alarm_high, patient.alarm_low), (240, None))
        self.assertEqual((patient.urgent_low, patient.app_version), (55, "3.6.1"))
        self.assertIs(patient.alarm_active, False)
        self.assertIsNone(Patient.from_connection({}).alarm_active)
        details = PatientDetails.from_graph({"graphData": [None, {}, 3]})
        self.assertEqual((details.history, details.active_sensors), ([], None))

    def test_display_name(self):
        def entry(**data):
            return SimpleNamespace(data=data)

        self.assertEqual(display_name(entry(), "id", "Jane Doe"), "Jane Doe")
        hidden = entry(hide_identity=True, aliases={"id": "Blue"})
        self.assertEqual(display_name(hidden, "id", "Jane Doe"), "Blue")
        self.assertRegex(display_name(hidden, "new", "Jo"), r"^Patient [0-9A-F]{4}$")

    def test_translations_match(self):
        def keys(value, path=""):
            if not isinstance(value, dict):
                return {path}
            return set().union(
                *(keys(item, f"{path}/{key}") for key, item in value.items())
            )

        base = keys(json.loads((COMPONENT / "strings.json").read_text("utf-8")))
        for file in (COMPONENT / "translations").iterdir():
            with self.subTest(file=file.name):
                self.assertEqual(keys(json.loads(file.read_text("utf-8"))), base)
