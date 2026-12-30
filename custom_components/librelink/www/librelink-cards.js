/*
 * Dashboard cards for the LibreLink integration.
 * The integration serves this file itself: no dashboard resource is needed.
 */

const TEXT = {
  en: {
    trends: ["Falling fast", "Falling", "Stable", "Rising", "Rising fast"],
    ranges: ["Very low", "Low", "In range", "High", "Very high"],
    tabs: { day: "Day", weeks: "Weeks", report: "14 days" },
    change: "{0} in 15 min",
    measured: "{0}, measured {1} min ago",
    measuredLong: "{0}, measured {1} h ago",
    stale: "Reading too old",
    noReading: "No recent reading",
    tir24: "Time in range, 24 h",
    vsYesterday: "{0} pt vs previous day",
    mean: "Average",
    min: "Minimum",
    max: "Maximum",
    over24: "over 24 h",
    sensorDay: "Sensor day {0} of {1}",
    sensorAge: "Sensor day {0}",
    sensorEnd: "Expected end {0}",
    more: "{0} more per day in range",
    less: "{0} less per day in range",
    same: "Same time in range",
    vsWeek: "compared with the previous 7 days",
    cv: "CV",
    avg: "avg",
    medianDay: "Median day, hour by hour",
    last7: "Last 7 days",
    prev7: "Previous 7 days",
    title14: "14-day profile",
    gmi: "GMI (estimated HbA1c)",
    lab: "Laboratory HbA1c",
    labDate: "measured {0}",
    labMissing: "enter it on the patient device",
    vs14: "{0} vs previous 14 days",
    meanGlucose: "Average glucose",
    variability: "Variability (CV)",
    cvTarget: "target ≤ 36 %",
    coverage: "Data captured",
    coverageTarget: "at least 70 % advised",
    median: "Median",
    half: "Half of days (25–75 %)",
    most: "Nine days in ten (5–95 %)",
    high: "High, total",
    low: "Low, total",
    met: "Met",
    goal: "Target",
    daily: "Day by day, with time in range",
    note: "GMI is an estimate from the sensor. It does not replace a laboratory HbA1c.",
    collecting: "Only {0} of this period was measured. Results become reliable from 70 %.",
    unavailable: "available from 70 % of data",
    noHistory: "No history yet. It fills in as readings arrive.",
    noEntity: "Choose the glucose entity of a LibreLink patient.",
    notFound: "Entity not found: {0}",
    error: "Could not load the report: {0}",
    curve: "Glucose over the last {0} hours",
    dayUnit: "day",
    form: { entity: "Glucose entity", title: "Title", view: "First tab", hours: "Hours shown", show_sensor: "Show sensor age" },
    cards: {
      full: ["LibreLink", "Current glucose with Day, Weeks and 14-day tabs"],
      compact: ["LibreLink compact", "Current glucose, trend and recent curve"],
      day: ["LibreLink day", "Last 24 hours and time in range"],
      weeks: ["LibreLink weeks", "Four weeks compared"],
      report: ["LibreLink 14-day report", "Glucose profile, targets and estimated HbA1c"],
    },
  },
  fr: {
    trends: ["En forte baisse", "En baisse", "Stable", "En hausse", "En forte hausse"],
    ranges: ["Très bas", "Bas", "Dans la cible", "Haut", "Très haut"],
    tabs: { day: "Jour", weeks: "Semaines", report: "14 jours" },
    change: "{0} en 15 min",
    measured: "{0}, mesuré il y a {1} min",
    measuredLong: "{0}, mesuré il y a {1} h",
    stale: "Mesure trop ancienne",
    noReading: "Pas de mesure récente",
    tir24: "Temps dans la cible, 24 h",
    vsYesterday: "{0} pt / veille",
    mean: "Moyenne",
    min: "Minimum",
    max: "Maximum",
    over24: "sur 24 h",
    sensorDay: "Capteur jour {0} sur {1}",
    sensorAge: "Capteur jour {0}",
    sensorEnd: "Fin prévue {0}",
    more: "{0} de plus par jour dans la cible",
    less: "{0} de moins par jour dans la cible",
    same: "Autant de temps dans la cible",
    vsWeek: "par rapport aux 7 jours précédents",
    cv: "CV",
    avg: "moy.",
    medianDay: "Journée médiane, heure par heure",
    last7: "7 derniers jours",
    prev7: "7 jours précédents",
    title14: "Profil sur 14 jours",
    gmi: "GMI (HbA1c estimée)",
    lab: "HbA1c de laboratoire",
    labDate: "mesurée le {0}",
    labMissing: "à saisir sur l’appareil du patient",
    vs14: "{0} / 14 j précédents",
    meanGlucose: "Glycémie moyenne",
    variability: "Variabilité (CV)",
    cvTarget: "objectif ≤ 36 %",
    coverage: "Données captées",
    coverageTarget: "minimum conseillé 70 %",
    median: "Médiane",
    half: "Un jour sur deux (25–75 %)",
    most: "Neuf jours sur dix (5–95 %)",
    high: "Haut, total",
    low: "Bas, total",
    met: "Atteint",
    goal: "Objectif",
    daily: "Jour par jour, avec le temps dans la cible",
    note: "Le GMI est une estimation tirée du capteur. Il ne remplace pas une HbA1c de laboratoire.",
    collecting: "Seulement {0} de cette période a été mesurée. Les résultats deviennent fiables à partir de 70 %.",
    unavailable: "disponible à partir de 70 % de données",
    noHistory: "Pas encore d’historique. Il se remplit au fil des mesures.",
    noEntity: "Choisissez l’entité de glycémie d’un patient LibreLink.",
    notFound: "Entité introuvable : {0}",
    error: "Impossible de charger le rapport : {0}",
    curve: "Glycémie des {0} dernières heures",
    dayUnit: "jour",
    form: { entity: "Entité de glycémie", title: "Titre", view: "Premier onglet", hours: "Heures affichées", show_sensor: "Afficher l’âge du capteur" },
    cards: {
      full: ["LibreLink", "Glycémie actuelle avec onglets Jour, Semaines et 14 jours"],
      compact: ["LibreLink compacte", "Glycémie actuelle, tendance et courbe récente"],
      day: ["LibreLink jour", "Dernières 24 heures et temps dans la cible"],
      weeks: ["LibreLink semaines", "Quatre semaines comparées"],
      report: ["LibreLink rapport 14 jours", "Profil glycémique, objectifs et HbA1c estimée"],
    },
  },
  de: {
    trends: ["Schnell fallend", "Fallend", "Stabil", "Steigend", "Schnell steigend"],
    ranges: ["Sehr niedrig", "Niedrig", "Im Zielbereich", "Hoch", "Sehr hoch"],
    tabs: { day: "Tag", weeks: "Wochen", report: "14 Tage" },
    change: "{0} in 15 Min.",
    measured: "{0}, vor {1} Min. gemessen",
    measuredLong: "{0}, vor {1} Std. gemessen",
    stale: "Messung zu alt",
    noReading: "Keine aktuelle Messung",
    tir24: "Zeit im Zielbereich, 24 h",
    vsYesterday: "{0} Pp. zum Vortag",
    mean: "Mittelwert",
    min: "Minimum",
    max: "Maximum",
    over24: "in 24 h",
    sensorDay: "Sensor Tag {0} von {1}",
    sensorAge: "Sensor Tag {0}",
    sensorEnd: "Ende erwartet {0}",
    more: "{0} mehr pro Tag im Zielbereich",
    less: "{0} weniger pro Tag im Zielbereich",
    same: "Gleich viel Zeit im Zielbereich",
    vsWeek: "im Vergleich zu den 7 Tagen davor",
    cv: "VK",
    avg: "Ø",
    medianDay: "Mittlerer Tag, Stunde für Stunde",
    last7: "Letzte 7 Tage",
    prev7: "7 Tage davor",
    title14: "14-Tage-Profil",
    gmi: "GMI (geschätzter HbA1c)",
    lab: "Labor-HbA1c",
    labDate: "gemessen am {0}",
    labMissing: "am Patientengerät eintragen",
    vs14: "{0} zu den 14 Tagen davor",
    meanGlucose: "Mittlere Glukose",
    variability: "Variabilität (VK)",
    cvTarget: "Ziel ≤ 36 %",
    coverage: "Erfasste Daten",
    coverageTarget: "mindestens 70 % empfohlen",
    median: "Median",
    half: "Jeder zweite Tag (25–75 %)",
    most: "Neun von zehn Tagen (5–95 %)",
    high: "Hoch, gesamt",
    low: "Niedrig, gesamt",
    met: "Erreicht",
    goal: "Ziel",
    daily: "Tag für Tag, mit Zeit im Zielbereich",
    note: "Der GMI ist eine Schätzung aus Sensordaten. Er ersetzt keinen Labor-HbA1c.",
    collecting: "Nur {0} dieses Zeitraums wurden gemessen. Ab 70 % sind die Ergebnisse verlässlich.",
    unavailable: "verfügbar ab 70 % der Daten",
    noHistory: "Noch kein Verlauf. Er füllt sich mit neuen Messungen.",
    noEntity: "Wählen Sie die Glukose-Entität eines LibreLink-Patienten.",
    notFound: "Entität nicht gefunden: {0}",
    error: "Bericht konnte nicht geladen werden: {0}",
    curve: "Glukose der letzten {0} Stunden",
    dayUnit: "Tag",
    form: { entity: "Glukose-Entität", title: "Titel", view: "Erster Reiter", hours: "Angezeigte Stunden", show_sensor: "Sensoralter anzeigen" },
    cards: {
      full: ["LibreLink", "Aktuelle Glukose mit Reitern Tag, Wochen und 14 Tage"],
      compact: ["LibreLink kompakt", "Aktuelle Glukose, Trend und letzter Verlauf"],
      day: ["LibreLink Tag", "Letzte 24 Stunden und Zeit im Zielbereich"],
      weeks: ["LibreLink Wochen", "Vier Wochen im Vergleich"],
      report: ["LibreLink 14-Tage-Bericht", "Glukoseprofil, Ziele und geschätzter HbA1c"],
    },
  },
};

