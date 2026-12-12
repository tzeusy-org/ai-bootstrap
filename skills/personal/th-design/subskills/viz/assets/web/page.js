/* viz page behaviour. Framework-free; the heavy libraries (Mermaid, the
   Excalidraw editor) are loaded only by pages that use them. */
(() => {
  "use strict";

  const $ = (selector, root = document) => root.querySelector(selector);
  const $$ = (selector, root = document) => [...root.querySelectorAll(selector)];
  const STATIC = document.body.dataset.static;
  const isIndex = "index" in document.body.dataset;
  const typing = (target) =>
    target instanceof Element && (target.closest("input, textarea, select, [contenteditable], .excalidraw") !== null);

  // ── small utilities ─────────────────────────────────────────────────────

  const loaded = new Map();
  function loadScript(path) {
    if (!loaded.has(path)) {
      loaded.set(path, new Promise((resolve, reject) => {
        const el = document.createElement("script");
        el.src = `${STATIC}/${path}`;
        el.onload = resolve;
        el.onerror = () => reject(new Error(`could not load ${path}`));
        document.head.append(el);
      }));
    }
    return loaded.get(path);
  }
  function loadCss(path) {
    if (!loaded.has(path)) {
      loaded.set(path, new Promise((resolve, reject) => {
        const el = document.createElement("link");
        el.rel = "stylesheet";
        el.href = `${STATIC}/${path}`;
        el.onload = resolve;
        el.onerror = () => reject(new Error(`could not load ${path}`));
        document.head.append(el);
      }));
    }
    return loaded.get(path);
  }

  let toastTimer;
  function toast(message) {
    const el = $("#toast");
    if (!el) return;
    el.textContent = message;
    el.hidden = false;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => { el.hidden = true; }, 1800);
  }

  async function copy(text, label) {
    try {
      if (navigator.clipboard && window.isSecureContext) {
        await navigator.clipboard.writeText(text);
      } else { // plain http on a LAN address has no clipboard API
        const area = document.createElement("textarea");
        area.value = text;
        area.style.cssText = "position:fixed;opacity:0";
        document.body.append(area);
        area.select();
        const ok = document.execCommand("copy");
        area.remove();
        if (!ok) throw new Error("copy refused");
      }
      toast(`${label} copied`);
    } catch {
      toast("Could not copy");
    }
  }

  function button(label, title, onClick) {
    const el = document.createElement("button");
    el.type = "button";
    el.className = "chip-btn";
    el.textContent = label;
    if (title) el.title = title;
    el.addEventListener("click", onClick);
    return el;
  }

  // ── theme ───────────────────────────────────────────────────────────────

  const MODES = ["auto", "light", "dark"];
  const themeListeners = [];
  const media = window.matchMedia("(prefers-color-scheme: dark)");
  const themeMode = () => {
    try { return MODES.includes(localStorage.getItem("viz-theme")) ? localStorage.getItem("viz-theme") : "auto"; }
    catch { return "auto"; }
  };
  const isDark = () => (themeMode() === "auto" ? media.matches : themeMode() === "dark");
  function applyTheme(mode, announce) {
    try { localStorage.setItem("viz-theme", mode); } catch { /* private mode */ }
    if (mode === "auto") delete document.documentElement.dataset.theme;
    else document.documentElement.dataset.theme = mode;
    const btn = $("#theme-btn");
    if (btn) {
      btn.textContent = `Theme: ${mode}`;
    }
    if (announce) toast(`Theme: ${mode}`);
    themeListeners.forEach((listener) => listener());
  }
  const cycleTheme = () => applyTheme(MODES[(MODES.indexOf(themeMode()) + 1) % MODES.length], true);
  $("#theme-btn")?.addEventListener("click", cycleTheme);
  media.addEventListener("change", () => { if (themeMode() === "auto") themeListeners.forEach((l) => l()); });
  applyTheme(themeMode(), false);

  // ── relative times ──────────────────────────────────────────────────────

  function relative(iso) {
    const seconds = Math.max(0, (Date.now() - new Date(iso).getTime()) / 1000);
    if (seconds < 45) return "just now";
    if (seconds < 3600) return `${Math.round(seconds / 60)} min ago`;
    if (seconds < 86400) return `${Math.round(seconds / 3600)} h ago`;
    if (seconds < 86400 * 14) return `${Math.round(seconds / 86400)} d ago`;
    return new Date(iso).toLocaleDateString(undefined, { year: "numeric", month: "short", day: "numeric" });
  }
  function refreshTimes() {
    for (const el of $$("time[datetime]")) {
      el.textContent = relative(el.dateTime);
      el.title = new Date(el.dateTime).toLocaleString();
    }
  }
  refreshTimes();
  setInterval(refreshTimes, 30000);

  // ── index page ──────────────────────────────────────────────────────────

  if (isIndex) {
    const filter = $("#filter");
    const rows = $$("#rows li");
    filter?.addEventListener("input", () => {
      const needle = filter.value.trim().toLowerCase();
      let shown = 0;
      for (const row of rows) {
        row.hidden = needle !== "" && !row.textContent.toLowerCase().includes(needle);
        if (!row.hidden) shown += 1;
      }
      $("#no-match").hidden = shown > 0 || rows.length === 0;
    });
    document.addEventListener("keydown", (event) => {
      if (event.ctrlKey || event.metaKey || event.altKey) return;
      if (event.key === "Escape" && document.activeElement === filter) { filter.value = ""; filter.dispatchEvent(new Event("input")); filter.blur(); }
      if (typing(event.target)) return;
      if (event.key === "/") { event.preventDefault(); filter?.focus(); }
      if (event.key === "t") cycleTheme();
    });
    return;
  }

  // ── error reporting back to the server (read by `viz.py status <slug>`) ──

  const problems = [];
  let reportTimer;
  function report() {
    clearTimeout(reportTimer);
    reportTimer = setTimeout(() => {
      fetch("report", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ figures: $$(".fig").length, errors: problems }),
      }).catch(() => {});
    }, 300);
  }
  function figureError(fig, kind, error, source) {
    const message = String(error && error.message ? error.message : error);
    problems.push({ figure: fig.id, kind, message });
    const box = document.createElement("div");
    box.className = "fig-error";
    box.setAttribute("role", "alert");
    const head = document.createElement("strong");
    head.textContent = `${kind} could not be drawn. `;
    box.append(head, message);
    if (source) {
      const pre = document.createElement("pre");
      pre.textContent = source;
      box.append(pre);
    }
    $(".fig-body", fig).replaceChildren(box);
    report();
  }

  // ── figures ─────────────────────────────────────────────────────────────

  const KIND_LABEL = { mermaid: "Diagram", excalidraw: "Diagram · editable", embed: "Interactive", image: "Figure" };

  function setExpanded(fig, on) {
    for (const other of $$(".fig.expanded")) {
      other.classList.remove("expanded");
      other._expandBtn?.setAttribute("aria-pressed", "false");
      other._onExpand?.(false);
    }
    if (on) {
      fig.classList.add("expanded");
      fig._expandBtn?.setAttribute("aria-pressed", "true");
      fig._onExpand?.(true);
    }
    document.body.classList.toggle("has-expanded", on);
  }

  function addBar(fig) {
    const bar = document.createElement("div");
    bar.className = "fig-bar";
    const kind = document.createElement("span");
    kind.className = "fig-kind";
    kind.textContent = KIND_LABEL[fig.dataset.kind] || "Figure";
    const state = document.createElement("span");
    state.className = "fig-state";
    state.setAttribute("aria-live", "polite");
    bar.append(kind, state);
    fig._state = (text, name = "") => { state.textContent = text; state.dataset.state = name; };
    fig._expandBtn = button("Expand", "Expand this figure (f)", () => setExpanded(fig, !fig.classList.contains("expanded")));
    fig._expandBtn.setAttribute("aria-pressed", "false");
    bar.append(fig._expandBtn);
    fig.prepend(bar);
    return bar;
  }

  // Mermaid: drawn from the source left in the page, themed from the page's tokens.
  const mermaidFigs = $$(".fig-mermaid");
  let mermaidRun = 0;
  async function drawMermaid() {
    if (!mermaidFigs.length) return;
    const run = ++mermaidRun;
    try {
      await loadScript("vendor/mermaid.min.js");
    } catch (error) {
      mermaidFigs.forEach((fig) => figureError(fig, "Mermaid diagram", error, fig._source));
      return;
    }
    const css = getComputedStyle(document.documentElement);
    const token = (name) => css.getPropertyValue(name).trim();
    window.mermaid.initialize({
      startOnLoad: false,
      securityLevel: "strict",
      theme: "base",
      fontFamily: token("--sans"),
      themeVariables: {
        darkMode: isDark(),
        background: token("--surface"),
        primaryColor: token("--surface-2"),
        primaryTextColor: token("--ink"),
        primaryBorderColor: token("--line-strong"),
        lineColor: token("--mute"),
        secondaryColor: token("--accent-tint"),
        tertiaryColor: token("--bg"),
        noteBkgColor: token("--warn-tint"),
        noteTextColor: token("--ink"),
        fontSize: "15px",
      },
    });
    for (const fig of mermaidFigs) {
      const id = `mmd-${fig.id}-${run}`;
      try {
        const { svg } = await window.mermaid.render(id, fig._source);
        if (run !== mermaidRun) return;
        $(".fig-body", fig).innerHTML = svg;
      } catch (error) {
        document.getElementById(`d${id}`)?.remove(); // Mermaid leaves its own error graphic in <body>
        document.getElementById(id)?.remove();
        if (run !== mermaidRun) return;
        if (!problems.some((p) => p.figure === fig.id)) figureError(fig, "Mermaid diagram", error, fig._source);
      }
    }
  }
  for (const fig of mermaidFigs) {
    fig._source = $(".mermaid-src", fig).textContent;
    const bar = addBar(fig);
    bar.insertBefore(button("Copy source", "Copy the Mermaid source", () => copy(fig._source, "Mermaid source")), fig._expandBtn);
  }
  themeListeners.push(() => { if (mermaidFigs.some((fig) => !problems.some((p) => p.figure === fig.id))) drawMermaid(); });

  for (const fig of $$(".fig-embed, .fig-image")) addBar(fig);

  // Excalidraw: a picture at rest, the full editor on Edit; edits are written
  // to the .excalidraw file beside the page, where the agent can read them.
  const ownShas = new Set();      // content hashes this tab wrote: not "changed on disk"
  const savesInFlight = new Map(); // file → promise
  const editors = [];

  async function saveScene(fig, scene, createOnly = false) {
    const url = "files/" + fig.dataset.file.split("/").map(encodeURIComponent).join("/");
    const headers = { "Content-Type": "application/json" };
    if (createOnly) headers["If-None-Match"] = "*";
    const request = fetch(url, { method: "PUT", headers, body: JSON.stringify(scene) })
      .then(async (response) => {
        if (!response.ok) throw new Error((await response.json().catch(() => ({}))).error || `HTTP ${response.status}`);
        ownShas.add((await response.json()).sha256);
      });
    savesInFlight.set(fig.dataset.file, request.catch(() => {}));
    return request;
  }

  async function initExcalidraw(fig) {
    const file = fig.dataset.file;
    const url = "files/" + file.split("/").map(encodeURIComponent).join("/");
    window.EXCALIDRAW_ASSET_PATH = new URL(`${STATIC}/vendor/excalidraw/`, location.href).href;
    await Promise.all([loadCss("vendor/excalidraw/editor.css"), loadScript("vendor/excalidraw/editor.js")]);
    const Editor = window.VizExcalidraw;

    let scene = { type: "excalidraw", version: 2, source: "viz", elements: [], appState: {}, files: {} };
    const response = "missing" in fig.dataset ? { ok: false, status: 404 } : await fetch(url, { cache: "no-store" });
    if (response.ok) {
      scene = await response.json();
    } else if (response.status === 404) {
      const seed = $(".seed", fig)?.textContent.trim();
      if (seed) { // first open: turn the Mermaid seed into an editable scene and keep it
        await loadScript("vendor/excalidraw/mermaid-convert.js");
        const converted = await window.VizMermaidToExcalidraw.parseMermaidToExcalidraw(seed);
        scene.elements = Editor.convertToExcalidrawElements(converted.elements);
        scene.files = converted.files || {};
        await saveScene(fig, scene, true);
      }
    } else {
      throw new Error(`could not read ${file} (HTTP ${response.status})`);
    }

    const original = scene.appState || {};
    // A scene with its own palette (set by the author) is shown as drawn; a
    // plain white scene follows the page theme.
    const ownPalette = Boolean(original.excalidrawDiagramTheme)
      || !["", "#ffffff", "#fff", "transparent"].includes(String(original.viewBackgroundColor || "").toLowerCase());
    const theme = () => (!ownPalette && isDark() ? "dark" : "light");

    const host = document.createElement("div");
    host.className = "ex-host";
    $(".fig-body", fig).replaceChildren(host);

    let signature = null;
    let latest = null;
    let dirty = false;
    let timer;
    const snapshot = () => ({
      type: "excalidraw",
      version: 2,
      source: scene.source || "viz",
      elements: latest.elements.filter((element) => !element.isDeleted),
      appState: { ...original, viewBackgroundColor: latest.appState.viewBackgroundColor, gridSize: latest.appState.gridSize ?? null },
      files: latest.files || {},
    });
    async function flush() {
      clearTimeout(timer);
      if (!dirty || !latest) return;
      dirty = false;
      fig._state("Saving…");
      try {
        await saveScene(fig, snapshot());
        if (!dirty) fig._state("Saved", "saved");
      } catch (error) {
        dirty = true;
        fig._state(`Not saved: ${error.message}`, "failed");
      }
    }
    const onChange = (elements, appState, files) => {
      const next = elements.reduce((sum, element) => sum + element.version, elements.length) + "|" + appState.viewBackgroundColor;
      if (next === signature) return;
      const first = signature === null;
      signature = next;
      latest = { elements, appState, files };
      if (first || !fig.classList.contains("editing")) return; // loading and font re-measurement are not edits
      dirty = true;
      fig._state("Unsaved changes");
      clearTimeout(timer);
      timer = setTimeout(flush, 700);
    };

    const handle = Editor.mount(host, {
      initialData: {
        elements: scene.elements || [],
        appState: { viewBackgroundColor: original.viewBackgroundColor || "#ffffff", gridSize: original.gridSize ?? null },
        files: scene.files || {},
        scrollToContent: true,
      },
      viewModeEnabled: true,
      theme: theme(),
      onChange,
      UIOptions: { canvasActions: { loadScene: false, saveToActiveFile: false, toggleTheme: false, export: false } },
    });
    const api = await handle.ready;
    const fit = () => api.scrollToContent(api.getSceneElements(), { fitToViewport: true, viewportZoomFactor: 0.92, animate: false });
    requestAnimationFrame(fit);

    const edit = button("Edit", "Edit this diagram (e)", () => setEditing(!fig.classList.contains("editing")));
    edit.setAttribute("aria-pressed", "false");
    function setEditing(on) {
      fig.classList.toggle("editing", on);
      edit.textContent = on ? "Done" : "Edit";
      edit.setAttribute("aria-pressed", String(on));
      handle.update({ viewModeEnabled: !on });
      if (on) {
        fig._state("Editing: changes save to " + file);
      } else {
        flush().then(() => { if (!dirty) fig._state(""); });
        requestAnimationFrame(fit);
      }
    }
    fig._setEditing = setEditing;
    fig._bar.insertBefore(edit, fig._expandBtn);
    fig._bar.insertBefore(button("Fit", "Fit the diagram to the frame", fit), fig._expandBtn);
    // The editor measures its container asynchronously: refit once it has caught up with the new size.
    fig._onExpand = () => setTimeout(() => { api.refresh(); if (!fig.classList.contains("editing")) fit(); }, 150);
    themeListeners.push(() => handle.update({ theme: theme() }));
    editors.push({ fig, isBusy: () => fig.classList.contains("editing") || dirty, isDirty: () => dirty });
  }

  const excalidrawFigs = $$(".fig-excalidraw");
  for (const fig of excalidrawFigs) fig._bar = addBar(fig);
  function startExcalidraw(fig) {
    if (fig._started) return;
    fig._started = true;
    initExcalidraw(fig).then(report, (error) => figureError(fig, "Excalidraw diagram", error));
  }
  if ("IntersectionObserver" in window) {
    const observer = new IntersectionObserver((entries) => {
      for (const entry of entries) {
        if (entry.isIntersecting) { observer.unobserve(entry.target); startExcalidraw(entry.target); }
      }
    }, { rootMargin: "600px 0px" });
    excalidrawFigs.forEach((fig) => observer.observe(fig));
  } else {
    excalidrawFigs.forEach(startExcalidraw);
  }
  window.addEventListener("beforeunload", (event) => {
    if (editors.some((editor) => editor.isDirty())) event.preventDefault();
  });

  drawMermaid().then(report);

  // ── code blocks and source path ─────────────────────────────────────────

  for (const block of $$(".code")) {
    const btn = button("Copy", "Copy this code", () => copy($("code", block).textContent, "Code"));
    btn.classList.add("copy");
    block.append(btn);
  }
  $("#copy-source")?.addEventListener("click", (event) => copy(event.currentTarget.dataset.copy, "Source path"));

  // ── live reload ─────────────────────────────────────────────────────────

  const scrollKey = `viz-scroll:${location.pathname}`;
  try {
    const saved = sessionStorage.getItem(scrollKey);
    if (saved !== null) {
      sessionStorage.removeItem(scrollKey);
      window.scrollTo(0, Number(saved));
    }
  } catch { /* storage unavailable */ }
  function reload() {
    try { sessionStorage.setItem(scrollKey, String(window.scrollY)); } catch { /* fine */ }
    location.reload();
  }
  $("#stale-reload")?.addEventListener("click", reload);
  if ("EventSource" in window) {
    const live = $("#live");
    const source = new EventSource("events");
    source.onopen = () => { live.hidden = false; };
    source.onerror = () => { live.hidden = true; };
    source.addEventListener("change", async (event) => {
      const { files } = JSON.parse(event.data);
      await Promise.all(Object.keys(files).map((name) => savesInFlight.get(name)));
      const foreign = Object.values(files).some((sha) => !(sha && ownShas.has(sha)));
      if (!foreign) return;
      if (editors.some((editor) => editor.isBusy())) $("#stale").hidden = false;
      else reload();
    });
  }

  // ── table of contents and keyboard ──────────────────────────────────────

  const tocLinks = new Map($$(".toc a").map((link) => [link.getAttribute("href").slice(1), link]));
  const headings = $$(".prose h2[id], .prose h3[id]");
  function currentHeading() {
    let current = null;
    for (const heading of headings) {
      if (heading.getBoundingClientRect().top <= 96) current = heading;
      else break;
    }
    return current;
  }
  let spyQueued = false;
  function spy() {
    spyQueued = false;
    const current = currentHeading();
    for (const [id, link] of tocLinks) link.setAttribute("aria-current", String(current !== null && current.id === id));
  }
  if (tocLinks.size) {
    window.addEventListener("scroll", () => { if (!spyQueued) { spyQueued = true; requestAnimationFrame(spy); } }, { passive: true });
    spy();
  }
  function step(direction) {
    const sections = $$(".prose h2[id]");
    if (!sections.length) return;
    const tops = sections.map((heading) => heading.getBoundingClientRect().top);
    const target = direction > 0
      ? sections.find((_, index) => tops[index] > 100)
      : [...sections].reverse().find((heading) => heading.getBoundingClientRect().top < 60);
    if (target) { target.scrollIntoView(); target.focus({ preventScroll: true }); }
    else if (direction < 0) window.scrollTo(0, 0);
  }
  function figureInView(selector) {
    const middle = window.innerHeight / 2;
    let best = null;
    let bestDistance = Infinity;
    for (const fig of $$(selector)) {
      const box = fig.getBoundingClientRect();
      if (box.bottom < 0 || box.top > window.innerHeight) continue;
      const distance = Math.abs((box.top + box.bottom) / 2 - middle);
      if (distance < bestDistance) { best = fig; bestDistance = distance; }
    }
    return best;
  }

  const help = $("#help");
  $("#help-btn")?.addEventListener("click", () => help.showModal());
  document.addEventListener("keydown", (event) => {
    if (event.ctrlKey || event.metaKey || event.altKey) return;
    const expanded = $(".fig.expanded");
    if (event.key === "Escape" && expanded && !expanded.classList.contains("editing")) {
      setExpanded(expanded, false);
      return;
    }
    if (typing(event.target) || $(".fig.editing") || help.open) return;
    switch (event.key) {
      case "j": step(1); break;
      case "k": step(-1); break;
      case "t": cycleTheme(); break;
      case "i": location.href = $(".crumbs a").href; break;
      case "?": help.showModal(); break;
      case "f": {
        const fig = expanded || figureInView(".fig");
        if (fig) setExpanded(fig, !fig.classList.contains("expanded"));
        break;
      }
      case "e": {
        const fig = expanded && expanded.matches(".fig-excalidraw") ? expanded : figureInView(".fig-excalidraw");
        if (fig && fig._setEditing) { event.preventDefault(); fig._setEditing(true); }
        break;
      }
      default: return;
    }
  });
})();
