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
      var W = rect.width, H = rect.height, len = function (v, ref) { return /%$/.test(v) ? px(v) / 100 * ref : px(v); }, m2;
      if ((m2 = cp.match(/^polygon\((.*)\)$/))) {
        var pts = splitTop(m2[1].replace(/^(nonzero|evenodd)\s*,/, "")).map(function (pt) { var v = pt.trim().split(/\s+/); return r2(x + len(v[0], W)) + "," + r2(y + len(v[1], H)); });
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

  window.UGFigma = { toSVG: toSVG };
})();