const NBSP = "\u00a0";
const REFRESH_MS = 60000;
const RANGE_VARS = ["--ll-very-low", "--ll-low", "--ll-in-range", "--ll-high", "--ll-very-high"];

const language = (hass) => {
  const code = String(hass?.locale?.language || hass?.language || navigator.language || "en").slice(0, 2);
  return TEXT[code] ? code : "en";
};
const fill = (text, ...values) => text.replace(/\{(\d)\}/g, (_, index) => values[index]);
const escapeHtml = (value) =>
  String(value ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
const rangeOf = (g) => (g < 54 ? 0 : g < 70 ? 1 : g <= 180 ? 2 : g <= 250 ? 3 : 4);

/** Round percentages so that they add up to 100. */
const wholePercents = (shares) => {
  const whole = shares.map(Math.floor);
  const missing = Math.round(shares.reduce((a, b) => a + b, 0)) - whole.reduce((a, b) => a + b, 0);
  shares
    .map((share, index) => [share - whole[index], index])
    .sort((a, b) => b[0] - a[0])
    .slice(0, Math.max(0, missing))
    .forEach(([, index]) => (whole[index] += 1));
  return whole;
};

const STYLE = `
  :host { display: block; }
  ha-card {
    --ll-ink: var(--primary-text-color, #141414);
    --ll-muted: var(--secondary-text-color, #5a5f66);
    --ll-line: var(--divider-color, #dfe1e5);
    --ll-surface: var(--ha-card-background, var(--card-background-color, #fff));
    --ll-very-low: var(--librelink-very-low-color, #7a1230);
    --ll-low: var(--librelink-low-color, #c93a4f);
    --ll-in-range: var(--librelink-in-range-color, #1f8f78);
    --ll-high: var(--librelink-high-color, #e6a21a);
    --ll-very-high: var(--librelink-very-high-color, #b5500b);
    --ll-band: color-mix(in srgb, var(--ll-in-range) 13%, transparent);
    --ll-wide: color-mix(in srgb, var(--ll-in-range) 26%, transparent);
    --ll-narrow: color-mix(in srgb, var(--ll-in-range) 40%, transparent);
    --ll-good: #17705e;
    display: block; box-sizing: border-box; padding: 20px; color: var(--ll-ink);
    font-variant-numeric: tabular-nums; container-type: inline-size;
  }
  ha-card.dark {
    --ll-very-low: var(--librelink-very-low-color, #b8325c);
    --ll-low: var(--librelink-low-color, #ee6b7d);
    --ll-in-range: var(--librelink-in-range-color, #3fb89c);
    --ll-high: var(--librelink-high-color, #f0b740);
    --ll-very-high: var(--librelink-very-high-color, #e07a2c);
    --ll-good: #62cfb5;
  }
  .stack { display: flex; flex-direction: column; gap: 16px; }
  .tight { display: flex; flex-direction: column; gap: 8px; }
  .row { display: flex; align-items: center; justify-content: space-between; gap: 12px; }
  .name { font-size: 15px; font-weight: 500; overflow-wrap: anywhere; }
  .now { display: flex; align-items: center; gap: 10px; }
  .value { font-size: 52px; font-weight: 500; line-height: 1; letter-spacing: -0.02em; }
  .stale .value { color: var(--ll-muted); }
  .side { text-align: right; min-width: 0; }
  .strong { font-size: 15px; font-weight: 500; line-height: 1.35; }
  .muted { font-size: 13px; color: var(--ll-muted); line-height: 1.35; }
  .small { font-size: 12px; color: var(--ll-muted); line-height: 1.35; }
  .lead { font-size: 17px; font-weight: 500; line-height: 1.35; }
  .rule { border-top: 1px solid var(--ll-line); padding-top: 12px; }
  .tabs { display: flex; gap: 4px; border-bottom: 1px solid var(--ll-line); }
  .tabs button {
    font: inherit; font-size: 14px; min-height: 44px; padding: 0 12px; margin-bottom: -1px;
    background: none; border: 0; border-bottom: 2px solid transparent; color: var(--ll-muted); cursor: pointer;
  }
  .tabs button[aria-selected="true"] { color: var(--ll-ink); font-weight: 500; border-bottom-color: var(--primary-color, #0b7fa6); }
  .tabs button:focus-visible, .chart:focus-visible { outline: 2px solid var(--primary-color, #0b7fa6); outline-offset: 2px; border-radius: 4px; }
  .bar { display: flex; gap: 2px; height: 14px; border-radius: 4px; overflow: hidden; }
  .bar.thin { height: 10px; }
  .bar i, .column i { display: block; min-width: 3px; min-height: 3px; }
  .legend { display: grid; grid-template-columns: repeat(5, auto); justify-content: space-between; gap: 6px; }
  .legend i { display: block; width: 16px; height: 4px; border-radius: 2px; margin-bottom: 5px; }
  .three { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 12px; }
  .figure { font-size: 20px; font-weight: 500; line-height: 1.35; }
  .week { display: grid; grid-template-columns: minmax(0, 1fr) auto 68px 52px; gap: 10px; align-items: baseline; margin-bottom: 6px; }
  .week > :not(:first-child) { text-align: right; }
  .key { display: flex; flex-wrap: wrap; align-items: center; gap: 6px 16px; }
  .key span { display: inline-flex; align-items: center; gap: 8px; }
  .key i { display: inline-block; width: 20px; height: 3px; background: var(--ll-in-range); }
  .key i.dots { height: 0; background: none; border-top: 2px dotted var(--ll-muted); }
  .key i.box { width: 14px; height: 14px; border-radius: 2px; }
  svg { display: block; width: 100%; }
  svg text { font-family: inherit; font-size: 12px; fill: var(--ll-muted); }
  .chart { position: relative; touch-action: pan-y; }
  .tip {
    position: absolute; top: 0; pointer-events: none; white-space: nowrap; font-size: 13px; font-weight: 500;
    padding: 4px 8px; border-radius: 6px; border: 1px solid var(--ll-line); background: var(--ll-surface); color: var(--ll-ink);
  }
  .metrics { display: grid; grid-template-columns: repeat(auto-fit, minmax(120px, 1fr)); gap: 16px 20px; }
  .metrics .figure { font-size: 26px; line-height: 1.2; }
  .body { display: flex; flex-direction: column; gap: 24px; border-top: 1px solid var(--ll-line); padding-top: 20px; }
  .goals { display: flex; gap: 14px; height: 300px; }
  .column { width: 34px; flex-shrink: 0; display: flex; flex-direction: column; gap: 2px; border-radius: 6px; overflow: hidden; }
  .goals ul { flex: 1; min-width: 0; margin: 0; padding: 0; list-style: none; display: flex; flex-direction: column; justify-content: space-between; }
  .goals li { display: flex; justify-content: space-between; gap: 8px; }
  .goals .label { display: flex; align-items: center; gap: 6px; font-size: 14px; font-weight: 500; }
  .goals .label i { width: 10px; height: 10px; border-radius: 2px; flex-shrink: 0; }
  .goals .result { text-align: right; }
  .goals .result b { display: block; font-size: 18px; font-weight: 500; }
  .met { font-size: 12px; color: var(--ll-good); }
  .miss { font-size: 12px; font-weight: 500; color: var(--ll-low); }
  .days { display: grid; grid-template-columns: repeat(auto-fill, minmax(88px, 1fr)); gap: 12px; }
  .notice { font-size: 14px; line-height: 1.45; color: var(--ll-ink); background: var(--ll-band); border-radius: 8px; padding: 10px 12px; }
  @container (min-width: 700px) {
    .body { flex-direction: row; gap: 32px; }
    .body > :first-child { flex: 0 0 280px; }
    .body > :last-child { flex: 1; min-width: 0; }
    .days { grid-template-columns: repeat(7, minmax(0, 1fr)); }
  }
`;

class LibreLinkCard extends HTMLElement {
  static view = "full";

  static getStubConfig(hass) {
    const entity = Object.values(hass?.entities || {}).find(
      (entry) => entry.platform === "librelink" && entry.translation_key === "glucose"
    );
    return { entity: entity?.entity_id || "" };
  }

  static getConfigForm() {
    const schema = [
      {
        name: "entity",
        required: true,
        selector: {
          entity: { filter: { integration: "librelink", domain: "sensor", device_class: "blood_glucose_concentration" } },
        },
      },
      { name: "title", selector: { text: {} } },
    ];
    const t = TEXT[language(document.querySelector("home-assistant")?.hass)];
    if (this.view === "full")
      schema.push({
        name: "view",
        selector: { select: { mode: "dropdown", options: Object.entries(t.tabs).map(([value, label]) => ({ value, label })) } },
      });
    if (this.view === "compact")
      schema.push({ name: "hours", selector: { number: { min: 1, max: 24, mode: "box", unit_of_measurement: "h" } } });
    if (this.view === "full" || this.view === "day") schema.push({ name: "show_sensor", selector: { boolean: {} } });
    return { schema, computeLabel: (item) => t.form[item.name] || item.name };
  }

  setConfig(config) {
    if (config.entity && typeof config.entity !== "string") throw new Error("entity must be an entity ID");
    if (config.view && !TEXT.en.tabs[config.view]) throw new Error("view must be day, weeks or report");
    this._config = { hours: 4, show_sensor: true, ...config };
    this._tab = config.view || "day";
    this._report = undefined;
    this._error = undefined;
    this._requested = undefined;
    if (this._hass) this._update();
  }

  set hass(hass) {
    const previous = this._hass;
    this._hass = hass;
    if (!this._config) return;
    const entity = this._config.entity;
    const state = hass.states[entity];
    const changed =
      !previous ||
      previous.states[entity] !== state ||
      previous.themes !== hass.themes ||
      previous.locale !== hass.locale;
    if (changed || Date.now() - (this._requested || 0) > REFRESH_MS) this._update();
  }

  getCardSize() {
    return { compact: 3, day: 10, weeks: 11, report: 14, full: 11 }[this.constructor.view];
  }

  getGridOptions() {
    return this.constructor.view === "report" ? { columns: "full", min_columns: 6 } : { columns: 12, min_columns: 6 };
  }

  connectedCallback() {
    this._timer = setInterval(() => this._hass && this._update(), REFRESH_MS);
    this._observer = new ResizeObserver(() => {
      const width = Math.round(this._card?.clientWidth || 0);
      if (width && width !== this._width) this._render();
    });
    this._observer.observe(this);
  }

  disconnectedCallback() {
    clearInterval(this._timer);
    this._observer?.disconnect();
  }

  async _update() {
    const entity = this._config.entity;
    if (!entity || !this._hass.states[entity]) return this._render();
    const request = (this._requested = Date.now());
    if (!this._report) this._render();
    try {
      const report = await this._hass.callWS({ type: "librelink/report", entity_id: entity });
      if (entity !== this._config.entity || request < this._requested) return;
      this._report = report;
      this._error = undefined;
    } catch (error) {
      this._error = error?.message || String(error);
    }
    this._render();
  }

  // --- formatting -------------------------------------------------------

  get _t() {
    return TEXT[language(this._hass)];
  }
  _number(value, digits = 0) {
    return new Intl.NumberFormat(this._hass?.locale?.language || "en", {
      minimumFractionDigits: digits,
      maximumFractionDigits: digits,
      useGrouping: false,
    }).format(value + 0); // + 0 turns a negative zero into zero
  }
  get _mmol() {
    return this._hass.states[this._config.entity]?.attributes.unit_of_measurement === "mmol/L";
  }
  get _unit() {
    return this._mmol ? "mmol/L" : "mg/dL";
  }
  _glucose(value) {
    return this._mmol ? this._number(value / 18.0182, 1) : this._number(Math.round(value));
  }
  _signed(value, format) {
    const text = format(Math.abs(value));
    return Number(text.replace(",", ".")) === 0 ? `±${text}` : `${value > 0 ? "+" : "−"}${text}`;
  }
  _percent(value) {
    return `${this._number(value)}${NBSP}%`;
  }
  _date(value, options) {
    return new Intl.DateTimeFormat(this._hass?.locale?.language || "en", {
      timeZone: this._hass?.config?.time_zone,
      ...options,
    }).format(value);
  }
  _time(seconds) {
    const format = this._hass?.locale?.time_format;
    return this._date(new Date(seconds * 1000), {
      hour: "2-digit",
      minute: "2-digit",
      ...(format === "12" ? { hour12: true } : format === "24" ? { hourCycle: "h23" } : {}),
    });
  }

  // --- drawing ----------------------------------------------------------

  _curve(values, { height, from = 40, to = 260, left = 0, right = 0, top = 6, bottom = 18, axis = true, ticks = [], stroke = 2.4, tip = true, width, label = "" }) {
    const span = width - left - right;
    const X = (index) => left + (span * index) / Math.max(1, values.length - 1);
    const Y = (g) => top + (height - top - bottom) * (1 - (Math.min(to, Math.max(from, g)) - from) / (to - from));
    let out = `<svg viewBox="0 0 ${width} ${height}" height="${height}" role="img" aria-label="${escapeHtml(label)}">`;
    out += `<rect x="${left}" y="${Y(180)}" width="${span}" height="${Y(70) - Y(180)}" fill="var(--ll-band)"/>`;
    if (axis) for (const g of [70, 180]) out += `<text x="${left - 6}" y="${Y(g) + 4}" text-anchor="end">${this._glucose(g)}</text>`;
    for (const [index, text, anchor = "middle"] of ticks) out += `<text x="${X(index)}" y="${height - 3}" text-anchor="${anchor}">${text}</text>`;
    let points = [];
    let zone = -1;
    const flush = () => {
      if (points.length > 1)
        out += `<polyline points="${points.join(" ")}" fill="none" stroke="var(${RANGE_VARS[zone]})" stroke-width="${stroke}" stroke-linejoin="round" stroke-linecap="round"/>`;
    };
    let last = -1;
    values.forEach((g, index) => {
      if (g == null) {
        flush();
        points = [];
        zone = -1;
        return;
      }
      last = index;
      const point = `${X(index).toFixed(1)},${Y(g).toFixed(1)}`;
      points.push(point);
      if (zone < 0) zone = rangeOf(g);
      else if (rangeOf(g) !== zone) {
        flush();
        points = [point];
        zone = rangeOf(g);
      }
    });
    flush();
    if (tip && last >= 0)
      out += `<circle cx="${X(last)}" cy="${Y(values[last])}" r="5" fill="var(${RANGE_VARS[rangeOf(values[last])]})" stroke="var(--ll-surface)" stroke-width="2"/>`;
    return `${out}<line class="cursor" y1="${top}" y2="${height - bottom}" stroke="var(--ll-muted)" stroke-width="1" visibility="hidden"/></svg>`;
  }

  _hourTicks(end, slots, step) {
    const ticks = [];
    for (let index = 0; index < slots; index += 1) {
      const date = new Date((end - (slots - index) * 300) * 1000);
      const [hour, minute] = this._date(date, { hour: "2-digit", minute: "2-digit", hourCycle: "h23" }).split(":").map((part) => parseInt(part, 10));
      if (minute < 5 && hour % step === 0) ticks.push([index, `${hour}${NBSP}h`, index < 12 ? "start" : index > slots - 12 ? "end" : "middle"]);
    }
    return ticks;
  }

  _bar(ranges, thin = false) {
    const parts = ranges.map((share, index) => (share > 0 ? `<i style="flex: ${share} 1 0; background: var(${RANGE_VARS[index]})"></i>` : ""));
    return `<div class="bar${thin ? " thin" : ""}" aria-hidden="true">${parts.join("")}</div>`;
  }

  _arrow(trend) {
    if (!trend) return "";
    const angle = [90, 45, 0, -45, -90][trend - 1];
    return `<svg viewBox="0 0 24 24" style="width: 32px; height: 32px; flex-shrink: 0" role="img" aria-label="${this._t.trends[trend - 1]}"><g transform="rotate(${angle} 12 12)" stroke="currentColor" stroke-width="2.2" fill="none" stroke-linecap="round" stroke-linejoin="round"><path d="M3 12h17M14 6l6 6-6 6"/></g></svg>`;
  }

  // --- views ------------------------------------------------------------

  _head() {
    const t = this._t;
    const { reading } = this._report;
    const state = this._hass.states[this._config.entity];
    const usable = state && !["unavailable", "unknown"].includes(state.state);
    if (!reading) return `<div class="row stale"><div class="value">–</div><div class="side muted">${t.noReading}</div></div>`;
    const minutes = reading.timestamp ? Math.max(0, Math.floor((Date.now() / 1000 - reading.timestamp) / 60)) : null;
    const age =
      minutes == null ? this._unit : minutes < 120 ? fill(t.measured, this._unit, minutes) : fill(t.measuredLong, this._unit, Math.floor(minutes / 60));
    const parts = [];
    if (usable && reading.trend) parts.push(t.trends[reading.trend - 1]);
    if (usable && reading.change != null) parts.push(fill(t.change, this._signed(reading.change, (v) => this._glucose(v))));
    return `<div class="row${usable ? "" : " stale"}">
      <div class="now"><span class="value">${this._glucose(reading.glucose)}</span>${usable ? this._arrow(reading.trend) : ""}</div>
      <div class="side"><div class="strong">${usable ? parts.join(", ") : t.stale}</div><div class="muted">${age}</div></div>
    </div>`;
  }

  _compact(width) {
    const slots = Math.min(24, Math.max(1, Number(this._config.hours) || 4)) * 12;
    const values = this._report.day.slice(-slots);
    return this._head() + this._chart(values, { height: 72, width, bottom: 4, right: 6, axis: false, label: fill(this._t.curve, slots / 12) });
  }

  _chart(values, options) {
    this._scrub = { values, left: options.left || 0, right: options.right || 0 };
    return `<div class="chart" tabindex="0">${this._curve(values, options)}<div class="tip" hidden></div></div>`;
  }

  _day(width) {
    const t = this._t;
    const { day, end, last_24h: now, previous_24h: before, sensor } = this._report;
    if (!now) return `<div class="notice">${t.noHistory}</div>`;
    const left = this._mmol ? 34 : 28;
    const shares = wholePercents(now.ranges);
    const limits = [54, 70, 180, 250].map((g) => this._glucose(g));
    const bounds = [`< ${limits[0]}`, `${limits[0]}–${limits[1]}`, `${limits[1]}–${limits[2]}`, `${limits[2]}–${limits[3]}`, `> ${limits[3]}`];
    const compare = before?.reliable && now.reliable;
    const legend = t.ranges
      .map((name, index) => `<div><i style="background: var(${RANGE_VARS[index]})"></i><div class="strong">${this._percent(shares[index])}</div><div class="small">${name}</div><div class="small">${bounds[index]}</div></div>`)
      .join("");
    const figure = (label, value, detail) => `<div><div class="muted">${label}</div><div class="figure">${value}</div><div class="small">${detail}</div></div>`;
    let footer = "";
    if (sensor && this._config.show_sensor !== false) {
      const age = Math.floor((Date.now() / 1000 - sensor.activation) / 86400) + 1;
      const until = sensor.lifetime && new Date((sensor.activation + sensor.lifetime * 86400) * 1000);
      footer = `<div class="row rule muted"><span>${sensor.lifetime ? fill(t.sensorDay, age, sensor.lifetime) : fill(t.sensorAge, age)}</span>${
        until ? `<span class="side">${fill(t.sensorEnd, this._date(until, { weekday: "short", day: "numeric", month: "short" }))}</span>` : ""
      }</div>`;
    }
    return `${this._chart(day, { height: 190, width, left, right: 8, to: Math.max(260, now.max + 10), ticks: this._hourTicks(end, day.length, 6), label: fill(t.curve, 24) })}
      ${now.reliable ? "" : `<div class="notice">${fill(t.collecting, this._percent(now.coverage))}</div>`}
      <div class="tight"><div class="row"><span class="strong">${t.tir24}</span>${
        compare ? `<span class="muted">${fill(t.vsYesterday, this._signed(shares[2] - wholePercents(before.ranges)[2], (v) => this._number(v)))}</span>` : ""
      }</div>${this._bar(shares)}<div class="legend">${legend}</div></div>
      <div class="three">${figure(t.mean, this._glucose(now.mean), compare ? `${this._signed(now.mean - before.mean, (v) => this._glucose(v))}` : t.over24)}${figure(t.min, this._glucose(now.min), t.over24)}${figure(t.max, this._glucose(now.max), t.over24)}</div>${footer}`;
  }

  _weeks(width) {
    const t = this._t;
    const { weeks, end, median_week: current, median_previous_week: previous } = this._report;
    if (!weeks[0]) return `<div class="notice">${t.noHistory}</div>`;
    let lead = "";
    if (weeks[0].reliable && weeks[1]?.reliable) {
      const minutes = Math.round(((weeks[0].ranges[2] - weeks[1].ranges[2]) * 14.4) / 5) * 5;
      const size = Math.abs(minutes);
      const length = size >= 60 ? `${Math.floor(size / 60)}${NBSP}h${size % 60 ? `${NBSP}${String(size % 60).padStart(2, "0")}` : ""}` : `${size}${NBSP}min`;
      lead = `<div><div class="lead">${minutes ? fill(minutes > 0 ? t.more : t.less, length) : t.same}</div><div class="muted">${t.vsWeek}</div></div>`;
    } else lead = `<div class="notice">${fill(t.collecting, this._percent(weeks[0].coverage))}</div>`;
    const short = (seconds) => this._date(new Date(seconds * 1000), { day: "numeric", month: "short" });
    const rows = weeks
      .map((week, index) => {
        if (!week) return "";
        const stop = end - index * 604800;
        const shares = wholePercents(week.ranges);
        return `<div><div class="week"><span class="${index ? "muted" : "strong"}">${short(stop - 604800 + 86400)} – ${short(stop - 300)}</span><span class="muted">${t.avg} ${this._glucose(week.mean)}</span><span class="muted">${t.cv} ${this._percent(week.cv)}</span><span class="strong">${this._percent(shares[2])}</span></div>${this._bar(shares, index > 0)}</div>`;
      })
      .join("");
    const height = 170;
    const left = this._mmol ? 34 : 28;
    const top = Math.max(240, ...current.filter((g) => g != null), ...previous.filter((g) => g != null));
    const X = (index) => left + ((width - left - 8) * index) / 48;
    const Y = (g) => 6 + 146 * (1 - (Math.min(top, Math.max(50, g)) - 50) / (top - 50));
    let svg = `<svg viewBox="0 0 ${width} ${height}" height="${height}" role="img" aria-label="${t.medianDay}"><rect x="${left}" y="${Y(180)}" width="${width - left - 8}" height="${Y(70) - Y(180)}" fill="var(--ll-band)"/>`;
    for (const g of [70, 180]) svg += `<text x="${left - 6}" y="${Y(g) + 4}" text-anchor="end">${this._glucose(g)}</text>`;
    svg += this._hourAxis(X, height, 12);
    if (previous.some((g) => g != null)) svg += this._line(previous, X, Y, 'stroke="var(--ll-muted)" stroke-width="2" stroke-dasharray="2 5"');
    svg += `${this._line(current, X, Y, 'stroke="var(--ll-in-range)" stroke-width="3"')}</svg>`;
    return `${lead}<div class="stack" style="gap: 14px">${rows}</div><div class="tight"><div class="strong">${t.medianDay}</div>${svg}<div class="key muted"><span><i></i>${t.last7}</span><span><i class="dots"></i>${t.prev7}</span></div></div>`;
  }

  _hourAxis(X, height, step) {
    let out = "";
    for (let half = 0; half <= 48; half += step)
      out += `<text x="${X(half)}" y="${height - 3}" text-anchor="${half === 0 ? "start" : half === 48 ? "end" : "middle"}">${half / 2}${NBSP}h</text>`;
    return out;
  }

  /** Smooth across midnight and leave gaps where nothing was measured. */
  _smooth(values) {
    const out = values.map((value, index) => {
      if (value == null) return null;
      const before = values[(index + 47) % 48] ?? value;
      const after = values[(index + 1) % 48] ?? value;
      return (before + 2 * value + after) / 4;
    });
    return [...out, out[0]];
  }
  _line(values, X, Y, style) {
    const runs = [[]];
    this._smooth(values).forEach((g, index) => (g == null ? runs.push([]) : runs[runs.length - 1].push(`${X(index).toFixed(1)},${Y(g).toFixed(1)}`)));
    return runs
      .filter((run) => run.length > 1)
      .map((run) => `<polyline points="${run.join(" ")}" fill="none" ${style} stroke-linejoin="round" stroke-linecap="round"/>`)
      .join("");
  }
  _area(low, high, X, Y, color) {
    const lows = this._smooth(low);
    const highs = this._smooth(high);
    let out = "";
    let run = [];
    const flush = () => {
      if (run.length > 1)
        out += `<polygon points="${run.map((i) => `${X(i).toFixed(1)},${Y(highs[i]).toFixed(1)}`).join(" ")} ${run
          .slice()
          .reverse()
          .map((i) => `${X(i).toFixed(1)},${Y(lows[i]).toFixed(1)}`)
          .join(" ")}" fill="${color}"/>`;
      run = [];
    };
    for (let index = 0; index <= 48; index += 1) lows[index] == null ? flush() : run.push(index);
    flush();
    return out;
  }

  _reportView(width) {
    const t = this._t;
    const { last_14d: now, previous_14d: before, profile, days, lab, end } = this._report;
    if (!now) return `<div class="notice">${t.noHistory}</div>`;
    const compare = now.reliable && before?.reliable;
    const metric = (label, value, detail) => `<div><div class="muted">${label}</div><div class="figure">${value}</div><div class="small">${detail}</div></div>`;
    const labDate = lab?.date && this._date(new Date(`${lab.date}T12:00:00Z`), { day: "numeric", month: "short", year: "numeric" });
    const metrics = [
      metric(t.gmi, now.reliable ? `${this._number(now.gmi, 1)}${NBSP}%` : "–", !now.reliable ? t.unavailable : compare ? fill(t.vs14, this._signed(now.gmi - before.gmi, (v) => this._number(v, 1))) : ""),
      metric(t.lab, lab ? `${this._number(lab.value, 1)}${NBSP}%` : "–", lab ? (labDate ? fill(t.labDate, labDate) : "") : t.labMissing),
      metric(t.meanGlucose, this._glucose(now.mean), compare ? fill(t.vs14, this._signed(now.mean - before.mean, (v) => this._glucose(v))) : this._unit),
      metric(t.variability, this._percent(now.cv), t.cvTarget),
      metric(t.coverage, this._percent(now.coverage), t.coverageTarget),
    ].join("");

    const raw = now.ranges;
    const shares = wholePercents(raw);
    const goals = [
      [t.ranges[4], `> ${this._glucose(250)}`, shares[4], raw[4] < 5, "< 5 %", 4],
      [t.high, `> ${this._glucose(180)}`, shares[3] + shares[4], raw[3] + raw[4] < 25, "< 25 %", 3],
      [t.ranges[2], `${this._glucose(70)}–${this._glucose(180)}`, shares[2], raw[2] > 70, "> 70 %", 2],
      [t.low, `< ${this._glucose(70)}`, shares[0] + shares[1], raw[0] + raw[1] < 4, "< 4 %", 1],
      [t.ranges[0], `< ${this._glucose(54)}`, shares[0], raw[0] < 1, "< 1 %", 0],
    ]
      .map(([name, bound, share, met, goal, index]) => `<li><div><div class="label"><i style="background: var(${RANGE_VARS[index]})"></i>${name}</div><div class="small">${bound} ${this._unit}</div></div><div class="result"><b>${this._percent(share)}</b><span class="${now.reliable ? (met ? "met" : "miss") : "small"}">${now.reliable && met ? t.met : t.goal} ${goal}</span></div></li>`)
      .join("");
    const column = [4, 3, 2, 1, 0].map((index) => (shares[index] ? `<i style="flex: ${shares[index]} 1 0; background: var(${RANGE_VARS[index]})"></i>` : "")).join("");

    const chartWidth = width >= 700 ? width - 312 : width;
    const height = 300;
    const left = 34;
    const X = (index) => left + ((chartWidth - left - 8) * index) / 48;
    const top = Math.max(300, ...profile[4].filter((g) => g != null));
    const Y = (g) => 8 + 266 * (1 - (Math.min(top, Math.max(40, g)) - 40) / (top - 40));
    let svg = `<svg viewBox="0 0 ${chartWidth} ${height}" height="${height}" role="img" aria-label="${t.title14}">${this._area(profile[0], profile[4], X, Y, "var(--ll-wide)")}${this._area(profile[1], profile[3], X, Y, "var(--ll-narrow)")}`;
    for (const g of [70, 180]) svg += `<line x1="${left}" x2="${chartWidth - 8}" y1="${Y(g)}" y2="${Y(g)}" stroke="var(--ll-good)" stroke-width="1.5"/>`;
    for (const g of [54, 70, 180, 250]) svg += `<text x="${left - 6}" y="${Y(g) + 4}" text-anchor="end">${this._glucose(g)}</text>`;
    svg += `${this._line(profile[2], X, Y, 'stroke="var(--ll-ink)" stroke-width="3"')}${this._hourAxis(X, height, chartWidth > 420 ? 6 : 12)}</svg>`;

    const columns = width >= 700 ? 7 : Math.floor((width + 12) / 100);
    const dayWidth = Math.floor((width - 12 * (columns - 1)) / columns);
    const daily = days
      .filter((day) => day.in_range != null)
      .map((day) => {
        const date = this._date(new Date(`${day.date}T12:00:00Z`), { weekday: "short", day: "numeric", timeZone: "UTC" });
        return `<div><div class="row small" style="gap: 4px"><span>${date}</span><b style="color: var(--ll-ink); font-weight: 500">${this._percent(day.in_range)}</b></div>${this._curve(day.values, { width: dayWidth, height: 44, to: 300, top: 2, bottom: 2, stroke: 1.8, axis: false, tip: false, label: date })}</div>`;
      })
      .join("");
    const range = `${this._date(new Date((end - 1209600) * 1000), { day: "numeric", month: "short" })} – ${this._date(new Date(end * 1000), { day: "numeric", month: "short", year: "numeric" })}`;
    return `<div class="row"><span class="lead">${t.title14}</span><span class="muted side">${range}, ${this._unit}</span></div>
      ${now.reliable ? "" : `<div class="notice">${fill(t.collecting, this._percent(now.coverage))}</div>`}
      <div class="metrics">${metrics}</div>
      <div class="body"><div class="goals"><div class="column" aria-hidden="true">${column}</div><ul>${goals}</ul></div>
      <div class="tight">${svg}<div class="key muted"><span><i style="background: var(--ll-ink)"></i>${t.median}</span><span><i class="box" style="background: var(--ll-narrow)"></i>${t.half}</span><span><i class="box" style="background: var(--ll-wide)"></i>${t.most}</span></div></div></div>
      ${daily ? `<div class="tight rule"><div class="strong">${t.daily}</div><div class="days">${daily}</div></div>` : ""}
      <div class="muted">${t.note}</div>`;
  }

  // --- rendering --------------------------------------------------------

  _render() {
    if (!this._hass || !this._config) return;
    if (!this.shadowRoot) {
      this.attachShadow({ mode: "open" });
      this.shadowRoot.innerHTML = `<style>${STYLE}</style><ha-card><div class="stack"></div></ha-card>`;
      this._card = this.shadowRoot.querySelector("ha-card");
      this._content = this._card.firstElementChild;
      this._content.addEventListener("click", (event) => {
        const tab = event.target.closest("[data-tab]");
        if (tab) this._select(tab.dataset.tab);
      });
      this._content.addEventListener("keydown", (event) => this._keys(event));
      this._content.addEventListener("pointermove", (event) => this._point(event));
      this._content.addEventListener("pointerleave", () => this._hideTip());
      this._content.addEventListener("focusout", () => this._hideTip());
    }
    this._card.classList.toggle("dark", Boolean(this._hass.themes?.darkMode));
    this._width = Math.round(this._card.clientWidth);
    const width = Math.max(240, (this._width || 400) - 40);
    this._content.innerHTML = this._markup(width);
    this._cursor = undefined;
  }

  _markup(width) {
    const t = this._t;
    const { entity, title } = this._config;
    if (!entity) return `<div class="notice">${t.noEntity}</div>`;
    if (!this._hass.states[entity]) return `<div class="notice">${fill(t.notFound, escapeHtml(entity))}</div>`;
    if (!this._report) return this._error ? `<div class="notice">${fill(t.error, escapeHtml(this._error))}</div>` : "";
    const view = this.constructor.view;
    const heading = title ? `<div class="name">${escapeHtml(title)}</div>` : "";
    const views = { day: () => this._day(width), weeks: () => this._weeks(width), report: () => this._reportView(width) };
    if (view === "compact") return heading + this._compact(width);
    if (view === "report") return heading + this._reportView(width);
    if (view !== "full") return heading + this._head() + views[view]();
    const tabs = Object.entries(t.tabs)
      .map(([key, label]) => `<button type="button" role="tab" data-tab="${key}" aria-selected="${key === this._tab}" tabindex="${key === this._tab ? 0 : -1}">${label}</button>`)
      .join("");
    return `${heading}${this._head()}<div class="tabs" role="tablist">${tabs}</div><div class="stack" role="tabpanel">${views[this._tab]()}</div>`;
  }

  _select(tab) {
    this._tab = tab;
    this._render();
    this._content.querySelector(`[data-tab="${tab}"]`)?.focus();
  }

  _keys(event) {
    const step = { ArrowLeft: -1, ArrowRight: 1 }[event.key];
    if (!step) return;
    if (event.target.closest("[data-tab]")) {
      const tabs = Object.keys(TEXT.en.tabs);
      this._select(tabs[(tabs.indexOf(this._tab) + step + tabs.length) % tabs.length]);
    } else if (event.target.closest(".chart")) {
      event.preventDefault();
      const size = this._scrub.values.length;
      this._show(Math.min(size - 1, Math.max(0, (this._cursor ?? size - 1) + step)));
    }
  }

  _point(event) {
    const chart = event.target.closest?.(".chart");
    if (!chart) return this._hideTip();
    const box = chart.getBoundingClientRect();
    const { values, left, right } = this._scrub;
    const share = (event.clientX - box.left - left) / (box.width - left - right);
    this._show(Math.min(values.length - 1, Math.max(0, Math.round(share * (values.length - 1)))));
  }

  _show(index) {
    const chart = this._content.querySelector(".chart");
    if (!chart) return;
    this._cursor = index;
    const { values, left, right } = this._scrub;
    const width = chart.clientWidth;
    const x = left + ((width - left - right) * index) / (values.length - 1);
    const line = chart.querySelector(".cursor");
    line.setAttribute("x1", x);
    line.setAttribute("x2", x);
    line.setAttribute("visibility", "visible");
    const tip = chart.querySelector(".tip");
    const time = this._time(this._report.end - (values.length - index) * 300);
    tip.textContent = `${time}  ${values[index] == null ? "–" : `${this._glucose(values[index])} ${this._unit}`}`;
    tip.hidden = false;
    tip.style.left = `${Math.min(width - tip.offsetWidth, Math.max(0, x - tip.offsetWidth / 2))}px`;
  }

  _hideTip() {
    this._cursor = undefined;
    const chart = this._content?.querySelector(".chart");
    if (!chart) return;
    chart.querySelector(".cursor")?.setAttribute("visibility", "hidden");
    chart.querySelector(".tip").hidden = true;
  }
}

const CARDS = { full: "librelink-card", compact: "librelink-compact-card", day: "librelink-day-card", weeks: "librelink-weeks-card", report: "librelink-report-card" };
window.customCards = window.customCards || [];
for (const [view, tag] of Object.entries(CARDS)) {
  if (customElements.get(tag)) continue;
  customElements.define(tag, class extends LibreLinkCard { static view = view; });
  const [name, description] = TEXT[language()].cards[view];
  window.customCards.push({
    type: tag,
    name,
    description,
    preview: true,
    documentationURL: "https://github.com/gillesvs/librelink#dashboard-cards",
  });
}
