/* UI Gallery · Describe it. What someone types, or a screenshot, goes to the gallery's server (ai/), which answers with
   the names of styles and values for their fields. This page draws them with the same render-<component>.js files the
   component pages use, so what comes out is always the gallery's own markup and CSS.

   Without a server, or when it can't answer, the words are matched against the catalogue here instead. */
(function () {
  "use strict";
  var root = document.querySelector("[data-ds]"); if (!root) return;
  var $ = function (s, r) { return (r || root).querySelector(s); }, $$ = function (s, r) { return Array.prototype.slice.call((r || root).querySelectorAll(s)); };
  var VER = root.getAttribute("data-v"), server = root.getAttribute("data-server");
  if (/^(localhost|127\.0\.0\.1)$/.test(location.hostname) && /[?&]ai=local\b/.test(location.search)) server = "http://localhost:8830/";  /* ai/dev.mjs */
  var form = $("[data-ds-form]"), ask = $("[data-ds-ask]"), file = $("[data-ds-file]"), go = $("[data-ds-go]"), goText = $("[data-ds-go-text]"), says = $("[data-ds-say]"), note = $("[data-ds-note]");
  var out = $("[data-ds-out]"), frame = $("[data-ds-frame]"), near = $("[data-ds-near]"), grid = $("[data-ds-grid]"), shot = $("[data-ds-shot]");
  var picture = null, busy = null, made = null, frames = [], turn = 0;
  var track = function () { if (window.UGTrack) window.UGTrack.apply(null, arguments); };
  function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
  function fresh(path) { return path + (path.indexOf("?") < 0 ? "?" : "&") + "v=" + VER; }
  var got = {};
  function json(path) { return got[path] || (got[path] = fetch(fresh(path)).then(function (r) { if (!r.ok) throw new Error(path); return r.json(); }).catch(function (e) { delete got[path]; throw e; })); }
  function text(path) { return fetch(fresh(path)).then(function (r) { if (!r.ok) throw new Error(path); return r.text(); }); }
  function esc(s) { return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;"); }

  /* ---------- matching by words: no server needed ---------- */
  var SKIP = /^(a|an|the|and|or|with|for|of|in|on|to|that|this|is|are|one|two|three|four|five|six|my|me|i|we|our|want|need|show|shows|showing|make|like|some|it|its|at|by|from|as|be|can|please|component|ui|design|style|page|section|website|app|web)$/;
  function stem(w) { return w.replace(/(ies)$/, "y").replace(/([^s])s$/, "$1"); }
  function split(s) { return s.toLowerCase().split(/[^a-z0-9]+/).filter(Boolean).map(stem); }
  function byWords(q, cat) {
    var all = split(q), ws = all.filter(function (w) { return !SKIP.test(w); }), rows = [];
    /* a word few components share says more than one many do: "sidebar" over "menu" */
    var rare = {}; ws.forEach(function (w) { rare[w] = 1 / Math.sqrt(cat.filter(function (c) { return split(c.n + " " + (c.w || "")).indexOf(w) > -1; }).length || 1); });
    cat.forEach(function (c) {
      var name = split(c.n), other = split(c.w || ""), blurb = split(c.b), base = 0, hits = 0;
      ws.forEach(function (w) { var v = name.indexOf(w) > -1 ? 6 : other.indexOf(w) > -1 ? 5 : blurb.indexOf(w) > -1 ? 1.5 : 0; hits += v; base += v * (v > 2 ? .5 + rare[w] : 1); });
      if (hits < 3) return;
      var best = c.l.map(function (l, i) {
        var t = split(l.n + " " + l.t), s = base - i * .001 + (l.o ? .2 : 0);
        ws.forEach(function (w) { if (t.indexOf(w) > -1) s += 2; });
        return { s: c.s, i: l.i, n: s };
      }).sort(function (a, b) { return b.n - a.n; });
      rows = rows.concat(best.slice(0, 3).map(function (x, k) { x.n -= k * 2.5; return x; }));
    });
    return rows.sort(function (a, b) { return b.n - a.n; }).slice(0, 6);
  }
  var modeIn = function (q) { return /\bdark\b/i.test(q) ? "dark" : /\blight (mode|theme)\b/i.test(q) ? "light" : ""; };

  /* ---------- drawing what was chosen ---------- */
  function load(src) { return got[src] || (got[src] = new Promise(function (ok, no) { var s = document.createElement("script"); s.src = fresh(src); s.onload = ok; s.onerror = function () { delete got[src]; no(new Error(src)); }; document.head.appendChild(s); })); }
  function reword(html, words) {
    var t = document.createElement("template"); t.innerHTML = html;
    var w = document.createTreeWalker(t.content, NodeFilter.SHOW_TEXT);
    for (var n = w.nextNode(); n; n = w.nextNode()) {
      var k = n.nodeValue.replace(/\s+/g, " ").trim();
      if (Object.prototype.hasOwnProperty.call(words, k)) n.nodeValue = n.nodeValue.replace(/\S[\s\S]*\S|\S/, function () { return words[k]; });
    }
    return t.innerHTML;
  }
  /* nothing that runs or leads away can come from a value; the server and the renderers see to it, and this makes sure */
  function clean(html) {
    var t = document.createElement("template"); t.innerHTML = html;
    return !t.content.querySelector("script, iframe, object, embed, base, meta, link") && !Array.prototype.some.call(t.content.querySelectorAll("*"), function (e) {
      return Array.prototype.some.call(e.attributes, function (a) { return /^on/i.test(a.name) || /^\s*(javascript|vbscript|data:text)/i.test(a.value); });
    });
  }
  function piece(p, n) {
    return json("../" + p.s + "/styles.json").then(function (all) {
      var st = all.styles[p.i]; if (!st) throw new Error("no style " + p.s + "/" + p.i);
      var res = { s: p.s, i: p.i, comp: all.name, name: st.name, css: st.css, html: st.html, script: all.script, look: !!st.look, plain: false };
      if (!st.look) {
        if (p.words) { var h = reword(st.html, p.words); if (clean(h)) res.html = h; else res.plain = true; }
        res.demo = res.html === st.html ? st.demo || st.html : res.html;
        return res;
      }
      return Promise.all([json("data/" + p.s + ".json"), load("../assets/js/render-" + p.s + ".js")]).then(function (x) {
        var d = x[0], R = window.UGRender[p.s](d.model), parts = p.parts || d.parts.filter(function (q) { return q.on; }).map(function (q) { return q.id; });
        var look = d.model.looks.filter(function (l) { return l.id === p.i; })[0] || { id: p.i }, uid = "made" + (n + 1) + "-" + p.s;
        try { var h = R.render(look, Object.assign(R.compose(null, null, parts, {}), p.m || {}), uid); if (/\b(undefined|NaN|\[object)/.test(h) || !clean(h)) throw 0; res.html = h; }
        catch (e) { res.plain = true; }
        res.demo = res.html;
        return res;
      });
    });
  }
  var LAYOUT = "/* Page layout: this part and the page's colours are all that isn't a gallery style. */\n*, *::before, *::after { box-sizing: border-box; }\nbody { margin: 0; background: var(--bg, #ffffff); color: var(--fg, #111318); font: 14px/1.5 ui-sans-serif, system-ui, -apple-system, \"Segoe UI\", sans-serif; }\n.made { display: grid; grid-template-columns: minmax(0, 1fr); gap: 32px; max-width: 1120px; margin: 0 auto; padding: 48px 24px; }\n.made > * { display: grid; grid-template-columns: minmax(0, 1fr); justify-items: center; }\n.made > * > * { max-width: 100%; }\n";
  function page(m, preview) {
    var css = [m.tokens.trim(), m.theme], seen = {}, js = [];
    m.pieces.forEach(function (p) { var k = p.s + "/" + p.i; if (!seen[k]) { seen[k] = 1; css.push("/* " + p.comp + " · " + p.name + " */\n" + p.css.trim()); } if (p.script && js.indexOf(p.script) < 0) js.push(p.script); });
    css.push(LAYOUT);
    var policy = preview ? '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'; script-src \'unsafe-inline\'; img-src data: ' + location.origin + "; media-src " + location.origin + '">\n<base href="' + location.href.split(/[?#]/)[0] + '">\n' : "";
    var tell = preview ? "<script>(function(){var h=0;function t(){var n=Math.ceil(document.querySelector('.made').getBoundingClientRect().height);if(n!==h){h=n;parent.postMessage({ug:'made',h:n},'*')}}new ResizeObserver(t).observe(document.querySelector('.made'));t();addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a');if(a)e.preventDefault()});addEventListener('submit',function(e){e.preventDefault()},true)})();</" + "script>\n" : "";
    return "<!DOCTYPE html>\n<html lang=\"en\"" + (m.mode ? ' data-theme="' + m.mode + '"' : "") + ">\n<head>\n<meta charset=\"utf-8\">\n<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n<title>" + esc(m.pieces.map(function (p) { return p.comp; }).join(", ")) + " · UI Gallery</title>\n" + policy +
      "<style>\n" + css.filter(Boolean).join("\n\n") + "</style>\n</head>\n<body>\n<main class=\"made\">\n" +
      m.pieces.map(function (p) { return "<div>\n" + (preview ? p.demo.replace(/<dialog\b(?![^>]*\sopen\b)/g, "<dialog open").replace(/ autofocus(?=[\s>])/g, "") : p.html) + "\n</div>"; }).join("\n") + "\n</main>\n" +
      js.map(function (f) { return "<script>\n" + m.scripts[f] + "\n</" + "script>\n"; }).join("") + tell + "</body>\n</html>\n";
  }
  function themeCss() { try { return localStorage.getItem("ug-page") || ""; } catch (e) { return ""; } }
  function draw(ans, my) {
    return Promise.all([Promise.all(ans.pieces.map(piece)), text("../tokens/tokens.css")]).then(function (x) {
      var names = x[0].map(function (p) { return p.script; }).filter(function (f, i, a) { return f && a.indexOf(f) === i; });
      return Promise.all(names.map(function (f) { return text("../assets/js/patterns/" + f); })).then(function (js) {
        if (my !== turn) return;
        var scripts = {}; names.forEach(function (f, i) { scripts[f] = js[i]; });
        made = { pieces: x[0], tokens: x[1], scripts: scripts, theme: themeCss(), mode: ans.mode };
        var used = $("[data-ds-used]"); used.textContent = "";
        made.pieces.forEach(function (p) { var a = el("a", "", p.comp + " · " + p.name); a.href = "../" + p.s + "/#" + (p.look ? "look-" : "style-") + p.i; used.appendChild(a); });
        show();
        out.hidden = false;
        return made.pieces.some(function (p) { return p.plain; });
      });
    });
  }
  function show() {
    var on = made.mode || (document.documentElement.dataset.theme === "dark" ? "dark" : "light");
    $$("[data-ds-mode]").forEach(function (b) { b.setAttribute("aria-pressed", String(b.getAttribute("data-ds-mode") === on)); });
    frame.srcdoc = page(Object.assign({}, made, { mode: on }), true);
    frame.title = "Preview: " + made.pieces.map(function (p) { return p.comp; }).join(", ");
  }
  window.addEventListener("message", function (e) {
    var d = e.data || {};
    if (d.ug === "made" && e.source === frame.contentWindow) frame.style.height = Math.min(1600, Math.max(200, +d.h || 0)) + "px";
    if (d.ug === "embed-height") frames.forEach(function (f) { if (e.source === f.contentWindow) fit(f); });
  });
  /* the previews of the closest styles wear the theme too: same address, so the page's CSS can be handed in */
  function dress(f) { try { var d = f.contentDocument, s = d.getElementById("ug-page") || d.head.appendChild(Object.assign(d.createElement("style"), { id: "ug-page" })); s.textContent = themeCss(); } catch (e) {} }

  /* each closest style is laid out at a desktop width, then made small enough to be seen whole */
  var WIDE = 860;
  function fit(f) {
    try {
      var box = f.parentNode, d = f.contentDocument, main = d.querySelector("[data-ue]"), W = box.clientWidth, H = box.clientHeight;
      if (!main || !W || main.querySelector(".ue__msg")) return;
      var wide = WIDE; f.style.width = wide + "px"; f.style.height = "1200px";
      var need = Math.max(d.documentElement.scrollWidth, main.scrollWidth + 48);
      main.querySelectorAll("*").forEach(function (e) { if (e.scrollWidth > e.clientWidth + 1 && e.clientWidth > 300 && /auto|scroll/.test(d.defaultView.getComputedStyle(e).overflowX)) need = Math.max(need, WIDE + e.scrollWidth - e.clientWidth); });
      if (need > WIDE) { wide = Math.min(1280, need); f.style.width = wide + "px"; }
      var l = 1e5, t = 1e5, r = 0, b = 0;
      main.querySelectorAll("*").forEach(function (e) {
        var q = e.getBoundingClientRect(); if (q.width < 2 || q.height < 2 || (e.checkVisibility && !e.checkVisibility({ opacityProperty: true, visibilityProperty: true }))) return;
        l = Math.min(l, q.left); t = Math.min(t, q.top); r = Math.max(r, q.right); b = Math.max(b, q.bottom);
      });
      if (r <= l || b <= t) return;
      l = Math.max(0, l); t = Math.max(0, t); r = Math.min(wide, r); b = Math.min(1200, b);
      var k = Math.min(1, (W - 32) / (r - l), (H - 32) / (b - t));
      f.style.transform = "translate(" + ((W - (r - l) * k) / 2 - l * k) + "px," + ((H - (b - t) * k) / 2 - t * k) + "px) scale(" + k + ")";
      box.style.background = d.defaultView.getComputedStyle(d.body).backgroundColor;
      f.style.opacity = 1;
    } catch (e) { f.style.opacity = 1; }
  }
  var fitT; window.addEventListener("resize", function () { clearTimeout(fitT); fitT = setTimeout(function () { frames.forEach(fit); }, 120); });

  function matches(list, cat, title, mode) {
    grid.textContent = ""; frames = [];
    list.forEach(function (m) {
      var c = cat.filter(function (x) { return x.s === m.s; })[0], l = c && c.l.filter(function (x) { return x.i === m.i; })[0]; if (!l) return;
      var li = el("li", "ds__m"), box = el("div", "ds__mbox"), f = el("iframe"), a = el("a", "ds__mname", l.n), t = mode || (document.documentElement.dataset.theme === "dark" ? "dark" : "light");
      f.src = "../embed/?c=" + m.s + "&s=" + encodeURIComponent(m.i) + "&bare=1&theme=" + t; f.loading = "lazy"; f.tabIndex = -1; f.setAttribute("aria-hidden", "true"); f.title = l.n;
      f.addEventListener("load", function () { dress(f); fit(f); });
      a.href = "../" + m.s + "/#" + (l.o ? "look-" : "style-") + m.i;
      box.appendChild(f); li.appendChild(box); li.appendChild(a); li.appendChild(el("span", "ds__mcomp", c.n + (m.seen ? " · " + m.seen : "")));
      frames.push(f); grid.appendChild(li);
    });
    near.hidden = !grid.children.length;
    $("[data-ds-near-title]").textContent = title;
  }

  /* ---------- asking ---------- */
  var WHY = {
    minute: function (d) { return "That's a few in a row. Try again in " + (d.wait || 60) + " seconds."; },
    day: function () { return "You've used today's AI requests. They come back tomorrow."; },
    budget: function () { return "The AI has reached its limit for now."; },
    off: function () { return "The AI is switched off right now."; },
    size: function () { return "That picture is too large. Try a smaller one."; }
  };
  var DOWN = "The AI couldn't be reached.";
  function call(body, signal) {
    return fetch(server, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body), signal: signal, credentials: "omit", referrerPolicy: "origin" })
      .then(function (r) { return r.json().then(function (d) { if (!r.ok) { var e = new Error("refused"); e.why = WHY[d.error] ? WHY[d.error](d) : DOWN; throw e; } return d; }); });
  }
  function tell(say, more) { says.textContent = say; note.textContent = more || ""; note.hidden = !more; }
  function working(on) {
    root.toggleAttribute("data-busy", on);
    goText.textContent = on ? "Stop" : picture ? "Find matches" : server ? "Build it" : "Find it";
  }
  function clear() { out.hidden = true; near.hidden = true; made = null; }
  function local(q, cat, why) {
    var list = byWords(q, cat);
    tell(list.length ? "Found " + list.length + " by the words you used" : "Nothing in the gallery matches those words.", (why ? why + " " : "") + (list.length ? "Matched without AI, so the words and options are each style's own." : "Try naming the part you need: a table, a date picker, a price list."));
    matches(list, cat, "Closest styles", modeIn(q));
    if (!list.length) track("search-none", q);
  }
  function run() {
    if (busy) { busy.abort(); return; }
    var q = ask.value.replace(/\s+/g, " ").trim(), pic = picture, my = ++turn;
    if (!pic && q.length < 3) { ask.setAttribute("aria-invalid", "true"); tell("Say what you need first, in a few words."); ask.focus(); return; }
    ask.removeAttribute("aria-invalid"); clear();
    var stop = busy = new AbortController(), late = setTimeout(function () { stop.late = true; stop.abort(); }, 90000);
    working(true); tell(!server ? "Looking…" : pic ? "Looking at your screenshot…" : "Choosing and filling in the styles…");
    track("describe", pic ? "screenshot" : "words");
    json("catalog.json").then(function (cat) {
      if (!server) { local(q, cat); return; }
      return call(pic ? { image: pic.data, type: pic.type } : { ask: q }, stop.signal).then(function (d) {
        if (my !== turn) return;
        if (!d.pieces.length) {
          tell(d.say || (d.matches.length ? "These come closest." : "Nothing in the gallery comes close."), "");
          matches(d.matches, cat, "Closest styles", d.mode);
          track("describe", d.matches.length ? "closest" : "nothing");
          return;
        }
        return draw(d, my).then(function (plain) {
          if (my !== turn) return;
          tell(d.say || "Here it is.", d.leftOut || (plain ? "Its words couldn't be changed, so they are the style's own." : ""));
          matches(d.matches, cat, "Also close", d.mode);
          track("describe", "built");
        });
      }, function (e) {
        if (my !== turn) return;
        if (stop.signal.aborted && !stop.late) { tell("Stopped."); return; }
        if (pic) { tell(e.why || DOWN, "A screenshot can only be matched with the AI. Describing it in words still works."); return; }
        local(q, cat, e.why || DOWN);
      });
    }).catch(function () { if (my === turn) { clear(); tell("Couldn't load the gallery's styles. Check your connection and try again."); } })
      .then(function () { clearTimeout(late); if (busy === stop) busy = null; working(false); });
  }
  form.addEventListener("submit", function (e) { e.preventDefault(); run(); });
  ask.addEventListener("keydown", function (e) { if (e.key === "Enter" && !e.shiftKey && !e.isComposing) { e.preventDefault(); if (!busy) run(); } });
  ask.addEventListener("input", function () { ask.removeAttribute("aria-invalid"); });
  $$("[data-ds-try]").forEach(function (b) { b.addEventListener("click", function () { drop(); ask.value = b.textContent; if (!busy) run(); }); });

  /* ---------- a screenshot: made smaller here, so little is sent ---------- */
  function drop() { picture = null; if (shot) shot.hidden = true; if (file) file.value = ""; ask.hidden = false; working(!!busy); }
  function take(f) {
    if (!f || !server) return;
    if (!/^image\/(png|jpeg|webp)$/.test(f.type)) { tell("That isn't a PNG, JPEG or WebP picture."); return; }
    createImageBitmap(f).then(function (b) {
      var k = Math.min(1, 1280 / Math.max(b.width, b.height)), c = el("canvas"); c.width = Math.max(1, Math.round(b.width * k)); c.height = Math.max(1, Math.round(b.height * k));
      var x = c.getContext("2d"); x.fillStyle = "#fff"; x.fillRect(0, 0, c.width, c.height); x.drawImage(b, 0, 0, c.width, c.height); b.close();
      var u = c.toDataURL("image/jpeg", .85); if (u.length > 880000) u = c.toDataURL("image/jpeg", .6);
      picture = { type: "image/jpeg", data: u.split(",")[1] };
      $("[data-ds-thumb]").src = u; $("[data-ds-shot-name]").textContent = f.name || "Pasted picture";
      shot.hidden = false; ask.hidden = true; working(!!busy); tell("Screenshot ready."); go.focus();
    }).catch(function () { tell("That picture couldn't be opened."); });
  }
  if (server && file) {
    $("[data-ds-pic]").hidden = false; $("[data-ds-private]").hidden = false;
    file.addEventListener("change", function () { take(file.files[0]); });
    $("[data-ds-unshot]").addEventListener("click", function () { drop(); tell(""); ask.focus(); });
    root.addEventListener("paste", function (e) { var f = Array.prototype.filter.call(e.clipboardData.files, function (x) { return /^image\//.test(x.type); })[0]; if (f) { e.preventDefault(); take(f); } });
    ["dragover", "drop"].forEach(function (n) { form.addEventListener(n, function (e) { if (!e.dataTransfer || Array.prototype.indexOf.call(e.dataTransfer.types, "Files") < 0) return; e.preventDefault(); if (n === "drop") take(e.dataTransfer.files[0]); }); });
  }

  /* ---------- taking it away ---------- */
  function copy(btn, what, s) { if (window.UGCopy) window.UGCopy.copy(s, function () { window.UGCopy.flash(btn); window.UGCopy.say(what + " copied"); }); track("copy", "describe", what); }
  $("[data-ds-html]").addEventListener("click", function () { if (made) copy(this, "HTML", made.pieces.map(function (p) { return p.html; }).join("\n\n")); });
  $("[data-ds-css]").addEventListener("click", function () { if (made) copy(this, "CSS", made.pieces.map(function (p) { return p.css.trim(); }).filter(function (c, i, a) { return a.indexOf(c) === i; }).join("\n\n")); });
  $("[data-ds-down]").addEventListener("click", function () {
    if (!made) return;
    var u = URL.createObjectURL(new Blob([page(made, false)], { type: "text/html" })), a = el("a"); a.href = u; a.download = made.pieces.map(function (p) { return p.s; }).join("-") + ".html";
    document.body.appendChild(a); a.click(); a.remove(); setTimeout(function () { URL.revokeObjectURL(u); }, 4000); track("download", a.download);
  });
  $$("[data-ds-mode]").forEach(function (b) { b.addEventListener("click", function () { if (made) { made.mode = b.getAttribute("data-ds-mode"); show(); } }); });
  /* the Theme panel and menu write the page's CSS: wear it as soon as it changes */
  var was = themeCss();
  document.addEventListener("change", function () { setTimeout(function () { var t = themeCss(); if (t === was) return; was = t; frames.forEach(function (f) { dress(f); fit(f); }); if (made) { made.theme = t; show(); } }, 60); });

  var given = new URLSearchParams(location.search).get("q"); if (given) ask.value = given.slice(0, 300);
  working(false);
})();
