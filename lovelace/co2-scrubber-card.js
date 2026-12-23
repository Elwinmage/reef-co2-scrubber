/**
 * CO2 scrubber card for Home Assistant. No build step: copy this file to /config/www.
 *
 * type: custom:co2-scrubber-card
 * device: <device id>        picked in the visual editor
 * name: My scrubber          optional
 * show_photo: true           optional
 * entities: {usage: sensor.x} optional, replaces entities one by one
 */
const VERSION = "0.1.0";

// Role -> domain and end of the entity id. Same names in the ESPHome and MQTT firmwares.
const ROLES = {
  usage: ["sensor", "lime_usage"],
  reading: ["sensor", "lime_reading"],
  days: ["sensor", "lime_days_left"],
  status: ["sensor", "lime_status"],
  profile: ["sensor", "lime_profile"],
  flow: ["sensor", "air_flow"],
  pressure: ["sensor", "differential_pressure"],
  trap: ["binary_sensor", "trap_full"],
  flow_low: ["binary_sensor", "air_flow_low"],
  spent: ["binary_sensor", "lime_spent"],
  contact: ["binary_sensor", "float_contact"],
  measure: ["button", "measure"],
  refill: ["button", "lime_refilled"],
  learn_used: ["button", "learn_spent_lime"],
  zero: ["button", "zero_air_flow"],
  camera: ["camera", "soda_lime"],
  indicator: ["select", "lime_indicator"],
  rotation: ["select", "picture_rotation"],
  left: ["number", "area_left"],
  top: ["number", "area_top"],
  right: ["number", "area_right"],
  bottom: ["number", "area_bottom"],
  exposure: ["number", "camera_exposure"],
  factor: ["number", "air_flow_factor"],
  flow_min: ["number", "minimum_air_flow"],
  // Options: CO2 sensors and fresh air valve.
  co2: ["sensor", "co2_outlet"],
  room: ["sensor", "co2_room"],
  passing: ["sensor", "co2_passing"],
  valve: ["sensor", "fresh_air_valve"],
  valve_auto: ["switch", "automatic_valve"],
};

const TEXT = {
  en: {
    passing: "of the CO₂ gets through", spent: "Lime to be replaced", co2: "CO₂ after the lime", room: "CO₂ in the room", valve: "Fresh air valve", manual: "manual",
    used: "used", days: "{0} days left", trap: "Water trap", flow: "Air flow", ok: "OK", empty_it: "To be emptied", low: "Too low",
    unknown: "Unknown", measure: "Measure", refill: "Lime refilled", calibrate: "Calibrate", back: "Back", photo: "Photo",
    ask_refill: "Is the tube filled with fresh soda lime? The counter goes back to 0 %.",
    ask_used: "Has the whole column changed colour?",
    pick: "Pick the scrubber device in the card settings.",
    s1: "1. Frame the soda lime", s1h: "Frame on the product only, bottom of the tube at the bottom.", turn: "Rotate", save: "Save the area",
    s2: "2. Exposure", s2h: "Fresh soda lime must look white but not burnt out. If it changes, do step 3 again.",
    s3: "3. Fresh soda lime", s3h: "At each refill: learns the fresh colour, back to 0 %.",
    s4: "4. Exhausted soda lime", s4h: "Once, when the whole column has turned. Until then the percentage is approximate.", learn: "All exhausted",
    s5: "5. Air flow", s5h: "Skimmer stopped for 20 s, then set the zero. A known flow corrects the theoretical value.", zero: "Set the zero", apply: "Apply",
    page: "Calibration is done on the device page.", open: "Open the page", done: "Done", sent: "Sent",
    st_ok: "", st_not_calibrated: "Not calibrated", st_too_dark: "Photo too dark", st_too_bright: "Photo burnt out", st_bad_area: "Bad area",
    st_no_camera: "Camera not answering", st_bad_photo: "Unreadable photo", st_no_memory: "Not enough memory",
    st_same_colour: "Colour too close to fresh soda lime", st_starting: "Starting",
    "White to violet": "White, turns violet", "Pink to white": "Pink, turns white",
  },
  fr: {
    passing: "du CO₂ traverse", spent: "Chaux à remplacer", co2: "CO₂ après la chaux", room: "CO₂ dans la pièce", valve: "Vanne d'air neuf", manual: "manuelle",
    used: "usée", days: "{0} jours restants", trap: "Piège à eau", flow: "Débit d'air", ok: "OK", empty_it: "À vider", low: "Trop faible",
    unknown: "Inconnu", measure: "Mesurer", refill: "Chaux remplacée", calibrate: "Étalonner", back: "Retour", photo: "Photo",
    ask_refill: "Le tube est rempli de chaux neuve ? Le compteur repart à 0 %.",
    ask_used: "Toute la colonne a changé de couleur ?",
    pick: "Choisis l'appareil dans les réglages de la carte.",
    s1: "1. Cadrer la chaux", s1h: "Cadre sur la chaux uniquement, bas du tube en bas.", turn: "Tourner", save: "Enregistrer la zone",
    s2: "2. Exposition", s2h: "La chaux neuve doit paraître blanche sans être brûlée. Si tu la changes, refais l'étape 3.",
    s3: "3. Chaux neuve", s3h: "À chaque remplissage : apprend la couleur neuve et repart à 0 %.",
    s4: "4. Chaux usée", s4h: "Une fois, quand toute la colonne a changé. D'ici là, le pourcentage est approximatif.", learn: "Tout est usé",
    s5: "5. Débit d'air", s5h: "Écumeur arrêté depuis 20 s, fais le zéro. Un débit connu corrige la valeur théorique.", zero: "Faire le zéro", apply: "Appliquer",
    page: "L'étalonnage se fait sur la page de l'appareil.", open: "Ouvrir la page", done: "Fait", sent: "Envoyé",
    st_ok: "", st_not_calibrated: "Non étalonné", st_too_dark: "Photo trop sombre", st_too_bright: "Photo brûlée", st_bad_area: "Zone incorrecte",
    st_no_camera: "La caméra ne répond pas", st_bad_photo: "Photo illisible", st_no_memory: "Mémoire insuffisante",
    st_same_colour: "Couleur trop proche de la chaux neuve", st_starting: "Démarrage",
    "White to violet": "Blanche, devient violette", "Pink to white": "Rose, devient blanche",
  },
};

