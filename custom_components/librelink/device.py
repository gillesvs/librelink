"""Common patient entity for LibreLink."""

from __future__ import annotations

from datetime import timedelta

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.util.dt import utcnow

from .const import ATTRIBUTION, DOMAIN, NAME, VERSION
from .coordinator import LibreLinkDataUpdateCoordinator
from .models import Measurement, Patient


class LibreLinkDevice(CoordinatorEntity[LibreLinkDataUpdateCoordinator]):
    """Attach an entity to one patient, independent of the API response order."""

    _attr_has_entity_name = True
    _attr_attribution = ATTRIBUTION

    def __init__(
        self,
        coordinator: LibreLinkDataUpdateCoordinator,
        patient_id: str,
        key: str,
        name: str | None,
        max_age: int,
    ) -> None:
        super().__init__(coordinator, context=patient_id)
        self.patient_id = patient_id
        self.key = key
        self._max_age = timedelta(minutes=max_age)
        self._attr_unique_id = f"{patient_id}_{key}"
        self._attr_name = name
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, patient_id)},
            name=coordinator.data[patient_id].name or NAME,
            model=NAME,
            sw_version=VERSION,
            manufacturer=NAME,
        )

    @property
    def available(self) -> bool:
        """Mark this entity unavailable when its patient is missing."""
        return super().available and self.patient is not None

    @property
    def patient(self) -> Patient | None:
        """Return the patient's current API data."""
        return self.coordinator.data.get(self.patient_id)

    @property
    def measurement(self) -> Measurement | None:
        """Return the latest reading when the API provides one."""
        return patient.measurement if (patient := self.patient) else None

    @property
    def measurement_age(self) -> timedelta | None:
        """Return the current age of the latest reading."""
        return measurement.age(utcnow()) if (measurement := self.measurement) else None

    @property
    def has_fresh_measurement(self) -> bool:
        """Determine whether a value should still be used by automations."""
        age = self.measurement_age
        return age is not None and age <= self._max_age
