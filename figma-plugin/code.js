/* Kalai Kit for Figma: builds a copied Kalai Kit style as auto layout frames, or a look with every state as a
   component set (variants, text and icon properties, usage notes), and adds the design tokens as variables.
   The site's Figma button copies SVG with a layout tree inside <metadata id="ug-layout">;
   ui.html reads that tree and sends it here. Schema: see src/assets/js/figma.js (toTree). */

figma.showUI(__html__, { width: 320, height: 300, themeColors: true });

/* the design tokens, written in by tools/build.py when it zips the plugin: primitives, and per mode each
   semantic name with its value and the primitive it points at */
var TOKENS = /*@TOKENS*/null;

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
var BIND = null; /* hex → variable, for the mode the style was copied in; null when the file has no Kalai Kit variables */
function hexOf(c) { return "#" + [c.r, c.g, c.b].map(function (v) { return ("0" + Math.round(v * 255).toString(16)).slice(-2); }).join(""); }
function bound(p) {
  if (!BIND || !p || p.type !== "SOLID") return p;
  var v = BIND[hexOf(p.color)];
  return v ? figma.variables.setBoundVariableForPaint(p, "color", v) : p;
}
function paints(list) { return (list || []).map(paint).filter(Boolean).map(bound); }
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
    var sp = bound(n.stroke.p ? paint(n.stroke.p) : paint({ k: "S", c: n.stroke.c }));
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
  if (n.ov) { f.clipsContent = true; f.overflowDirection = n.ov === "H" ? "HORIZONTAL" : n.ov === "V" ? "VERTICAL" : "BOTH"; }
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
    if (r.c) t.setRangeFills(a, b, [bound({ type: "SOLID", color: rgb(r.c), opacity: r.c.a == null ? 1 : r.c.a })]);
    t.setRangeTextDecoration(a, b, r.d === "U" ? "UNDERLINE" : r.d === "S" ? "STRIKETHROUGH" : "NONE");
    if (r.ls) t.setRangeLetterSpacing(a, b, { value: r.ls, unit: "PIXELS" });
    t.setRangeLineHeight(a, b, r.lh ? { value: r.lh, unit: "PIXELS" } : { unit: "AUTO" });
    if (r.tc) t.setRangeTextCase(a, b, r.tc === "U" ? "UPPER" : r.tc === "L" ? "LOWER" : "TITLE");
  });
  if (n.gf) { var g = paint(n.gf); if (g) t.fills = [g]; }
  t.textAlignHorizontal = n.al || "LEFT";
  if (n.trunc) { t.textAutoResize = "HEIGHT"; t.textTruncation = "ENDING"; t.maxLines = Math.max(1, n.lines || 1); }
  if (n.auto === "WH") t.textAutoResize = "WIDTH_AND_HEIGHT";
  else {
    /* a one-line label was measured by the browser; Figma's text engine (or a stand-in font when the file
       lacks the family) can come out a fraction wider, so the box gets at least the natural width and never wraps */
    var w = n.w;
    if ((n.lines || 1) === 1 && !n.trunc && n.auto !== "NONE") { t.textAutoResize = "WIDTH_AND_HEIGHT"; w = Math.max(w, Math.ceil(t.width)); }
    t.textAutoResize = n.auto === "NONE" ? "NONE" : "HEIGHT"; t.resize(Math.max(1, w), Math.max(1, n.h));
  }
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

/* ---- variables: "UI Gallery primitives" (raw colours) and "UI Gallery theme" (semantic names, Light and Dark
   modes, pointing at the primitives). Running it again updates the values instead of adding copies. */
