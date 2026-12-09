/* UI Gallery for Figma: builds a copied UI Gallery style as auto layout frames.
   The site's Figma button copies SVG with a layout tree inside <metadata id="ug-layout">;
   ui.html reads that tree and sends it here. Schema: see src/assets/js/figma.js (toTree). */

figma.showUI(__html__, { width: 300, height: 196, themeColors: true });

var WEIGHTS = {
  100: ["Thin", "Hairline"], 200: ["ExtraLight", "Extra Light", "UltraLight"], 300: ["Light"], 400: ["Regular", "Normal", "Book"],
  500: ["Medium"], 600: ["SemiBold", "Semi Bold", "DemiBold"], 700: ["Bold"], 800: ["ExtraBold", "Extra Bold", "UltraBold"], 900: ["Black", "Heavy"]
};
var FALLBACK = {
  "jetbrains mono": ["JetBrains Mono", "Roboto Mono", "Source Code Pro", "IBM Plex Mono", "Courier New"],
  "georgia": ["Georgia", "Times New Roman", "Noto Serif"],
  "": ["Inter", "Roboto", "Arial"]
};
var available = null; /* family (lower case) → [style names] */

function styleWeight(style) {
  var s = style.replace(/italic|oblique/gi, "").trim().toLowerCase().replace(/\s+/g, "");
  if (!s) return 400;
  for (var w in WEIGHTS) if (WEIGHTS[w].some(function (n) { return n.toLowerCase().replace(/\s+/g, "") === s; })) return +w;
  return 400;
}
function pickStyle(styles, weight, italic) {
  var best = null, bestScore = Infinity;
  styles.forEach(function (st) {
    var it = /italic|oblique/i.test(st), score = Math.abs(styleWeight(st) - weight) + (it === !!italic ? 0 : 1000);
    if (score < bestScore) { best = st; bestScore = score; }
  });
  return best;
}
async function fontsIndex() {
  if (available) return available;
  available = {};
  (await figma.listAvailableFontsAsync()).forEach(function (f) {
    var k = f.fontName.family.toLowerCase(); (available[k] = available[k] || { family: f.fontName.family, styles: [] }).styles.push(f.fontName.style);
  });
  return available;
}
/* the closest font this file can use for a family, weight and slant */
async function resolveFont(family, weight, italic) {
  var idx = await fontsIndex(), key = (family || "").toLowerCase();
  var chain = [family].concat(FALLBACK[key] || []).concat(FALLBACK[""]);
  for (var i = 0; i < chain.length; i++) {
    var hit = chain[i] && idx[chain[i].toLowerCase()];
    if (hit) { var st = pickStyle(hit.styles, weight || 400, italic); if (st) return { family: hit.family, style: st }; }
  }
  return { family: "Inter", style: "Regular" };
}

function rgb(c) { return { r: c.r, g: c.g, b: c.b }; }
function paint(p) {
  if (!p) return null;
  if (p.k === "S") return { type: "SOLID", color: rgb(p.c), opacity: p.c.a == null ? 1 : p.c.a };
  var type = { L: "GRADIENT_LINEAR", R: "GRADIENT_RADIAL", A: "GRADIENT_ANGULAR" }[p.k];
  if (!type) return null;
  return { type: type, gradientTransform: p.m, gradientStops: p.st.map(function (s) { return { position: Math.min(1, Math.max(0, s.p)), color: { r: s.c.r, g: s.c.g, b: s.c.b, a: s.c.a == null ? 1 : s.c.a } }; }) };
}
function paints(list) { return (list || []).map(paint).filter(Boolean); }
function effects(list) {
  return (list || []).map(function (e) {
    if (e.k === "D" || e.k === "I") return { type: e.k === "D" ? "DROP_SHADOW" : "INNER_SHADOW", color: { r: e.c.r, g: e.c.g, b: e.c.b, a: e.c.a == null ? 1 : e.c.a }, offset: { x: e.x || 0, y: e.y || 0 }, radius: Math.max(0, e.b || 0), spread: e.s || 0, visible: true, blendMode: "NORMAL" };
    if (e.k === "BB") return { type: "BACKGROUND_BLUR", radius: e.b, visible: true };
    if (e.k === "LB") return { type: "LAYER_BLUR", radius: e.b, visible: true };
    return null;
  }).filter(Boolean);
}

