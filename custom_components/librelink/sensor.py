"""Sensor platform for LibreLink."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import ClassVar

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.const import CONF_UNIT_OF_MEASUREMENT, PERCENTAGE, UnitOfTime
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.util import dt as dt_util
from homeassistant.util.unit_conversion import BloodGlucoseConcentrationConverter

from .const import (
    CONF_MAX_READING_AGE,
    DEFAULT_MAX_READING_AGE,
    DOMAIN,
    GLUCOSE_TREND_ICON,
    GLUCOSE_TREND_MESSAGE,
    GLUCOSE_VALUE_ICON,
    MG_DL,
    MMOL_L,
)
from .coordinator import LibreLinkConfigEntry, LibreLinkDataUpdateCoordinator
from .device import LibreLinkDevice
from .models import Patient
from .stats import RANGE_NAMES, SLOTS_PER_DAY, Summary, range_index

_TREND_STATES = [
    "falling_fast",
    "falling",
    "stable",
    "rising",
    "rising_fast",
]
_DAY = SLOTS_PER_DAY
_TWO_WEEKS = 14 * SLOTS_PER_DAY


@dataclass(frozen=True)
class Statistic:
    """Describe a sensor computed from the stored history."""

    key: str
    slots: int
    value: Callable[[Summary], float]
    glucose: bool = False


STATISTICS = (
    Statistic("mean_24h", _DAY, lambda s: s.mean, glucose=True),
    Statistic("in_range_24h", _DAY, lambda s: s.ranges[2]),
    Statistic("mean_14d", _TWO_WEEKS, lambda s: s.mean, glucose=True),
    Statistic("in_range_14d", _TWO_WEEKS, lambda s: s.ranges[2]),
    Statistic("below_range_14d", _TWO_WEEKS, lambda s: s.ranges[0] + s.ranges[1]),
    Statistic("above_range_14d", _TWO_WEEKS, lambda s: s.ranges[3] + s.ranges[4]),
    Statistic("variability_14d", _TWO_WEEKS, lambda s: s.cv),
    Statistic("gmi_14d", _TWO_WEEKS, lambda s: s.gmi),
    Statistic("coverage_14d", _TWO_WEEKS, lambda s: s.coverage),
)

THRESHOLDS: dict[str, Callable[[Patient], float | None]] = {
    "target_low": lambda p: p.target_low,
    "target_high": lambda p: p.target_high,
    "alarm_low": lambda p: p.alarm_low,
    "alarm_high": lambda p: p.alarm_high,
    "urgent_low": lambda p: p.urgent_low,
}


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: LibreLinkConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Create glucose sensors for the account's existing and future patients."""
    coordinator = config_entry.runtime_data
    glucose_unit = config_entry.data.get(CONF_UNIT_OF_MEASUREMENT, MG_DL)
    max_age = config_entry.data.get(CONF_MAX_READING_AGE, DEFAULT_MAX_READING_AGE)

    @callback
    def add_patients(patient_ids: list[str]) -> None:
        async_add_entities(
            [
                LibreLinkSensor(coordinator, patient_id, key, name, unit, max_age)
                for patient_id in patient_ids
                for key, name, unit in (
                    ("value", None, glucose_unit),
                    ("trend", "Trend", None),
                    ("sensor", None, "days"),
                    ("delay", None, UnitOfTime.MINUTES),
                    ("last_measurement", None, None),
                    ("expected_end", None, None),
                    ("last_sync", None, None),
                )
            ]
            + [
                extra
                for patient_id in patient_ids
                for extra in (
                    GlucoseTrendSensor(
                        coordinator, patient_id, "trend_state", None, max_age
                    ),
                    GlucoseRangeSensor(coordinator, patient_id, "range", None, max_age),
                    GlucoseChangeSensor(coordinator, patient_id, glucose_unit, max_age),
                    LogbookSensor(coordinator, patient_id, "last_event", None, max_age),
                    AppVersionSensor(
                        coordinator, patient_id, "app_version", None, max_age
                    ),
                    *(
                        ThresholdSensor(coordinator, patient_id, key, glucose_unit)
                        for key in THRESHOLDS
                    ),
                    *(
                        StatisticSensor(coordinator, patient_id, item, glucose_unit)
                        for item in STATISTICS
                    ),
                )
            ]
        )

    hass.data[DOMAIN].async_add_platform(config_entry.entry_id, add_patients)


