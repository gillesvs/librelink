"""Data update coordinator for LibreLink."""

from datetime import timedelta
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import LibreLinkApiAuthenticationError, LibreLinkApiClient, LibreLinkApiError
from .const import DOMAIN, LOGGER, REFRESH_RATE_MIN


class LibreLinkDataUpdateCoordinator(DataUpdateCoordinator[dict[str, dict[str, Any]]]):
    """Share one LibreLinkUp poll between the configured account's entities."""

    def __init__(self, hass: HomeAssistant, client: LibreLinkApiClient) -> None:
        """Initialize the coordinator."""
        self.client = client
        super().__init__(
            hass=hass,
            logger=LOGGER,
            name=DOMAIN,
            update_interval=timedelta(minutes=REFRESH_RATE_MIN),
        )

    async def _async_update_data(self) -> dict[str, dict[str, Any]]:
        """Fetch connections and report errors through Home Assistant."""
        try:
            return await self.client.async_get_data()
        except LibreLinkApiAuthenticationError as err:
            raise ConfigEntryAuthFailed(str(err)) from err
        except LibreLinkApiError as err:
            raise UpdateFailed(str(err)) from err