/* these four names were set when the product was called UI Gallery; they stay, so a file made then is still found */
var PRIM = "UI Gallery primitives", THEME = "UI Gallery theme";
function rgbHex(h) { return { r: parseInt(h.substr(1, 2), 16) / 255, g: parseInt(h.substr(3, 2), 16) / 255, b: parseInt(h.substr(5, 2), 16) / 255, a: 1 }; }
async function findTheme() {
  var cols = await figma.variables.getLocalVariableCollectionsAsync();
  var theme = cols.filter(function (c) { return c.name === THEME; })[0];
  if (!theme) return null;
  var vars = await figma.variables.getLocalVariablesAsync();
  var byName = {}; vars.forEach(function (v) { if (v.variableCollectionId === theme.id) byName[v.name] = v; });
  var mode = function (name) { var m = theme.modes.filter(function (x) { return x.name === name; })[0]; return m ? m.modeId : null; };
  return { collection: theme, vars: byName, light: mode("Light") || theme.modes[0].modeId, dark: mode("Dark") };
}
async function makeVariables() {
  if (!TOKENS) throw new Error("this copy of the plugin has no tokens; download it again from Kalai Kit");
  var cols = await figma.variables.getLocalVariableCollectionsAsync(), vars = await figma.variables.getLocalVariablesAsync();
  function coll(name) { return cols.filter(function (c) { return c.name === name; })[0] || figma.variables.createVariableCollection(name); }
  function variable(c, name, type) {
    return vars.filter(function (v) { return v.variableCollectionId === c.id && v.name === name; })[0] || figma.variables.createVariable(name, c, type);
  }
  var prim = coll(PRIM), theme = coll(THEME), note = "", made = 0;
  prim.renameMode(prim.modes[0].modeId, "Value");
  var light = (theme.modes.filter(function (m) { return m.name === "Light"; })[0] || theme.modes[0]).modeId;
  theme.renameMode(light, "Light");
  var dm = theme.modes.filter(function (m) { return m.name === "Dark"; })[0], dark = dm ? dm.modeId : null;
  if (!dark) { try { dark = theme.addMode("Dark"); } catch (e) { note = " This plan allows one mode, so only Light was added."; } }
  var P = {};
  Object.keys(TOKENS.primitives).forEach(function (k) {
    var v = variable(prim, k.replace(/^color\./, "").replace(/\./g, "/"), "COLOR");
    v.setValueForMode(prim.modes[0].modeId, rgbHex(TOKENS.primitives[k])); v.hiddenFromPublishing = true; P[k] = v; made++;
  });
  TOKENS.names.forEach(function (n) {
    var kind = TOKENS.type[n]; if (kind === "shadow" || kind === "duration" || kind === "easing") return;  /* variables can't hold a shadow, a time or a curve */
    var num = kind === "number" || kind === "dimension", v = variable(theme, n, num ? "FLOAT" : "COLOR");
    v.description = TOKENS.description[n] || "";
    [["light", light], ["dark", dark]].forEach(function (pair) {
      if (!pair[1]) return;
      var alias = TOKENS.alias[pair[0]][n], val = TOKENS[pair[0]][n];
      v.setValueForMode(pair[1], alias && P[alias] ? figma.variables.createVariableAlias(P[alias]) : (num ? parseFloat(val) : rgbHex(val)));
    });
    made++;
  });
  return { count: made, note: note };
}
/* colours that are exactly one semantic token in the copied mode get bound to it; white and the dark
   background stand for several tokens (bg, on-accent, on-danger), so they stay plain */
async function binder(mode) {
  var th = await findTheme(); if (!th || !TOKENS) return null;
  var vals = TOKENS[mode === "dark" ? "dark" : "light"], seen = {}, map = {};
  TOKENS.names.forEach(function (n) { if (TOKENS.type[n] === "color") seen[vals[n]] = (seen[vals[n]] || 0) + 1; });
  TOKENS.names.forEach(function (n) { if (TOKENS.type[n] === "color" && seen[vals[n]] === 1 && th.vars[n]) map[vals[n]] = th.vars[n]; });
  return { map: map, theme: th };
}

