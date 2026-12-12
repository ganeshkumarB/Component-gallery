/* UI Gallery: the collection page. Draws the styles saved in this browser (or shared in the link's ?s=),
   loading each component's styles.json and styles.css only when one of its styles is in the list. */
(function () {
  "use strict";
  var page = document.querySelector("[data-coll]"); if (!page || !window.UG || !window.UGSaved) return;
  var root = page.dataset.root, grid = page.querySelector("[data-coll-grid]"), q = function (s) { return page.querySelector(s); };
  var shared = (new URLSearchParams(location.search).get("s") || "").split(",").map(function (k) { return k.trim(); }).filter(function (k) { return /^[a-z0-9-]+:[a-z0-9-]+$/.test(k); });
  var isShared = shared.length > 0, data = {}, loaded = {};
  function esc(s) { return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;"); }
  function svg(paths) { return '<svg class="ico" viewBox="0 0 20 20" aria-hidden="true" focusable="false">' + paths + "</svg>"; }
  var P = {
    copy: '<path d="M8 8h9v9H8z"/><path d="M5 12H4V4h8v1"/>',
    figma: '<path d="M7 2h3v5H7a2.5 2.5 0 0 1 0-5z"/><path d="M10 2h3a2.5 2.5 0 0 1 0 5h-3z"/><path d="M7 7h3v5H7a2.5 2.5 0 0 1 0-5zM10 9.5a2.5 2.5 0 1 1 5 0 2.5 2.5 0 0 1-5 0zM7 12h3v2.5A2.5 2.5 0 1 1 7 12z"/>',
    code: '<path d="m7 7-4 5 4 5"/><path d="m13 7 4 5-4 5"/>',
    star: '<path d="m10 2.9 2.2 4.5 4.9.7-3.6 3.5.9 4.9-4.4-2.3-4.4 2.3.9-4.9-3.6-3.5 4.9-.7z"/>'
  };

  function keys() { return isShared ? shared : UGSaved.list(); }
  function load(slug) {
    if (loaded[slug]) return loaded[slug];
    var css = document.createElement("link"); css.rel = "stylesheet"; css.href = root + slug + "/styles.css"; document.head.appendChild(css);
    return (loaded[slug] = fetch(root + slug + "/styles.json").then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
      .then(function (d) { data[slug] = d; return d; }, function () { data[slug] = null; return null; }));
  }
  function card(key) {
    var p = key.split(":"), c = data[p[0]], s = c && c.styles[p[1]]; if (!s) return "";
    UG.styles[key] = { name: s.name, html: s.html, css: s.css, note: s.note || "", componentName: c.name, script: c.script };
    var href = root + p[0] + "/#" + (s.look ? "look-" : "pattern-") + p[1];
    return '<li class="card" data-id="' + esc(key) + '">' +
      '<div class="canvas"><div class="specimen">' + (s.demo || s.html) + "</div></div>" +
      '<div class="card__foot"><div class="card__id"><h2 class="card__name"><a class="card__open" href="' + esc(href) + '">' + esc(s.name) + "</a></h2>" +
      '<span class="card__meta"><span class="card__fam">' + esc(c.name) + "</span></span></div>" +
      '<div class="card__act">' +
      '<button class="act" type="button" data-copy="html" data-for="' + esc(key) + '" aria-label="Copy HTML of ' + esc(s.name) + '">' + svg(P.copy) + "<span>HTML</span></button>" +
      '<button class="act" type="button" data-copy="css" data-for="' + esc(key) + '" aria-label="Copy CSS of ' + esc(s.name) + '">' + svg(P.copy) + "<span>CSS</span></button>" +
      '<button class="act act--figma" type="button" data-figma="' + esc(key) + '" aria-label="Copy ' + esc(s.name) + ' as Figma layers" title="Copy as layers, then paste in Figma">' + svg(P.figma) + "<span>Figma</span></button>" +
      '<button class="act act--code" type="button" data-code="' + esc(key) + '" aria-label="View code of ' + esc(s.name) + '">' + svg(P.code) + "<span>Code</span></button>" +
      '<button class="act act--save" type="button" data-save="' + esc(key) + '" data-name="' + esc(s.name) + '" aria-pressed="false">' + svg(P.star) + "</button>" +
      "</div></div></li>";
  }
  function scripts(slugs) { /* interactive looks: the component scripts start themselves once loaded */
    slugs.forEach(function (slug) {
      var c = data[slug]; if (!c || !c.script || document.querySelector('script[data-coll-js="' + slug + '"]')) return;
      var s = document.createElement("script"); s.src = root + "assets/js/patterns/" + c.script; s.defer = true; s.dataset.collJs = slug; document.body.appendChild(s);
    });
  }
  function draw() {
    var list = keys(), slugs = [];
    list.forEach(function (k) { var sl = k.split(":")[0]; if (slugs.indexOf(sl) < 0) slugs.push(sl); });
    return Promise.all(slugs.map(load)).then(function () {
      var html = list.map(card).filter(Boolean), missing = list.length - html.length;
      grid.innerHTML = html.join("");
      q("[data-coll-n]").textContent = html.length || "";
      q("[data-coll-bar]").hidden = !html.length;
      q("[data-coll-empty]").hidden = html.length > 0 || isShared;
      var m = q("[data-coll-missing]"); m.hidden = !missing;
      m.textContent = missing ? missing + (missing === 1 ? " style" : " styles") + (isShared ? " in this link " : " you saved ") + (missing === 1 ? "is" : "are") + " no longer in the gallery." : "";
      if (isShared) {
        q("[data-coll-blurb]").textContent = html.length ? "A collection someone shared with you: " + html.length + " styles. Save the ones you want with the star, or all of them at once." : "This shared link has no styles that are still in the gallery.";
        q("[data-coll-keep]").hidden = !html.length; q("[data-coll-clear]").hidden = true; q("[data-coll-share]").hidden = true;
      }
      UGSaved.sync(); scripts(slugs);
    });
  }

  /* on your own collection, a style you un-star stays until you leave, so a slip is one press to undo */
  q("[data-coll-share]").addEventListener("click", function (e) {
    var url = location.origin + location.pathname + "?s=" + UGSaved.list().join(",");
    UGCopy.copy(url, function () { UGCopy.flash(e.currentTarget || q("[data-coll-share]")); UGCopy.say("Share link copied · " + UGSaved.list().length + " styles"); });
  });
  q("[data-coll-css]").addEventListener("click", function () {
    var list = keys().filter(function (k) { return UG.styles[k]; });
    var css = "/* " + list.length + " styles from UI Gallery · " + location.origin + location.pathname + "\n   Add tokens.css for light and dark; every value has a fallback. */\n\n" +
      list.map(function (k) { return "/* " + UG.styles[k].componentName + " · " + UG.styles[k].name + " */\n" + UG.styles[k].css.trim() + "\n"; }).join("\n");
    var a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([css], { type: "text/css" })); a.download = "ui-gallery-collection.css";
    document.body.appendChild(a); a.click(); a.remove(); setTimeout(function () { URL.revokeObjectURL(a.href); }, 1000);
    UGCopy.say("Downloaded the CSS of " + list.length + " styles");
  });
  q("[data-coll-keep]").addEventListener("click", function () {
    var mine = UGSaved.list(); shared.forEach(function (k) { if (UG.styles[k] && mine.indexOf(k) < 0) mine.push(k); });
    UGSaved.set(mine); UGCopy.say("Saved · " + mine.length + " in your collection");
  });
  var undo = q("[data-coll-undo]"), before = null;
  q("[data-coll-clear]").addEventListener("click", function () {
    before = UGSaved.list(); var n = before.length; UGSaved.set([]);
    undo.firstElementChild.textContent = "Cleared " + n + (n === 1 ? " style." : " styles."); undo.hidden = false;
    grid.innerHTML = ""; q("[data-coll-n]").textContent = ""; q("[data-coll-empty]").hidden = false;
    [].forEach.call(q("[data-coll-bar]").querySelectorAll(".act:not([data-coll-undo] .act)"), function (b) { b.hidden = true; });
    undo.querySelector("button").focus();
  });
  undo.querySelector("button").addEventListener("click", function () {
    if (!before) return; UGSaved.set(before); before = null; undo.hidden = true;
    [].forEach.call(q("[data-coll-bar]").querySelectorAll("[data-coll-share], [data-coll-css], [data-coll-clear]"), function (b) { b.hidden = false; });
    draw().then(function () { q("[data-coll-clear]").focus(); UGCopy.say("Collection restored"); });
  });
  /* another tab changed the list: redraw, unless a clear is waiting for its undo */
  window.addEventListener("storage", function (e) { if (e.key === "ug-saved" && !isShared && !before) draw(); });
  draw();
})();
