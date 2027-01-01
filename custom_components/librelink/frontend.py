"""Serve the dashboard cards and the data they display."""

from datetime import date, timedelta
from pathlib import Path
from time import time
from typing import Any

import voluptuous as vol
from homeassistant.auth.permissions.const import POLICY_CONTROL, POLICY_READ
from homeassistant.components import websocket_api
from homeassistant.components.http import StaticPathConfig
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util

from .const import CARD_URL, DOMAIN, VERSION
from .health import sign
from .journal import (
    KINDS,
    MAX_CARBS,
    MAX_GRAMS,
    MAX_INSULIN,
    STEPS,
    clean_ratios,
    intake_time,
)
from .privacy import display_name
from .stats import SLOT_SECONDS, SLOTS_PER_DAY


async def async_setup_cards(hass: HomeAssistant) -> None:
    """Make the cards available without adding a dashboard resource."""
    for command in (
        websocket_report,
        websocket_health,
        websocket_journal,
        websocket_add_intake,
        websocket_delete_intake,
        websocket_save_ratios,
    ):
        websocket_api.async_register_command(hass, command)
    await hass.http.async_register_static_paths(
        [
            StaticPathConfig(
                CARD_URL, str(Path(__file__).parent / "www" / "librelink-cards.js")
            )
        ]
    )
    if "frontend" in hass.config.components:
        # Imported here because Home Assistant can run without its frontend.
        from homeassistant.components.frontend import add_extra_js_url

        add_extra_js_url(hass, f"{CARD_URL}?v={VERSION}")


def _patient(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
    policy: str = POLICY_READ,
) -> str | None:
    """Return the patient of a glucose entity this user may access."""
    entity_id = msg["entity_id"]
    if not connection.user.permissions.check_entity(entity_id, policy):
        connection.send_error(msg["id"], websocket_api.ERR_UNAUTHORIZED, "Unauthorized")
        return None
    entity = er.async_get(hass).async_get(entity_id)
    if entity is not None and entity.platform == DOMAIN and entity.device_id:
        device = dr.async_get(hass).async_get(entity.device_id)
        for domain, key in device.identifiers if device else ():
            if domain == DOMAIN:
                return key
    connection.send_error(
        msg["id"], websocket_api.ERR_NOT_FOUND, "Not a LibreLink entity"
    )
    return None


def _name(hass: HomeAssistant, pool, patient_id: str) -> str | None:
    """Return the name or pseudonym to show for a patient."""
    owner = pool.owner(patient_id)
    if owner and (patient := (owner.data or {}).get(patient_id)):
        return display_name(owner.config_entry, patient_id, patient.name)
    device = dr.async_get(hass).async_get_device({(DOMAIN, patient_id)})
    return device.name if device else None


def _reading(pool, patient_id: str) -> dict[str, Any] | None:
    """Return the latest glucose reading."""
    source = pool.source(patient_id)
    patient = source.data.get(patient_id) if source else None
    reading = patient.measurement if patient else None
    if reading is None or reading.glucose is None:
        return None
    change = pool.history.change(patient_id, reading) if reading.timestamp else None
    return {
        "glucose": reading.glucose,
        "timestamp": reading.timestamp.timestamp() if reading.timestamp else None,
        "trend": reading.trend,
        "change": round(change) if change is not None else None,
    }


def _extras(pool, patient_id: str, report: dict[str, Any]) -> dict[str, Any]:
    """Add intakes and sleep, only for patients who have any.

    Without these keys the cards draw exactly what they drew before 1.7.
    """
    journal = pool.journal
    extras: dict[str, Any] = {}
    end = report["end"]
    if journal.intakes(patient_id):
        week = 7 * 86400
        days = []
        for day in report["days"]:
            start = dt_util.start_of_local_day(date.fromisoformat(day["date"]))
            after = dt_util.start_of_local_day(start.date() + timedelta(days=1))
            days.append(
                journal.totals(patient_id, start.timestamp(), after.timestamp())
            )
        extras["intakes"] = {
            "events": [
                item for item in journal.intakes(patient_id) if item["t"] > end - 86400
            ],
            "last_24h": journal.totals(patient_id, end - 86400, end),
            "last_14d": journal.totals(patient_id, end - 2 * week, end),
            "weeks": [
                journal.totals(patient_id, end - (index + 1) * week, end - index * week)
                for index in range(4)
            ],
            "days": days,
        }
    nights = pool.health.nights(patient_id)
    sleep = [nights.get(day["date"]) for day in report["days"]]
    if any(sleep):
        extras["sleep"] = sleep
    return extras