/* ---- one tree → a frame on the page, sized */
async function place1(tree) {
  var root = await build(tree);
  figma.currentPage.appendChild(root);
  settle(root, tree);
  if (root.layoutSizingHorizontal === "FILL") root.layoutSizingHorizontal = "FIXED";
  if (root.layoutSizingVertical === "FILL") root.layoutSizingVertical = "FIXED";
  return root;
}
function walk(node, fn) { fn(node); if ("children" in node) node.children.forEach(function (c) { walk(c, fn); }); }
var WORDS = { msg: "Message", desc: "Description", lbl: "Label", val: "Value", btn: "Button", txt: "Text", ttl: "Title", sub: "Subtitle", ph: "Placeholder" };
function label(name) {
  var s = String(name || "").replace(/^.*__/, "").replace(/[-_]+/g, " ").trim().toLowerCase();
  s = s.split(" ").map(function (w) { return WORDS[w] ? WORDS[w].toLowerCase() : w; }).join(" ");
  return s ? s.charAt(0).toUpperCase() + s.slice(1) : "Text";
}
/* text layers become text properties and icons a show/hide property, matched across variants by name and order */
function addProperties(set) {
  var first = set.children[0], texts = [], icons = [], props = 0;
  walk(first, function (n) { if (n.type === "TEXT" && texts.length < 4) texts.push(n.name); });
  walk(first, function (n) { if (n !== first && /icon|glyph/i.test(n.name) && icons.length < 1) icons.push(n.name); });
  var used = {};
  function unique(nm) { var k = nm, i = 2; while (used[k]) k = nm + " " + i++; used[k] = 1; return k; }
  texts.forEach(function (nm, idx) {
    var occ = texts.slice(0, idx).filter(function (x) { return x === nm; }).length, sample = null;
    walk(first, function (n) { if (n.type === "TEXT" && n.name === nm && sample === null) { if (occ === 0) sample = n; else occ--; } });
    if (!sample || !sample.characters) return;
    var id = set.addComponentProperty(unique(label(nm)), "TEXT", sample.characters); props++;
    set.children.forEach(function (variant) {
      var k = texts.slice(0, idx).filter(function (x) { return x === nm; }).length, hit = null;
      walk(variant, function (n) { if (n.type === "TEXT" && n.name === nm && hit === null) { if (k === 0) hit = n; else k--; } });
      if (hit) try { hit.componentPropertyReferences = { characters: id }; } catch (e) {}
    });
  });
  icons.forEach(function (nm) {
    var id = set.addComponentProperty(unique("Show " + label(nm).toLowerCase()), "BOOLEAN", true); props++;
    var hits = [];
    set.children.forEach(function (variant) {
      var hit = null; walk(variant, function (n) { if (n !== variant && n.name === nm && hit === null) hit = n; });
      if (hit) { hits.push(hit); try { hit.componentPropertyReferences = { visible: id }; } catch (e) {} }
    });
    try { if (swapIcons(set, nm, hits, id, unique(label(nm)))) props++; } catch (e) {}
  });
  return props;
}
/* the icon becomes an instance of its own component, with an Instance swap property on the set: pick another icon
   from the file and every variant follows. Variants whose icon is a different drawing (a spinner) keep theirs. */
