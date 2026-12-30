"""Common patient entity for LibreLink."""

from __future__ import annotations

from datetime import timedelta

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity import Entity
from homeassistant.util.dt import utcnow

from .const import ATTRIBUTION, DOMAIN, NAME, VERSION
from .coordinator import LibreLinkDataUpdateCoordinator
from .models import Measurement, Patient
from .privacy import display_name, hides_identity


class LibreLinkDevice(Entity):
    """Attach an entity to one patient, independent of the API response order."""

    _attr_should_poll = False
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
        self._pool = coordinator.hass.data[DOMAIN]
        self._hides_identity = hides_identity(coordinator.config_entry)
        self.patient_id = patient_id
        self.key = key
        self._max_age = timedelta(minutes=max_age)
        self._attr_unique_id = f"{patient_id}_{key}"
        # An explicit None would hide the name supplied by the translations.
        if name is not None:
            self._attr_name = name
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, patient_id)},
            name=display_name(
                coordinator.config_entry, patient_id, coordinator.data[patient_id].name
            ),
            model=NAME,
            sw_version=VERSION,
            manufacturer=NAME,
        )

    async def async_added_to_hass(self) -> None:
        """Receive updates from whichever account currently supplies this patient."""
        await super().async_added_to_hass()
        self.async_on_remove(
            async_dispatcher_connect(
                self.hass,
                f"{DOMAIN}_update_{self.patient_id}",
                self.async_write_ha_state,
            )
        )

    @property
    def available(self) -> bool:
        """Mark this entity unavailable when its patient is missing."""
        return self.patient is not None

    @property
    def patient(self) -> Patient | None:
        """Return the patient's current API data."""
        source = self._pool.source(self.patient_id)
        if source is None or not source.last_update_success:
            return None
        return source.data.get(self.patient_id)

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
