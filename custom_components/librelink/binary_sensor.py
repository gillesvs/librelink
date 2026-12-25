"""Binary sensor platform for LibreLink."""

from __future__ import annotations

from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .device import LibreLinkDevice


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up high and low glucose indicators for the account's patients."""
    coordinator = hass.data[DOMAIN][config_entry.entry_id]
    async_add_entities(
        LibreLinkBinarySensor(coordinator, patient_id, key, name)
        for patient_id in coordinator.data
        for key, name in (("isHigh", "Is High"), ("isLow", "Is Low"))
    )


class LibreLinkBinarySensor(LibreLinkDevice, BinarySensorEntity):
    """Expose a high or low reading for one patient."""

    @property
    def is_on(self) -> bool | None:
        """Return the reading's flag, if LibreLinkUp provides it."""
        value = self.measurement.get(self.key)
        return value if isinstance(value, bool) else None
