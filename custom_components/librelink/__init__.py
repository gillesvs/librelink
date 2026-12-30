"""Custom integration to integrate LibreLink with Home Assistant."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import CONF_PASSWORD, CONF_USERNAME, Platform
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import ConfigEntryError
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import LibreLinkApiClient
from .const import BASE_URL_LIST, COUNTRY, DOMAIN
from .coordinator import LibreLinkConfigEntry, LibreLinkDataUpdateCoordinator
from .frontend import async_setup_cards
from .patients import PatientPool
from .privacy import display_name

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

PLATFORMS = [
    Platform.SENSOR,
    Platform.BINARY_SENSOR,
    Platform.SELECT,
    Platform.NUMBER,
    Platform.DATE,
]


async def async_setup(hass: HomeAssistant, config: dict) -> bool:
    """Load shared patient preferences once before setting up entries."""
    pool = PatientPool(hass)
    await pool.async_load()
    hass.data[DOMAIN] = pool
    await async_setup_cards(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: LibreLinkConfigEntry) -> bool:
    """Set up LibreLink from a config entry."""
    client = LibreLinkApiClient(
        username=entry.data[CONF_USERNAME],
        password=entry.data[CONF_PASSWORD],
        base_url=BASE_URL_LIST[entry.data.get(COUNTRY, "Global")],
        session=async_get_clientsession(hass),
    )
    coordinator = LibreLinkDataUpdateCoordinator(
        hass, client, entry, hass.data[DOMAIN].history
    )
    await coordinator.async_config_entry_first_refresh()

    if any(
        other.entry_id != entry.entry_id and other.unique_id == client.account_id
        for other in hass.config_entries.async_entries(DOMAIN)
    ):
        raise ConfigEntryError(
            "This LibreLinkUp account is already configured",
            translation_domain=DOMAIN,
            translation_key="duplicate_account",
        )
    if entry.unique_id != client.account_id:
        hass.config_entries.async_update_entry(entry, unique_id=client.account_id)

    entry.runtime_data = coordinator
    pool = hass.data[DOMAIN]
    pool.async_add_entry(entry.entry_id, coordinator)
    entry.async_on_unload(lambda: pool.async_remove_entry(entry.entry_id))
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    @callback
    def update_device_names() -> None:
        """Follow a patient who changes name in LibreLinkUp."""
        registry = dr.async_get(hass)
        patients = coordinator.data or {}
        for device in dr.async_entries_for_config_entry(registry, entry.entry_id):
            for domain, patient_id in device.identifiers:
                if domain != DOMAIN or patient_id not in patients:
                    continue
                name = display_name(entry, patient_id, patients[patient_id].name)
                if (
                    pool.owner(patient_id) is coordinator
                    and patients[patient_id].name
                    and device.name != name
                ):
                    registry.async_update_device(device.id, name=name)

    entry.async_on_unload(coordinator.async_add_listener(update_device_names))
    update_device_names()
    return True


async def async_remove_config_entry_device(
    hass: HomeAssistant, entry: LibreLinkConfigEntry, device: dr.DeviceEntry
) -> bool:
    """Let the user delete a patient who no longer shares readings."""
    if entry.state is not ConfigEntryState.LOADED:
        return False
    pool = hass.data[DOMAIN]
    patient_ids = [key for domain, key in device.identifiers if domain == DOMAIN]
    if any(pool.source(patient_id) is not None for patient_id in patient_ids):
        return False
    for patient_id in patient_ids:
        await pool.async_forget(patient_id)
    return True


async def async_remove_entry(hass: HomeAssistant, entry: LibreLinkConfigEntry) -> None:
    """Erase the stored health data with the last LibreLink account."""
    if not hass.config_entries.async_entries(DOMAIN):
        if (pool := hass.data.get(DOMAIN)) is None:
            pool = PatientPool(hass)
        await pool.async_clear()


async def async_unload_entry(hass: HomeAssistant, entry: LibreLinkConfigEntry) -> bool:
    """Unload LibreLink and its platforms."""
    unloaded = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unloaded:
        ir.async_delete_issue(hass, DOMAIN, f"no_patients_{entry.entry_id}")
    return unloaded
