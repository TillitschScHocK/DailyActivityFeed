"""Camera snapshots and video clips."""
import logging
import uuid
from datetime import datetime, timedelta
from pathlib import Path

from homeassistant.core import Context, HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.util import dt as dt_util

from .const import SNAPSHOT_DIR, SNAPSHOT_URL

_LOGGER = logging.getLogger(__name__)


def snapshot_dir(hass: HomeAssistant) -> Path:
    return Path(hass.config.path(*SNAPSHOT_DIR))


async def async_take_snapshot(
    hass: HomeAssistant, camera_entity: str, context: Context
) -> str | None:
    """Take a snapshot and return its URL, or None if that was not possible."""
    filename = f"daf_{dt_util.now():%Y%m%d_%H%M%S}_{uuid.uuid4().hex}.jpg"
    path = snapshot_dir(hass) / filename
    try:
        await hass.services.async_call(
            "camera",
            "snapshot",
            {"entity_id": camera_entity, "filename": str(path)},
            blocking=True,
            context=context,
        )
    except (HomeAssistantError, OSError) as err:
        _LOGGER.error("Failed to create camera snapshot: %s", err)
        return None

    # camera.snapshot only logs some failures, so check for the file
    if not await hass.async_add_executor_job(path.is_file):
        _LOGGER.error("Camera %s did not produce a snapshot", camera_entity)
        return None
    return f"{SNAPSHOT_URL}/{filename}"


async def async_record_clip(
    hass: HomeAssistant, camera_entity: str, duration: int, context: Context
) -> str | None:
    """Record a clip and return its URL, or None if that was not possible."""
    filename = f"daf_{dt_util.now():%Y%m%d_%H%M%S}_{uuid.uuid4().hex}.mp4"
    path = snapshot_dir(hass) / filename
    try:
        # Returns once the recording is finished
        await hass.services.async_call(
            "camera",
            "record",
            {"entity_id": camera_entity, "filename": str(path), "duration": duration},
            blocking=True,
            context=context,
        )
    except (HomeAssistantError, OSError) as err:
        _LOGGER.error("Failed to record a clip: %s", err)
        return None

    if not await hass.async_add_executor_job(path.is_file):
        _LOGGER.error("Camera %s did not produce a clip", camera_entity)
        return None
    return f"{SNAPSHOT_URL}/{filename}"


async def async_delete_media(hass: HomeAssistant, url: str) -> None:
    """Delete a file this integration created."""
    path = snapshot_dir(hass) / url.rsplit("/", 1)[-1]
    await hass.async_add_executor_job(lambda: path.unlink(missing_ok=True))


def _delete_older_than(directory: Path, limit: float) -> int:
    removed = 0
    for file in [*directory.glob("daf_*.jpg"), *directory.glob("daf_*.mp4")]:
        try:
            if file.stat().st_mtime < limit:
                file.unlink()
                removed += 1
        except OSError as err:
            _LOGGER.warning("Could not delete %s: %s", file.name, err)
    return removed


async def async_cleanup_snapshots(
    hass: HomeAssistant, now: datetime | None = None
) -> None:
    """Delete media of events that have left the feed (older than yesterday)."""
    yesterday = (now or dt_util.now()).date() - timedelta(days=1)
    limit = dt_util.start_of_local_day(yesterday).timestamp()
    removed = await hass.async_add_executor_job(
        _delete_older_than, snapshot_dir(hass), limit
    )
    if removed:
        _LOGGER.debug("Removed %s old media file(s)", removed)
