"""Sensor platform for LibreLink."""

from __future__ import annotations

from datetime import UTC, datetime

from homeassistant.components.sensor import SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_UNIT_OF_MEASUREMENT
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.util import dt as dt_util

from .const import (
    DOMAIN,
    GLUCOSE_TREND_ICON,
    GLUCOSE_TREND_MESSAGE,
    GLUCOSE_VALUE_ICON,
    MG_DL,
    MMOL_DL_TO_MG_DL,
    MMOL_L,
)
from .device import LibreLinkDevice

API_TIMESTAMP_FORMAT = "%m/%d/%Y %I:%M:%S %p"


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up glucose sensors for the account's patients."""
    coordinator = hass.data[DOMAIN][config_entry.entry_id]
    glucose_unit = config_entry.data.get(CONF_UNIT_OF_MEASUREMENT, MG_DL)
    async_add_entities(
        LibreLinkSensor(coordinator, patient_id, key, name, unit)
        for patient_id in coordinator.data
        for key, name, unit in (
            ("value", "Glucose Measurement", glucose_unit),
            ("trend", "Trend", None),
            ("sensor", "Active Sensor", "days"),
            ("delay", "Minutes since update", "min"),
        )
    )


class LibreLinkSensor(LibreLinkDevice, SensorEntity):
    """Expose a measurement or sensor status for one patient."""

    def __init__(self, coordinator, patient_id, key, name, unit) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator, patient_id, key, name)
        self._attr_native_unit_of_measurement = unit

    @property
    def native_value(self) -> int | float | str | None:
        """Return the latest measurement or sensor status."""
        if self.key == "sensor":
            if activation := self._sensor_activation:
                return (dt_util.utcnow() - activation).days
        elif self.key == "value":
            value = self.measurement.get("ValueInMgPerDl")
            if type(value) in (int, float):
                if self.native_unit_of_measurement == MMOL_L:
                    return round(value / MMOL_DL_TO_MG_DL, 1)
                return int(value)
        elif self.key == "trend":
            if trend := self._trend:
                return GLUCOSE_TREND_MESSAGE[trend - 1]
        elif self.key == "delay" and (timestamp := self._measurement_time):
            return int((dt_util.utcnow() - timestamp).total_seconds() / 60)
        return None

    @property
    def _trend(self) -> int | None:
        """Return a known trend code."""
        trend = self.measurement.get("TrendArrow")
        if type(trend) is int and 1 <= trend <= len(GLUCOSE_TREND_MESSAGE):
            return trend
        return None

    @property
    def _measurement_time(self) -> datetime | None:
        """Prefer the UTC factory timestamp and support the older local timestamp."""
        measurement = self.measurement
        for field in ("FactoryTimestamp", "Timestamp"):
            value = measurement.get(field)
            if isinstance(value, str):
                try:
                    timestamp = datetime.strptime(value, API_TIMESTAMP_FORMAT)
                    if field == "FactoryTimestamp":
                        return timestamp.replace(tzinfo=UTC)
                    return dt_util.as_utc(timestamp)
                except ValueError:
                    continue
        return None

    @property
    def _sensor_activation(self) -> datetime | None:
        """Return the sensor activation time when available."""
        sensor = self.patient.get("sensor")
        if isinstance(sensor, dict) and type(timestamp := sensor.get("a")) in (
            int,
            float,
        ):
            try:
                return datetime.fromtimestamp(timestamp, tz=UTC)
            except (ValueError, OverflowError, OSError):
                pass
        return None

    @property
    def icon(self) -> str:
        """Show the trend icon for measurements with a known trend."""
        if self.key in ("value", "trend") and (trend := self._trend):
            return GLUCOSE_TREND_ICON[trend - 1]
        return GLUCOSE_VALUE_ICON

    @property
    def extra_state_attributes(self) -> dict | None:
        """Describe the active sensor."""
        if self.key != "sensor" or not (activation := self._sensor_activation):
            return None
        patient = self.patient
        sensor = patient["sensor"]
        return {
            "Serial number": f"{sensor.get('pt', '')} {sensor.get('sn', '')}".strip(),
            "Activation date": dt_util.as_local(activation),
            "patientId": self.patient_id,
            "Patient": (
                f"{(patient.get('lastName') or '').upper()} "
                f"{patient.get('firstName') or ''}"
            ).strip(),
        }
