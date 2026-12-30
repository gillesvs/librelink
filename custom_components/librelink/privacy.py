"""Decide which patient details may appear in Home Assistant."""

from hashlib import sha256

from homeassistant.config_entries import ConfigEntry

from .const import CONF_ALIASES, CONF_HIDE_IDENTITY, NAME


def hides_identity(entry: ConfigEntry) -> bool:
    """Tell whether this account's patients are shown under a pseudonym."""
    return bool(entry.data.get(CONF_HIDE_IDENTITY, False))


def pseudonym(patient_id: str) -> str:
    """Return a stable neutral name for a patient without a chosen pseudonym."""
    return f"Patient {sha256(patient_id.encode()).hexdigest()[:4].upper()}"


def display_name(entry: ConfigEntry, patient_id: str, name: str) -> str:
    """Return the only patient name that entities, logs and cards may use."""
    if hides_identity(entry):
        return entry.data.get(CONF_ALIASES, {}).get(patient_id) or pseudonym(patient_id)
    return name or NAME
