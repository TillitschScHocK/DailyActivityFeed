/**
 * Daily Activity Feed - dashboard card
 *
 * All event data is written with textContent / DOM properties, never as HTML.
 */
const TAG = "daily-activity-feed-card";

const TEXTS = {
  en: {
    title: "Activity Feed", today: "Today", yesterday: "Yesterday", all: "All",
    empty: "No events", missing: "Entity not found", remove: "Remove event",
    search: "Search…", recording: "Recording video…", play: "Play video",
    close: "Close", high: "Important", events: "events", event: "event",
    types: {},
  },
  de: {
    title: "Aktivitäten", today: "Heute", yesterday: "Gestern", all: "Alle",
    empty: "Keine Ereignisse", missing: "Entität nicht gefunden",
    remove: "Ereignis entfernen", search: "Suchen…",
    recording: "Video wird aufgenommen…", play: "Video abspielen",
    close: "Schließen", high: "Wichtig", events: "Ereignisse", event: "Ereignis",
    types: {
      doorbell: "Klingel", door: "Tür", window: "Fenster", energy: "Energie",
      security: "Sicherheit", notification: "Hinweis", device: "Gerät",
      motion: "Bewegung", package: "Paket", camera: "Kamera",
    },
  },
};

const TYPES = {
  doorbell: ["mdi:doorbell", "#f59e0b"],
  door: ["mdi:door", "#3b82f6"],
  window: ["mdi:window-open-variant", "#06b6d4"],
  energy: ["mdi:lightning-bolt", "#eab308"],
  security: ["mdi:shield-alert", "#ef4444"],
  notification: ["mdi:bell", "#6366f1"],
  device: ["mdi:devices", "#64748b"],
  motion: ["mdi:motion-sensor", "#a855f7"],
  package: ["mdi:package-variant-closed", "#b45309"],
  camera: ["mdi:cctv", "#14b8a6"],
};

const STANDARD_FIELDS = new Set([
  "id", "date", "type", "title", "text", "image", "video", "video_pending",
  "priority", "timestamp",
]);

const STYLES = ["timeline", "cards", "compact", "gallery"];
const APPEARANCES = ["default", "gradient", "glass", "flat"];
const SIZES = ["small", "medium", "large"];
const RANK = { low: 0, normal: 1, high: 2 };

const DEFAULTS = {
  entity: "sensor.daily_activity_today",
  yesterday_entity: "sensor.daily_activity_yesterday",
  style: "timeline",
  appearance: "default",
  media_size: "medium",
  video_playback: "inline",
  default_day: "today",
  min_priority: "low",
  show_header: true,
  show_counter: true,
  show_day_switch: true,
  show_filter: true,
  show_search: false,
  show_images: true,
  show_videos: true,
  show_type: false,
  show_extra: false,
  show_delete: false,
  relative_time: false,
  animations: true,
};

