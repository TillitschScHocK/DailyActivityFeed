<div align="center">

# Daily Activity Feed

**Turn Home Assistant into a timeline - track events with camera snapshots**

[![HACS](https://img.shields.io/badge/HACS-Custom-orange?style=for-the-badge&logo=homeassistant)](https://github.com/hacs/integration)
[![License](https://img.shields.io/github/license/TillitschScHocK/DailyActivityFeed?style=for-the-badge)](LICENSE)
[![Donate](https://img.shields.io/badge/Donate-PayPal-blue?style=for-the-badge&logo=paypal)](https://paypal.me/Schock07)

[Installation](#-installation) • [Usage](#-usage) • [Dashboard](#-dashboard) • [Support](#-support)

</div>

---

![Card styles](docs/images/card-styles.png)

## 🎯 What is this?

Store and display Home Assistant events in a persistent timeline. Track doorbell rings, door openings, energy alerts, or anything else with optional camera snapshots.

**Key Features:**
- 📦 Events survive restarts
- 📸 Automatic camera snapshots
- 🎨 Beautiful dashboard cards
- ⚙️ Full GUI configuration
- 🧹 Keeps today and yesterday, old camera snapshots are deleted
- 🗂️ Built-in dashboard card with type filter and priorities

---

## 🚀 Installation

### 1. Install Add-on

1. **Settings** → **Add-ons** → **Add-on Store** → **⋮** → **Repositories**
2. Add: `https://github.com/TillitschScHocK/DailyActivityFeed`
3. Install and start **Daily Activity Feed**

### 2. Install Integration

1. **HACS** → **Integrations** → **⋮** → **Custom repositories**
2. Add repository: `https://github.com/TillitschScHocK/DailyActivityFeed` (Category: Integration)
3. Download **Daily Activity Feed**
4. Restart Home Assistant
5. **Settings** → **Devices & Services** → **Add Integration** → Search "Daily Activity Feed"

Done! No YAML needed.

---

## 💻 Usage

### Add Events in Automations

Use the `daily_activity_feed.add_event` action in your automations:

**Required fields:**
- **Type**: Any text (e.g., `doorbell`, `security`, `package`)
- **Title**: Short headline
- **Text**: Event description

**Optional fields:**
- **Camera Entity**: Auto-capture snapshot
- **Priority**: `low`, `normal`, or `high`
- **Image URL**: Custom image path
- **Timestamp**: Custom time (HH:MM:SS)

### Example: Doorbell with Camera

```yaml
alias: Doorbell Alert
trigger:
  - platform: state
    entity_id: binary_sensor.doorbell
    to: "on"
action:
  - action: daily_activity_feed.add_event
    data:
      type: "doorbell"
      title: "Doorbell"
      text: "Someone rang at {{ now().strftime('%H:%M') }}"
      camera_entity: camera.front_door
      priority: "high"
```

### Example: Door Monitoring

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
      title: "Front Door Opened"
      text: "Door opened at {{ now().strftime('%H:%M:%S') }}"
      priority: "normal"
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

Alternatively, add this Markdown card to display your activity feed:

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

**Available sensors:**
- `sensor.daily_activity_today` (today's event count)
- `sensor.daily_activity_yesterday` (yesterday's event count)

All events are stored in the `entries` attribute.

---

## 🔧 Configuration

### Add-on Settings

```json
{
  "port": 8099,
  "max_events_per_day": 100
}
```

### Integration Settings

Configure after adding the integration:
- **Add-on URL**: `http://[HA-IP]:8099` (requires Home Assistant 2025.1 or newer)
- **Scan interval**: 30 seconds (adjustable 10-300s)

---

## 🐛 Troubleshooting

| Problem | Solution |
|---------|----------|
| Add-on won't start | Check logs, ensure port 8099 is available |
| Integration not found | Verify add-on is running at `http://[HA-IP]:8099` |
| Action missing | Check Developer Tools → Actions |
| Camera snapshot fails | Verify camera entity and `/config/www/` permissions |

---

## ❤️ Support

Like this project? 

[![Donate](https://img.shields.io/badge/Donate-PayPal-blue?style=for-the-badge&logo=paypal)](https://paypal.me/Schock07)

---

## 📜 License

MIT License - see [LICENSE](LICENSE)

---

<div align="center">

**Made with ❤️ for Home Assistant**

[Report Bug](https://github.com/TillitschScHocK/DailyActivityFeed/issues) • [Request Feature](https://github.com/TillitschScHocK/DailyActivityFeed/issues)

</div>