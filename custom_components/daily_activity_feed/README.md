# Daily Activity Feed Integration

<img src="brand/icon.png" width="128" height="128" alt="Icon">

## Overview

Home Assistant integration that connects to the Daily Activity Feed add-on. Track events in a beautiful timeline with camera snapshots.

**Key Features:**
- 📊 Two sensors: `sensor.daily_activity_today` and `sensor.daily_activity_yesterday`
- 🎬 Native action: `daily_activity_feed.add_event` for automations
- 📷 Automatic camera snapshots
- ⚙️ Full GUI configuration
- 📋 All events stored in sensor attributes

---

## Installation

### Via HACS (Recommended)

1. **HACS** → **Integrations** → **⋮** → **Custom repositories**
2. Add repository: `https://github.com/TillitschScHocK/DailyActivityFeed` (Category: Integration)
3. Download **Daily Activity Feed**
4. Restart Home Assistant

### Setup

1. **Settings** → **Devices & Services** → **Add Integration**
2. Search for **Daily Activity Feed**
3. Configure:
   - **Add-on URL**: `http://[HA-IP]:8099`
   - **Scan Interval**: 30 seconds (10-300 range)

---

## Usage

### Add Events in Automations

Use the `daily_activity_feed.add_event` action:

```yaml
action:
  - action: daily_activity_feed.add_event
    data:
      type: "doorbell"
      title: "Doorbell"
      text: "Someone rang at {{ now().strftime('%H:%M') }}"
      camera_entity: camera.front_door
      priority: "high"
```

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `type` | ✅ | Event type (any text: `doorbell`, `door`, `security`, etc.) |
| `title` | ✅ | Short headline |
| `text` | ✅ | Event description |
| `camera_entity` | ⬜ | Camera for auto-snapshot |
| `priority` | ⬜ | `low`, `normal`, or `high` |
| `image` | ⬜ | Custom image path |
| `timestamp` | ⬜ | Custom time (HH:MM:SS) |

### Example: Door Monitor

```yaml
alias: Front Door
trigger:
  - platform: state
    entity_id: binary_sensor.front_door
    to: "on"
action:
  - action: daily_activity_feed.add_event
    data:
      type: "door"
      title: "Front Door"
      text: "Door opened at {{ now().strftime('%H:%M:%S') }}"
```

---

### Video clips and custom fields

```yaml
- action: daily_activity_feed.add_event
  data:
    type: door
    title: Front door
    text: Door opened
    camera_entity: camera.front_door
    duration: 30          # record a clip (1-120 s), the camera must support streaming
    extra:                # any additional data, stored on the entry
      location: Entrance
```

The event appears immediately with its snapshot; the clip is added when the recording is finished,
which fires `daily_activity_feed_event_updated`. Alternatively pass your own file with `video: <url>`.
Clips are stored in `/config/www/daily_activity_feed/` and deleted together with expired events.
Files in that folder are reachable without login by anyone who knows the (random) file name.

### Other actions

| Action | Data | Description |
|--------|------|-------------|
| `daily_activity_feed.remove_event` | `event_id` | Remove a single event (the id is part of each entry) |
| `daily_activity_feed.clear_events` | `day`: `today` (default), `yesterday`, `all` | Empty the feed |

`add_event` can return the stored event (`response_variable`) and fires the
`daily_activity_feed_event_added` event, which you can use as an automation trigger.

---

## 🎨 Dashboard

### Built-in card

The integration ships its own card. Add it via **Edit dashboard → Add card → Daily Activity Feed**; all common options are available in the visual editor.

```yaml
type: custom:daily-activity-feed-card
style: timeline          # timeline | cards | compact | gallery
appearance: gradient     # default | gradient | glass | flat
accent_color: purple     # theme color name or CSS color
show_search: true
relative_time: true
```

| Option | Default | Description |
|--------|---------|-------------|
| `title` | Activity Feed | Card title |
| `style` | `timeline` | `timeline`, `cards`, `compact`, `gallery` |
| `appearance` | `default` | `default`, `gradient`, `glass`, `flat` |
| `accent_color` | theme | Theme color name, CSS color or `[r, g, b]` |
| `media_size` | `medium` | `small`, `medium`, `large` |
| `video_playback` | `inline` | Play videos `inline` in the card or in a `popup` |
| `corner_radius` | `14` | Radius of media and tiles in px |
| `max_height` | – | Makes the list scrollable |
| `max_items` | – | Limit the number of events |
| `default_day` | `today` | `today` or `yesterday` |
| `min_priority` | `low` | `low` (all), `normal`, `high` |
| `only_types` | – | List of event types to show |
| `types` | – | Own name, icon and color per type |
| `show_header`, `show_counter`, `show_day_switch`, `show_filter` | `true` | Header elements |
| `show_images`, `show_videos`, `animations` | `true` | Media and animations |
| `show_search`, `show_type`, `show_extra`, `show_delete`, `relative_time` | `false` | Additional features |
| `entity`, `yesterday_entity` | the integration's sensors | Source sensors |

Own types (YAML only):
```yaml
types:
  laundry:
    name: Laundry
    icon: mdi:washing-machine
    color: cyan
```

Reload the browser once after installing or updating the integration.

### Markdown card

Display your activity feed with a Markdown card:

```yaml
type: markdown
content: |
  ## 📋 Today's Activity
  
  {% set events = state_attr('sensor.daily_activity_today', 'entries') %}
  {% if events and events|length > 0%}
    {% for event in events %}
  ---
  **{{ event.timestamp }}** - {{ event.title }}
  {{ event.text }}
      {% if event.image %}
  <img src="{{ event.image }}" style="width: 100%; max-width: 400px; border-radius: 8px; margin-top: 8px;">
      {% endif %}
    {% endfor %}
  {% else %}
  *No events today*
  {% endif %}
```

---

## Sensors

### `sensor.daily_activity_today`

**State:** Number of today's events

**Attributes:**
```yaml
entries:
  - type: doorbell
    title: Doorbell
    text: Someone rang the doorbell
    timestamp: "14:32:15"
    date: "2026-02-08"
    image: /local/snapshot.jpg
```

### `sensor.daily_activity_yesterday`

Same structure for yesterday's events.

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| Integration not found | Ensure add-on is running at configured URL |
| Sensors unavailable | Check add-on URL in integration settings |
| Action missing | Restart Home Assistant, check Developer Tools → Actions |
| Camera snapshot fails | Verify camera entity and `/config/www/` permissions |

---

## Support

[Report Issues](https://github.com/TillitschScHocK/DailyActivityFeed/issues) • [GitHub](https://github.com/TillitschScHocK/DailyActivityFeed)

---

**Part of the Daily Activity Feed ecosystem**