const PALETTES = { "White to violet": [[241, 239, 233], [125, 91, 166]], "Pink to white": [[226, 150, 165], [238, 235, 228]] };
const CSS = `
:host{display:block}
ha-card{padding:16px;color:var(--primary-text-color)}
[hidden]{display:none!important}
h2{font-size:1.1rem;font-weight:500;margin:0 0 12px}
h3{font-size:1rem;font-weight:500;margin:0 0 4px}
p{margin:0 0 8px;color:var(--secondary-text-color);font-size:.9rem}
.main{display:flex;gap:18px;align-items:stretch}
svg{width:104px;flex:none}
.info{flex:1;min-width:0;display:flex;flex-direction:column;justify-content:center;gap:12px}
.num{font-size:2.5rem;line-height:1;font-weight:500}
.num small{font-size:1rem;color:var(--secondary-text-color);font-weight:400}
.sub{color:var(--secondary-text-color);font-size:.9rem;margin-top:4px}
.line{display:flex;justify-content:space-between;gap:8px;border-top:1px solid var(--divider-color);padding-top:8px;background:none;border-width:1px 0 0;width:100%;text-align:left;min-height:0;border-radius:0;color:inherit}
.line b{font-weight:500;text-align:right}
.bad{color:var(--error-color,#c92a2a)}.good{color:var(--success-color,#2b8a3e)}
.row{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-top:14px}
button,select,input{font:inherit;min-height:40px;border-radius:8px;border:1px solid var(--divider-color);background:var(--card-background-color,#fff);color:var(--primary-text-color);padding:6px 12px;cursor:pointer}
button.go{background:var(--primary-color);border-color:var(--primary-color);color:var(--text-primary-color,#fff)}
button:focus-visible,select:focus-visible,input:focus-visible,.roi:focus-visible{outline:2px solid var(--primary-color);outline-offset:2px}
input{width:110px}
canvas{display:block;width:100%;border-radius:8px}
.shot{margin-top:14px}
.frame{position:relative;max-width:420px;margin:8px auto 0;overflow:hidden;border-radius:8px;touch-action:none;user-select:none}
.roi{position:absolute;border:3px solid #ffd43b;box-sizing:border-box;box-shadow:0 0 0 9999px rgba(0,0,0,.45);cursor:move}
.roi i{position:absolute;width:30px;height:30px;border-radius:50%;background:#ffd43b;border:3px solid #17242b;box-sizing:border-box;transform:translate(-50%,-50%)}
.step{border-top:1px solid var(--divider-color);padding:14px 0}
.step .row{margin-top:8px}
.msg{min-height:1.3em;margin:10px 0 0}
`;

