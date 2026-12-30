"""Date of the latest laboratory HbA1c."""

from datetime import date

from homeassistant.components.date import DateEntity
from homeassistant.core import callback
from homeassistant.helpers.entity import EntityCategory

from .const import DOMAIN
from .device import LibreLinkDevice


async def async_setup_entry(hass, config_entry, async_add_entities):
    """Attach the laboratory date to each discovered patient."""

    @callback
    def add_patients(patient_ids):
        async_add_entities(
            LabDate(config_entry.runtime_data, patient_id, "lab_hba1c_date", None, 0)
            for patient_id in patient_ids
        )

    hass.data[DOMAIN].async_add_platform(config_entry.entry_id, add_patients)


class LabDate(LibreLinkDevice, DateEntity):
    """Remember when the laboratory HbA1c was measured."""

    _attr_entity_category = EntityCategory.CONFIG
    _attr_translation_key = "lab_hba1c_date"

    @property
    def native_value(self) -> date | None:
        value = self._pool.preferences.get(self.patient_id, {}).get(self.key)
        return date.fromisoformat(value) if value else None

    async def async_set_value(self, value: date) -> None:
        self._pool.async_set_preference(self.patient_id, self.key, value.isoformat())
