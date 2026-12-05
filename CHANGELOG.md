# Changelog

All notable changes to this project will be documented in this file.

## [2.0.0] - 2026-12-05

![Daily Activity Feed 2.0 card styles](https://raw.githubusercontent.com/TillitschScHocK/DailyActivityFeed/v2.0.0/docs/images/card-styles.png)

### ✨ New
- **Dashboard card** with 4 styles (timeline, cards, compact, gallery), backgrounds, accent colors, search, filter and visual editor
- **Video support:** `video` field or automatic clips via `camera_entity` + `duration`, played right in the card (#3)
- **Custom fields** via `extra`
- New actions `remove_event` and `clear_events`
- German translation

### 🐛 Fixed
- Editing the integration failed with *500 Internal Server Error* (#2)
- `priority` and `timestamp` were not saved
- Possible data loss with a damaged data file or when clearing shortly after midnight
- Missing dialog texts, duplicate setup, delayed sensor updates, unreachable snapshots, recorder size warnings

### ⚠️ Before updating
- Update **both** the add-on and the integration, then restart Home Assistant and reload the browser
- Requires Home Assistant **2025.1** or newer
- Add-on supports `amd64` and `aarch64` only
- Snapshots and clips are now stored in `/config/www/daily_activity_feed/` and deleted with expired events

---

## [1.1.0] - 2026-02-09

### 🎉 New Features

#### Native Action Integration
- **No YAML configuration needed!** The `rest_command` entry in `configuration.yaml` is no longer required
- New native action: `daily_activity_feed.add_event`
- Automatic action registration on integration setup
- Full integration with Home Assistant action browser
- Autocomplete and validation for all parameters
- **Modern syntax:** Uses `action:` instead of deprecated `service:`

#### GUI Support
- 🖥️ **Full UI integration** via `services.yaml`
- Text input for custom event types (not restricted to predefined values)
- Entity selector for camera selection
- Multi-line text fields for descriptions
- Dropdown for priority levels
- No YAML knowledge required
- Convenient configuration directly in the automation editor

#### Camera Integration
- Automatic snapshots via `camera_entity` parameter
- No manual `camera.snapshot` action needed
- Automatic filename generation with timestamp
- Storage in `/config/www/` with `/local/` URL
- Fallback on snapshot error (event is still created)

#### New Action Parameters
- `type`: Custom event type (free text input)
- `title`: Short title for the event
- `text`: Detailed description
- `image`: Optional image URL
- `camera_entity`: Automatic snapshot from camera entity
- `priority`: Event priority (`low`, `normal`, `high`)
- `timestamp`: Optional custom timestamp (HH:MM:SS)
- Full template support for all text parameters

### 🔧 Technical Improvements

- Modern async/await action handler
- Better error handling with meaningful messages
- Timeout handling for API calls (10 seconds)
- Action is only registered once (protection against double registration)
- Automatic action cleanup when removing the integration
- Optimized dependencies (`aiohttp>=3.9.0`)
- `services.yaml` for UI field definitions
- English translations throughout the integration

### 📚 Documentation

- Fully updated README in English
- Modern example automations with `action:` syntax
- GUI usage guide
- Migration guide from v1.0.x to v1.1.0
- Updated troubleshooting section
- Action parameter table with all options

### ⚡ Breaking Changes

**Migration required:**
1. Remove `rest_command.daily_activity_event` from `configuration.yaml`
2. Replace `rest_command.daily_activity_event` with `daily_activity_feed.add_event` in all automations
3. Change `service:` to `action:` (modern Home Assistant syntax)
4. Restart Home Assistant after integration update

**Old Syntax (v1.0.x):**
```yaml
action:
  - service: rest_command.daily_activity_event
    data:
      type: "doorbell"
      title: "Doorbell"
      text: "Someone rang"
      image: "/local/snapshot.jpg"
```

**New Syntax (v1.1.0):**
```yaml
action:
  - action: daily_activity_feed.add_event
    data:
      type: "doorbell"
      title: "Doorbell"
      text: "Someone rang"
      camera_entity: camera.front_door  # Automatic snapshot!
      priority: "high"
```

### 🐛 Bug Fixes

- Improved error handling for connection issues
- Better logging for debugging
- Correct cleanup logic when removing the integration
- Added missing `asyncio` import

---

## [1.0.0] - 2026-02-08

### Added

- Initial release of Daily Activity Feed add-on
- FastAPI-based REST API for event management
- Persistent storage in JSON format
- Automatic cleanup of old events (>1 day)
- Custom Home Assistant integration with two sensors:
  - `sensor.daily_activity_today`
  - `sensor.daily_activity_yesterday`
- Event types: doorbell, door, energy, security, notification, device, custom
- Support for images/snapshots
- Example automations for:
  - Doorbell with snapshot
  - Front door opened
  - High energy consumption
- Example Lovelace cards:
  - Simple Markdown card
  - Custom Button Card integration
- Full documentation
- API Endpoints:
  - `POST /api/event` - Add event
  - `GET /api/events/today` - Retrieve today's events
  - `GET /api/events/yesterday` - Retrieve yesterday's events
  - `DELETE /api/events/{day}` - Delete events
- Docker-based add-on for Home Assistant
- Configurable options:
  - Maximum events per day
  - API port
  - Scan interval

### Technical Details

- Python 3.11 Alpine-based Docker image
- FastAPI for REST API
- Uvicorn as ASGI server
- Pydantic for data validation
- JSON-based data storage
- Automatic cleanup on startup and with each event
- Support for all common architectures (aarch64, amd64, armhf, armv7, i386)

### Documentation

- Comprehensive README with installation instructions
- API documentation
- Example configurations
- Troubleshooting guide
- Architecture diagram
