"""Keep the glucose history needed for statistics longer than the recorder does."""

from __future__ import annotations

from collections.abc import Iterable
from datetime import UTC, datetime, timedelta
from math import isfinite
from time import time
from typing import Any

from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .const import DOMAIN, LOGGER, MMOL_L
from .models import Reading
from .stats import SLOT_SECONDS, SLOTS_PER_DAY, Summary, profile, summarize

RETENTION_DAYS = 90
_SAVE_INTERVAL = 3600
_MAX_GAP_SLOTS = 3
_MGDL_PER_MMOLL = 18.0182
_MAX_HOLD = timedelta(minutes=15)


def slot_of(timestamp: datetime) -> int:
    """Return the five-minute slot that contains a timestamp."""
    return int(timestamp.timestamp()) // SLOT_SECONDS


class GlucoseHistory:
    """Store one value per five minutes and patient for ninety days."""

    def __init__(self, hass: HomeAssistant) -> None:
        self.hass = hass
        self._store: Store[dict[str, Any]] = Store(hass, 1, f"{DOMAIN}.history")
        self._slots: dict[str, dict[int, int]] = {}
        self._running: dict[str, tuple[int, datetime, float, int]] = {}
        self._cache: dict[str, tuple[int, dict[tuple[int, int], Summary | None]]] = {}
        self._imported: set[str] = set()
        self._saved_at = 0.0

    async def async_load(self) -> None:
        """Restore the history, ignoring anything unusable."""
        data = await self._store.async_load() or {}
        for patient_id, days in data.get("patients", {}).items():
            slots = self._slots.setdefault(patient_id, {})
            for day, values in days.items():
                start = int(day) * SLOTS_PER_DAY
                slots.update(
                    (start + index, value)
                    for index, value in enumerate(values)
                    if value is not None
                )
        self._imported = set(data.get("imported", []))

    def slots(self, patient_id: str) -> dict[int, int]:
        """Return the patient's values by slot."""
        return self._slots.get(patient_id, {})

    @callback
    def record(self, patient_id: str, reading: Reading) -> None:
        """Average the live readings received during the same five minutes."""
        slot = slot_of(reading.timestamp)
        total, count = reading.glucose, 1
        if (running := self._running.get(patient_id)) and running[0] == slot:
            if reading.timestamp <= running[1]:
                return
            total, count = running[2] + reading.glucose, running[3] + 1
        self._running[patient_id] = (slot, reading.timestamp, total, count)
        self._set(patient_id, {slot: round(total / count)}, replace=True)

    @callback
    def backfill(self, patient_id: str, readings: Iterable[Reading]) -> None:
        """Fill missing slots, joining points up to fifteen minutes apart."""
        values: dict[int, int] = {}
        previous: tuple[int, float] | None = None
        for reading in readings:
            slot = slot_of(reading.timestamp)
            values[slot] = round(reading.glucose)
            if previous and 1 < slot - previous[0] <= _MAX_GAP_SLOTS:
                step = (reading.glucose - previous[1]) / (slot - previous[0])
                for missing in range(previous[0] + 1, slot):
                    values[missing] = round(
                        previous[1] + step * (missing - previous[0])
                    )
            previous = (slot, reading.glucose)
        self._set(patient_id, values, replace=False)

    @callback
    def _set(self, patient_id: str, values: dict[int, int], *, replace: bool) -> None:
        slots = self._slots.setdefault(patient_id, {})
        now = int(time()) // SLOT_SECONDS
        oldest = now - RETENTION_DAYS * SLOTS_PER_DAY
        changed = False
        for slot, value in values.items():
            if oldest < slot <= now + 1 and (
                slots.get(slot) != value if replace else slot not in slots
            ):
                slots[slot] = value
                changed = True
        if not changed:
            return
        for slot in [slot for slot in slots if slot <= oldest]:
            del slots[slot]
        self._cache.pop(patient_id, None)
        self._schedule_save()

    @callback
    def _schedule_save(self) -> None:
        """Write hourly at most; the graph restores recent data after a crash."""
        if time() - self._saved_at >= _SAVE_INTERVAL:
            self._saved_at = time()
            self._store.async_delay_save(self._serialize, _SAVE_INTERVAL)

    @callback
    def _serialize(self) -> dict[str, Any]:
        patients: dict[str, dict[str, list[int | None]]] = {}
        for patient_id, slots in self._slots.items():
            days: dict[str, list[int | None]] = {}
            for slot, value in slots.items():
                day, index = divmod(slot, SLOTS_PER_DAY)
                days.setdefault(str(day), [None] * SLOTS_PER_DAY)[index] = value
            patients[patient_id] = days
        return {"patients": patients, "imported": sorted(self._imported)}

    async def async_forget(self, patient_id: str) -> None:
        """Erase one patient's history."""
        self._slots.pop(patient_id, None)
        self._running.pop(patient_id, None)
        self._cache.pop(patient_id, None)
        self._imported.discard(patient_id)
        await self._store.async_save(self._serialize())

    async def async_clear(self) -> None:
        """Erase every history when the last account is removed."""
        self._slots.clear()
        self._running.clear()
        self._cache.clear()
        self._imported.clear()
        await self._store.async_remove()

    def summary(
        self, patient_id: str, slots: int, before: int = 0, now: int | None = None
    ) -> Summary | None:
        """Summarize a period that ended `before` slots ago."""
        current = int(time()) // SLOT_SECONDS if now is None else now
        cached_at, summaries = self._cache.get(patient_id, (None, {}))
        if cached_at != current:
            summaries = {}
            self._cache[patient_id] = (current, summaries)
        key = (slots, before)
        if key not in summaries:
            summaries[key] = summarize(self.slots(patient_id), current - before, slots)
        return summaries[key]

    def change(self, patient_id: str, reading: Reading) -> float | None:
        """Return the change since the value stored fifteen minutes earlier."""
        earlier = self.slots(patient_id).get(slot_of(reading.timestamp) - 3)
        return None if earlier is None else reading.glucose - earlier

    def report(self, patient_id: str) -> dict[str, Any]:
        """Return everything the dashboard cards display about the history."""
        now = int(time()) // SLOT_SECONDS
        slots = self.slots(patient_id)
        offsets: dict[int, int] = {}

        def local_minute(slot: int) -> int:
            hour = slot // 12
            if hour not in offsets:
                local = dt_util.as_local(datetime.fromtimestamp(hour * 3600, UTC))
                offsets[hour] = int(local.utcoffset().total_seconds()) // 60
            return (slot * 5 + offsets[hour]) % 1440

        def period(count: int, before: int = 0) -> dict | None:
            summary = self.summary(patient_id, count, before, now)
            return summary.as_dict() if summary else None

        week = 7 * SLOTS_PER_DAY
        today = dt_util.start_of_local_day()
        days = []
        for ago in range(14, 0, -1):
            day = dt_util.start_of_local_day(today.date() - timedelta(days=ago))
            after = dt_util.start_of_local_day(day.date() + timedelta(days=1))
            first, last = slot_of(day), slot_of(after) - 1
            summary = summarize(slots, last, last - first + 1)
            days.append(
                {
                    "date": day.date().isoformat(),
                    "in_range": round(summary.ranges[2], 1) if summary else None,
                    "values": [slots.get(slot) for slot in range(first, last + 1, 4)],
                }
            )
        return {
            "end": (now + 1) * SLOT_SECONDS,
            "slot_seconds": SLOT_SECONDS,
            "day": [
                slots.get(slot) for slot in range(now - SLOTS_PER_DAY + 1, now + 1)
            ],
            "last_24h": period(SLOTS_PER_DAY),
            "previous_24h": period(SLOTS_PER_DAY, SLOTS_PER_DAY),
            "weeks": [period(week, index * week) for index in range(4)],
            "last_14d": period(2 * week),
            "previous_14d": period(2 * week, 2 * week),
            "last_90d": period(RETENTION_DAYS * SLOTS_PER_DAY),
            "median_week": profile(slots, now, 7, (0.5,), local_minute)[0],
            "median_previous_week": profile(slots, now - week, 7, (0.5,), local_minute)[
                0
            ],
            "profile": profile(
                slots, now, 14, (0.05, 0.25, 0.5, 0.75, 0.95), local_minute
            ),
            "days": days,
        }

    async def async_import_recorder(self, patient_id: str) -> None:
        """Start from the readings already kept by Home Assistant, once."""
        if patient_id in self._imported:
            return
        self._imported.add(patient_id)
        self._schedule_save()
        if "recorder" not in self.hass.config.components:
            return
        entity_id = er.async_get(self.hass).async_get_entity_id(
            "sensor", DOMAIN, f"{patient_id}_value"
        )
        if entity_id is None:
            return
        # Imported here because the recorder is optional.
        from homeassistant.components.recorder import get_instance, history

        start = dt_util.utcnow() - timedelta(days=RETENTION_DAYS)
        try:
            states = (
                await get_instance(self.hass).async_add_executor_job(
                    history.state_changes_during_period,
                    self.hass,
                    start,
                    None,
                    entity_id,
                )
            ).get(entity_id, [])
        except Exception:  # noqa: BLE001 - statistics must never block readings
            LOGGER.debug("Could not import the recorder history", exc_info=True)
            return
        values: dict[int, int] = {}
        for index, state in enumerate(states):
            try:
                glucose = float(state.state)
            except ValueError:
                continue
            if not isfinite(glucose) or glucose <= 0:
                continue
            if state.attributes.get("unit_of_measurement") == MMOL_L:
                glucose *= _MGDL_PER_MMOLL
            until = state.last_changed + _MAX_HOLD
            if index + 1 < len(states):
                until = min(until, states[index + 1].last_changed)
            until = min(until, dt_util.utcnow())
            for slot in range(slot_of(state.last_changed), slot_of(until) + 1):
                values[slot] = round(glucose)
        self._set(patient_id, values, replace=False)
