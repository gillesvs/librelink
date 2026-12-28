"""LibreLink API and config-entry regression tests with a local HTTP server."""

import asyncio
import unittest
from datetime import timedelta
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic
from unittest.mock import patch

from aiohttp import ClientSession, web
from aiohttp.test_utils import TestServer, unused_port
from homeassistant import bootstrap, config_entries, loader
from homeassistant.components.recorder import get_instance, history
from homeassistant.const import CONF_PASSWORD, CONF_UNIT_OF_MEASUREMENT, CONF_USERNAME
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import entity_registry
from homeassistant.util.dt import utcnow

from custom_components.librelink.api import (
    LibreLinkApiAccessError,
    LibreLinkApiAccountActionError,
    LibreLinkApiAuthenticationError,
    LibreLinkApiClient,
    LibreLinkApiCommunicationError,
    LibreLinkApiError,
)
from custom_components.librelink.const import (
    BASE_URL_LIST,
    CONF_MAX_READING_AGE,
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
    CONF_MAX_READING_AGE: 15,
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
        self.connection_headers = {}
        self.account_id = ACCOUNT
        self.username = SETUP_DATA[CONF_USERNAME]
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
            "email": self.username,
            "password": self.password,
        }:
            return web.json_response({"status": 2, "data": None})
        self.token = f"ticket-{self.login_count}"
        return web.json_response(
            {
                "status": 0,
                "data": {
                    "authTicket": {"token": self.token},
                    "user": {"id": self.account_id},
                },
            }
        )

    async def get_connections(self, request):
        self.headers_seen.append(request.headers["Authorization"])
        self.assertEqual(
            request.headers["Account-Id"], sha256(self.account_id.encode()).hexdigest()
        )
        self.assertEqual(await request.read(), b"")
        if request.headers["Authorization"] != f"Bearer {self.token}":
            return web.Response(status=403)
        if self.connection_status != 200:
            return web.Response(
                status=self.connection_status, headers=self.connection_headers
            )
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
        self.connection_headers = {"Retry-After": "600"}
        with self.assertRaisesRegex(LibreLinkApiCommunicationError, "429") as error:
            await self.client.async_get_data()
        self.assertEqual(error.exception.retry_after, 600)
        with self.assertRaisesRegex(LibreLinkApiCommunicationError, "Waiting"):
            await self.client.async_get_data()
        self.assertEqual(len(self.headers_seen), 1)
        self.connection_status = 503
        self.connection_headers = {}
        with (
            patch(
                "custom_components.librelink.api.monotonic",
                return_value=monotonic() + 601,
            ),
            self.assertRaises(LibreLinkApiCommunicationError) as second_error,
        ):
            await self.client.async_get_data()
        self.assertEqual(second_error.exception.retry_after, 120)
        self.connection_status = 200
        with patch(
            "custom_components.librelink.api.monotonic", return_value=monotonic() + 725
        ):
            for payload in ({"status": 9}, {"status": 0, "data": [{}]}, {"data": []}):
                with self.subTest(payload=payload):
                    self.connection_response = payload
                    with self.assertRaises(LibreLinkApiError):
                        await self.client.async_get_data()
        self.assertEqual(self.login_count, 1)

    async def test_invalid_patient_does_not_affect_others(self):
        self.connections = [
            {
                "patientId": "valid",
                "lastName": 42,
                "glucoseMeasurement": {
                    "ValueInMgPerDl": float("inf"),
                    "FactoryTimestamp": "2026-02-31T12:00:00Z",
                },
            },
            {},
            {"patientId": "ambiguous", "glucoseMeasurement": {"ValueInMgPerDl": 50}},
            {"patientId": "ambiguous", "glucoseMeasurement": {"ValueInMgPerDl": 120}},
        ]
        patients = await self.client.async_get_data()
        self.assertEqual(set(patients), {"valid"})
        self.assertIsNone(patients["valid"].measurement.glucose)
        self.assertIsNone(patients["valid"].measurement.timestamp)

    async def test_persistent_denied_access_is_not_wrong_password(self):
        await self.client.async_get_data()
        self.connection_status = 403
        with self.assertRaises(LibreLinkApiAccessError):
            await self.client.async_get_data()
        self.assertEqual(self.login_count, 2)

    async def test_renewed_ticket_denied(self):
        for http_status, api_status in ((401, 0), (200, 2)):
            with self.subTest(http_status=http_status):
                self.connection_status = 200
                self.connection_response = None
                await self.client.async_get_data()
                before = self.login_count
                self.connection_status = http_status
                self.connection_response = {"status": api_status}
                with self.assertRaises(LibreLinkApiAccessError):
                    await self.client.async_get_data()
                self.assertEqual(self.login_count, before + 1)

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

    async def _open_home_assistant(self, config=None, reminder=False):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        config_dir = Path(temp.name)
        components = Path(__file__).resolve().parents[1] / "custom_components"
        (config_dir / "custom_components").symlink_to(
            components, target_is_directory=True
        )
        if reminder:
            folder = config_dir / "blueprints/automation/librelink"
            folder.mkdir(parents=True)
            (folder / "reminder.yaml").write_bytes(
                (
                    components.parent
                    / "blueprints/automation/replacement-reminder.yaml"
                ).read_bytes()
            )
        hass = HomeAssistant(str(config_dir))
        self.addAsyncCleanup(hass.async_stop, force=True)
        loader.async_setup(hass)
        self.assertIs(await bootstrap.async_from_config_dict(config or {}, hass), hass)
        return hass

    async def test_reminder_blueprint(self):
        sent = asyncio.Event()

        async def notify(call):
            sent.set()

        entity = "sensor.test_expected_end"
        config = {
            "automation": [
                {
                    "alias": "test reminder",
                    "use_blueprint": {
                        "path": "librelink/reminder.yaml",
                        "input": {
                            "expected_end": entity,
                            "advance": "-24:00:00",
                            "notify": [{"action": "test.notify"}],
                        },
                    },
                }
            ]
        }
        hass = await self._open_home_assistant(config, reminder=True)
        hass.services.async_register("test", "notify", notify)
        await hass.async_start()
        await hass.async_block_till_done()
        hass.states.async_set(
            entity,
            (utcnow() + timedelta(days=1, seconds=2)).isoformat(),
            {"device_class": "timestamp"},
        )
        await asyncio.wait_for(sent.wait(), timeout=6)

    async def test_real_home_assistant_config_entry(self):
        hass = await self._open_home_assistant()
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
            self.assertEqual(state("sensor", "a_value").state, "unavailable")

            self.connections = [{"patientId": "new"}, first_patient]
            coordinator = entry.runtime_data
            await coordinator.async_refresh()
            self.assertEqual(state("sensor", "b_value").state, "7.0")
            self.assertEqual(state("binary_sensor", "a_isLow").state, "unavailable")
            await hass.async_block_till_done()
            self.assertIsNotNone(state("sensor", "new_value"))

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
            loaded_coordinator = entry.runtime_data
            self.assertTrue(await hass.config_entries.async_unload(entry.entry_id))
            self.assertFalse(loaded_coordinator._listeners)

    async def test_empty_account_freshness_and_reconfigure(self):
        start = utcnow()
        hass = await self._open_home_assistant(
            {
                "recorder": {"commit_interval": 0},
                "http": {"server_host": "127.0.0.1", "server_port": unused_port()},
            }
        )
        await hass.async_start()
        registry = entity_registry.async_get(hass)

        def state(platform, unique_id):
            return hass.states.get(
                registry.async_get_entity_id(platform, DOMAIN, unique_id)
            )

        with patch.dict(
            BASE_URL_LIST, {"Global": self.base_url, "Europe": self.base_url}
        ):
            form = await hass.config_entries.flow.async_init(
                DOMAIN, context={"source": config_entries.SOURCE_USER}
            )
            result = await hass.config_entries.flow.async_configure(
                form["flow_id"], SETUP_DATA
            )
            entry = result["result"]
            await hass.async_block_till_done()
            coordinator = entry.runtime_data
            self.assertTrue(coordinator._listeners)
            self.assertIsNotNone(coordinator._unsub_refresh)
            self.assertFalse(
                entity_registry.async_entries_for_config_entry(registry, entry.entry_id)
            )

            now = utcnow().replace(microsecond=0)
            measurement = {
                "ValueInMgPerDl": 50,
                "TrendArrow": 2,
                "isLow": True,
                "isHigh": False,
                "FactoryTimestamp": (now - timedelta(hours=5)).isoformat(),
            }
            self.connections = [{"patientId": "new", "glucoseMeasurement": measurement}]
            await coordinator.async_refresh()
            await hass.async_block_till_done()
            self.assertEqual(state("sensor", "new_value").state, "unavailable")
            self.assertEqual(state("binary_sensor", "new_isLow").state, "unavailable")
            self.assertEqual(state("sensor", "new_delay").state, "300")
            self.assertIsNotNone(state("sensor", "new_last_measurement"))
            stable_entity_id = state("sensor", "new_value").entity_id

            self.assertEqual(state("binary_sensor", "new_reading_stale").state, "on")
            second = {
                "patientId": "second",
                "sensor": {"sn": "synthetic-3-plus", "pt": 4},
                "glucoseMeasurement": {
                    "FactoryTimestamp": now.isoformat(),
                    "ValueInMgPerDl": 126,
                },
            }
            self.connections[0]["sensor"] = {"sn": "synthetic-2-plus", "pt": 3}
            self.connections.append(second)
            await coordinator.async_refresh()
            await hass.async_block_till_done()
            self.assertEqual(
                state("binary_sensor", "second_reading_stale").state, "off"
            )
            self.assertEqual(state("sensor", "second_value").state, "7.0")
            self.assertEqual(state("sensor", "new_value").state, "unavailable")

            async def setting(platform, patient, key, value):
                entity = state(platform, f"{patient}_{key}").entity_id
                service, field = (
                    ("select_option", "option")
                    if platform == "select"
                    else ("set_value", "value")
                )
                await hass.services.async_call(
                    platform,
                    service,
                    {"entity_id": entity, field: value},
                    blocking=True,
                )
                await hass.async_block_till_done()

            self.assertEqual(state("sensor", "second_expected_end").state, "unknown")
            await setting("select", "second", "lifetime", "15")
            self.assertEqual(state("sensor", "second_expected_end").state, "unknown")
            activation = now - timedelta(days=16)
            second["sensor"]["a"] = activation.timestamp()
            self.connections[0]["sensor"]["a"] = activation.timestamp()
            await coordinator.async_refresh()
            await setting("select", "new", "lifetime", "14")
            self.assertEqual(
                state("sensor", "new_expected_end").state,
                (activation + timedelta(days=14)).isoformat(),
            )
            self.assertEqual(
                state("sensor", "second_expected_end").state,
                (activation + timedelta(days=15)).isoformat(),
            )
            self.assertEqual(
                state("binary_sensor", "second_reading_stale").state, "off"
            )
            await setting("number", "new", "custom_days", 10)
            await setting("select", "new", "lifetime", "custom")
            self.connections[0]["sensor"] = {"sn": "another", "a": now.timestamp()}
            await coordinator.async_refresh()
            self.assertEqual(
                state("sensor", "new_expected_end").state,
                (now + timedelta(days=10)).isoformat(),
            )
            self.assertEqual(
                state("sensor", "second_expected_end").state,
                (activation + timedelta(days=15)).isoformat(),
            )
            self.assertEqual(state("binary_sensor", "new_reading_stale").state, "on")
            self.assertIsNotNone(state("sensor", "second_last_sync"))

            second["glucoseMeasurement"]["ValueInMgPerDl"] = 144
            await coordinator.async_refresh()
            self.assertEqual(state("sensor", "second_value").state, "8.0")
            self.assertEqual(state("binary_sensor", "new_reading_stale").state, "on")

            measurement["FactoryTimestamp"] = (now + timedelta(minutes=5)).isoformat()
            await coordinator.async_refresh()
            self.assertEqual(state("sensor", "new_delay").state, "unknown")

            measurement["FactoryTimestamp"] = now.isoformat()
            await coordinator.async_refresh()
            self.assertEqual(state("sensor", "new_value").state, "2.8")
            self.assertEqual(
                state("sensor", "new_value").attributes["state_class"], "measurement"
            )
            self.assertEqual(state("binary_sensor", "new_isLow").state, "on")

            measurement["FactoryTimestamp"] = (now - timedelta(minutes=1)).isoformat()
            measurement["ValueInMgPerDl"] = 110
            await coordinator.async_refresh()
            self.assertEqual(state("sensor", "new_value").state, "2.8")
            self.connections[0]["sensor"] = {"sn": "replacement"}
            await coordinator.async_refresh()
            self.assertEqual(state("sensor", "new_value").state, "6.1")
            measurement["FactoryTimestamp"] = now.isoformat()
            measurement["ValueInMgPerDl"] = 50
            await coordinator.async_refresh()

            duplicate = await hass.config_entries.flow.async_init(
                DOMAIN, context={"source": config_entries.SOURCE_USER}
            )
            result = await hass.config_entries.flow.async_configure(
                duplicate["flow_id"], SETUP_DATA
            )
            self.assertEqual(result["reason"], "already_configured")

            form = await hass.config_entries.flow.async_init(
                DOMAIN,
                context={
                    "source": config_entries.SOURCE_RECONFIGURE,
                    "entry_id": entry.entry_id,
                },
            )
            result = await hass.config_entries.flow.async_configure(
                form["flow_id"],
                {
                    COUNTRY: "Europe",
                    CONF_UNIT_OF_MEASUREMENT: "mg/dL",
                    CONF_MAX_READING_AGE: 10,
                },
            )
            self.assertEqual(result["reason"], "reconfigure_successful")
            await hass.async_block_till_done()
            self.assertEqual(state("sensor", "new_value").state, "50")
            self.assertEqual(state("sensor", "new_value").entity_id, stable_entity_id)
            self.assertEqual(entry.data[COUNTRY], "Europe")
            recorder = get_instance(hass)
            await asyncio.wait_for(recorder.async_block_till_done(), timeout=10)
            recorded = await recorder.async_add_executor_job(
                history.get_significant_states,
                hass,
                start,
                utcnow(),
                [stable_entity_id],
            )
            self.assertIn(
                "2.8", {sample.state for sample in recorded[stable_entity_id]}
            )
            self.assertIn("50", {sample.state for sample in recorded[stable_entity_id]})

    async def test_upgrade_and_shared_patient_ownership(self):
        hass = await self._open_home_assistant()
        registry = entity_registry.async_get(hass)
        legacy = config_entries.ConfigEntry(
            version=1,
            minor_version=1,
            domain=DOMAIN,
            title="Legacy",
            data={
                key: value
                for key, value in SETUP_DATA.items()
                if key != CONF_MAX_READING_AGE
            },
            source=config_entries.SOURCE_USER,
            options={},
            unique_id=None,
            discovery_keys={},
            subentries_data=[],
            disabled_by=config_entries.ConfigEntryDisabler.USER,
        )
        self.connections = [{"patientId": "shared", "glucoseMeasurement": None}]
        with patch.dict(BASE_URL_LIST, {"Global": self.base_url}):
            await hass.config_entries.async_add(legacy)
            old_entity = registry.async_get_or_create(
                "sensor",
                DOMAIN,
                "shared_value",
                config_entry=legacy,
                suggested_object_id="my_glucose",
            )
            original_id = old_entity.entity_id
            await hass.config_entries.async_set_disabled_by(legacy.entry_id, None)
            await hass.async_block_till_done()
            self.assertEqual(legacy.unique_id, sha256(ACCOUNT.encode()).hexdigest())
            self.assertEqual(
                registry.async_get_entity_id("sensor", DOMAIN, "shared_value"),
                original_id,
            )
            self.assertEqual(
                registry.async_get(original_id).config_entry_id, legacy.entry_id
            )

            self.username = "other@example.test"
            self.account_id = "other-account"
            other_form = await hass.config_entries.flow.async_init(
                DOMAIN, context={"source": config_entries.SOURCE_USER}
            )
            result = await hass.config_entries.flow.async_configure(
                other_form["flow_id"], {**SETUP_DATA, CONF_USERNAME: self.username}
            )
            other = result["result"]
            await hass.async_block_till_done()
            self.assertEqual(
                registry.async_get(original_id).config_entry_id, legacy.entry_id
            )

            self.connections[0]["glucoseMeasurement"] = {
                "FactoryTimestamp": utcnow().isoformat(),
                "ValueInMgPerDl": 126,
            }
            await other.runtime_data.async_refresh()
            legacy.runtime_data.async_set_updated_data({})
            await hass.async_block_till_done()
            self.assertEqual(hass.states.get(original_id).state, "7.0")
            self.connections[0]["glucoseMeasurement"]["ValueInMgPerDl"] = 90
            await other.runtime_data.async_refresh()
            await hass.async_block_till_done()
            self.assertEqual(hass.states.get(original_id).state, "5.0")

            self.assertTrue(await hass.config_entries.async_unload(legacy.entry_id))
            await hass.async_block_till_done()
            self.assertEqual(
                registry.async_get(original_id).config_entry_id, other.entry_id
            )
            self.assertIsNotNone(hass.states.get(original_id))
