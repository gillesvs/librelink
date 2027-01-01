"""Keep the carbohydrates and insulin entered by hand, and the personal ratios."""

from __future__ import annotations

from datetime import datetime, time, timedelta
from typing import Any
from uuid import uuid4

from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .const import DOMAIN

RETENTION = timedelta(days=90)
KINDS = ("rapid", "basal")
STEPS = (0.1, 0.5, 1)
MAX_CARBS = 500
MAX_INSULIN = 100
MAX_GRAMS = 150


def clean_ratios(ranges: list[dict[str, Any]]) -> list[dict[str, float]]:
    """Sort the time ranges; each one lasts until the next one starts.

    Describing a range by its start alone makes gaps and overlaps impossible.
    """
    cleaned = sorted(
        ({"start": item["start"], "grams": item["grams"]} for item in ranges),
        key=lambda item: item["start"],
    )
    starts = [item["start"] for item in cleaned]
    if len(set(starts)) != len(starts):
        raise ValueError("duplicate_start")
    return cleaned


def intake_time(clock: time | None, now: datetime) -> datetime:
    """Return the latest past moment that matches a local clock time."""
    if clock is None:
        return now
    local = dt_util.as_local(now)
    day = local.date()
    if (clock.hour, clock.minute) > (local.hour, local.minute):
        day -= timedelta(days=1)
    return datetime.combine(day, clock, local.tzinfo)


class Journal:
    """Store ninety days of intakes per patient."""

    def __init__(self, hass: HomeAssistant) -> None:
        self._store: Store[dict[str, Any]] = Store(
            hass, 1, f"{DOMAIN}.journal", private=True
        )
        self._intakes: dict[str, list[dict[str, Any]]] = {}

    async def async_load(self) -> None:
        """Restore the intakes."""
        self._intakes = (await self._store.async_load() or {}).get("patients", {})

    def intakes(self, patient_id: str) -> list[dict[str, Any]]:
        """Return the patient's intakes, oldest first."""
        return self._intakes.get(patient_id, [])

    async def async_add(
        self,
        patient_id: str,
        when: datetime,
        kind: str,
        carbs: float | None,
        insulin: float | None,
    ) -> dict[str, Any]:
        """Record one intake and write it at once: it cannot be recovered later."""
        intake: dict[str, Any] = {
            "id": uuid4().hex,
            "t": int(when.timestamp()),
            "kind": kind,
        }
        if carbs:
            intake["carbs"] = round(carbs, 1)
        if insulin:
            intake["insulin"] = round(insulin, 2)
        oldest = (dt_util.utcnow() - RETENTION).timestamp()
        kept = [item for item in self.intakes(patient_id) if item["t"] > oldest]
        self._intakes[patient_id] = sorted([*kept, intake], key=lambda item: item["t"])
        await self._async_save()
        return intake

    async def async_delete(self, patient_id: str, intake_id: str) -> bool:
        """Remove one intake and tell whether it existed."""
        before = self.intakes(patient_id)
        after = [item for item in before if item["id"] != intake_id]
        if len(after) == len(before):
            return False
        self._intakes[patient_id] = after
        await self._async_save()
        return True

    async def _async_save(self) -> None:
        await self._store.async_save({"patients": self._intakes})

    async def async_forget(self, patient_id: str) -> None:
        """Erase one patient's intakes."""
        if self._intakes.pop(patient_id, None) is not None:
            await self._async_save()

    async def async_clear(self) -> None:
        """Erase every intake."""
        self._intakes.clear()
        await self._store.async_remove()

    @callback
    def totals(self, patient_id: str, start: float, end: float) -> dict | None:
        """Add up a period, and count the days that have at least one intake."""
        rapid = basal = carbs = 0.0
        days = set()
        for item in self.intakes(patient_id):
            if not start <= item["t"] < end:
                continue
            days.add(dt_util.as_local(dt_util.utc_from_timestamp(item["t"])).date())
            carbs += item.get("carbs", 0)
            if item["kind"] == "basal":
                basal += item.get("insulin", 0)
            else:
                rapid += item.get("insulin", 0)
        if not days:
            return None
        return {
            "rapid": round(rapid, 2),
            "basal": round(basal, 2),
            "carbs": round(carbs, 1),
            "days": len(days),
        }
