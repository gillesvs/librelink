"""Config, reconfiguration, and reauthentication flows for LibreLink."""

from __future__ import annotations

from types import SimpleNamespace

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.const import CONF_PASSWORD, CONF_UNIT_OF_MEASUREMENT, CONF_USERNAME
from homeassistant.core import callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import selector
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.util import slugify

from .api import (
    LibreLinkApiAccessError,
    LibreLinkApiAccountActionError,
    LibreLinkApiAuthenticationError,
    LibreLinkApiClient,
    LibreLinkApiCommunicationError,
    LibreLinkApiError,
    LibreLinkRegionError,
)
from .const import (
    BASE_URL_LIST,
    CONF_ALIASES,
    CONF_HIDE_IDENTITY,
    CONF_MAX_READING_AGE,
    CONF_RENAME_ENTITIES,
    COUNTRY,
    COUNTRY_LIST,
    DEFAULT_MAX_READING_AGE,
    DOCUMENTATION_URL,
    DOMAIN,
    LOGGER,
    MAX_READING_AGE,
    MG_DL,
    MIN_READING_AGE,
    MMOL_L,
)
from .health import SOURCES, detect_sources
from .privacy import display_name

_PASSWORD_SCHEMA = selector.TextSelector(
    selector.TextSelectorConfig(type=selector.TextSelectorType.PASSWORD)
)
_SETTINGS = {
    vol.Required(COUNTRY, default="Global"): selector.SelectSelector(
        selector.SelectSelectorConfig(options=COUNTRY_LIST, sort=False)
    ),
    vol.Required(CONF_UNIT_OF_MEASUREMENT, default=MG_DL): selector.SelectSelector(
        selector.SelectSelectorConfig(options=[MG_DL, MMOL_L])
    ),
    vol.Required(CONF_MAX_READING_AGE, default=DEFAULT_MAX_READING_AGE): vol.All(
        vol.Coerce(int), vol.Range(min=MIN_READING_AGE, max=MAX_READING_AGE)
    ),
    vol.Required(CONF_HIDE_IDENTITY, default=False): selector.BooleanSelector(),
}


