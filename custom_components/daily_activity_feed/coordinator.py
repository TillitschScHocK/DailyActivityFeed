"""Data coordinator and add-on API access for Daily Activity Feed."""
import logging
from datetime import timedelta
from typing import Any

import aiohttp

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .const import (
    CONF_ADDON_URL,
    CONF_SCAN_INTERVAL,
    DAYS,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
    REQUEST_TIMEOUT,
)

_LOGGER = logging.getLogger(__name__)

type DailyActivityFeedConfigEntry = ConfigEntry[DailyActivityFeedCoordinator]


def entry_settings(entry: ConfigEntry) -> dict[str, Any]:
    """Return the settings; options saved by older versions take precedence."""
    return {**entry.data, **entry.options}


class DailyActivityFeedCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Fetch today's and yesterday's events from the add-on."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        settings = entry_settings(entry)
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=timedelta(
                seconds=settings.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL)
            ),
            # Only write new states when the events actually changed
            always_update=False,
        )
        self.addon_url = settings[CONF_ADDON_URL].rstrip("/")
        self.last_changed: str | None = None

    async def async_request(
        self, method: str, path: str, payload: dict | None = None
    ) -> dict[str, Any]:
        """Call the add-on API and return the decoded response."""
        session = async_get_clientsession(self.hass)
        try:
            async with session.request(
                method,
                f"{self.addon_url}{path}",
                json=payload,
                timeout=aiohttp.ClientTimeout(total=REQUEST_TIMEOUT),
            ) as response:
                if response.status >= 400:
                    raise HomeAssistantError(
                        f"Add-on returned HTTP {response.status}: {await response.text()}"
                    )
                return await response.json()
        except TimeoutError as err:
            raise HomeAssistantError("Timeout while talking to the add-on") from err
        except (aiohttp.ClientError, ValueError) as err:
            raise HomeAssistantError(f"Error talking to the add-on: {err}") from err

    async def async_reset_pending_videos(self) -> None:
        """Clear markers of recordings that a restart or reload interrupted."""
        for day in DAYS:
            for event in self.data[day].get("events", []):
                if event.get("video_pending"):
                    try:
                        await self.async_request(
                            "PATCH",
                            f"/api/event/{event['id']}",
                            {"video_pending": False},
                        )
                    except HomeAssistantError as err:
                        _LOGGER.warning("Could not reset a pending video: %s", err)
                        return
                    event["video_pending"] = False

    async def _async_update_data(self) -> dict[str, Any]:
        try:
            data = {
                day: await self.async_request("GET", f"/api/events/{day}")
                for day in DAYS
            }
        except HomeAssistantError as err:
            raise UpdateFailed(str(err)) from err

        if data != self.data:
            self.last_changed = dt_util.now().isoformat()
        return data
