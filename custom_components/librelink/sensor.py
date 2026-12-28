"""Sensor platform for LibreLink."""

from __future__ import annotations

from datetime import datetime, timedelta

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.const import CONF_UNIT_OF_MEASUREMENT, UnitOfTime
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
                    ("value", "Glucose Measurement", glucose_unit),
                    ("trend", "Trend", None),
                    ("sensor", "Active Sensor", "days"),
                    ("delay", "Minutes since update", UnitOfTime.MINUTES),
                    ("last_measurement", None, None),
                    ("expected_end", None, None),
                    ("last_sync", None, None),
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
                if self.native_unit_of_measurement == MMOL_L:
                    return round(
                        BloodGlucoseConcentrationConverter.convert(
                            value, MG_DL, MMOL_L
                        ),
                        1,
                    )
                return int(value)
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
        return {
            "Serial number": patient.sensor_serial,
            "Activation date": dt_util.as_local(activation),
            "patientId": self.patient_id,
            "Patient": patient.name,
        }
