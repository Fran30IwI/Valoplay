/* ValoPlay - frontend SPA (JavaScript vanilla, sin dependencias).
   Todo el texto de usuarios se inserta con textContent para evitar XSS. */
"use strict";

const $view = document.getElementById("view");
let CATALOG = null;
let cleanup = null; // función para detener timers al cambiar de pantalla

// ---------- utilidades ----------
function h(tag, props = {}, ...kids) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(props || {})) {
    if (v === false || v == null) continue;
    if (k === "class") el.className = v;
    else if (k.startsWith("on")) el.addEventListener(k.slice(2), v);
    else if (k === "value") el.value = v;
    else if (k in el && k !== "list") el[k] = v;
    else el.setAttribute(k, v === true ? "" : v);
  }
  for (const kid of kids.flat(Infinity)) if (kid != null && kid !== false) el.append(kid.nodeType ? kid : document.createTextNode(kid));
  return el;
}
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const store = {
  get: (k, d = "") => { try { return localStorage.getItem("vp_" + k) ?? d; } catch { return d; } },
  set: (k, v) => { try { localStorage.setItem("vp_" + k, v); } catch { /* sin almacenamiento */ } },
};

let toastTimer;
function toast(msg, ok = false) {
  const t = document.getElementById("toast");
  t.textContent = msg; t.className = "toast show" + (ok ? " ok" : "");
  clearTimeout(toastTimer); toastTimer = setTimeout(() => (t.className = "toast"), 2800);
}

async function api(path, method = "GET", body) {
  const res = await fetch("/api" + path, {
    method, headers: body ? { "Content-Type": "application/json" } : undefined,
    body: body ? JSON.stringify(body) : undefined,
  });
  if (res.status === 204) return null;
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.error || "Error inesperado");
  return data;
}
const safe = (fn) => async (...a) => { try { return await fn(...a); } catch (e) { toast(e.message); } };

const agentById = (id) => CATALOG.agents.find((a) => a.uuid === id);
const weaponById = (id) => CATALOG.weapons.find((w) => w.uuid === id);

function agentSelect(selected, { random = true, placeholder = "Aleatorio" } = {}) {
  const s = h("select", {}, random ? h("option", { value: "" }, placeholder) : null,
    CATALOG.agents.map((a) => h("option", { value: a.uuid }, `${a.name} · ${a.role}`)));
  s.value = selected || "";
  return s;
}

// ---------- router ----------
const routes = { "": home, ruleta: roulette, adivina: guessGame, killfeed: killfeed, aim: aimTrainer, duelo: duel };

