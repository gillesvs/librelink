"""Custom integration to integrate LibreLink with Home Assistant."""

from __future__ import annotations

from homeassistant.const import CONF_PASSWORD, CONF_USERNAME, Platform
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryError
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import LibreLinkApiClient
from .const import BASE_URL_LIST, COUNTRY, DOMAIN
from .coordinator import LibreLinkConfigEntry, LibreLinkDataUpdateCoordinator
from .patients import PatientPool

PLATFORMS = [Platform.SENSOR, Platform.BINARY_SENSOR, Platform.SELECT, Platform.NUMBER]


async def async_setup(hass: HomeAssistant, config: dict) -> bool:
    """Load shared patient preferences once before setting up entries."""
    pool = PatientPool(hass)
    await pool.async_load()
    hass.data[DOMAIN] = pool
    return True


async def async_setup_entry(hass: HomeAssistant, entry: LibreLinkConfigEntry) -> bool:
    """Set up LibreLink from a config entry."""
    client = LibreLinkApiClient(
        username=entry.data[CONF_USERNAME],
        password=entry.data[CONF_PASSWORD],
        base_url=BASE_URL_LIST[entry.data.get(COUNTRY, "Global")],
        session=async_get_clientsession(hass),
    )
    coordinator = LibreLinkDataUpdateCoordinator(hass, client, entry)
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
    return True


async def async_unload_entry(hass: HomeAssistant, entry: LibreLinkConfigEntry) -> bool:
    """Unload LibreLink and its platforms."""
    unloaded = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unloaded:
        ir.async_delete_issue(hass, DOMAIN, f"no_patients_{entry.entry_id}")
    return unloaded
