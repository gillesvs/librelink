"""Coordinate patient ownership for accounts sharing the same patient."""

from collections.abc import Callable

from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.storage import Store

from .const import DOMAIN
from .coordinator import LibreLinkDataUpdateCoordinator
from .health import HealthHistory
from .history import GlucoseHistory
from .journal import Journal


class PatientPool:
    """Assign each patient to the first active account that discovers the patient."""

    def __init__(self, hass: HomeAssistant) -> None:
        self.hass = hass
        self._store = Store(hass, 1, f"{DOMAIN}.lifetimes")
        self.preferences = {}
        self.history = GlucoseHistory(hass)
        self.journal = Journal(hass)
        self.health = HealthHistory(hass)
        self._sources: dict[str, str] = {}
        self._coordinators: dict[str, LibreLinkDataUpdateCoordinator] = {}
        self._owners: dict[str, str] = {}
        self._refresh_listeners: dict[str, Callable[[], None]] = {}
        self._platforms: dict[str, list[Callable[[list[str]], None]]] = {}

    async def async_load(self):
        """Restore lifetime choices across restarts and account handovers."""
        self.preferences = await self._store.async_load() or {}
        await self.history.async_load()
        await self.journal.async_load()
        await self.health.async_load()

    async def async_forget(self, patient_id: str) -> None:
        """Erase the settings and history of a patient removed by the user."""
        self.preferences.pop(patient_id, None)
        await self._store.async_save(self.preferences)
        await self.history.async_forget(patient_id)
        await self.journal.async_forget(patient_id)
        await self.health.async_forget(patient_id)

    async def async_clear(self) -> None:
        """Erase all stored data after the last account has been removed."""
        self.preferences.clear()
        await self._store.async_remove()
        await self.history.async_clear()
        await self.journal.async_clear()
        await self.health.async_clear()

    @callback
    def async_set_preference(self, patient_id, key, value):
        self.preferences.setdefault(patient_id, {})[key] = value
        self._store.async_delay_save(lambda: self.preferences, 1)
        async_dispatcher_send(self.hass, f"{DOMAIN}_update_{patient_id}")

    @callback
    def async_add_entry(
        self, entry_id: str, coordinator: LibreLinkDataUpdateCoordinator
    ) -> None:
        """Track discoveries even if this account currently has no entities."""
        self._coordinators[entry_id] = coordinator
        self._platforms[entry_id] = []
        self._refresh_listeners[entry_id] = coordinator.async_add_listener(
            lambda: self._async_discover(entry_id)
        )
        self._async_discover()

    @callback
    def async_add_platform(
        self, entry_id: str, add_patients: Callable[[list[str]], None]
    ) -> None:
        """Dispatch the current and future patients assigned to this entry."""
        added: set[str] = set()

        @callback
        def add_unseen(patient_ids: list[str]) -> None:
            unseen = [
                patient_id for patient_id in patient_ids if patient_id not in added
            ]
            if unseen:
                add_patients(unseen)
                added.update(unseen)

        self._platforms[entry_id].append(add_unseen)
        self._async_discover()

    @callback
    def async_remove_entry(self, entry_id: str) -> None:
        """Transfer shared patients after the previous platform has unloaded."""
        self._refresh_listeners.pop(entry_id)()
        del self._coordinators[entry_id]
        del self._platforms[entry_id]
        self._owners = {
            patient_id: owner
            for patient_id, owner in self._owners.items()
            if owner != entry_id
        }
        self._async_discover()

    def owner(self, patient_id: str) -> LibreLinkDataUpdateCoordinator | None:
        """Return the account whose entry holds this patient's entities."""
        return self._coordinators.get(self._owners.get(patient_id, ""))

    def source(self, patient_id: str) -> LibreLinkDataUpdateCoordinator | None:
        """Return the account currently providing this patient's readings."""
        return self._coordinators.get(self._sources.get(patient_id, ""))

    @callback
    def _async_discover(self, refreshed: str | None = None) -> None:
        """Keep current owners across transient failures and newly added accounts."""
        for entry_id, coordinator in self._coordinators.items():
            if not coordinator.last_update_success:
                continue
            owned_patients = [
                patient_id
                for patient_id in coordinator.data
                if self._owners.setdefault(patient_id, entry_id) == entry_id
            ]
            for add_patients in self._platforms[entry_id]:
                add_patients(owned_patients)

        for patient_id in self._sources.keys() - self._owners.keys():
            del self._sources[patient_id]
        for patient_id in self._owners:
            old = self._sources.get(patient_id)
            source = self._coordinators.get(old)
            if source is None or (
                source.last_update_success and patient_id not in source.data
            ):
                self._sources.pop(patient_id, None)
                for entry_id, coordinator in self._coordinators.items():
                    if (
                        coordinator.last_update_success
                        and patient_id in coordinator.data
                    ):
                        self._sources[patient_id] = entry_id
                        break
            active = self._sources.get(patient_id)
            if old != active or (active is not None and active == refreshed):
                async_dispatcher_send(self.hass, f"{DOMAIN}_update_{patient_id}")
