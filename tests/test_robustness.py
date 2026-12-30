"""Replay published responses and damaged data against the parsers and history."""

import copy
import random
import unittest
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace
from unittest.mock import patch
from zoneinfo import ZoneInfo

from homeassistant.util import dt as dt_util

from custom_components.librelink.history import GlucoseHistory
from custom_components.librelink.models import (
    Patient,
    PatientDetails,
    Reading,
    readings,
)

# Shape of a LibreLinkUp connection as published by its users, without identity.
CONNECTION = {
    "id": "x",
    "patientId": "x",
    "country": "DE",
    "status": 2,
    "firstName": "John",
    "lastName": "Doe",
    "targetLow": 70,
    "targetHigh": 130,
    "uom": 1,
    "sensor": {"deviceId": "", "sn": "x", "a": 1652400270, "w": 60, "pt": 4},
    "alarmRules": {
        "c": True,
        "h": {"on": True, "th": 130, "thmm": 7.2, "d": 1440, "f": 0.1},
        "f": {"th": 55, "thmm": 3, "d": 30, "tl": 10, "tlmm": 0.6},
        "l": {"on": True, "th": 70, "thmm": 3.9, "d": 1440, "tl": 10, "tlmm": 0.6},
        "nd": {"i": 20, "r": 5, "l": 6},
        "p": 5,
        "r": 5,
        "std": {},
    },
    "glucoseMeasurement": {
        "FactoryTimestamp": "5/21/2022 1:38:50 PM",
        "Timestamp": "5/21/2022 3:38:50 PM",
        "type": 1,
        "ValueInMgPerDl": 91,
        "TrendArrow": 3,
        "TrendMessage": None,
        "MeasurementColor": 1,
        "GlucoseUnits": 1,
        "Value": 91,
        "isHigh": False,
        "isLow": False,
    },
    "glucoseAlarm": None,
    "patientDevice": {
        "did": "x",
        "dtid": 40068,
        "v": "3.3.1",
        "ll": 65,
        "hl": 130,
        "u": 1653016896,
        "fixedLowAlarmValues": {"mgdl": 60, "mmoll": 3.3},
        "alarms": False,
    },
    "created": 1652399545,
}
JUNK = (
    None,
    True,
    -1,
    0,
    1e400,
    float("nan"),
    "",
    "x",
    [],
    {},
    [None],
    {"a": 1},
    10**30,
)


def damaged(value, random_source):
    """Return a copy with one random field replaced or removed."""
    result = copy.deepcopy(value)
    node = result
    while True:
        keys = list(node) if isinstance(node, dict) else range(len(node))
        if not keys:
            return result
        key = random_source.choice(list(keys))
        if isinstance(node[key], (dict, list)) and random_source.random() < 0.7:
            node = node[key]
            continue
        if random_source.random() < 0.2:
            del node[key]
        else:
            node[key] = random_source.choice(JUNK)
        return result


class PayloadTests(unittest.TestCase):
    """Parse published responses, then thousands of damaged variants."""

    def test_published_connection(self):
        patient = Patient.from_connection(CONNECTION)
        self.assertEqual(patient.name, "John Doe")
        self.assertEqual(
            patient.measurement.timestamp, datetime(2022, 5, 21, 13, 38, 50, tzinfo=UTC)
        )
        self.assertEqual(
            (patient.measurement.glucose, patient.measurement.trend), (91, 3)
        )
        self.assertEqual((patient.target_low, patient.target_high), (70, 130))
        self.assertEqual(
            (patient.alarm_low, patient.alarm_high, patient.urgent_low), (70, 130, 55)
        )
        self.assertIs(patient.alarm_active, False)

    def test_damaged_payloads_never_raise(self):
        source = random.Random(1)
        graph = {
            "connection": CONNECTION,
            "activeSensors": [{"sensor": CONNECTION["sensor"]}],
            "graphData": [CONNECTION["glucoseMeasurement"]] * 5,
        }
        for _ in range(5000):
            Patient.from_connection(damaged(CONNECTION, source))
            details = PatientDetails.from_graph(damaged(graph, source))
            for reading in details.history:
                self.assertGreater(reading.glucose, 0)
            readings(damaged(graph["graphData"], source))


