"""LibreLink API and config-entry regression tests with a local HTTP server."""

import asyncio
import unittest
from datetime import timedelta
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic, time
from unittest.mock import Mock, patch

from aiohttp import ClientSession, web
from aiohttp.test_utils import TestServer, unused_port
from homeassistant import bootstrap, config_entries, loader
from homeassistant.components.recorder import get_instance, history
from homeassistant.const import CONF_PASSWORD, CONF_UNIT_OF_MEASUREMENT, CONF_USERNAME
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import device_registry, entity_registry
from homeassistant.util.dt import utcnow

from custom_components.librelink import async_remove_config_entry_device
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
    CARD_URL,
    CLIENT_VERSIONS,
    CONF_MAX_READING_AGE,
    COUNTRY,
    DOMAIN,
    REGIONAL_API_URLS,
)
from custom_components.librelink.diagnostics import (
    async_get_config_entry_diagnostics,
)
from custom_components.librelink.frontend import websocket_report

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
        self.refused_versions = {}
        self.expires = None
        self.secondary = {}
        self.secondary_status = 200
        app = web.Application()
        app.router.add_post("/llu/auth/login", self.login)
        app.router.add_get("/llu/connections", self.get_connections)
        app.router.add_get("/llu/connections/{patient}/{kind}", self.get_secondary)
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
        version = request.headers["version"]
        self.assertIn(version, CLIENT_VERSIONS)
        self.assertEqual(request.headers["User-Agent"], f"LibreLinkUp/{version}")
        if refused := self.refused_versions.get(version):
            return refused()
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
                    "authTicket": {"token": self.token, "expires": self.expires},
                    "user": {"id": self.account_id},
                },
            }
        )

    async def get_secondary(self, request):
        self.assertEqual(request.headers["Authorization"], f"Bearer {self.token}")
        if self.secondary_status != 200:
            return web.Response(status=self.secondary_status)
        kind = request.match_info["kind"]
        data = self.secondary.get(kind, {} if kind == "graph" else [])
        return web.json_response({"status": 0, "data": data})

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

    async def test_older_identity_is_used_only_when_needed(self):
        await self.client.async_get_data()
        self.assertEqual(self.client.client_version, CLIENT_VERSIONS[0])
        refusals = (
            lambda: web.Response(status=403),
            lambda: web.Response(body=b"\x00\x01", content_type="application/json"),
            lambda: web.json_response({"status": 0, "data": "encrypted"}),
        )
        for refusal in refusals:
            with self.subTest(refusal=refusal):
                self.refused_versions = {CLIENT_VERSIONS[0]: refusal}
                client = LibreLinkApiClient(
                    self.username, PASSWORD, self.base_url, self.session
                )
                await client.async_get_data()
                self.assertEqual(client.client_version, CLIENT_VERSIONS[1])
        self.refused_versions = dict.fromkeys(CLIENT_VERSIONS, refusals[0])
        client = LibreLinkApiClient(
            self.username, PASSWORD, self.base_url, self.session
        )
        with self.assertRaises(LibreLinkApiAccessError):
            await client.async_get_data()
        self.assertEqual(client.client_version, CLIENT_VERSIONS[0])

    async def test_newest_version_is_tried_again_after_older_one_stops(self):
        refuse = {
            "forbidden": lambda: web.Response(status=403),
            "unreadable": lambda: web.Response(text="x", content_type="text/html"),
        }
        for name, answer in refuse.items():
            with self.subTest(refusal=name):
                client = LibreLinkApiClient(
                    self.username, PASSWORD, self.base_url, self.session
                )
                self.refused_versions = {CLIENT_VERSIONS[0]: answer}
                await client.async_get_data()
                self.assertEqual(client.client_version, CLIENT_VERSIONS[1])
                self.refused_versions = {CLIENT_VERSIONS[1]: answer}
                self.token = "expired"
                with self.assertRaises(LibreLinkApiError):
                    await client.async_get_data()
                with patch(
                    "custom_components.librelink.api.monotonic",
                    return_value=monotonic() + 61,
                ):
                    await client.async_get_data()
                self.assertEqual(client.client_version, CLIENT_VERSIONS[0])

    async def test_maintenance_page_pauses_requests(self):
        await self.client.async_get_data()
        before = self.login_count
        self.refused_versions = dict.fromkeys(
            CLIENT_VERSIONS,
            lambda: web.Response(text="<html></html>", content_type="text/html"),
        )
        self.token = "expired"
        for _ in range(5):
            with self.assertRaises(LibreLinkApiError):
                await self.client.async_get_data()
        self.assertLessEqual(self.login_count - before, 4)
        self.refused_versions = {}
        with patch(
            "custom_components.librelink.api.monotonic",
            return_value=monotonic() + 61,
        ):
            await self.client.async_get_data()
        self.assertEqual(self.client.client_version, CLIENT_VERSIONS[0])

    async def test_short_lived_ticket_is_renewed_before_it_expires(self):
        self.expires = time() + 60
        self.connection_response = {"status": 0, "data": []}
        await self.client.async_get_data()
        await self.client.async_get_data()
        self.assertEqual(self.login_count, 2)
        self.expires = time() + 3600
        await self.client.async_get_data()
        await self.client.async_get_data()
        self.assertEqual(self.login_count, 3)

    async def test_rate_limits_pause_requests(self):
        locked = {
            "status": 429,
            "data": {"code": 60, "data": {"lockout": 300}, "message": "locked"},
        }
        for status, response, delay in ((430, None, 60), (None, locked, 300)):
            with self.subTest(status=status):
                self.login_count = 0
                self.login_status, self.login_response = status, response
                client = LibreLinkApiClient(
                    self.username, PASSWORD, self.base_url, self.session
                )
                for attempt in range(3):
                    with self.assertRaises(LibreLinkApiCommunicationError) as error:
                        await client.async_get_data()
                    if attempt == 0:
                        self.assertEqual(error.exception.retry_after, delay)
                self.assertEqual(self.login_count, 1)

    async def test_secondary_data_never_blocks_readings(self):
        self.connections = [{"patientId": "a"}]
        await self.client.async_get_data()
        self.secondary["graph"] = {
            "activeSensors": [{}],
            "graphData": [
                {"FactoryTimestamp": "5/21/2022 1:44:51 AM", "ValueInMgPerDl": 115},
                {"FactoryTimestamp": "5/21/2022 1:39:50 AM", "ValueInMgPerDl": 117},
            ],
        }
        details = await self.client.async_get_details("a")
        self.assertEqual([item.glucose for item in details.history], [117, 115])
        for status in (404, 500):
            self.secondary_status = status
            with self.assertRaises(LibreLinkApiError):
                await self.client.async_get_logbook("a")
            await self.client.async_get_data()
        self.secondary_status = 429
        with self.assertRaises(LibreLinkApiCommunicationError):
            await self.client.async_get_logbook("a")
        with self.assertRaises(LibreLinkApiCommunicationError):
            await self.client.async_get_data()

    async def test_privacy_cards_and_device_removal(self):
        hass = await self._open_home_assistant(
            {
                "http": {"server_host": "127.0.0.1", "server_port": unused_port()},
                "recorder": {"commit_interval": 0},
            }
        )
        await hass.async_start()
        entities = entity_registry.async_get(hass)
        devices = device_registry.async_get(hass)
        now = utcnow()
        jane, john = (
            {
                "patientId": patient_id,
                "firstName": name,
                "lastName": "Doe",
                "targetLow": 70,
                "targetHigh": 170,
                "sensor": {"sn": "SECRETSERIAL", "pt": 4, "a": now.timestamp() - 86400},
                "glucoseMeasurement": {
                    "ValueInMgPerDl": 126,
                    "TrendArrow": 4,
                    "FactoryTimestamp": now.isoformat(),
                },
            }
            for patient_id, name in (("id-jane", "Jane"), ("id-john", "John"))
        )
        self.connections = [jane, john]
        self.secondary["graph"] = {
            "graphData": [
                {
                    "FactoryTimestamp": (now - timedelta(minutes=minutes)).isoformat(),
                    "ValueInMgPerDl": 108,
                }
                for minutes in range(15, 720, 15)
            ]
        }

        def device_of(patient_id):
            return next(
                device
                for device in device_registry.async_entries_for_config_entry(
                    devices, entry.entry_id
                )
                if (DOMAIN, patient_id) in device.identifiers
            )

        def entity_id(key, platform="sensor"):
            return entities.async_get_entity_id(platform, DOMAIN, key)

        with patch.dict(BASE_URL_LIST, {"Global": self.base_url}):
            form = await hass.config_entries.flow.async_init(
                DOMAIN, context={"source": config_entries.SOURCE_USER}
            )
            result = await hass.config_entries.flow.async_configure(
                form["flow_id"], {**SETUP_DATA, "hide_identity": True}
            )
            self.assertEqual(result["step_id"], "alias")
            self.assertEqual(result["description_placeholders"]["patient"], "Jane Doe")

            async def alias(value):
                return await hass.config_entries.flow.async_configure(
                    result["flow_id"], {"alias": value}
                )

            self.assertEqual((await alias(" "))["errors"], {"alias": "alias_empty"})
            await alias("Blue")
            self.assertEqual((await alias("blue"))["errors"], {"alias": "alias_used"})
            entry = (await alias("Green"))["result"]
            await hass.async_block_till_done()

            self.assertEqual(
                entity_id("id-jane_value"), "sensor.blue_glucose_measurement"
            )
            names = {
                state.attributes.get("friendly_name")
                for state in hass.states.async_all()
                if state.entity_id.partition(".")[2].startswith("blue")
            }
            self.assertIn("Blue Expected sensor end", names)
            self.assertNotIn("Blue", names)
            visible = str([state.as_dict() for state in hass.states.async_all()])
            for secret in ("Jane", "John", "Doe", "id-jane", "SECRETSERIAL"):
                self.assertNotIn(secret, visible)
            self.assertEqual(
                hass.states.get(entity_id("id-jane_trend_state")).state, "rising"
            )
            self.assertEqual(
                hass.states.get(entity_id("id-jane_range")).state, "in_range"
            )
            self.assertEqual(
                hass.states.get(entity_id("id-jane_change_15m")).state, "1.0"
            )
            self.assertEqual(
                hass.states.get(entity_id("id-jane_target_high")).state, "9.4"
            )
            self.assertEqual(
                hass.states.get(entity_id("id-jane_gmi_14d")).state, "unknown"
            )

            diagnostics = str(await async_get_config_entry_diagnostics(hass, entry))
            for secret in ("Blue", "Jane", "id-jane", PASSWORD, self.username):
                self.assertNotIn(secret, diagnostics)

            await hass.services.async_call(
                "number",
                "set_value",
                {"entity_id": entity_id("id-jane_lab_hba1c", "number"), "value": 6.9},
                blocking=True,
            )
            await hass.services.async_call(
                "date",
                "set_value",
                {
                    "entity_id": entity_id("id-jane_lab_hba1c_date", "date"),
                    "date": "2026-11-12",
                },
                blocking=True,
            )

            def report(entity, allowed=True):
                connection = Mock()
                connection.user.permissions.check_entity.return_value = allowed
                websocket_report(hass, connection, {"id": 1, "entity_id": entity})
                return connection

            sent = report(entity_id("id-jane_value")).send_result.call_args[0][1]
            self.assertEqual(sent["name"], "Blue")
            self.assertEqual(sent["lab"], {"value": 6.9, "date": "2026-11-12"})
            self.assertEqual(sent["reading"]["change"], 18)
            self.assertGreater(sent["last_24h"]["coverage"], 45)
            self.assertNotIn("id-jane", str(sent))
            self.assertEqual(
                report(entity_id("id-jane_value"), False).send_error.call_args[0][1],
                "unauthorized",
            )
            self.assertEqual(report("sun.sun").send_error.call_args[0][1], "not_found")
            async with self.session.get(
                f"http://127.0.0.1:{hass.http.server_port}{CARD_URL}"
            ) as response:
                self.assertEqual(response.status, 200)
                self.assertIn("librelink-card", await response.text())

            # The user can show the real names again, including in entity IDs.
            form = await hass.config_entries.flow.async_init(
                DOMAIN,
                context={
                    "source": config_entries.SOURCE_RECONFIGURE,
                    "entry_id": entry.entry_id,
                },
            )
            settings = {
                key: value
                for key, value in SETUP_DATA.items()
                if key not in (CONF_USERNAME, CONF_PASSWORD)
            }
            await hass.config_entries.flow.async_configure(
                form["flow_id"],
                {**settings, "hide_identity": False, "rename_entities": True},
            )
            await hass.async_block_till_done()
            self.assertEqual(
                entity_id("id-jane_value"), "sensor.jane_doe_glucose_measurement"
            )
            device = device_of("id-jane")
            self.assertEqual(device.name, "Jane Doe")

            jane["firstName"] = "Janet"
            await entry.runtime_data.async_refresh()
            await hass.async_block_till_done()
            device = device_of("id-jane")
            self.assertEqual(device.name, "Janet Doe")
            self.assertFalse(
                await async_remove_config_entry_device(hass, entry, device)
            )
            self.connections = [john]
            await entry.runtime_data.async_refresh()
            await hass.async_block_till_done()
            history_store = hass.data[DOMAIN].history
            self.assertTrue(history_store.slots("id-jane"))
            self.assertTrue(await async_remove_config_entry_device(hass, entry, device))
            self.assertFalse(history_store.slots("id-jane"))

            # The readings kept by the recorder seed an empty history.
            recorder = get_instance(hass)
            await asyncio.wait_for(recorder.async_block_till_done(), timeout=10)
            await history_store.async_forget("id-john")
            await history_store.async_import_recorder("id-john")
            self.assertEqual(set(history_store.slots("id-john").values()), {126})

            await hass.config_entries.async_remove(entry.entry_id)
            await hass.async_block_till_done()
            self.assertFalse(history_store.slots("id-john"))

    async def test_intakes_ratios_and_health_data(self):
        port = unused_port()
        hass = await self._open_home_assistant(
            {
                "http": {"server_host": "127.0.0.1", "server_port": port},
                "recorder": {"commit_interval": 0},
            }
        )
        await hass.async_start()
        entities = entity_registry.async_get(hass)
        now = utcnow()
        self.connections = [
            {
                "patientId": patient_id,
                "firstName": name,
                "glucoseMeasurement": {
                    "ValueInMgPerDl": 126,
                    "TrendArrow": 3,
                    "FactoryTimestamp": now.isoformat(),
                },
            }
            for patient_id, name in (("id-jane", "Jane"), ("id-john", "John"))
        ]
        with patch.dict(BASE_URL_LIST, {"Global": self.base_url}):
            form = await hass.config_entries.flow.async_init(
                DOMAIN, context={"source": config_entries.SOURCE_USER}
            )
            entry = (
                await hass.config_entries.flow.async_configure(
                    form["flow_id"], SETUP_DATA
                )
            )["result"]
            await hass.async_block_till_done()
        jane, john = (
            entities.async_get_entity_id("sensor", DOMAIN, f"{key}_value")
            for key in ("id-jane", "id-john")
        )

        async def connect(group):
            user = await hass.auth.async_create_user(group, group_ids=[group])
            refresh = await hass.auth.async_create_refresh_token(
                user, client_id="http://localhost/"
            )
            socket = await self.session.ws_connect(
                f"http://127.0.0.1:{port}/api/websocket"
            )
            self.addAsyncCleanup(socket.close)
            await socket.receive_json()
            await socket.send_json(
                {
                    "type": "auth",
                    "access_token": hass.auth.async_create_access_token(refresh),
                }
            )
            self.assertEqual((await socket.receive_json())["type"], "auth_ok")
            number = 0

            async def call(command, entity=jane, **data):
                nonlocal number
                number += 1
                await socket.send_json(
                    {
                        "id": number,
                        "type": f"librelink/{command}",
                        "entity_id": entity,
                        **data,
                    }
                )
                answer = await socket.receive_json()
                return answer["result"] if answer["success"] else answer["error"]

            return call

        call = await connect("system-users")
        reader = await connect("system-read-only")

        # Nothing chosen and nothing entered: the cards receive what 1.6 sent.
        plain = await call("report")
        self.assertNotIn("intakes", plain)
        self.assertNotIn("sleep", plain)
        self.assertEqual(await call("health"), {"connected": False})

        ranges = [{"start": 660, "grams": 10}, {"start": 360, "grams": 8.5}]
        self.assertIsNone(await call("ratios/save", ranges=ranges, step=0.5))
        for broken in (
            [{"start": 1440, "grams": 10}],
            [{"start": 0, "grams": 0}],
            [*ranges, {"start": 360, "grams": 9}],
        ):
            error = await call("ratios/save", ranges=broken, step=0.5)
            self.assertEqual(error["code"], "invalid_format")
        journal = await call("journal")
        self.assertEqual([item["start"] for item in journal["ratios"]], [360, 660])
        self.assertEqual(
            [item["name"] for item in journal["patients"]], ["Jane", "John"]
        )
        self.assertEqual((await call("journal", john))["ratios"], [])

        meal = await call("journal/add", kind="rapid", carbs=60, insulin=7.5)
        for broken in (
            {"kind": "rapid"},
            {"kind": "rapid", "insulin": -1},
            {"kind": "rapid", "insulin": 1000},
            {"kind": "basal", "insulin": 18, "carbs": 10},
            {"kind": "rapid", "carbs": 10, "time": "25:00"},
        ):
            with self.subTest(broken=broken):
                self.assertEqual(
                    (await call("journal/add", **broken))["code"], "invalid_format"
                )
        report = await call("report")
        self.assertEqual(report["intakes"]["last_24h"]["rapid"], 7.5)
        self.assertEqual(report["intakes"]["events"], [meal])
        self.assertNotIn("intakes", await call("report", john))

        # A read-only user sees the intakes and cannot change anything.
        self.assertFalse((await reader("journal"))["can_edit"])
        for command, data in (
            ("journal/add", {"kind": "rapid", "carbs": 10}),
            ("journal/delete", {"intake_id": meal["id"]}),
            ("ratios/save", {"ranges": [], "step": 1}),
        ):
            self.assertEqual((await reader(command, **data))["code"], "unauthorized")

        # The phone's sensors are recognised whatever their names are.
        phone = device_registry.async_get(hass).async_get_or_create(
            config_entry_id=entry.entry_id, identifiers={("mobile_app", "phone")}
        )
        sensors = {}
        for key, name in (
            ("health_connect_heart_rate", "pouls"),
            ("health_connect_resting_heart_rate", "repos"),
            ("health_connect_sleep_duration", "nuit"),
            ("health_connect_body_temperature", "temp"),
            ("battery_level", "batterie"),
        ):
            sensors[key] = entities.async_get_or_create(
                "sensor",
                "mobile_app",
                f"webhook_{key}",
                suggested_object_id=name,
                device_id=phone.id,
            ).entity_id
        night = (now - timedelta(days=2)).isoformat()
        nuit, temp = (
            sensors[f"health_connect_{key}"]
            for key in ("sleep_duration", "body_temperature")
        )
        hass.states.async_set(
            nuit, "405", {"unit_of_measurement": "min", "endTime": night}
        )
        await hass.async_block_till_done()
        await asyncio.wait_for(get_instance(hass).async_block_till_done(), timeout=10)
        hass.states.async_set(nuit, "unavailable")

        async def configure(first, second=None):
            form = await hass.config_entries.options.async_init(entry.entry_id)
            result = await hass.config_entries.options.async_configure(
                form["flow_id"], {"patient": "id-jane", **first}
            )
            if second is None:
                return result
            return await hass.config_entries.options.async_configure(
                result["flow_id"], second
            )

        empty = device_registry.async_get(hass).async_get_or_create(
            config_entry_id=entry.entry_id, identifiers={("mobile_app", "empty")}
        )
        self.assertEqual(
            (await configure({"phone": empty.id}))["errors"],
            {"phone": "no_health_sensors"},
        )
        form = await configure({"phone": phone.id})
        found = {
            key.schema: key.description["suggested_value"]
            for key in form["data_schema"].schema
            if key.description
        }
        self.assertEqual(
            set(found), {"heart_rate", "resting_heart_rate", "sleep", "temperature"}
        )
        result = await hass.config_entries.options.async_configure(
            form["flow_id"], found
        )
        self.assertEqual(result["type"], FlowResultType.CREATE_ENTRY)

        # The recorded night is used, then live values, even after a rename.
        self.assertIn(405, (await call("report"))["sleep"])
        entities.async_update_entity(temp, new_entity_id="sensor.thermometer")
        await hass.async_block_till_done()
        hass.states.async_set(
            "sensor.thermometer", "101.3", {"unit_of_measurement": "°F"}
        )
        await hass.async_block_till_done()
        data = await call("health")
        self.assertTrue(data["connected"])
        self.assertEqual(data["signs"]["temperature"]["now"], 38.5)
        self.assertEqual(len(data["glucose"]), 288)
        self.assertEqual(await call("health", john), {"connected": False})
        diagnostics = str(await async_get_config_entry_diagnostics(hass, entry))
        for secret in ("Jane", "thermometer", "38.5", "405"):
            self.assertNotIn(secret, diagnostics)

        # Clearing every source disconnects the phone and erases its data.
        await configure({}, {})
        self.assertEqual(await call("health"), {"connected": False})
        self.assertNotIn("sleep", await call("report"))
        self.assertIsNone(await call("journal/delete", intake_id=meal["id"]))
        self.assertEqual(
            (await call("journal/delete", intake_id=meal["id"]))["code"], "not_found"
        )
        self.assertEqual(
            {**await call("report"), "end": 0, "reading": 0},
            {**plain, "end": 0, "reading": 0},
        )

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
