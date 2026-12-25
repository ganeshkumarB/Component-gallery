/* Icons page. The grid is drawn by the page in the icon font; this adds search and the category filter, style,
   colour and size for the whole grid, arrow keys across the grid, and the picked icon's panel: every style of it,
   downloads (SVG, PNG, WebP at any size) and code (font, SVG, React, Vue, CSS). The SVG drawing of a style is
   fetched only when a panel needs it (data/<style>.json). Choices are kept in this browser. */
(function () {
  "use strict";
  var root = document.querySelector("[data-icn]");
  if (!root) return;
  function $(s, el) { return (el || document).querySelector(s); }
  function $$(s, el) { return [].slice.call((el || document).querySelectorAll(s)); }
  var STYLES = ["thin", "light", "regular", "bold", "fill", "duotone"];
  var NAMES = { thin: "Thin", light: "Light", regular: "Regular", bold: "Bold", fill: "Fill", duotone: "Duotone" };
  function cls(s) { return s === "regular" ? "ugi" : "ugi-" + s; }
  var src = root.dataset.src, grid = $("[data-icn-grid]"), items = $$("button[data-icn]", grid);
  var panel = $("[data-icn-panel]"), wide = window.matchMedia("(min-width: 1100px)");
  var say = function (t) { if (window.UGCopy) window.UGCopy.say(t); };

  /* ---- what this visitor chose last time */
  var KEY = "ug-icons", st = { style: "regular", color: "text", custom: "#7c5cff", size: 24, fmt: "svg", px: 256, lang: "font" };
  try { var kept = JSON.parse(localStorage.getItem(KEY) || "{}"); Object.keys(st).forEach(function (k) { if (kept[k] !== undefined) st[k] = kept[k]; }); } catch (e) {}
  if (STYLES.indexOf(st.style) < 0) st.style = "regular";
  function keep() { try { localStorage.setItem(KEY, JSON.stringify(st)); } catch (e) {} }

  /* ---- names, tags and categories for search; the drawings for the panel */
  var DATA = null, PATHS = {};
  var hay = items.map(function (b) { return b.dataset.icn.replace(/-/g, " ") + " " + b.dataset.icn; });
  fetch(src + "icons.json").then(function (r) { return r.json(); }).then(function (d) {
    DATA = { by: {}, cats: d.cats };
    d.i.forEach(function (x) { DATA.by[x[0]] = { u: x[1], c: x[2], t: x[3] }; });
    items.forEach(function (b, k) {
      var x = DATA.by[b.dataset.icn]; if (!x) return;
      hay[k] += " " + x.t.replace(/\|/g, " ") + " " + x.c.map(function (c) { return d.cats[c]; }).join(" ").toLowerCase();
    });
    filter(true);
    if (sel) fill(sel);
  }).catch(function () {});
  function drawing(style) {
    if (!PATHS[style]) PATHS[style] = fetch(src + style + ".json").then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); });
    return PATHS[style];
  }

  /* ---- style, colour and size of the whole grid */
  function setStyle(s, quiet) {
    st.style = s;
    items.forEach(function (b) { b.firstElementChild.className = cls(s) + " ugi-" + b.dataset.icn; });
    $$("[data-icn-style]").forEach(function (b) { b.setAttribute("aria-pressed", String(b.dataset.icnStyle === s)); });
    if (!quiet) { keep(); if (sel) fill(sel); }
  }
  function colourValue() {
    if (st.color === "custom") return st.custom;
    var b = $('[data-icn-color="' + st.color + '"]');
    return b ? b.dataset.value : "";
  }
  function setColour(k, quiet) {
    st.color = k;
    var v = colourValue();
    if (v) root.style.setProperty("--ic", v); else root.style.removeProperty("--ic");
    $$("[data-icn-color]").forEach(function (b) { b.setAttribute("aria-pressed", String(b.dataset.icnColor === k)); });
    var pick = $("[data-icn-pick]"); pick.value = st.custom; pick.parentNode.classList.toggle("is-on", k === "custom");
    if (!quiet) { keep(); if (sel) code(); }
  }
  /* a colour as the file needs it: a value for PNG and WebP, currentColor for SVG and code when it follows the text */
  function resolved() {
    var probe = document.createElement("span"); probe.style.color = colourValue() || "var(--fg)"; root.appendChild(probe);
    var c = getComputedStyle(probe).color; probe.remove();
    var m = c.match(/\d+(\.\d+)?/g);
    return m ? "#" + m.slice(0, 3).map(function (x) { return ("0" + Math.round(+x).toString(16)).slice(-2); }).join("") : "#000000";
  }
  function fileColour() { return st.color === "text" ? "currentColor" : resolved(); }
  function setSize(n, quiet) {
    st.size = n; grid.style.setProperty("--isz", n + "px");
    $$("[data-icn-size]").forEach(function (b) { b.setAttribute("aria-pressed", String(+b.dataset.icnSize === n)); });
    if (!quiet) keep();
  }
  root.addEventListener("click", function (e) {
    var b;
    if ((b = e.target.closest("[data-icn-style]"))) setStyle(b.dataset.icnStyle);
    else if ((b = e.target.closest("[data-icn-color]"))) setColour(b.dataset.icnColor);
    else if ((b = e.target.closest("[data-icn-size]"))) setSize(+b.dataset.icnSize);
  });
  $("[data-icn-pick]").addEventListener("input", function (e) { st.custom = e.target.value; setColour("custom"); });

  /* ---- search and categories */
  var q = $("[data-icn-q]"), cat = "", liveT = 0, live = $("[data-icn-live]");
  function visible() { return items.filter(function (b) { return !b.parentNode.hidden; }); }
  function filter(quiet) {
    var words = q.value.toLowerCase().trim().split(/\s+/).filter(Boolean), n = 0;
    items.forEach(function (b, k) {
      var x = DATA && DATA.by[b.dataset.icn];
      var ok = (!cat || (x && x.c.indexOf(+cat) > -1)) && words.every(function (w) { return hay[k].indexOf(w) > -1; });
      b.parentNode.hidden = !ok; if (ok) n++;
    });
    var text = n.toLocaleString("en") + (n === 1 ? " icon" : " icons");
    $("[data-icn-count]").textContent = text;
    $("[data-icn-empty]").hidden = n > 0;
    $("[data-icn-q-echo]").textContent = "“" + q.value.trim() + "”";
    if (cur && cur.parentNode.hidden) { var v = visible()[0]; if (v) rove(v); }
    clearTimeout(liveT);
    if (!quiet) liveT = setTimeout(function () { live.textContent = text; }, 500);
  }
  q.addEventListener("input", function () { filter(); });
  q.addEventListener("keydown", function (e) {
    if (e.key === "ArrowDown") { var v = visible()[0]; if (v) { e.preventDefault(); rove(v); v.focus(); } }
  });
  $("[data-icn-clear]").addEventListener("click", function () { q.value = ""; filter(); q.focus(); });
  $$("[data-icn-cat]").forEach(function (c) {
    c.addEventListener("click", function () {
      cat = c.dataset.icnCat;
      $$("[data-icn-cat]").forEach(function (x) { x.setAttribute("aria-pressed", String(x === c)); });
      filter();
    });
  });

  /* ---- the grid takes one Tab stop; arrows, Home and End move inside it */
  var cur = items[0];
  function rove(b) { if (cur) cur.tabIndex = -1; cur = b; b.tabIndex = 0; }
  grid.addEventListener("keydown", function (e) {
    var b = e.target.closest("button[data-icn]"); if (!b) return;
    var v = visible(), i = v.indexOf(b); if (i < 0) return;
    /* cells skip layout off screen (content-visibility), so read the first row from the screen, not offsetTop */
    var top = v[0].getBoundingClientRect().top, cols = 0;
    while (cols < v.length && Math.abs(v[cols].getBoundingClientRect().top - top) < 2) cols++;
    var to = { ArrowRight: i + 1, ArrowLeft: i - 1, ArrowDown: i + cols, ArrowUp: i - cols, Home: 0, End: v.length - 1 }[e.key];
    if (to === undefined) return;
    e.preventDefault();
    if (e.key === "ArrowUp" && to < 0) { q.focus(); return; }
    to = Math.max(0, Math.min(v.length - 1, to));
    rove(v[to]); v[to].focus();
    if (panel.open && wide.matches) open(v[to].dataset.icn);  /* beside the grid, the panel follows the arrows */
  });

  /* ---- the panel */
  var sel = "", busy = false;
  function pascal(n) { return n.split("-").map(function (w) { return w.charAt(0).toUpperCase() + w.slice(1); }).join(""); }
  function file(n) { return n + (st.style === "regular" ? "" : "-" + st.style); }
  function svgOf(p, colour, size) {
    var dim = size ? ' width="' + size + '" height="' + size + '"' : "";
    var body = st.style === "duotone"
      ? p[0].map(function (d) { return '<path d="' + d + '" opacity="0.2"/>'; }).join("") + p[1].map(function (d) { return '<path d="' + d + '"/>'; }).join("")
      : p.map(function (d) { return '<path d="' + d + '"/>'; }).join("");
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256"' + dim + ' fill="' + colour + '">' + body + "</svg>";
  }
  function pathsJsx(p, attr) {
    var one = function (d, o) { return "      <path " + attr + '="' + d + '"' + (o ? ' opacity="0.2"' : "") + " />"; };
    return (st.style === "duotone" ? p[0].map(function (d) { return one(d, 1); }).concat(p[1].map(function (d) { return one(d); })) : p.map(function (d) { return one(d); })).join("\n");
  }
  function codeFor(lang, n, p) {
    var c = fileColour(), name = pascal(n) + (st.style === "regular" ? "" : NAMES[st.style]) + "Icon";
    if (lang === "font") {
      return '<link rel="stylesheet" href="ug-icons.css">\n\n<i class="' + cls(st.style) + " ugi-" + n + '"' + (c === "currentColor" ? "" : ' style="color: ' + c + '"') + ' aria-hidden="true"></i>';
    }
    if (!p) return null;
    if (lang === "svg") return svgOf(p, c, 24).replace("<svg ", '<svg aria-hidden="true" ');
    if (lang === "react") {
      return "export function " + name + '({ size = 24, color = "' + c + '", ...props }) {\n  return (\n    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" width={size} height={size} fill={color} aria-hidden="true" {...props}>\n'
        + pathsJsx(p, "d") + "\n    </svg>\n  );\n}";
    }
    if (lang === "vue") {
      return '<script setup>\ndefineProps({ size: { type: [Number, String], default: 24 }, color: { type: String, default: "' + c + '" } });\n</script>\n\n<template>\n  <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" :width="size" :height="size" :fill="color" aria-hidden="true">\n'
        + pathsJsx(p, "d").replace(/^ {6}/gm, "    ") + "\n  </svg>\n</template>";
    }
    var uri = svgOf(p, "#000").replace(/"/g, "'").replace(/</g, "%3C").replace(/>/g, "%3E").replace(/#/g, "%23");
    return ".icon-" + n + " {\n  display: inline-block;\n  width: 24px;\n  height: 24px;\n  background: " + (c === "currentColor" ? "currentColor" : c) + ';\n  -webkit-mask: url("data:image/svg+xml,' + uri + '") center / contain no-repeat;\n  mask: url("data:image/svg+xml,' + uri + '") center / contain no-repeat;\n}';
  }
  function code() {
    var box = $("[data-icn-code]"), n = sel, lang = st.lang, style = st.style;
    var now = codeFor(lang, n, null);
    if (now !== null) { box.textContent = now; return; }
    box.textContent = "Loading the drawing…";
    drawing(style).then(function (all) {
      if (sel === n && st.lang === lang && st.style === style) box.textContent = codeFor(lang, n, all[n]);
    }, function () {
      if (sel === n) box.textContent = "Couldn’t load the drawing. Check the connection and pick the icon again.";
    });
  }
  function fill(n) {
    $("[data-icn-name]").textContent = n;
    $("[data-icn-big]").className = cls(st.style) + " ugi-" + n;
    $$("[data-icn-styles] button").forEach(function (b) { b.firstElementChild.className = cls(b.dataset.icnStyle) + " ugi-" + n; });
    var x = DATA && DATA.by[n];
    $("[data-icn-tags]").textContent = x ? x.c.map(function (c) { return DATA.cats[c]; }).concat(x.t ? x.t.split("|") : []).join(" · ") : "";
    code();
  }
  function open(n, how) {
    var b = $('button[data-icn="' + n + '"]', grid); if (!b) return;
    if (sel) { var was = $('button[data-icn="' + sel + '"]', grid); if (was) was.removeAttribute("aria-current"); }
    sel = n; b.setAttribute("aria-current", "true"); rove(b);
    fill(n);
    if (!panel.open) { busy = true; if (wide.matches) panel.show(); else panel.showModal(); busy = false; }
    if (how !== "keep" && wide.matches) b.focus({ preventScroll: true });
    history.replaceState(null, "", "#" + n);
  }
  function close() {
    if (panel.open) panel.close();
  }
  panel.addEventListener("close", function () {
    if (busy) return;
    var b = sel && $('button[data-icn="' + sel + '"]', grid);
    if (b) { b.removeAttribute("aria-current"); b.focus({ preventScroll: true }); }
    sel = "";
    history.replaceState(null, "", location.pathname + location.search);
  });
  $("[data-icn-close]").addEventListener("click", close);
  /* Esc closes the panel beside the grid too (a modal sheet closes on its own) */
  document.addEventListener("keydown", function (e) {
    if (e.key !== "Escape" || !panel.open || e.defaultPrevented || panel.matches(":modal")) return;
    if (e.target.matches("input, select, textarea")) return;
    e.preventDefault(); close();
  });
  wide.addEventListener("change", function () {
    if (!panel.open) return;
    busy = true; panel.close(); if (wide.matches) panel.show(); else panel.showModal(); busy = false;
  });
  grid.addEventListener("click", function (e) {
    var b = e.target.closest("button[data-icn]"); if (!b) return;
    if (sel === b.dataset.icn && panel.open) { close(); return; }
    open(b.dataset.icn, "keep");
  });

  /* ---- code tabs */
  var tabs = $$("[data-icn-lang]");
  function setLang(k, focus) {
    st.lang = k; keep();
    tabs.forEach(function (t) { var on = t.dataset.icnLang === k; t.setAttribute("aria-selected", String(on)); t.tabIndex = on ? 0 : -1; if (on && focus) t.focus(); });
    $("#icn-code").setAttribute("aria-labelledby", "icn-tab-" + k);
    if (sel) code();
  }
  tabs.forEach(function (t, i) {
    t.addEventListener("click", function () { setLang(t.dataset.icnLang); });
    t.addEventListener("keydown", function (e) {
      var to = { ArrowRight: i + 1, ArrowLeft: i - 1, Home: 0, End: tabs.length - 1 }[e.key];
      if (to === undefined) return;
      e.preventDefault(); setLang(tabs[(to + tabs.length) % tabs.length].dataset.icnLang, true);
    });
  });
  $("[data-icn-copy]").addEventListener("click", function (e) {
    var btn = e.currentTarget, text = $("[data-icn-code]").textContent;
    if (!window.UGCopy || /^(Loading|Couldn)/.test(text)) return;
    window.UGCopy.copy(text, function () { window.UGCopy.flash(btn); say("Copied " + $('[data-icn-lang="' + st.lang + '"]').textContent + " for " + sel); });
  });

  /* ---- downloads: SVG as drawn, PNG and WebP drawn on a canvas at the size picked */
  function setFmt(f, quiet) {
    st.fmt = f;
    $$("[data-icn-fmt]").forEach(function (b) { b.setAttribute("aria-pressed", String(b.dataset.icnFmt === f)); });
    $("[data-icn-px-wrap]").hidden = f === "svg";
    if (!quiet) keep();
  }
  $$("[data-icn-fmt]").forEach(function (b) { b.addEventListener("click", function () { setFmt(b.dataset.icnFmt); }); });
  var px = $("[data-icn-px]");
  px.addEventListener("change", function () { st.px = +px.value; keep(); });
  function save(blob, name) {
    var a = document.createElement("a"), url = URL.createObjectURL(blob);
    a.href = url; a.download = name; document.body.appendChild(a); a.click(); a.remove();
    setTimeout(function () { URL.revokeObjectURL(url); }, 4000);
  }
  $("[data-icn-download]").addEventListener("click", function (e) {
    var btn = e.currentTarget, n = sel, fmt = st.fmt, size = st.px;
    if (!n) return;
    btn.disabled = true;
    var fail = function () { btn.disabled = false; say("Couldn’t make the file. Try again."); };
    drawing(st.style).then(function (all) {
      var p = all[n];
      if (fmt === "svg") { save(new Blob([svgOf(p, fileColour()) + "\n"], { type: "image/svg+xml" }), file(n) + ".svg"); btn.disabled = false; say("Downloaded " + file(n) + ".svg"); return; }
      var img = new Image(), url = URL.createObjectURL(new Blob([svgOf(p, resolved(), size)], { type: "image/svg+xml" }));
      img.onload = function () {
        var c = document.createElement("canvas"); c.width = c.height = size;
        c.getContext("2d").drawImage(img, 0, 0, size, size); URL.revokeObjectURL(url);
        c.toBlob(function (blob) {
          if (!blob) { fail(); return; }
          var name = file(n) + "-" + size + "." + fmt; save(blob, name); btn.disabled = false; say("Downloaded " + name);
        }, "image/" + fmt);
      };
      img.onerror = function () { URL.revokeObjectURL(url); fail(); };
      img.src = url;
    }, fail);
  });

  /* ---- start: last choices, then the icon the address names */
  setStyle(st.style, true); setColour(st.color, true); setSize(st.size, true); setFmt(st.fmt, true); px.value = String(st.px); setLang(st.lang);
  /* the column's list of categories is the row of chips on narrow screens: one choice, shown in both */
  var side = Array.prototype.slice.call(document.querySelectorAll("[data-side-cat]"));
  function mark() { side.forEach(function (x) { if (x.dataset.sideCat === cat) x.setAttribute("aria-current", "page"); else x.removeAttribute("aria-current"); }); }
  function pick(c) { var b = $('[data-icn-cat="' + c + '"]'); if (b) b.click(); }
  $$("[data-icn-cat]").forEach(function (c) { c.addEventListener("click", mark); });
  side.forEach(function (a) { a.addEventListener("click", function (e) { if (e.metaKey || e.ctrlKey) return; e.preventDefault(); pick(a.dataset.sideCat); history.replaceState(null, "", a.dataset.sideCat ? a.getAttribute("href") : location.pathname + location.search); scrollTo({ top: 0, behavior: "instant" }); }); });
  var asked = side.filter(function (a) { return location.hash && a.getAttribute("href") === location.hash; })[0];
  if (asked) pick(asked.dataset.sideCat);

  var start = decodeURIComponent(location.hash.slice(1));
  if (start && $('button[data-icn="' + start + '"]', grid)) {
    open(start, "keep");
    $('button[data-icn="' + start + '"]', grid).scrollIntoView({ block: "center" });
  }
  window.addEventListener("hashchange", function () {
    var n = decodeURIComponent(location.hash.slice(1));
    if (n && n !== sel && $('button[data-icn="' + n + '"]', grid)) { open(n, "keep"); $('button[data-icn="' + n + '"]', grid).scrollIntoView({ block: "center" }); }
  });
})();
