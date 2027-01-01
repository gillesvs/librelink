"""Tests for the intakes, the ratios and the health data of a phone."""

import json
import unittest
from datetime import UTC, datetime, time, timedelta
from types import SimpleNamespace
from unittest.mock import patch
from zoneinfo import ZoneInfo

from homeassistant.core import State
from homeassistant.util import dt as dt_util

from custom_components.librelink import health
from custom_components.librelink.health import HealthHistory, _Record, sign
from custom_components.librelink.journal import Journal, clean_ratios, intake_time

# 15 January 2027, 21:00 in Paris.
NOW = int(datetime(2027, 1, 15, 20, tzinfo=UTC).timestamp())
DAY = 86400


class ParisTestCase(unittest.IsolatedAsyncioTestCase):
    """Run with a fixed clock in a zone that differs from UTC."""

    def setUp(self):
        zone = dt_util.get_default_time_zone()
        dt_util.set_default_time_zone(ZoneInfo("Europe/Paris"))
        self.addCleanup(dt_util.set_default_time_zone, zone)
        patcher = patch.object(health, "time", lambda: NOW)
        patcher.start()
        self.addCleanup(patcher.stop)


class JournalTests(ParisTestCase):
    """Check how an intake is dated, kept and added up."""

    async def asyncSetUp(self):
        self.saved = []

        async def save(data):
            self.saved.append(json.loads(json.dumps(data)))

        store = SimpleNamespace(async_save=save)
        with patch("custom_components.librelink.journal.Store", lambda *a, **k: store):
            self.journal = Journal(None)

    def test_a_later_clock_time_means_yesterday(self):
        now = datetime.fromtimestamp(NOW, UTC)
        self.assertEqual(intake_time(None, now), now)
        for clock, expected in (
            (time(21, 0), "2027-01-15T21:00:00+01:00"),
            (time(8, 30), "2027-01-15T08:30:00+01:00"),
            (time(21, 1), "2027-01-14T21:01:00+01:00"),
        ):
            with self.subTest(clock=clock):
                self.assertEqual(intake_time(clock, now).isoformat(), expected)

    def test_ratios_are_sorted_and_start_only_once(self):
        ranges = [{"start": 720, "grams": 10}, {"start": 360, "grams": 8.5}]
        self.assertEqual([item["start"] for item in clean_ratios(ranges)], [360, 720])
        self.assertEqual(clean_ratios([]), [])
        with self.assertRaises(ValueError):
            clean_ratios([*ranges, {"start": 360, "grams": 9}])

    async def test_totals_and_retention(self):
        now = dt_util.utcnow()
        await self.journal.async_add("p", now - timedelta(days=91), "rapid", 10, 1)
        await self.journal.async_add("p", now - timedelta(hours=1), "rapid", 60, 7.5)
        await self.journal.async_add("p", now - timedelta(hours=2), "basal", None, 18)
        last = await self.journal.async_add("p", now, "rapid", 15, None)
        self.assertNotIn("insulin", last)
        items = self.journal.intakes("p")
        self.assertEqual([item.get("carbs") for item in items], [None, 60, 15])
        end = now.timestamp() + 1
        total = self.journal.totals("p", end - DAY, end)
        self.assertEqual(
            (total["rapid"], total["basal"], total["carbs"]), (7.5, 18, 75)
        )
        self.assertIsNone(self.journal.totals("p", 0, 1))
        self.assertIsNone(self.journal.totals("other", 0, end))
        self.assertTrue(await self.journal.async_delete("p", last["id"]))
        self.assertFalse(await self.journal.async_delete("p", last["id"]))
        self.assertEqual(len(self.saved[-1]["patients"]["p"]), 2)
        await self.journal.async_forget("p")
        self.assertEqual(self.saved[-1], {"patients": {}})