const CSS = `
  :host { display: block; }
  ha-card { --daf-accent: var(--primary-color); --daf-radius: 14px;
    --daf-media: 220px; --daf-soft: color-mix(in srgb, var(--primary-text-color) 5%, transparent);
    overflow: hidden; padding-bottom: 6px; }
  ha-card.size-small { --daf-media: 130px; }
  ha-card.size-large { --daf-media: 360px; }
  ha-card.look-gradient { background:
    linear-gradient(160deg, color-mix(in srgb, var(--daf-accent) 22%, transparent), transparent 55%),
    var(--ha-card-background, var(--card-background-color)); }
  ha-card.look-glass { background: color-mix(in srgb, var(--card-background-color) 55%, transparent);
    backdrop-filter: blur(18px) saturate(150%); -webkit-backdrop-filter: blur(18px) saturate(150%);
    border: 1px solid color-mix(in srgb, var(--primary-text-color) 12%, transparent); }
  ha-card.look-flat { background: none; border: none; box-shadow: none; }
  [hidden] { display: none !important; }

  .header { display: flex; align-items: center; justify-content: space-between;
    flex-wrap: wrap; gap: 10px; padding: 16px 16px 6px; }
  .heading { display: flex; align-items: center; gap: 10px; min-width: 0; }
  .title { font-size: 1.25rem; font-weight: 600; letter-spacing: -0.01em; }
  .counter { font-size: 0.75rem; font-weight: 600; padding: 2px 9px; border-radius: 99px;
    color: var(--daf-accent); background: color-mix(in srgb, var(--daf-accent) 16%, transparent); }
  .days { display: flex; padding: 3px; gap: 2px; border-radius: 99px; background: var(--daf-soft); }
  button { font: inherit; cursor: pointer; color: inherit; background: none; border: none; }
  button:focus-visible, .media:focus-visible { outline: 2px solid var(--daf-accent); outline-offset: 2px; }
  .days button { padding: 5px 14px; border-radius: 99px; font-size: 0.85rem; }
  .days button.active { background: var(--daf-accent); color: var(--text-primary-color); font-weight: 600; }
  .search { display: block; box-sizing: border-box; width: calc(100% - 32px); margin: 8px 16px 0;
    padding: 9px 14px; border-radius: 99px; border: 1px solid transparent; font: inherit;
    color: var(--primary-text-color); background: var(--daf-soft); }
  .search:focus { outline: none; border-color: var(--daf-accent); }
  .chips { display: flex; gap: 6px; padding: 10px 16px 2px; overflow-x: auto; scrollbar-width: none; }
  .chip { display: inline-flex; align-items: center; gap: 6px; white-space: nowrap;
    padding: 5px 12px; border-radius: 99px; font-size: 0.82rem; background: var(--daf-soft);
    --mdc-icon-size: 16px; }
  .chip.active { background: color-mix(in srgb, var(--c, var(--daf-accent)) 24%, transparent);
    box-shadow: inset 0 0 0 1px var(--c, var(--daf-accent)); }
  .chip ha-icon { color: var(--c, var(--daf-accent)); }

  .list { padding: 10px 16px; }
  .list.scroll { overflow-y: auto; scrollbar-width: thin; }
  .empty { display: flex; flex-direction: column; align-items: center; gap: 8px;
    padding: 28px 16px; color: var(--secondary-text-color); --mdc-icon-size: 36px; }

  .event { position: relative; display: flex; gap: 12px; }
  .event.low { opacity: 0.68; }
  .event.new { animation: enter 0.35s ease-out both; }
  @keyframes enter { from { opacity: 0; transform: translateY(-8px); } }
  .bubble { flex: none; display: grid; place-items: center; width: 38px; height: 38px;
    border-radius: 50%; color: var(--c); --mdc-icon-size: 20px;
    background: color-mix(in srgb, var(--c) 18%, transparent); }
  .event.high .bubble { box-shadow: 0 0 0 2px var(--error-color); }
  .body { flex: 1; min-width: 0; overflow-wrap: anywhere; }
  .line { display: flex; align-items: baseline; justify-content: space-between; gap: 8px; }
  .name { font-weight: 600; }
  .time { flex: none; font-size: 0.78rem; color: var(--secondary-text-color); }
  .text { margin-top: 2px; font-size: 0.9rem; line-height: 1.4; white-space: pre-wrap;
    color: var(--secondary-text-color); }
  .tags { display: flex; flex-wrap: wrap; gap: 5px; margin-top: 6px; }
  .tag { font-size: 0.72rem; padding: 2px 8px; border-radius: 6px; background: var(--daf-soft); }
  .tag.alert { color: var(--error-color); font-weight: 600;
    background: color-mix(in srgb, var(--error-color) 16%, transparent); }
  .tag.type { color: var(--c); background: color-mix(in srgb, var(--c) 15%, transparent); }
  .remove { flex: none; align-self: flex-start; padding: 2px; line-height: 0; opacity: 0.5;
    border-radius: 50%; --mdc-icon-size: 18px; }
  .remove:hover { opacity: 1; color: var(--error-color); }

  .media { position: relative; display: block; width: fit-content; max-width: 100%; padding: 0;
    margin-top: 9px; border-radius: var(--daf-radius); overflow: hidden; line-height: 0; background: #000; }
  .media img, .media video { display: block; max-width: 100%; max-height: var(--daf-media);
    transition: transform 0.25s ease; }
  .media video { pointer-events: none; min-width: 160px; }
  .media:hover img, .media:hover video { transform: scale(1.03); }
  .play { position: absolute; inset: 0; display: grid; place-items: center; --mdc-icon-size: 28px; }
  .play ha-icon { display: grid; place-items: center; width: 48px; height: 48px; border-radius: 50%;
    color: #fff; background: rgba(0, 0, 0, 0.55); backdrop-filter: blur(4px); }
  .pending { display: flex; align-items: center; gap: 8px; margin-top: 8px; font-size: 0.8rem;
    color: var(--secondary-text-color); }
  .dot { width: 9px; height: 9px; border-radius: 50%; background: var(--error-color);
    animation: pulse 1.2s ease-in-out infinite; }
  @keyframes pulse { 50% { opacity: 0.25; } }

  /* timeline */
  .style-timeline .event { padding-bottom: 18px; }
  .style-timeline .event:last-child { padding-bottom: 2px; }
  .style-timeline .event:not(:last-child)::before { content: ""; position: absolute;
    left: 18px; top: 44px; bottom: 6px; width: 2px; border-radius: 2px; background: var(--divider-color); }

  /* cards */
  .style-cards .list { display: flex; flex-direction: column; gap: 10px; }
  .style-cards .event { flex: none; padding: 12px; border-radius: var(--daf-radius);
    background: linear-gradient(100deg, color-mix(in srgb, var(--c) 14%, transparent), var(--daf-soft) 60%);
    border: 1px solid color-mix(in srgb, var(--c) 22%, transparent); }
  .style-cards .event.high { border-color: var(--error-color); }

  /* compact */
  .style-compact .event { align-items: center; gap: 10px; padding: 7px 0; }
  .style-compact .event + .event { border-top: 1px solid var(--divider-color); }
  .style-compact .bubble { width: 28px; height: 28px; --mdc-icon-size: 16px; }
  .style-compact .remove { align-self: center; }
  .style-compact .text { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; margin: 0; }
  .style-compact .tags { display: none; }
  .style-compact .media { flex: none; margin: 0; border-radius: 8px; }
  .style-compact .media img, .style-compact .media video { width: 56px; min-width: 0; height: 40px; object-fit: cover; }
  .style-compact .play { --mdc-icon-size: 14px; }
  .style-compact .play ha-icon { width: 22px; height: 22px; }
  .style-compact .pending span:last-child { display: none; }
  .style-compact .pending { margin: 0; }

  /* gallery */
  .style-gallery .list { display: grid; gap: 10px;
    grid-template-columns: repeat(auto-fill, minmax(min(100%, calc(var(--daf-media) * 0.85)), 1fr)); }
  .style-gallery .event { flex-direction: column; gap: 0; border-radius: var(--daf-radius);
    overflow: hidden; background: var(--daf-soft); }
  .style-gallery .event.high { box-shadow: 0 0 0 2px var(--error-color); }
  .style-gallery .cover { position: relative; aspect-ratio: 16 / 10; display: grid; place-items: center;
    background: linear-gradient(140deg, color-mix(in srgb, var(--c) 40%, transparent), color-mix(in srgb, var(--c) 10%, transparent)); }
  .style-gallery .cover > .bubble { width: 56px; height: 56px; --mdc-icon-size: 30px; box-shadow: none; }
  .style-gallery .cover .media { position: absolute; inset: 0; width: 100%; height: 100%; margin: 0; border-radius: 0; }
  .style-gallery .cover .media img, .style-gallery .cover .media video { width: 100%; height: 100%;
    max-height: none; min-width: 0; object-fit: cover; }
  .style-gallery .body { flex: none; padding: 9px 11px 11px; }
  .style-gallery .line { flex-direction: column; gap: 0; }
  .style-gallery .text { display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
  .style-gallery .remove { position: absolute; top: 6px; right: 6px; z-index: 1; padding: 4px;
    opacity: 0.85; color: #fff; background: rgba(0, 0, 0, 0.5); }

  /* inline player */
  .media.player { width: 100%; }
  .media.player video { width: 100%; pointer-events: auto; transform: none; }
  .style-compact .event.playing { flex-wrap: wrap; }
  .style-compact .event.playing .media.player { order: 1; flex-basis: 100%; }
  .style-compact .event.playing .media.player video { width: 100%; height: auto; max-height: var(--daf-media); object-fit: contain; }
  .style-gallery .list { grid-auto-flow: dense; }
  .style-gallery .event.playing { grid-column: 1 / -1; }
  .style-gallery .event.playing .cover { aspect-ratio: 16 / 9; }
  .style-gallery .cover .media.player video { object-fit: contain; }

  dialog { box-sizing: border-box; max-width: min(960px, 94vw); max-height: 92vh; padding: 0; border: none;
    border-radius: 16px; overflow: hidden; color: var(--primary-text-color);
    background: var(--card-background-color, #111); box-shadow: 0 20px 60px rgba(0, 0, 0, 0.5); }
  dialog::backdrop { background: rgba(0, 0, 0, 0.75); backdrop-filter: blur(4px); }
  dialog img, dialog video { display: block; max-width: 100%; max-height: 75vh; margin: 0 auto; background: #000; }
  .caption { display: flex; align-items: center; justify-content: space-between; gap: 16px; padding: 12px 16px; }
  .caption button { line-height: 0; }

  @media (prefers-reduced-motion: reduce) { * { animation: none !important; transition: none !important; } }
`;

