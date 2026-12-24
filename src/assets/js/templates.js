/* UI Gallery · Templates page. The width the previews are drawn at, and Download with the theme you picked: the file
   is fetched, the line that follows the gallery's theme is taken out and the theme's CSS is written in. The previews
   follow the theme on their own (tools/templates.py THEME_LINE). Without this script the links still open and download. */
(function () {
  "use strict";
  var list = document.querySelector("[data-tpl-list]"); if (!list) return;
  var SIZE = { desktop: [1440, 900], tablet: [820, 1100], phone: [390, 780] }, on = "desktop";
  var frames = Array.prototype.slice.call(list.querySelectorAll(".tplv__frame"));
  function fit(f) {
    var s = SIZE[on], k = Math.min(f.clientWidth / s[0], f.clientHeight / s[1]);
    f.style.setProperty("--tpl-w", s[0] + "px"); f.style.setProperty("--tpl-h", s[1] + "px"); f.style.setProperty("--tpl-s", k);
  }
  var ro = "ResizeObserver" in window ? new ResizeObserver(function (es) { es.forEach(function (e) { fit(e.target); }); }) : null;
  frames.forEach(function (f) { fit(f); if (ro) ro.observe(f); });
  var btns = Array.prototype.slice.call(document.querySelectorAll("[data-tpl-size]"));
  btns.forEach(function (b) {
    b.addEventListener("click", function () {
      on = b.getAttribute("data-tpl-size"); list.setAttribute("data-size", on);
      btns.forEach(function (x) { x.setAttribute("aria-pressed", String(x === b)); });
      frames.forEach(fit);
      if (window.UGTrack) UGTrack("device", on);
    });
  });

  var passing = null;
  list.addEventListener("click", function (e) {
    var a = e.target.closest("a[download]"); if (!a || a === passing || e.metaKey || e.ctrlKey || e.shiftKey || !window.fetch || !window.Blob) return;
    e.preventDefault();
    var css = ""; try { css = localStorage.getItem("ug-page") || ""; } catch (x) {}
    fetch(a.href).then(function (r) { if (!r.ok) throw 0; return r.text(); }).then(function (t) {
      t = t.replace(/<script data-ug-gallery>[\s\S]*?<\/script>\n?/, "");
      if (css) t = t.replace("</style>\n</head>", function () { return "\n/* Your theme from the gallery: these replace the tokens at the top. */\n" + css + "</style>\n</head>"; });
      var u = URL.createObjectURL(new Blob([t], { type: "text/html" })), l = document.createElement("a");
      l.href = u; l.download = a.getAttribute("download"); document.body.appendChild(l); l.click(); l.remove();
      setTimeout(function () { URL.revokeObjectURL(u); }, 4000);
    }).catch(function () { passing = a; a.click(); passing = null; });
  });
})();
