"""Data update coordinator for LibreLink."""

from collections.abc import Callable
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from time import monotonic

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import (
    LibreLinkApiAccessError,
    LibreLinkApiAuthenticationError,
    LibreLinkApiClient,
    LibreLinkApiCommunicationError,
    LibreLinkApiError,
)
from .const import (
    DOMAIN,
    GRAPH_REFRESH_SECONDS,
    LOGBOOK_REFRESH_SECONDS,
    LOGGER,
    REFRESH_RATE_MIN,
)
from .history import GlucoseHistory
from .models import Patient, PatientDetails, Reading

type LibreLinkConfigEntry = ConfigEntry[LibreLinkDataUpdateCoordinator]


class LibreLinkDataUpdateCoordinator(DataUpdateCoordinator[dict[str, Patient]]):
    """Share one LibreLinkUp poll between the configured account's entities."""

    def __init__(
        self,
        hass: HomeAssistant,
        client: LibreLinkApiClient,
        entry: LibreLinkConfigEntry,
        history: GlucoseHistory,
    ) -> None:
        """Initialize the coordinator."""
        self.history = history
        self.details: dict[str, PatientDetails] = {}
        self.logbooks: dict[str, list[Reading]] = {}
        self._due: dict[tuple[str, str], float] = {}
        self.client = client
        self.last_sync: datetime | None = None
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

        issue_id = f"no_patients_{self.config_entry.entry_id}"
        if patients:
            ir.async_delete_issue(self.hass, DOMAIN, issue_id)
        else:
            ir.async_create_issue(
                self.hass,
                DOMAIN,
                issue_id,
                is_fixable=False,
                severity=ir.IssueSeverity.WARNING,
                translation_key="no_patients",
                translation_placeholders={"account": self.config_entry.title},
                is_persistent=False,
            )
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
        self.last_sync = now
        for patient_id, patient in patients.items():
            await self.history.async_import_recorder(patient_id)
            live = None
            if (
                (current := patient.measurement) is not None
                and current.timestamp is not None
                and current.glucose is not None
                and current.age(now) is not None
            ):
                live = Reading(current.timestamp, current.glucose)
                self.history.record(patient_id, live)
            await self._async_update_secondary(patient_id, live)
        return patients

    async def _async_update_secondary(
        self, patient_id: str, live: Reading | None
    ) -> None:
        """Refresh the graph and logbook without affecting the live reading."""

        def graph(details: PatientDetails) -> None:
            self.details[patient_id] = details
            # The live reading closes the gap after the last graph point.
            points = [*details.history, live] if live else details.history
            self.history.backfill(patient_id, points)

        def logbook(events: list[Reading]) -> None:
            self.logbooks[patient_id] = events

        sources: tuple[tuple[str, int, Callable, Callable], ...] = (
            ("graph", GRAPH_REFRESH_SECONDS, self.client.async_get_details, graph),
            (
                "logbook",
                LOGBOOK_REFRESH_SECONDS,
                self.client.async_get_logbook,
                logbook,
            ),
        )
        for kind, interval, fetch, store in sources:
            if self._due.get((patient_id, kind), 0) > monotonic():
                continue
            self._due[patient_id, kind] = monotonic() + interval
            try:
                store(await fetch(patient_id))
            except LibreLinkApiError as err:
                LOGGER.debug("LibreLinkUp %s unavailable: %s", kind, err)
