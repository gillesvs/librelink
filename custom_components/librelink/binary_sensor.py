"""Binary sensor platform for LibreLink."""

from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import CONF_MAX_READING_AGE, DEFAULT_MAX_READING_AGE, DOMAIN
from .coordinator import LibreLinkConfigEntry
from .device import LibreLinkDevice


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: LibreLinkConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Create high and low indicators for the existing and future patients."""
    coordinator = config_entry.runtime_data
    max_age = config_entry.data.get(CONF_MAX_READING_AGE, DEFAULT_MAX_READING_AGE)

    @callback
    def add_patients(patient_ids: list[str]) -> None:
        async_add_entities(
            [
                LibreLinkBinarySensor(coordinator, patient_id, key, name, max_age)
                for patient_id in patient_ids
                for key, name in (("isHigh", "Is High"), ("isLow", "Is Low"))
            ]
        )

    hass.data[DOMAIN].async_add_platform(config_entry.entry_id, add_patients)


class LibreLinkBinarySensor(LibreLinkDevice, BinarySensorEntity):
    """Expose the high or low flag for a recent reading."""

    @property
    def available(self) -> bool:
        """Do not publish an active glucose flag from a stale reading."""
        return super().available and self.has_fresh_measurement

    @property
    def is_on(self) -> bool | None:
        """Return the reading's flag, if LibreLinkUp provides it."""
        if (reading := self.measurement) is not None:
            return reading.is_high if self.key == "isHigh" else reading.is_low
        return None
