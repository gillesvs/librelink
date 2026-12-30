"""Per-patient lifetime configuration."""

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.const import PERCENTAGE, UnitOfTime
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
            entity
            for patient_id in patient_ids
            for entity in (
                LifetimeNumber(
                    config_entry.runtime_data, patient_id, "custom_days", None, 0
                ),
                LabNumber(config_entry.runtime_data, patient_id, "lab_hba1c", None, 0),
            )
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


class LabNumber(LibreLinkDevice, NumberEntity):
    """Record the latest laboratory HbA1c to compare it with the estimate."""

    _attr_entity_category = EntityCategory.CONFIG
    _attr_translation_key = "lab_hba1c"
    _attr_native_min_value = 3
    _attr_native_max_value = 20
    _attr_native_step = 0.1
    _attr_mode = NumberMode.BOX
    _attr_native_unit_of_measurement = PERCENTAGE

    @property
    def native_value(self):
        return self._pool.preferences.get(self.patient_id, {}).get(self.key)

    async def async_set_native_value(self, value):
        self._pool.async_set_preference(self.patient_id, self.key, round(value, 1))
