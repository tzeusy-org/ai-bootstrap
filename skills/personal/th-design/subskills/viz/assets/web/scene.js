/* Shared by viz's first-open seed and the offline diagram CLI. */
(() => {
  "use strict";

  const connector = (item) => item.type === "arrow" || item.type === "line";
  const box = (item) => ["rectangle", "ellipse", "diamond"].includes(item.type);

  let fontReady;
  function loadLabelFont() {
    const url = new URL("fonts/Cascadia/CascadiaCode-Regular.woff2", window.EXCALIDRAW_ASSET_PATH);
    const font = new FontFace("Cascadia", "url(" + JSON.stringify(url.href) + ")");
    document.fonts.add(font);
    return font.load();
  }

  function sizeFlow(items) {
    // Scale the entire layout, including bends and subgraph boundaries. Scaling
    // just the boxes puts edges through their labels and leaves stale endpoints.
    const canvas = document.createElement("canvas").getContext("2d");
    let sx = 1;
    let sy = 1;
    for (const item of items) {
      if (!item.label?.text) continue;
      const size = connector(item) ? 16 : 18;
      Object.assign(item.label, {fontFamily: 3, fontSize: size});
      if (!box(item) || !(item.width > 0 && item.height > 0)) continue;
      canvas.font = size + "px Cascadia, monospace";
      const lines = item.label.text.split("\n");
      const w = Math.max(...lines.map((line) => canvas.measureText(line).width));
      const h = lines.length * size * 1.25;
      // Excalidraw inscribes a smaller label rectangle in curved shapes.
      const inset = item.type === "diamond" ? 2 : item.type === "ellipse" ? Math.SQRT2 : 1;
      sx = Math.max(sx, Math.ceil(Math.max(w + 50, w / .75, (w + 16) * inset)) / item.width);
      sy = Math.max(sy, Math.ceil(Math.max(h + 30, h / .65, (h + 12) * inset)) / item.height);
    }
    for (const item of items) {
      item.x *= sx;
      item.y *= sy;
      if (item.width !== undefined) item.width *= sx;
      if (item.height !== undefined) item.height *= sy;
      if (item.points) item.points = item.points.map(([x, y]) => [x * sx, y * sy]);
    }
  }

  function sizeLoops(items, direction) {
    const horizontal = /^(LR|RL)$/i.test(direction);
    const nodes = new Map(items.filter(box).map(item => [item.id, item]));
    const offsets = new Map();
    for (const edge of items) {
      if (!connector(edge) || !edge.start?.id || edge.start.id !== edge.end?.id) continue;
      const node = nodes.get(edge.start.id);
      if (!node) continue;
      // Span the middle half of the side. Intersect the actual outline
      // so a diamond or ellipse doesn't leave the arrow hanging in space.
      const span = (horizontal ? node.width : node.height) / 2;
      const radius = (horizontal ? node.height : node.width) / 2;
      const factor = node.type === "diamond" ? .5 : node.type === "ellipse" ? Math.sqrt(.75) : 1;
      const outward = radius * factor + 3;
      const lines = (edge.label?.text || "").split("\n");
      const label = horizontal ? lines.length * 20 : Math.max(...lines.map(line => line.length)) * 10;
      const outside = Math.max(52, label / 2 + 28) + (offsets.get(node.id) || 0);
      const depth = outside + radius - outward;
      offsets.set(node.id, outside + label / 2);
      const orient = (u, v) => horizontal ? [u, v] : [v, u];
      const [x, y] = orient(-span / 2, outward);
      edge.x = node.x + node.width / 2 + x;
      edge.y = node.y + node.height / 2 + y;
      edge.points = [[0, 0], orient(0, depth), orient(span, depth), orient(span, 0)];
    }
  }

  function paint(item, theme, flow) {
    item.roughness = 0;
    // Mermaid click handlers are outside the diagram's data model.
    item.link = null;
    if (!theme) return;
    if (item.label) item.label.strokeColor = theme.text.body;
    if (item.type === "text") {
      item.strokeColor = theme.text.body;
    } else if (connector(item)) {
      item.strokeColor = item.type === "line" ? theme.strokes.structural : theme.text.subtitle;
    } else if (box(item)) {
      const terminal = item.type === "ellipse" || (flow && item.roundness);
      const role = item.type === "diamond" ? "decision" : terminal ? "start" : "primary";
      const title = item.strokeColor === "transparent";
      if (!title) item.strokeColor = theme.strokes[role];
      if (item.label) item.label.strokeColor = theme.text["on_" + theme.mode];
      item.backgroundColor = title ? theme.background : item.label ? theme.fills[role] : "transparent";
      if (!item.label && item.type === "ellipse") item.backgroundColor = item.strokeColor;
      item.fillStyle = "solid";
    }
  }

  function stableInt(value) {
    let hash = 2166136261;
    for (const char of value) hash = Math.imul(hash ^ char.codePointAt(0), 16777619);
    return (hash & 0x7fffffff) || 1;
  }

  function canonicalize(elements, flow) {
    const ids = new Map();
    const groups = new Map();
    const used = new Set();
    // Preserve author-supplied flow node names. Other diagrams, groups, and
    // bound text can all arrive with independently randomized IDs.
    for (const el of elements) {
      if (flow && box(el)) used.add(el.id);
    }
    let next = 0;
    function allocate(kind) {
      let id;
      do { id = kind + "-" + ++next; } while (used.has(id));
      used.add(id);
      return id;
    }
    for (const el of elements) {
      if (ids.has(el.id)) throw new Error("Ambiguous element IDs in diagram");
      ids.set(el.id, flow && box(el) ? el.id : allocate(el.type));
    }
    function lookup(id) {
      if (!ids.has(id)) throw new Error("Dangling diagram binding");
      return ids.get(id);
    }
    for (const el of elements) {
      el.id = lookup(el.id);
      for (const key of ["containerId", "frameId"]) if (el[key]) el[key] = lookup(el[key]);
      for (const key of ["startBinding", "endBinding"]) {
        if (el[key]) el[key].elementId = lookup(el[key].elementId);
      }
      for (const link of el.boundElements || []) link.id = lookup(link.id);
      el.groupIds = el.groupIds.map((id) => {
        if (!groups.has(id)) groups.set(id, allocate("group"));
        return groups.get(id);
      });
      el.seed = stableInt(el.id);
      el.versionNonce = stableInt("v1/" + el.id);
      el.updated = 1;
      el.version = 1;
    }
    return elements;
  }

  async function fromMermaid(source, theme = null) {
    await (fontReady ??= loadLabelFont());
    const {elements: items, files} = await window.VizMermaidToExcalidraw.parseMermaidToExcalidraw(source);
    if (!items?.length) throw new Error("No elements in Mermaid diagram");
    if (items.some((item) => item.type === "image") || Object.keys(files || {}).length) {
      throw new Error("This Mermaid type converts to an image. Use a Mermaid block or a native editor for this chart type.");
    }
    const flow = source.match(/^\s*(?:flowchart|graph)\b(?:[ \t]+(TD|TB|LR|RL|BT)\b)?/im);
    if (flow || /^\s*(sequenceDiagram|stateDiagram(?:-v2)?)\b/im.test(source)) sizeFlow(items);
    if (flow) sizeLoops(items, flow[1]);
    // Upstream names a connector after its endpoints. Parallel edges then
    // collide with each other, or with a node called e.g. A_B, before binding.
    const names = new Set();
    for (const item of items) {
      if (connector(item) || !item.id) continue;
      // Check before materialization. A synthetic subgraph title can share
      // a real node's ID, silently replacing the node and stealing its edges.
      if (names.has(item.id)) throw new Error("Duplicate Mermaid ID. Rename the conflicting node or subgraph.");
      names.add(item.id);
    }
    let edgeNumber = 0;
    for (const item of items) {
      if (connector(item)) {
        do { item.id = "connector-" + ++edgeNumber; } while (names.has(item.id));
      }
      paint(item, theme, flow);
    }
    const elements = window.VizExcalidraw.convertToExcalidrawElements(items, {regenerateIds: false});
    if (elements.length < items.length) throw new Error("Some Mermaid elements could not be converted");
    const appState = {};
    if (flow) appState.excalidrawDiagramDirection = (flow[1] || "TD").toUpperCase();
    if (theme) {
      appState.excalidrawDiagramTheme = theme.name;
      appState.excalidrawDiagramMode = theme.mode;
      appState.viewBackgroundColor = theme.background;
      appState.gridSize = 20;
    }
    return {type: "excalidraw", version: 2, source: "https://excalidraw.com",
      elements: canonicalize(elements, flow), appState, files: {}};
  }

  function initialState(original) {
    const background = original.viewBackgroundColor || "#ffffff";
    // Authored palettes are shown literally in the editor's light mode.
    // Its default near-black pen is invisible on a dark authored canvas.
    let stroke = "#1e1e1e";
    if (/^#[0-9a-f]{6}$/i.test(background)) {
      const [r, g, b] = background.slice(1).match(/../g).map(hex => {
        const v = parseInt(hex, 16) / 255;
        return v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4;
      });
      if (.2126*r + .7152*g + .0722*b < .22) stroke = "#ffffff";
    }
    return {viewBackgroundColor: background, gridSize: original.gridSize ?? null,
      currentItemStrokeColor: stroke};
  }

  function fit(api, editing) {
    api.scrollToContent(api.getSceneElements(), {
      fitToViewport: true, viewportZoomFactor: editing ? .66 : .9, animate: false,
    });
  }

  window.DiagramTools = {fromMermaid, initialState, fit};
})();
