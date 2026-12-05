# Changelog

## 2.0.0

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