async function router() {
  if (cleanup) { cleanup(); cleanup = null; }
  const name = location.hash.replace(/^#\/?/, "").split("?")[0];
  document.querySelectorAll("#nav a").forEach((a) => a.classList.toggle("active", a.dataset.route === name));
  $view.replaceChildren(h("p", { class: "muted center" }, "Cargando…"));
  try {
    if (!CATALOG) CATALOG = await api("/catalog");
    $view.replaceChildren();
    await (routes[name] || home)($view);
    window.scrollTo(0, 0);
  } catch (e) {
    $view.replaceChildren(h("div", { class: "card" }, h("h2", {}, "No se pudo cargar"), h("p", {}, e.message)));
  }
}
window.addEventListener("hashchange", router);
window.addEventListener("DOMContentLoaded", router);

// ---------- inicio ----------
function home(root) {
  const tile = (href, ico, title, text) => h("a", { class: "tile", href }, ico ? h("div", { class: "ico" }, ico) : null, h("h2", {}, title), h("p", {}, text));
  root.append(
    h("section", { class: "hero" },
      h("h1", {}, "Tu herramienta de ", h("span", { style: "color:var(--red)" }, "creación de contenido")),
      h("p", {}, "Sorteá agentes con la ruleta para darle algo de vida a tus rankeds, armá tu kill feed para editar tus videos, jugá a adivinar agentes, habilidades, armas y skins, entrená tu aim para mejorar la puntería y desafiá a un amigo a adivinar el agente rival."),
      h("p", { class: "muted" }, `${CATALOG.stats.agents} agentes · ${CATALOG.stats.abilities} habilidades · ${CATALOG.stats.weapons} armas · ${CATALOG.stats.skins} skins`)),
    h("div", { class: "grid g4" },
      tile("#/ruleta", "", "Ruleta de agentes", "Elegí nombres y agentes (o dejá que decida el azar) y sumá un desafío a cada uno."),
      tile("#/adivina", "", "Adivina", "Agente, habilidad, arma o skin con pistas progresivas y ranking."),
      tile("#/killfeed", "", "Kill feed", "Creá tu feed con tu nombre, agentes, armas y headshots. Exportalo a video .mov."),
      tile("#/aim", "", "Aim trainer", "30 segundos de objetivos que aparecen: precisión y reflejos con puntaje y ranking."),
      tile("#/duelo", "", "Adivina el agente rival", "Cada uno ve el agente del rival. Preguntá por chat y adiviná el tuyo.")));
}

// ---------- ruleta ----------
async function roulette(root) {
  const saved = JSON.parse(store.get("players", "null") || "null") || [{ name: store.get("nick", "Yo"), role: "" }, { name: "Rival", role: "" }];
  let players = saved;
  const rowsBox = h("div"), out = h("div"), chalBox = h("div"), histBox = h("div");
  const unique = h("input", { type: "checkbox", checked: true }), withChal = h("input", { type: "checkbox", checked: true });

  function renderRows() {
    rowsBox.replaceChildren(...players.map((p, i) => {
      const name = h("input", { type: "text", maxLength: 20, value: p.name, placeholder: `Jugador ${i + 1}`, "aria-label": `Nombre del jugador ${i + 1}`, onchange: (e) => (p.name = e.target.value) });
      const sel = h("select", {}, h("option", { value: "" }, "Cualquier rol"), CATALOG.roles.map((r) => h("option", { value: r }, r)));
      sel.value = p.role || ""; sel.setAttribute("aria-label", `Rol del jugador ${i + 1}`);
      sel.onchange = () => (p.role = sel.value);
      return h("div", { class: "player-row" }, name, sel,
        h("button", { class: "x", title: "Quitar", disabled: players.length <= 1, onclick: () => { players.splice(i, 1); renderRows(); } }, "✕"));
    }));
  }

  const spin = safe(async () => {
    players.forEach((p) => (p.name = p.name.trim()));
    store.set("players", JSON.stringify(players)); store.set("nick", players[0].name);
    const payload = players.map((p) => ({ name: p.name, role: p.role || "" }));
    const results = await api("/roulette/spin", "POST", { players: payload, unique: unique.checked, with_challenge: withChal.checked });
    out.replaceChildren(h("div", { class: "result-grid" }, results.map(() => h("div", { class: "rcard spinning" }, "…"))));
    const cards = [...out.querySelectorAll(".rcard")];
    await Promise.all(results.map((r, i) => {
      const role = players[i].role;
      return reel(cards[i], r, role ? CATALOG.agents.filter((a) => a.role === role) : CATALOG.agents, i);
    }));
    loadHistory();
  });

  async function reel(card, r, pool, i) {
    const img = h("img", { alt: "" }), nm = h("div", { class: "pname" }, r.name), role = h("div", { class: "arole" }, "");
    card.replaceChildren(nm, img, role);
    const steps = 16 + i * 4;
    for (let s = 0; s < steps; s++) {
      const a = pool[Math.floor(Math.random() * pool.length)];
      img.src = a.icon; role.textContent = a.name;
      await sleep(55 + s * s * 0.9);
    }
    img.src = r.agent.icon; img.alt = r.agent.name;
    role.textContent = `${r.agent.name} · ${r.agent.role}`;
    card.className = "rcard done";
    if (r.challenge) card.append(h("div", { class: "chal" }, "Desafío: ", r.challenge));
  }

  const loadChallenges = safe(async () => {
    const list = await api("/challenges");
    const input = h("input", { type: "text", maxLength: 120, placeholder: "Nuevo desafío…", "aria-label": "Nuevo desafío" });
    const add = safe(async () => { await api("/challenges", "POST", { text: input.value }); input.value = ""; loadChallenges(); toast("Desafío agregado", true); });
    input.addEventListener("keydown", (e) => e.key === "Enter" && add());
    chalBox.replaceChildren(h("h3", {}, "Desafíos"),
      h("div", { class: "chips" }, list.map((c) => h("span", { class: "chip" + (c.is_custom ? " mine" : "") }, c.text,
        c.is_custom ? h("button", { class: "x", title: "Borrar", onclick: safe(async () => { await api(`/challenges/${c.id}`, "DELETE"); loadChallenges(); }) }, "✕") : null))),
      h("div", { class: "row", style: "margin-top:.8rem" }, h("div", { class: "grow" }, input), h("button", { class: "btn sm", onclick: add }, "Agregar")));
  });

  const loadHistory = safe(async () => {
    const hist = await api("/roulette/history");
    histBox.replaceChildren(h("h3", {}, "Últimos sorteos"), hist.length ? h("div", {}, hist.map((s) =>
      h("div", { class: "chips", style: "margin-bottom:.4rem" }, s.result.map((p) => h("span", { class: "chip" }, `${p.name}: ${p.agent.name}`))))) : h("p", { class: "muted" }, "Todavía no hay sorteos."));
  });

  renderRows();
  root.append(
    h("h1", {}, "Ruleta de agentes"),
    h("div", { class: "card" },
      h("h3", {}, "Jugadores: elegí tu nombre y tu rol, y la ruleta decide el agente"), rowsBox,
      h("div", { class: "row", style: "margin-top:.6rem" },
        h("button", { class: "btn ghost sm", onclick: () => { if (players.length < 10) { players.push({ name: "", role: "" }); renderRows(); } } }, "+ Jugador"),
        h("label", { class: "check" }, unique, "Sin repetir"),
        h("label", { class: "check" }, withChal, "Con desafío"),
        h("span", { class: "grow" }), h("button", { class: "btn big", onclick: spin }, "Girar"))),
    out, h("div", { class: "grid g2", style: "margin-top:1.2rem" }, h("div", { class: "card" }, chalBox), h("div", { class: "card" }, histBox)));
  loadChallenges(); loadHistory();
}

// ---------- adivina ----------
const MODES = { agente: "Agente", habilidad: "Habilidad", arma: "Arma", skin: "Skin" };

async function guessGame(root) {
  let mode = "agente", game = null;
  const nick = h("input", { type: "text", maxLength: 20, placeholder: "Tu nombre", value: store.get("nick"), "aria-label": "Tu nombre" });
  const tabs = h("div", { class: "tabs" }), play = h("div"), rank = h("div", { class: "card" });
  const datalist = h("datalist", { id: "opts" });

  function renderTabs() {
    tabs.replaceChildren(...Object.entries(MODES).map(([k, v]) =>
      h("button", { class: "tab" + (k === mode ? " active" : ""), onclick: () => { mode = k; game = null; renderTabs(); renderPlay(); loadRank(); } }, v)));
  }

  const start = safe(async () => {
    store.set("nick", nick.value.trim());
    game = await api("/games", "POST", { mode, nickname: nick.value });
    const opts = await api(`/games/${mode}/options`);
    datalist.replaceChildren(...opts.map((o) => h("option", { value: o })));
    renderPlay();
  });

  const send = safe(async (text) => {
    if (!text.trim()) return;
    const prevAttempts = game.attempts;
    game = await api(`/games/${game.id}/guess`, "POST", { guess: text });
    if (game.status === "playing" && game.attempts > prevAttempts) toast("Incorrecto — nueva pista");
    renderPlay();
    if (game.status !== "playing") loadRank();
  });

  const giveUp = safe(async () => { game = await api(`/games/${game.id}/giveup`, "POST"); renderPlay(); loadRank(); });

  function hintView(hint) {
    let body;
    if (hint.type === "image") body = h("img", { src: hint.value, alt: hint.label, class: hint.silhouette ? "sil" : "" });
    else if (hint.type === "images") body = h("div", { class: "multi" }, hint.value.map((u) => h("img", { class: "ico", src: u, alt: "Ícono de habilidad" })));
    else body = h("strong", {}, hint.value);
    return h("div", { class: "hint" }, h("div", { class: "hl" }, hint.label), body);
  }

  function renderPlay() {
    if (!game) {
      play.replaceChildren(h("div", { class: "card center" }, h("p", {}, `Modo ${MODES[mode]}: tenés 5 intentos y cada error revela una pista.`),
        h("button", { class: "btn big", onclick: start }, "Empezar")));
      return;
    }
    const finished = game.status !== "playing";
    const input = h("input", { type: "text", list: "opts", placeholder: "Escribí tu respuesta…", autocomplete: "off", "aria-label": "Respuesta", disabled: finished });
    input.addEventListener("keydown", (e) => e.key === "Enter" && send(input.value));
    const panel = [
      h("div", { class: "row", style: "margin-bottom:.8rem" },
        h("div", { class: "dots", "aria-label": `${game.attempts} de ${game.max_attempts} intentos usados` },
          Array.from({ length: game.max_attempts }, (_, i) => h("span", { class: "dot" + (i < game.attempts ? " used" : "") }))),
        h("span", { class: "muted" }, `Intento ${Math.min(game.attempts + 1, game.max_attempts)}/${game.max_attempts}`)),
      game.hints.map(hintView),
    ];
    if (finished) {
      panel.push(h("div", { class: "end " + game.status },
        h("div", {}, game.status === "won" ? `¡Correcto! +${game.score} puntos` : "Se acabaron los intentos"),
        h("div", { class: "answer" }, game.answer),
        h("button", { class: "btn", style: "margin-top:.8rem", onclick: start }, "Jugar otra")));
    } else {
      panel.push(h("div", { class: "row", style: "margin-top:.8rem" }, h("div", { class: "grow" }, input),
        h("button", { class: "btn", onclick: () => send(input.value) }, "Adivinar"), h("button", { class: "btn ghost", onclick: giveUp }, "Rendirme")));
    }
    play.replaceChildren(h("div", { class: "card" }, panel));
    if (!finished) input.focus();
  }

  const loadRank = safe(async () => {
    const r = await api(`/ranking?mode=${mode}`);
    rank.replaceChildren(h("h3", {}, `Ranking · ${MODES[mode]}`), r.length
      ? h("table", {}, h("thead", {}, h("tr", {}, h("th", {}, "#"), h("th", {}, "Jugador"), h("th", {}, "Puntos"), h("th", {}, "Intentos"))),
        h("tbody", {}, r.map((x, i) => h("tr", {}, h("td", {}, i + 1), h("td", {}, x.nickname), h("td", {}, x.points), h("td", {}, x.attempts)))))
      : h("p", { class: "muted" }, "Aún no hay puntajes. ¡Sé el primero!"));
  });

  renderTabs(); renderPlay();
  root.append(h("h1", {}, "Adivina"), h("div", { class: "row", style: "margin-bottom:1rem" }, h("div", { style: "width:220px" }, nick)), tabs, datalist, play, rank);
  loadRank();
}

// ---------- kill feed ----------
function killfeed(root) {
  const blank = () => ({ killer: store.get("nick", "Yo"), killer_agent: "", killer_team: "ally", weapon: "", victim: "Rival", victim_agent: "", victim_team: "enemy", headshot: false, wallbang: false });
  let entries = [blank()];
  const title = h("input", { type: "text", maxLength: 60, placeholder: "Título (ej: Ace en Ascent)", value: "Mi kill feed", "aria-label": "Título" });
  const author = h("input", { type: "text", maxLength: 20, placeholder: "Tu nombre", value: store.get("nick"), "aria-label": "Autor" });
  const editor = h("div"), preview = h("div", { class: "feedbox" }), gallery = h("div", { class: "grid g2" });

  function feedRows(list, small) {
    const box = h("div", { class: "feedbox" + (small ? " small" : "") });
    list.forEach((e) => {
      const ka = e.killer_agent && agentById(e.killer_agent), va = e.victim_agent && agentById(e.victim_agent), w = e.weapon && weaponById(e.weapon);
      box.append(h("div", { class: "kf killer-" + e.killer_team },
        ka ? h("img", { class: "ag", src: ka.killfeed_icon || ka.icon, alt: ka.name }) : null,
        h("span", { class: "nm " + e.killer_team }, e.killer),
        w ? h("img", { class: "wp", src: w.killfeed_icon || w.icon, alt: w.name }) : h("span", {}, "✕"),
        e.wallbang ? h("span", { class: "tag", title: "Wallbang" }, "▤") : null,
        e.headshot ? h("span", { class: "tag", title: "Headshot" }, "◉") : null,
        va ? h("img", { class: "ag", src: va.killfeed_icon || va.icon, alt: va.name }) : null,
        h("span", { class: "nm " + e.victim_team }, e.victim)));
    });
    if (!list.length) box.append(h("span", { class: "muted" }, "Agregá filas para ver tu feed"));
    return box;
  }

  function weaponSelect(sel) {
    const s = h("select", {}, h("option", { value: "" }, "Sin arma"), CATALOG.weapons.map((w) => h("option", { value: w.uuid }, w.name)));
    s.value = sel || ""; return s;
  }
  function teamSelect(sel) { const s = h("select", {}, h("option", { value: "ally" }, "Aliado"), h("option", { value: "enemy" }, "Enemigo")); s.value = sel; return s; }

  function render() {
    editor.replaceChildren(...entries.map((e, i) => {
      const txt = (k, ph) => h("input", { type: "text", maxLength: 20, value: e[k], placeholder: ph, "aria-label": ph, oninput: (ev) => { e[k] = ev.target.value; updatePreview(); } });
      const sel = (k, el) => { el.onchange = () => { e[k] = el.value; updatePreview(); }; return el; };
      const chk = (k, label) => h("label", { class: "check" }, h("input", { type: "checkbox", checked: e[k], onchange: (ev) => { e[k] = ev.target.checked; updatePreview(); } }), label);
      return h("div", { class: "feed-edit-row" },
        txt("killer", "Killer"), sel("killer_agent", agentSelect(e.killer_agent, { placeholder: "Agente (killer)" })), sel("killer_team", teamSelect(e.killer_team)),
        sel("weapon", weaponSelect(e.weapon)),
        txt("victim", "Víctima"), sel("victim_agent", agentSelect(e.victim_agent, { placeholder: "Agente (víctima)" })), sel("victim_team", teamSelect(e.victim_team)),
        h("div", { class: "row" }, chk("headshot", "Headshot"), chk("wallbang", "Wallbang")),
        h("button", { class: "x", style: "position:absolute;top:2px;right:2px", title: "Quitar fila", disabled: entries.length <= 1, onclick: () => { entries.splice(i, 1); render(); } }, "✕"));
    }));
    updatePreview();
  }
  function updatePreview() { preview.replaceChildren(...feedRows(entries).childNodes); }

  const save = safe(async () => {
    store.set("nick", author.value.trim());
    await api("/killfeeds", "POST", { title: title.value, author: author.value, entries });
    toast("Kill feed guardado", true); loadGallery();
  });

  const loadGallery = safe(async () => {
    const feeds = await api("/killfeeds");
    gallery.replaceChildren(...(feeds.length ? feeds.map((f) => h("div", { class: "card" },
      h("div", { class: "row" }, h("strong", { class: "grow" }, f.title), h("span", { class: "muted" }, f.author || "Anónimo")),
      feedRows(f.entries, true),
      h("div", { class: "row", style: "margin-top:.6rem" },
        h("button", { class: "btn ghost sm", onclick: () => { entries = f.entries.map((e) => ({ ...e, killer_agent: e.killer_agent || "", victim_agent: e.victim_agent || "", weapon: e.weapon || "" })); title.value = f.title; render(); window.scrollTo(0, 0); } }, "Editar copia"),
        h("button", { class: "btn ghost sm", onclick: safe(async () => { await api(`/killfeeds/${f.id}`, "DELETE"); loadGallery(); }) }, "Borrar")))) : [h("p", { class: "muted" }, "Todavía no guardaste ningún feed.")]));
  });

  // --- exportación a video ---
  const canvas = h("canvas", { width: VW, height: VH, style: "width:100%;height:auto;display:block;border:1px solid var(--line)", "aria-label": "Animación del kill feed" });
  const bgSel = h("select", { "aria-label": "Fondo del video" }, h("option", { value: "dark" }, "Fondo oscuro"), h("option", { value: "chroma" }, "Fondo verde (chroma key)"));
  const status = h("span", { class: "muted" });
  const btnPlay = h("button", { class: "btn ghost", onclick: () => run(false) }, "▶ Reproducir");
  const btnExp = h("button", { class: "btn", onclick: () => run(true) }, "Exportar .mov");
  let busy = false;
  async function run(record) {
    if (busy) return;
    busy = true; btnPlay.disabled = btnExp.disabled = true;
    try {
      status.textContent = "Cargando imágenes…";
      const rows = await prepareFeed(entries);
      status.textContent = record ? "Grabando animación…" : "";
      const webm = await playFeed(canvas, rows, bgSel.value, record);
      if (record) {
        status.textContent = "Convirtiendo a .mov…";
        const res = await fetch("/api/killfeeds/export-mov", { method: "POST", headers: { "Content-Type": "video/webm" }, body: webm });
        if (!res.ok) {
          const err = await res.json().catch(() => ({}));
          download(webm, "killfeed.webm");
          toast((err.error || "No se pudo convertir") + " — se descargó el .webm", false);
          status.textContent = "Se descargó killfeed.webm (el servidor no pudo convertir a .mov).";
        } else {
          download(await res.blob(), "killfeed.mov");
          status.textContent = "Listo: killfeed.mov descargado."; toast("Video exportado", true);
        }
      }
    } catch (e) { status.textContent = ""; toast(e.message); }
    finally { busy = false; btnPlay.disabled = btnExp.disabled = false; }
  }

  root.append(h("h1", {}, "Creador de kill feed"),
    h("div", { class: "card" }, h("div", { class: "row" }, h("div", { class: "grow" }, title), h("div", { class: "grow" }, author)), h("div", { style: "height:.7rem" }), editor,
      h("div", { class: "row" },
        h("button", { class: "btn ghost sm", onclick: () => { if (entries.length < 12) { entries.push(blank()); render(); } } }, "+ Fila"),
        h("span", { class: "grow" }), h("button", { class: "btn", onclick: save }, "Guardar feed"))),
    h("h3", {}, "Vista previa"), preview,
    h("div", { class: "card", style: "margin-top:1.2rem" }, h("h3", {}, "Video (1280×720, 30 fps)"), canvas,
      h("div", { class: "row", style: "margin-top:.7rem" }, bgSel, btnPlay, btnExp, status),
      h("p", { class: "muted", style: "margin:.6rem 0 0;font-size:.85rem" }, "Cada kill entra una por una, estilo partida. Con fondo verde podés quitarlo en tu editor de video (chroma key).")),
    h("h3", { style: "margin-top:1.5rem" }, "Feeds guardados"), gallery);
  render(); loadGallery();
  drawFeed(canvas.getContext("2d"), [], 0, "dark");
}

// ---------- kill feed: animación en canvas y grabación ----------
const VW = 1280, VH = 720, ROW_H = 46, ROW_GAP = 10, ENTER_S = 0.35, STEP_S = 0.7, HOLD_S = 2.5;
const COLORS = { ally: "#4ad1c5", enemy: "#ff4655" };

function loadImg(url) {
  return new Promise((res) => {
    if (!url) return res(null);
    // Same-origin vía el proxy del servidor: el canvas no queda "contaminado" y no depende de CORS.
    const i = new Image();
    i.onload = () => res(i); i.onerror = () => res(null); i.src = "/api/img?url=" + encodeURIComponent(url);
  });
}
function whiten(img) { // el ícono del arma se dibuja en blanco, como en el juego
  const c = document.createElement("canvas"); c.width = img.naturalWidth; c.height = img.naturalHeight;
  const x = c.getContext("2d"); x.drawImage(img, 0, 0);
  x.globalCompositeOperation = "source-in"; x.fillStyle = "#fff"; x.fillRect(0, 0, c.width, c.height);
  return c;
}
async function prepareFeed(entries) {
  return Promise.all(entries.map(async (e) => {
    const ka = e.killer_agent && agentById(e.killer_agent), va = e.victim_agent && agentById(e.victim_agent), w = e.weapon && weaponById(e.weapon);
    const [kImg, vImg, wImg] = await Promise.all([loadImg(ka && (ka.killfeed_icon || ka.icon)), loadImg(va && (va.killfeed_icon || va.icon)), loadImg(w && (w.killfeed_icon || w.icon))]);
    return { ...e, kImg, vImg, wImg: wImg && whiten(wImg) };
  }));
}

function drawFeed(ctx, rows, t, bg) {
  ctx.clearRect(0, 0, VW, VH);
  if (bg === "chroma") { ctx.fillStyle = "#00b140"; ctx.fillRect(0, 0, VW, VH); }
  else { const g = ctx.createLinearGradient(0, 0, VW, VH); g.addColorStop(0, "#1b2a38"); g.addColorStop(1, "#0b1219"); ctx.fillStyle = g; ctx.fillRect(0, 0, VW, VH); }
  ctx.font = 'bold 22px "Segoe UI", Arial, sans-serif'; ctx.textBaseline = "middle";
  rows.forEach((r, i) => {
    const p = Math.min(1, Math.max(0, (t - (0.4 + i * STEP_S)) / ENTER_S));
    if (p <= 0) return;
    const ease = 1 - Math.pow(1 - p, 3), pad = 14, icon = 36, gap = 10;
    const wKill = ctx.measureText(r.killer).width, wVic = ctx.measureText(r.victim).width;
    const wpW = r.wImg ? Math.min(120, 26 * (r.wImg.width / r.wImg.height)) : 18;
    const tags = (r.wallbang ? 1 : 0) + (r.headshot ? 1 : 0);
    const width = pad * 2 + (r.kImg ? icon + 8 : 0) + wKill + gap + wpW + gap + tags * 24 + (r.vImg ? icon + 8 : 0) + wVic;
    const x = VW - 40 - width + (1 - ease) * 140, y = 40 + i * (ROW_H + ROW_GAP), cy = y + ROW_H / 2;
    ctx.save(); ctx.globalAlpha = p;
    ctx.fillStyle = r.killer_team === "enemy" ? "rgba(120,20,30,.85)" : "rgba(15,25,35,.9)"; ctx.fillRect(x, y, width, ROW_H);
    ctx.lineWidth = 3; ctx.strokeStyle = COLORS[r.killer_team]; ctx.strokeRect(x + 1.5, y + 1.5, width - 3, ROW_H - 3);
    let cx = x + pad;
    if (r.kImg) { ctx.drawImage(r.kImg, cx, y + (ROW_H - icon) / 2, icon, icon); cx += icon + 8; }
    ctx.fillStyle = COLORS[r.killer_team]; ctx.textAlign = "left"; ctx.fillText(r.killer, cx, cy); cx += wKill + gap;
    if (r.wImg) ctx.drawImage(r.wImg, cx, cy - 13, wpW, 26); else { ctx.fillStyle = "#ece8e1"; ctx.fillText("✕", cx, cy); }
    cx += wpW + gap;
    ctx.fillStyle = "#f0c04a";
    if (r.wallbang) { ctx.fillText("▤", cx, cy); cx += 24; }
    if (r.headshot) { ctx.fillText("◉", cx, cy); cx += 24; }
    if (r.vImg) { ctx.drawImage(r.vImg, cx, y + (ROW_H - icon) / 2, icon, icon); cx += icon + 8; }
    ctx.fillStyle = COLORS[r.victim_team]; ctx.fillText(r.victim, cx, cy);
    ctx.restore();
  });
}

function download(blob, name) {
  const a = h("a", { href: URL.createObjectURL(blob), download: name });
  document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 4000);
}