const el = (tag, className, text) => {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined && text !== null) node.textContent = text;
  return node;
};

const icon = (name) => {
  const node = el("ha-icon");
  node.setAttribute("icon", name);
  return node;
};

const safeUrl = (url) => typeof url === "string" && /^(https?:\/\/|\/(?!\/))/i.test(url);

const pick = (value, allowed, fallback) => (allowed.includes(value) ? value : fallback);

/** Accepts theme color names ("red"), CSS colors and [r, g, b]. */
const cssColor = (color) => {
  if (Array.isArray(color)) return `rgb(${color.join(",")})`;
  if (/^[a-z-]+$/i.test(color)) return `var(--${color}-color, ${color})`;
  return color;
};

const language = (hass) => (hass?.language || "en").split("-")[0];

const editorForm = (de) => {
    const labels = {
      title: ["Title", "Titel"], style: ["Style", "Stil"],
      appearance: ["Background", "Hintergrund"], accent_color: ["Accent color", "Akzentfarbe"],
      media_size: ["Media size", "Bildgröße"], video_playback: ["Play videos", "Videos abspielen"], corner_radius: ["Corner radius (px)", "Eckenradius (px)"],
      content: ["Content", "Inhalt"], data: ["Data", "Daten"],
      show_header: ["Header", "Kopfzeile"], show_counter: ["Event counter", "Anzahl anzeigen"],
      show_day_switch: ["Today / yesterday switch", "Umschalter Heute / Gestern"],
      show_filter: ["Type filter", "Typ-Filter"], show_search: ["Search field", "Suchfeld"],
      show_images: ["Images", "Bilder"], show_videos: ["Videos", "Videos"],
      show_type: ["Type label", "Typ-Beschriftung"], show_extra: ["Custom fields", "Eigene Felder"],
      show_delete: ["Delete button", "Löschen-Button"], relative_time: ["Relative time", "Relative Zeit"],
      animations: ["Animations", "Animationen"], entity: ["Sensor today", "Sensor heute"],
      yesterday_entity: ["Sensor yesterday", "Sensor gestern"], default_day: ["Initial day", "Starttag"],
      min_priority: ["Minimum priority", "Mindest-Priorität"],
      max_items: ["Maximum events", "Maximale Anzahl"], max_height: ["Maximum height (px)", "Maximale Höhe (px)"],
    };
    const options = {
      style: [["timeline", "Timeline", "Zeitleiste"], ["cards", "Cards", "Kacheln"],
        ["compact", "Compact", "Kompakt"], ["gallery", "Gallery", "Galerie"]],
      appearance: [["default", "Theme", "Theme"], ["gradient", "Gradient", "Farbverlauf"],
        ["glass", "Glass", "Glas"], ["flat", "Transparent", "Transparent"]],
      media_size: [["small", "Small", "Klein"], ["medium", "Medium", "Mittel"], ["large", "Large", "Groß"]],
      video_playback: [["inline", "In the card", "In der Karte"], ["popup", "In a popup", "Im Popup"]],
      default_day: [["today", "Today", "Heute"], ["yesterday", "Yesterday", "Gestern"]],
      min_priority: [["low", "All", "Alle"], ["normal", "Normal and high", "Normal und hoch"], ["high", "High only", "Nur hoch"]],
    };
    const select = (name) => ({
      name,
      selector: { select: { mode: "dropdown", options: options[name].map(([value, en, ger]) => ({ value, label: de ? ger : en })) } },
    });
    const toggle = (name) => ({ name, selector: { boolean: {} } });
    const number = (name, min, max) => ({ name, selector: { number: { min, max, mode: "box" } } });
    const sensor = (name) => ({ name, selector: { entity: { domain: "sensor", integration: "daily_activity_feed" } } });
    const section = (name, iconName, schema) => ({
      type: "expandable", name, flatten: true, icon: iconName,
      title: labels[name][de ? 1 : 0], schema,
    });
    return {
      schema: [
        { name: "title", selector: { text: {} } },
        { type: "grid", name: "", schema: [select("style"), select("appearance"),
          { name: "accent_color", selector: { ui_color: {} } }, select("media_size"),
          select("video_playback"),
          number("corner_radius", 0, 40), number("max_height", 100, 2000)] },
        section("content", "mdi:eye", [{ type: "grid", name: "", schema: [
          "show_header", "show_counter", "show_day_switch", "show_filter", "show_search", "show_images",
          "show_videos", "show_type", "show_extra", "show_delete", "relative_time", "animations"].map(toggle) }]),
        section("data", "mdi:database", [sensor("entity"), sensor("yesterday_entity"),
          select("default_day"), select("min_priority"), number("max_items", 1, 1000)]),
      ],
      computeLabel: (schema) => labels[schema.name]?.[de ? 1 : 0],
    };
};

