"""Per-patient lifetime configuration."""

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.const import UnitOfTime
from homeassistant.core import callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity import EntityCategory

from .const import DOMAIN
from .device import LibreLinkDevice


async def async_setup_entry(hass, config_entry, async_add_entities):
    """Attach the lifetime setting to each discovered patient."""

    @callback
    def add_patients(patient_ids):
        async_add_entities(
            LifetimeNumber(
                config_entry.runtime_data, patient_id, "custom_days", None, 0
            )
            for patient_id in patient_ids
        )

    hass.data[DOMAIN].async_add_platform(config_entry.entry_id, add_patients)


class LifetimeNumber(LibreLinkDevice, NumberEntity):
    """Configure the expected wear duration."""

    _attr_entity_category = EntityCategory.CONFIG
    _attr_translation_key = "custom_days"
    _attr_native_min_value = 1
    _attr_native_max_value = 365
    _attr_native_step = 1
    _attr_mode = NumberMode.BOX
    _attr_native_unit_of_measurement = UnitOfTime.DAYS

    @property
    def native_value(self):
        return self._pool.preferences.get(self.patient_id, {}).get(self.key, 14)

    async def async_set_native_value(self, value):
        if not value.is_integer():
            raise HomeAssistantError("Enter a whole number of days")
        self._pool.async_set_preference(self.patient_id, self.key, int(value))
