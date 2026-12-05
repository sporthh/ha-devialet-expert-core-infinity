// SPDX-License-Identifier: MIT
/* Devialet Control Card 1.3.6 — standalone Home Assistant custom card. */
(() => {
  "use strict";
  const VERSION = "1.3.6";
  const known = (entity) => entity && !["unknown", "unavailable", ""].includes(entity.state);
  const numeric = (value) => (typeof value === "number" || (typeof value === "string" && value.trim() !== ""))
    && Number.isFinite(Number(value)) ? Number(value) : null;
  const slotOf = (value) => {
    const match = typeof value === "string" && value.match(/^\s*(\d+)\s*:/);
    return match ? Number(match[1]) : null;
  };
  const TEXT = {
  "en": {
    "sample_preview": "Example preview · no amplifier connected",
    "starting_short": "Starting …",
    "starting": "Amplifier starting … this usually takes about 10 seconds. Waiting for device feedback.",
    "invalid_entity": "Devialet card: {field} must reference a {domain} entity.",
    "invalid_sources": "Devialet card: inputs need unique slots from 0 to 14 and a name.",
    "input": "INPUT",
    "input_label": "Input",
    "volume": "VOLUME",
    "volume_label": "Volume in decibels",
    "observed_volume": "Reported volume",
    "set_volume": "Set volume",
    "target": "Target: {value} · apply on release",
    "on": "On",
    "standby": "Standby",
    "unavailable": "Status unavailable",
    "turn_off": "Switch to standby",
    "turn_on": "Turn on",
    "wake": "Wake",
    "select_source": "Switch to {name}",
    "source_blocked": "Input not enabled in the integration",
    "maximum": "{value} max.",
    "waiting": "Waiting for confirmation from the amplifier …",
    "live": "Live device status · volume in {step} steps",
    "standby_hint": "In standby · press Power to turn on",
    "volume_unavailable": "Volume control unavailable",
    "wake_hint": "No fresh status · Power sends a wake command",
    "check_status": "Check entities and device status",
    "missing_entities": "Select an entity or check its ID: {entities}",
    "action_failed": "Action failed.",
    "editor_note": "Entities are detected automatically when available. You can override them below. Select the input buttons individually; columns only changes their layout.",
    "field_name": "Title",
    "field_subtitle": "Subtitle",
    "field_power_entity": "Power (switch)",
    "field_source_entity": "Input (select)",
    "field_volume_entity": "Volume dB (number)",
    "field_observed_source_entity": "Reported input (sensor, optional)",
    "field_observed_volume_entity": "Reported volume (sensor, optional)",
    "field_wake_entity": "Wake (button, optional)",
    "description": "Power, input buttons and a dB slider with observed device status.",
    "field_source_slots": "Inputs shown on this card",
    "source_slots_help": "Leave empty to show all inputs enabled in the integration. A selection only filters this card; it does not enable commands. Names come from the device.",
    "field_columns": "Input columns (1–6)",
    "columns_help": "Maximum columns on a wide card (default: 4). Narrow cards use at most three columns.",
    "source_slot": "Input {slot}",
    "invalid_layout": "Devialet card: select unique input numbers 0–14 and an integer column count from 1 to 6."
  },
  "de": {
    "sample_preview": "Beispielvorschau · kein Verstärker verbunden",
    "starting_short": "Startet …",
    "starting": "Verstärker startet … das dauert normalerweise etwa 10 Sekunden. Warte auf die Geräterückmeldung.",
    "invalid_entity": "Devialet-Karte: {field} muss eine {domain}-Entität enthalten.",
    "invalid_sources": "Devialet-Karte: Quellen benötigen eindeutige Slots 0–14 und einen Namen.",
    "input": "EINGANG",
    "input_label": "Eingang",
    "volume": "LAUTSTÄRKE",
    "volume_label": "Lautstärke in Dezibel",
    "observed_volume": "Gemeldete Lautstärke",
    "set_volume": "Lautstärke einstellen",
    "target": "Ziel: {value} · beim Loslassen übernehmen",
    "on": "Eingeschaltet",
    "standby": "Standby",
    "unavailable": "Status nicht verfügbar",
    "turn_off": "In Standby schalten",
    "turn_on": "Einschalten",
    "wake": "Aufwecken",
    "select_source": "Zu {name} wechseln",
    "source_blocked": "Quelle in der Integration nicht freigegeben",
    "maximum": "{value} max.",
    "waiting": "Bestätigung vom Verstärker abwarten …",
    "live": "Gerätestatus live · Lautstärke in {step}-Schritten",
    "standby_hint": "Im Standby · zum Einschalten Power drücken",
    "volume_unavailable": "Lautstärkesteuerung nicht verfügbar",
    "wake_hint": "Kein frischer Status · Power sendet einen Aufweckbefehl",
    "check_status": "Entitäten und Gerätestatus prüfen",
    "missing_entities": "Entität auswählen oder ID prüfen: {entities}",
    "action_failed": "Aktion fehlgeschlagen.",
    "editor_note": "Entitäten werden nach Möglichkeit automatisch zugeordnet und können unten geändert werden. Eingänge einzeln auswählen; die Spaltenzahl ändert nur die Anordnung.",
    "field_name": "Titel",
    "field_subtitle": "Untertitel",
    "field_power_entity": "Betrieb (Schalter)",
    "field_source_entity": "Eingang (Auswahl)",
    "field_volume_entity": "Lautstärke dB (Zahl)",
    "field_observed_source_entity": "Gemeldeter Eingang (Sensor, optional)",
    "field_observed_volume_entity": "Gemeldete Lautstärke (Sensor, optional)",
    "field_wake_entity": "Aufwecken (Knopf, optional)",
    "description": "Power, Quellentasten und dB-Regler mit beobachtetem Gerätestatus.",
    "field_source_slots": "Auf dieser Karte angezeigte Eingänge",
    "source_slots_help": "Leer lassen, um alle in der Integration freigegebenen Eingänge anzuzeigen. Die Auswahl filtert nur diese Karte und gibt keine Steuerbefehle frei. Namen stammen vom Gerät.",
    "field_columns": "Eingangsspalten (1–6)",
    "columns_help": "Maximale Spaltenzahl auf einer breiten Karte (Standard: 4). Schmale Karten verwenden höchstens drei Spalten.",
    "source_slot": "Eingang {slot}",
    "invalid_layout": "Devialet-Karte: eindeutige Eingangsnummern 0–14 und eine ganze Spaltenzahl von 1 bis 6 wählen."
  },
  "fr": {
    "sample_preview": "Aperçu d’exemple · aucun amplificateur connecté",
    "starting_short": "Démarrage …",
    "starting": "Démarrage de l’amplificateur … cela prend généralement environ 10 secondes. En attente de son état.",
    "invalid_entity": "Carte Devialet : {field} doit désigner une entité {domain}.",
    "invalid_sources": "Carte Devialet : chaque entrée doit avoir un numéro unique entre 0 et 14 et un nom.",
    "input": "ENTRÉE",
    "input_label": "Entrée",
    "volume": "VOLUME",
    "volume_label": "Volume en décibels",
    "observed_volume": "Volume signalé",
    "set_volume": "Régler le volume",
    "target": "Cible : {value} · appliquer au relâchement",
    "on": "Allumé",
    "standby": "En veille",
    "unavailable": "État indisponible",
    "turn_off": "Mettre en veille",
    "turn_on": "Allumer",
    "wake": "Réveiller",
    "select_source": "Passer à {name}",
    "source_blocked": "Entrée non autorisée dans l’intégration",
    "maximum": "{value} max.",
    "waiting": "En attente de la confirmation de l’amplificateur…",
    "live": "État de l’appareil en direct · volume par pas de {step}",
    "standby_hint": "En veille · appuyer sur Power pour allumer",
    "volume_unavailable": "Réglage du volume indisponible",
    "wake_hint": "Aucun état récent · Power envoie une commande de réveil",
    "check_status": "Vérifier les entités et l’état de l’appareil",
    "missing_entities": "Sélectionner une entité ou vérifier son identifiant : {entities}",
    "action_failed": "Échec de l’action.",
    "editor_note": "Les entités sont détectées automatiquement si possible et restent modifiables. Sélectionnez les entrées individuellement ; les colonnes changent uniquement la disposition.",
    "field_name": "Titre",
    "field_subtitle": "Sous-titre",
    "field_power_entity": "Alimentation (interrupteur)",
    "field_source_entity": "Entrée (sélecteur)",
    "field_volume_entity": "Volume dB (nombre)",
    "field_observed_source_entity": "Entrée signalée (capteur, facultatif)",
    "field_observed_volume_entity": "Volume signalé (capteur, facultatif)",
    "field_wake_entity": "Réveil (bouton, facultatif)",
    "description": "Alimentation, boutons d’entrée et curseur en dB avec retour d’état de l’appareil.",
    "field_source_slots": "Entrées affichées sur cette carte",
    "source_slots_help": "Laisser vide pour afficher toutes les entrées autorisées dans l’intégration. La sélection filtre uniquement cette carte et n’autorise aucune commande. Les noms proviennent de l’appareil.",
    "field_columns": "Colonnes d’entrées (1–6)",
    "columns_help": "Nombre maximal de colonnes sur une carte large (par défaut : 4). Les cartes étroites utilisent au maximum trois colonnes.",
    "source_slot": "Entrée {slot}",
    "invalid_layout": "Carte Devialet : sélectionner des numéros d’entrée uniques de 0 à 14 et un nombre entier de colonnes de 1 à 6."
  }
};
  const language = hass => {
    const requested = hass?.language || hass?.locale?.language || "en";
    const base = String(requested).toLowerCase().split(/[-_]/)[0];
    return Object.hasOwn(TEXT, base) ? base : "en";
  };
  const translate = (hass, key, values = {}) =>
    (TEXT[language(hass)][key] ?? TEXT.en[key] ?? key)
      .replace(/\{(\w+)\}/g, (match, name) => String(values[name] ?? match));
  const dbText = (value, hass) => {
    if (value === null) return "—";
    const format = hass?.locale?.number_format;
    const formats = {comma_decimal:"en-US", decimal_comma:"de-DE", space_comma:"fr-FR", quote_decimal:"de-CH", none:"en-US"};
    const locale = format === "system" ? undefined : formats[format] || hass?.locale?.language || hass?.language || "en";
    const options = {minimumFractionDigits:1, maximumFractionDigits:1, useGrouping:false};
    let number;
    try { number = new Intl.NumberFormat(locale, options).format(value); }
    catch { number = new Intl.NumberFormat("en", options).format(value); }
    return `${number.replace("-", "−")} dB`;
  };
  const updateDescription = hass => {
    const entry = window.customCards?.find(card => card.type === "devialet-control-card");
    if (entry) entry.description = translate(hass, "description");
  };

  const selectedSlots = config => (config.source_slots ?? config.sources?.map(source => source.slot) ?? []).map(String);
  const enabledSources = (hass, config) => {
    const options = hass?.states?.[config.source_entity]?.attributes?.options;
    const seen = new Set();
    return (Array.isArray(options) ? options : []).flatMap(option => {
      const slot = slotOf(option);
      if (slot === null || slot > 14 || seen.has(slot)) return [];
      seen.add(slot);
      const name = option.replace(/^\s*\d+\s*:\s*/, "");
      const icon = /roon/i.test(name) ? "mdi:music-note" : /phono/i.test(name) ? "mdi:record-player"
        : /^tv$/i.test(name) ? "mdi:television" : "mdi:audio-input-stereo-minijack";
      return [{slot, name, icon}];
    });
  };
  const sourceChoices = (hass, config) => {
    const choices = new Map((config.sources || []).map(source => [source.slot, source]));
    const reported = hass?.states?.[config.observed_source_entity]?.attributes?.reported_channels || {};
    for (const [key, name] of Object.entries(reported)) {
      const slot = Number(key);
      if (Number.isInteger(slot) && slot >= 0 && slot < 15 && typeof name === "string") choices.set(slot, {slot, name});
    }
    for (const source of enabledSources(hass, config)) choices.set(source.slot, source);
    for (const key of selectedSlots(config)) {
      const slot = Number(key);
      if (!choices.has(slot)) choices.set(slot, {slot, name:translate(hass,"source_slot",{slot}), fallback:true});
    }
    return [...choices.values()].sort((a,b) => a.slot-b.slot);
  };

  // Explicit integration metadata survives translated and user-renamed entity IDs.
  const autoEntities = (hass, config = {}) => {
    const roles = {power_entity:'power', source_entity:'source', volume_entity:'volume_db',
      observed_source_entity:'observed_source', observed_volume_entity:'observed_volume', wake_entity:'wake'};
    const entries = Object.entries(hass?.states || {}).filter(([,state]) => state.attributes?.devialet_device);
    const anchors = Object.keys(roles).map(key => hass?.states?.[config[key]]?.attributes?.devialet_device).filter(Boolean);
    const devices = [...new Set(entries.map(([,state]) => state.attributes.devialet_device))];
    const device = anchors[0] || (devices.length === 1 ? devices[0] : null);
    const result = {...config};
    if (!device || anchors.some(anchor => anchor !== device)) return result;
    for (const [key, role] of Object.entries(roles)) {
      if (result[key] && !result[key].endsWith('.entitaet_waehlen')) continue;
      const matches = entries.filter(([,state]) => state.attributes.devialet_device === device && state.attributes.devialet_role === role);
      if (matches.length === 1) result[key] = matches[0][0];
    }
    return result;
  };

  class DevialetControlCard extends HTMLElement {
    static getConfigElement() { return document.createElement("devialet-control-card-editor"); }
    static getStubConfig(hass) {
      return autoEntities(hass, { type: "custom:devialet-control-card", name: "Devialet Expert",
        power_entity: "switch.entitaet_waehlen", source_entity: "select.entitaet_waehlen", volume_entity: "number.entitaet_waehlen" });
    }
    set preview(value) { this._isPreview = Boolean(value); this._refresh(); }

    constructor() {
      super();
      this.attachShadow({ mode: "open" });
      this._busy = false;
      this._dragging = false;
      this._error = "";
      this._genericError = false;
      customElements.whenDefined('ha-control-slider').then(() => {
        if (this._q && !this._dragging) this._installSlider();
      });
    }

    setConfig(config) {
      for (const [key, domain] of [["power_entity", "switch"], ["source_entity", "select"], ["volume_entity", "number"]]) {
        if (typeof config[key] !== "string" || !config[key].startsWith(`${domain}.`))
          throw new Error(this._t("invalid_entity", {field:key, domain}));
      }
      const sources = config.sources ?? [];
      if (!Array.isArray(sources) || sources.length > 15
        || sources.some(s => !Number.isInteger(s.slot) || s.slot < 0 || s.slot > 14 || typeof s.name !== "string" || !s.name.trim())
        || new Set(sources.map(s => s.slot)).size !== sources.length)
        throw new Error(this._t("invalid_sources"));
      const sourceSlots = config.source_slots ?? [];
      const validSlot = slot => (typeof slot === "number" || typeof slot === "string")
        && /^([0-9]|1[0-4])$/.test(String(slot));
      if (!Array.isArray(sourceSlots) || sourceSlots.some(slot => !validSlot(slot))
        || new Set(sourceSlots.map(String)).size !== sourceSlots.length
        || (config.columns !== undefined && (!Number.isInteger(config.columns) || config.columns < 1 || config.columns > 6)))
        throw new Error(this._t("invalid_layout"));
      for (const [key, domain] of [["wake_entity", "button"], ["observed_volume_entity", "sensor"], ["observed_source_entity", "sensor"]]) {
        if (config[key] && (typeof config[key] !== "string" || !config[key].startsWith(`${domain}.`)))
          throw new Error(this._t("invalid_entity", {field:key, domain}));
      }
      this._config = { name: "Devialet Expert", subtitle: "CORE INFINITY", ...config, sources, source_slots:sourceSlots.map(String) };
      this._build();
      this._refresh();
    }

    set hass(value) {
      this._hass = value;
      updateDescription(value);
      if (this._config) this._config = autoEntities(value, this._config);
      this._refresh();
    }

    _t(key, values) { return translate(this._hass, key, values); }
    _db(value) { return dbText(value, this._hass); }

    getCardSize() {
      const height = this.getBoundingClientRect().height;
      return height ? Math.ceil(height / 50) : 7 + Math.max(0, Math.ceil((this._sources?.length || 0) / (this._config?.columns || 4)) - 1) * 2;
    }
    getGridOptions() { return { columns: 12, min_columns: 6, rows: "auto" }; }

    _sourceDefinitions() {
      const candidates = this._sampleOnly() ? [0,1,2].map(slot=>({slot,name:this._t("source_slot",{slot:slot+1})}))
        : this._config.sources.length ? this._config.sources : enabledSources(this._hass, this._config);
      const selected = this._config.source_slots;
      if (!selected.length) return candidates;
      this._sourceNames = this._sourceNames || new Map();
      for (const source of sourceChoices(this._hass, this._config)) if (!source.fallback) this._sourceNames.set(source.slot, source);
      return selected.map(key => {
        const slot = Number(key);
        return candidates.find(source => source.slot === slot) || this._sourceNames.get(slot)
          || {slot, name:this._t("source_slot", {slot})};
      });
    }

    _renderSources() {
      const definitions = this._sourceDefinitions();
      const key = JSON.stringify(definitions);
      if (key === this._sourceKey) return;
      this._sourceKey = key;
      this._sources = definitions;
      const sources = this._q(".sources");
      sources.replaceChildren();
      const columns = Math.max(1, Math.min(definitions.length, this._config.columns || 4));
      sources.style.setProperty("--source-count", columns);
      sources.style.setProperty("--mobile-source-count", Math.min(columns, 3));
      for (const source of definitions) {
        const button = document.createElement("button");
        button.type = "button";
        button.className = "source";
        button.dataset.slot = source.slot;
        const icon = document.createElement("ha-icon");
        icon.setAttribute("icon", source.icon || "mdi:audio-input-stereo-minijack");
        const label = document.createElement("span");
        label.textContent = source.name;
        button.append(icon, label);
        button.addEventListener("click", () => this._selectSource(source.slot));
        sources.append(button);
      }
    }

    _build() {
      this.shadowRoot.innerHTML = `
        <style>
          :host { display:block; container-type:inline-size; --dc-accent:var(--primary-color,#168bcc); }
          * { box-sizing:border-box; }
          ha-card { display:block; position:relative; overflow:hidden; padding:24px; border-radius:26px;
            color:var(--primary-text-color,#202b34); border:1px solid var(--divider-color,#dce5eb);
            background:radial-gradient(ellipse at 0% 0%,color-mix(in srgb,var(--dc-accent) 9%,transparent),transparent 65%),var(--ha-card-background,var(--card-background-color,#fff));
            box-shadow:0 10px 32px rgb(20 45 65 / 5%); font-family:var(--paper-font-body1_-_font-family,Roboto,Arial,sans-serif); }
          header { display:flex; align-items:center; justify-content:space-between; gap:18px; }
          .eyebrow,.section-label { color:var(--secondary-text-color,#667784); font-size:11px; letter-spacing:.14em; font-weight:650; }
          .eyebrow { margin-bottom:7px; }
          h2 { margin:0; font-size:23px; line-height:1.25; font-weight:600; letter-spacing:-.03em; overflow-wrap:anywhere; }
          .status { margin-top:10px; display:flex; align-items:center; gap:7px; color:var(--secondary-text-color,#667784); font-size:13px; }
          .dot { height:7px; width:7px; border-radius:50%; flex:none; background:var(--disabled-text-color,#9ba7af); }
          .dot.on { background:var(--dc-accent); box-shadow:0 0 0 4px color-mix(in srgb,var(--dc-accent) 10%,transparent); }
          button { font:inherit; cursor:pointer; -webkit-tap-highlight-color:transparent; color:inherit; }
          button:focus-visible,input:focus-visible { outline:3px solid var(--dc-accent); outline-offset:4px; }
          button:disabled { cursor:default; opacity:.42; }
          .power { flex:none; width:58px; height:58px; padding:0; display:grid; place-items:center; border-radius:50%;
            border:1px solid var(--divider-color,#dae3e9); background:var(--secondary-background-color,#f3f6f8); transition:background .18s,border-color .18s; }
          .power.on { color:var(--dc-accent); border-color:color-mix(in srgb,var(--dc-accent) 35%,transparent); background:color-mix(in srgb,var(--dc-accent) 12%,var(--ha-card-background,var(--card-background-color,#fff))); }
          .power ha-icon { --mdc-icon-size:26px; width:26px; height:26px; }
          .source-section { margin-top:26px; }
          .sources { display:grid; grid-template-columns:repeat(var(--source-count,3),minmax(0,1fr)); gap:9px; margin-top:11px; }
          .source { position:relative; min-height:80px; padding:13px 6px 12px; border:1px solid var(--divider-color,#dfe6eb); border-radius:17px;
            background:var(--ha-card-background,var(--card-background-color,#fff)); display:flex; flex-direction:column; align-items:center; justify-content:center; gap:7px;
            color:var(--secondary-text-color,#60727f); transition:background .15s,border-color .15s; }
          .source ha-icon { --mdc-icon-size:24px; width:24px; height:24px; }
          .source span { overflow-wrap:anywhere; max-width:100%; min-width:0; font-size:13px; font-weight:550; text-align:center; line-height:1.25; }
          .source.active { border-color:color-mix(in srgb,var(--dc-accent) 40%,transparent); background:color-mix(in srgb,var(--dc-accent) 11%,var(--ha-card-background,var(--card-background-color,#fff))); color:var(--dc-accent); }
          .source.active::after { content:""; position:absolute; top:8px; right:9px; width:5px; height:5px; border-radius:50%; background:currentColor; }
          .volume-section { margin-top:26px; }
          .volume-heading { display:flex; align-items:center; justify-content:space-between; gap:12px; }
          .reading { font-size:28px; font-weight:550; letter-spacing:-.05em; font-variant-numeric:tabular-nums; white-space:nowrap; }
          .range-wrap { display:flex; align-items:center; width:100%; min-height:44px; margin-top:6px; }
          ha-control-slider { width:100%; min-width:0; --control-slider-color:var(--dc-accent); --control-slider-thickness:44px; --control-slider-border-radius:14px; }
          input[type=range] { --fill:0%; appearance:none; -webkit-appearance:none; width:100%; height:44px; margin:4px 0 10px; border:0; border-radius:14px;
            background:linear-gradient(to right,var(--dc-accent) 0%,var(--dc-accent) var(--fill),color-mix(in srgb,var(--dc-accent) 20%,transparent) var(--fill),color-mix(in srgb,var(--dc-accent) 20%,transparent) 100%); cursor:pointer; touch-action:pan-y; }
          input[type=range]::-webkit-slider-thumb { appearance:none; width:6px; height:24px; border:0; border-radius:4px; background:white; }
          input[type=range]::-moz-range-thumb { width:6px; height:24px; border:0; border-radius:4px; background:white; }
          input:disabled { opacity:.35; cursor:default; }
          .limits { display:flex; justify-content:space-between; gap:12px; color:var(--secondary-text-color,#71818d); font-size:11px; font-variant-numeric:tabular-nums; }
          .notice { margin-top:13px; min-height:17px; color:var(--secondary-text-color,#71818d); font-size:12px; line-height:1.4; }
          .notice.error { color:var(--error-color,#c43b3b); }
          @container (max-width:360px) { ha-card { padding:19px; } h2 { font-size:20px; } .power { width:52px; height:52px; } .reading { font-size:25px; } .sources { gap:7px; grid-template-columns:repeat(var(--mobile-source-count,3),minmax(0,1fr)); } .source span { font-size:12px; } }
          @media (prefers-reduced-motion:reduce) { button { transition:none !important; } }
        </style>
        <ha-card>
          <header><div><div class="eyebrow"></div><h2></h2><div class="status"><span class="dot"></span><span id="status"></span></div></div>
          <button class="power" type="button"><ha-icon icon="mdi:power"></ha-icon></button></header>
          <section class="source-section"><div class="section-label"></div><div class="sources"></div></section>
          <section class="volume-section">
            <div class="volume-heading"><span class="section-label"></span><output class="reading"></output></div>
            <div class="range-wrap"><input type="range"></div>
            <div class="limits"><span id="minimum"></span><span id="maximum"></span></div>
          </section><div class="notice" role="status" aria-live="polite"></div>
        </ha-card>`;
      this._range = null;
      this._q = s => this.shadowRoot.querySelector(s);
      this._applyLabels();
      this._q("h2").textContent = this._config.name;
      this._q(".eyebrow").textContent = this._config.subtitle;
      this._sourceKey = null;
      this._renderSources();
      this._q(".power").addEventListener("click", () => this._togglePower());
      this._installSlider();
    }

    _installSlider() {
      const native = Boolean(customElements.get('ha-control-slider'));
      if (this._range && this._range.isConnected && this._nativeSlider === native) return;
      this._nativeSlider = native;
      const range = this._range = document.createElement(native ? 'ha-control-slider' : 'input');
      if (!native) range.type = 'range';
      range.addEventListener(native ? 'slider-moved' : 'input', event => {
        event.stopPropagation();
        if (range.disabled) return;
        const value = numeric(native ? event.detail?.value : range.value);
        if (native && value === null) {
          // HA panend emits this before value-changed reads the slider's value.
          // Do not write the observed value back in the middle of that sequence.
          const ending = this._endingSlide = {};
          queueMicrotask(() => {
            if (this._endingSlide !== ending || this._range !== range) return;
            this._endingSlide = null;
            this._dragging = false;
            this._preview = null;
            this._refresh(); // A cancelled gesture has no following commit.
          });
          return;
        }
        this._endingSlide = null;
        this._dragging = value !== null;
        this._preview = value;
        if (this._dragging) {
          this._paintRange(value);
          this._notice(this._t('target', {value:this._db(value)}));
        } else this._refresh();
      });
      range.addEventListener(native ? 'value-changed' : 'change', event => {
        event.stopPropagation();
        if (range.disabled) return;
        this._endingSlide = null;
        this._dragging = false;
        this._preview = null;
        this._setVolume(numeric(native ? event.detail?.value : range.value));
        if (!this._nativeSlider && customElements.get('ha-control-slider')) this._installSlider();
      });
      range.addEventListener('pointercancel', () => {this._dragging=false;this._preview=null;this._refresh();});
      this._q('.range-wrap').replaceChildren(range);
      this._refresh();
    }

    _applyLabels() {
      this._q(".source-section").setAttribute("aria-label", this._t("input_label"));
      this._q(".source-section .section-label").textContent = this._t("input");
      this._q(".volume-section").setAttribute("aria-label", this._t("volume_label"));
      this._q(".volume-section .section-label").textContent = this._t("volume");
      this._q(".reading").setAttribute("aria-label", this._t("observed_volume"));
      if (this._range) this._range.setAttribute("aria-label", this._t("set_volume"));
      this.shadowRoot.host.lang = language(this._hass);
    }

    _sampleOnly() {
      return this._isPreview && this._config && !['power_entity','source_entity','volume_entity'].some(key => this._hass?.states?.[this._config[key]]);
    }
    _state(id) {
      if (!id) return undefined;
      if (!this._sampleOnly()) return this._hass?.states?.[id];
      if (id === this._config.power_entity) return {state:'on',attributes:{}};
      if (id === this._config.source_entity) return {state:'0: Input 1',attributes:{options:['0: Input 1','1: Input 2','2: Input 3']}};
      if (id === this._config.volume_entity) return {state:'-50',attributes:{min:-96,max:-30,step:.5}};
      return undefined;
    }
    _values() {
      const c = this._config;
      const power = this._state(c.power_entity);
      const select = this._state(c.source_entity);
      const volume = this._state(c.volume_entity);
      const observedSource = this._state(c.observed_source_entity);
      const observedVolume = this._state(c.observed_volume_entity);
      const rawSource = known(observedSource) ? observedSource.state : known(select) ? select.state : null;
      const slot = slotOf(rawSource);
      const name = this._sources.find(s => s.slot === slot)?.name || (rawSource ? rawSource.replace(/^\s*\d+\s*:\s*/, "") : "");
      const db = numeric(known(observedVolume) ? observedVolume.state : known(volume) ? volume.state : null);
      const minimum = numeric(volume?.attributes?.min);
      const maximum = numeric(volume?.attributes?.max);
      const step = numeric(volume?.attributes?.step) ?? .5;
      const on = power?.state === "on";
      const off = power?.state === "off";
      return { power, select, volume, slot, name, db, minimum, maximum, step, on, off,
        volumeReady: on && known(volume) && numeric(volume.state) !== null && minimum !== null && maximum !== null
          && minimum >= -96 && maximum <= 0 && minimum < maximum && step > 0,
        options: Array.isArray(select?.attributes?.options) ? select.attributes.options : [],
        wakeReady: Boolean(this._state(c.wake_entity)) && this._state(c.wake_entity).state !== "unavailable" };
    }

    _refresh() {
      if (!this._config || !this._hass || !this._q || !this._range) return;
      this._applyLabels();
      this._renderSources();
      const v = this._values();
      this._q(".dot").classList.toggle("on", v.on);
      this._q("#status").textContent = `${this._t(this._starting ? "starting_short" : v.on ? "on" : v.off ? "standby" : "unavailable")}${v.name ? ` · ${v.name}` : ""}`;
      const power = this._q(".power");
      power.classList.toggle("on", v.on);
      power.disabled = this._busy || (!v.on && !v.off && !v.wakeReady);
      power.setAttribute("aria-pressed", v.on || v.off ? String(v.on) : "mixed");
      power.setAttribute("aria-label", this._t(v.on ? "turn_off" : v.off ? "turn_on" : "wake"));
      power.title = power.getAttribute("aria-label");
      for (const button of this.shadowRoot.querySelectorAll(".source")) {
        const slot = Number(button.dataset.slot);
        const allowed = v.options.some(option => slotOf(option) === slot);
        button.classList.toggle("active", v.slot === slot);
        button.setAttribute("aria-pressed", String(v.slot === slot));
        button.disabled = this._busy || !v.on || !known(v.select) || !allowed;
        button.title = allowed ? this._t("select_source", {name:this._sources.find(s => s.slot === slot).name}) : this._t("source_blocked");
      }
      this._q(".reading").textContent = this._db(v.db);
      const range = this._range;
      range.disabled = this._busy || !v.volumeReady;
      range.min = v.minimum ?? -96;
      range.max = v.maximum ?? -30;
      range.step = v.step;
      if (this._nativeSlider) {
        range.label = this._t('set_volume');
        range.unit = 'dB';
        range.locale = this._hass.locale || {language:language(this._hass)};
        range.showHandle = true;
      }
      if (!this._dragging || !v.volumeReady) {
        this._dragging = false;
        range.value = this._nativeSlider ? (v.db ?? undefined) : String(v.db ?? v.minimum ?? -96);
        this._paintRange(numeric(range.value));
      }
      range.setAttribute("aria-valuetext", this._dragging ? this._db(this._preview) : this._db(v.db));
      this._q("#minimum").textContent = this._db(v.minimum);
      this._q("#maximum").textContent = v.maximum === null ? "—" : this._t("maximum", {value:this._db(v.maximum)});
      if (this._dragging) this._notice(this._t("target", {value:this._db(this._preview)}));
      else this._notice(this._error || (this._genericError ? this._t("action_failed") : this._t(this._busy ? (this._starting ? "starting" : "waiting") :
        v.on && v.volumeReady ? "live" : v.off ? "standby_hint" : v.on ? "volume_unavailable" :
        v.wakeReady ? "wake_hint" : "check_status", {step:this._db(.5)})), Boolean(this._error || this._genericError));
      const missing = [this._config.power_entity, this._config.source_entity, this._config.volume_entity].filter(id => !this._state(id));
      if (this._sampleOnly()) {
        this._notice(this._t("sample_preview"));
      }
      if (this._isPreview) for (const element of this.shadowRoot.querySelectorAll("button,input,ha-control-slider")) element.disabled = true;
      if (missing.length && !this._busy && !this._sampleOnly()) this._notice(this._t("missing_entities", {entities:missing.join(", ")}), true);
    }

    _notice(text, error = false) {
      this._q(".notice").textContent = text;
      this._q(".notice").classList.toggle("error", error);
    }

    _paintRange(value) {
      const range = this._range;
      if (this._nativeSlider) return;
      const min = Number(range.min), max = Number(range.max);
      const fill = max > min && value !== null ? Math.min(100, Math.max(0, (value - min) / (max - min) * 100)) : 0;
      range.style.setProperty("--fill", `${fill}%`);
    }

    async _call(domain, service, data) {
      if (this._busy || !this._hass || this._isPreview) return;
      this._starting = (domain === "switch" && service === "turn_on") || (domain === "button" && data.entity_id === this._config.wake_entity);
      this._busy = true;
      this._error = "";
      this._genericError = false;
      this._refresh();
      try { await this._hass.callService(domain, service, data); }
      catch (error) {
        this._error = error?.message || (typeof error === "string" && error) || "";
        this._genericError = !this._error;
      }
      finally { this._busy = false; this._starting = false; this._refresh(); }
    }

    _togglePower() {
      if (this._busy) return;
      const v = this._values();
      if (v.on) return this._call("switch", "turn_off", { entity_id: this._config.power_entity });
      if (v.off) return this._call("switch", "turn_on", { entity_id: this._config.power_entity });
      if (v.wakeReady) return this._call("button", "press", { entity_id: this._config.wake_entity });
    }

    _selectSource(slot) {
      const v = this._values();
      if (this._busy || !v.on || !known(v.select) || slot === v.slot) return;
      const option = v.options.find(option => slotOf(option) === slot);
      if (option) return this._call("select", "select_option", { entity_id: this._config.source_entity, option });
    }

    _setVolume(value) {
      const v = this._values();
      if (this._busy || !v.volumeReady || value === null || value < v.minimum || value > v.maximum || value * 2 !== Math.round(value * 2)) {
        this._refresh(); return;
      }
      if (value === v.db) { this._refresh(); return; }
      return this._call("number", "set_value", { entity_id: this._config.volume_entity, value });
    }
  }

  class DevialetControlCardEditor extends HTMLElement {
    constructor() { super(); this.attachShadow({ mode: "open" }); }
    setConfig(config) { this._config = config; this._render(); }
    set hass(value) { this._hass = value; updateDescription(value); this._render(); }
    _render() {
      if (!this._config || !this._hass) return;
      this._config = autoEntities(this._hass, this._config);
      if (!this._form) {
        const note = this._note = document.createElement("p");
        note.style.cssText = "color:var(--secondary-text-color);font-size:13px;line-height:1.5;margin:0 0 16px";
        this._form = document.createElement("ha-form");
        this._form.addEventListener("value-changed", event => {
          event.stopPropagation();
          const submitted = event.detail.value;
          const value = { ...this._config, ...submitted };
          if (Object.hasOwn(submitted, "source_slots")) {
            if (JSON.stringify(selectedSlots(this._config)) !== JSON.stringify(submitted.source_slots || [])) delete value.sources;
            if (!submitted.source_slots?.length) delete value.source_slots;
          }
          if (value.columns === null || value.columns === "") delete value.columns;
          for (const key of ["wake_entity", "observed_source_entity", "observed_volume_entity"])
            if (!value[key]) delete value[key];
          this._config = value;
          this.dispatchEvent(new CustomEvent("config-changed", { detail: { config: value }, bubbles: true, composed: true }));
        });
        this.shadowRoot.append(note, this._form);
      }
      const options = sourceChoices(this._hass, this._config).map(source => ({value:String(source.slot), label:`${source.slot}: ${source.name}`}));
      this._form.schema = [
          { name: "name", selector: { text: {} } },
          { name: "subtitle", selector: { text: {} } },
          ...[["power_entity", "switch"], ["source_entity", "select"], ["volume_entity", "number"],
              ["observed_source_entity", "sensor"], ["observed_volume_entity", "sensor"], ["wake_entity", "button"]]
            .map(([name, domain]) => ({ name, required: ["power_entity", "source_entity", "volume_entity"].includes(name), selector: { entity: { domain } } })),
          { name: "source_slots", selector: {select: {multiple:true, mode:"list", options}} },
          { name: "columns", selector: {number: {min:1, max:6, step:1, mode:"box"}} },
        ];
      this.lang = language(this._hass);
      this._note.textContent = translate(this._hass, "editor_note");
      this._form.computeLabel = field => translate(this._hass, `field_${field.name}`);
      this._form.computeHelper = field => field.name === "source_slots" ? translate(this._hass,"source_slots_help")
        : field.name === "columns" ? translate(this._hass,"columns_help") : undefined;
      this._form.hass = this._hass;
      this._form.data = {...this._config, source_slots:selectedSlots(this._config)};
    }
  }

  if (!customElements.get("devialet-control-card-editor")) customElements.define("devialet-control-card-editor", DevialetControlCardEditor);
  if (!customElements.get("devialet-control-card")) customElements.define("devialet-control-card", DevialetControlCard);
  window.customCards = window.customCards || [];
  if (!window.customCards.some(card => card.type === "devialet-control-card")) window.customCards.push({
    type: "devialet-control-card", name: "Devialet Expert Pro Core Infinity", preview: true,
    description: TEXT.en.description,
  });
  console.info(`Devialet Control Card ${VERSION}`);
})();