/** Reproduce la animación en el canvas; si `record`, la graba y devuelve un Blob WebM. */
function playFeed(canvas, rows, bg, record) {
  const ctx = canvas.getContext("2d"), total = 0.4 + rows.length * STEP_S + HOLD_S;
  let recorder = null; const chunks = [];
  if (record) {
    if (!canvas.captureStream || !window.MediaRecorder) throw new Error("Tu navegador no puede grabar video (probá Chrome o Edge)");
    const mime = ["video/webm;codecs=vp9", "video/webm;codecs=vp8", "video/webm"].find((m) => MediaRecorder.isTypeSupported(m));
    recorder = new MediaRecorder(canvas.captureStream(30), { mimeType: mime, videoBitsPerSecond: 8_000_000 });
    recorder.ondataavailable = (e) => e.data.size && chunks.push(e.data);
  }
  return new Promise((resolve, reject) => {
    if (recorder) recorder.onstop = () => resolve(new Blob(chunks, { type: "video/webm" }));
    recorder?.start(200);
    const t0 = performance.now();
    (function frame(now) {
      const t = (now - t0) / 1000;
      try { drawFeed(ctx, rows, Math.min(t, total), bg); } catch (e) { recorder?.stop(); return reject(e); }
      // En una pestaña oculta el navegador pausa requestAnimationFrame: usamos un temporizador para no trabar la grabación.
      if (t < total + 0.2) { if (document.hidden) setTimeout(() => frame(performance.now()), 33); else requestAnimationFrame(frame); }
      else if (recorder) recorder.stop(); else resolve(null);
    })(t0);
  });
}