class LibreLinkSensor(LibreLinkDevice, SensorEntity):
    """Expose a measurement or sensor status for one patient."""

    def __init__(
        self,
        coordinator: LibreLinkDataUpdateCoordinator,
        patient_id: str,
        key: str,
        name: str | None,
        unit: str | None,
        max_age: int,
    ) -> None:
        super().__init__(coordinator, patient_id, key, name, max_age)
        self._attr_native_unit_of_measurement = unit
        if key in ("value", "sensor", "delay"):
            self._attr_translation_key = {
                "value": "glucose",
                "sensor": "active_sensor",
                "delay": "reading_age",
            }[key]
        if key == "value":
            self._attr_device_class = SensorDeviceClass.BLOOD_GLUCOSE_CONCENTRATION
            self._attr_state_class = SensorStateClass.MEASUREMENT
            self._attr_suggested_unit_of_measurement = unit
        elif key in ("last_measurement", "expected_end", "last_sync"):
            self._attr_translation_key = key
            self._attr_device_class = SensorDeviceClass.TIMESTAMP
            self._attr_entity_category = EntityCategory.DIAGNOSTIC

    @property
    def available(self) -> bool:
        """Keep age and last reading visible while a sample is stale."""
        if self.key == "last_sync":
            return self._pool.source(self.patient_id) is not None
        if self.key in ("value", "trend"):
            return super().available and self.has_fresh_measurement
        return super().available

    @property
    def native_value(self) -> int | float | str | datetime | None:
        """Return the latest measurement or sensor status."""
        if self.key == "last_sync":
            source = self._pool.source(self.patient_id)
            return source.last_sync if source else None
        if self.key == "expected_end":
            patient = self.patient
            settings = self._pool.preferences.get(self.patient_id, {})
            mode = settings.get("lifetime")
            if patient and patient.sensor_activation and mode in ("14", "15", "custom"):
                days = (
                    settings.get("custom_days", 14) if mode == "custom" else int(mode)
                )
                try:
                    return patient.sensor_activation + timedelta(days=days)
                except OverflowError:
                    return None
            return None
        if self.key == "sensor":
            if (patient := self.patient) and (activation := patient.sensor_activation):
                return max(0, (dt_util.utcnow() - activation).days)
        elif self.key == "delay":
            if (age := self.measurement_age) is not None:
                return int(age.total_seconds() // 60)
        elif (measurement := self.measurement) is not None:
            if self.key == "last_measurement":
                return (
                    measurement.timestamp if self.measurement_age is not None else None
                )
            if self.key == "value" and (value := measurement.glucose) is not None:
                return _in_unit(value, self.native_unit_of_measurement)
            if self.key == "trend" and (trend := measurement.trend) is not None:
                return GLUCOSE_TREND_MESSAGE[trend - 1]
        return None

    @property
    def icon(self) -> str:
        """Show the trend icon for measurements with a known trend."""
        if (
            self.key in ("value", "trend")
            and self.has_fresh_measurement
            and (measurement := self.measurement)
            and (trend := measurement.trend) is not None
        ):
            return GLUCOSE_TREND_ICON[trend - 1]
        return GLUCOSE_VALUE_ICON

    @property
    def extra_state_attributes(self) -> dict | None:
        """Describe the active sensor using the existing attribute names."""
        if (
            self.key != "sensor"
            or (patient := self.patient) is None
            or (activation := patient.sensor_activation) is None
        ):
            return None
        attributes = {"Activation date": dt_util.as_local(activation)}
        if not self._hides_identity:
            attributes |= {
                "Serial number": patient.sensor_serial,
                "patientId": self.patient_id,
                "Patient": patient.name,
            }
        return attributes


def _in_unit(value: float, unit: str | None) -> int | float:
    """Convert a mg/dL value to the configured unit and usual precision."""
    if unit == MMOL_L:
        return round(BloodGlucoseConcentrationConverter.convert(value, MG_DL, unit), 1)
    return int(value)


class _FreshSensor(LibreLinkDevice, SensorEntity):
    """Base for values that must disappear when the reading is too old."""

    def __init__(self, coordinator, patient_id, key, name, max_age) -> None:
        super().__init__(coordinator, patient_id, key, name, max_age)
        self._attr_translation_key = key

    @property
    def available(self) -> bool:
        return super().available and self.has_fresh_measurement


class GlucoseTrendSensor(_FreshSensor):
    """Expose the trend with translated, automation-friendly states."""

    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options: ClassVar[list[str]] = _TREND_STATES

    @property
    def native_value(self) -> str | None:
        reading = self.measurement
        if reading is None or reading.trend is None:
            return None
        return _TREND_STATES[reading.trend - 1]


class GlucoseRangeSensor(_FreshSensor):
    """Expose the consensus range of the latest reading."""

    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options: ClassVar[list[str]] = list(RANGE_NAMES)

    @property
    def native_value(self) -> str | None:
        reading = self.measurement
        if reading is None or reading.glucose is None:
            return None
        return RANGE_NAMES[range_index(reading.glucose)]


class GlucoseChangeSensor(_FreshSensor):
    """Expose the change over the last fifteen minutes."""

    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(self, coordinator, patient_id, unit, max_age) -> None:
        super().__init__(coordinator, patient_id, "change_15m", None, max_age)
        self._attr_native_unit_of_measurement = unit

    @property
    def native_value(self) -> int | float | None:
        reading = self.measurement
        if reading is None or reading.glucose is None or reading.timestamp is None:
            return None
        change = self._pool.history.change(self.patient_id, reading)
        if change is None:
            return None
        return _in_unit(change, self.native_unit_of_measurement)


class LogbookSensor(LibreLinkDevice, SensorEntity):
    """Expose when the logbook last received an event."""

    _attr_translation_key = "last_event"
    _attr_device_class = SensorDeviceClass.TIMESTAMP
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_entity_registry_enabled_default = False

    @property
    def _events(self) -> list:
        source = self._pool.source(self.patient_id)
        return source.logbooks.get(self.patient_id, []) if source else []

    @property
    def native_value(self) -> datetime | None:
        return self._events[-1].timestamp if self._events else None

    @property
    def extra_state_attributes(self) -> dict | None:
        if not (events := self._events):
            return None
        return {"events": len(events), "glucose_mg_dl": round(events[-1].glucose)}


class AppVersionSensor(LibreLinkDevice, SensorEntity):
    """Expose the version of the app that uploads the readings."""

    _attr_translation_key = "app_version"
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_entity_registry_enabled_default = False

    @property
    def native_value(self) -> str | None:
        return patient.app_version if (patient := self.patient) else None


class ThresholdSensor(LibreLinkDevice, SensorEntity):
    """Expose a target or alarm threshold set in the patient's app."""

    _attr_device_class = SensorDeviceClass.BLOOD_GLUCOSE_CONCENTRATION
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coordinator, patient_id, key, unit) -> None:
        super().__init__(coordinator, patient_id, key, None, 0)
        self._attr_translation_key = key
        self._attr_native_unit_of_measurement = unit

    @property
    def native_value(self) -> int | float | None:
        if (patient := self.patient) is None:
            return None
        value = THRESHOLDS[self.key](patient)
        if value is None:
            return None
        return _in_unit(value, self.native_unit_of_measurement)