const clamp = (v, a, b) => Math.min(b, Math.max(a, v));

class Co2ScrubberCard extends HTMLElement {
  static getStubConfig(hass) {
    const e = Object.values(hass.entities || {}).find((x) => /_(lime_usage|co2_passing)$/.test(x.entity_id));
    return e && e.device_id ? { device: e.device_id } : {};
  }

  static getConfigForm() {
    return {
      schema: [
        { name: "device", selector: { device: { entity: [{ domain: "sensor" }] } } },
        { name: "name", selector: { text: {} } },
        { name: "show_photo", selector: { boolean: {} } },
      ],
    };
  }

  setConfig(config) {
    if (config.entities !== undefined && (typeof config.entities !== "object" || config.entities === null))
      throw new Error("entities must be a map");
    this._config = { show_photo: true, ...config };
    this._ids = null;
    this._seen = "";
    if (!this.shadowRoot) this.attachShadow({ mode: "open" });
    this._build();
  }

  getCardSize() {
    return this._config.show_photo ? 8 : 5;
  }

  set hass(hass) {
    const registry = this._hass && this._hass.entities;
    this._hass = hass;
    if (!this._ids || registry !== hass.entities) this._resolve();
    // Render only when one of our entities has moved.
    const key = Object.values(this._ids).map((id) => {
      const s = hass.states[id];
      return s ? s.state + (s.attributes.entity_picture || "") : "-";
    }).join("|") + (hass.locale ? hass.locale.language : "");
    if (key !== this._seen) {
      this._seen = key;
      this._render();
    }
  }

  _resolve() {
    const all = this._hass.entities || {};
    const mine = this._config.device
      ? Object.values(all).filter((e) => e.device_id === this._config.device).map((e) => e.entity_id)
      : [];
    this._ids = {};
    for (const [role, [domain, suffix]] of Object.entries(ROLES)) {
      const forced = this._config.entities && this._config.entities[role];
      const found = forced || mine.find((id) => id.startsWith(domain + ".") && (id.endsWith("_" + suffix) || id === domain + "." + suffix));
      if (found) this._ids[role] = found;
    }
  }

  _t(key, ...args) {
    const lang = ((this._hass && this._hass.locale && this._hass.locale.language) || "en").slice(0, 2);
    const text = (TEXT[lang] || TEXT.en)[key];
    return (text === undefined ? TEXT.en[key] ?? key : text).replace(/\{(\d)\}/g, (_, i) => args[i]);
  }

  _state(role) {
    const s = this._hass.states[this._ids[role]];
    return s && !["unknown", "unavailable"].includes(s.state) ? s.state : null;
  }

  _num(role) {
    const v = parseFloat(this._state(role));
    return Number.isFinite(v) ? v : null;
  }

  _fmt(v, digits = 0) {
    return v.toLocaleString(this._hass.locale ? this._hass.locale.language : "en", { maximumFractionDigits: digits });
  }

