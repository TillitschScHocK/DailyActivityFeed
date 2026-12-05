"""Actions of the Daily Activity Feed integration."""
import json
import logging
from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import (
    Context,
    HomeAssistant,
    ServiceCall,
    SupportsResponse,
    callback,
)
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers import config_validation as cv
from homeassistant.util import dt as dt_util

from .const import (
    ATTR_CAMERA_ENTITY,
    ATTR_DAY,
    ATTR_DURATION,
    ATTR_EVENT_ID,
    ATTR_EXTRA,
    ATTR_IMAGE,
    ATTR_PRIORITY,
    ATTR_TEXT,
    ATTR_TIMESTAMP,
    ATTR_TITLE,
    ATTR_TYPE,
    ATTR_VIDEO,
    DAYS,
    DOMAIN,
    EVENT_ADDED,
    EVENT_UPDATED,
    MAX_DURATION,
    MAX_EXTRA_BYTES,
    PRIORITIES,
    RESERVED_FIELDS,
    SERVICE_ADD_EVENT,
    SERVICE_CLEAR_EVENTS,
    SERVICE_REMOVE_EVENT,
)
from .coordinator import DailyActivityFeedCoordinator
from .snapshots import async_delete_media, async_record_clip, async_take_snapshot

_LOGGER = logging.getLogger(__name__)


def custom_fields(value: Any) -> dict:
    """Validate the free-form data stored on an event."""
    if not isinstance(value, dict):
        raise vol.Invalid("must be a mapping of field names to values")
    if reserved := sorted(RESERVED_FIELDS.intersection(value)):
        raise vol.Invalid(f"reserved field name(s): {', '.join(reserved)}")
    try:
        encoded = json.dumps(value, allow_nan=False)
    except (TypeError, ValueError) as err:
        raise vol.Invalid(f"values must be valid JSON: {err}") from err
    if len(encoded.encode()) > MAX_EXTRA_BYTES:
        raise vol.Invalid(f"larger than {MAX_EXTRA_BYTES} bytes")
    return json.loads(encoded)


ADD_EVENT_SCHEMA = vol.Schema(
    {
        vol.Required(ATTR_TYPE): cv.string,
        vol.Required(ATTR_TITLE): cv.string,
        vol.Required(ATTR_TEXT): cv.string,
        vol.Optional(ATTR_IMAGE): cv.string,
        vol.Optional(ATTR_CAMERA_ENTITY): cv.entity_id,
        vol.Optional(ATTR_VIDEO): cv.string,
        vol.Optional(ATTR_DURATION): vol.All(
            vol.Coerce(int), vol.Range(min=1, max=MAX_DURATION)
        ),
        vol.Optional(ATTR_EXTRA): custom_fields,
        vol.Optional(ATTR_TIMESTAMP): cv.string,
        vol.Optional(ATTR_PRIORITY, default="normal"): vol.In(PRIORITIES),
    }
)
REMOVE_EVENT_SCHEMA = vol.Schema(
    # Restricted to hex so the value cannot alter the request path
    {vol.Required(ATTR_EVENT_ID): vol.All(cv.string, vol.Match(r"^[0-9a-f]{32}$"))}
)
CLEAR_EVENTS_SCHEMA = vol.Schema(
    {vol.Optional(ATTR_DAY, default="today"): vol.In([*DAYS, "all"])}
)


@callback
def _coordinator(hass: HomeAssistant) -> DailyActivityFeedCoordinator:
    for entry in hass.config_entries.async_entries(DOMAIN):
        if entry.state is ConfigEntryState.LOADED:
            return entry.runtime_data
    raise ServiceValidationError(
        "Daily Activity Feed is not configured or the add-on is not reachable"
    )


async def _async_attach_clip(
    coordinator: DailyActivityFeedCoordinator,
    event_id: str,
    camera_entity: str,
    duration: int,
    context: Context,
) -> None:
    """Record a clip and add it to the already stored event."""
    hass = coordinator.hass
    video = await async_record_clip(hass, camera_entity, duration, context)
    update: dict[str, Any] = {"video_pending": False}
    if video:
        update["video"] = video
    try:
        result = await coordinator.async_request(
            "PATCH", f"/api/event/{event_id}", update
        )
    except HomeAssistantError as err:
        _LOGGER.warning("Could not attach the clip to event %s: %s", event_id, err)
        if video:
            await async_delete_media(hass, video)
        return
    if video:
        hass.bus.async_fire(EVENT_UPDATED, result["event"], context=context)
    await coordinator.async_refresh()


@callback
def async_register_services(hass: HomeAssistant) -> None:
    """Register the integration's actions."""

    async def async_add_event(call: ServiceCall) -> dict | None:
        coordinator = _coordinator(hass)
        image = call.data.get(ATTR_IMAGE)
        camera_entity = call.data.get(ATTR_CAMERA_ENTITY)
        if camera_entity and not image:
            # The event is stored even if the snapshot fails
            image = await async_take_snapshot(hass, camera_entity, call.context)

        video = call.data.get(ATTR_VIDEO)
        duration = call.data.get(ATTR_DURATION)
        if duration and not camera_entity:
            raise ServiceValidationError("'duration' requires 'camera_entity'")
        record = bool(duration) and not video

        payload = {
            **call.data.get(ATTR_EXTRA, {}),
            "type": call.data[ATTR_TYPE],
            "title": call.data[ATTR_TITLE],
            "text": call.data[ATTR_TEXT],
            "priority": call.data[ATTR_PRIORITY],
            "timestamp": call.data.get(ATTR_TIMESTAMP)
            or dt_util.now().strftime("%H:%M:%S"),
        }
        if image:
            payload["image"] = image
        if video:
            payload["video"] = video
        if record:
            payload["video_pending"] = True

        result = await coordinator.async_request("POST", "/api/event", payload)
        event = result.get("event", payload)
        hass.bus.async_fire(EVENT_ADDED, event, context=call.context)
        if record and "id" in event:
            # Recorded in the background so the event shows up immediately
            coordinator.config_entry.async_create_background_task(
                hass,
                _async_attach_clip(
                    coordinator, event["id"], camera_entity, duration, call.context
                ),
                f"{DOMAIN}_record_{event['id']}",
            )
        await coordinator.async_refresh()
        return {"event": event} if call.return_response else None

    async def async_remove_event(call: ServiceCall) -> None:
        coordinator = _coordinator(hass)
        await coordinator.async_request(
            "DELETE", f"/api/event/{call.data[ATTR_EVENT_ID]}"
        )
        await coordinator.async_refresh()

    async def async_clear_events(call: ServiceCall) -> None:
        coordinator = _coordinator(hass)
        day = call.data[ATTR_DAY]
        for target in DAYS if day == "all" else (day,):
            await coordinator.async_request("DELETE", f"/api/events/{target}")
        await coordinator.async_refresh()

    hass.services.async_register(
        DOMAIN,
        SERVICE_ADD_EVENT,
        async_add_event,
        schema=ADD_EVENT_SCHEMA,
        supports_response=SupportsResponse.OPTIONAL,
    )
    hass.services.async_register(
        DOMAIN, SERVICE_REMOVE_EVENT, async_remove_event, schema=REMOVE_EVENT_SCHEMA
    )
    hass.services.async_register(
        DOMAIN, SERVICE_CLEAR_EVENTS, async_clear_events, schema=CLEAR_EVENTS_SCHEMA
    )