var ICONS_FRAME = "UI Gallery icons";
function sig(n) { var s = []; walk(n, function (x) { if (x.type === "VECTOR") s.push((x.vectorPaths || []).map(function (p) { return p.data; }).join("|")); }); return Math.round(n.width) + "x" + Math.round(n.height) + ":" + s.join(";"); }
function iconShelf() {
  var f = figma.currentPage.children.filter(function (n) { return n.type === "FRAME" && n.name === ICONS_FRAME; })[0];
  if (f) return f;
  f = figma.createFrame(); f.name = ICONS_FRAME; f.fills = [];
  f.layoutMode = "HORIZONTAL"; f.layoutWrap = "WRAP"; f.itemSpacing = 16; f.counterAxisSpacing = 16;
  f.paddingTop = f.paddingRight = f.paddingBottom = f.paddingLeft = 16; f.primaryAxisSizingMode = "AUTO"; f.counterAxisSizingMode = "AUTO";
  figma.currentPage.appendChild(f); return f;
}
function swapIcons(set, nm, hits, visId, propName) {
  if (!hits.length) return false;
  var key = sig(hits[0]), same = hits.filter(function (h) { return sig(h) === key; }); if (!same.length) return false;
  var base = same[0], comp = figma.createComponent();
  comp.name = "Icon / " + (set.name || "Kalai Kit") + " / " + label(nm); comp.fills = []; comp.clipsContent = false;
  comp.resize(Math.max(1, base.width), Math.max(1, base.height));
  var art = base.clone(); comp.appendChild(art); art.x = 0; art.y = 0;
  iconShelf().appendChild(comp); swapped.push(comp);
  var swapId = set.addComponentProperty(propName, "INSTANCE_SWAP", comp.id);
  same.forEach(function (h) {
    var inst = comp.createInstance(), parent = h.parent, at = parent.children.indexOf(h);
    parent.insertChild(at, inst);
    inst.name = h.name; inst.opacity = h.opacity; inst.visible = h.visible;
    if ("layoutPositioning" in h && parent.layoutMode && parent.layoutMode !== "NONE") {
      inst.layoutPositioning = h.layoutPositioning;
      if (h.layoutPositioning === "ABSOLUTE") { inst.x = h.x; inst.y = h.y; }
      inst.layoutAlign = h.layoutAlign; inst.layoutGrow = h.layoutGrow;
    } else { inst.x = h.x; inst.y = h.y; }
    var from = [], to = []; walk(h, function (x) { from.push(x); }); walk(inst, function (x) { to.push(x); });
    for (var i = 1; i < Math.min(from.length, to.length); i++) {
      if (from[i].type !== to[i].type) continue;
      try { if ("fills" in from[i]) to[i].fills = from[i].fills; if ("strokes" in from[i]) to[i].strokes = from[i].strokes; } catch (e) {}
    }
    h.remove();
    try { inst.componentPropertyReferences = { visible: visId, mainComponent: swapId }; } catch (e) {}
  });
  return true;
}
var swapped = [];
/* ---- a counter that counts: a number input's steppers change a prototype variable that its value shows. Down stops
   at 0 (a conditional), up adds one step. The variable sits in the "UI Gallery prototype" collection. */
