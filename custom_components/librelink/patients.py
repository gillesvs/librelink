"""Coordinate patient ownership for accounts sharing the same patient."""

from collections.abc import Callable

from homeassistant.core import callback

from .coordinator import LibreLinkDataUpdateCoordinator


class PatientPool:
    """Assign each patient to the first active account that discovers the patient."""

    def __init__(self) -> None:
        self._coordinators: dict[str, LibreLinkDataUpdateCoordinator] = {}
        self._owners: dict[str, str] = {}
        self._refresh_listeners: dict[str, Callable[[], None]] = {}
        self._platforms: dict[str, list[Callable[[list[str]], None]]] = {}

    @callback
    def async_add_entry(
        self, entry_id: str, coordinator: LibreLinkDataUpdateCoordinator
    ) -> None:
        """Track discoveries even if this account currently has no entities."""
        self._coordinators[entry_id] = coordinator
        self._platforms[entry_id] = []
        self._refresh_listeners[entry_id] = coordinator.async_add_listener(
            self._async_discover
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

    @callback
    def _async_discover(self) -> None:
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