// ---------- aim trainer ----------
async function aimTrainer(root) {
  const cfg = await api("/aim/config");
  const AW = 960, AH = 540, MIN_REACTION = 80;
  let diff = store.get("aim_diff", "normal"); if (!cfg.difficulties[diff]) diff = "normal";
  const nick = h("input", { type: "text", maxLength: 20, placeholder: "Tu nombre", value: store.get("nick"), "aria-label": "Tu nombre" });
  const canvas = h("canvas", { width: AW, height: AH, class: "aim-canvas", "aria-label": "Zona de juego del aim trainer" });
  const ctx = canvas.getContext("2d");
  const hud = h("div", { class: "aim-hud" }), result = h("div"), rankBox = h("div", { class: "card" }), tabs = h("div", { class: "tabs" });
  let raf = 0, game = null;
  cleanup = () => cancelAnimationFrame(raf);

  function renderTabs() {
    tabs.replaceChildren(...Object.entries(cfg.difficulties).map(([k, v]) => h("button", { class: "tab" + (k === diff ? " active" : ""),
      onclick: () => { if (game && game.state === "playing") return; diff = k; store.set("aim_diff", k); renderTabs(); idle(); loadRank(); } }, v.label)));
  }

  function drawBase() {
    ctx.fillStyle = "#0b1219"; ctx.fillRect(0, 0, AW, AH);
    ctx.strokeStyle = "rgba(255,255,255,.05)"; ctx.lineWidth = 1;
    for (let x = 0; x <= AW; x += 60) { ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, AH); ctx.stroke(); }
    for (let y = 0; y <= AH; y += 60) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(AW, y); ctx.stroke(); }
  }
  function banner(lines) {
    drawBase(); ctx.textAlign = "center"; ctx.textBaseline = "middle";
    lines.forEach(([txt, size, color], i) => { ctx.font = `bold ${size}px "Segoe UI", Arial, sans-serif`; ctx.fillStyle = color; ctx.fillText(txt, AW / 2, AH / 2 + (i - (lines.length - 1) / 2) * 56); });
  }
  const idle = () => { hud.textContent = ""; banner([["Click para empezar", 44, "#ece8e1"], [`${cfg.difficulties[diff].label} · ${cfg.duration_ms / 1000} segundos`, 22, "#8d9aa8"]]); };

  function point(e) {
    const r = canvas.getBoundingClientRect();
    return { x: (e.clientX - r.left) * AW / r.width, y: (e.clientY - r.top) * AH / r.height };
  }

  function start() {
    store.set("nick", nick.value.trim());
    result.replaceChildren();
    const d = cfg.difficulties[diff];
    game = { state: "countdown", t0: performance.now(), d, targets: [], fx: [], hits: 0, misses: 0, expired: 0, reactions: [], score: 0, nextSpawn: 0, started: 0 };
    loop();
  }

  function spawn(now) {
    const { d } = game, m = d.radius + 12;
    for (let tries = 0; tries < 20; tries++) {
      const x = m + Math.random() * (AW - 2 * m), y = m + Math.random() * (AH - 2 * m);
      if (game.targets.every((t) => Math.hypot(t.x - x, t.y - y) > d.radius * 2.4)) { game.targets.push({ x, y, born: now }); return; }
    }
  }

  function loop() {
    raf = requestAnimationFrame(loop);
    const now = performance.now(), g = game, d = g.d;
    if (g.state === "countdown") {
      const left = 3 - Math.floor((now - g.t0) / 1000);
      if (left <= 0) { g.state = "playing"; g.started = now; g.nextSpawn = now; }
      else { banner([[String(left), 120, "#ff4655"], ["¡Preparate!", 24, "#8d9aa8"]]); return; }
    }
    const elapsed = now - g.started, remaining = Math.max(0, cfg.duration_ms - elapsed);
    // aparición (el intervalo real nunca baja del configurado: el servidor valida ese tope)
    while (remaining > 0 && now >= g.nextSpawn) { spawn(g.nextSpawn); g.nextSpawn += d.interval_ms * (1 + Math.random() * 0.3); }
    g.targets = g.targets.filter((t) => { if (now - t.born >= d.life_ms) { g.expired++; return false; } return true; });
    g.fx = g.fx.filter((f) => now - f.t0 < 600);
    drawBase();
    g.targets.forEach((t) => {
      const age = (now - t.born) / d.life_ms, grow = Math.min(1, (now - t.born) / 90), r = d.radius * (0.5 + 0.5 * grow);
      ctx.fillStyle = "#ff4655"; ctx.beginPath(); ctx.arc(t.x, t.y, r, 0, 7); ctx.fill();
      ctx.fillStyle = "#ece8e1"; ctx.beginPath(); ctx.arc(t.x, t.y, r * 0.66, 0, 7); ctx.fill();
      ctx.fillStyle = "#ff4655"; ctx.beginPath(); ctx.arc(t.x, t.y, r * 0.33, 0, 7); ctx.fill();
      ctx.strokeStyle = "rgba(240,192,74,.9)"; ctx.lineWidth = 3; ctx.beginPath();
      ctx.arc(t.x, t.y, r + 6, -Math.PI / 2, -Math.PI / 2 + (1 - age) * Math.PI * 2); ctx.stroke();
    });
    ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.font = 'bold 20px "Segoe UI", Arial, sans-serif';
    g.fx.forEach((f) => { const p = (now - f.t0) / 600; ctx.globalAlpha = 1 - p; ctx.fillStyle = f.color; ctx.fillText(f.text, f.x, f.y - 20 - p * 30); ctx.globalAlpha = 1; });
    hud.textContent = `Tiempo ${(remaining / 1000).toFixed(1)} s   ·   Aciertos ${g.hits}   ·   Errores ${g.misses}   ·   Puntos ${g.score}`;
    if (remaining <= 0) finish();
  }

  function shoot(e) {
    if (!game || game.state === "idle" || game.state === "done") { if (!game || game.state !== "countdown") start(); return; }
    if (game.state !== "playing") return;
    e.preventDefault();
    const { x, y } = point(e), now = performance.now(), d = game.d;
    let best = null;
    game.targets.forEach((t) => { const dist = Math.hypot(t.x - x, t.y - y); if (dist <= d.radius + 2 && (!best || t.born > best.born)) best = t; });
    if (best) {
      game.targets.splice(game.targets.indexOf(best), 1);
      const reaction = Math.min(d.life_ms, Math.max(MIN_REACTION, Math.round(now - best.born)));
      game.reactions.push(reaction); game.hits++;
      const pts = cfg.hit_points + Math.round(cfg.speed_bonus * Math.max(0, (d.life_ms - reaction) / d.life_ms));
      game.score += pts; game.fx.push({ x: best.x, y: best.y, t0: now, text: `+${pts}`, color: "#4ad1c5" });
    } else {
      game.misses++; game.score = Math.max(0, game.score - cfg.miss_penalty);
      game.fx.push({ x, y, t0: now, text: `−${cfg.miss_penalty}`, color: "#ff4655" });
    }
  }

  async function finish() {
    cancelAnimationFrame(raf); const g = game; g.state = "done";
    banner([["¡Tiempo!", 64, "#ece8e1"], [`${g.hits} aciertos`, 24, "#8d9aa8"]]);
    try {
      const r = await api("/aim/scores", "POST", { nickname: nick.value, difficulty: diff, reactions: g.reactions, misses: g.misses, expired: g.expired });
      const stat = (label, value) => h("div", { class: "stat" }, h("div", { class: "sv" }, value), h("div", { class: "sl" }, label));
      result.replaceChildren(h("div", { class: "end won" },
        h("div", {}, r.position === 1 ? "¡Nuevo récord de la dificultad!" : `Quedaste en el puesto #${r.position} de ${cfg.difficulties[diff].label}`),
        h("div", { class: "answer" }, `${r.score} puntos`),
        h("div", { class: "stats" }, stat("Aciertos", r.hits), stat("Precisión", Math.round(r.accuracy * 100) + "%"), stat("Reacción media", r.avg_reaction + " ms"), stat("Errores", r.misses), stat("Perdidos", r.expired)),
        h("button", { class: "btn", style: "margin-top:.8rem", onclick: () => { start(); canvas.scrollIntoView({ block: "center" }); } }, "Jugar otra vez")));
      loadRank();
    } catch (e) { toast(e.message); }
  }

  const loadRank = safe(async () => {
    const r = await api(`/aim/ranking?difficulty=${diff}`);
    rankBox.replaceChildren(h("h3", {}, `Ranking · ${cfg.difficulties[diff].label}`), r.length
      ? h("table", {}, h("thead", {}, h("tr", {}, ["#", "Jugador", "Puntos", "Aciertos", "Precisión", "Reacción"].map((t) => h("th", {}, t)))),
        h("tbody", {}, r.map((x, i) => h("tr", {}, h("td", {}, i + 1), h("td", {}, x.nickname), h("td", {}, x.score), h("td", {}, x.hits), h("td", {}, Math.round(x.accuracy * 100) + "%"), h("td", {}, x.avg_reaction + " ms")))))
      : h("p", { class: "muted" }, "Todavía no hay puntajes en esta dificultad."));
  });

  canvas.addEventListener("pointerdown", shoot);
  renderTabs(); idle(); loadRank();
  root.append(h("h1", {}, "Aim trainer"),
    h("p", { class: "muted" }, `Aparecen objetivos y tenés ${cfg.duration_ms / 1000} segundos para dispararles. Cada acierto suma ${cfg.hit_points} + bono por rapidez; cada clic errado resta ${cfg.miss_penalty}.`),
    h("div", { class: "row", style: "margin-bottom:1rem" }, h("div", { style: "width:220px" }, nick)), tabs, hud, canvas, result, h("div", { style: "height:1rem" }), rankBox);
}

