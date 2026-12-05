"""Daily Activity Feed Integration"""
from pathlib import Path

from homeassistant.components.frontend import add_extra_js_url
from homeassistant.components.http import StaticPathConfig
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.event import async_track_time_change
from homeassistant.helpers.typing import ConfigType
from homeassistant.loader import async_get_integration

from .const import CARD_FILE, CARD_URL, DOMAIN, SNAPSHOT_URL
from .coordinator import DailyActivityFeedConfigEntry, DailyActivityFeedCoordinator
from .services import async_register_services
from .snapshots import async_cleanup_snapshots, snapshot_dir

PLATFORMS = [Platform.SENSOR]
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Register actions, the snapshot folder and the dashboard card."""
    async_register_services(hass)

    # An own static path works right away; /local only exists if the www
    # folder was already there when Home Assistant started
    directory = snapshot_dir(hass)
    await hass.async_add_executor_job(
        lambda: directory.mkdir(parents=True, exist_ok=True)
    )
    card = Path(__file__).parent / "frontend" / CARD_FILE
    await hass.http.async_register_static_paths(
        [
            StaticPathConfig(SNAPSHOT_URL, str(directory), True),
            StaticPathConfig(CARD_URL, str(card), False),
        ]
    )
    integration = await async_get_integration(hass, DOMAIN)
    add_extra_js_url(hass, f"{CARD_URL}?v={integration.version}")
    return True


async def async_setup_entry(
    hass: HomeAssistant, entry: DailyActivityFeedConfigEntry
) -> bool:
    """Set up Daily Activity Feed from a config entry."""
    coordinator = DailyActivityFeedCoordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()
    await coordinator.async_reset_pending_videos()
    entry.runtime_data = coordinator

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(async_reload_entry))

    await async_cleanup_snapshots(hass)

    async def async_daily_cleanup(now) -> None:
        await async_cleanup_snapshots(hass)
        await coordinator.async_request_refresh()

    entry.async_on_unload(
        async_track_time_change(hass, async_daily_cleanup, hour=0, minute=0, second=10)
    )
    return True


async def async_unload_entry(
    hass: HomeAssistant, entry: DailyActivityFeedConfigEntry
) -> bool:
    """Unload a config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def async_reload_entry(
    hass: HomeAssistant, entry: DailyActivityFeedConfigEntry
) -> None:
    """Reload the entry after its settings changed."""
    await hass.config_entries.async_reload(entry.entry_id)