class RecordTests(ParisTestCase):
    """Check how each kind of value is filed."""

    def setUp(self):
        super().setUp()
        self.record = _Record()
        self.history = HealthHistory.__new__(HealthHistory)
        self.history._records = {"p": self.record}

    def test_a_daily_total_is_spread_between_two_values(self):
        start = NOW - 3600
        self.record.add("active_calories", 300, start, False)
        self.record.add("active_calories", 390, start + 900, False)
        values = self.record.slots["active_calories"]
        self.assertEqual(list(values.values()), [30, 30, 30])
        # A correction, a long silence and an old value add nothing.
        self.record.add("active_calories", 380, start + 1200, False)
        self.record.add("active_calories", 900, start + 1200 + 5401, False)
        self.record.add("active_calories", 950, start, False)
        self.assertEqual(sum(values.values()), 90)
        self.assertEqual(self.record.daily["active_calories"], {"2027-01-15": 900})

    def test_a_total_restarts_at_midnight(self):
        midnight = dt_util.start_of_local_day(
            datetime.fromtimestamp(NOW, UTC)
        ).timestamp()
        self.record.add("active_calories", 2000, midnight - 600, False)
        self.record.add("active_calories", 20, midnight + 600, False)
        self.assertEqual(sum(self.record.slots["active_calories"].values()), 20)
        self.assertEqual(
            self.record.daily["active_calories"],
            {"2027-01-14": 2000, "2027-01-15": 20},
        )

    def test_nights_are_filed_under_the_morning(self):
        def night(minutes, day, hour, dated=True):
            when = datetime(2027, 1, day, hour, tzinfo=ZoneInfo("Europe/Paris"))
            self.record.add("sleep", minutes, when.timestamp(), dated)

        night(420, 10, 7)
        night(45, 10, 15)  # A nap does not replace the night.
        night(200, 10, 23)  # Falling asleep late belongs to the next morning.
        night(400, 11, 7)
        night(400, 12, 7)  # The same duration with its own date is a new night.
        night(400, 14, 9, dated=False)  # The same value after a restart is not.
        self.assertEqual(
            self.record.daily["sleep"],
            {"2027-01-10": 420, "2027-01-11": 400, "2027-01-12": 400},
        )

    def test_efforts_from_calories_heart_rate_or_exercise(self):
        slot = NOW // 300 - 100
        self.assertEqual(self.history.efforts("unknown"), [])
        self.record.slots["heart_rate"] = {slot + i * 3: 130 for i in range(4)}
        efforts = self.history.efforts("p")
        self.assertEqual(
            efforts,
            [
                {
                    "start": slot * 300,
                    "minutes": 50,
                    "calories": None,
                    "heart_rate": 130,
                }
            ],
        )
        # With calories, a fast heart alone may be stress: it needs some movement.
        self.record.slots["active_calories"] = {slot - 50: 1}
        self.assertEqual(self.history.efforts("p"), [])
        self.record.slots["active_calories"] = {slot + i: 30 for i in range(6)}
        self.assertEqual(self.history.efforts("p")[0]["calories"], 180)
        # Three slots are too short; a ten-minute pause does not split an effort.
        self.record.slots = {"exercise": {slot + i: 5 for i in range(3)}}
        self.assertEqual(self.history.efforts("p"), [])
        self.record.slots = {"exercise": {slot + i: 5 for i in (0, 1, 4, 5)}}
        self.assertEqual(self.history.efforts("p")[0]["minutes"], 30)

    def test_usual_effect_needs_enough_efforts(self):
        now = NOW // 300
        glucose = dict.fromkeys(range(now - 9000, now + 1), 150)
        calories = self.record.slots.setdefault("active_calories", {})
        for count in range(1, 7):
            start = now - count * 288
            calories |= {start + i: 30 for i in range(6)}
            glucose |= {start + i: 110 for i in range(20, 37)}
            result = self.history.activity("p", glucose, now)
            self.assertEqual(result["count"], count)
            self.assertEqual(result["effect"] is not None, count >= 5)
        median = result["effect"][1]
        self.assertEqual((len(median), median[12], median[36]), (49, 0, -40))
        json.dumps(result)

    def test_unusual_values_are_personal(self):
        for day in range(20, 2, -1):
            self.record.add("temperature", 36.6 + day % 3 / 10, NOW - day * DAY, True)
            self.record.add("resting_heart_rate", 60 + day % 2, NOW - day * DAY, True)
        self.record.add("temperature", 38.4, NOW - 3600, True)
        result = self.history.signs("p")
        heat = result["signs"]["temperature"]
        self.assertEqual((heat["now"], heat["usual"]), (38.4, 36.7))
        self.assertEqual(heat["spread"], 0.5)
        self.assertTrue(heat["current"])
        # An old reading is shown but never presented as current.
        self.assertFalse(result["signs"]["resting_heart_rate"]["current"])
        self.assertIsNone(sign(36.5, [36.6] * 6, 0.5)["usual"])
        self.assertIsNone(sign(None, [], 1))

    def test_values_are_converted_and_checked(self):
        def read(metric, value, unit=None, **attributes):
            state = State(
                "sensor.x", str(value), {"unit_of_measurement": unit, **attributes}
            )
            result = health._value(metric, state)
            return None if result is None else round(result, 1)

        self.assertEqual(read("sleep", 7.5, "h"), 450)
        self.assertEqual(read("temperature", 101.3, "°F"), 38.5)
        self.assertEqual(read("active_calories", 418.4, "kJ"), 100)
        for metric, value in (
            ("heart_rate", "unavailable"),
            ("heart_rate", "nan"),
            ("heart_rate", 0),
            ("temperature", 3.7),
            ("sleep", 100000),
        ):
            with self.subTest(metric=metric, value=value):
                self.assertIsNone(read(metric, value, "°C"))
        dated = State("sensor.x", "60", {"date": "2026-09-01T06:00:00Z"})
        self.assertEqual(
            health._measured_at(dated), (datetime(2026, 9, 1, 6, tzinfo=UTC), True)
        )
        for broken in ("", "tomorrow", 12, None):
            state = State("sensor.x", "60", {"date": broken})
            self.assertEqual(health._measured_at(state), (state.last_updated, False))

    def test_storage_round_trip_and_retention(self):
        for day in range(60):
            when = NOW - (60 - day) * DAY
            self.record.add("heart_rate", 70, when, True)
            self.record.add("temperature", 36.5, when, True)
            self.record.add("steps", 5000, when, True)
        self.record.prune(NOW)
        copy = _Record(json.loads(json.dumps(self.record.as_dict())))
        self.assertEqual(copy.as_dict(), self.record.as_dict())
        self.assertEqual(len(copy.slots["heart_rate"]), 42)
        self.assertLessEqual(len(copy.daily["steps"]), 43)


if __name__ == "__main__":
    unittest.main()
