"""Per-patient lifetime configuration."""

from typing import ClassVar

from homeassistant.components.select import SelectEntity
from homeassistant.core import callback
from homeassistant.helpers.entity import EntityCategory

from .const import DOMAIN
from .device import LibreLinkDevice


async def async_setup_entry(hass, config_entry, async_add_entities):
    """Attach the lifetime setting to each discovered patient."""

    @callback
    def add_patients(patient_ids):
        async_add_entities(
            LifetimeSelect(config_entry.runtime_data, patient_id, "lifetime", None, 0)
            for patient_id in patient_ids
        )

    hass.data[DOMAIN].async_add_platform(config_entry.entry_id, add_patients)


class LifetimeSelect(LibreLinkDevice, SelectEntity):
    """Configure the expected wear duration."""

    _attr_entity_category = EntityCategory.CONFIG
    _attr_translation_key = "lifetime"
    _attr_options: ClassVar[list[str]] = ["unspecified", "14", "15", "custom"]

    @property
    def current_option(self):
        return self._pool.preferences.get(self.patient_id, {}).get(
            self.key, "unspecified"
        )

    async def async_select_option(self, option):
        self._pool.async_set_preference(self.patient_id, self.key, option)