/** Visual editor. Unlike a plain form it shows the defaults of unset options. */
class DailyActivityFeedCardEditor extends HTMLElement {
  setConfig(config) {
    this._config = config;
    this._render();
  }

  set hass(hass) {
    this._hass = hass;
    this._render();
  }

  _render() {
    if (!this._hass || !this._config) return;
    if (!this._form) {
      this._form = el("ha-form");
      this._form.addEventListener("value-changed", (event) => {
        event.stopPropagation();
        // Keep the YAML short: only store what differs from the defaults
        const config = Object.fromEntries(
          Object.entries(event.detail.value).filter(
            ([key, value]) => value !== undefined && value !== "" && value !== DEFAULTS[key]
          )
        );
        this.dispatchEvent(
          new CustomEvent("config-changed", { detail: { config }, bubbles: true, composed: true })
        );
      });
      this.append(this._form);
    }
    const { schema, computeLabel } = editorForm(language(this._hass) === "de");
    this._form.hass = this._hass;
    this._form.schema = schema;
    this._form.computeLabel = computeLabel;
    this._form.data = { ...DEFAULTS, ...this._config };
  }
}

class DailyActivityFeedCard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._type = null;
    this._query = "";
    this._seen = null;
  }

  static getStubConfig() {
    return {};
  }

  static getConfigElement() {
    return document.createElement(`${TAG}-editor`);
  }
  setConfig(config) {
    if (config.types && typeof config.types !== "object") throw new Error("'types' must be a mapping");
    if (config.only_types && !Array.isArray(config.only_types)) throw new Error("'only_types' must be a list");
    this._config = { ...DEFAULTS, ...config };
    this._day = pick(this._config.default_day, ["today", "yesterday"], "today");
    this._type = null;
    this._seen = null;
    this._playing = null;
    this._build();
    this._update();
  }

  set hass(hass) {
    const previous = this._hass;
    this._hass = hass;
    if (
      !previous ||
      previous.language !== hass.language ||
      [this._config.entity, this._config.yesterday_entity].some((id) => previous.states[id] !== hass.states[id])
    ) {
      this._update();
    }
  }

  connectedCallback() {
    this._timer = setInterval(() => this._config?.relative_time && this._update(), 60000);
  }

  disconnectedCallback() {
    clearInterval(this._timer);
    this._dialog?.close();
  }

  getCardSize() {
    return 5;
  }

  getGridOptions() {
    return { columns: 12, min_columns: 6 };
  }

  get _t() {
    return TEXTS[language(this._hass)] || TEXTS.en;
  }

  /** Static skeleton: kept across updates so the search field keeps its focus. */
  _build() {
    const config = this._config;
    const card = el("ha-card", [
      `style-${pick(config.style, STYLES, "timeline")}`,
      `look-${pick(config.appearance, APPEARANCES, "default")}`,
      `size-${pick(config.media_size, SIZES, "medium")}`,
    ].join(" "));
    if (config.accent_color) card.style.setProperty("--daf-accent", cssColor(config.accent_color));
    if (Number.isFinite(config.corner_radius)) card.style.setProperty("--daf-radius", `${config.corner_radius}px`);

    this._header = el("div", "header");
    this._search = el("input", "search");
    this._search.type = "search";
    this._search.value = this._query;
    this._search.hidden = !config.show_search;
    this._search.addEventListener("input", () => {
      this._query = this._search.value;
      this._update();
    });
    this._chips = el("div", "chips");
    this._list = el("div", "list");
    if (config.max_height) {
      this._list.classList.add("scroll");
      this._list.style.maxHeight = `${Number(config.max_height)}px`;
    }
    card.append(this._header, this._search, this._chips, this._list);

    this._dialog = el("dialog");
    this._dialog.addEventListener("click", (e) => e.target === this._dialog && this._dialog.close());
    // Removing the content stops a playing video
    this._dialog.addEventListener("close", () => this._dialog.replaceChildren());
    this.shadowRoot.replaceChildren(el("style", "", CSS), card, this._dialog);
  }

  _typeInfo(type) {
    const key = String(type).toLowerCase();
    const custom = this._config.types?.[type] || this._config.types?.[key] || {};
    const [defaultIcon, defaultColor] = TYPES[key] || ["mdi:star-four-points", "var(--daf-accent)"];
    return {
      name: custom.name || this._t.types[key] || type,
      icon: custom.icon || defaultIcon,
      color: custom.color ? cssColor(custom.color) : defaultColor,
    };
  }

  _time(event) {
    if (!this._config.relative_time) return String(event.timestamp ?? "").replace(/^(\d\d:\d\d):\d\d$/, "$1");
    const when = new Date(`${event.date}T${event.timestamp}`);
    if (Number.isNaN(when.getTime())) return event.timestamp;
    const seconds = Math.round((when - Date.now()) / 1000);
    const format = new Intl.RelativeTimeFormat(this._hass.language, { numeric: "auto", style: "short" });
    if (Math.abs(seconds) < 60) return format.format(0, "second");
    if (Math.abs(seconds) < 3600) return format.format(Math.round(seconds / 60), "minute");
    return format.format(Math.round(seconds / 3600), "hour");
  }

  _update() {
    if (!this._hass || !this._config) return;
    const config = this._config;
    const t = this._t;
    const entityId = this._day === "today" ? config.entity : config.yesterday_entity;
    const state = this._hass.states[entityId];
    const minimum = RANK[config.min_priority] ?? 0;
    const events = (state?.attributes.entries || []).filter(
      (e) =>
        (RANK[e.priority] ?? 1) >= minimum &&
        (!config.only_types?.length || config.only_types.includes(e.type))
    );

    const types = [...new Set(events.map((e) => e.type))].sort();
    if (!types.includes(this._type)) this._type = null;
    const query = config.show_search ? this._query.trim().toLowerCase() : "";
    let visible = events.filter(
      (e) =>
        (!this._type || e.type === this._type) &&
        (!query || `${e.title} ${e.text} ${e.type}`.toLowerCase().includes(query))
    );
    const total = visible.length;
    if (config.max_items) visible = visible.slice(0, config.max_items);

    this._renderHeader(total);
    this._search.placeholder = t.search;

    this._chips.hidden = !config.show_filter || types.length < 2;
    this._chips.replaceChildren(
      ...[null, ...types].map((type) => {
        const info = type === null ? null : this._typeInfo(type);
        const chip = el("button", this._type === type ? "chip active" : "chip");
        chip.type = "button";
        if (info) {
          chip.style.setProperty("--c", info.color);
          chip.append(icon(info.icon));
        }
        chip.append(info ? info.name : t.all);
        chip.addEventListener("click", () => {
          this._type = type;
          this._update();
        });
        return chip;
      })
    );

    // Animate only events that appeared since the last update
    const known = this._seen;
    const all = ["today", "yesterday"].flatMap((day) => {
      const id = day === "today" ? config.entity : config.yesterday_entity;
      return this._hass.states[id]?.attributes.entries || [];
    });
    this._seen = new Set(all.map((e) => e.id));

    const scroll = this._list.scrollTop;
    if (!state || !visible.length) {
      const empty = el("div", "empty");
      empty.append(
        icon(state ? "mdi:timeline-check-outline" : "mdi:alert-circle-outline"),
        el("span", "", state ? t.empty : `${t.missing}: ${entityId}`)
      );
      empty.style.gridColumn = "1 / -1";
      this._playing = null;
      this._list.replaceChildren(empty);
    } else {
      const playing = this._playing;
      if (playing && !visible.some((e) => e.video === playing.video && e.id === playing.id)) {
        this._playing = null;
      }
      this._fill(
        visible.map((event) =>
          this._isPlaying(event) && this._playing.row
            ? this._playing.row
            : this._event(event, config.animations && known && !known.has(event.id))
        )
      );
    }
    this._list.scrollTop = scroll;
  }

  /** Replace the rows without detaching the playing one, which would stop it. */
  _fill(rows) {
    for (const child of [...this._list.children]) {
      if (!rows.includes(child)) child.remove();
    }
    rows.forEach((row, index) => {
      if (this._list.children[index] !== row) {
        this._list.insertBefore(row, this._list.children[index] || null);
      }
    });
  }

  _isPlaying(event) {
    return this._playing?.id === event.id && this._playing?.video === event.video;
  }

  _player(event, image) {
    const wrapper = el("div", "media player");
    const video = el("video");
    video.src = event.video;
    if (image) video.poster = image;
    video.controls = true;
    video.autoplay = true;
    video.playsInline = true;
    wrapper.append(video);
    return wrapper;
  }

  _renderHeader(total) {
    const config = this._config;
    const t = this._t;
    this._header.hidden = !config.show_header;
    const heading = el("div", "heading");
    heading.append(el("div", "title", config.title || t.title));
    if (config.show_counter) {
      const counter = el("span", "counter", total);
      counter.title = `${total} ${total === 1 ? t.event : t.events}`;
      heading.append(counter);
    }
    const days = el("div", "days");
    days.hidden = !config.show_day_switch;
    for (const day of ["today", "yesterday"]) {
      const button = el("button", this._day === day ? "active" : "", t[day]);
      button.type = "button";
      button.addEventListener("click", () => {
        this._day = day;
        this._type = null;
        this._update();
      });
      days.append(button);
    }
    this._header.replaceChildren(heading, days);
  }

  _media(event) {
    const config = this._config;
    const image = config.show_images && safeUrl(event.image) ? event.image : null;
    const video = config.show_videos && safeUrl(event.video) ? event.video : null;
    if (!image && !video) return null;
    if (video && this._isPlaying(event)) return this._player(event, image);

    const media = el("button", "media");
    media.type = "button";
    media.title = video ? this._t.play : event.title;
    if (image) {
      const img = el("img");
      img.src = image;
      img.alt = event.title;
      img.loading = "lazy";
      media.append(img);
    } else {
      const preview = el("video");
      preview.src = `${video}#t=0.1`;
      preview.preload = "metadata";
      preview.muted = true;
      preview.playsInline = true;
      media.append(preview);
    }
    if (video) {
      const play = el("span", "play");
      play.append(icon("mdi:play"));
      media.append(play);
    }
    media.addEventListener("click", () => {
      if (video && this._config.video_playback !== "popup") {
        // Only one video at a time: the previous row is rebuilt as a thumbnail
        this._playing = { id: event.id, video: event.video };
        this._update();
      } else {
        this._open(event, image, video);
      }
    });
    return media;
  }

  _open(event, image, video) {
    let content;
    if (video) {
      content = el("video");
      content.src = video;
      if (image) content.poster = image;
      content.controls = true;
      content.autoplay = true;
      content.playsInline = true;
    } else {
      content = el("img");
      content.src = image;
      content.alt = event.title;
    }
    const caption = el("div", "caption");
    const label = el("div");
    label.append(el("div", "name", event.title), el("div", "time", `${event.date ?? ""} ${event.timestamp ?? ""}`));
    const close = el("button");
    close.type = "button";
    close.title = this._t.close;
    close.append(icon("mdi:close"));
    close.addEventListener("click", () => this._dialog.close());
    caption.append(label, close);
    this._dialog.replaceChildren(content, caption);
    this._dialog.showModal();
  }

  _event(event, isNew) {
    const config = this._config;
    const t = this._t;
    const style = pick(config.style, STYLES, "timeline");
    const priority = pick(event.priority, ["low", "high"], "normal");
    const info = this._typeInfo(event.type);
    const row = el("div", `event ${priority}${isNew ? " new" : ""}`);
    row.style.setProperty("--c", info.color);

    const bubble = el("div", "bubble");
    bubble.append(icon(info.icon));

    const body = el("div", "body");
    const line = el("div", "line");
    line.append(el("span", "name", event.title), el("span", "time", this._time(event)));
    body.append(line, el("div", "text", event.text));

    const tags = el("div", "tags");
    if (priority === "high") tags.append(el("span", "tag alert", t.high));
    if (config.show_type) tags.append(el("span", "tag type", info.name));
    if (config.show_extra) {
      for (const [key, value] of Object.entries(event)) {
        if (STANDARD_FIELDS.has(key) || value === null || value === "") continue;
        const shown = typeof value === "object" ? JSON.stringify(value) : value;
        tags.append(el("span", "tag", `${key}: ${shown}`));
      }
    }
    if (tags.childElementCount) body.append(tags);

    const media = this._media(event);
    let pending = null;
    if (event.video_pending && config.show_videos) {
      pending = el("div", "pending");
      pending.title = t.recording;
      pending.append(el("span", "dot"), el("span", "", t.recording));
    }

    if (style === "gallery") {
      const cover = el("div", "cover");
      cover.append(media || bubble);
      if (pending) body.append(pending);
      row.append(cover, body);
    } else if (style === "compact") {
      row.append(bubble, body);
      if (pending) row.append(pending);
      if (media) row.append(media);
    } else {
      if (media) body.append(media);
      if (pending) body.append(pending);
      row.append(bubble, body);
    }

    if (media?.classList.contains("player")) {
      row.classList.add("playing");
      this._playing.row = row;
    }

    if (config.show_delete && event.id) {
      const remove = el("button", "remove");
      remove.type = "button";
      remove.title = t.remove;
      remove.append(icon("mdi:close"));
      remove.addEventListener("click", () =>
        this._hass.callService("daily_activity_feed", "remove_event", { event_id: event.id })
      );
      row.append(remove);
    }
    return row;
  }
}

if (!customElements.get(TAG)) {
  customElements.define(TAG, DailyActivityFeedCard);
  customElements.define(`${TAG}-editor`, DailyActivityFeedCardEditor);
  window.customCards = window.customCards || [];
  window.customCards.push({
    type: TAG,
    name: "Daily Activity Feed",
    description: "Timeline of today's and yesterday's events",
    preview: true,
  });
}