// ---------- duelo 1 vs 1 ----------
function duel(root) {
  const session = JSON.parse(store.get("room", "null") || "null"); // {code, token}
  if (session) return duelRoom(root, session);
  const name = h("input", { type: "text", maxLength: 20, placeholder: "Tu nombre", value: store.get("nick"), "aria-label": "Tu nombre" });
  const code = h("input", { type: "text", maxLength: 4, placeholder: "CÓDIGO", style: "text-transform:uppercase;letter-spacing:.3em;text-align:center", "aria-label": "Código de sala" });
  const enter = (res) => { store.set("nick", name.value.trim()); store.set("room", JSON.stringify({ code: res.code, token: res.token })); router(); };
  root.append(h("h1", {}, "Adivina el agente rival"),
    h("p", { class: "muted" }, "Cada jugador recibe un agente secreto que ve solamente su rival. Por turnos, preguntá por chat (sí/no) y arriesgá cuál es el tuyo. ¡Un error pasa el turno!"),
    h("div", { class: "card" }, h("h3", {}, "Tu nombre"), name),
    h("div", { class: "grid g2" },
      h("div", { class: "card center" }, h("h2", {}, "Crear sala"), h("p", { class: "muted" }, "Te damos un código para pasarle a tu rival."),
        h("button", { class: "btn", onclick: safe(async () => enter(await api("/rooms", "POST", { name: name.value }))) }, "Crear")),
      h("div", { class: "card center" }, h("h2", {}, "Unirme"), code,
        h("button", { class: "btn", style: "margin-top:.6rem", onclick: safe(async () => enter(await api(`/rooms/${code.value.trim().toUpperCase()}/join`, "POST", { name: name.value }))) }, "Entrar"))));
}