class StatisticSensor(LibreLinkDevice, SensorEntity):
    """Expose a statistic once enough of its period has been measured."""

    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_suggested_display_precision = 0

    def __init__(self, coordinator, patient_id, item: Statistic, unit) -> None:
        super().__init__(coordinator, patient_id, item.key, None, 0)
        self._item = item
        self._attr_translation_key = item.key
        self._attr_native_unit_of_measurement = unit if item.glucose else PERCENTAGE
        if item.glucose:
            self._attr_device_class = SensorDeviceClass.BLOOD_GLUCOSE_CONCENTRATION
        if item.key == "gmi_14d" or (item.glucose and unit == MMOL_L):
            self._attr_suggested_display_precision = 1

    @property
    def available(self) -> bool:
        """Keep statistics readable while the account cannot be reached."""
        return True

    @property
    def native_value(self) -> int | float | None:
        summary = self._pool.history.summary(self.patient_id, self._item.slots)
        if summary is None:
            return None
        if self.key == "coverage_14d":
            return round(summary.coverage, 1)
        if not summary.reliable:
            return None
        value = self._item.value(summary)
        if self._item.glucose:
            return _in_unit(round(value), self.native_unit_of_measurement)
        return round(value, 1)

    @property
    def extra_state_attributes(self) -> dict | None:
        """Give the HbA1c estimate in the unit used by European laboratories."""
        if self.key != "gmi_14d" or (value := self.native_value) is None:
            return None
        return {"mmol_mol": round((value - 2.152) / 0.09148)}