var count = 0;
function base(node, n) {
  node.name = n.n || node.name;
  if (n.op != null && n.op < 1) node.opacity = n.op;
  if (n.fx) node.effects = effects(n.fx);
}
function decorate(f, n) {
  f.fills = paints(n.fills);
  if (n.stroke) {
    var sp = n.stroke.p ? paint(n.stroke.p) : paint({ k: "S", c: n.stroke.c });
    if (sp) {
      f.strokes = [sp]; f.strokeAlign = "INSIDE";
      var w = n.stroke.w || [1, 1, 1, 1];
      if (w[0] === w[1] && w[1] === w[2] && w[2] === w[3]) f.strokeWeight = w[0];
      else { f.strokeTopWeight = w[0]; f.strokeRightWeight = w[1]; f.strokeBottomWeight = w[2]; f.strokeLeftWeight = w[3]; }
      if (n.stroke.dash) f.dashPattern = n.stroke.dash;
    }
  }
  if (n.r) { f.topLeftRadius = n.r[0]; f.topRightRadius = n.r[1]; f.bottomRightRadius = n.r[2]; f.bottomLeftRadius = n.r[3]; }
  f.clipsContent = !!n.clip;
}
var ALIGN = { MIN: "MIN", CENTER: "CENTER", MAX: "MAX", SB: "SPACE_BETWEEN", BASELINE: "BASELINE" };

