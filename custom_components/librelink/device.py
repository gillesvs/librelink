"""Common patient entity for LibreLink."""

from __future__ import annotations

from typing import Any

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import ATTRIBUTION, DOMAIN, NAME, VERSION
from .coordinator import LibreLinkDataUpdateCoordinator


class LibreLinkDevice(CoordinatorEntity[LibreLinkDataUpdateCoordinator]):
    """Attach an entity to one patient, independent of the API response order."""

    _attr_has_entity_name = True
    _attr_attribution = ATTRIBUTION

    def __init__(
        self,
        coordinator: LibreLinkDataUpdateCoordinator,
        patient_id: str,
        key: str,
        name: str,
    ) -> None:
        """Initialize the entity with its existing registry identifiers."""
        super().__init__(coordinator, context=patient_id)
        self.patient_id = patient_id
        self.key = key
        self._attr_unique_id = f"{patient_id}_{key}"
        self._attr_name = name
        patient = coordinator.data[patient_id]
        patient_name = (
            f"{patient.get('firstName') or ''} {patient.get('lastName') or ''}"
        )
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, patient_id)},
            name=patient_name.strip() or NAME,
            model=VERSION,
            manufacturer=NAME,
        )

    @property
    def available(self) -> bool:
        """Mark this entity unavailable when its patient is missing."""
        return super().available and self.patient_id in self.coordinator.data

    @property
    def patient(self) -> dict[str, Any]:
        """Return the patient's current API data."""
        return self.coordinator.data.get(self.patient_id, {})

    @property
    def measurement(self) -> dict[str, Any]:
        """Return the latest reading when the API provides one."""
        measurement = self.patient.get("glucoseMeasurement")
        return measurement if isinstance(measurement, dict) else {}