  _build() {
    const slices = Array.from({ length: 32 }, (_, i) => `<rect class="s" x="14" y="${14 + i * 6}" width="72" height="6.3"/>`).join("");
    this.shadowRoot.innerHTML = `<style>${CSS}</style><ha-card>
      <h2 id="title"></h2><p id="pick" hidden></p>
      <div id="view">
        <div class="main">
          <svg viewBox="0 0 100 222" role="img" id="tube">
            <rect x="14" y="14" width="72" height="192" fill="#888"/>${slices}
            <rect x="14" y="14" width="72" height="192" fill="none" stroke="var(--secondary-text-color)" stroke-width="2"/>
            <rect x="6" y="4" width="88" height="10" rx="3" fill="var(--secondary-text-color)"/><rect x="8" y="206" width="84" height="12" rx="3" fill="var(--secondary-text-color)"/>
          </svg>
          <div class="info">
            <div><div class="num"><span id="usage"></span> <small id="used"></small></div><div class="sub" id="days"></div><div class="sub bad" id="status"></div></div>
            <button class="line" data-more="flow"><span id="l_flow"></span><b id="flow"></b></button>
            <button class="line" data-more="trap"><span id="l_trap"></span><b id="trap"></b></button>
            ${["co2", "room", "valve"].map((r) => `<button class="line" data-more="${r}"><span id="l_${r}"></span><b id="${r}"></b></button>`).join("")}
          </div>
        </div>
        <div class="shot" id="shot" hidden><canvas id="photo"></canvas></div>
        <div class="row"><button class="go" id="do_measure" data-press="measure" data-t="measure"></button><button data-press="refill" data-ask="ask_refill" data-t="refill"></button><button id="to_cal" data-t="calibrate"></button></div>
      </div>
      <div id="cal" hidden>
        <div id="steps">
          <div class="step" data-cam><h3 data-t="s1"></h3><p data-t="s1h"></p>
            <div class="frame" id="frame"><canvas id="pic"></canvas><div class="roi" id="roi" tabindex="0"><i data-h="a" style="left:0;top:0"></i><i data-h="b" style="left:100%;top:100%"></i></div></div>
            <div class="row"><button data-press="measure" data-t="photo"></button><button id="turn" data-t="turn"></button><button class="go" id="save" data-t="save"></button></div></div>
          <div class="step" data-cam><h3 data-t="s2"></h3><p data-t="s2h"></p><div class="row"><input id="exposure" type="number" min="1" max="1200"><button data-set="exposure" data-t="apply"></button></div></div>
          <div class="step" data-cam><h3 data-t="s3"></h3><p data-t="s3h"></p><div class="row"><select id="indicator"></select><button class="go" data-press="refill" data-ask="ask_refill" data-t="refill"></button></div></div>
          <div class="step" data-cam><h3 data-t="s4"></h3><p data-t="s4h"></p><div class="row"><button data-press="learn_used" data-ask="ask_used" data-t="learn"></button></div></div>
          <div class="step"><h3 data-t="s5"></h3><p data-t="s5h"></p><div class="row"><button data-press="zero" data-t="zero"></button><input id="known" type="number" min="10" max="5000"><span>L/h</span><button id="known_set" data-t="apply"></button></div></div>
        </div>
        <div id="page" hidden><p data-t="page"></p><button class="go" id="open" data-t="open"></button></div>
        <div class="row"><button id="to_view" data-t="back"></button></div>
      </div>
      <p class="msg" id="msg" role="status"></p></ha-card>`;
    const $ = (this.$ = (id) => this.shadowRoot.getElementById(id));
    const all = (q) => [...this.shadowRoot.querySelectorAll(q)];
    all("[data-press]").forEach((b) => (b.onclick = () => this._press(b.dataset.press, b.dataset.ask)));
    all("[data-more]").forEach((b) => (b.onclick = () => this._more(b.dataset.more)));
    all("[data-set]").forEach((b) => (b.onclick = () => this._set(b.dataset.set, parseFloat($(b.dataset.set).value))));
    $("tube").onclick = () => this._more(this._ids.usage ? "usage" : "passing");
    $("to_cal").onclick = () => this._show(true);
    $("to_view").onclick = () => this._show(false);
    $("open").onclick = () => window.open(this._page(), "_blank", "noopener");
    $("turn").onclick = () => { this._rot = (this._rot + 90) % 360; this._draw(); };
    $("save").onclick = () => this._saveArea();
    $("indicator").onchange = (e) => this._call("select", "select_option", "indicator", { option: e.target.value });
    $("known_set").onclick = () => {
      const pa = this._num("pressure"), q = parseFloat($("known").value);
      if (pa > 1 && q > 0) this._set("factor", Math.round((q / Math.sqrt(pa)) * 10) / 10);
    };
    this._drag();
  }

  _show(cal) {
    this._calibrating = cal;
    if (cal) {
      this._roi = ["left", "top", "right", "bottom"].map((r) => (this._num(r) ?? 50) / 100);
      this._rot = this._num("rotation") || 0;
      if (this._num("exposure") !== null) this.$("exposure").value = this._num("exposure");
    }
    this._render();
  }

  _page() {
    const d = this._hass.devices && this._hass.devices[this._config.device];
    const url = (d && d.configuration_url) || "";
    return /^https?:\/\//.test(url) ? url : "";
  }

  _more(role) {
    if (this._ids[role])
      this.dispatchEvent(new CustomEvent("hass-more-info", { bubbles: true, composed: true, detail: { entityId: this._ids[role] } }));
  }

  _say(text) {
    this.$("msg").textContent = text;
    clearTimeout(this._timer);
    this._timer = setTimeout(() => (this.$("msg").textContent = ""), 5000);
  }