async function buildFrame(n) {
  var f = figma.createFrame(); count++;
  base(f, n); decorate(f, n);
  var L = n.L || { m: "H", sp: 0, pad: [0, 0, 0, 0], pa: "MIN", ca: "MIN" };
  f.layoutMode = L.m === "V" ? "VERTICAL" : "HORIZONTAL";
  f.paddingTop = L.pad[0]; f.paddingRight = L.pad[1]; f.paddingBottom = L.pad[2]; f.paddingLeft = L.pad[3];
  f.primaryAxisAlignItems = ALIGN[L.pa] || "MIN";
  f.counterAxisAlignItems = L.ca === "BASELINE" && L.m === "V" ? "MIN" : (ALIGN[L.ca] === "SPACE_BETWEEN" ? "MIN" : ALIGN[L.ca] || "MIN");
  if (L.pa !== "SB") f.itemSpacing = L.sp || 0;
  if (L.wrap && f.layoutMode === "HORIZONTAL") { f.layoutWrap = "WRAP"; f.counterAxisSpacing = L.csp || 0; }
  f.resize(Math.max(0.01, n.w), Math.max(0.01, n.h));
  f.layoutSizingHorizontal = "FIXED"; f.layoutSizingVertical = "FIXED";
  var kids = n.kids || [];
  for (var i = 0; i < kids.length; i++) {
    var k = kids[i], child = await build(k);
    if (!child) continue;
    f.appendChild(child);
    place(child, k, f);
  }
  return f;
}
async function buildText(n) {
  var t = figma.createText(); count++;
  base(t, n);
  var runs = n.runs && n.runs.length ? n.runs : [{ a: 0, b: (n.chars || "").length, f: "Inter", w: 400, s: 14, c: { r: 0, g: 0, b: 0, a: 1 } }];
  var fonts = [];
  for (var i = 0; i < runs.length; i++) { var fn = await resolveFont(runs[i].f, runs[i].w, runs[i].i); runs[i]._font = fn; if (!fonts.some(function (x) { return x.family === fn.family && x.style === fn.style; })) fonts.push(fn); }
  await Promise.all(fonts.map(function (fn) { return figma.loadFontAsync(fn); }));
  t.fontName = runs[0]._font;
  t.characters = n.chars || "";
  var len = t.characters.length;
  runs.forEach(function (r) {
    var a = Math.max(0, Math.min(len, r.a)), b = Math.max(a, Math.min(len, r.b)); if (b <= a) return;
    t.setRangeFontName(a, b, r._font);
    if (r.s) t.setRangeFontSize(a, b, r.s);
    if (r.c) t.setRangeFills(a, b, [{ type: "SOLID", color: rgb(r.c), opacity: r.c.a == null ? 1 : r.c.a }]);
    t.setRangeTextDecoration(a, b, r.d === "U" ? "UNDERLINE" : r.d === "S" ? "STRIKETHROUGH" : "NONE");
    if (r.ls) t.setRangeLetterSpacing(a, b, { value: r.ls, unit: "PIXELS" });
    t.setRangeLineHeight(a, b, r.lh ? { value: r.lh, unit: "PIXELS" } : { unit: "AUTO" });
    if (r.tc) t.setRangeTextCase(a, b, r.tc === "U" ? "UPPER" : r.tc === "L" ? "LOWER" : "TITLE");
  });
  if (n.gf) { var g = paint(n.gf); if (g) t.fills = [g]; }
  t.textAlignHorizontal = n.al || "LEFT";
  if (n.trunc) { t.textAutoResize = "HEIGHT"; t.textTruncation = "ENDING"; t.maxLines = Math.max(1, n.lines || 1); }
  if (n.auto === "WH") t.textAutoResize = "WIDTH_AND_HEIGHT";
  else { t.textAutoResize = n.auto === "NONE" ? "NONE" : "HEIGHT"; t.resize(Math.max(1, n.w), Math.max(1, n.h)); }
  if (n.auto === "NONE") t.textAlignVertical = "CENTER";
  return t;
}
function buildVector(n) {
  var v = figma.createNodeFromSvg(n.svg); count++;
  base(v, n); v.fills = [];
  return v;
}
async function build(n) {
  if (n.t === "T") return buildText(n);
  if (n.t === "V") return n.svg ? buildVector(n) : null;
  return buildFrame(n);
}
var SIZING = { HUG: "HUG", FIXED: "FIXED", FILL: "FILL" };
/* size and position a child once it sits in its auto layout parent */
function place(child, n, parent) {
  var sz = n.sz || {};
  if (n.abs) {
    child.layoutPositioning = "ABSOLUTE";
    child.x = n.x || 0; child.y = n.y || 0;
    if (n.t !== "T" || n.auto !== "WH") try { child.resize(Math.max(0.01, n.w), Math.max(0.01, n.h)); } catch (e) {}
    return;
  }
  var h = SIZING[sz.h] || "FIXED", v = SIZING[sz.v] || "FIXED";
  if (child.type !== "FRAME" && child.type !== "TEXT") { if (h === "HUG") h = "FIXED"; if (v === "HUG") v = "FIXED"; }
  if (child.type === "FRAME" && n.t === "V") { h = h === "FILL" ? "FILL" : "FIXED"; v = v === "FILL" ? "FILL" : "FIXED"; }
  try { child.layoutSizingHorizontal = h; } catch (e) { child.layoutSizingHorizontal = "FIXED"; }
  try { child.layoutSizingVertical = v; } catch (e) { child.layoutSizingVertical = "FIXED"; }
}
/* hugging frames are set last, inside out, so they shrink around children that are already sized */
function settle(node, n) {
  if (node.type !== "FRAME" || n.t !== "F") return;
  var kids = (n.kids || []).filter(function (k) { return k.t !== "V" || k.svg; });
  node.children.forEach(function (c, i) { if (kids[i]) settle(c, kids[i]); });
  var sz = n.sz || {};
  if (sz.h === "HUG") try { node.layoutSizingHorizontal = "HUG"; } catch (e) {}
  if (sz.v === "HUG") try { node.layoutSizingVertical = "HUG"; } catch (e) {}
}

figma.ui.onmessage = async function (msg) {
  if (!msg || msg.type !== "build") return;
  try {
    count = 0;
    var tree = msg.tree, root = await build(tree);
    figma.currentPage.appendChild(root);
    settle(root, tree);
    if (root.layoutSizingHorizontal === "FILL") root.layoutSizingHorizontal = "FIXED";
    if (root.layoutSizingVertical === "FILL") root.layoutSizingVertical = "FIXED";
    var c = figma.viewport.center;
    root.x = Math.round(c.x - root.width / 2); root.y = Math.round(c.y - root.height / 2);
    figma.currentPage.selection = [root];
    figma.viewport.scrollAndZoomIntoView([root]);
    figma.ui.postMessage({ type: "done", name: root.name, frames: count });
  } catch (e) {
    figma.ui.postMessage({ type: "error", message: e && e.message ? e.message : String(e) });
  }
};
