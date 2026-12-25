"""Config and reauthentication flows for LibreLink."""

from __future__ import annotations

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.const import CONF_PASSWORD, CONF_UNIT_OF_MEASUREMENT, CONF_USERNAME
from homeassistant.helpers import selector
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import (
    LibreLinkApiAccountActionError,
    LibreLinkApiAuthenticationError,
    LibreLinkApiClient,
    LibreLinkApiCommunicationError,
    LibreLinkApiError,
)
from .const import (
    BASE_URL_LIST,
    COUNTRY,
    COUNTRY_LIST,
    DOCUMENTATION_URL,
    DOMAIN,
    LOGGER,
    MG_DL,
    MMOL_L,
)


class LibreLinkFlowHandler(config_entries.ConfigFlow, domain=DOMAIN):
    """Configure a LibreLinkUp account."""

    VERSION = 1

    async def async_step_user(self, user_input: dict | None = None):
        """Validate the account and its connections before creating an entry."""
        errors = {}
        if user_input is not None:
            if error := await self._async_validate(user_input):
                errors["base"] = error
            else:
                return self.async_create_entry(
                    title=user_input[CONF_USERNAME], data=user_input
                )

        return self.async_show_form(
            step_id="user",
            data_schema=self.add_suggested_values_to_schema(
                vol.Schema(
                    {
                        vol.Required(CONF_USERNAME): selector.TextSelector(),
                        vol.Required(CONF_PASSWORD): selector.TextSelector(
                            selector.TextSelectorConfig(
                                type=selector.TextSelectorType.PASSWORD
                            )
                        ),
                        vol.Required(COUNTRY, default=COUNTRY_LIST[0]): vol.In(
                            COUNTRY_LIST
                        ),
                        vol.Required(CONF_UNIT_OF_MEASUREMENT, default=MG_DL): vol.In(
                            [MG_DL, MMOL_L]
                        ),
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
            if error := await self._async_validate(data):
                errors["base"] = error
            else:
                self.hass.config_entries.async_update_entry(entry, data=data)
                self.hass.async_create_task(
                    self.hass.config_entries.async_reload(entry.entry_id)
                )
                return self.async_abort(reason="reauth_successful")

        return self.async_show_form(
            step_id="reauth_confirm",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_PASSWORD): selector.TextSelector(
                        selector.TextSelectorConfig(
                            type=selector.TextSelectorType.PASSWORD
                        )
                    )
                }
            ),
            errors=errors,
        )

    async def _async_validate(self, data: dict) -> str | None:
        """Return a translated error key if LibreLinkUp cannot be queried."""
        client = LibreLinkApiClient(
            username=data[CONF_USERNAME],
            password=data[CONF_PASSWORD],
            base_url=BASE_URL_LIST[data[COUNTRY]],
            session=async_get_clientsession(self.hass),
        )
        try:
            await client.async_get_data()
        except LibreLinkApiAccountActionError:
            return "account_action"
        except LibreLinkApiAuthenticationError:
            return "auth"
        except LibreLinkApiCommunicationError:
            return "connection"
        except LibreLinkApiError as err:
            LOGGER.warning("LibreLinkUp validation failed: %s", err)
            return "unknown"
        return None