  async _call(domain, service, role, data = {}) {
    if (!this._ids[role]) return false;
    try {
      await this._hass.callService(domain, service, { entity_id: this._ids[role], ...data });
      this._say(this._t("sent"));
      return true;
    } catch (e) {
      this._say(e.message || String(e));
      return false;
    }
  }

  async _press(role, ask) {
    if (ask && !window.confirm(this._t(ask))) return;
    // The states may come back identical: ask for the new picture anyway.
    if ((await this._call("button", "press", role)) && role !== "zero")
      setTimeout(() => { this._photoKey = null; this._photo(); }, 4000);
  }

  _set(role, value) {
    if (Number.isFinite(value)) return this._call("number", "set_value", role, { value });
  }

  async _saveArea() {
    const r = this._roi.map((v) => Math.round(v * 200) / 2);
    for (const [i, role] of ["left", "top", "right", "bottom"].entries()) if (!(await this._set(role, r[i]))) return;
    if (await this._call("select", "select_option", "rotation", { option: String(this._rot) })) this._say(this._t("done"));
  }

  _drag() {
    const roi = this.$("roi");
    const move = (h, dx, dy, s) => {
      const r = [...s];
      if (h === "a") { r[0] = clamp(s[0] + dx, 0, s[2] - 0.05); r[1] = clamp(s[1] + dy, 0, s[3] - 0.12); }
      else if (h === "b") { r[2] = clamp(s[2] + dx, s[0] + 0.05, 1); r[3] = clamp(s[3] + dy, s[1] + 0.12, 1); }
      else { dx = clamp(dx, -s[0], 1 - s[2]); dy = clamp(dy, -s[1], 1 - s[3]); r[0] += dx; r[2] += dx; r[1] += dy; r[3] += dy; }
      this._roi = r;
      this._place();
    };
    roi.addEventListener("pointerdown", (e) => {
      e.preventDefault();
      const box = this.$("frame").getBoundingClientRect(), h = e.target.dataset.h, start = [...this._roi];
      roi.setPointerCapture(e.pointerId);
      roi.onpointermove = (m) => move(h, (m.clientX - e.clientX) / box.width, (m.clientY - e.clientY) / box.height, start);
      roi.onpointerup = roi.onpointercancel = () => (roi.onpointermove = null);
    });
    roi.addEventListener("keydown", (e) => {
      const d = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[e.key];
      if (!d) return;
      e.preventDefault();
      move(e.shiftKey ? "b" : "", d[0] * 0.01, d[1] * 0.01, [...this._roi]);
    });
  }

  _place() {
    const s = this.$("roi").style, r = this._roi;
    s.left = r[0] * 100 + "%"; s.top = r[1] * 100 + "%"; s.width = (r[2] - r[0]) * 100 + "%"; s.height = (r[3] - r[1]) * 100 + "%";
  }

  _draw() {
    const img = this._img;
    for (const id of ["photo", "pic"]) {
      const c = this.$(id), rot = this._calibrating ? this._rot : this._num("rotation") || 0;
      const w = img ? img.naturalWidth : 800, h = img ? img.naturalHeight : 600, swap = rot % 180 !== 0;
      c.width = swap ? h : w;
      c.height = swap ? w : h;
      const x = c.getContext("2d");
      x.fillStyle = "#222";
      x.fillRect(0, 0, c.width, c.height);
      if (!img) continue;
      x.translate(c.width / 2, c.height / 2);
      x.rotate((rot * Math.PI) / 180);
      x.drawImage(img, -w / 2, -h / 2);
    }
    if (this._roi) this._place();
  }

  // The camera lights its LED for each request, so the picture is asked again only after a measure.
  _photo() {
    const s = this._hass.states[this._ids.camera];
    if (!s || !s.attributes.entity_picture || s.state === "unavailable") return;
    const status = this._hass.states[this._ids.status], reading = this._hass.states[this._ids.reading];
    const key = [status && status.last_updated, reading && reading.last_updated].join();
    if (key === this._photoKey) return;
    this._photoKey = key;
    const img = new Image();
    img.onload = () => { this._img = img; this.$("shot").hidden = !this._config.show_photo; this._draw(); };
    let url = s.attributes.entity_picture;
    if (url.startsWith("/")) url = (this._hass.hassUrl ? this._hass.hassUrl(url) : url) + (url.includes("?") ? "&" : "?") + "t=" + Date.now();
    img.src = url;
  }

