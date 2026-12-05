"""Constants for Daily Activity Feed integration."""

DOMAIN = "daily_activity_feed"

# Configuration
CONF_ADDON_URL = "addon_url"
CONF_SCAN_INTERVAL = "scan_interval"

# Defaults
DEFAULT_ADDON_URL = "http://homeassistant.local:8099"
DEFAULT_SCAN_INTERVAL = 30
ADDON_SERVICE_NAME = "Daily Activity Feed API"
REQUEST_TIMEOUT = 10

# Sensor
SENSOR_TODAY = "today"
SENSOR_YESTERDAY = "yesterday"
DAYS = (SENSOR_TODAY, SENSOR_YESTERDAY)

# Services
SERVICE_ADD_EVENT = "add_event"
SERVICE_REMOVE_EVENT = "remove_event"
SERVICE_CLEAR_EVENTS = "clear_events"

# Service Attributes
ATTR_TYPE = "type"
ATTR_TITLE = "title"
ATTR_TEXT = "text"
ATTR_IMAGE = "image"
ATTR_CAMERA_ENTITY = "camera_entity"
ATTR_TIMESTAMP = "timestamp"
ATTR_PRIORITY = "priority"
ATTR_EVENT_ID = "event_id"
ATTR_DAY = "day"
ATTR_VIDEO = "video"
ATTR_DURATION = "duration"
ATTR_EXTRA = "extra"

MAX_DURATION = 120
MAX_EXTRA_BYTES = 4096
# Event fields that custom data must not overwrite
RESERVED_FIELDS = frozenset(
    {"id", "date", "type", "title", "text", "image", "video", "video_pending",
     "priority", "timestamp"}
)

PRIORITIES = ["low", "normal", "high"]

# Fired on the Home Assistant event bus after an event was stored
EVENT_ADDED = f"{DOMAIN}_event_added"
# Fired when a recorded video was attached to an event
EVENT_UPDATED = f"{DOMAIN}_event_updated"

# Camera snapshots and clips: <config>/www/daily_activity_feed/
SNAPSHOT_DIR = ("www", DOMAIN)
SNAPSHOT_URL = f"/{DOMAIN}/snapshots"

# Dashboard card
CARD_FILE = "daily-activity-feed-card.js"
CARD_URL = f"/{DOMAIN}/{CARD_FILE}"