class LongRunTests(unittest.TestCase):
    """Follow a history through saves, restarts, gaps and clock changes."""

    def setUp(self):
        self.now = 0.0
        self.saved = None
        self.addCleanup(dt_util.set_default_time_zone, dt_util.get_default_time_zone())
        store = SimpleNamespace(async_delay_save=self.save)
        for target, value in (
            ("custom_components.librelink.history.Store", lambda *args: store),
            ("custom_components.librelink.history.time", lambda: self.now),
            (
                "homeassistant.util.dt.now",
                lambda zone=None: datetime.fromtimestamp(
                    self.now, zone or dt_util.get_default_time_zone()
                ),
            ),
        ):
            patcher = patch(target, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        self.store = store
        self.saves = 0

    def save(self, serialize, _delay):
        self.saves += 1
        self.saved = serialize

    def test_hundred_days_stay_bounded_and_survive_restart(self):
        history = GlucoseHistory(None)
        start = 1_790_000_000
        for minute in range(0, 100 * 1440, 5):
            self.now = start + minute * 60
            if minute % 1440 < 60:  # One hour without readings every day.
                continue
            history.record(
                "p", Reading(datetime.fromtimestamp(self.now, UTC), 100 + minute % 120)
            )
        slots = history.slots("p")
        self.assertLessEqual(len(slots), 90 * 288)
        self.assertGreater(len(slots), 85 * 276)
        self.assertLessEqual(self.saves, 100 * 24 + 1)
        report = history.report("p")
        self.assertAlmostEqual(report["last_90d"]["coverage"], 100 * 23 / 24, delta=0.5)
        for period in (report["last_24h"], report["last_14d"], *report["weeks"]):
            self.assertAlmostEqual(sum(period["ranges"]), 100, places=1)

        restored = GlucoseHistory(None)

        async def load():
            return self.saved()

        self.store.async_load = load
        coroutine = restored.async_load()
        with self.assertRaises(StopIteration):
            coroutine.send(None)
        self.assertEqual(restored.slots("p"), slots)
        self.assertEqual(restored.report("p"), report)

    def test_clock_changes_and_unusual_time_zones(self):
        for name, day, slots_in_day in (
            ("Europe/Paris", (2026, 10, 25), 300),
            ("Europe/Paris", (2027, 3, 28), 276),
            ("Australia/Lord_Howe", (2027, 4, 4), 294),
            ("Asia/Kathmandu", (2027, 1, 5), 288),
        ):
            with self.subTest(zone=name, day=day):
                zone = ZoneInfo(name)
                dt_util.set_default_time_zone(zone)
                self.now = (
                    datetime(*day, 12, tzinfo=zone) + timedelta(days=1)
                ).timestamp()
                history = GlucoseHistory(None)
                history.backfill(
                    "p",
                    [
                        Reading(
                            datetime.fromtimestamp(self.now - 300 * index, UTC), 100
                        )
                        for index in range(16 * 288, -1, -1)
                    ],
                )
                changed = history.report("p")["days"][-1]
                self.assertEqual(
                    changed["date"], datetime(*day, tzinfo=UTC).date().isoformat()
                )
                self.assertEqual(changed["in_range"], 100)
                self.assertEqual(len(changed["values"]), -(-slots_in_day // 4))
                self.assertNotIn(None, changed["values"])

    def test_profile_places_a_meal_at_its_local_hour(self):
        dt_util.set_default_time_zone(ZoneInfo("Europe/Paris"))
        zone = ZoneInfo("Europe/Paris")
        self.now = datetime(2027, 1, 20, 12, tzinfo=zone).timestamp()
        history = GlucoseHistory(None)
        points = []
        for index in range(14 * 288, -1, -1):
            moment = datetime.fromtimestamp(self.now - 300 * index, UTC)
            points.append(
                Reading(moment, 200 if moment.astimezone(zone).hour == 8 else 100)
            )
        history.backfill("p", points)
        median = history.report("p")["profile"][2]
        self.assertEqual(
            [i for i, value in enumerate(median) if value == 200], [16, 17]
        )


if __name__ == "__main__":
    unittest.main()
