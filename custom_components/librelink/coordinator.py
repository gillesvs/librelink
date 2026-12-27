"""Data update coordinator for LibreLink."""

from dataclasses import replace
from datetime import UTC, datetime, timedelta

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
            patients = await self.client.async_get_data()
        except LibreLinkApiAuthenticationError as err:
            raise ConfigEntryAuthFailed(str(err)) from err
        except LibreLinkApiCommunicationError as err:
            raise UpdateFailed(str(err), retry_after=err.retry_after) from err
        except LibreLinkApiAccessError as err:
            raise UpdateFailed(str(err), retry_after=300) from err
        except LibreLinkApiError as err:
            raise UpdateFailed(str(err)) from err

        now = datetime.now(UTC)
        for patient_id, patient in patients.items():
            previous = (self.data or {}).get(patient_id)
            if (
                previous is not None
                and previous.sensor_serial == patient.sensor_serial
                and previous.sensor_activation == patient.sensor_activation
                and (last := previous.measurement) is not None
                and last.glucose is not None
                and last.age(now) is not None
                and (current := patient.measurement) is not None
                and current.timestamp is not None
                and current.timestamp < last.timestamp
            ):
                patients[patient_id] = replace(patient, measurement=last)
        return patients
