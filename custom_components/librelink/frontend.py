"""Serve the dashboard cards and the data they display."""

from pathlib import Path
from typing import Any

import voluptuous as vol
from homeassistant.auth.permissions.const import POLICY_READ
from homeassistant.components import websocket_api
from homeassistant.components.http import StaticPathConfig
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er

from .const import CARD_URL, DOMAIN, VERSION
from .privacy import display_name


async def async_setup_cards(hass: HomeAssistant) -> None:
    """Make the cards available without adding a dashboard resource."""
    websocket_api.async_register_command(hass, websocket_report)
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
    entity_id = msg["entity_id"]
    if not connection.user.permissions.check_entity(entity_id, POLICY_READ):
        connection.send_error(msg["id"], websocket_api.ERR_UNAUTHORIZED, "Unauthorized")
        return
    entity = er.async_get(hass).async_get(entity_id)
    if entity is None or entity.platform != DOMAIN or entity.device_id is None:
        connection.send_error(
            msg["id"], websocket_api.ERR_NOT_FOUND, "Not a LibreLink entity"
        )
        return
    device = dr.async_get(hass).async_get(entity.device_id)
    patient_id = next(
        (key for domain, key in device.identifiers if domain == DOMAIN), None
    )
    pool = hass.data[DOMAIN]
    if patient_id is None:
        connection.send_error(
            msg["id"], websocket_api.ERR_NOT_FOUND, "Not a LibreLink entity"
        )
        return
    owner = pool.owner(patient_id)
    source = pool.source(patient_id)
    patient = source.data.get(patient_id) if source else None
    reading = patient.measurement if patient else None
    settings = pool.preferences.get(patient_id, {})
    lifetime = settings.get("lifetime")
    if lifetime == "custom":
        lifetime = settings.get("custom_days", 14)
    elif lifetime in ("14", "15"):
        lifetime = int(lifetime)
    else:
        lifetime = None
    change = None
    if reading and reading.timestamp and reading.glucose is not None:
        change = pool.history.change(patient_id, reading)
    connection.send_result(
        msg["id"],
        {
            "name": display_name(owner.config_entry, patient_id, patient.name)
            if owner and patient
            else device.name,
            "reading": {
                "glucose": reading.glucose,
                "timestamp": reading.timestamp.timestamp()
                if reading.timestamp
                else None,
                "trend": reading.trend,
                "change": round(change) if change is not None else None,
            }
            if reading and reading.glucose is not None
            else None,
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
            **pool.history.report(patient_id),
        },
    )
