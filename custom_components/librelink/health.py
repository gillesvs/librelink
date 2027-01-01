"""Collect the health data that a patient's phone already sends to Home Assistant.

Nothing is read until sources are chosen in the integration options.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping
from datetime import datetime, timedelta
from math import isfinite
from statistics import median
from time import time
from typing import Any

from homeassistant.core import Event, HomeAssistant, State, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.event import async_track_state_change_event
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util
from homeassistant.util.unit_conversion import DurationConverter, TemperatureConverter

from .const import DOMAIN, LOGGER
from .stats import SLOT_SECONDS, SLOTS_PER_DAY, quantile

RETENTION_DAYS = 42
BASELINE_DAYS = 28
MIN_BASELINE_DAYS = 7
MIN_EFFORTS = 5
MIN_NIGHT_MINUTES = 120
GENERAL_TEMPERATURE = (36.1, 37.2)
_SAVE_INTERVAL = 900
_MAX_SPREAD_SECONDS = 5400
_EFFECT_BEFORE, _EFFECT_AFTER = 12, 36

# Sensor identifiers of the companion app: Health Connect, then Apple Health.
SOURCES: dict[str, tuple[str, ...]] = {
    "heart_rate": ("health_connect_heart_rate", "health_heart_rate"),
    "active_calories": (
        "health_connect_total_active_calories_burned",
        "health_active_energy_burned",
    ),
    "steps": ("health_connect_steps", "health_steps"),
    "exercise": ("health_apple_exercise_time",),
    "sleep": ("health_connect_sleep_duration", "health_sleep_duration"),
    "temperature": ("health_connect_body_temperature", "health_body_temperature"),
    "resting_heart_rate": (
        "health_connect_resting_heart_rate",
        "health_resting_heart_rate",
    ),
    "respiratory_rate": ("health_connect_respiratory_rate", "health_respiratory_rate"),
    "heart_rate_variability": (
        "health_connect_heart_rate_variability",
        "health_heart_rate_variability",
    ),
    "oxygen_saturation": (
        "health_connect_oxygen_saturation",
        "health_oxygen_saturation",
    ),
}
# Values outside these limits are measurement or unit errors.
_LIMITS = {
    "heart_rate": (25, 250),
    "active_calories": (0, 20000),
    "steps": (0, 200000),
    "exercise": (0, 1440),
    "sleep": (0, 1440),
    "temperature": (30, 44),
    "resting_heart_rate": (25, 150),
    "respiratory_rate": (4, 60),
    "heart_rate_variability": (1, 400),
    "oxygen_saturation": (50, 100),
}
_TOTALS = ("active_calories", "steps", "exercise")
# Smallest deviation worth showing, and how long a reading stays current.
_SIGNS = {
    "temperature": (0.5, 24),
    "resting_heart_rate": (5, 48),
    "respiratory_rate": (2, 48),
    "heart_rate_variability": (12, 48),
    "oxygen_saturation": (2, 48),
}


def detect_sources(hass: HomeAssistant, device_id: str) -> dict[str, str]:
    """Find the health sensors of one companion app device."""
    found: dict[str, str] = {}
    for entity in er.async_entries_for_device(er.async_get(hass), device_id):
        if entity.domain != "sensor" or entity.platform != "mobile_app":
            continue
        for metric, identifiers in SOURCES.items():
            if entity.unique_id.endswith(tuple(f"_{key}" for key in identifiers)):
                found[metric] = entity.entity_id
    return found


def _value(metric: str, state: State) -> float | None:
    """Convert a state to minutes, kilocalories, degrees Celsius or its own unit."""
    try:
        value = float(state.state)
    except ValueError:
        return None
    unit = state.attributes.get("unit_of_measurement")
    if metric in ("sleep", "exercise") and unit in DurationConverter.VALID_UNITS:
        value = DurationConverter.convert(value, unit, "min")
    elif metric == "heart_rate_variability" and unit in DurationConverter.VALID_UNITS:
        value = DurationConverter.convert(value, unit, "ms")
    elif metric == "temperature" and unit in TemperatureConverter.VALID_UNITS:
        value = TemperatureConverter.convert(value, unit, "°C")
    elif metric == "active_calories" and unit == "kJ":
        value /= 4.184
    low, high = _LIMITS[metric]
    return value if isfinite(value) and low <= value <= high else None


def _measured_at(state: State) -> tuple[datetime, bool]:
    """Return when the value was measured, and whether the phone said so."""
    for key in ("date", "endTime"):
        raw = state.attributes.get(key)
        parsed = raw if isinstance(raw, datetime) else dt_util.parse_datetime(str(raw))
        if parsed is not None and parsed.tzinfo is not None:
            return min(parsed, state.last_updated), True
    return state.last_updated, False


def sign(now: float | None, usual: list[float], minimum: float) -> dict | None:
    """Compare a value with the person's own recent days."""
    if now is None:
        return None
    if len(usual) < MIN_BASELINE_DAYS:
        return {"now": round(now, 1), "usual": None, "spread": None, "days": len(usual)}
    center = median(usual)
    deviation = median(abs(value - center) for value in usual)
    return {
        "now": round(now, 1),
        "usual": round(center, 1),
        "spread": round(max(minimum, 2 * 1.4826 * deviation), 2),
        "days": len(usual),
    }


