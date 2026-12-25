"""Data update coordinator for LibreLink."""

from datetime import timedelta

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import (
    LibreLinkApiAccessError,
    LibreLinkApiAuthenticationError,
    LibreLinkApiClient,
    LibreLinkApiCommunicationError,
    LibreLinkApiError,
)
from .const import DOMAIN, LOGGER, REFRESH_RATE_MIN
from .models import Patient

type LibreLinkConfigEntry = ConfigEntry[LibreLinkDataUpdateCoordinator]


class LibreLinkDataUpdateCoordinator(DataUpdateCoordinator[dict[str, Patient]]):
    """Share one LibreLinkUp poll between the configured account's entities."""

    def __init__(
        self,
        hass: HomeAssistant,
        client: LibreLinkApiClient,
        entry: LibreLinkConfigEntry,
    ) -> None:
        """Initialize the coordinator."""
        self.client = client
        super().__init__(
            hass=hass,
            config_entry=entry,
            logger=LOGGER,
            name=DOMAIN,
            update_interval=timedelta(minutes=REFRESH_RATE_MIN),
        )

    async def _async_update_data(self) -> dict[str, Patient]:
        """Fetch connections and report errors through Home Assistant."""
        try:
            return await self.client.async_get_data()
        except LibreLinkApiAuthenticationError as err:
            raise ConfigEntryAuthFailed(str(err)) from err
        except LibreLinkApiCommunicationError as err:
            raise UpdateFailed(str(err), retry_after=err.retry_after) from err
        except LibreLinkApiAccessError as err:
            raise UpdateFailed(str(err), retry_after=300) from err
        except LibreLinkApiError as err:
            raise UpdateFailed(str(err)) from err
