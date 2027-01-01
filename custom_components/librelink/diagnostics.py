"""Diagnostics that can be shared publicly: no identity, credential or reading."""

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.const import CONF_PASSWORD, CONF_USERNAME
from homeassistant.core import HomeAssistant

from .const import CONF_ALIASES, DOMAIN, VERSION
from .coordinator import LibreLinkConfigEntry


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: LibreLinkConfigEntry
) -> dict:
    """Describe the state of the account without identifying anyone."""
    coordinator = entry.runtime_data
    pool = hass.data[DOMAIN]
    history = pool.history
    patients = []
    for patient_id, patient in (coordinator.data or {}).items():
        reading = patient.measurement
        details = coordinator.details.get(patient_id)
        patients.append(
            {
                "has_reading": reading is not None and reading.glucose is not None,
                "has_timestamp": reading is not None and reading.timestamp is not None,
                "has_trend": reading is not None and reading.trend is not None,
                "has_sensor": patient.sensor_activation is not None,
                "has_targets": patient.target_low is not None,
                "app_version": patient.app_version,
                "graph_points": len(details.history) if details else None,
                "active_sensors": details.active_sensors if details else None,
                "logbook_events": len(coordinator.logbooks.get(patient_id, [])),
                "stored_values": len(history.slots(patient_id)),
                "intakes": len(pool.journal.intakes(patient_id)),
                "ratio_ranges": len(
                    pool.preferences.get(patient_id, {}).get("ratios", [])
                ),
                "health_sources": sorted(pool.health.sources(patient_id)),
                "nights": len(pool.health.nights(patient_id)),
                "efforts": len(pool.health.efforts(patient_id)),
            }
        )
    return {
        "version": VERSION,
        "client_version": coordinator.client.client_version,
        "last_update_success": coordinator.last_update_success,
        "last_error": type(coordinator.last_exception).__name__
        if coordinator.last_exception
        else None,
        "entry": async_redact_data(
            dict(entry.data), {CONF_USERNAME, CONF_PASSWORD, CONF_ALIASES}
        ),
        "patients": patients,
    }
