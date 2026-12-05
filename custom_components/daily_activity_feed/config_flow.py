"""Config flow for Daily Activity Feed integration."""
import logging
from typing import Any

import aiohttp
import voluptuous as vol

from homeassistant import config_entries
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .const import (
    ADDON_SERVICE_NAME,
    CONF_ADDON_URL,
    CONF_SCAN_INTERVAL,
    DEFAULT_ADDON_URL,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
    REQUEST_TIMEOUT,
)
from .coordinator import entry_settings

_LOGGER = logging.getLogger(__name__)


def normalize_url(url: str) -> str:
    """Accept "host:8099/" as well as "http://host:8099"."""
    url = url.strip().rstrip("/")
    return url if "://" in url else f"http://{url}"


def settings_schema(settings: dict[str, Any]) -> vol.Schema:
    return vol.Schema(
        {
            vol.Required(
                CONF_ADDON_URL,
                default=settings.get(CONF_ADDON_URL, DEFAULT_ADDON_URL),
            ): str,
            vol.Optional(
                CONF_SCAN_INTERVAL,
                default=settings.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL),
            ): vol.All(vol.Coerce(int), vol.Range(min=10, max=300)),
        }
    )


async def async_can_connect(hass: HomeAssistant, url: str) -> bool:
    """Check that the URL really is the Daily Activity Feed add-on."""
    try:
        async with async_get_clientsession(hass).get(
            f"{url}/", timeout=aiohttp.ClientTimeout(total=REQUEST_TIMEOUT)
        ) as response:
            if response.status != 200:
                return False
            body = await response.json()
    except (aiohttp.ClientError, TimeoutError, ValueError) as err:
        _LOGGER.error("Error testing connection to %s: %s", url, err)
        return False
    return isinstance(body, dict) and body.get("service") == ADDON_SERVICE_NAME


class DailyActivityFeedConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Daily Activity Feed."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.ConfigFlowResult:
        errors = {}
        if user_input is not None:
            user_input[CONF_ADDON_URL] = normalize_url(user_input[CONF_ADDON_URL])
            if await async_can_connect(self.hass, user_input[CONF_ADDON_URL]):
                return self.async_create_entry(
                    title="Daily Activity Feed", data=user_input
                )
            errors["base"] = "cannot_connect"

        return self.async_show_form(
            step_id="user",
            data_schema=settings_schema(user_input or {}),
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(
        config_entry: config_entries.ConfigEntry,
    ) -> config_entries.OptionsFlow:
        return DailyActivityFeedOptionsFlow()


class DailyActivityFeedOptionsFlow(config_entries.OptionsFlow):
    """Handle options flow for Daily Activity Feed."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.ConfigFlowResult:
        errors = {}
        if user_input is not None:
            user_input[CONF_ADDON_URL] = normalize_url(user_input[CONF_ADDON_URL])
            if await async_can_connect(self.hass, user_input[CONF_ADDON_URL]):
                self.hass.config_entries.async_update_entry(
                    self.config_entry,
                    data={**self.config_entry.data, **user_input},
                    options={},
                )
                return self.async_create_entry(data={})
            errors["base"] = "cannot_connect"

        return self.async_show_form(
            step_id="init",
            data_schema=settings_schema(
                user_input or entry_settings(self.config_entry)
            ),
            errors=errors,
        )