class LibreLinkFlowHandler(config_entries.ConfigFlow, domain=DOMAIN):
    """Configure a LibreLinkUp account."""

    VERSION = 1

    @staticmethod
    @callback
    def async_get_options_flow(config_entry) -> LibreLinkOptionsFlow:
        """Connect the health data of each patient's phone."""
        return LibreLinkOptionsFlow()

    def __init__(self) -> None:
        """Prepare the optional pseudonym step."""
        self._data: dict = {}
        self._patients: dict[str, str] = {}
        self._aliases: dict[str, str] = {}
        self._chosen: dict[str, str] = {}
        self._account_id: str | None = None
        self._rename = False

    async def async_step_user(self, user_input: dict | None = None):
        """Validate the account before creating an entry."""
        errors = {}
        if user_input is not None:
            user_input = {
                **user_input,
                CONF_USERNAME: user_input[CONF_USERNAME].strip(),
            }
            account_id, error = await self._async_validate(user_input)
            if error:
                errors["base"] = error
            else:
                await self.async_set_unique_id(account_id)
                self._abort_if_unique_id_configured()
                if self._async_duplicate(account_id, user_input[CONF_USERNAME]):
                    return self.async_abort(reason="already_configured")
                self._data = user_input
                if user_input[CONF_HIDE_IDENTITY] and self._patients:
                    return await self.async_step_alias()
                return self.async_create_entry(title="LibreLinkUp", data=user_input)

        return self.async_show_form(
            step_id="user",
            data_schema=self.add_suggested_values_to_schema(
                vol.Schema(
                    {
                        vol.Required(CONF_USERNAME): selector.TextSelector(),
                        vol.Required(CONF_PASSWORD): _PASSWORD_SCHEMA,
                        **_SETTINGS,
                    }
                ),
                {
                    key: value
                    for key, value in (user_input or {}).items()
                    if key != CONF_PASSWORD
                },
            ),
            description_placeholders={"documentation_url": DOCUMENTATION_URL},
            errors=errors,
        )

    async def async_step_reconfigure(self, user_input: dict | None = None):
        """Change region, units, and freshness without removing the config entry."""
        entry = self._get_reconfigure_entry()
        errors = {}
        if user_input is not None:
            self._rename = user_input.pop(CONF_RENAME_ENTITIES, False)
            data = {**entry.data, **user_input}
            account_id = entry.unique_id
            if entry.state is config_entries.ConfigEntryState.LOADED:
                self._patients = {
                    patient_id: patient.name
                    for patient_id, patient in (entry.runtime_data.data or {}).items()
                }
            if data.get(COUNTRY) != entry.data.get(COUNTRY) or account_id is None:
                account_id, error = await self._async_validate(data)
                if error:
                    errors["base"] = error
                elif self._async_account_changed(entry, account_id):
                    errors["base"] = "wrong_account"
            if not errors:
                if data[CONF_UNIT_OF_MEASUREMENT] != entry.data.get(
                    CONF_UNIT_OF_MEASUREMENT, MG_DL
                ):
                    registry = er.async_get(self.hass)
                    for entity in er.async_entries_for_config_entry(
                        registry, entry.entry_id
                    ):
                        if entity.domain == "sensor" and entity.unique_id.endswith(
                            "_value"
                        ):
                            registry.async_update_entity_options(
                                entity.entity_id,
                                "sensor",
                                {
                                    **entity.options.get("sensor", {}),
                                    CONF_UNIT_OF_MEASUREMENT: data[
                                        CONF_UNIT_OF_MEASUREMENT
                                    ],
                                },
                            )
                self._data = data
                self._account_id = account_id
                self._aliases = dict(entry.data.get(CONF_ALIASES, {}))
                if data.get(CONF_HIDE_IDENTITY) and self._patients:
                    return await self.async_step_alias()
                return self._async_finish_reconfigure()
        return self.async_show_form(
            step_id="reconfigure",
            data_schema=self.add_suggested_values_to_schema(
                vol.Schema(
                    {
                        **_SETTINGS,
                        vol.Required(
                            CONF_RENAME_ENTITIES, default=False
                        ): selector.BooleanSelector(),
                    }
                ),
                {
                    key: value
                    for key, value in (user_input or entry.data).items()
                    if key != CONF_PASSWORD
                },
            ),
            errors=errors,
        )

    async def async_step_alias(self, user_input: dict | None = None):
        """Choose one pseudonym per patient before any entity is created."""
        chosen = self._chosen
        pending = [key for key in self._patients if key not in chosen]
        errors = {}
        if user_input is not None:
            alias = user_input["alias"].strip()
            if not alias:
                errors["alias"] = "alias_empty"
            elif alias.casefold() in (value.casefold() for value in chosen.values()):
                errors["alias"] = "alias_used"
            else:
                chosen[pending.pop(0)] = alias
        if not pending:
            # Keep the pseudonyms of patients who are temporarily not shared.
            self._data = {**self._data, CONF_ALIASES: {**self._aliases, **chosen}}
            if self.source == config_entries.SOURCE_RECONFIGURE:
                return self._async_finish_reconfigure()
            return self.async_create_entry(title="LibreLinkUp", data=self._data)
        number = len(chosen) + 1
        return self.async_show_form(
            step_id="alias",
            data_schema=self.add_suggested_values_to_schema(
                vol.Schema({vol.Required("alias"): selector.TextSelector()}),
                user_input
                if errors
                else {"alias": self._aliases.get(pending[0], f"Patient {number}")},
            ),
            description_placeholders={
                "patient": self._patients[pending[0]] or "LibreLink",
                "number": str(number),
                "total": str(len(self._patients)),
            },
            errors=errors,
        )

    def _async_finish_reconfigure(self):
        """Save the settings and reload the account."""
        entry = self._get_reconfigure_entry()
        if self._rename:
            self._async_rename_entities(entry)
        return self.async_update_reload_and_abort(
            entry, data=self._data, unique_id=self._account_id
        )

    def _async_rename_entities(self, entry) -> None:
        """Replace the previous patient name at the start of entity IDs."""
        registry = er.async_get(self.hass)
        updated = SimpleNamespace(data=self._data)
        for entity in er.async_entries_for_config_entry(registry, entry.entry_id):
            for patient_id, name in self._patients.items():
                if not entity.unique_id.startswith(f"{patient_id}_"):
                    continue
                wanted = slugify(display_name(updated, patient_id, name))
                object_id = entity.entity_id.partition(".")[2]
                for previous in {display_name(entry, patient_id, name), name}:
                    old = slugify(previous) if previous else ""
                    if old and old != wanted and f"{object_id}_".startswith(f"{old}_"):
                        registry.async_update_entity(
                            entity.entity_id,
                            new_entity_id=registry.async_get_available_entity_id(
                                entity.domain, wanted + object_id.removeprefix(old)
                            ),
                        )
                        break
                break

    async def async_step_reauth(self, entry_data: dict):
        """Start reauthentication after a rejected login."""
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(self, user_input: dict | None = None):
        """Validate a replacement password and reload the existing entry."""
        entry = self.hass.config_entries.async_get_entry(self.context["entry_id"])
        if entry is None:
            return self.async_abort(reason="reauth_entry_missing")

        errors = {}
        if user_input is not None:
            data = {**entry.data, CONF_PASSWORD: user_input[CONF_PASSWORD]}
            account_id, error = await self._async_validate(data)
            if error:
                errors["base"] = error
            elif self._async_account_changed(entry, account_id):
                errors["base"] = "wrong_account"
            else:
                return self.async_update_reload_and_abort(
                    entry, data=data, unique_id=account_id, reason="reauth_successful"
                )

        return self.async_show_form(
            step_id="reauth_confirm",
            data_schema=vol.Schema({vol.Required(CONF_PASSWORD): _PASSWORD_SCHEMA}),
            errors=errors,
        )

    def _async_duplicate(self, account_id, username, entry_id=None) -> bool:
        """Find the account, including legacy entries without a stable ID."""
        return any(
            other.entry_id != entry_id
            and (
                other.unique_id == account_id
                or (
                    other.unique_id is None
                    and other.data[CONF_USERNAME].strip().casefold()
                    == username.strip().casefold()
                )
            )
            for other in self.hass.config_entries.async_entries(DOMAIN)
        )

    def _async_account_changed(self, entry, account_id) -> bool:
        return (
            entry.unique_id is not None and entry.unique_id != account_id
        ) or self._async_duplicate(
            account_id, entry.data[CONF_USERNAME], entry.entry_id
        )

    async def _async_validate(self, data: dict) -> tuple[str | None, str | None]:
        """Get the account ID and validate access to its connections."""
        client = LibreLinkApiClient(
            username=data[CONF_USERNAME],
            password=data[CONF_PASSWORD],
            base_url=BASE_URL_LIST[data.get(COUNTRY, "Global")],
            session=async_get_clientsession(self.hass),
        )
        try:
            patients = await client.async_get_data()
        except LibreLinkApiAccountActionError:
            return None, "account_action"
        except LibreLinkApiAuthenticationError:
            return None, "auth"
        except LibreLinkApiAccessError:
            return None, "access"
        except LibreLinkRegionError:
            return None, "region"
        except LibreLinkApiCommunicationError:
            return None, "connection"
        except LibreLinkApiError as err:
            LOGGER.debug("LibreLinkUp validation failed: %s", err)
            return None, "unknown"
        self._patients = {key: patient.name for key, patient in patients.items()}
        return client.account_id, None