def _local_date(timestamp: float) -> str:
    return dt_util.as_local(dt_util.utc_from_timestamp(timestamp)).date().isoformat()


class _Record:
    """One patient's collected data."""

    def __init__(self, data: Mapping[str, Any] | None = None) -> None:
        data = data or {}
        self.slots: dict[str, dict[int, float]] = {
            metric: {int(k): v for k, v in values.items()}
            for metric, values in data.get("slots", {}).items()
        }
        self.daily: dict[str, dict[str, float]] = data.get("daily", {})
        self.points: dict[str, list[list[float]]] = data.get("points", {})
        self.last: dict[str, tuple[float, float]] = {}

    def as_dict(self) -> dict[str, Any]:
        return {
            "slots": {
                metric: {str(k): v for k, v in values.items()}
                for metric, values in self.slots.items()
            },
            "daily": self.daily,
            "points": self.points,
        }

    def prune(self, now: float) -> None:
        oldest = now - RETENTION_DAYS * 86400
        for values in self.slots.values():
            for slot in [s for s in values if s * SLOT_SECONDS < oldest]:
                del values[slot]
        for values in self.daily.values():
            for day in [d for d in values if d < _local_date(oldest)]:
                del values[day]
        for metric, points in self.points.items():
            self.points[metric] = [point for point in points if point[0] >= oldest]

    def add(self, metric: str, value: float, when: float, dated: bool) -> None:
        """File one value according to what its metric means."""
        if metric == "heart_rate":
            values = self.slots.setdefault(metric, {})
            slot = int(when) // SLOT_SECONDS
            known = values.get(slot)
            values[slot] = round(value if known is None else (known + value) / 2)
        elif metric in _TOTALS:
            self._add_total(metric, value, when)
        elif metric == "sleep":
            self._add_night(value, when, dated)
        else:
            points = self.points.setdefault(metric, [])
            if points and (
                when <= points[-1][0] or (not dated and points[-1][1] == value)
            ):
                return
            points.append([int(when), round(value, 2)])

    def _add_total(self, metric: str, value: float, when: float) -> None:
        """Spread the increase since the previous value over the time between."""
        previous = self.last.get(metric)
        if previous and when < previous[0]:
            return
        self.last[metric] = (when, value)
        day = _local_date(when)
        daily = self.daily.setdefault(metric, {})
        daily[day] = max(daily.get(day, 0), round(value, 1))
        if metric == "steps" or previous is None:
            return
        since, before = previous
        if _local_date(since) != day:
            before = 0
            since = max(
                since,
                dt_util.start_of_local_day(
                    dt_util.utc_from_timestamp(when)
                ).timestamp(),
            )
        increase = value - before
        if increase <= 0 or when - since > _MAX_SPREAD_SECONDS:
            return
        last = int(when) // SLOT_SECONDS
        first = min(last, int(since) // SLOT_SECONDS + 1)
        values = self.slots.setdefault(metric, {})
        for slot in range(first, last + 1):
            values[slot] = round(values.get(slot, 0) + increase / (last - first + 1), 2)

    def _add_night(self, minutes: float, when: float, dated: bool) -> None:
        """Keep the longest sleep of each night, filed under the morning after."""
        nights = self.daily.setdefault("sleep", {})
        if minutes < MIN_NIGHT_MINUTES:
            return
        # An undated value seen again, after a restart for example, is not new.
        if not dated and nights and nights[max(nights)] == round(minutes):
            return
        day = _local_date(when + 6 * 3600)
        nights[day] = max(nights.get(day, 0), round(minutes))


class HealthHistory:
    """Follow the chosen sensors and keep six weeks of their values."""

    def __init__(self, hass: HomeAssistant) -> None:
        self.hass = hass
        self._store: Store[dict[str, Any]] = Store(
            hass, 1, f"{DOMAIN}.health", private=True
        )
        self._records: dict[str, _Record] = {}
        self._sources: dict[str, dict[str, str]] = {}
        self._tracked: dict[str, list[tuple[str, str]]] = {}
        self._unsubscribe: Callable[[], None] | None = None
        self._saved_at = 0.0

    async def async_load(self) -> None:
        """Restore the data and resume listening."""
        data = await self._store.async_load() or {}
        self._sources = data.get("sources", {})
        self._records = {
            key: _Record(value) for key, value in data.get("patients", {}).items()
        }
        self._listen()

        @callback
        def renamed(event: Event) -> None:
            if event.data.get("old_entity_id") in self._tracked:
                self._listen()

        if self.hass is not None:
            self.hass.bus.async_listen(er.EVENT_ENTITY_REGISTRY_UPDATED, renamed)

    def sources(self, patient_id: str) -> dict[str, str]:
        """Return the current entity ID of each chosen source."""
        registry = er.async_get(self.hass)
        return {
            metric: er.async_resolve_entity_id(registry, source) or source
            for metric, source in self._sources.get(patient_id, {}).items()
        }

    def connected(self, patient_id: str) -> bool:
        """Tell whether the user chose at least one source."""
        return bool(self._sources.get(patient_id))

    async def async_configure(self, patient_id: str, chosen: dict[str, str]) -> None:
        """Follow these entities; without any, erase what was collected."""
        before = self.sources(patient_id)
        registry = er.async_get(self.hass)
        if not chosen:
            await self.async_forget(patient_id)
            return
        # The registry identifier survives a renamed entity.
        self._sources[patient_id] = {
            metric: entry.id if (entry := registry.async_get(entity_id)) else entity_id
            for metric, entity_id in chosen.items()
        }
        record = self._records.setdefault(patient_id, _Record())
        for metric in SOURCES:
            if before.get(metric) != chosen.get(metric):
                record.last.pop(metric, None)
                for values in (record.slots, record.daily, record.points):
                    values.pop(metric, None)
        self._listen()
        for metric, entity_id in chosen.items():
            if before.get(metric) != entity_id:
                await self._async_import(patient_id, metric, entity_id)
        await self._store.async_save(self._serialize())

    @callback
    def _listen(self) -> None:
        if self._unsubscribe:
            self._unsubscribe()
            self._unsubscribe = None
        self._tracked = {}
        for patient_id in self._sources:
            for metric, entity_id in self.sources(patient_id).items():
                self._tracked.setdefault(entity_id, []).append((patient_id, metric))
        if self._tracked:
            self._unsubscribe = async_track_state_change_event(
                self.hass, list(self._tracked), self._changed
            )

    @callback
    def _changed(self, event: Event) -> None:
        if (state := event.data["new_state"]) is None:
            return
        for patient_id, metric in self._tracked.get(state.entity_id, ()):
            self._file(patient_id, metric, state)
        if time() - self._saved_at >= _SAVE_INTERVAL:
            self._saved_at = time()
            self._store.async_delay_save(self._serialize, _SAVE_INTERVAL)

    @callback
    def _file(self, patient_id: str, metric: str, state: State) -> None:
        if (value := _value(metric, state)) is None:
            return
        when, dated = _measured_at(state)
        if when.timestamp() < time() - RETENTION_DAYS * 86400:
            return
        self._records.setdefault(patient_id, _Record()).add(
            metric, value, when.timestamp(), dated
        )

    async def _async_import(self, patient_id: str, metric: str, entity_id: str) -> None:
        """Start from the values already recorded by Home Assistant."""
        states: Iterable[State] = ()
        if "recorder" in self.hass.config.components:
            # Imported here because the recorder is optional.
            from homeassistant.components.recorder import get_instance, history

            try:
                states = (
                    await get_instance(self.hass).async_add_executor_job(
                        history.state_changes_during_period,
                        self.hass,
                        dt_util.utcnow() - timedelta(days=RETENTION_DAYS),
                        None,
                        entity_id,
                    )
                ).get(entity_id, [])
            except Exception:  # noqa: BLE001 - live values must still be collected
                LOGGER.debug("Could not import the health history", exc_info=True)
        for state in states:
            self._file(patient_id, metric, state)
        if state := self.hass.states.get(entity_id):
            self._file(patient_id, metric, state)

    @callback
    def _serialize(self) -> dict[str, Any]:
        for record in self._records.values():
            record.prune(time())
        return {
            "sources": self._sources,
            "patients": {key: value.as_dict() for key, value in self._records.items()},
        }

    async def async_forget(self, patient_id: str) -> None:
        """Stop following one patient and erase their data."""
        known = self._sources.pop(patient_id, None), self._records.pop(patient_id, None)
        if any(item is not None for item in known):
            self._listen()
            await self._store.async_save(self._serialize())

    async def async_clear(self) -> None:
        """Erase everything."""
        self._sources.clear()
        self._records.clear()
        self._listen()
        await self._store.async_remove()

    # --- results ---------------------------------------------------------

    def nights(self, patient_id: str) -> dict[str, float]:
        """Return the minutes slept, by the date of the morning."""
        record = self._records.get(patient_id)
        return record.daily.get("sleep", {}) if record else {}

    def efforts(self, patient_id: str) -> list[dict[str, Any]]:
        """Recognise efforts: the companion app does not send workouts.

        Five minutes count when 4 kcal a minute were burned, when Apple Health
        counted exercise, or when the heart beat 45 times a minute faster than at
        rest. An effort lasts at least 20 minutes, with pauses up to 10 minutes.
        """
        if (record := self._records.get(patient_id)) is None:
            return []
        calories = record.slots.get("active_calories", {})
        exercise = record.slots.get("exercise", {})
        heart = _bridge(record.slots.get("heart_rate", {}))
        resting = record.points.get("resting_heart_rate")
        fast = (resting[-1][1] if resting else 65) + 45

        def active(slot: int) -> bool:
            rate = calories.get(slot, 0) / 5
            return (
                rate >= 4
                or exercise.get(slot, 0) / 5 >= 0.6
                or (heart.get(slot, 0) >= fast and (rate >= 2 or not calories))
            )

        runs: list[list[int]] = []
        for slot in sorted({*calories, *exercise, *heart}):
            if not active(slot):
                continue
            if runs and slot - runs[-1][1] <= 3:
                runs[-1][1] = slot
            else:
                runs.append([slot, slot])
        efforts = []
        for first, last in runs:
            if last - first + 1 < 4:
                continue
            slots = range(first, last + 1)
            burned = sum(calories.get(slot, 0) for slot in slots)
            beats = [heart[slot] for slot in slots if slot in heart]
            efforts.append(
                {
                    "start": first * SLOT_SECONDS,
                    "minutes": len(slots) * 5,
                    "calories": round(burned) if burned else None,
                    "heart_rate": round(sum(beats) / len(beats)) if beats else None,
                }
            )
        return efforts

    def activity(
        self, patient_id: str, glucose: Mapping[int, int], now: int
    ) -> dict[str, Any]:
        """Return the last day, and the usual glucose around an effort."""
        record = self._records.get(patient_id) or _Record()
        heart = _bridge(record.slots.get("heart_rate", {}))
        today = _local_date(time())
        window = range(now - SLOTS_PER_DAY + 1, now + 1)
        efforts = self.efforts(patient_id)
        recent = []
        curves = []
        for effort in efforts:
            start = effort["start"] // SLOT_SECONDS
            before = glucose.get(start)
            if start + effort["minutes"] // 5 >= window[0]:
                later = glucose.get(start + 24)
                known = before is not None and later is not None
                recent.append({**effort, "change": later - before if known else None})
            if (
                before is not None
                and now - 30 * SLOTS_PER_DAY < start <= now - _EFFECT_AFTER
            ):
                curves.append(
                    [
                        None if (value := glucose.get(slot)) is None else value - before
                        for slot in range(
                            start - _EFFECT_BEFORE, start + _EFFECT_AFTER + 1
                        )
                    ]
                )
        effect = None
        if len(curves) >= MIN_EFFORTS:
            columns = [
                sorted(value for value in column if value is not None)
                for column in zip(*curves, strict=True)
            ]
            effect = [
                [
                    quantile(column, share) if len(column) >= 3 else None
                    for column in columns
                ]
                for share in (0.25, 0.5, 0.75)
            ]
        return {
            "heart_rate": [
                round(heart[slot]) if slot in heart else None for slot in window
            ]
            if heart
            else None,
            "efforts": recent,
            "count": len(curves),
            "needed": MIN_EFFORTS,
            "effect": effect,
            "today": {
                metric: record.daily[metric].get(today, 0)
                for metric in _TOTALS
                if record.daily.get(metric)
            },
            "resting": self._sign(record, "resting_heart_rate"),
        }

    def signs(self, patient_id: str) -> dict[str, Any]:
        """Compare each vital sign with the person's usual values."""
        record = self._records.get(patient_id) or _Record()
        since = time() - 14 * 86400
        return {
            "general_temperature": GENERAL_TEMPERATURE,
            "temperatures": [
                point
                for point in record.points.get("temperature", [])
                if point[0] > since
            ],
            "signs": {
                metric: result
                for metric in _SIGNS
                if (result := self._sign(record, metric)) is not None
            },
        }

    def _sign(self, record: _Record, metric: str) -> dict | None:
        points = record.points.get(metric)
        if not points:
            return None
        minimum, hours = _SIGNS[metric]
        now = time()
        days: dict[str, list[float]] = {}
        for when, value in points:
            if now - (BASELINE_DAYS + 2) * 86400 < when < now - 2 * 86400:
                days.setdefault(_local_date(when), []).append(value)
        when, value = points[-1]
        result = sign(value, [median(values) for values in days.values()], minimum)
        return {**result, "at": when, "current": now - when <= hours * 3600}


def _bridge(values: Mapping[int, float]) -> dict[int, float]:
    """Join heart rates up to twenty minutes apart."""
    joined: dict[int, float] = {}
    previous = None
    for slot in sorted(values):
        if previous is not None and 1 < slot - previous <= 4:
            step = (values[slot] - values[previous]) / (slot - previous)
            for missing in range(previous + 1, slot):
                joined[missing] = values[previous] + step * (missing - previous)
        joined[slot] = values[slot]
        previous = slot
    return joined
