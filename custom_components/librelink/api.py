"""Client for the LibreLinkUp API."""

from __future__ import annotations

import asyncio
from hashlib import sha256
from typing import Any

import aiohttp

from .const import (
    API_TIME_OUT_SECONDS,
    CONNECTION_URL,
    LOGIN_URL,
    PRODUCT,
    REGIONAL_API_URLS,
    VERSION_APP,
)


class LibreLinkApiError(Exception):
    """Indicate an unexpected response from LibreLinkUp."""


class LibreLinkApiCommunicationError(LibreLinkApiError):
    """Indicate a temporary communication problem."""


class LibreLinkApiAuthenticationError(LibreLinkApiError):
    """Indicate that LibreLinkUp rejected authentication."""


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
        self._auth_headers: dict[str, str] = {}

    async def async_get_data(self) -> dict[str, dict[str, Any]]:
        """Fetch patients by ID, reauthenticating once if a cached ticket expires."""
        if not self._auth_headers:
            await self._async_login()
            response = await self._async_get_connections()
        else:
            try:
                response = await self._async_get_connections()
            except LibreLinkApiAuthenticationError:
                self._auth_headers.clear()
                await self._async_login()
                response = await self._async_get_connections()

        connections = response.get("data")
        if response["status"] != 0 or not isinstance(connections, list):
            raise LibreLinkApiError(
                f"Unexpected connections response (status {response['status']})"
            )

        patients = {}
        for connection in connections:
            if not isinstance(connection, dict) or not _is_nonempty_string(
                patient_id := connection.get("patientId")
            ):
                raise LibreLinkApiError("Connection has no patient ID")
            patients[patient_id] = connection

        ticket = response.get("ticket")
        if isinstance(ticket, dict) and _is_nonempty_string(
            token := ticket.get("token")
        ):
            self._auth_headers["Authorization"] = f"Bearer {token}"

        return patients

    async def _async_get_connections(self) -> dict[str, Any]:
        """Get the account's shared connections."""
        response = await self._async_request(
            "GET", self._base_url, CONNECTION_URL, headers=self._auth_headers
        )
        if response["status"] == 2:
            raise LibreLinkApiAuthenticationError("LibreLinkUp rejected the session")
        return response

    async def _async_login(self) -> None:
        """Obtain a ticket and follow redirects to known LibreLinkUp regions."""
        base_url = self._base_url
        visited = set()
        while base_url not in visited:
            visited.add(base_url)
            response = await self._async_request(
                "POST", base_url, LOGIN_URL, data=self._credentials
            )
            data = response.get("data")
            if isinstance(data, dict):
                if data.get("redirect") is True:
                    region = data.get("region")
                    if (
                        not isinstance(region, str)
                        or (target := REGIONAL_API_URLS.get(region.lower())) is None
                    ):
                        raise LibreLinkApiError("Unknown LibreLinkUp login region")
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
            self._auth_headers = {
                "Authorization": f"Bearer {token}",
                "Account-Id": sha256(account_id.encode()).hexdigest(),
            }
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
    ) -> dict[str, Any]:
        """Read a LibreLinkUp response without forwarding credentials via HTTP redirects."""
        request_headers = {
            "product": PRODUCT,
            "version": VERSION_APP,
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
                    if response.status in (401, 403):
                        raise LibreLinkApiAuthenticationError(
                            "LibreLinkUp rejected authentication"
                        )
                    if 300 <= response.status < 400:
                        raise LibreLinkApiError("Unexpected LibreLinkUp HTTP redirect")
                    if not response.ok:
                        raise LibreLinkApiCommunicationError(
                            f"LibreLinkUp returned HTTP {response.status}"
                        )
                    payload = await response.json()
        except (
            aiohttp.ClientConnectionError,
            aiohttp.ClientPayloadError,
            TimeoutError,
        ):
            raise LibreLinkApiCommunicationError("Cannot reach LibreLinkUp") from None
        except (aiohttp.ContentTypeError, ValueError):
            raise LibreLinkApiError("Invalid LibreLinkUp JSON response") from None

        if not isinstance(payload, dict) or type(payload.get("status")) is not int:
            raise LibreLinkApiError("LibreLinkUp response has no valid status")
        return payload


def _is_nonempty_string(value: Any) -> bool:
    """Check fields used as identifiers or credentials."""
    return isinstance(value, str) and bool(value)
