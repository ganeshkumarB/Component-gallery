/* UI Gallery for Figma: builds a copied UI Gallery style as auto layout frames, or a look with every state as a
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
var BIND = null; /* hex → variable, for the mode the style was copied in; null when the file has no UI Gallery variables */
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
  if (!TOKENS) throw new Error("this copy of the plugin has no tokens; download it again from UI Gallery");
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
    var kind = TOKENS.type[n]; if (kind === "shadow") return;  /* variables can't hold a shadow */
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
    set.children.forEach(function (variant) {
      var hit = null; walk(variant, function (n) { if (n !== variant && n.name === nm && hit === null) hit = n; });
      if (hit) try { hit.componentPropertyReferences = { visible: id }; } catch (e) {}
    });
  });
  return props;
}
/* ---- interactions: the variants react like the real control in a prototype. Rest → Hover while hovering,
   Rest and Hover → Pressed while pressed, Tab on Rest → Focus, and a click flips a two-way pair (Off ↔ On,
   Unchecked ↔ Checked, Closed ↔ Open). Disabled, loading and error variants get none. Short smart animate:
   change it per prototype in Figma's Prototype tab. */
var REST = /^(default|rest|idle|enabled|normal|unchecked|off|closed|collapsed|unselected|empty)$/i;
var FLIP = { unchecked: /^checked$/i, checked: /^unchecked$/i, off: /^on$/i, on: /^off$/i, closed: /^open$/i, open: /^closed$/i,
  collapsed: /^expanded$/i, expanded: /^collapsed$/i, unselected: /^selected$/i, "all closed": /^all open$/i };
var INERT = /disabled|loading|error|fail|read-only|view only|locked|saving|working|deactivated/i;
function stateOf(v) { var p = v.variantProperties || {}; return String(p.State || p.state || "").trim(); }
function go(dest) {
  return [{ type: "NODE", destinationId: dest.id, navigation: "CHANGE_TO", preserveScrollPosition: false,
            transition: { type: "SMART_ANIMATE", easing: { type: "EASE_OUT" }, duration: 0.12 } }];
}
async function addInteractions(set) {
  var by = {}, made = 0;
  set.children.forEach(function (v) { var s = stateOf(v).toLowerCase(); if (s && !by[s]) by[s] = v; });
  function find(re) { var k = Object.keys(by).filter(function (s) { return re.test(s); })[0]; return k ? by[k] : null; }
  var first = set.children[0], rest = find(REST) || (first && !INERT.test(stateOf(first)) ? first : null), hover = find(/^hover(ed)?$/i), press = find(/^(pressed|active|press)$/i), focus = find(/^focus(ed|-visible)?$/i);
  async function put(node, list) { if (!node || !list.length) return; try { await node.setReactionsAsync(list); made += list.length; } catch (e) {} }
  if (rest) {
    var r = [];
    if (hover) r.push({ trigger: { type: "ON_HOVER" }, actions: go(hover) });
    if (press) r.push({ trigger: { type: "ON_PRESS" }, actions: go(press) });
    if (focus) r.push({ trigger: { type: "ON_KEY_DOWN", device: "KEYBOARD", keyCodes: [9] }, actions: go(focus) });
    var key = stateOf(rest).toLowerCase(), other = FLIP[key] ? find(FLIP[key]) : null;
    if (other) { r.push({ trigger: { type: "ON_CLICK" }, actions: go(other) }); await put(other, [{ trigger: { type: "ON_CLICK" }, actions: go(rest) }]); }
    await put(rest, r);
  }
  if (hover && press) await put(hover, [{ trigger: { type: "ON_PRESS" }, actions: go(press) }]);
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
  set.name = data.name || "UI Gallery component";
  set.description = data.description || "";
  if (data.url) try { set.documentationLinks = [{ uri: data.url }]; } catch (e) {}
  set.layoutMode = "HORIZONTAL"; set.layoutWrap = "WRAP"; set.itemSpacing = 24; set.counterAxisSpacing = 24;
  set.paddingTop = set.paddingRight = set.paddingBottom = set.paddingLeft = 24;
  set.counterAxisAlignItems = "CENTER";
  set.primaryAxisSizingMode = "AUTO"; set.counterAxisSizingMode = "AUTO";
  var props = addProperties(set);
  return { node: set, props: props, interactions: await addInteractions(set) };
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
    var root, text;
    if (msg.data.kind === "set" && msg.data.variants && msg.data.variants.length) {
      var made = await buildSet(msg.data); root = made.node;
      text = "Added " + root.name + " · " + msg.data.variants.length + " variants, " + made.props + " properties" + (made.interactions ? ", " + made.interactions + " interactions (hover, press, focus) for prototypes." : ".");
    } else {
      root = await place1(msg.data.tree);
      text = "Added " + root.name + " · " + count + " auto layout frames.";
    }
    if (b && msg.data.mode === "dark" && b.theme.dark) try { root.setExplicitVariableModeForCollection(b.theme.collection, b.theme.dark); } catch (e) {}
    text += b ? " Colours that match a token are bound to it." : " Add the variables first to bind colours to tokens.";
    var c = figma.viewport.center;
    root.x = Math.round(c.x - root.width / 2); root.y = Math.round(c.y - root.height / 2);
    figma.currentPage.selection = [root];
    figma.viewport.scrollAndZoomIntoView([root]);
    figma.ui.postMessage({ type: "done", text: text });
  } catch (e) {
    figma.ui.postMessage({ type: "error", message: e && e.message ? e.message : String(e) });
  } finally { BIND = null; }
};
