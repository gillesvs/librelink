"""Client for the LibreLinkUp API."""

from __future__ import annotations

import asyncio
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
from hashlib import sha256
from time import monotonic, time
from typing import Any
from urllib.parse import quote

import aiohttp

from .const import (
    API_TIME_OUT_SECONDS,
    CLIENT_VERSIONS,
    CONNECTION_URL,
    LOGGER,
    LOGIN_URL,
    PRODUCT,
    REGIONAL_API_URLS,
)
from .models import Patient, PatientDetails, Reading, readings

_INITIAL_BACKOFF = 60
_MAX_BACKOFF = 900
_RATE_LIMIT_STATUSES = (429, 430)
_TOKEN_MARGIN = 120


class LibreLinkApiError(Exception):
    """Indicate an unexpected response from LibreLinkUp."""


class LibreLinkApiFormatError(LibreLinkApiError):
    """The server answered in a format this client identity cannot read."""


class LibreLinkRegionError(LibreLinkApiError):
    """An account redirected to an unsupported region."""


class LibreLinkApiCommunicationError(LibreLinkApiError):
    """Indicate a temporary communication problem."""

    def __init__(self, message: str, retry_after: float | None = None) -> None:
        super().__init__(message)
        self.retry_after = retry_after


class LibreLinkApiAuthenticationError(LibreLinkApiError):
    """Indicate an invalid password or an expired ticket."""


class LibreLinkApiAccessError(LibreLinkApiError):
    """Indicate denied access with no evidence of incorrect credentials."""


class LibreLinkApiAccountActionError(LibreLinkApiAuthenticationError):
    """Indicate that the user needs to complete a step in the LibreLinkUp app."""