class LibreLinkOptionsFlow(config_entries.OptionsFlow):
    """Choose where a patient's health data comes from."""

    def __init__(self) -> None:
        """Remember the answers of the first step."""
        self._patient_id = ""
        self._found: dict[str, str] = {}

    def _patients(self) -> dict[str, str]:
        entry = self.config_entry
        if entry.state is not config_entries.ConfigEntryState.LOADED:
            return {}
        return {
            patient_id: display_name(entry, patient_id, patient.name)
            for patient_id, patient in (entry.runtime_data.data or {}).items()
        }

    async def async_step_init(self, user_input: dict | None = None):
        """Choose the patient, and the phone to search."""
        patients = self._patients()
        if not patients:
            return self.async_abort(reason="no_patients")
        errors = {}
        if user_input is not None:
            self._patient_id = user_input.get("patient", next(iter(patients)))
            device_id = user_input.get("phone")
            self._found = detect_sources(self.hass, device_id) if device_id else {}
            if device_id and not self._found:
                errors["phone"] = "no_health_sensors"
            else:
                return await self.async_step_health()
        fields: dict = {}
        if len(patients) > 1:
            fields[vol.Required("patient", default=next(iter(patients)))] = (
                selector.SelectSelector(
                    selector.SelectSelectorConfig(
                        options=[
                            selector.SelectOptionDict(value=key, label=name)
                            for key, name in patients.items()
                        ]
                    )
                )
            )
        fields[vol.Optional("phone")] = selector.DeviceSelector(
            selector.DeviceSelectorConfig(filter={"integration": "mobile_app"})
        )
        return self.async_show_form(
            step_id="init",
            data_schema=self.add_suggested_values_to_schema(
                vol.Schema(fields), user_input
            ),
            description_placeholders={"documentation_url": DOCUMENTATION_URL},
            errors=errors,
        )

    async def async_step_health(self, user_input: dict | None = None):
        """Confirm one sensor per kind of data."""
        health = self.hass.data[DOMAIN].health
        if user_input is not None:
            await health.async_configure(
                self._patient_id,
                {key: value for key, value in user_input.items() if value},
            )
            return self.async_create_entry(data=dict(self.config_entry.options))
        return self.async_show_form(
            step_id="health",
            data_schema=self.add_suggested_values_to_schema(
                vol.Schema(
                    {
                        vol.Optional(metric): selector.EntitySelector(
                            selector.EntitySelectorConfig(filter={"domain": "sensor"})
                        )
                        for metric in SOURCES
                    }
                ),
                {**health.sources(self._patient_id), **self._found},
            ),
            description_placeholders={"patient": self._patients()[self._patient_id]},
        )
