/* UI Gallery · "Copy for Figma".
   Draws a rendered specimen as SVG, which Figma turns into layers when it is pasted on the canvas:
   boxes become rectangles (fill, border, radius, shadow), text stays editable text, icons stay vectors,
   and every group is named after the style's class parts. It reads what the browser rendered, so the
   current theme (light or dark) is what lands in Figma. No dependencies. */
(function () {
  "use strict";

  /* ---------- small helpers ---------- */
  function px(v) { return parseFloat(v) || 0; }
  function r2(v) { return Math.round(v * 100) / 100; }
  function esc(s) { return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;"); }
  function splitTop(s) { /* split on commas that are not inside parentheses */
    var out = [], depth = 0, cur = "";
    for (var i = 0; i < s.length; i++) {
      var c = s[i];
      if (c === "(") depth++; else if (c === ")") depth--;
      if (c === "," && depth === 0) { out.push(cur.trim()); cur = ""; } else cur += c;
    }
    if (cur.trim()) out.push(cur.trim());
    return out;
  }

  /* Any CSS colour (rgb, color(srgb…), oklab, color-mix results) → hex + alpha, via a 1px canvas. */
  var cv = document.createElement("canvas"); cv.width = cv.height = 1;
  var cx = cv.getContext("2d", { willReadFrequently: true }), cache = {};
  function col(c) {
    if (!c || c === "transparent" || c === "none" || c === "auto") return null;
    if (c in cache) return cache[c];
    cx.clearRect(0, 0, 1, 1); cx.fillStyle = "rgba(0,0,0,0)"; cx.fillStyle = c; cx.fillRect(0, 0, 1, 1);
    var d = cx.getImageData(0, 0, 1, 1).data, out = null;
    if (d[3] > 0) out = { hex: "#" + [d[0], d[1], d[2]].map(function (v) { return (v < 16 ? "0" : "") + v.toString(16); }).join(""), a: r2(d[3] / 255) };
    return (cache[c] = out);
  }
  function paint(kind, c) { /* fill="#hex" fill-opacity=".5" */
    if (!c) return kind + '="none"';
    return kind + '="' + c.hex + '"' + (c.a < 1 ? " " + kind + '-opacity="' + c.a + '"' : "");
  }

  /* ---------- geometry ---------- */
  function radii(cs, w, h) {
    function one(v, ref) { var p = String(v).split(" ")[0]; return p.indexOf("%") > -1 ? px(p) / 100 * ref : px(p); }
    var r = [one(cs.borderTopLeftRadius, w), one(cs.borderTopRightRadius, w), one(cs.borderBottomRightRadius, w), one(cs.borderBottomLeftRadius, w)];
    var m = Math.min(w, h) / 2;
    return r.map(function (v) { return Math.max(0, Math.min(v, m)); });
  }
  function shape(x, y, w, h, r, attrs) { /* rect when the corners match, path otherwise */
    if (w <= 0 || h <= 0) return "";
    if (r[0] === r[1] && r[1] === r[2] && r[2] === r[3]) {
      return '<rect x="' + r2(x) + '" y="' + r2(y) + '" width="' + r2(w) + '" height="' + r2(h) + '"' + (r[0] ? ' rx="' + r2(r[0]) + '"' : "") + " " + attrs + "/>";
    }
    var tl = r[0], tr = r[1], br = r[2], bl = r[3];
    var d = "M" + r2(x + tl) + " " + r2(y) + "H" + r2(x + w - tr) + (tr ? "A" + r2(tr) + " " + r2(tr) + " 0 0 1 " + r2(x + w) + " " + r2(y + tr) : "") +
      "V" + r2(y + h - br) + (br ? "A" + r2(br) + " " + r2(br) + " 0 0 1 " + r2(x + w - br) + " " + r2(y + h) : "") +
      "H" + r2(x + bl) + (bl ? "A" + r2(bl) + " " + r2(bl) + " 0 0 1 " + r2(x) + " " + r2(y + h - bl) : "") +
      "V" + r2(y + tl) + (tl ? "A" + r2(tl) + " " + r2(tl) + " 0 0 1 " + r2(x + tl) + " " + r2(y) : "") + "Z";
    return '<path d="' + d + '" ' + attrs + "/>";
  }
  /* a CSS length against a reference size: px, %, or calc(a% ± bpx) */
  function cssLen(v, ref) {
    v = String(v || "0").trim();
    var m = v.match(/^calc\((.*)\)$/);
    if (m) { var sum = 0, sign = 1; m[1].replace(/\(|\)/g, "").split(/\s+/).forEach(function (t) { if (t === "+") sign = 1; else if (t === "-") sign = -1; else if (t) { sum += sign * cssLen(t, ref); sign = 1; } }); return sum; }
    return /%$/.test(v) ? px(v) / 100 * ref : px(v);
  }
  function splitSpace(s) { /* split on spaces outside parentheses */
    var out = [], depth = 0, cur = "";
    for (var i = 0; i < s.length; i++) { var c = s[i]; if (c === "(") depth++; else if (c === ")") depth--; if (/\s/.test(c) && depth === 0) { if (cur) out.push(cur); cur = ""; } else cur += c; }
    if (cur) out.push(cur);
    return out;
  }
  function inset(r, d) { return r.map(function (v) { return Math.max(0, v - d); }); }

  /* ---------- one export ---------- */
  function Export(rootEl) {
    this.defs = []; this.names = {};
    this.root = rootEl;
  }
  var uid = 0; /* ids stay unique across exports, so several pasted or inlined SVGs never share a gradient or filter */
  Export.prototype.id = function (p) { return "ug" + (++uid).toString(36) + p; };
  Export.prototype.name = function (el, pseudo) {
    var cls = (el.getAttribute && el.getAttribute("class") || "").split(/\s+/)[0] || "";
    var n = cls ? (cls.indexOf("__") > -1 ? cls.split("__").pop() : (cls.indexOf("--") > -1 ? cls.split("--").pop() : cls)) : el.tagName.toLowerCase();
    if (pseudo) n += " " + pseudo.replace(/:/g, "");
    n = n.replace(/-/g, " ");
    var k = this.names[n] = (this.names[n] || 0) + 1;
    return k > 1 ? n + " " + k : n;
  };

  /* gradients: linear and radial become SVG gradients; conic becomes arcs or wedges (see conicPaint) */
  Export.prototype.gradient = function (img) {
    var layers = splitTop(img), g = null;
    for (var i = 0; i < layers.length; i++) if (/gradient\(/.test(layers[i])) { g = layers[i]; break; }
    if (!g) return null;
    var L = this.layer(g);
    return L && L.conic ? { solid: L.conic[0].c } : L;
  };
  /* conic-gradient → stops on a 0–360° circle (CSS: 0° is the top, clockwise) */
  function conic(g) {
    var inner = g.slice(g.indexOf("(") + 1, g.lastIndexOf(")")), parts = splitTop(inner), from = 0, stops = [];
    if (parts.length && !col(parts[0].replace(/\s+-?[\d.]+(deg|%|turn)/g, ""))) { var m = parts.shift().match(/from\s+(-?[\d.]+)(deg|turn)/); if (m) from = px(m[1]) * (m[2] === "turn" ? 360 : 1); }
    parts.forEach(function (p) {
      var pos = (p.match(/-?[\d.]+(deg|%|turn)/g) || []).map(function (v) { return /%$/.test(v) ? px(v) * 3.6 : (/turn$/.test(v) ? px(v) * 360 : px(v)); });
      var cs0 = p.replace(/\s+-?[\d.]+(deg|%|turn)/g, "").trim(), c = col(cs0);
      if (!c && /^(transparent|rgba\(|#[0-9a-f]{4}$|#[0-9a-f]{8}$|color\()/i.test(cs0)) c = { hex: "#000000", a: 0 }; /* a see-through stop still counts */
      if (!c) return;
      if (!pos.length) stops.push({ c: c, at: null }); else pos.forEach(function (a) { stops.push({ c: c, at: a }); });
    });
    if (!stops.length) return null;
    if (stops[0].at == null) stops[0].at = 0;
    if (stops[stops.length - 1].at == null) stops[stops.length - 1].at = 360;
    for (var i = 1; i < stops.length; i++) if (stops[i].at == null) { /* spread unpositioned stops evenly */
      var j = i; while (stops[j].at == null) j++;
      for (var k = i; k < j; k++) stops[k].at = stops[i - 1].at + (stops[j].at - stops[i - 1].at) * (k - i + 1) / (j - i + 1);
    }
    for (var n = 1; n < stops.length; n++) stops[n].at = Math.max(stops[n].at, stops[n - 1].at);
    return { conic: stops, from: from };
  }
  function mix(a, b, t) {
    if (a.a === 0) a = { hex: b.hex, a: 0 }; else if (b.a === 0) b = { hex: a.hex, a: 0 }; /* fade the colour, not through black */
    function ch(h, i) { return parseInt(h.substr(1 + i * 2, 2), 16); }
    var hex = "#" + [0, 1, 2].map(function (i) { var v = Math.round(ch(a.hex, i) + (ch(b.hex, i) - ch(a.hex, i)) * t); return (v < 16 ? "0" : "") + v.toString(16); }).join("");
    return { hex: hex, a: r2(a.a + (b.a - a.a) * t) };
  }
  /* one arc (stroke) or wedge (fill) per run of colour; smooth runs are cut into 10° slices */
  function conicPaint(gr, cx0, cy0, R, ring) {
    var out = "", st = gr.conic, rr = ring ? R - ring / 2 : R;
    function pt(a) { var t = (a + gr.from) * Math.PI / 180; return r2(cx0 + rr * Math.sin(t)) + " " + r2(cy0 - rr * Math.cos(t)); }
    function seg(a0, a1, c) {
      if (a1 - a0 < 0.01 || !c || c.a < 0.01) return;
      if (a1 - a0 >= 359.99) { out += ring ? '<circle cx="' + r2(cx0) + '" cy="' + r2(cy0) + '" r="' + r2(rr) + '" fill="none" ' + paint("stroke", c) + ' stroke-width="' + r2(ring) + '"/>' : '<circle cx="' + r2(cx0) + '" cy="' + r2(cy0) + '" r="' + r2(R) + '" ' + paint("fill", c) + "/>"; return; }
      var arc = "A" + r2(rr) + " " + r2(rr) + " 0 " + (a1 - a0 > 180 ? 1 : 0) + " 1 " + pt(a1);
      out += ring ? '<path d="M' + pt(a0) + arc + '" fill="none" ' + paint("stroke", c) + ' stroke-width="' + r2(ring) + '"/>' : '<path d="M' + r2(cx0) + " " + r2(cy0) + "L" + pt(a0) + arc + 'Z" ' + paint("fill", c) + "/>";
    }
    if (st[0].at > 0) seg(0, st[0].at, st[0].c);
    for (var i = 0; i < st.length - 1; i++) {
      var a = st[i], b = st[i + 1];
      if (a.c.hex === b.c.hex && a.c.a === b.c.a) seg(a.at, b.at, a.c);
      else for (var s0 = a.at; s0 < b.at - 0.01; s0 += 10) { var s1 = Math.min(b.at, s0 + 10); seg(s0, s1, mix(a.c, b.c, ((s0 + s1) / 2 - a.at) / (b.at - a.at || 1))); }
    }
    var lastS = st[st.length - 1]; if (lastS.at < 360) seg(lastS.at, 360, lastS.c);
    return out;
  }
  /* mask: radial-gradient(farthest-side, transparent X, #000 Y) cuts a ring; returns its thickness */
  function ringMask(cs, w) {
    var m = cs.webkitMaskImage || cs.maskImage;
    if (!m || m === "none" || !/^radial-gradient\(\s*farthest-side/.test(m)) return 0;
    var first = splitTop(m.slice(m.indexOf("(") + 1, m.lastIndexOf(")")))[1] || "", c = col(first.replace(/\s+(calc\(.*\)|-?[\d.]+(px|%))$/, "").trim());
    if (c && c.a > 0.01) return 0; /* only a transparent centre makes a ring */
    var R = w / 2, k;
    if ((k = first.match(/calc\(100% - ([\d.]+)px\)/))) return Math.min(R, px(k[1]));
    if ((k = first.match(/([\d.]+)px$/))) return Math.max(0, R - px(k[1]));
    if ((k = first.match(/([\d.]+)%$/))) return Math.max(0, R - R * px(k[1]) / 100);
    return 0;
  }
  Export.prototype.layer = function (g) {
    if (!/gradient\(/.test(g)) return null;
    if (/^conic/.test(g)) return conic(g);
    var kind = /^repeating-|^conic/.test(g) ? "other" : (/^radial/.test(g) ? "radial" : "linear");
    var inner = g.slice(g.indexOf("(") + 1, g.lastIndexOf(")")), parts = splitTop(inner), angle = 180;
    if (kind === "linear" && parts.length && !col(parts[0].replace(/\s[\d.]+(%|px)$/, ""))) {
      var a = parts.shift(), m;
      if ((m = a.match(/(-?[\d.]+)deg/))) angle = px(m[1]);
      else if ((m = a.match(/(-?[\d.]+)turn/))) angle = px(m[1]) * 360;
      else if (/^to /.test(a)) {
        var t = a.slice(3).trim(), map = { "top": 0, "right": 90, "bottom": 180, "left": 270, "top right": 45, "right top": 45, "bottom right": 135, "right bottom": 135, "bottom left": 225, "left bottom": 225, "top left": 315, "left top": 315 };
        angle = map[t] != null ? map[t] : 180;
      }
    } else if (kind !== "linear" && parts.length && !col(parts[0].replace(/\s[\d.]+(%|px)$/, ""))) parts.shift(); /* shape / position */
    var stops = [];
    parts.forEach(function (p) {
      var mm = p.match(/^(.*?)(?:\s+(-?[\d.]+%))?(?:\s+(-?[\d.]+%))?$/), c = col(mm ? mm[1] : p);
      if (c) stops.push({ c: c, at: mm && mm[2] != null ? px(mm[2]) / 100 : null });
    });
    if (!stops.length) return null;
    if (kind === "other" || stops.length === 1) return { solid: stops[0].c };
    stops.forEach(function (s, i) { if (s.at == null) s.at = i / (stops.length - 1); });
    var id = this.id("g"), st = stops.map(function (s) { return '<stop offset="' + r2(s.at) + '" stop-color="' + s.c.hex + '"' + (s.c.a < 1 ? ' stop-opacity="' + s.c.a + '"' : "") + "/>"; }).join("");
    if (kind === "radial") this.defs.push('<radialGradient id="' + id + '" cx="0.5" cy="0.5" r="0.5">' + st + "</radialGradient>");
    else {
      var rad = angle * Math.PI / 180, dx = Math.sin(rad) / 2, dy = -Math.cos(rad) / 2;
      this.defs.push('<linearGradient id="' + id + '" x1="' + r2(0.5 - dx) + '" y1="' + r2(0.5 - dy) + '" x2="' + r2(0.5 + dx) + '" y2="' + r2(0.5 + dy) + '">' + st + "</linearGradient>");
    }
    return { url: id };
  };

  /* box-shadow → hard shadows as rects, rings as strokes, soft shadows as a Figma-style drop-shadow filter */
  function shadows(v) {
    if (!v || v === "none") return [];
    return splitTop(v).map(function (s) {
      var isInset = /\binset\b/.test(s); s = s.replace(/\binset\b/, "").trim();
      var cm = s.match(/^((?:rgba?|hsla?|color|oklab|oklch|lab|lch)\([^)]*\)|#[0-9a-f]+|[a-z]+)\s*/i), c = null;
      if (cm) { c = col(cm[1]); s = s.slice(cm[0].length); }
      var n = (s.match(/-?[\d.]+px|\b0\b/g) || []).map(px);
      return { inset: isInset, c: c, x: n[0] || 0, y: n[1] || 0, blur: n[2] || 0, spread: n[3] || 0 };
    }).filter(function (s) { return s.c; });
  }
  Export.prototype.dropFilter = function (list, box) {
    var id = this.id("f"), pad = 0, body = '<feFlood flood-opacity="0" result="BackgroundImageFix"/>', prev = "BackgroundImageFix";
    list.forEach(function (s, i) {
      pad = Math.max(pad, s.blur * 1.5 + Math.abs(s.spread) + Math.max(Math.abs(s.x), Math.abs(s.y)));
      body += '<feColorMatrix in="SourceAlpha" type="matrix" values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 127 0" result="hardAlpha"/>' +
        (s.spread ? '<feMorphology radius="' + r2(Math.abs(s.spread)) + '" operator="' + (s.spread > 0 ? "dilate" : "erode") + '" in="SourceAlpha" result="effect' + (i + 1) + '_spread"/>' : "") +
        '<feOffset dx="' + r2(s.x) + '" dy="' + r2(s.y) + '"/>' +
        (s.blur ? '<feGaussianBlur stdDeviation="' + r2(s.blur / 2) + '"/>' : "") +
        '<feComposite in2="hardAlpha" operator="out"/>' +
        '<feColorMatrix type="matrix" values="0 0 0 0 ' + r2(parseInt(s.c.hex.substr(1, 2), 16) / 255) + " 0 0 0 0 " + r2(parseInt(s.c.hex.substr(3, 2), 16) / 255) + " 0 0 0 0 " + r2(parseInt(s.c.hex.substr(5, 2), 16) / 255) + " 0 0 0 " + s.c.a + ' 0"/>' +
        '<feBlend mode="normal" in2="' + prev + '" result="effect' + (i + 1) + '_dropShadow"/>';
      prev = "effect" + (i + 1) + "_dropShadow";
    });
    body += '<feBlend mode="normal" in="SourceGraphic" in2="' + prev + '" result="shape"/>';
    this.defs.push('<filter id="' + id + '" x="' + r2(box.x - pad) + '" y="' + r2(box.y - pad) + '" width="' + r2(box.w + pad * 2) + '" height="' + r2(box.h + pad * 2) + '" filterUnits="userSpaceOnUse" color-interpolation-filters="sRGB">' + body + "</filter>");
    return id;
  };

  /* Draws one box (an element or a positioned pseudo-element) from its computed style. */
  Export.prototype.box = function (cs, x, y, w, h, textClipped) {
    var out = "", r = radii(cs, w, h), sh = shadows(cs.boxShadow).reverse(), self = this; /* CSS paints the first shadow on top, so draw the list backwards */
    /* outer shadows: hard ones are plain rects behind the box; rings are strokes; soft ones become a filter on the fill */
    var soft = [];
    sh.forEach(function (s) {
      if (s.inset) return;
      if (!s.blur && !s.x && !s.y && s.spread > 0) out += shape(x - s.spread / 2, y - s.spread / 2, w + s.spread, h + s.spread, r.map(function (v) { return v + s.spread / 2; }), 'fill="none" ' + paint("stroke", s.c) + ' stroke-width="' + r2(s.spread) + '"');
      else if (!s.blur) {
        var bgc = col(cs.backgroundColor), solidBg = (bgc && bgc.a >= 0.99) || (cs.backgroundImage && cs.backgroundImage !== "none");
        if (solidBg || textClipped) out += shape(x + s.x - s.spread, y + s.y - s.spread, w + s.spread * 2, h + s.spread * 2, r, paint("fill", s.c));
        else { /* the box is see-through, and CSS never paints a shadow under its own box: cut the box out */
          var outer = shape(x + s.x - s.spread, y + s.y - s.spread, w + s.spread * 2, h + s.spread * 2, r, "").match(/d="([^"]+)"/), hole = shape(x, y, w, h, r, "").match(/d="([^"]+)"/);
          function dOf(xx, yy, ww, hh, rr0, m) { return m ? m[1] : "M" + r2(xx) + " " + r2(yy) + "h" + r2(ww) + "v" + r2(hh) + "h" + r2(-ww) + "Z"; }
          var d1 = dOf(x + s.x - s.spread, y + s.y - s.spread, w + s.spread * 2, h + s.spread * 2, r, outer), d2 = dOf(x, y, w, h, r, hole);
          if (r.some(function (v) { return v > 0; }) && (!outer || !hole)) out += shape(x + s.x - s.spread, y + s.y - s.spread, w + s.spread * 2, h + s.spread * 2, r, paint("fill", s.c)); /* rounded rects: keep the plain shadow */
          else out += '<path d="' + d1 + d2 + '" fill-rule="evenodd" ' + paint("fill", s.c) + "/>";
        }
      }
      else soft.push(s);
    });
    /* fill: background colour, then a gradient on top */
    var bt = px(cs.borderTopWidth), brw = px(cs.borderRightWidth), bb = px(cs.borderBottomWidth), bl = px(cs.borderLeftWidth);
    var clips = splitTop(cs.backgroundClip || "border-box");
    function area(clip) { /* border-box, padding-box or content-box, with the radius shrunk to match */
      if (clip === "padding-box") return { x: x + bl, y: y + bt, w: w - bl - brw, h: h - bt - bb, r: inset(r, Math.max(bt, bl)) };
      if (clip === "content-box") { var pl = px(cs.paddingLeft), pr = px(cs.paddingRight), pt = px(cs.paddingTop), pb = px(cs.paddingBottom); return { x: x + bl + pl, y: y + bt + pt, w: w - bl - brw - pl - pr, h: h - bt - bb - pt - pb, r: inset(r, Math.max(bt, bl) + Math.max(pt, pl)) }; }
      return { x: x, y: y, w: w, h: h, r: r };
    }
    var filt = soft.length ? ' filter="url(#' + this.dropFilter(soft, { x: x, y: y, w: w, h: h }) + ')"' : "";
    var round = Math.abs(w - h) < 1 && r.every(function (v) { return v >= w / 2 - 0.5; }), ring = round ? ringMask(cs, w) : 0;
    if (!textClipped && ring) { /* a masked ring (progress donuts): draw the fills as arcs */
      var rl = cs.backgroundImage && cs.backgroundImage !== "none" ? splitTop(cs.backgroundImage) : [], rbg = col(cs.backgroundColor);
      if (rbg) out += conicPaint({ conic: [{ c: rbg, at: 0 }, { c: rbg, at: 360 }], from: 0 }, x + w / 2, y + h / 2, w / 2, ring);
      for (var ri = rl.length - 1; ri >= 0; ri--) {
        var rg = this.layer(rl[ri]); if (!rg) continue;
        if (rg.conic) out += conicPaint(rg, x + w / 2, y + h / 2, w / 2, ring);
        else out += '<circle cx="' + r2(x + w / 2) + '" cy="' + r2(y + h / 2) + '" r="' + r2(w / 2 - ring / 2) + '" fill="none" ' + (rg.url ? 'stroke="url(#' + rg.url + ')"' : paint("stroke", rg.solid)) + ' stroke-width="' + r2(ring) + '"/>';
      }
      textClipped = true; /* backgrounds are done */
    }
    if (!textClipped) {
      var layers = cs.backgroundImage && cs.backgroundImage !== "none" ? splitTop(cs.backgroundImage) : [];
      var bg = col(cs.backgroundColor), last = area(clips[Math.max(0, layers.length - 1) % clips.length] || "border-box");
      if (bg) out += shape(last.x, last.y, last.w, last.h, last.r, paint("fill", bg) + filt), filt = "";
      for (var li = layers.length - 1; li >= 0; li--) { /* the first layer is drawn on top */
        var gr = this.layer(layers[li]); if (!gr) continue;
        var a = area(clips[li % clips.length] || "border-box");
        if (gr.conic) { /* pie on a circle; elsewhere a conic can only be approximated by its first colour */
          if (round) { out += conicPaint(gr, a.x + a.w / 2, a.y + a.h / 2, a.w / 2, 0); continue; }
          gr = { solid: gr.conic[0].c };
        }
        out += shape(a.x, a.y, a.w, a.h, a.r, (gr.url ? 'fill="url(#' + gr.url + ')"' : paint("fill", gr.solid)) + filt); filt = "";
      }
    }
    if (filt) out += shape(x, y, w, h, r, 'fill="' + (col(cs.color) || { hex: "#000" }).hex + '" fill-opacity="0.001"' + filt); /* shadow with no fill still needs a shape */
    /* inset rings (box-shadow used as a border) */
    sh.forEach(function (s) {
      if (s.inset && !s.blur && !s.x && !s.y && s.spread > 0) out += shape(x + s.spread / 2, y + s.spread / 2, w - s.spread, h - s.spread, inset(r, s.spread / 2), 'fill="none" ' + paint("stroke", s.c) + ' stroke-width="' + r2(s.spread) + '"');
    });
    /* borders: one stroke when all four sides match, separate edges otherwise */
    var sides = ["Top", "Right", "Bottom", "Left"].map(function (k) { return { w: px(cs["border" + k + "Width"]), s: cs["border" + k + "Style"], c: col(cs["border" + k + "Color"]) }; });
    var on = sides.map(function (s) { return s.w > 0 && s.s !== "none" && s.s !== "hidden" && s.c; });
    var same = on.every(Boolean) && sides.every(function (s) { return s.w === sides[0].w && s.s === sides[0].s && s.c.hex === sides[0].c.hex && s.c.a === sides[0].c.a; });
    if (same) {
      var bw = sides[0].w, dash = sides[0].s === "dashed" ? ' stroke-dasharray="' + r2(bw * 3) + " " + r2(bw * 2) + '"' : (sides[0].s === "dotted" ? ' stroke-dasharray="' + r2(bw) + " " + r2(bw) + '"' : "");
      out += shape(x + bw / 2, y + bw / 2, w - bw, h - bw, inset(r, bw / 2), 'fill="none" ' + paint("stroke", sides[0].c) + ' stroke-width="' + r2(bw) + '"' + dash);
    } else if (on.some(Boolean) && Math.abs(w - h) < 1 && r[0] >= w / 2 - 0.5 && r.every(function (v) { return v === r[0]; })) {
      var cxp = x + w / 2, cyp = y + h / 2;
      [[-135, -45], [-45, 45], [45, 135], [135, 225]].forEach(function (seg, i) { /* top, right, bottom, left quarters */
        if (!on[i]) return;
        var sw = sides[i].w, rr = w / 2 - sw / 2, a0 = (seg[0] - 90) * Math.PI / 180, a1 = (seg[1] - 90) * Math.PI / 180;
        out += '<path d="M' + r2(cxp + rr * Math.cos(a0 + Math.PI / 2)) + " " + r2(cyp + rr * Math.sin(a0 + Math.PI / 2)) + "A" + r2(rr) + " " + r2(rr) + " 0 0 1 " + r2(cxp + rr * Math.cos(a1 + Math.PI / 2)) + " " + r2(cyp + rr * Math.sin(a1 + Math.PI / 2)) + '" fill="none" ' + paint("stroke", sides[i].c) + ' stroke-width="' + r2(sw) + '"/>';
      });
    } else {
      if (on[0]) out += shape(x, y, w, sides[0].w, [0, 0, 0, 0], paint("fill", sides[0].c));
      if (on[1]) out += shape(x + w - sides[1].w, y, sides[1].w, h, [0, 0, 0, 0], paint("fill", sides[1].c));
      if (on[2]) out += shape(x, y + h - sides[2].w, w, sides[2].w, [0, 0, 0, 0], paint("fill", sides[2].c));
      if (on[3]) out += shape(x, y, sides[3].w, h, [0, 0, 0, 0], paint("fill", sides[3].c));
    }
    return out;
  };

  /* text attributes shared by text nodes, input values and pseudo content */
  function family(cs) {
    var f = cs.fontFamily.split(",")[0].replace(/["']/g, "").trim();
    if (/mono|courier|menlo|consolas/i.test(cs.fontFamily) && /^(ui-monospace|monospace|SFMono-Regular|Menlo|Consolas)$/i.test(f)) return "JetBrains Mono";
    if (/^(system-ui|-apple-system|BlinkMacSystemFont|sans-serif|ui-sans-serif|inherit|Segoe UI|Helvetica|Arial)$/i.test(f)) return "Inter";
    if (/^(serif|ui-serif)$/i.test(f)) return "Georgia";
    if (/^(monospace|ui-monospace)$/i.test(f)) return "JetBrains Mono";
    return f;
  }
  function textCase(t, cs) {
    if (cs.textTransform === "uppercase") return t.toUpperCase();
    if (cs.textTransform === "lowercase") return t.toLowerCase();
    if (cs.textTransform === "capitalize") return t.replace(/\b\w/g, function (c) { return c.toUpperCase(); });
    return t;
  }
  Export.prototype.textAttrs = function (cs, fillOverride) {
    var ls = cs.letterSpacing === "normal" ? 0 : px(cs.letterSpacing);
    var fill = fillOverride || paint("fill", col(cs.webkitTextFillColor && cs.webkitTextFillColor !== cs.color && col(cs.webkitTextFillColor) ? cs.webkitTextFillColor : cs.color));
    return 'font-family="' + esc(family(cs)) + '" font-size="' + r2(px(cs.fontSize)) + '" font-weight="' + (cs.fontWeight || 400) + '"' +
      (cs.fontStyle === "italic" ? ' font-style="italic"' : "") + (ls ? ' letter-spacing="' + r2(ls) + '"' : "") +
      (cs.textDecorationLine && cs.textDecorationLine.indexOf("underline") > -1 ? ' text-decoration="underline"' : "") + " " + fill;
  };
  function baseline(top, bottom, cs) { /* the range box is the font's content area; the baseline sits about 80% down it */
    return top + (bottom - top) * (/mono/i.test(family(cs)) ? 0.77 : 0.8);
  }

  /* a text node: one <text> per rendered line, positioned where the browser put it */
  Export.prototype.text = function (node, cs, fillOverride) {
    var t = node.nodeValue, re = /\S+/g, m, rg = document.createRange(), lines = [], out = "";
    while ((m = re.exec(t))) {
      rg.setStart(node, m.index); rg.setEnd(node, m.index + m[0].length);
      var rs = rg.getClientRects(); if (!rs.length) continue;
      var pieces = [{ text: m[0], b: rs[0] }];
      if (rs.length > 1) { /* a word the browser broke across lines ("90-" / "day"): split it where the line changes */
        pieces = [];
        for (var ci = 0; ci < m[0].length; ci++) {
          rg.setStart(node, m.index + ci); rg.setEnd(node, m.index + ci + 1);
          var cr = rg.getClientRects()[0], P = pieces[pieces.length - 1]; if (!cr) continue;
          if (P && Math.abs(P.b.top - cr.top) < 3) P.text += m[0][ci]; else pieces.push({ text: m[0][ci], b: cr });
        }
      }
      pieces.forEach(function (pc, pi) {
        var b = pc.b, L = lines[lines.length - 1];
        if (L && Math.abs(L.top - b.top) < 3) L.text += (pi ? "" : " ") + pc.text;
        else lines.push({ top: b.top, bottom: b.bottom, left: b.left, text: pc.text });
      });
    }
    var self = this, host = node.parentElement;
    /* text-overflow: ellipsis — cut the copy where the browser cut it, and add the "…" */
    if (host && lines.length === 1 && cs.textOverflow === "ellipsis" && cs.overflowX !== "visible") {
      var hr = host.getBoundingClientRect(), maxR = hr.right - px(cs.paddingRight) - px(cs.borderRightWidth);
      cx.font = cs.fontStyle + " " + cs.fontWeight + " " + cs.fontSize + " " + cs.fontFamily;
      var l0 = lines[0], full = textCase(l0.text, cs);
      if (l0.left + cx.measureText(full).width > maxR + 1) {
        var cut = full;
        while (cut.length > 1 && l0.left + cx.measureText(cut + "\u2026").width > maxR) cut = cut.slice(0, -1);
        l0.text = cut.replace(/\s+$/, "") + "\u2026"; l0.cased = true;
      }
    }
    lines.forEach(function (l) {
      out += '<text ' + self.textAttrs(cs, fillOverride) + ' x="' + r2(l.left - self.ox) + '" y="' + r2(baseline(l.top, l.bottom, cs) - self.oy) + '">' + esc(l.cased ? l.text : textCase(l.text, cs)) + "</text>";
    });
    return out;
  };

  /* inline SVG icons: copied as vectors, colours resolved, placed with a transform instead of a nested <svg> */
  Export.prototype.svg = function (el, rect) {
    var vb = el.viewBox && el.viewBox.baseVal && el.viewBox.baseVal.width ? el.viewBox.baseVal : { x: 0, y: 0, width: rect.width, height: rect.height };
    var sx = rect.width / vb.width, sy = rect.height / vb.height, s = Math.min(sx, sy);
    var tx = rect.left - this.ox + (rect.width - vb.width * s) / 2 - vb.x * s, ty = rect.top - this.oy + (rect.height - vb.height * s) / 2 - vb.y * s;
    var clone = el.cloneNode(true), src = [el].concat(Array.prototype.slice.call(el.querySelectorAll("*"))), dst = [clone].concat(Array.prototype.slice.call(clone.querySelectorAll("*")));
    src.forEach(function (n, i) {
      var c = getComputedStyle(n), d = dst[i];
      d.removeAttribute("class"); d.removeAttribute("style"); d.removeAttribute("aria-hidden"); d.removeAttribute("focusable");
      if (n.tagName.toLowerCase() === "svg") return;
      var f = col(c.fill), s2 = col(c.stroke);
      d.setAttribute("fill", f ? f.hex : "none"); if (f && f.a < 1) d.setAttribute("fill-opacity", f.a);
      if (s2) { d.setAttribute("stroke", s2.hex); if (s2.a < 1) d.setAttribute("stroke-opacity", s2.a); d.setAttribute("stroke-width", px(c.strokeWidth) || 1); d.setAttribute("stroke-linecap", c.strokeLinecap); d.setAttribute("stroke-linejoin", c.strokeLinejoin); }
      else d.setAttribute("stroke", "none");
      if (c.opacity !== "1") d.setAttribute("opacity", c.opacity);
    });
    var inner = Array.prototype.map.call(clone.childNodes, function (n) { return n.nodeType === 1 ? n.outerHTML : ""; }).join("");
    return '<g id="' + esc(this.name(el)) + '" transform="translate(' + r2(tx) + " " + r2(ty) + ") scale(" + r2(s) + ')">' + inner + "</g>";
  };

  /* a positioned pseudo-element (::before / ::after) drawn from its computed box */
  Export.prototype.pseudo = function (el, which, elRect, elCs) {
    var cs = getComputedStyle(el, which);
    if (!cs || cs.content === "none" || cs.content === "normal" || cs.display === "none" || cs.visibility === "hidden" || cs.opacity === "0") return "";
    if (cs.position !== "absolute" && cs.position !== "fixed") return this.flowPseudo(el, which, cs);
    var cb = el, cbCs = elCs; /* containing block: the nearest positioned ancestor */
    while (cb && cb !== this.root.parentNode && getComputedStyle(cb).position === "static") cb = cb.parentElement;
    if (!cb || cb === this.root.parentNode) return "";
    cbCs = getComputedStyle(cb);
    var cr = cb.getBoundingClientRect(), pl = cr.left + px(cbCs.borderLeftWidth), pt = cr.top + px(cbCs.borderTopWidth);
    var pw = cr.width - px(cbCs.borderLeftWidth) - px(cbCs.borderRightWidth), ph = cr.height - px(cbCs.borderTopWidth) - px(cbCs.borderBottomWidth);
    var w = px(cs.width), h = px(cs.height);
    var x = cs.left !== "auto" ? pl + px(cs.left) : (cs.right !== "auto" ? pl + pw - px(cs.right) - w : pl);
    var y = cs.top !== "auto" ? pt + px(cs.top) : (cs.bottom !== "auto" ? pt + ph - px(cs.bottom) - h : pt);
    if (cs.boxSizing === "content-box") { w += px(cs.paddingLeft) + px(cs.paddingRight) + px(cs.borderLeftWidth) + px(cs.borderRightWidth); h += px(cs.paddingTop) + px(cs.paddingBottom) + px(cs.borderTopWidth) + px(cs.borderBottomWidth); }
    if (w < 0.5 && h < 0.5) return "";
    var body = this.box(cs, x - this.ox, y - this.oy, w, h);
    var txt = cs.content.match(/^"(.*)"/);
    if (txt && txt[1]) body += '<text ' + this.textAttrs(cs) + ' x="' + r2(x - this.ox + px(cs.paddingLeft)) + '" y="' + r2(y - this.oy + h / 2 + px(cs.fontSize) * 0.35) + '">' + esc(textCase(txt[1], cs)) + "</text>";
    if (!body) return "";
    return '<g id="' + esc(this.name(el, which)) + '"' + this.transform(cs, x - this.ox, y - this.oy) + (cs.opacity !== "1" ? ' opacity="' + cs.opacity + '"' : "") + ">" + body + "</g>";
  };

  /* An in-flow pseudo-element (a status dot in a flex pill, a "→" after a link) has no box the page can measure,
     so a real span with the same computed style takes its place for a moment, and that span is drawn instead. */
  var hide = null;
  Export.prototype.flowPseudo = function (el, which, cs) {
    var txt = (cs.content.match(/^"(.*)"$/) || [])[1] || "";
    if (cs.display === "inline" && !txt) return ""; /* an empty inline pseudo paints nothing */
    if (!hide) { hide = document.createElement("style"); hide.textContent = ".ug-hb::before { content: none !important; } .ug-ha::after { content: none !important; }"; document.head.appendChild(hide); }
    var span = document.createElement("span"), cls = which === "::before" ? "ug-hb" : "ug-ha";
    for (var i = 0; i < cs.length; i++) { var k = cs[i]; if (k !== "content") span.style.setProperty(k, cs.getPropertyValue(k)); }
    span.style.setProperty("animation", "none"); span.style.setProperty("transition", "none");
    if (txt) span.textContent = txt.replace(/\\([0-9a-f]{1,6})\s?/gi, function (_, h) { return String.fromCodePoint(parseInt(h, 16)); });
    el.classList.add(cls);
    if (which === "::before") el.insertBefore(span, el.firstChild); else el.appendChild(span);
    try {
      var scs = getComputedStyle(span), tf = scs.transform !== "none" ? { m: scs.transform, o: scs.transformOrigin } : null;
      if (tf) span.style.setProperty("transform", "none");
      var rr = span.getBoundingClientRect(), x = rr.left - this.ox, y = rr.top - this.oy;
      if (rr.width < 0.5 && rr.height < 0.5) return "";
      var body = this.box(scs, x, y, rr.width, rr.height);
      if (span.firstChild) body += this.text(span.firstChild, scs);
      if (!body) return "";
      return '<g id="' + esc(this.name(el, which)) + '"' + (tf ? this.transform({ transform: tf.m, transformOrigin: tf.o }, x, y) : "") + (scs.opacity !== "1" ? ' opacity="' + scs.opacity + '"' : "") + ">" + body + "</g>";
    } finally { span.remove(); el.classList.remove(cls); }
  };

  /* CSS transform → SVG transform around the element's transform-origin */
  Export.prototype.transform = function (cs, bx, by) {
    if (!cs.transform || cs.transform === "none") return "";
    var m = cs.transform.match(/matrix\(([^)]+)\)/); if (!m) return "";
    var v = m[1].split(",").map(px), o = cs.transformOrigin.split(" ").map(px), ox = bx + (o[0] || 0), oy = by + (o[1] || 0);
    return ' transform="translate(' + r2(ox) + " " + r2(oy) + ") matrix(" + v.map(r2).join(" ") + ") translate(" + r2(-ox) + " " + r2(-oy) + ')"';
  };

  /* form controls draw their value or placeholder, since they have no text nodes */
  Export.prototype.control = function (el, cs, rect) {
    var tag = el.tagName.toLowerCase(), type = (el.getAttribute("type") || "text").toLowerCase(), out = "";
    if (tag === "input" && (type === "checkbox" || type === "radio")) {
      if (cs.appearance !== "none" && cs.webkitAppearance !== "none") { /* native control: draw a plain one */
        var acc = col(cs.accentColor) || col("#2f62e8"), x = rect.left - this.ox, y = rect.top - this.oy, w = rect.width, h = rect.height, rr = type === "radio" ? [w / 2, w / 2, w / 2, w / 2] : [3, 3, 3, 3];
        if (el.checked) {
          out += shape(x, y, w, h, rr, paint("fill", acc));
          out += type === "radio" ? '<circle cx="' + r2(x + w / 2) + '" cy="' + r2(y + h / 2) + '" r="' + r2(w / 5) + '" fill="#ffffff"/>' : '<path d="M' + r2(x + w * .25) + " " + r2(y + h * .52) + "L" + r2(x + w * .43) + " " + r2(y + h * .7) + "L" + r2(x + w * .76) + " " + r2(y + h * .32) + '" fill="none" stroke="#ffffff" stroke-width="' + r2(w / 8) + '" stroke-linecap="round" stroke-linejoin="round"/>';
        } else out += shape(x + .5, y + .5, w - 1, h - 1, rr, 'fill="#ffffff" stroke="#767676" stroke-width="1"');
      }
      return out;
    }
    if (tag === "progress" || tag === "meter") {
      var max = px(el.getAttribute("max")) || 1, val = px(el.getAttribute("value")), xx = rect.left - this.ox, yy = rect.top - this.oy;
      out += shape(xx, yy, rect.width, rect.height, [rect.height / 2, rect.height / 2, rect.height / 2, rect.height / 2], 'fill="#e5e7eb"');
      out += shape(xx, yy, rect.width * Math.min(1, val / max), rect.height, [rect.height / 2, rect.height / 2, rect.height / 2, rect.height / 2], paint("fill", col(cs.accentColor) || col("#2f62e8")));
      return out;
    }
    var text = "", phCs = null;
    if (tag === "select") text = el.options && el.selectedIndex > -1 ? el.options[el.selectedIndex].text : "";
    else if (tag === "textarea" || tag === "input") {
      if (/^(range|color|file|hidden|submit|button|reset|image)$/.test(type)) return "";
      text = el.value; if (type === "password" && text) text = text.replace(/./g, "•");
      if (!text && el.placeholder) { text = el.placeholder; phCs = getComputedStyle(el, "::placeholder"); }
    }
    if (!text) return "";
    var tcs = phCs || cs, left = rect.left - this.ox + px(cs.borderLeftWidth) + px(cs.paddingLeft), fs = px(cs.fontSize), self = this;
    var anchor = cs.textAlign === "center" ? ' text-anchor="middle"' : (cs.textAlign === "right" || cs.textAlign === "end" ? ' text-anchor="end"' : "");
    if (anchor) left = cs.textAlign === "center" ? rect.left - this.ox + rect.width / 2 : rect.right - this.ox - px(cs.borderRightWidth) - px(cs.paddingRight);
    var attrs = this.textAttrs(cs, paint("fill", col(tcs.color))), txt = "";
    var bx = rect.left - this.ox + px(cs.borderLeftWidth) + px(cs.paddingLeft), by = rect.top - this.oy + px(cs.borderTopWidth) + px(cs.paddingTop);
    var bw = rect.width - px(cs.borderLeftWidth) - px(cs.borderRightWidth) - px(cs.paddingLeft) - px(cs.paddingRight);
    var bh = rect.height - px(cs.borderTopWidth) - px(cs.borderBottomWidth) - px(cs.paddingTop) - px(cs.paddingBottom);
    if (tag === "textarea") { /* wrap the way the browser does: by measured word width inside the content box */
      cx.font = cs.fontStyle + " " + cs.fontWeight + " " + cs.fontSize + " " + cs.fontFamily;
      var lh = cs.lineHeight === "normal" ? fs * 1.3 : px(cs.lineHeight), lines = [];
      text.split("\n").forEach(function (para) {
        var cur = "";
        para.split(/\s+/).forEach(function (word) {
          var tryLine = cur ? cur + " " + word : word;
          if (cur && cx.measureText(tryLine).width > bw - 2) { lines.push(cur); cur = word; } else cur = tryLine;
        });
        lines.push(cur);
      });
      lines.forEach(function (line, i) { txt += '<text ' + attrs + anchor + ' x="' + r2(left) + '" y="' + r2(by + lh * i + (lh + fs * 0.7) / 2) + '">' + esc(line) + "</text>"; });
    } else txt = '<text ' + attrs + anchor + ' x="' + r2(left) + '" y="' + r2(rect.top - this.oy + rect.height / 2 + fs * 0.35) + '">' + esc(textCase(text, cs)) + "</text>";
    /* the field clips its text, so the copy does too */
    var cid = this.id("c");
    this.defs.push('<clipPath id="' + cid + '"><rect x="' + r2(bx) + '" y="' + r2(by) + '" width="' + r2(Math.max(0, bw)) + '" height="' + r2(Math.max(0, bh)) + '"/></clipPath>');
    return out + '<g clip-path="url(#' + cid + ')">' + txt + "</g>";
  };

  /* walk the DOM in paint order: box, ::before, children, ::after */
  Export.prototype.node = function (el) {
    if (el.nodeType !== 1) return "";
    var tag = el.tagName.toLowerCase();
    if (/^(script|style|template|option|datalist)$/.test(tag)) return "";
    if (el.checkVisibility && !el.checkVisibility({ checkOpacity: true, checkVisibilityCSS: true })) return "";
    var cs = getComputedStyle(el);
    if (cs.display === "none" || cs.visibility === "hidden" || cs.opacity === "0") return "";
    /* measure without the element's own transform, then put the transform back as an SVG transform */
    /* getComputedStyle is live, so read the transform before switching it off */
    var tf = cs.transform && cs.transform !== "none" ? { t: el.style.transform, tr: el.style.transition, m: cs.transform, o: cs.transformOrigin } : null, tAttr = "";
    if (tf) { el.style.transition = "none"; el.style.transform = "none"; }
    var rect = el.getBoundingClientRect(), x = rect.left - this.ox, y = rect.top - this.oy;
    if (tf) tAttr = this.transform({ transform: tf.m, transformOrigin: tf.o }, x, y);
    var out = "";
    if (rect.width <= 1 && rect.height <= 1 && cs.overflow !== "visible") { restore(); return ""; } /* visually hidden */
    if (tag === "svg") { out = this.svg(el, rect); restore(); return tAttr ? "<g" + tAttr + ">" + out + "</g>" : out; }
    var clipText = cs.backgroundClip === "text" || cs.webkitBackgroundClip === "text";
    var frags = cs.display === "inline" ? el.getClientRects() : [];
    if (frags.length > 1) { /* an inline element broken across lines paints one box per line, not one big union */
      for (var fi = 0; fi < frags.length; fi++) out += this.box(cs, frags[fi].left - this.ox, frags[fi].top - this.oy, frags[fi].width, frags[fi].height, clipText);
    } else out += this.box(cs, x, y, rect.width, rect.height, clipText);
    if (/^(input|textarea|select|progress|meter)$/.test(tag)) out += this.control(el, cs, rect);
    /* children in CSS paint order: negative z-index, in-flow content, positioned (z auto/0), positive z-index */
    var items = [], fillOverride = null, seq = 0;
    if (clipText) { var g = this.gradient(cs.backgroundImage); if (g) fillOverride = g.url ? 'fill="url(#' + g.url + ')"' : paint("fill", g.solid); }
    function layerOf(ccs) {
      if (!ccs || ccs.position === "static") return { band: 1, z: 0 };
      var z = ccs.zIndex === "auto" ? 0 : parseInt(ccs.zIndex, 10) || 0;
      return { band: z < 0 ? 0 : (z === 0 ? 2 : 3), z: z };
    }
    function push(html, ccs) { if (html) { var L = layerOf(ccs); items.push({ band: L.band, z: L.z, i: seq++, html: html }); } }
    push(this.pseudo(el, "::before", rect, cs), getComputedStyle(el, "::before"));
    for (var c = el.firstChild; c; c = c.nextSibling) {
      if (c.nodeType === 3 && /\S/.test(c.nodeValue)) push(this.text(c, cs, fillOverride), null);
      else if (c.nodeType === 1) push(this.node(c), getComputedStyle(c));
    }
    push(this.pseudo(el, "::after", rect, cs), getComputedStyle(el, "::after"));
    items.sort(function (a, b) { return a.band - b.band || a.z - b.z || a.i - b.i; });
    var kids = items.map(function (it) { return it.html; }).join("");
    /* overflow: hidden clips the children to the rounded box, as a Figma mask */
    if (kids && cs.overflow !== "visible" && cs.overflowX !== "visible") {
      var cid = this.id("c");
      this.defs.push('<clipPath id="' + cid + '">' + shape(x, y, rect.width, rect.height, radii(cs, rect.width, rect.height), "") + "</clipPath>");
      kids = '<g clip-path="url(#' + cid + ')">' + kids + "</g>";
    }
    out += kids;
    /* clip-path: polygon(), circle() and inset() clip the whole element, as a Figma mask */
    var cp = cs.clipPath, cshape = "";
    if (out && cp && cp !== "none") {
      var W = rect.width, H = rect.height, len = cssLen, m2;
      if ((m2 = cp.match(/^polygon\((.*)\)$/))) {
        var pts = splitTop(m2[1].replace(/^(nonzero|evenodd)\s*,/, "")).map(function (pt) { var v = splitSpace(pt.trim()); return r2(x + len(v[0], W)) + "," + r2(y + len(v[1], H)); });
        cshape = '<polygon points="' + pts.join(" ") + '"/>';
      } else if ((m2 = cp.match(/^circle\(([^)]*)\)$/))) {
        var cr0 = m2[1].split(/\s+at\s+/), rad = /%$/.test(cr0[0]) ? px(cr0[0]) / 100 * Math.sqrt((W * W + H * H) / 2) : (px(cr0[0]) || Math.min(W, H) / 2);
        var at = (cr0[1] || "50% 50%").split(/\s+/);
        cshape = '<circle cx="' + r2(x + len(at[0], W)) + '" cy="' + r2(y + len(at[1] || at[0], H)) + '" r="' + r2(rad) + '"/>';
      } else if ((m2 = cp.match(/^inset\(([^)]*)\)$/))) {
        var iv = m2[1].split(/\s+round\s+/), sd = iv[0].trim().split(/\s+/), t0 = len(sd[0], H), r0 = len(sd[1] || sd[0], W), b0 = len(sd[2] || sd[0], H), l0 = len(sd[3] || sd[1] || sd[0], W), rr1 = iv[1] ? len(iv[1].split(/\s+/)[0], W) : 0;
        cshape = shape(x + l0, y + t0, W - l0 - r0, H - t0 - b0, [rr1, rr1, rr1, rr1], "");
      }
      if (cshape) { var pid = this.id("c"); this.defs.push('<clipPath id="' + pid + '">' + cshape + "</clipPath>"); out = '<g clip-path="url(#' + pid + ')">' + out + "</g>"; }
    }
    restore();
    if (!out) return "";
    return '<g id="' + esc(this.name(el)) + '"' + tAttr + (cs.opacity !== "1" ? ' opacity="' + cs.opacity + '"' : "") + ">" + out + "</g>";
    function restore() { if (tf) { el.style.transform = tf.t; el.style.transition = tf.tr; } }
  };

  /* the bounds of everything drawn, including shadows, so nothing is cut off */
  function bounds(spec) {
    var b = null, all = [spec].concat(Array.prototype.slice.call(spec.querySelectorAll("*")));
    all.forEach(function (el, i) {
      if (i === 0) return;
      if (el.checkVisibility && !el.checkVisibility({ checkOpacity: true, checkVisibilityCSS: true })) return;
      var r = el.getBoundingClientRect(); if (r.width <= 1 && r.height <= 1) return;
      var pad = 0; shadows(getComputedStyle(el).boxShadow).forEach(function (s) { if (!s.inset) pad = Math.max(pad, s.blur + Math.abs(s.spread) + Math.max(Math.abs(s.x), Math.abs(s.y))); });
      var x0 = r.left - pad, y0 = r.top - pad, x1 = r.right + pad, y1 = r.bottom + pad;
      b = b ? { x0: Math.min(b.x0, x0), y0: Math.min(b.y0, y0), x1: Math.max(b.x1, x1), y1: Math.max(b.y1, y1) } : { x0: x0, y0: y0, x1: x1, y1: y1 };
    });
    return b;
  }

  /* public: specimen element → SVG string, named after the style */
  var still = null;
  function toSVG(spec, name) {
    if (!still) { still = document.createElement("style"); still.textContent = ".ug-still, .ug-still *, .ug-still *::before, .ug-still *::after { animation: none !important; transition: none !important; }"; document.head.appendChild(still); }
    spec.classList.add("ug-still");
    try { return draw(spec, name); } finally { spec.classList.remove("ug-still"); }
  }
  function draw(spec, name) {
    var b = bounds(spec); if (!b) return "";
    var ex = new Export(spec);
    ex.ox = Math.floor(b.x0); ex.oy = Math.floor(b.y0);
    var w = Math.ceil(b.x1) - ex.ox, h = Math.ceil(b.y1) - ex.oy, body = "";
    for (var c = spec.firstChild; c; c = c.nextSibling) if (c.nodeType === 1) body += ex.node(c);
    return '<svg xmlns="http://www.w3.org/2000/svg" width="' + w + '" height="' + h + '" viewBox="0 0 ' + w + " " + h + '" fill="none">' +
      (ex.defs.length ? "<defs>" + ex.defs.join("") + "</defs>" : "") +
      '<g id="' + esc(name || "UI Gallery") + '">' + body + "</g></svg>";
  }


  /* =====================================================================
     Layout tree for the UI Gallery Figma plugin.
     The same rendered specimen, read as nested auto-layout frames: direction, gap, padding,
     alignment, hug / fill / fixed sizing, fills, strokes, radii, effects and styled text.
     Things auto layout cannot draw (ring masks, native checkboxes, clip-paths, rotated parts)
     become small vectors (the SVG drawing above) placed inside the frames.
     ===================================================================== */
  function rgba(c) { return c ? { r: parseInt(c.hex.substr(1, 2), 16) / 255, g: parseInt(c.hex.substr(3, 2), 16) / 255, b: parseInt(c.hex.substr(5, 2), 16) / 255, a: c.a } : null; }
  function colA(s) { var c = col(s); if (!c && /^(transparent|rgba\(|color\(|#[0-9a-f]{4}$|#[0-9a-f]{8}$)/i.test(String(s).trim())) c = { hex: "#000000", a: 0 }; return c; }
  function R(r) { return { x: r.left, y: r.top, w: r.width, h: r.height }; }
  function near(a, b, t) { return Math.abs(a - b) <= (t == null ? 1.5 : t); }
  function boxPad(cs) { return [px(cs.paddingTop) + px(cs.borderTopWidth), px(cs.paddingRight) + px(cs.borderRightWidth), px(cs.paddingBottom) + px(cs.borderBottomWidth), px(cs.paddingLeft) + px(cs.borderLeftWidth)]; }
  var BLOCKISH = /^(block|flex|grid|table|list-item|flow-root|table-row-group|table-header-group|table-footer-group|table-row|table-caption)$/;

  /* gradients → Figma paints (gradientTransform maps node space to gradient space) */
  function gradPaint(g, w, h) {
    var kind = /^(repeating-)?conic/.test(g) ? "A" : (/^(repeating-)?radial/.test(g) ? "R" : (/^(repeating-)?linear/.test(g) ? "L" : null));
    if (!kind) return null;
    var inner = g.slice(g.indexOf("(") + 1, g.lastIndexOf(")")), parts = splitTop(inner), head = "";
    var stripPos = function (p) { return p.replace(/\s+(-?[\d.]+(deg|%|px|turn))(\s+-?[\d.]+(deg|%|px|turn))?$/, "").trim(); };
    if (parts.length && !colA(stripPos(parts[0]))) head = parts.shift();
    var stops = [];
    parts.forEach(function (p) {
      var c = colA(stripPos(p)); if (!c) return;
      var pos = (p.slice(stripPos(p).length).match(/-?[\d.]+(deg|%|px|turn)/g) || []).map(function (v) {
        if (/%$/.test(v)) return px(v) / 100;
        if (/deg$/.test(v)) return px(v) / 360;
        if (/turn$/.test(v)) return px(v);
        return px(v) / Math.max(1, kind === "L" ? w : Math.max(w, h)); /* px stops, roughly */
      });
      if (!pos.length) stops.push({ p: null, c: c }); else pos.forEach(function (q) { stops.push({ p: q, c: c }); });
    });
    if (!stops.length) return null;
    if (stops[0].p == null) stops[0].p = 0;
    if (stops[stops.length - 1].p == null) stops[stops.length - 1].p = 1;
    for (var i = 1; i < stops.length; i++) if (stops[i].p == null) { var j = i; while (stops[j].p == null) j++; for (var k = i; k < j; k++) stops[k].p = stops[i - 1].p + (stops[j].p - stops[i - 1].p) * (k - i + 1) / (j - i + 1); }
    for (var n = 1; n < stops.length; n++) stops[n].p = Math.max(stops[n].p, stops[n - 1].p);
    var st = stops.map(function (s) { return { p: Math.max(0, Math.min(1, s.p)), c: rgba(s.c) }; });
    if (stops.length === 1) return { k: "S", c: st[0].c };
    var m;
    if (kind === "L") {
      var ang = 180, mm;
      if ((mm = head.match(/(-?[\d.]+)deg/))) ang = px(mm[1]);
      else if ((mm = head.match(/(-?[\d.]+)turn/))) ang = px(mm[1]) * 360;
      else if (/^to /.test(head)) {
        var t = head.slice(3).trim().split(/\s+/).sort().join(" "), map = { "top": 0, "right": 90, "bottom": 180, "left": 270, "right top": 45, "bottom right": 135, "bottom left": 225, "left top": 315 };
        ang = map[t] != null ? map[t] : 180;
        if (/ /.test(t)) ang = (t === "right top" ? 90 - Math.atan2(w, h) * 180 / Math.PI : t === "bottom right" ? 90 + Math.atan2(w, h) * 180 / Math.PI : t === "bottom left" ? 270 - Math.atan2(w, h) * 180 / Math.PI : 270 + Math.atan2(w, h) * 180 / Math.PI);
      }
      var a = ang * Math.PI / 180, L = Math.abs(w * Math.sin(a)) + Math.abs(h * Math.cos(a)), dx = Math.sin(a), dy = -Math.cos(a);
      var S = { x: (w / 2 - dx * L / 2) / w, y: (h / 2 - dy * L / 2) / h }, E = { x: (w / 2 + dx * L / 2) / w, y: (h / 2 + dy * L / 2) / h };
      var v = { x: E.x - S.x, y: E.y - S.y }, nn = v.x * v.x + v.y * v.y || 1, A = v.x / nn, B = v.y / nn, C = -v.y / nn, D = v.x / nn;
      m = [[A, B, -(A * S.x + B * S.y)], [C, D, 0.5 - (C * S.x + D * S.y)]];
    } else if (kind === "R") {
      var at = (head.match(/at\s+([^,]+)$/) || [])[1], cxn = 0.5, cyn = 0.5;
      if (at) { var ps = at.trim().split(/\s+/), kw = { left: 0, center: 0.5, right: 1, top: 0, bottom: 1 }; var f1 = function (s, ref) { return kw[s] != null ? kw[s] : (/%$/.test(s) ? px(s) / 100 : px(s) / ref); }; cxn = f1(ps[0], w); cyn = f1(ps[1] || "center", h); }
      var circle = /circle/.test(head), closest = /closest-side/.test(head), fside = /farthest-side/.test(head), rx, ry;
      if (fside) { rx = Math.max(cxn, 1 - cxn); ry = Math.max(cyn, 1 - cyn); }
      else if (closest) { rx = Math.min(cxn, 1 - cxn); ry = Math.min(cyn, 1 - cyn); }
      else { rx = Math.SQRT2 * Math.max(cxn, 1 - cxn); ry = Math.SQRT2 * Math.max(cyn, 1 - cyn); }
      if (circle) { var rp = Math.max(rx * w, ry * h); if (closest) rp = Math.min(rx * w, ry * h); rx = rp / w; ry = rp / h; }
      rx = rx || 0.5; ry = ry || 0.5;
      m = [[0.5 / rx, 0, 0.5 - cxn * 0.5 / rx], [0, 0.5 / ry, 0.5 - cyn * 0.5 / ry]];
    } else { /* conic: Figma's angular starts at 3 o'clock, CSS at 12, both clockwise */
      var fm = head.match(/from\s+(-?[\d.]+)(deg|turn)/), f0 = fm ? px(fm[1]) * (fm[2] === "turn" ? 360 : 1) : 0, fr = f0 * Math.PI / 180, sn = Math.sin(fr), cn = Math.cos(fr);
      m = [[sn, -cn, 0.5 - 0.5 * sn + 0.5 * cn], [cn, sn, 0.5 - 0.5 * cn - 0.5 * sn]];
    }
    return { k: kind, m: m.map(function (row) { return row.map(function (q) { return Math.round(q * 10000) / 10000; }); }), st: st };
  }

  function Tree(root) { this.root = root; this.names = {}; }
  Tree.prototype.name = Export.prototype.name;

  /* fills, strokes, radii, effects, opacity: the frame's own look */
  Tree.prototype.look = function (n, cs, w, h, skipBg) {
    var fills = [], strokePaint = null;
    if (!skipBg) {
      var layers = cs.backgroundImage && cs.backgroundImage !== "none" ? splitTop(cs.backgroundImage) : [], clips = splitTop(cs.backgroundClip || "border-box");
      var clipOf = function (i) { return clips[i % clips.length] || "border-box"; };
      var bw0 = px(cs.borderTopWidth), clearBorder = bw0 > 0 && !col(cs.borderTopColor);
      var bg = col(cs.backgroundColor); if (bg) fills.push({ k: "S", c: rgba(bg) });
      var sizes = splitTop(cs.backgroundSize || "auto"), poss = splitTop(cs.backgroundPosition || "0% 0%"), reps = splitTop(cs.backgroundRepeat || "repeat");
      for (var i = layers.length - 1; i >= 0; i--) {
        /* a layer with its own size that does not repeat (a dot, a bar): its own small rectangle, placed absolutely */
        var bs = splitSpace(sizes[i % sizes.length] || "auto"), rep = reps[i % reps.length] || "repeat";
        if (/no-repeat/.test(rep) && bs[0] !== "auto" && !/cover|contain/.test(bs[0])) {
          var lw = cssLen(bs[0], w), lh = bs[1] && bs[1] !== "auto" ? cssLen(bs[1], h) : lw;
          if (lw < w - 0.5 || lh < h - 0.5) {
            var lp = gradPaint(layers[i], lw, lh); if (!lp) continue;
            var pp = splitSpace(poss[i % poss.length] || "0% 0%");
            var lx = /%$/.test(pp[0]) ? px(pp[0]) / 100 * (w - lw) : cssLen(pp[0], w), ly = /%$/.test(pp[1] || "50%") ? px(pp[1] || "50%") / 100 * (h - lh) : cssLen(pp[1], h);
            (n._bgRel = n._bgRel || []).unshift({ p: lp, x: lx, y: ly, w: lw, h: lh });
            continue;
          }
        }
        var gp = gradPaint(layers[i], w, h); if (!gp) continue;
        /* "gradient border": the bottom layer paints the border box under a padding-box fill, through a clear border */
        if (clearBorder && clipOf(i) === "border-box" && layers.some(function (_, j) { return j < i && clipOf(j) === "padding-box"; })) { strokePaint = gp; continue; }
        fills.push(gp);
      }
    }
    if (fills.length) n.fills = fills;
    if (strokePaint) n.stroke = { p: strokePaint, w: ["Top", "Right", "Bottom", "Left"].map(function (k) { return px(cs["border" + k + "Width"]); }) };
    var sides = ["Top", "Right", "Bottom", "Left"].map(function (k) { var on = cs["border" + k + "Style"] !== "none" && cs["border" + k + "Style"] !== "hidden"; return { w: on ? px(cs["border" + k + "Width"]) : 0, c: col(cs["border" + k + "Color"]), s: cs["border" + k + "Style"] }; });
    var vis = sides.filter(function (s) { return s.w > 0 && s.c; });
    if (vis.length && !strokePaint) {
      var main = vis.slice().sort(function (a, b) { return b.w - a.w; })[0];
      n.stroke = { c: rgba(main.c), w: sides.map(function (s) { return s.c ? s.w : 0; }) };
      if (main.s === "dashed") n.stroke.dash = [main.w * 3, main.w * 2]; else if (main.s === "dotted") n.stroke.dash = [main.w, main.w];
    }
    var r = radii(cs, w, h); if (r.some(function (v) { return v > 0; })) n.r = r.map(r2);
    var fx = [];
    shadows(cs.boxShadow).reverse().forEach(function (s) { fx.push({ k: s.inset ? "I" : "D", c: rgba(s.c), x: s.x, y: s.y, b: s.blur, s: s.spread }); });
    var bf = (cs.backdropFilter || cs.webkitBackdropFilter || "").match(/blur\(([\d.]+)px\)/); if (bf) fx.push({ k: "BB", b: px(bf[1]) });
    var lf = (cs.filter || "").match(/blur\(([\d.]+)px\)/); if (lf) fx.push({ k: "LB", b: px(lf[1]) });
    (cs.filter || "").replace(/drop-shadow\(([^()]*(\([^()]*\))?[^()]*)\)/g, function (_, inner) { var s = shadows(inner)[0]; if (s) fx.push({ k: "D", c: rgba(s.c), x: s.x, y: s.y, b: s.blur, s: 0 }); });
    if (fx.length) n.fx = fx;
    if (cs.opacity !== "1") n.op = px(cs.opacity);
    return n;
  };
  function decorated(cs) {
    return col(cs.backgroundColor) || (cs.backgroundImage && cs.backgroundImage !== "none") || cs.boxShadow !== "none" ||
      ["Top", "Right", "Bottom", "Left"].some(function (k) { return px(cs["border" + k + "Width"]) > 0 && cs["border" + k + "Style"] !== "none"; }) ||
      px(cs.paddingTop) + px(cs.paddingRight) + px(cs.paddingBottom) + px(cs.paddingLeft) > 0 || px(cs.borderTopLeftRadius) > 0 || (cs.backdropFilter && cs.backdropFilter !== "none");
  }

  /* styled text runs for a text block: text nodes, <br> and inline elements in reading order */
  function runStyle(cs) {
    var fc = cs.webkitTextFillColor && col(cs.webkitTextFillColor) && cs.webkitTextFillColor !== cs.color ? col(cs.webkitTextFillColor) : col(cs.color);
    var dl = cs.textDecorationLine || "";
    return { f: family(cs), w: parseInt(cs.fontWeight, 10) || 400, i: cs.fontStyle === "italic", s: px(cs.fontSize), c: rgba(fc) || { r: 0, g: 0, b: 0, a: 1 },
      d: dl.indexOf("underline") > -1 ? "U" : (dl.indexOf("line-through") > -1 ? "S" : ""), ls: cs.letterSpacing === "normal" ? 0 : r2(px(cs.letterSpacing)),
      lh: cs.lineHeight === "normal" ? 0 : r2(px(cs.lineHeight)), tc: cs.textTransform === "uppercase" ? "U" : cs.textTransform === "lowercase" ? "L" : cs.textTransform === "capitalize" ? "T" : "" };
  }
  var mctx;
  function spaces(w, cs) { /* as many spaces as fill w px in this font */
    mctx = mctx || document.createElement("canvas").getContext("2d");
    mctx.font = cs.fontStyle + " " + cs.fontWeight + " " + cs.fontSize + " " + cs.fontFamily;
    var sw = mctx.measureText(" ").width + px(cs.letterSpacing) || 4;
    return new Array(Math.max(1, Math.round(w / sw)) + 1).join(" ");
  }
  function pseudoText(cs) { var m = (cs.content || "").match(/^"(.*)"$/); return m ? m[1].replace(/\\([0-9a-f]{1,6})\s?/gi, function (_, h) { return String.fromCodePoint(parseInt(h, 16)); }) : ""; }
  function isAbs(cs) { return cs.position === "absolute" || cs.position === "fixed"; }
  function pseudoOn(el, which) { var cs = getComputedStyle(el, which); return cs && cs.content !== "none" && cs.content !== "normal" && cs.display !== "none" ? cs : null; }
  /* can this element be one Figma text layer? only text, <br> and plain inline elements inside */
  function textOnly(el) {
    var hasText = false, ok = true;
    (function walk(e, top) {
      ["::before", "::after"].forEach(function (w) { var p = pseudoOn(e, w); if (!p || isAbs(p)) return; if (p.display !== "inline" || decorated(p) && !pseudoText(p)) ok = false; else if (pseudoText(p)) hasText = true; });
      for (var c = e.firstChild; c && ok; c = c.nextSibling) {
        if (c.nodeType === 3) { if (/\S/.test(c.nodeValue)) hasText = true; continue; }
        if (c.nodeType !== 1) continue;
        var t = c.tagName.toLowerCase(); if (t === "br") continue;
        var ccs = getComputedStyle(c); if (ccs.display === "none") continue;
        if (top && isAbs(ccs)) continue; /* drawn as an absolute child */
        if (/^(svg|img|input|textarea|select|progress|meter|canvas|video)$/.test(t)) { ok = false; return; }
        /* an undecorated inline-block (a text-styled button or link) still reads as part of the sentence */
        if (ccs.display !== "inline" && !(/^inline-(block|flex)$/.test(ccs.display) && !decorated(ccs) && !px(ccs.paddingLeft) && !px(ccs.paddingRight))) { ok = false; return; }
        if (t === "button" && ccs.display === "inline" && decorated(ccs)) { ok = false; return; }
        walk(c, false);
      }
    })(el, true);
    return ok && hasText;
  }
  Tree.prototype.runs = function (el) {
    var segs = [];
    /* Figma text has no margins: side margin and padding of inline parts become spaces of about the same width */
    var gapL = function (c) { return px(c.marginLeft) + px(c.paddingLeft); }, gapR = function (c) { return px(c.marginRight) + px(c.paddingRight); };
    var pad = function (w, c) { if (w > 1.5) segs.push({ t: spaces(w, c), cs: c, pre: true }); };
    var pseudo = function (p) { pad(gapL(p), p); segs.push({ t: pseudoText(p), cs: p, pre: true }); pad(gapR(p), p); };
    (function walk(e, cs, top) {
      if (!top) pad(gapL(cs), cs);
      var b = pseudoOn(e, "::before"); if (b && !isAbs(b) && pseudoText(b)) pseudo(b);
      for (var c = e.firstChild; c; c = c.nextSibling) {
        if (c.nodeType === 3) segs.push({ t: c.nodeValue, cs: cs, pre: /^pre/.test(cs.whiteSpace) || cs.whiteSpace === "break-spaces" });
        else if (c.nodeType === 1) {
          var ccs = getComputedStyle(c); if (ccs.display === "none" || (top && isAbs(ccs))) continue;
          if (c.tagName.toLowerCase() === "br") segs.push({ t: "\n", cs: cs, pre: true }); else walk(c, ccs, false);
        }
      }
      var a = pseudoOn(e, "::after"); if (a && !isAbs(a) && pseudoText(a)) pseudo(a);
      if (!top) pad(gapR(cs), cs);
    })(el, getComputedStyle(el), true);
    var out = "", runs = [];
    segs.forEach(function (s) {
      var t = s.pre ? s.t : s.t.replace(/[\t\n\r ]+/g, " ");
      if (!s.pre && / $/.test(out) && /^ /.test(t)) t = t.slice(1);
      if (!t) return;
      var st = runStyle(s.cs), tc = textCase(t, s.cs);
      runs.push({ a: out.length, b: out.length + tc.length, st: st });
      out += tc;
    });
    var lead = out.length - out.replace(/^[ \n]+/, "").length; out = out.replace(/^[ \n]+/, "");
    var trimmed = out.replace(/[ \n]+$/, ""), cut = out.length - trimmed.length; out = trimmed;
    runs = runs.map(function (r) { return { a: Math.max(0, r.a - lead), b: Math.min(out.length, r.b - lead), st: r.st }; }).filter(function (r) { return r.b > r.a; });
    /* merge neighbours with the same style */
    var merged = [];
    runs.forEach(function (r) { var p = merged[merged.length - 1]; if (p && JSON.stringify(p.st) === JSON.stringify(r.st) && p.b === r.a) p.b = r.b; else merged.push(r); });
    return { chars: out, runs: merged, cut: cut };
  };
  /* rects of the text a reader sees: skips text inside absolutely positioned or hidden parts */
  function textRects(el) {
    var out = [], rg = document.createRange(), w = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
    for (var t = w.nextNode(); t; t = w.nextNode()) {
      if (!/\S/.test(t.nodeValue)) continue;
      var hidden = false;
      for (var a = t.parentElement; a && a !== el.parentElement; a = a.parentElement) { var acs = getComputedStyle(a); if (a !== el && isAbs(acs) || acs.display === "none" || acs.visibility === "hidden") { hidden = true; break; } }
      if (hidden) continue;
      rg.selectNodeContents(t);
      Array.prototype.forEach.call(rg.getClientRects(), function (q) { if (q.width > 0.5 && q.height > 0.5) out.push(q); });
    }
    return out;
  }
  function lineCount(el) {
    var tops = []; textRects(el).forEach(function (q) { if (!tops.some(function (t) { return near(t, q.top, 3); })) tops.push(q.top); });
    return tops.length || 1;
  }
  function textNode(chars, runs, align) { return { t: "T", chars: chars, runs: runs.map(function (r) { var o = { a: r.a, b: r.b }; for (var k in r.st) o[k] = r.st[k]; return o; }), al: align }; }
  function alignOf(cs) { var a = cs.textAlign; return a === "center" || a === "-webkit-center" ? "CENTER" : (a === "right" || a === "end" || a === "-webkit-right" ? "RIGHT" : (a === "justify" ? "JUSTIFIED" : "LEFT")); }

  /* a vector stand-in, drawn with the SVG exporter above, for what auto layout cannot express */
  Tree.prototype.vec = function (el, box, which) {
    var ex = new Export(this.root); ex.ox = box.x; ex.oy = box.y;
    var body = which ? ex.pseudo(el, which, el.getBoundingClientRect(), getComputedStyle(el)) : ex.node(el);
    if (!body) return null;
    var w = Math.max(1, Math.ceil(box.w)), h = Math.max(1, Math.ceil(box.h));
    return { t: "V", svg: '<svg xmlns="http://www.w3.org/2000/svg" width="' + w + '" height="' + h + '" viewBox="0 0 ' + w + " " + h + '" fill="none">' + (ex.defs.length ? "<defs>" + ex.defs.join("") + "</defs>" : "") + body + "</svg>", _r: { x: box.x, y: box.y, w: w, h: h } };
  };
  function needsVector(el, cs, tag) {
    if (tag === "progress" || tag === "meter") return true;
    if (tag === "input" && /^(checkbox|radio)$/.test((el.getAttribute("type") || "").toLowerCase()) && cs.appearance !== "none" && cs.webkitAppearance !== "none") return true;
    if (cs.clipPath && cs.clipPath !== "none") return true;
    var r = el.getBoundingClientRect();
    if (ringMask(cs, r.width)) return true;
    if (/repeating-/.test(cs.backgroundImage) && !el.firstElementChild && !/\S/.test(el.textContent)) return true;
    if (cs.transform && cs.transform !== "none") { var m = cs.transform.match(/matrix\(([^)]+)\)/); if (!m) return true; var v = m[1].split(",").map(px); if (!near(v[0], 1, 0.01) || !near(v[1], 0, 0.01) || !near(v[2], 0, 0.01) || !near(v[3], 1, 0.01)) return true; }
    return false;
  }

  /* one element → a frame, a text layer or a vector */
  Tree.prototype.el = function (el) {
    if (el.nodeType !== 1) return null;
    var tag = el.tagName.toLowerCase();
    if (/^(script|style|template|option|datalist|br)$/.test(tag)) return null;
    if (el.checkVisibility && !el.checkVisibility({ checkOpacity: true, checkVisibilityCSS: true })) return null;
    var cs = getComputedStyle(el);
    if (cs.display === "none" || cs.visibility === "hidden" || cs.opacity === "0" || cs.display === "contents") return null;
    var rect = el.getBoundingClientRect(), box = R(rect);
    if (rect.width <= 1 && rect.height <= 1) return null; /* visually hidden */
    if (rect.width < 0.5 || rect.height < 0.5) return null; /* scaled to nothing (a fill waiting for hover) */
    var node;
    if (tag === "svg") {
      var ex = new Export(this.root); ex.ox = box.x; ex.oy = box.y;
      var w = Math.max(1, Math.round(box.w * 100) / 100), h = Math.max(1, Math.round(box.h * 100) / 100);
      node = { t: "V", svg: '<svg xmlns="http://www.w3.org/2000/svg" width="' + w + '" height="' + h + '" viewBox="0 0 ' + w + " " + h + '" fill="none">' + ex.svg(el, rect) + "</svg>", _r: box };
    } else if (needsVector(el, cs, tag)) node = this.vec(el, box);
    else if (/^(input|textarea|select)$/.test(tag)) node = this.field(el, cs, box, tag);
    else if (textOnly(el)) node = this.textBlock(el, cs, box);
    else node = this.frame(el, cs, box);
    if (!node) return null;
    node.n = node.n || this.name(el);
    node._r = node._r || box; node._el = el;
    node._cs = { position: cs.position, zIndex: cs.zIndex, display: cs.display, flexGrow: cs.flexGrow, alignSelf: cs.alignSelf, marginLeft: cs.marginLeft, marginRight: cs.marginRight, marginTop: cs.marginTop, marginBottom: cs.marginBottom };
    if (isAbs(cs)) node.abs = 1;
    /* an outline (the focus ring) is drawn outside the box: a stroked layer over it, grown by offset + width */
    var ow = px(cs.outlineWidth), oc = cs.outlineStyle !== "none" && ow > 0 && colA(cs.outlineColor);
    if (oc && oc.a > 0 && node.t === "F") {
      var grow = Math.max(-ow, px(cs.outlineOffset)) + ow, rr = radii(cs, box.w, box.h);
      node.kids = (node.kids || []).concat([{ t: "F", n: "focus ring", kids: [], fills: [], abs: 1,
        stroke: { c: rgba(oc), w: [ow, ow, ow, ow], dash: cs.outlineStyle === "dashed" ? [ow * 2, ow * 2] : cs.outlineStyle === "dotted" ? [ow, ow] : undefined },
        r: rr.some(function (v) { return v > 0; }) ? rr.map(function (v) { return r2(v > 0 ? v + grow : 0); }) : undefined,
        L: { m: "H", sp: 0, pad: [0, 0, 0, 0], pa: "MIN", ca: "MIN" }, sz: { h: "FIXED", v: "FIXED" },
        _r: { x: box.x - grow, y: box.y - grow, w: box.w + 2 * grow, h: box.h + 2 * grow } }]);
    }
    return node;
  };
  Tree.prototype.textBlock = function (el, cs, box) {
    var rr = this.runs(el); if (!rr.chars) return null;
    var t = textNode(rr.chars, rr.runs, alignOf(cs));
    if (cs.backgroundClip === "text" || cs.webkitBackgroundClip === "text") { var g = (cs.backgroundImage || "").match(/(linear|radial|conic)-gradient\(.*\)/); var gp = g && gradPaint(splitTop(cs.backgroundImage)[0], box.w, box.h); if (gp) t.gf = gp; }
    var lines = lineCount(el), pad = boxPad(cs), inner = { x: box.x + pad[3], y: box.y + pad[0], w: box.w - pad[1] - pad[3], h: box.h - pad[0] - pad[2] };
    var trunc = cs.textOverflow === "ellipsis" && el.scrollWidth > el.clientWidth + 1;
    t.lines = lines; if (trunc) t.trunc = 1;
    var abs = this.absKids(el, box);
    var deco = decorated(cs) && !(cs.backgroundClip === "text" || cs.webkitBackgroundClip === "text");
    if (!deco && !abs.length) { /* plain text element: one text layer the size of the element */
      t._r = box; t.n = this.name(el);
      t._block = BLOCKISH.test(cs.display);
      var q0 = textRects(el); t._tw = q0.length ? Math.max.apply(null, q0.map(function (q) { return q.right; })) - Math.min.apply(null, q0.map(function (q) { return q.left; })) : 0; /* the text's own width, to tell a stretched box from a hugging one */
      return t;
    }
    /* decorated text (a pill, a label with padding): a frame that hugs a text layer */
    var qs = textRects(el), tb = inner;
    if (qs.length) { var x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity; qs.forEach(function (q) { x0 = Math.min(x0, q.left); y0 = Math.min(y0, q.top); x1 = Math.max(x1, q.right); y1 = Math.max(y1, q.bottom); }); tb = { x: x0, y: y0, w: x1 - x0, h: y1 - y0 }; }
    if (lines > 1 || trunc) { tb.x = inner.x; tb.w = inner.w; } /* wrapping text fills the box */
    t._r = tb; t.n = "text"; t._block = lines > 1;
    var f = this.look({ t: "F", n: this.name(el), kids: [t].concat(abs) }, cs, box.w, box.h, cs.backgroundClip === "text");
    f._r = box; if (cs.overflow !== "visible" && cs.overflowX !== "visible") f.clip = 1;
    this.layout(f, cs, box, [t]);
    return f;
  };
  Tree.prototype.field = function (el, cs, box, tag) {
    var type = (el.getAttribute("type") || "text").toLowerCase(), text = "", phCs = null;
    if (tag === "select") text = el.options && el.selectedIndex > -1 ? el.options[el.selectedIndex].text : "";
    else if (!/^(range|color|file|hidden|submit|button|reset|image|checkbox|radio)$/.test(type)) {
      text = el.value; if (type === "password" && text) text = text.replace(/./g, "•");
      if (!text && el.placeholder) { text = el.placeholder; phCs = getComputedStyle(el, "::placeholder"); }
    }
    var f = this.look({ t: "F", n: this.name(el), kids: [] }, cs, box.w, box.h);
    var pad = boxPad(cs), inner = { x: box.x + pad[3], y: box.y + pad[0], w: box.w - pad[1] - pad[3], h: box.h - pad[0] - pad[2] };
    var area = tag === "textarea";
    f.L = { m: area ? "V" : "H", sp: 8, pad: pad.map(r2), pa: tag === "select" ? "SB" : (alignOf(cs) === "CENTER" ? "CENTER" : alignOf(cs) === "RIGHT" ? "MAX" : "MIN"), ca: area ? "MIN" : "CENTER" };
    f.sz = { h: "FIXED", v: "FIXED" }; f.clip = 1;
    if (text) {
      var st = runStyle(cs); if (phCs) st.c = rgba(col(phCs.color)) || st.c;
      var t = textNode(text, [{ a: 0, b: text.length, st: st }], alignOf(cs));
      t.n = phCs ? "placeholder" : "value"; t._r = inner; t.sz = { h: "FILL", v: "HUG" };
      if (area) t.lines = 2; else t.trunc = 1;
      f.kids.push(t);
    }
    if (tag === "select") { /* the native chevron */
      var c = rgba(col(cs.color)) || { r: 0, g: 0, b: 0, a: 1 }, hx = "#" + [c.r, c.g, c.b].map(function (v) { var s = Math.round(v * 255).toString(16); return s.length < 2 ? "0" + s : s; }).join("");
      f.kids.push({ t: "V", n: "chevron", svg: '<svg xmlns="http://www.w3.org/2000/svg" width="12" height="12" viewBox="0 0 12 12" fill="none"><path d="M3 4.5L6 7.5L9 4.5" stroke="' + hx + '" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>', _r: { x: inner.x + inner.w - 12, y: inner.y + inner.h / 2 - 6, w: 12, h: 12 }, sz: { h: "FIXED", v: "FIXED" } });
    }
    return f;
  };
  /* absolutely positioned children and pseudo-elements, placed by x / y inside their frame */
  Tree.prototype.absKids = function (el, box) {
    var out = [], self = this;
    ["::before", "::after"].forEach(function (w) { var p = pseudoOn(el, w); if (p && isAbs(p)) { var n = self.absPseudo(el, w, p); if (n) out.push(n); } });
    for (var c = el.firstElementChild; c; c = c.nextElementSibling) { var ccs = getComputedStyle(c); if (isAbs(ccs)) { var n = this.el(c); if (n) { n.abs = 1; out.push(n); } } }
    return out;
  };
  Tree.prototype.absPseudo = function (el, which, cs) {
    if (cs.visibility === "hidden" || cs.opacity === "0") return null;
    var cb = el; while (cb && cb !== this.root.parentNode && getComputedStyle(cb).position === "static") cb = cb.parentElement;
    if (!cb || cb === this.root.parentNode) return null;
    var cbCs = getComputedStyle(cb), cr = cb.getBoundingClientRect(), pl = cr.left + px(cbCs.borderLeftWidth), pt = cr.top + px(cbCs.borderTopWidth);
    var pw = cr.width - px(cbCs.borderLeftWidth) - px(cbCs.borderRightWidth), ph = cr.height - px(cbCs.borderTopWidth) - px(cbCs.borderBottomWidth);
    var w = px(cs.width), h = px(cs.height);
    if (cs.boxSizing === "content-box") { w += px(cs.paddingLeft) + px(cs.paddingRight) + px(cs.borderLeftWidth) + px(cs.borderRightWidth); h += px(cs.paddingTop) + px(cs.paddingBottom) + px(cs.borderTopWidth) + px(cs.borderBottomWidth); }
    var x = cs.left !== "auto" ? pl + px(cs.left) : (cs.right !== "auto" ? pl + pw - px(cs.right) - w : pl);
    var y = cs.top !== "auto" ? pt + px(cs.top) : (cs.bottom !== "auto" ? pt + ph - px(cs.bottom) - h : pt);
    if (w < 0.5 && h < 0.5) return null;
    var box = { x: x, y: y, w: w, h: h }, n;
    var mz = (cs.transform || "").match(/matrix\(([^)]+)\)/); if (mz) { var mzv = mz[1].split(",").map(px); if (Math.abs(mzv[0]) < 0.01 && Math.abs(mzv[1]) < 0.01 || Math.abs(mzv[2]) < 0.01 && Math.abs(mzv[3]) < 0.01) return null; }
    var rot = cs.transform && cs.transform !== "none" && !/^matrix\(1, 0, 0, 1,/.test(cs.transform);
    if (rot || ringMask(cs, w) || (cs.clipPath && cs.clipPath !== "none")) {
      /* rotated or masked: a vector the size of what it covers */
      var pad = rot ? Math.max(w, h) * 0.5 : 0, vb = { x: x - pad, y: y - pad, w: w + pad * 2, h: h + pad * 2 };
      n = this.vec(el, vb, which); if (!n) return null;
    } else {
      if (cs.transform && cs.transform !== "none") { var mv = cs.transform.match(/matrix\(([^)]+)\)/)[1].split(",").map(px); box.x += mv[4]; box.y += mv[5]; }
      n = this.look({ t: "F", n: "", kids: [] }, cs, w, h); n._r = box;
      var txt = pseudoText(cs);
      if (txt) { var t = textNode(textCase(txt, cs), [{ a: 0, b: textCase(txt, cs).length, st: runStyle(cs) }], alignOf(cs)); t.n = "text"; t._r = box; t.lines = 1; n.kids.push(t); n.L = { m: "H", sp: 0, pad: boxPad(cs).map(r2), pa: "CENTER", ca: "CENTER" }; }
      else n.L = { m: "H", sp: 0, pad: [0, 0, 0, 0], pa: "MIN", ca: "MIN" };
      n.sz = { h: "FIXED", v: "FIXED" };
    }
    n.n = this.name(el, which); n.abs = 1; n._which = which; n._cs = { position: cs.position, zIndex: cs.zIndex, display: cs.display };
    return n;
  };
  /* an in-flow pseudo-element has no box to measure, so a real span stands in for it a moment */
  Tree.prototype.flowPseudo = function (el, which, cs) {
    if (cs.display === "inline" && !pseudoText(cs)) return null;
    if (!hide) { hide = document.createElement("style"); hide.textContent = ".ug-hb::before { content: none !important; } .ug-ha::after { content: none !important; }"; document.head.appendChild(hide); }
    var span = document.createElement("span"), cls = which === "::before" ? "ug-hb" : "ug-ha";
    for (var i = 0; i < cs.length; i++) { var k = cs[i]; if (k !== "content") span.style.setProperty(k, cs.getPropertyValue(k)); }
    span.style.setProperty("animation", "none"); span.style.setProperty("transition", "none");
    var txt = pseudoText(cs); if (txt) span.textContent = txt;
    el.classList.add(cls);
    if (which === "::before") el.insertBefore(span, el.firstChild); else el.appendChild(span);
    try { var n = this.el(span); if (n) { n.n = this.name(el, which); } return n; }
    finally { span.remove(); el.classList.remove(cls); }
  };
  /* the anonymous text between elements inside a flex row or a block */
  Tree.prototype.anonText = function (node, cs) {
    var rg = document.createRange(); rg.selectNodeContents(node);
    var rs = Array.prototype.filter.call(rg.getClientRects(), function (q) { return q.width > 0.5; }); if (!rs.length) return null;
    var x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity, tops = [];
    rs.forEach(function (q) { x0 = Math.min(x0, q.left); y0 = Math.min(y0, q.top); x1 = Math.max(x1, q.right); y1 = Math.max(y1, q.bottom); if (!tops.some(function (t) { return near(t, q.top, 3); })) tops.push(q.top); });
    var t = /^pre/.test(cs.whiteSpace) ? node.nodeValue : node.nodeValue.replace(/[\t\n\r ]+/g, " ");
    if (!/^pre/.test(cs.whiteSpace)) { /* in a line of text, a space next to an inline part is part of the sentence; flex and grid drop it */
      var inl = !/flex|grid/.test(cs.display);
      if (!(inl && node.previousSibling)) t = t.replace(/^ /, "");
      if (!(inl && node.nextSibling)) t = t.replace(/ $/, "");
      if (!t.trim()) return null;
    }
    t = textCase(t, cs);
    var n = textNode(t, [{ a: 0, b: t.length, st: runStyle(cs) }], alignOf(cs));
    n.n = "text"; n._r = { x: x0, y: y0, w: x1 - x0, h: y1 - y0 }; n.lines = tops.length;
    return n;
  };

  Tree.prototype.frame = function (el, cs, box) {
    var f = this.look({ t: "F", n: "", kids: [] }, cs, box.w, box.h);
    if (cs.overflow !== "visible" && cs.overflowX !== "visible") f.clip = 1;
    /* a box that scrolls on the page scrolls in a Figma prototype too */
    var sx = /auto|scroll/.test(cs.overflowX) && el.scrollWidth > el.clientWidth + 1, sy = /auto|scroll/.test(cs.overflowY) && el.scrollHeight > el.clientHeight + 1;
    if (sx || sy) { f.clip = 1; f.ov = sx && sy ? "B" : sx ? "H" : "V"; }
    var flow = [], abs = [], self = this;
    ["::before"].forEach(function (w) { var p = pseudoOn(el, w); if (!p) return; var n = isAbs(p) ? self.absPseudo(el, w, p) : self.flowPseudo(el, w, p); if (n) (n.abs ? abs : flow).push(n); });
    for (var c = el.firstChild; c; c = c.nextSibling) {
      if (c.nodeType === 3) { if (/\S/.test(c.nodeValue)) { var tn = this.anonText(c, cs); if (tn) flow.push(tn); } continue; }
      var n = this.el(c); if (!n) continue;
      (n.abs ? abs : flow).push(n);
    }
    var pa = pseudoOn(el, "::after"); if (pa) { var an = isAbs(pa) ? this.absPseudo(el, "::after", pa) : this.flowPseudo(el, "::after", pa); if (an) (an.abs ? abs : flow).push(an); }
    f.kids = abs; this.layout(f, cs, box, flow); /* layout() places the absolute layers above or below the flow */
    return f;
  };

  /* infer auto layout from where the browser put the children */
  Tree.prototype.layout = function (f, cs, box, flow, padOverride) {
    var pad = padOverride || boxPad(cs), cb = { x: box.x + pad[3], y: box.y + pad[0], w: box.w - pad[1] - pad[3], h: box.h - pad[0] - pad[2] };
    var disp = cs.display, flex = /flex/.test(disp), grid = /grid/.test(disp), mode, wrap = false;
    var items = flow.slice();
    function rr(n) { return n._r; }
    if (flex) {
      mode = /column/.test(cs.flexDirection) ? "V" : "H";
      if (cs.flexWrap !== "nowrap" && mode === "H" && items.length > 1) { var t0 = rr(items[0]).y; wrap = items.some(function (n) { return rr(n).y > t0 + rr(items[0]).h - 1; }); }
    } else if (/table-row$/.test(disp)) mode = "H";
    else if (items.length < 2) mode = grid ? "H" : "V";
    else {
      var vert = true, horiz = true;
      var byY = items.slice().sort(function (a, b) { return rr(a).y - rr(b).y; }), byX = items.slice().sort(function (a, b) { return rr(a).x - rr(b).x; });
      for (var i = 1; i < items.length; i++) { if (rr(byY[i]).y < rr(byY[i - 1]).y + rr(byY[i - 1]).h - 1.5) vert = false; if (rr(byX[i]).x < rr(byX[i - 1]).x + rr(byX[i - 1]).w - 1.5) horiz = false; }
      mode = vert ? "V" : "H"; if (!vert && !horiz) wrap = true; /* a grid or a flow of inline boxes: rows that wrap */
    }
    var P = mode === "H" ? "x" : "y", Q = mode === "H" ? "y" : "x", PS = mode === "H" ? "w" : "h", QS = mode === "H" ? "h" : "w";
    if (wrap) items.sort(function (a, b) { return near(rr(a).y, rr(b).y, 2) ? rr(a).x - rr(b).x : rr(a).y - rr(b).y; });
    else items.sort(function (a, b) { return rr(a)[P] - rr(b)[P]; });
    var L = { m: mode, sp: 0, pad: pad.slice(), pa: "MIN", ca: "MIN" }, kids = [];
    var lines = [items];
    if (wrap) { /* rows: an item joins the row its vertical extent overlaps */
      lines = []; var lb = null;
      items.slice().sort(function (a, b) { return rr(a).y - rr(b).y; }).forEach(function (n) {
        var A = rr(n); if (lb && A.y < lb.y1 - 0.5) { lines[lines.length - 1].push(n); lb.y1 = Math.max(lb.y1, A.y + A.h); } else { lines.push([n]); lb = { y1: A.y + A.h }; }
      });
      lines.forEach(function (ln) { ln.sort(function (a, b) { return rr(a).x - rr(b).x; }); });
      items = [].concat.apply([], lines);
    }
    /* gaps along the main axis */
    var gaps = [];
    lines.forEach(function (ln) { for (var i = 1; i < ln.length; i++) gaps.push({ g: rr(ln[i])[P] - (rr(ln[i - 1])[P] + rr(ln[i - 1])[PS]), i: ln[i], prev: ln[i - 1] }); });
    var jc = cs.justifyContent || "normal", sb = flex && /space-(between|around|evenly)/.test(jc) && !wrap;
    var autoGap = function (gp) { var a = gp.i._cs, b = gp.prev._cs; return (a && (mode === "H" ? a.marginLeft : a.marginTop) === "auto") || (b && (mode === "H" ? b.marginRight : b.marginBottom) === "auto"); };
    var spacers = {};
    if (gaps.length) {
      var fixed = gaps.filter(function (gp) { return !autoGap(gp); }).map(function (gp) { return gp.g; });
      var uni = fixed.length && Math.max.apply(null, fixed) - Math.min.apply(null, fixed) <= 1.5;
      if (sb) { L.pa = "SB"; L.sp = fixed.length ? Math.max(0, Math.round(Math.min.apply(null, fixed))) : 0; }
      else if (!fixed.length || uni) { L.sp = fixed.length ? Math.round(fixed.reduce(function (s, v) { return s + v; }, 0) / fixed.length * 100) / 100 : 0; }
      else { L.sp = 0; }
      if (!sb) gaps.forEach(function (gp) {
        if (autoGap(gp)) spacers[items.indexOf(gp.i)] = { grow: 1 };
        else if (!uni && !wrap && gp.g > 0.5) spacers[items.indexOf(gp.i)] = { size: r2(gp.g) };
      });
      if (wrap) { var lg = []; for (var li = 1; li < lines.length; li++) lg.push(Math.min.apply(null, lines[li].map(function (n) { return rr(n).y; })) - Math.max.apply(null, lines[li - 1].map(function (n) { return rr(n).y + rr(n).h; }))); L.csp = lg.length ? Math.max(0, Math.round(Math.min.apply(null, lg))) : 0; L.wrap = 1; }
    }
    /* main-axis alignment and padding */
    var first = items[0], last = items[items.length - 1], cbP = cb[P], cbPE = cb[P] + cb[PS];
    var anyFill = false;
    if (items.length && !wrap) {
      var start = rr(first)[P] - cbP, end = cbPE - (rr(last)[P] + rr(last)[PS]);
      var grows = items.some(function (n) { return n._cs && flex && px(n._cs.flexGrow) > 0; }) || Object.keys(spacers).some(function (k) { return spacers[k].grow; });
      if (L.pa === "SB" || grows) { anyFill = true; L.pad[mode === "H" ? 3 : 0] += Math.max(0, start); L.pad[mode === "H" ? 1 : 2] += Math.max(0, end); }
      else if (near(start, 0, 1) && near(end, 0, 1)) { /* hugs */ }
      else if (near(start, end, 1.5) && /center/.test(jc + " " + (mode === "V" && !flex ? "" : ""))) L.pa = "CENTER";
      else if (near(start, end, 1.5) && start > 1) L.pa = "CENTER";
      else if (near(end, 0, 1) && start > 1) L.pa = "MAX";
      else if (mode === "V") { L.pad[0] += Math.max(0, start); L.pad[2] += Math.max(0, end); } /* margins inside a block become padding, so it still hugs */
      else { L.pad[3] += Math.max(0, start); } /* free space at the end of a row */
      var used = items.reduce(function (s, n) { return s + rr(n)[PS]; }, 0) + gaps.reduce(function (s, gp) { return s + gp.g; }, 0);
      var hugP = near(box[PS], used + L.pad[mode === "H" ? 3 : 0] + L.pad[mode === "H" ? 1 : 2], 1.5) && L.pa !== "SB" && !anyFill;
      f.sz = f.sz || {}; f.sz[mode === "H" ? "h" : "v"] = hugP ? "HUG" : "FIXED";
    } else { f.sz = f.sz || {}; f.sz[mode === "H" ? "h" : "v"] = items.length ? "FIXED" : "FIXED"; }
    /* cross-axis alignment */
    if (items.length) {
      var cS = cb[Q], cE = cb[Q] + cb[QS], offs = (wrap ? [] : items).map(function (n) { return { s: rr(n)[Q] - cS, e: cE - (rr(n)[Q] + rr(n)[QS]) }; });
      var ai = cs.alignItems || "normal";
      if (wrap) L.ca = "MIN";
      else if (offs.every(function (o) { return near(o.s, 0, 1); })) L.ca = "MIN";
      else if (offs.every(function (o) { return near(o.s, o.e, 1.5); })) L.ca = "CENTER";
      else if (offs.every(function (o) { return near(o.e, 0, 1); })) L.ca = "MAX";
      else if (flex && mode === "H" && /baseline/.test(ai)) L.ca = "BASELINE";
      else if (/center/.test(ai)) L.ca = "CENTER";
      else if (/end/.test(ai)) L.ca = "MAX";
      if (L.ca === "MIN" && !wrap) { var ms = Math.min.apply(null, offs.map(function (o) { return o.s; })); if (ms > 1) L.pad[mode === "H" ? 0 : 3] += ms; }
      var maxQ = Math.max.apply(null, items.map(function (n) { return rr(n)[QS]; }));
      var crossUsed = wrap ? (Math.max.apply(null, items.map(function (n) { return rr(n)[Q] + rr(n)[QS]; })) - Math.min.apply(null, items.map(function (n) { return rr(n)[Q]; }))) : maxQ;
      var hugQ = near(box[QS], crossUsed + L.pad[mode === "H" ? 0 : 3] + L.pad[mode === "H" ? 2 : 1], 1.5);
      f.sz[mode === "H" ? "v" : "h"] = hugQ ? "HUG" : "FIXED";
      /* children: fill along the cross axis when they span it, fill along the main axis when they grow */
      items.forEach(function (n, k) {
        var o = wrap ? { s: 1e9, e: 1e9 } : offs[k], ncs = n._cs, blockish = n.t === "T" ? (n._block || n.lines > 1) : (ncs ? (BLOCKISH.test(ncs.display) || (flex && !/^(center|start|end|flex-start|flex-end|baseline)/.test(ncs.alignSelf === "auto" ? ai : ncs.alignSelf))) : false);
        n.sz = n.sz || {}; n._own = { h: n.sz.h, v: n.sz.v }; /* its own sizing, before the parent asks it to fill */
        if (near(o.s, 0, 1) && near(o.e, 0, 1) && blockish && !(n.t === "T" && n.lines < 2 && mode === "H")) n.sz[mode === "H" ? "v" : "h"] = "FILL";
        if (flex && ncs && px(ncs.flexGrow) > 0) n.sz[mode === "H" ? "h" : "v"] = "FILL";
      });
      var qk = mode === "H" ? "v" : "h";
      /* a column whose children stretch across it gets its width from its own box, not from them */
      if (hugQ && mode === "V" && items.some(function (n) { return n.sz.h === "FILL"; }) && !/^inline/.test(disp) && !isAbs(cs)) { f.sz.h = "FIXED"; hugQ = false; }
      if (hugQ) items.forEach(function (n) { /* in a hugging frame, the child that sets the size keeps it; only smaller ones stretch */
        if (n.sz[qk] === "FILL" && rr(n)[QS] >= maxQ - 1) { if (n._own && n._own[qk]) n.sz[qk] = n._own[qk]; else delete n.sz[qk]; }
      });
    } else { f.sz[mode === "H" ? "v" : "h"] = "FIXED"; }
    if (wrap) { f.sz.h = f.sz.h === "HUG" ? "FIXED" : f.sz.h; items.forEach(function (n) { n.sz = n.sz || {}; n.sz.h = "FIXED"; if (n.sz.v === "FILL") n.sz.v = undefined; }); }
    /* put spacers in */
    items.forEach(function (n, k) {
      var s = spacers[k];
      if (s) kids.push(s.grow ? { t: "F", n: "spacer", sz: mode === "H" ? { h: "FILL", v: "FIXED" } : { h: "FIXED", v: "FILL" }, _r: { x: 0, y: 0, w: mode === "H" ? 1 : 1, h: 1 }, L: { m: "H", sp: 0, pad: [0, 0, 0, 0], pa: "MIN", ca: "MIN" }, kids: [] }
        : { t: "F", n: "space", sz: { h: "FIXED", v: "FIXED" }, _r: { x: 0, y: 0, w: mode === "H" ? s.size : 1, h: mode === "H" ? 1 : s.size }, L: { m: "H", sp: 0, pad: [0, 0, 0, 0], pa: "MIN", ca: "MIN" }, kids: [] });
      kids.push(n);
    });
    L.pad = L.pad.map(function (v) { return r2(Math.max(0, v)); }); L.sp = r2(L.sp);
    f.L = L;
    /* layer order: in-flow kids stay in flow order (auto layout reads it); an absolute kid goes beneath them
       when CSS paints it under an in-flow kid it overlaps, otherwise on top */
    var key = function (n) {
      var c = n._cs; if (!c || c.position === "static") return 1;
      var z = c.zIndex === "auto" ? 0 : parseInt(c.zIndex, 10) || 0; return z < 0 ? 0 : (z === 0 ? 2 : 3 + z / 1e4);
    };
    var hit = function (a, b) { var A = rr(a), B = rr(b); return A.x < B.x + B.w && B.x < A.x + A.w && A.y < B.y + B.h && B.y < A.y + A.h; };
    var under = [], over = [];
    var first = function (n, k) { /* same layer: DOM order decides; a ::before comes before its element's children */
      if (n._which === "::before") return true; if (n._which === "::after") return false;
      return !!(n._el && k._el && n._el.compareDocumentPosition(k._el) & 4);
    };
    f.kids.filter(function (n) { return n.abs; }).forEach(function (n) { (kids.some(function (k) { return hit(n, k) && (key(k) > key(n) || key(k) === key(n) && first(n, k)); }) ? under : over).push(n); });
    f.kids = under.concat(kids, over);
    return f;
  };

  /* sizes for leaves the layout pass did not size */
  function finish(n, parent) {
    var r = n._r || { x: 0, y: 0, w: 1, h: 1 };
    n.w = r2(Math.max(0.01, r.w)); n.h = r2(Math.max(0.01, r.h));
    if (parent) { n.x = r2(r.x - parent._r.x); n.y = r2(r.y - parent._r.y); }
    n.sz = n.sz || {};
    if (n.t === "T") {
      if (!n.sz.h) n.sz.h = n.trunc || n.lines > 1 || (n._block && n.al !== "LEFT") || (n._tw && r.w - n._tw > 2) ? "FIXED" : "HUG";
      if (n.sz.h === "HUG") n.auto = "WH"; else n.auto = n.trunc ? "NONE" : "H";
      if (!n.sz.v || n.sz.v === "FILL") n.sz.v = n.sz.v === "FILL" && n.lines < 2 ? "FILL" : "HUG";
      if (n.auto === "NONE") n.sz.v = "FIXED";
    } else if (n.t === "V") { n.sz.h = n.sz.h === "FILL" ? "FILL" : "FIXED"; n.sz.v = n.sz.v === "FILL" ? "FILL" : "FIXED"; }
    else {
      if (!n.L) n.L = { m: "H", sp: 0, pad: [0, 0, 0, 0], pa: "MIN", ca: "MIN" };
      n.sz.h = n.sz.h || "FIXED"; n.sz.v = n.sz.v || "FIXED";
      if (!n.kids || !n.kids.length) { if (n.sz.h === "HUG") n.sz.h = "FIXED"; if (n.sz.v === "HUG") n.sz.v = "FIXED"; }
      if (n._bgRel) n.kids = n._bgRel.map(function (b, i) { /* sized background layers, under the content */
        return { t: "F", n: "background " + (i + 1), kids: [], fills: [b.p], abs: 1, L: { m: "H", sp: 0, pad: [0, 0, 0, 0], pa: "MIN", ca: "MIN" }, sz: { h: "FIXED", v: "FIXED" }, _r: { x: r.x + b.x, y: r.y + b.y, w: b.w, h: b.h } };
      }).concat(n.kids || []);
      (n.kids || []).forEach(function (k) { finish(k, n); });
    }
    if (n.abs) { if (n.sz.h === "FILL") n.sz.h = "FIXED"; if (n.sz.v === "FILL") n.sz.v = "FIXED"; }
    return n;
  }
  function strip(k, v) { return k.charAt(0) === "_" ? undefined : v; }

  /* public: specimen → layout tree (JSON-ready) */
  function toTree(spec, name) {
    if (!still) { still = document.createElement("style"); still.textContent = ".ug-still, .ug-still *, .ug-still *::before, .ug-still *::after { animation: none !important; transition: none !important; }"; document.head.appendChild(still); }
    spec.classList.add("ug-still");
    try {
      var tr = new Tree(spec), kids = [];
      for (var c = spec.firstElementChild; c; c = c.nextElementSibling) { var n = tr.el(c); if (n) kids.push(n); }
      if (!kids.length) return null;
      var root;
      if (kids.length === 1 && kids[0].t === "F" && !kids[0].abs) root = kids[0];
      else { /* several top-level parts: a plain frame around them, laid out the way the specimen lays them out */
        var x0 = Math.min.apply(null, kids.map(function (k) { return k._r.x; })), y0 = Math.min.apply(null, kids.map(function (k) { return k._r.y; }));
        var x1 = Math.max.apply(null, kids.map(function (k) { return k._r.x + k._r.w; })), y1 = Math.max.apply(null, kids.map(function (k) { return k._r.y + k._r.h; }));
        root = { t: "F", n: name, kids: [], _r: { x: x0, y: y0, w: x1 - x0, h: y1 - y0 } };
        var scs = getComputedStyle(spec);
        tr.layout(root, scs, root._r, kids.filter(function (k) { return !k.abs; }), [0, 0, 0, 0]);
        root.kids = root.kids.concat(kids.filter(function (k) { return k.abs; }));
        root.sz = { h: "HUG", v: "HUG" }; if (root.L.wrap) root.sz.h = "FIXED";
      }
      root.n = name || root.n;
      if (root.sz) { if (root.sz.h === "FILL") root.sz.h = "FIXED"; if (root.sz.v === "FILL") root.sz.v = "FIXED"; }
      finish(root, null);
      return JSON.parse(JSON.stringify(root, strip));
    } finally { spec.classList.remove("ug-still"); }
  }
  /* the clipboard payload: the SVG (Figma's own paste) with the layout tree tucked inside, for the plugin */
  function toClipboard(spec, name) {
    var svg = toSVG(spec, name); if (!svg) return "";
    var tree = null; try { tree = toTree(spec, name); } catch (e) { tree = null; }
    if (!tree) return svg;
    var json = JSON.stringify({ v: 1, src: "ui-gallery", tree: tree }), b64 = btoa(unescape(encodeURIComponent(json)));
    return svg.replace(/^(<svg[^>]*>)/, '$1<metadata id="ug-layout">' + b64 + "</metadata>");
  }

  /* a component set: one tree per variant, read only by the plugin; the SVG shows the first variant for a plain paste */
  function toClipboardSet(spec, set) {
    var svg = toSVG(spec, set.name); if (!svg) return "";
    var json = JSON.stringify(Object.assign({ v: 2, src: "ui-gallery", kind: "set" }, set)), b64 = btoa(unescape(encodeURIComponent(json)));
    return svg.replace(/^(<svg[^>]*>)/, '$1<metadata id="ug-layout">' + b64 + "</metadata>");
  }

  window.UGFigma = { toSVG: toSVG, toTree: toTree, toClipboard: toClipboard, toClipboardSet: toClipboardSet };
})();