function duelRoom(root, session) {
  const { code, token } = session;
  let st = null, selected = null, timer, lastMsgs = -1;
  const top = h("div"), body = h("div");
  root.append(h("h1", {}, "Adivina el agente rival"), top, body);
  cleanup = () => clearInterval(timer);

  const leave = () => { store.set("room", "null"); router(); };
  const act = safe(async (path, payload) => { st = await api(`/rooms/${code}/${path}`, "POST", { token, ...payload }); render(); return st; });

  async function poll() {
    try {
      const next = await api(`/rooms/${code}?token=${token}`);
      if (JSON.stringify(next) !== JSON.stringify(st)) { st = next; render(); } // evita pisar lo que se está escribiendo
    }
    catch (e) { clearInterval(timer); toast(e.message); leave(); }
  }

  function render() {
    if (!st) return;
    top.replaceChildren(h("div", { class: "row", style: "margin-bottom:1rem" }, h("span", { class: "muted grow" }, `Jugás como ${st.me.name}` + (st.opponent ? ` contra ${st.opponent.name}` : "")),
      h("button", { class: "btn ghost sm", onclick: leave }, "Salir")));
    if (!st.ready) {
      body.replaceChildren(h("div", { class: "card center" }, h("h3", {}, "Pasale este código a tu rival"), h("div", { class: "code" }, st.code),
        h("p", { class: "muted" }, "Esperando que se una… (la pantalla se actualiza sola)")));
      return;
    }
    const over = st.winner != null;
    const youWon = st.winner === st.me.slot;
    const turnBar = over
      ? h("div", { class: "turn " + (youWon ? "mine" : "") }, youWon ? "¡Ganaste!" : `Ganó ${st.opponent.name}`)
      : h("div", { class: "turn " + (st.your_turn ? "mine" : "") }, st.your_turn ? "Es tu turno: preguntá o arriesgá" : `Turno de ${st.opponent.name}`);

    const chat = h("div", { class: "chat", id: "chat" }, st.messages.map((m) => h("div", { class: "msg" + (m.slot === st.me.slot ? " me" : "") },
      h("small", {}, m.slot === st.me.slot ? "Vos" : st.opponent.name), m.text)));
    const msg = h("input", { type: "text", maxLength: 140, placeholder: "Pregunta de sí/no, o respondé…", "aria-label": "Mensaje", disabled: over });
    msg.addEventListener("keydown", (e) => { if (e.key === "Enter" && msg.value.trim()) { const t = msg.value; msg.value = ""; act("say", { text: t }); } });

    const pick = h("div", { class: "pick" }, CATALOG.agents.map((a) => h("button", { class: a.uuid === selected ? "sel" : "", disabled: over || !st.your_turn, title: a.name,
      onclick: () => { selected = a.uuid; render(); } }, h("img", { src: a.icon, alt: a.name }), a.name)));

    const youSee = over && st.my_agent
      ? h("div", { class: "big-agent" }, h("h3", {}, "Tu agente era"), h("img", { src: st.my_agent.icon, alt: st.my_agent.name }), h("div", {}, h("strong", {}, st.my_agent.name)))
      : null;

    body.replaceChildren(turnBar, h("div", { class: "grid g2", style: "margin-top:1rem" },
      h("div", { class: "card big-agent" }, h("h3", {}, `Agente de ${st.opponent.name} (¡él no lo ve!)`),
        h("img", { src: st.opponent_agent.portrait || st.opponent_agent.icon, alt: st.opponent_agent.name }),
        h("div", {}, h("strong", {}, st.opponent_agent.name), h("div", { class: "muted" }, st.opponent_agent.role)),
        h("p", { class: "muted" }, "Respondé sus preguntas con sinceridad."), youSee),
      h("div", { class: "card" }, h("h3", {}, "Chat"), chat, h("div", { class: "row" }, h("div", { class: "grow" }, msg), h("button", { class: "btn sm", disabled: over, onclick: () => msg.dispatchEvent(new KeyboardEvent("keydown", { key: "Enter" })) }, "Enviar")))),
      h("div", { class: "card" }, h("h3", {}, "Arriesgá tu agente (solo en tu turno)"), pick,
        h("div", { class: "row", style: "margin-top:.6rem" },
          h("button", { class: "btn", disabled: over || !st.your_turn || !selected, onclick: async () => { const r = await act("guess", { agent: selected }); selected = null; if (r) toast(r.correct ? "¡Acertaste!" : "Fallaste: pasa el turno", r.correct); } }, "Confirmar"),
          h("button", { class: "btn ghost", disabled: over || !st.your_turn, onclick: () => act("pass") }, "Pasar turno"),
          over ? h("button", { class: "btn ghost", onclick: leave }, "Nueva partida") : null)));
    const c = document.getElementById("chat");
    if (c && st.messages.length !== lastMsgs) { c.scrollTop = c.scrollHeight; lastMsgs = st.messages.length; }
  }

  poll(); timer = setInterval(poll, 2000);
}
