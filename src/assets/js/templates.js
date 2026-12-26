/* Kalai Kit · Templates. On the list: the previews fit their cards. On a template's own page: the steps and states, the
   layout and the width of the live page, Copy and Download with the theme you picked (the line that follows the
   gallery's theme is taken out and the theme's CSS is written in). The live page follows the theme on its own
   (tools/templates.py THEME_LINE). Without this script the links still open and download. */
(function () {
  "use strict";
  var $ = function (s, r) { return (r || document).querySelector(s); }, all = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  function watch(n, fn) { fn(); if ("ResizeObserver" in window) new ResizeObserver(fn).observe(n); else addEventListener("resize", fn); }
  all(".tplv__frame").forEach(function (f) { watch(f, function () { f.style.setProperty("--tpl-s", f.clientWidth / 1280); }); });

  var box = $("[data-tpu]"); if (!box) return;
  var id = box.dataset.tpu, frame = $("iframe", box), stage = $(".tpu__stage", box), pick = $("[data-tpl-step]", box), steps = all("[data-step]", box);
  var layouts = all("[data-layout]", box), sizes = all("[data-tpl-size]", box), size = "desktop", open = $("[data-tpl-open]"), down = $("a[download]", $(".tpu__get")), at = steps[0].dataset.step, layout = layouts[0] ? layouts[0].dataset.layout : "", clicked = 0;
  var SIZE = { desktop: 1280, tablet: 820, phone: 390 };

  function fit() {
    var w = stage.clientWidth, pad = size === "desktop" ? 0 : 48, h = stage.clientHeight - pad, want = size === "desktop" ? (w < 640 ? w : Math.max(w, SIZE.desktop)) : SIZE[size], k = Math.min(1, w / want);
    if (size === "tablet") k = Math.min(k, h / 1000);
    stage.style.setProperty("--tpl-w", want + "px"); stage.style.setProperty("--tpl-h", h / k + "px"); stage.style.setProperty("--tpl-s", k); stage.style.setProperty("--tpl-box", want * k + "px");
  }
  watch(stage, fit);

  function mark(step) {
    var a = steps.filter(function (s) { return s.dataset.step === step; })[0]; if (!a) return;
    at = step; pick.value = step;
    steps.forEach(function (s) { if (s === a) s.setAttribute("aria-current", "step"); else s.removeAttribute("aria-current"); });
  }
  function play(step) {
    mark(step);
    var w = frame.contentWindow, here = document.activeElement;
    if (w && w.Flow) w.Flow.play(step);
    clicked = Date.now();
    /* a scene may open a dialog and take focus; whoever is stepping through with the keyboard keeps their place */
    [60, 700, 1300].forEach(function (ms) { setTimeout(function () { if (document.activeElement === frame && Date.now() - clicked < 1500 && here && here !== document.body) here.focus({ preventScroll: true }); }, ms); });
  }
  frame.addEventListener("pointerdown", function () { clicked = 0; });
  frame.addEventListener("pointerenter", function () { clicked = 0; });
  addEventListener("hashchange", function () { var h = location.hash.slice(1); if (steps.some(function (s) { return s.dataset.step === h; })) play(h); });
  steps.forEach(function (s) { s.addEventListener("click", function (e) { if (location.hash === s.hash) { e.preventDefault(); play(s.dataset.step); } }); });
  pick.addEventListener("change", function () { location.hash = pick.value; });
  addEventListener("message", function (e) { if (e.source === frame.contentWindow && e.data && e.data.kk === "at") mark(String(e.data.at)); });

  function file() { var b = layouts.filter(function (x) { return x.dataset.layout === layout; })[0]; return b ? b.dataset.file : id + ".html"; }
  function lay(name, step) {
    layout = name;
    layouts.forEach(function (b) { b.setAttribute("aria-pressed", String(b.dataset.layout === name)); });
    steps.forEach(function (s) { var off = (s.dataset.not || "").split(" ").indexOf(name) >= 0; s.parentNode.hidden = off; all("option", pick).forEach(function (o) { if (o.value === s.dataset.step) { o.hidden = off; o.disabled = off; } }); if (off && step === s.dataset.step) step = steps[2] ? steps[2].dataset.step : at; });
    open.href = down.href = "../" + file(); down.setAttribute("download", file());
    mark(step); frame.contentWindow.location.replace(new URL("../" + file() + "#" + step, location.href));
  }
  layouts.forEach(function (b) { b.addEventListener("click", function () {
    var u = new URL(location.href); if (b === layouts[0]) u.searchParams.delete("layout"); else u.searchParams.set("layout", b.dataset.layout);
    history.replaceState(null, "", u); lay(b.dataset.layout, at);
  }); });
  sizes.forEach(function (b) { b.addEventListener("click", function () {
    size = b.dataset.tplSize; stage.dataset.size = size; fit();
    sizes.forEach(function (x) { x.setAttribute("aria-pressed", String(x === b)); });
    if (window.UGTrack) UGTrack("device", size);
  }); });

  /* a link inside the template to another template opens that one here */
  frame.addEventListener("load", function () {
    var p = ""; try { p = frame.contentWindow.location.pathname.split("/").pop(); } catch (x) { return; }
    if (!p || p === file() || p.indexOf(".html") < 0) return;
    if (layouts.some(function (b) { return b.dataset.file === p; }) || p === id + ".html") return;
    location.href = "../" + p.replace(".html", "") + "/";
  });

  function made() {
    var css = ""; try { css = localStorage.getItem("ug-page") || ""; } catch (x) {}
    return fetch("../" + file()).then(function (r) { if (!r.ok) throw 0; return r.text(); }).then(function (t) {
      t = t.replace(/<script data-ug-gallery>[\s\S]*?<\/script>\n?/, "");
      return css ? t.replace("</style>\n</head>", function () { return "\n/* Your theme from the gallery: these replace the tokens at the top. */\n" + css + "</style>\n</head>"; }) : t;
    });
  }
  var passing = false;
  down.addEventListener("click", function (e) {
    if (passing || e.metaKey || e.ctrlKey || e.shiftKey || !window.fetch || !window.Blob) return;
    e.preventDefault();
    made().then(function (t) {
      var u = URL.createObjectURL(new Blob([t], { type: "text/html" })), l = document.createElement("a");
      l.href = u; l.download = down.getAttribute("download"); document.body.appendChild(l); l.click(); l.remove();
      setTimeout(function () { URL.revokeObjectURL(u); }, 4000);
    }).catch(function () { passing = true; down.click(); passing = false; });
  });
  var copy = $("[data-tpl-copy]"), word = $("span", copy), was = word.textContent, t0;
  copy.addEventListener("click", function () {
    var tell = function (t) { word.textContent = t; clearTimeout(t0); t0 = setTimeout(function () { word.textContent = was; }, 1800); };
    made().then(function (t) { return navigator.clipboard.writeText(t); }).then(function () { tell("Copied"); }, function () { tell("Couldn't copy"); });
  });

  var h = location.hash.slice(1), ok = steps.some(function (s) { return s.dataset.step === h; }), l = new URLSearchParams(location.search).get("layout");
  if (l && layouts.some(function (b) { return b.dataset.layout === l; })) lay(l, ok ? h : "list");
  else if (ok) { mark(h); if (frame.contentWindow.Flow) play(h); else frame.contentWindow.location.replace(new URL("../" + file() + "#" + h, location.href)); }
})();