var PROTO = "UI Gallery prototype";
function find(root, test) { var hit = null; walk(root, function (n) { if (!hit && n !== root && test(n)) hit = n; }); return hit; }
async function addCounter(set) {
  if (!/^Number inputs\//.test(set.name || "")) return 0;
  var rest = set.children[0], val = find(rest, function (n) { return n.type === "TEXT" && n.name === "value"; });
  var down = find(rest, function (n) { return n.name === "step"; }), up = find(rest, function (n) { return n.name === "step 2"; });
  if (!val || !down || !up) return 0;
  var start = parseFloat(String(val.characters).replace(/[^0-9.\-]/g, "")); if (!isFinite(start)) return 0;
  var cols = await figma.variables.getLocalVariableCollectionsAsync();
  var col = cols.filter(function (c) { return c.name === PROTO; })[0] || figma.variables.createVariableCollection(PROTO);
  var v = figma.variables.createVariable((set.name || "Number") + " value", col, "FLOAT");
  v.setValueForMode(col.defaultModeId, start); v.scopes = ["TEXT_CONTENT"];
  var me = { type: "VARIABLE_ALIAS", resolvedType: "FLOAT", value: { type: "VARIABLE_ALIAS", id: v.id } };
  function num(x) { return { type: "FLOAT", resolvedType: "FLOAT", value: x }; }
  function set1(fn) { return { type: "SET_VARIABLE", variableId: v.id, variableValue: { type: "EXPRESSION", resolvedType: "FLOAT", value: { expressionFunction: fn, expressionArguments: [me, num(1)] } } }; }
  /* Set variable and conditional actions need a paid Figma plan: try them before anything is bound, and leave the
     file as it was when Figma says no (the steppers keep their hover and press states either way) */
  try {
    await up.setReactionsAsync([{ trigger: { type: "ON_CLICK" }, actions: [set1("ADDITION")] }]);
    await down.setReactionsAsync([{ trigger: { type: "ON_CLICK" }, actions: [{ type: "CONDITIONAL", conditionalBlocks: [
      { condition: { type: "EXPRESSION", resolvedType: "BOOLEAN", value: { expressionFunction: "GREATER_THAN", expressionArguments: [me, num(0)] } }, actions: [set1("SUBTRACTION")] }] }] }]);
  } catch (e) {
    try { await up.setReactionsAsync([]); await down.setReactionsAsync([]); } catch (e2) {}
    v.remove(); if (!col.variableIds.length) col.remove();
    return -1;
  }
  var bound = 0;
  set.children.forEach(function (variant) {
    var t = find(variant, function (n) { return n.type === "TEXT" && n.name === "value"; });
    if (t && parseFloat(String(t.characters).replace(/[^0-9.\-]/g, "")) === start) try { t.setBoundVariable("characters", v); bound++; } catch (e) {}
  });
  if (!bound) { await up.setReactionsAsync([]); await down.setReactionsAsync([]); v.remove(); if (!col.variableIds.length) col.remove(); return 0; }
  return 2;
}
/* ---- interactions: in a prototype the variants behave like the real control.
   Pointer and keys: rest → Hover while hovering, → Pressed while pressing, Tab → Focus; Enter or Space on Focus does
   what a click does. Click: flips a pair (Off ↔ On, Closed ↔ Open, Collapsed ↔ Expanded), opens, selects, picks up,
   edits, or starts the work the control does (Saving, Uploading, Verifying…). Work then finishes on its own:
   busy → done (Saved, Done, Accepted…) or back to rest, and a passing confirmation (Saved, Copied) fades back to
   rest. Errors retry on click; a field in error goes back to Focus.
   Disabled, read-only and locked variants get none. Motion has a job: 120 ms for pointer feedback, a quick spring
   when something flips, a gentle spring when something opens, a dissolve when work finishes. Change any of it in
   Figma's Prototype tab. */
var ROLE = {
  hover: /\bhover/i, press: /^(pressed|press|active|dragging)$|^pressed\b/i, focus: /\bfocus/i,
  inert: /disabled|read-only|view only|locked|deactivated|unavailable|no access|signed out|not set/i,
  error: /error|fail|couldn.?t|not sent|wrong|expired|invalid|conflict/i
};
var BUSY = ["working", "saving", "uploading", "sending", "verifying", "updating", "loading earlier", "loading panel", "loading"];
/* where finished work lands (else back to rest), and the confirmations that fade back to rest on their own */
var LANDS = { working: ["done"], saving: ["saved", "complete"], uploading: ["done"], verifying: ["accepted"], updating: ["filtered"], "loading earlier": ["all loaded"] };
var FLEETING = ["saved", "copied", "approved"];
/* [from, to, trigger, motion]: named moves that beat the general rules. "rest" is the set's resting variant;
   triggers: click, enter (Enter key), down (Down arrow), auto (after a pause, in seconds) */
var MOVES = [
  ["off", "on", "click", "flip"], ["on", "off", "click", "flip"], ["unchecked", "checked", "click", "flip"], ["checked", "unchecked", "click", "flip"],
  ["collapsed", "expanded", "click", "open"], ["expanded", "collapsed", "click", "open"], ["closed", "open", "click", "open"], ["open", "closed", "click", "open"],
  ["first open", "all open", "click", "open"], ["all open", "all closed", "click", "open"], ["all closed", "first open", "click", "open"],
  ["unselected", "selected", "click", "quick"], ["selected", "unselected", "click", "quick"],
  ["open", "filled", "click", "quick"], ["filled", "open", "click", "open"], ["empty", "open", "click", "open"],
  ["rest", "open", "click", "open"], ["rest", "menu open", "click", "open"], ["menu open", "rest", "click", "open"],
  ["rest", "picked up", "click", "flip"], ["picked up", "rest", "click", "flip"], ["focus", "move panel", "enter", "open"],
  ["rest", "copied", "click", "fade"], ["rest", "collapsed rail", "click", "open"], ["collapsed rail", "rest", "click", "open"],
  ["rest", "day open", "click", "open"], ["day open", "rest", "click", "open"], ["rest", "move panel", "click", "open"], ["move panel", "rest", "click", "open"],
  ["rest", "selected", "click", "quick"], ["selected", "rest", "click", "quick"], ["rest", "all selected", "click", "quick"], ["all selected", "rest", "click", "quick"],
  ["rest", "editing", "click", "quick"], ["editing", "saving", "enter", "fade"],
  ["rest", "replying", "click", "open"], ["replying", "sending", "enter", "fade"], ["sending", "rest", 1.2, "fade"],
  ["rest", "unsaved", "click", "quick"], ["unsaved", "saving", "click", "fade"],
  ["empty", "partly filled", "click", "quick"], ["partly filled", "complete", "click", "quick"], ["complete", "verifying", 0.5, "fade"], ["verifying", "accepted", 1.2, "fade"],
  ["rest", "typed", "click", "quick"], ["typed", "active result", "down", "quick"], ["active result", "rest", "enter", "fade"],
  ["rest", "unread only", "click", "quick"], ["unread only", "rest", "click", "quick"],
  ["updating", "filtered", 1.2, "fade"], ["filtered", "rest", "click", "quick"],
  ["rest", "loading earlier", "click", "fade"], ["loading earlier", "all loaded", 1.2, "fade"],
  ["rest", "loading panel", "click", "fade"], ["working", "slow", 2, "fade"], ["slow", "done", 2, "fade"], ["saving", "on", 1, "flip"],
  ["open", "rest", "click", "open"],  /* a Creative fold closes again */
  ["start", "end", 0.4, "open"], ["end", "start", "click", "fade"]  /* a Creative arrival plays, and a click plays it again */
];
var MOTION = { pointer: ["SMART_ANIMATE", "EASE_OUT", 0.12], quick: ["SMART_ANIMATE", "EASE_OUT", 0.16], flip: ["SMART_ANIMATE", "QUICK", 0.3],
  open: ["SMART_ANIMATE", "GENTLE", 0.35], fade: ["DISSOLVE", "EASE_OUT", 0.2], spring: ["SMART_ANIMATE", "BOUNCY", 0.5] };
var KEYS = { enter: [13], space: [32], tab: [9], down: [40] };
function stateOf(v) { var p = v.variantProperties || {}; return String(p.State || p.state || "").trim(); }
function trig(t) {
  if (typeof t === "number") return { type: "AFTER_TIMEOUT", timeout: t };
  if (KEYS[t]) return { type: "ON_KEY_DOWN", device: "KEYBOARD", keyCodes: KEYS[t] };
  return { type: { click: "ON_CLICK", hover: "ON_HOVER", press: "ON_PRESS" }[t] };
}
function go(dest, motion) {
  var m = MOTION[motion] || MOTION.quick;
  return [{ type: "NODE", destinationId: dest.id, navigation: "CHANGE_TO", preserveScrollPosition: false,
            transition: { type: m[0], easing: { type: m[1] }, duration: m[2] } }];
}
/* which moves a set gets: {moves: {variant id: [{trigger, to, motion}]}, count}; no trigger twice on one variant */
function plan(variants) {
  var by = {}, list = [];
  variants.forEach(function (v) { var s = stateOf(v).toLowerCase().replace(/’/g, "'"); if (s && !by[s]) { by[s] = v; list.push(s); } });
  var role = function (s) { return ROLE.hover.test(s) ? "hover" : ROLE.press.test(s) ? "press" : ROLE.focus.test(s) ? "focus" : ROLE.inert.test(s) ? "inert" : null; };
  /* rest: the first plain variant (the hover, press and focus variants are drawn from it); a picker that lists
     Open first rests on Empty, closed */
  var first = list.filter(function (s) { return !role(s) && BUSY.indexOf(s) < 0 && FLEETING.indexOf(s) < 0 && !ROLE.error.test(s) && !(s === "open" && by.empty); })[0];
  var rest = list[0] && BUSY.indexOf(list[0]) < 0 ? first : null;
  var pick = function (re) { return list.filter(function (s) { return re.test(s); })[0]; };
  var hover = pick(ROLE.hover), press = pick(ROLE.press), focus = pick(ROLE.focus);
  var busy = BUSY.filter(function (s) { return by[s]; })[0], field = !!(by.filled || by.empty || by.typed);
  /* a click starts work (Saving, Working…); plain Loading only for an action, like a button that loads, not for data */
  var starts = BUSY.filter(function (s) { return by[s] && (s !== "loading" || (press && !field && !list.some(function (x) { return ROLE.error.test(x); }))); })[0];
  var out = {}, n = 0;
  function add(from, t, to, motion) {
    if (!from || !to || from === to || !by[from] || !by[to] || role(from) === "inert") return;
    var key = JSON.stringify(trig(t).type + (KEYS[t] || "")), id = by[from].id, rows = out[id] = out[id] || [];
    if (rows.some(function (r) { return r.key === key; })) return;
    rows.push({ key: key, trigger: trig(t), to: by[to], motion: motion }); n++;
  }
  var named = function (s) { return s === "rest" ? rest : s; };
  MOVES.forEach(function (m) { add(named(m[0]), m[2], named(m[1]), m[3]); });
  /* what a click on the resting control does when no named move says */
  var clickTo = (out[rest && by[rest].id] || []).filter(function (r) { return r.trigger.type === "ON_CLICK"; }).map(function (r) { return [r.to, r.motion]; })[0];
  if (!clickTo && rest && starts) { add(rest, "click", starts, "fade"); clickTo = [by[starts], "fade"]; }
  var clickName = clickTo ? list.filter(function (s) { return by[s] === clickTo[0]; })[0] : null;
  if (rest) {
    add(rest, "hover", hover, "pointer"); add(rest, "press", press, "pointer"); add(rest, "tab", focus, "pointer");
    if (!clickName && focus && field) add(rest, "click", focus, "pointer");  /* clicking a field focuses it */
  }
  add(hover, "press", press, "pointer");
  if (clickName) { add(hover, "click", clickName, clickTo[1]); add(focus, "enter", clickName, clickTo[1]); add(focus, "space", clickName, clickTo[1]); }
  else if (focus && by.filled) { add(hover, "click", focus, "pointer"); add(focus, "enter", "filled", "quick"); }
  BUSY.forEach(function (s) { if (by[s] && s !== list[0]) add(s, 1.4, (LANDS[s] || []).filter(function (d) { return by[d]; })[0] || rest, "fade"); });
  FLEETING.forEach(function (s) { add(s, 1.8, rest, "fade"); });
  list.forEach(function (s) { if (ROLE.error.test(s)) add(s, "click", field && focus ? focus : busy || rest, "fade"); });  /* retry, or fix the field */
  return { moves: out, count: n };
}
/* a Creative set: its state changes play on a spring, the way the CSS does; pointer feedback stays quick */
async function addInteractions(set, spring) {
  var p = plan(set.children), made = 0;
  for (var i = 0; i < set.children.length; i++) {
    var v = set.children[i], rows = p.moves[v.id]; if (!rows || !rows.length) continue;
    try { await v.setReactionsAsync(rows.map(function (r) { return { trigger: r.trigger, actions: go(r.to, spring && r.motion !== "pointer" && r.motion !== "fade" ? "spring" : r.motion) }; })); made += rows.length; } catch (e) {}
  }
  return made;
}
async function buildSet(data) {
  var comps = [];
  for (var i = 0; i < data.variants.length; i++) {
    var v = data.variants[i], f = await place1(v.tree), c = figma.createComponentFromNode(f);
    c.name = Object.keys(v.props).map(function (k) { return k + "=" + v.props[k]; }).join(", ");
    comps.push(c);
  }
  var set = figma.combineAsVariants(comps, figma.currentPage);
  set.name = data.name || "Kalai Kit component";
  set.description = data.description || "";
  if (data.url) try { set.documentationLinks = [{ uri: data.url }]; } catch (e) {}
  set.layoutMode = "HORIZONTAL"; set.layoutWrap = "WRAP"; set.itemSpacing = 24; set.counterAxisSpacing = 24;
  set.paddingTop = set.paddingRight = set.paddingBottom = set.paddingLeft = 24;
  set.counterAxisAlignItems = "CENTER";
  set.primaryAxisSizingMode = "AUTO"; set.counterAxisSizingMode = "AUTO";
  swapped = [];
  var props = addProperties(set);
  var counted = 0;
  try { counted = await addCounter(set); } catch (e) {}
  var made = await addInteractions(set, data.motion === "spring");
  return { node: set, props: props, interactions: made + Math.max(0, counted), counter: counted, icons: swapped.slice() };
}

figma.ui.onmessage = async function (msg) {
  if (!msg) return;
  if (msg.type === "variables") {
    try { var r = await makeVariables(); figma.ui.postMessage({ type: "done", text: "Added or updated " + r.count + " variables in " + PRIM + " and " + THEME + "." + r.note }); }
    catch (e) { figma.ui.postMessage({ type: "error", message: e && e.message ? e.message : String(e) }); }
    return;
  }
  if (msg.type !== "build") return;
  try {
    count = 0;
    var b = await binder(msg.data.mode); BIND = b && b.map;
    var root, text, made = null;
    if (msg.data.kind === "set" && msg.data.variants && msg.data.variants.length) {
      made = await buildSet(msg.data); root = made.node;
      text = "Added " + root.name + " · " + msg.data.variants.length + " variants, " + made.props + " properties" + (made.interactions ? ", " + made.interactions + " prototype interactions (Present to try them)." : ".");
    } else {
      root = await place1(msg.data.tree);
      text = "Added " + root.name + " · " + count + " auto layout frames.";
    }
    if (b && msg.data.mode === "dark" && b.theme.dark) try { root.setExplicitVariableModeForCollection(b.theme.collection, b.theme.dark); } catch (e) {}
    text += b ? " Colours that match a token are bound to it." : " Add the variables first to bind colours to tokens.";
    var c = figma.viewport.center;
    root.x = Math.round(c.x - root.width / 2); root.y = Math.round(c.y - root.height / 2);
    if (made && made.icons && made.icons.length) { var shelf = made.icons[0].parent; shelf.x = root.x; shelf.y = root.y + root.height + 40; }
    if (made && made.counter > 0) text += " The steppers count: they change a variable in " + PROTO + ".";
    if (made && made.counter < 0) text += " Counting steppers need a paid Figma plan, so they show hover and press only.";
    figma.currentPage.selection = [root];
    figma.viewport.scrollAndZoomIntoView([root]);
    figma.ui.postMessage({ type: "done", text: text });
  } catch (e) {
    figma.ui.postMessage({ type: "error", message: e && e.message ? e.message : String(e) });
  } finally { BIND = null; }
};