  _render() {
    const $ = this.$;
    this.shadowRoot.querySelectorAll("[data-t]").forEach((e) => (e.textContent = this._t(e.dataset.t)));
    const camera = !!this._hass.states[this._ids.usage];     // without it, the CO2 sensor speaks alone
    const entity = this._hass.states[this._ids.usage] || this._hass.states[this._ids.passing];
    $("title").textContent = this._config.name || (this._hass.devices && this._hass.devices[this._config.device] && (this._hass.devices[this._config.device].name_by_user || this._hass.devices[this._config.device].name)) || "Scrubber";
    $("pick").hidden = !!entity;
    $("pick").textContent = this._t("pick");
    $("view").hidden = !entity || !!this._calibrating;
    $("cal").hidden = !entity || !this._calibrating;
    if (!entity) return;

    const usage = this._num(camera ? "usage" : "passing"), days = this._num("days"), status = this._state("status"), flow = this._num("flow");
    $("usage").textContent = usage === null ? "–" : this._fmt(usage) + " %";
    $("usage").className = this._state("spent") === "on" ? "bad" : "";
    $("used").textContent = this._t(camera ? "used" : "passing");
    $("days").textContent = days === null ? "" : this._t("days", this._fmt(days));
    $("status").textContent = !camera ? (this._state("spent") === "on" ? this._t("spent") : "") : status ? this._t("st_" + status) : this._t("unknown");
    for (const [role, unit] of [["co2", "\u00a0ppm"], ["room", "\u00a0ppm"], ["valve", "\u00a0%"]]) {
      const v = this._num(role), row = $("l_" + role).parentElement;
      row.hidden = !this._hass.states[this._ids[role]];
      $("l_" + role).textContent = this._t(role);
      $(role).textContent = v === null ? this._t("unknown") : this._fmt(v) + unit;
    }
    const passing = this._num("passing");
    if (camera && passing !== null) $("co2").textContent += ` · ${this._fmt(passing)}\u00a0%`;
    if (this._state("valve_auto") === "off") $("valve").textContent += " · " + this._t("manual");
    $("l_flow").textContent = this._t("flow");
    const low = this._state("flow_low") === "on";
    $("flow").textContent = flow === null ? this._t("unknown") : this._fmt(flow) + " L/h" + (low ? " · " + this._t("low") : "");
    $("flow").className = low ? "bad" : "";
    $("l_trap").textContent = this._t("trap");
    const trap = this._state("trap");
    $("trap").textContent = this._t(trap === null ? "unknown" : trap === "on" ? "empty_it" : "ok");
    $("trap").className = trap === "on" ? "bad" : trap === null ? "" : "good";

    const kind = this._state("indicator") || "White to violet", [a, b] = PALETTES[kind] || PALETTES["White to violet"];
    const profile = this._state("profile"), known = camera && usage !== null && /^\d{32}$/.test(profile || "");
    this.shadowRoot.querySelectorAll(".s").forEach((r, i) => {
      const k = known ? +profile[i] / 9 : camera ? 0 : Math.min(1, (usage || 0) / 100);
      r.setAttribute("fill", usage === null ? "#999" : `rgb(${a.map((v, c) => Math.round(v + (b[c] - v) * k))})`);
    });
    $("tube").setAttribute("aria-label", `${$("usage").textContent} ${$("used").textContent}`);

    $("do_measure").hidden = !camera;
    const full = !!this._ids.factor;                     // ESPHome: everything can be set from here
    this.shadowRoot.querySelectorAll("[data-cam]").forEach((e) => (e.hidden = !camera));
    $("steps").hidden = !full;
    $("page").hidden = full;
    $("open").hidden = !this._page();
    $("to_cal").hidden = !full && !this._page();
    const select = $("indicator"), st = this._hass.states[this._ids.indicator];
    if (st && this.shadowRoot.activeElement !== select) {
      select.replaceChildren(...(st.attributes.options || []).map((o) => new Option(this._t(o), o, false, o === st.state)));
    }
    this._draw();
    this._photo();
  }
}

if (!customElements.get("co2-scrubber-card")) {
  customElements.define("co2-scrubber-card", Co2ScrubberCard);
  window.customCards = window.customCards || [];
  window.customCards.push({ type: "co2-scrubber-card", name: "CO2 scrubber", description: "Soda lime, air flow, water trap and fresh air", preview: true });
  console.info(`co2-scrubber-card ${VERSION}`);
}
