"""LibreLink API and config-entry regression tests with a local HTTP server."""

import unittest
from datetime import timedelta
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from aiohttp import ClientSession, web
from aiohttp.test_utils import TestServer
from homeassistant import bootstrap, config_entries, loader
from homeassistant.const import CONF_PASSWORD, CONF_UNIT_OF_MEASUREMENT, CONF_USERNAME
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import entity_registry
from homeassistant.util.dt import utcnow

from custom_components.librelink.api import (
    LibreLinkApiAccountActionError,
    LibreLinkApiAuthenticationError,
    LibreLinkApiClient,
    LibreLinkApiCommunicationError,
    LibreLinkApiError,
)
from custom_components.librelink.const import (
    BASE_URL_LIST,
    COUNTRY,
    DOMAIN,
    REGIONAL_API_URLS,
    VERSION_APP,
)

ACCOUNT = "test-account"
PASSWORD = "fixture-password"
SETUP_DATA = {
    CONF_USERNAME: "fixture@example.test",
    CONF_PASSWORD: PASSWORD,
    COUNTRY: "Global",
    CONF_UNIT_OF_MEASUREMENT: "mmol/L",
}


class LibreLinkTests(unittest.IsolatedAsyncioTestCase):
    """Exercise the client against the API contract and Home Assistant setup."""

    async def asyncSetUp(self):
        self.password = PASSWORD
        self.login_count = 0
        self.token = None
        self.headers_seen = []
        self.login_status = None
        self.login_response = None
        self.connection_status = 200
        self.connection_response = None
        self.connections = []
        app = web.Application()
        app.router.add_post("/llu/auth/login", self.login)
        app.router.add_get("/llu/connections", self.get_connections)
        server = TestServer(app)
        await server.start_server()
        self.addAsyncCleanup(server.close)
        self.base_url = str(server.make_url("")).rstrip("/")
        self.session = ClientSession()
        self.addAsyncCleanup(self.session.close)
        self.client = LibreLinkApiClient(
            SETUP_DATA[CONF_USERNAME], PASSWORD, self.base_url, self.session
        )

    async def login(self, request):
        self.login_count += 1
        self.assertEqual(request.headers["version"], VERSION_APP)
        self.assertEqual(request.headers["product"], "llu.android")
        if self.login_status:
            return web.Response(status=self.login_status)
        if self.login_response is not None:
            return web.json_response(self.login_response)
        credentials = await request.json()
        if credentials != {
            "email": SETUP_DATA[CONF_USERNAME],
            "password": self.password,
        }:
            return web.json_response({"status": 2, "data": None})
        self.token = f"ticket-{self.login_count}"
        return web.json_response(
            {
                "status": 0,
                "data": {"authTicket": {"token": self.token}, "user": {"id": ACCOUNT}},
            }
        )

    async def get_connections(self, request):
        self.headers_seen.append(request.headers["Authorization"])
        self.assertEqual(
            request.headers["Account-Id"], sha256(ACCOUNT.encode()).hexdigest()
        )
        self.assertEqual(await request.read(), b"")
        if request.headers["Authorization"] != f"Bearer {self.token}":
            return web.Response(status=403)
        if self.connection_status != 200:
            return web.Response(status=self.connection_status)
        if self.connection_response is not None:
            return web.json_response(self.connection_response)
        self.token = "rotated-ticket"
        return web.json_response(
            {"status": 0, "data": self.connections, "ticket": {"token": self.token}}
        )

    async def test_ticket_rotation_and_expiry(self):
        self.connections = [{"patientId": "b"}, {"patientId": "a"}]
        self.assertEqual(set(await self.client.async_get_data()), {"a", "b"})
        await self.client.async_get_data()
        self.assertEqual(self.login_count, 1)
        self.token = "expired"
        await self.client.async_get_data()
        self.assertEqual(
            self.headers_seen,
            [
                "Bearer ticket-1",
                "Bearer rotated-ticket",
                "Bearer rotated-ticket",
                "Bearer ticket-2",
            ],
        )
        self.assertEqual(self.login_count, 2)

    async def test_regional_redirect(self):
        async def redirect(_request):
            return web.json_response(
                {"status": 0, "data": {"redirect": True, "region": "EU2"}}
            )

        app = web.Application()
        app.router.add_post("/llu/auth/login", redirect)
        async with TestServer(app) as regional_entry:
            client = LibreLinkApiClient(
                SETUP_DATA[CONF_USERNAME],
                PASSWORD,
                str(regional_entry.make_url("")).rstrip("/"),
                self.session,
            )
            with patch.dict(REGIONAL_API_URLS, {"eu2": self.base_url}):
                self.assertEqual(await client.async_get_data(), {})
            self.assertEqual(self.login_count, 1)

    async def test_unknown_region_and_loop(self):
        for region in ("example.test", "eu2"):
            with (
                self.subTest(region=region),
                patch.dict(REGIONAL_API_URLS, {"eu2": self.base_url}),
            ):
                self.login_response = {
                    "status": 0,
                    "data": {"redirect": True, "region": region},
                }
                with self.assertRaisesRegex(LibreLinkApiError, "region"):
                    await self.client.async_get_data()
        self.assertEqual(self.login_count, 2)

    async def test_temporary_and_malformed_connections(self):
        self.connection_status = 429
        with self.assertRaisesRegex(LibreLinkApiCommunicationError, "429"):
            await self.client.async_get_data()
        self.assertEqual(self.login_count, 1)
        self.connection_status = 200
        for payload in ({"status": 9}, {"status": 0, "data": [{}]}, {"data": []}):
            with self.subTest(payload=payload):
                self.connection_response = payload
                with self.assertRaises(LibreLinkApiError):
                    await self.client.async_get_data()
        self.assertEqual(self.login_count, 1)

    async def test_login_errors(self):
        self.login_status = 401
        with self.assertRaises(LibreLinkApiAuthenticationError):
            await self.client.async_get_data()
        self.login_status = None
        self.password = "no longer valid"
        with self.assertRaises(LibreLinkApiAuthenticationError):
            await self.client.async_get_data()
        self.login_response = {"status": 4, "data": {"step": {"type": "tou"}}}
        with self.assertRaises(LibreLinkApiAccountActionError):
            await self.client.async_get_data()

    async def test_real_home_assistant_config_entry(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        config_dir = Path(temp.name)
        components = Path(__file__).resolve().parents[1] / "custom_components"
        (config_dir / "custom_components").symlink_to(
            components, target_is_directory=True
        )
        hass = HomeAssistant(str(config_dir))
        self.addAsyncCleanup(hass.async_stop, force=True)
        loader.async_setup(hass)
        self.assertIs(await bootstrap.async_from_config_dict({}, hass), hass)
        registry = entity_registry.async_get(hass)
        timestamp = (utcnow() - timedelta(minutes=5)).strftime("%m/%d/%Y %I:%M:%S %p")
        first_patient = {
            "patientId": "b",
            "firstName": "Fake",
            "lastName": "Patient",
            "glucoseMeasurement": {
                "ValueInMgPerDl": 126,
                "TrendArrow": 3,
                "isHigh": False,
                "isLow": True,
                "FactoryTimestamp": timestamp,
            },
        }
        no_sensor = {"patientId": "a", "glucoseMeasurement": None}
        self.connections = [first_patient, no_sensor]
        with patch.dict(BASE_URL_LIST, {"Global": self.base_url}):
            form = await hass.config_entries.flow.async_init(
                DOMAIN, context={"source": config_entries.SOURCE_USER}
            )
            result = await hass.config_entries.flow.async_configure(
                form["flow_id"], {**SETUP_DATA, CONF_PASSWORD: "incorrect"}
            )
            self.assertEqual(result["errors"], {"base": "auth"})

            self.connection_status = 503
            result = await hass.config_entries.flow.async_configure(
                form["flow_id"], SETUP_DATA
            )
            self.assertEqual(result["errors"], {"base": "connection"})

            self.connection_status = 200
            result = await hass.config_entries.flow.async_configure(
                form["flow_id"], SETUP_DATA
            )
            self.assertEqual(result["type"], FlowResultType.CREATE_ENTRY)
            entry = result["result"]
            await hass.async_block_till_done()
            self.assertEqual(entry.state, config_entries.ConfigEntryState.LOADED)

            def state(platform, unique_id):
                return hass.states.get(
                    registry.async_get_entity_id(platform, DOMAIN, unique_id)
                )

            self.assertEqual(state("sensor", "b_value").state, "7.0")
            self.assertEqual(state("sensor", "b_trend").state, "Stable")
            self.assertEqual(state("sensor", "b_delay").state, "5")
            self.assertEqual(state("binary_sensor", "b_isLow").state, "on")
            self.assertEqual(state("sensor", "a_value").state, "unknown")

            self.connections = [{"patientId": "new"}, first_patient]
            coordinator = hass.data[DOMAIN][entry.entry_id]
            await coordinator.async_refresh()
            self.assertEqual(state("sensor", "b_value").state, "7.0")
            self.assertEqual(state("binary_sensor", "a_isLow").state, "unavailable")

            self.connections = [first_patient, no_sensor]
            self.password = "replacement-password"
            self.token = "expired"
            await coordinator.async_refresh()
            await hass.async_block_till_done()
            flows = hass.config_entries.flow.async_progress_by_handler(DOMAIN)
            reauth = next(
                flow for flow in flows if flow["context"]["source"] == "reauth"
            )
            result = await hass.config_entries.flow.async_configure(
                reauth["flow_id"], {CONF_PASSWORD: self.password}
            )
            self.assertEqual(result["reason"], "reauth_successful")
            await hass.async_block_till_done()
            self.assertEqual(entry.data[CONF_PASSWORD], self.password)
            self.assertEqual(state("sensor", "b_value").state, "7.0")
            self.assertTrue(await hass.config_entries.async_unload(entry.entry_id))
            self.assertNotIn(entry.entry_id, hass.data[DOMAIN])