class LibreLinkApiClient:
    """Authenticate and retrieve the connections for one LibreLinkUp account."""

    def __init__(
        self,
        username: str,
        password: str,
        base_url: str,
        session: aiohttp.ClientSession,
    ) -> None:
        """Initialize the client with the configured region."""
        self._credentials = {"email": username, "password": password}
        self._base_url = base_url
        self._session = session
        self._ticket: str | None = None
        self._ticket_expires: float | None = None
        self._version = 0
        self.account_id: str | None = None
        self._backoff = 0
        self._retry_at = 0.0
        self._lock = asyncio.Lock()

    @property
    def client_version(self) -> str:
        """Return the LibreLinkUp identity currently accepted by the server."""
        return CLIENT_VERSIONS[self._version]

    async def async_get_data(self) -> dict[str, Patient]:
        """Fetch current patients, renewing an expired ticket at most once."""
        async with self._lock:
            if (remaining := self._retry_at - monotonic()) > 0:
                raise LibreLinkApiCommunicationError(
                    "Waiting to retry LibreLinkUp", remaining
                )

            if self._ticket_expires and self._ticket_expires - time() < _TOKEN_MARGIN:
                self._ticket = None
            try:
                response = await self._async_connections_with_login()
            except LibreLinkApiFormatError as err:
                if self._version + 1 >= len(CLIENT_VERSIONS):
                    # Start again from the newest version at the next attempt.
                    self._version = 0
                    self._ticket = None
                    raise self._defer(str(err)) from err
                self._version += 1
                LOGGER.debug("Retrying LibreLinkUp as version %s", self.client_version)
                self._ticket = None
                try:
                    response = await self._async_connections_with_login()
                except LibreLinkApiFormatError as err:
                    # Neither version is readable, as during maintenance. Pause so
                    # that repeated logins do not lock the account.
                    self._version = 0
                    self._ticket = None
                    raise self._defer(str(err)) from err
                except LibreLinkApiError:
                    self._version = 0
                    self._ticket = None
                    raise

            self._backoff = 0
            self._retry_at = 0
            connections = response.get("data")
            if response["status"] != 0 or not isinstance(connections, list):
                raise LibreLinkApiError(
                    f"Unexpected connections response (status {response['status']})"
                )

            patients = {}
            duplicates = set()
            invalid = 0
            for connection in connections:
                if not isinstance(connection, dict) or not _is_nonempty_string(
                    patient_id := connection.get("patientId")
                ):
                    invalid += 1
                    continue
                if patient_id in patients:
                    duplicates.add(patient_id)
                patients[patient_id] = Patient.from_connection(connection)
            for patient_id in duplicates:
                del patients[patient_id]
            if invalid or duplicates:
                LOGGER.debug(
                    "Ignored %s LibreLinkUp connections without an ID and %s duplicated IDs",
                    invalid,
                    len(duplicates),
                )
            if connections and not patients:
                raise LibreLinkApiError(
                    "LibreLinkUp returned no identifiable connections"
                )

            self._rotate_ticket(response)
            return patients

    async def async_get_details(self, patient_id: str) -> PatientDetails:
        """Fetch the last hours of readings and the sensors of one patient."""
        data = (await self._async_get_optional(patient_id, "graph")).get("data")
        if not isinstance(data, dict):
            raise LibreLinkApiError("Unexpected graph response")
        return PatientDetails.from_graph(data)

    async def async_get_logbook(self, patient_id: str) -> list[Reading]:
        """Fetch the events recorded in the patient's logbook."""
        data = (await self._async_get_optional(patient_id, "logbook")).get("data")
        if not isinstance(data, list):
            raise LibreLinkApiError("Unexpected logbook response")
        return readings(data)

    async def _async_get_optional(self, patient_id: str, kind: str) -> dict[str, Any]:
        """Read secondary data without disturbing the main glucose poll."""
        async with self._lock:
            if self._ticket is None or self._retry_at > monotonic():
                raise LibreLinkApiCommunicationError("LibreLinkUp is not ready")
            response = await self._async_request(
                "GET",
                self._base_url,
                f"{CONNECTION_URL}/{quote(patient_id, safe='')}/{kind}",
                headers=self._auth_headers(),
                optional=True,
            )
            if response["status"] != 0:
                raise LibreLinkApiError(
                    f"Unexpected {kind} response (status {response['status']})"
                )
            self._rotate_ticket(response)
            return response

    def _rotate_ticket(self, response: dict[str, Any]) -> None:
        """Use the renewed ticket that accompanies successful responses."""
        ticket = response.get("ticket")
        if isinstance(ticket, dict) and _is_nonempty_string(
            token := ticket.get("token")
        ):
            self._ticket = token
            self._ticket_expires = _expiry(ticket)

    def _auth_headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self._ticket}",
            "Account-Id": self.account_id,
        }

    async def _async_connections_with_login(self) -> dict[str, Any]:
        """Get connections, renewing an expired ticket at most once."""
        if self._ticket is not None:
            try:
                return await self._async_get_connections()
            except (LibreLinkApiAuthenticationError, LibreLinkApiAccessError):
                self._ticket = None
        await self._async_login()
        return await self._async_get_fresh_connections()

    async def _async_get_fresh_connections(self) -> dict[str, Any]:
        """Classify a rejected freshly issued ticket as an access problem."""
        try:
            return await self._async_get_connections()
        except (LibreLinkApiAuthenticationError, LibreLinkApiAccessError) as err:
            raise LibreLinkApiAccessError(
                "LibreLinkUp denied access after login. Verify that shared readings are visible in LibreLinkUp."
            ) from err

    async def _async_get_connections(self) -> dict[str, Any]:
        """Get the account's shared connections."""
        response = await self._async_request(
            "GET",
            self._base_url,
            CONNECTION_URL,
            headers=self._auth_headers(),
        )
        if response["status"] == 2:
            raise LibreLinkApiAuthenticationError("LibreLinkUp rejected the session")
        if response["status"] == 0 and isinstance(response.get("data"), str):
            raise LibreLinkApiFormatError("Unreadable LibreLinkUp connections")
        return response

    async def _async_login(self) -> None:
        """Log in, falling back to an older identity if the newest is refused."""
        first_error: LibreLinkApiError | None = None
        initial = self._version
        for version in range(initial, len(CLIENT_VERSIONS)):
            self._version = version
            try:
                await self._async_login_as_current_version()
            except (LibreLinkApiAccessError, LibreLinkApiFormatError) as err:
                first_error = first_error or err
            except LibreLinkApiError:
                # Credentials, rate limits and outages do not depend on the identity.
                if first_error is None:
                    raise
                self._version = initial
                raise
            else:
                return
        self._version = 0
        raise first_error

    async def _async_login_as_current_version(self) -> None:
        """Obtain a ticket and follow redirects to known LibreLinkUp regions."""
        base_url = self._base_url
        visited = set()
        while base_url not in visited:
            visited.add(base_url)
            response = await self._async_request(
                "POST", base_url, LOGIN_URL, data=self._credentials
            )
            data = response.get("data")
            if response["status"] == 0 and isinstance(data, str):
                raise LibreLinkApiFormatError("Unreadable LibreLinkUp login response")
            if isinstance(data, dict):
                if data.get("redirect") is True:
                    region = data.get("region")
                    if (
                        not isinstance(region, str)
                        or (target := REGIONAL_API_URLS.get(region.lower())) is None
                    ):
                        raise LibreLinkRegionError(
                            "Unknown LibreLinkUp login region. Select Global or report the unsupported region."
                        )
                    base_url = target
                    continue

                step = data.get("step")
                if isinstance(step, dict) and step.get("type") in (
                    "tou",
                    "pp",
                    "verifyEmail",
                ):
                    raise LibreLinkApiAccountActionError(
                        "Complete the requested account step in the LibreLinkUp app"
                    )

            if response["status"] == 2:
                raise LibreLinkApiAuthenticationError("Invalid LibreLinkUp credentials")

            try:
                token = data["authTicket"]["token"]
                account_id = data["user"]["id"]
            except (KeyError, TypeError):
                token = account_id = None

            if (
                response["status"] != 0
                or not _is_nonempty_string(token)
                or not _is_nonempty_string(account_id)
            ):
                raise LibreLinkApiError(
                    f"Unexpected login response (status {response['status']})"
                )

            self._base_url = base_url
            self._ticket = token
            self._ticket_expires = _expiry(data["authTicket"])
            self.account_id = sha256(account_id.encode()).hexdigest()
            return

        raise LibreLinkApiError("LibreLinkUp login region redirect loop")

    async def _async_request(
        self,
        method: str,
        base_url: str,
        path: str,
        *,
        data: dict[str, str] | None = None,
        headers: dict[str, str] | None = None,
        optional: bool = False,
    ) -> dict[str, Any]:
        """Read a response without sending credentials through HTTP redirects."""
        request_headers = {
            "product": PRODUCT,
            "version": self.client_version,
            "User-Agent": f"LibreLinkUp/{self.client_version}",
            "Content-Type": "application/json",
            **(headers or {}),
        }
        try:
            async with asyncio.timeout(API_TIME_OUT_SECONDS):
                async with self._session.request(
                    method,
                    base_url + path,
                    headers=request_headers,
                    json=data,
                    allow_redirects=False,
                ) as response:
                    if response.status == 401:
                        raise LibreLinkApiAuthenticationError(
                            "LibreLinkUp rejected authentication"
                        )
                    if response.status == 403:
                        raise LibreLinkApiAccessError("LibreLinkUp denied access")
                    if response.status in _RATE_LIMIT_STATUSES or (
                        not optional
                        and (response.status == 408 or response.status >= 500)
                    ):
                        raise self._defer(
                            f"LibreLinkUp returned HTTP {response.status}",
                            _retry_seconds(response.headers.get("Retry-After")),
                        )
                    if not response.ok or response.status >= 300:
                        raise LibreLinkApiError(
                            f"Unexpected LibreLinkUp HTTP {response.status}"
                        )
                    payload = await response.json()
        except (
            aiohttp.ClientConnectionError,
            aiohttp.ClientPayloadError,
            TimeoutError,
        ):
            if optional:
                raise LibreLinkApiCommunicationError(
                    "Cannot reach LibreLinkUp"
                ) from None
            raise self._defer("Cannot reach LibreLinkUp") from None
        except (aiohttp.ContentTypeError, ValueError):
            raise LibreLinkApiFormatError("Invalid LibreLinkUp JSON response") from None

        if not isinstance(payload, dict) or type(payload.get("status")) is not int:
            raise LibreLinkApiError("LibreLinkUp response has no valid status")
        if payload["status"] in _RATE_LIMIT_STATUSES:
            raise self._defer(
                "LibreLinkUp temporarily locked this account", _lockout_seconds(payload)
            )
        return payload

    def _defer(
        self, message: str, retry_after: float | None = None
    ) -> LibreLinkApiCommunicationError:
        """Defer temporary errors without making Home Assistant wait in the poll."""
        self._backoff = min(max(_INITIAL_BACKOFF, self._backoff * 2), _MAX_BACKOFF)
        delay = max(self._backoff, retry_after or 0)
        self._retry_at = monotonic() + delay
        return LibreLinkApiCommunicationError(message, delay)


def _is_nonempty_string(value: Any) -> bool:
    """Check fields used as identifiers or credentials."""
    return isinstance(value, str) and bool(value.strip())


def _expiry(ticket: dict[str, Any]) -> float | None:
    """Return the ticket's expiry as Unix time, if the server supplies one."""
    expires = ticket.get("expires")
    return float(expires) if type(expires) in (int, float) and expires > 0 else None


def _lockout_seconds(payload: dict[str, Any]) -> float | None:
    """Read the lockout duration nested in a refused login."""
    data = payload.get("data")
    details = data.get("data") if isinstance(data, dict) else None
    seconds = details.get("lockout") if isinstance(details, dict) else None
    return float(seconds) if type(seconds) in (int, float) and seconds > 0 else None


def _retry_seconds(value: str | None) -> float | None:
    """Read either standard Retry-After format."""
    if not value:
        return None
    try:
        seconds = int(value)
        return float(seconds) if 0 <= seconds <= 2**31 - 1 else None
    except ValueError:
        try:
            date = parsedate_to_datetime(value)
            if date.tzinfo is None:
                date = date.replace(tzinfo=UTC)
            return max(0.0, (date - datetime.now(UTC)).total_seconds())
        except (TypeError, ValueError, OverflowError):
            return None