@callback
@websocket_api.websocket_command(
    {vol.Required("type"): "librelink/report", vol.Required("entity_id"): str}
)
def websocket_report(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Send one patient's report to users allowed to read the glucose entity."""
    if (patient_id := _patient(hass, connection, msg)) is None:
        return
    pool = hass.data[DOMAIN]
    source = pool.source(patient_id)
    patient = source.data.get(patient_id) if source else None
    settings = pool.preferences.get(patient_id, {})
    lifetime = settings.get("lifetime")
    if lifetime == "custom":
        lifetime = settings.get("custom_days", 14)
    elif lifetime in ("14", "15"):
        lifetime = int(lifetime)
    else:
        lifetime = None
    report = pool.history.report(patient_id)
    connection.send_result(
        msg["id"],
        {
            "name": _name(hass, pool, patient_id),
            "reading": _reading(pool, patient_id),
            "sensor": {
                "activation": patient.sensor_activation.timestamp(),
                "lifetime": lifetime,
            }
            if patient and patient.sensor_activation
            else None,
            "target": [patient.target_low, patient.target_high] if patient else None,
            "lab": {
                "value": settings["lab_hba1c"],
                "date": settings.get("lab_hba1c_date"),
            }
            if settings.get("lab_hba1c")
            else None,
            **report,
            **_extras(pool, patient_id, report),
        },
    )


@callback
@websocket_api.websocket_command(
    {vol.Required("type"): "librelink/health", vol.Required("entity_id"): str}
)
def websocket_health(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Send what the activity and temperature cards display."""
    if (patient_id := _patient(hass, connection, msg)) is None:
        return
    pool = hass.data[DOMAIN]
    result: dict[str, Any] = {"connected": pool.health.connected(patient_id)}
    if result["connected"]:
        now = int(time()) // SLOT_SECONDS
        slots = pool.history.slots(patient_id)
        glucose = []
        rapid = []
        for ago in range(30):
            summary = pool.history.summary(
                patient_id, SLOTS_PER_DAY, ago * SLOTS_PER_DAY, now
            )
            glucose.append(summary.mean if summary and summary.reliable else None)
            end = (now + 1) * SLOT_SECONDS - ago * 86400
            totals = pool.journal.totals(patient_id, end - 86400, end)
            rapid.append(totals["rapid"] if totals and totals["rapid"] else None)
        signs = pool.health.signs(patient_id)
        for name, values, minimum in (("glucose", glucose, 15), ("rapid", rapid, 3)):
            usual = [value for value in values[2:] if value is not None]
            if (found := sign(values[0], usual, minimum)) and usual:
                signs["signs"][name] = {**found, "current": True}
        result |= {
            "end": (now + 1) * SLOT_SECONDS,
            "glucose": [
                slots.get(slot) for slot in range(now - SLOTS_PER_DAY + 1, now + 1)
            ],
            "activity": pool.health.activity(patient_id, slots, now),
            **signs,
        }
    connection.send_result(msg["id"], result)


@callback
@websocket_api.websocket_command(
    {vol.Required("type"): "librelink/journal", vol.Required("entity_id"): str}
)
def websocket_journal(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Send the ratios and the latest intakes."""
    if (patient_id := _patient(hass, connection, msg)) is None:
        return
    pool = hass.data[DOMAIN]
    settings = pool.preferences.get(patient_id, {})
    patients = []
    for entity in er.async_get(hass).entities.values():
        if (
            entity.platform == DOMAIN
            and entity.unique_id.endswith("_value")
            and not entity.disabled
            and connection.user.permissions.check_entity(entity.entity_id, POLICY_READ)
        ):
            key = entity.unique_id.removesuffix("_value")
            patients.append(
                {"entity_id": entity.entity_id, "name": _name(hass, pool, key)}
            )
    connection.send_result(
        msg["id"],
        {
            "name": _name(hass, pool, patient_id),
            "reading": _reading(pool, patient_id),
            "ratios": settings.get("ratios", []),
            "step": settings.get("insulin_step", 0.5),
            "recent": pool.journal.intakes(patient_id)[-4:],
            "can_edit": connection.user.permissions.check_entity(
                msg["entity_id"], POLICY_CONTROL
            ),
            "patients": sorted(patients, key=lambda item: item["name"] or ""),
        },
    )


@websocket_api.websocket_command(
    {
        vol.Required("type"): "librelink/journal/add",
        vol.Required("entity_id"): str,
        vol.Required("kind"): vol.In(KINDS),
        vol.Optional("time"): cv.time,
        vol.Optional("carbs"): vol.All(
            vol.Coerce(float), vol.Range(min=0, max=MAX_CARBS, min_included=False)
        ),
        vol.Optional("insulin"): vol.All(
            vol.Coerce(float), vol.Range(min=0, max=MAX_INSULIN, min_included=False)
        ),
    }
)
@websocket_api.async_response
async def websocket_add_intake(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Record carbohydrates, insulin or both."""
    if (patient_id := _patient(hass, connection, msg, POLICY_CONTROL)) is None:
        return
    carbs, insulin = msg.get("carbs"), msg.get("insulin")
    if (not carbs and not insulin) or (
        msg["kind"] == "basal" and (carbs or not insulin)
    ):
        connection.send_error(
            msg["id"], websocket_api.ERR_INVALID_FORMAT, "Nothing to record"
        )
        return
    intake = await hass.data[DOMAIN].journal.async_add(
        patient_id,
        intake_time(msg.get("time"), dt_util.utcnow()),
        msg["kind"],
        carbs,
        insulin,
    )
    connection.send_result(msg["id"], intake)


@websocket_api.websocket_command(
    {
        vol.Required("type"): "librelink/journal/delete",
        vol.Required("entity_id"): str,
        vol.Required("intake_id"): str,
    }
)
@websocket_api.async_response
async def websocket_delete_intake(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Remove an intake entered by mistake."""
    if (patient_id := _patient(hass, connection, msg, POLICY_CONTROL)) is None:
        return
    if await hass.data[DOMAIN].journal.async_delete(patient_id, msg["intake_id"]):
        connection.send_result(msg["id"])
    else:
        connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, "Unknown intake")


@callback
@websocket_api.websocket_command(
    {
        vol.Required("type"): "librelink/ratios/save",
        vol.Required("entity_id"): str,
        vol.Required("step"): vol.In(STEPS),
        vol.Required("ranges"): [
            {
                vol.Required("start"): vol.All(int, vol.Range(min=0, max=1439)),
                vol.Required("grams"): vol.All(
                    vol.Coerce(float), vol.Range(min=1, max=MAX_GRAMS)
                ),
            }
        ],
    }
)
def websocket_save_ratios(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Save one patient's carbohydrate ratios for the whole day."""
    if (patient_id := _patient(hass, connection, msg, POLICY_CONTROL)) is None:
        return
    try:
        ranges = clean_ratios(msg["ranges"])
    except ValueError as err:
        connection.send_error(msg["id"], websocket_api.ERR_INVALID_FORMAT, str(err))
        return
    pool = hass.data[DOMAIN]
    pool.async_set_preference(patient_id, "ratios", ranges)
    pool.async_set_preference(patient_id, "insulin_step", msg["step"])
    connection.send_result(msg["id"])
