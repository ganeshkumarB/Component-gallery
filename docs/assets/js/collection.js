/* UI Gallery: the collection page. Draws the styles saved in this browser (or shared in the link's ?s=),
   loading each component's styles.json and styles.css only when one of its styles is in the list. */
(function () {
  "use strict";
  var page = document.querySelector("[data-coll]"); if (!page || !window.UG || !window.UGSaved) return;
  var root = page.dataset.root, grid = page.querySelector("[data-coll-grid]"), q = function (s) { return page.querySelector(s); };
  var shared = (new URLSearchParams(location.search).get("s") || "").split(",").map(function (k) { return k.trim(); }).filter(function (k) { return /^[a-z0-9-]+:[a-z0-9-]+$/.test(k); });
  var sharedC = (new URLSearchParams(location.search).get("c") || "").split(",").map(function (k) { return k.trim(); }).filter(function (k) { return /^[a-z0-9-]+$/.test(k); });
  var isShared = shared.length > 0 || sharedC.length > 0, data = {}, loaded = {};
  function favList() { try { var v = JSON.parse(localStorage.getItem("ug-fav") || "[]"); return Array.isArray(v) ? v.filter(function (k) { return typeof k === "string"; }) : []; } catch (e) { return []; } }
  function esc(s) { return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;"); }
  function svg(paths) { return '<svg class="ico" viewBox="0 0 20 20" aria-hidden="true" focusable="false">' + paths + "</svg>"; }
  var P = {
    copy: '<path d="M8 8h9v9H8z"/><path d="M5 12H4V4h8v1"/>',
    figma: '<path d="M7 2h3v5H7a2.5 2.5 0 0 1 0-5z"/><path d="M10 2h3a2.5 2.5 0 0 1 0 5h-3z"/><path d="M7 7h3v5H7a2.5 2.5 0 0 1 0-5zM10 9.5a2.5 2.5 0 1 1 5 0 2.5 2.5 0 0 1-5 0zM7 12h3v2.5A2.5 2.5 0 1 1 7 12z"/>',
    code: '<path d="m7 7-4 5 4 5"/><path d="m13 7 4 5-4 5"/>',
    star: '<path d="m10 2.9 2.2 4.5 4.9.7-3.6 3.5.9 4.9-4.4-2.3-4.4 2.3.9-4.9-3.6-3.5 4.9-.7z"/>'
  };

  /* favourite components (starred on the components page, kept in this browser as ug-fav): links, above the saved styles */
  (function () {
    var box = q("[data-favs]"), list = q("[data-favs-list]"), n = q("[data-favs-n]"); if (!box || !list) return;
    var names = {}; try { names = JSON.parse(box.dataset.names || "{}"); } catch (e) {}
    function favs() { return (isShared ? sharedC : favList()).filter(function (k) { return names[k]; }); }
    if (isShared) { var fh = q("#favs-h"); if (fh && fh.firstChild) fh.firstChild.nodeValue = "Components in this link "; }
    function draw() {
      var f = favs(); box.hidden = !f.length; if (n) n.textContent = f.length || "";
      list.innerHTML = f.map(function (k) {
        return '<li><a href="' + root + k + '/">' + esc(names[k]) + '</a>' + (isShared ? "</li>" : '<button class="favs__x" type="button" data-unfav="' + k + '" aria-label="Remove ' + esc(names[k]) + ' from favourites">' + svg('<path d="m5 5 10 10M15 5 5 15"/>') + "</button></li>");
      }).join("");
    }
    list.addEventListener("click", function (e) {
      var b = e.target.closest("[data-unfav]"); if (!b) return;
      var f = favs().filter(function (k) { return k !== b.dataset.unfav; });
      try { localStorage.setItem("ug-fav", JSON.stringify(f)); } catch (err) {}
      if (window.UGCopy && UGCopy.say) UGCopy.say("Removed " + names[b.dataset.unfav] + " from favourites");
      draw(); var next = list.querySelector("a"); if (next) next.focus();
      document.dispatchEvent(new CustomEvent("ug:favs"));
    });
    window.addEventListener("storage", function (e) { if (e.key === "ug-fav") draw(); });
    draw();
  })();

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
      var nf = (isShared ? sharedC : favList()).length;
      q("[data-coll-bar]").hidden = !html.length && !nf;   /* favourites alone can still be shared */
      [].forEach.call(q("[data-coll-bar]").querySelectorAll("[data-coll-css], [data-coll-zip], [data-coll-clear]"), function (b) { b.hidden = !html.length; });
      q("[data-coll-empty]").hidden = html.length > 0 || isShared;
      var m = q("[data-coll-missing]"); m.hidden = !missing;
      m.textContent = missing ? missing + (missing === 1 ? " style" : " styles") + (isShared ? " in this link " : " you saved ") + (missing === 1 ? "is" : "are") + " no longer in the gallery." : "";
      if (isShared) {
        q("[data-coll-blurb]").textContent = html.length ? "A collection someone shared with you: " + html.length + (html.length === 1 ? " style" : " styles") + ". Save the ones you want with the star, or all of them at once." : "This shared link has no styles that are still in the gallery.";
        if (sharedC.length) q("[data-coll-blurb]").textContent += " It also names " + sharedC.length + (sharedC.length === 1 ? " component." : " components.");
        q("[data-coll-keep]").hidden = !html.length && !sharedC.length; q("[data-coll-clear]").hidden = true; q("[data-coll-share]").hidden = true;
      }
      UGSaved.sync(); scripts(slugs);
    });
  }

  document.addEventListener("ug:favs", function () { if (!isShared) draw(); });
  /* on your own collection, a style you un-star stays until you leave, so a slip is one press to undo */
  q("[data-coll-share]").addEventListener("click", function (e) {
    var ss = UGSaved.list(), cs = favList(), parts = [];
    if (ss.length) parts.push("s=" + ss.join(",")); if (cs.length) parts.push("c=" + cs.join(","));
    var url = location.origin + location.pathname + "?" + parts.join("&");
    UGCopy.copy(url, function () { UGCopy.flash(e.currentTarget || q("[data-coll-share]")); UGCopy.say("Share link copied · " + ss.length + " styles" + (cs.length ? ", " + cs.length + " components" : "")); });
  });
  /* ---- one CSS file with no rule twice. A style's CSS is cut into its top-level rules (a whole @media or @keyframes
     block counts as one); a rule already written by an earlier style is left out, so the first copy keeps its place
     in the cascade. Compared with spaces collapsed, nothing else: two rules that differ in any value both stay. */
  function rules(css) {
    var out = [], depth = 0, cur = "", str = "", i = 0, n = css.length, c, j;
    for (; i < n; i++) {
      c = css[i];
      if (str) { cur += c; if (c === "\\") { cur += css[++i] || ""; } else if (c === str) str = ""; continue; }
      if (c === '"' || c === "'") { str = c; cur += c; continue; }
      if (c === "/" && css[i + 1] === "*") { j = css.indexOf("*/", i + 2); j = j < 0 ? n : j + 2; cur += css.slice(i, j); i = j - 1; continue; }
      cur += c;
      if (c === "{") depth++;
      else if (c === "}") { depth--; if (depth <= 0) { depth = 0; if (cur.trim()) out.push(cur.trim()); cur = ""; } }
      else if (c === ";" && depth === 0) { if (cur.trim()) out.push(cur.trim()); cur = ""; }
    }
    if (cur.trim()) out.push(cur.trim());
    return out;
  }
  function oneFile(list) { /* → { parts: { key: css }, dropped: n } */
    var seen = {}, dropped = 0, parts = {};
    list.forEach(function (k) {
      parts[k] = rules(UG.styles[k].css).filter(function (r) {
        var id = r.replace(/\/\*[\s\S]*?\*\//g, "").replace(/\s+/g, " ").trim();
        if (!id) return true;
        if (seen[id]) { dropped++; return false; }
        seen[id] = true; return true;
      }).join("\n");
    });
    return { parts: parts, dropped: dropped };
  }
  q("[data-coll-css]").addEventListener("click", function () {
    var list = keys().filter(function (k) { return UG.styles[k]; }), one = oneFile(list);
    var css = "/* " + list.length + " styles from UI Gallery · " + location.origin + location.pathname + "\n   Add tokens.css for light and dark; every value has a fallback." +
      (one.dropped ? "\n   " + one.dropped + (one.dropped === 1 ? " rule" : " rules") + " shared by two of these styles " + (one.dropped === 1 ? "is" : "are") + " written once." : "") + " */\n\n" +
      list.map(function (k) { return "/* " + UG.styles[k].componentName + " · " + UG.styles[k].name + " */\n" + one.parts[k] + "\n"; }).join("\n");
    var a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([css], { type: "text/css" })); a.download = "ui-gallery-collection.css";
    document.body.appendChild(a); a.click(); a.remove(); setTimeout(function () { URL.revokeObjectURL(a.href); }, 1000);
    UGCopy.say("Downloaded the CSS of " + list.length + " styles");
  });
  /* ---- download as a system: one zip with tokens.css (with your theme), styles.css, each style's HTML,
     the scripts the interactive ones need, a preview page and a README. Stored, not compressed: no library. */
  var CRC = (function () { var t = [], c, n, k; for (n = 0; n < 256; n++) { c = n; for (k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1; t[n] = c >>> 0; } return t; })();
  function crc32(b) { var c = 0xffffffff; for (var i = 0; i < b.length; i++) c = CRC[(c ^ b[i]) & 255] ^ (c >>> 8); return (c ^ 0xffffffff) >>> 0; }
  function zip(files) { /* files: [{ name, text }] → Blob */
    var enc = new TextEncoder(), parts = [], central = [], off = 0;
    function u16(v) { return [v & 255, (v >>> 8) & 255]; }
    function u32(v) { return [v & 255, (v >>> 8) & 255, (v >>> 16) & 255, (v >>> 24) & 255]; }
    var d = new Date(), time = (d.getHours() << 11) | (d.getMinutes() << 5) | (d.getSeconds() >> 1), date = ((d.getFullYear() - 1980) << 9) | ((d.getMonth() + 1) << 5) | d.getDate();
    files.forEach(function (f) {
      var name = enc.encode(f.name), data = enc.encode(f.text), crc = crc32(data);
      var common = [].concat(u16(20), u16(0x0800), u16(0), u16(time), u16(date), u32(crc), u32(data.length), u32(data.length), u16(name.length), u16(0));
      var head = new Uint8Array([].concat(u32(0x04034b50), common)); parts.push(head, name, data);
      central.push(new Uint8Array([].concat(u32(0x02014b50), u16(20), common, u16(0), u16(0), u16(0), u32(0), u32(off))), name);
      off += head.length + name.length + data.length;
    });
    var size = central.reduce(function (s, p) { return s + p.length; }, 0);
    var end = new Uint8Array([].concat(u32(0x06054b50), u16(0), u16(0), u16(files.length), u16(files.length), u32(size), u32(off), u16(0)));
    return new Blob(parts.concat(central, [end]), { type: "application/zip" });
  }
  function text(url) { return fetch(url).then(function (r) { if (!r.ok) throw new Error(r.status); return r.text(); }); }
  function themed() { return new Promise(function (ok) { if (window.UGTheme) UGTheme.tokensCss(ok); else ok(null); }); }
  function systemFiles(list) {
    var by = {}, order = [];
    list.forEach(function (k) { var c = UG.styles[k].componentName; if (!by[c]) { by[c] = []; order.push(c); } by[c].push(k); });
    var one = oneFile(order.reduce(function (a, c) { return a.concat(by[c]); }, []));
    var scriptNames = [];
    list.forEach(function (k) { var s = UG.styles[k].script; if (s && scriptNames.indexOf(s) < 0) scriptNames.push(s); });
    var gallery = new URL(root, location.href).href;
    return Promise.all([themed().then(function (css) { return css || text(root + "tokens/tokens.css"); }), text(root + "tokens/tokens.json").catch(function () { return ""; })]
      .concat(scriptNames.map(function (n) { return text(root + "assets/js/patterns/" + n).catch(function () { return null; }); })))
      .then(function (got) {
        var tokens = got[0], tokensJson = got[1], js = got.slice(2), files = [], P = "ui-system/";
        var custom = window.UGTheme && UGTheme.custom(), accent = custom ? UGTheme.accent().light.accent : "";
        files.push({ name: P + "tokens.css", text: tokens });
        if (tokensJson) files.push({ name: P + "tokens.json", text: tokensJson });
        files.push({ name: P + "styles.css", text: "/* Your UI system: " + list.length + " styles from UI Gallery. Link tokens.css first. */\n\n" +
          order.map(function (c) { return "/* ==== " + c + " ==== */\n\n" + by[c].map(function (k) { return "/* " + UG.styles[k].name + " */\n" + one.parts[k] + "\n"; }).join("\n"); }).join("\n") });
        list.forEach(function (k) { var p = k.split(":"); files.push({ name: P + "components/" + p[0] + "/" + p[1] + ".html", text: UG.styles[k].html.trim() + "\n" }); });
        var shipped = [];
        scriptNames.forEach(function (n, i) { if (js[i] != null) { files.push({ name: P + "js/" + n, text: js[i] }); shipped.push(n); } });
        var sections = order.map(function (c) {
          return '<section aria-labelledby="c-' + slugOf(c) + '">\n<h2 id="c-' + slugOf(c) + '">' + esc(c) + "</h2>\n" + by[c].map(function (k) {
            var s = UG.styles[k];
            return '<article class="sys-style">\n<h3>' + esc(s.name) + "</h3>\n" + (s.note ? "<p>" + esc(s.note) + "</p>\n" : "") +
              '<div class="sys-demo">' + s.html.trim() + "</div>\n<details><summary>HTML</summary><pre><code>" + esc(s.html.trim()) + "</code></pre></details>\n</article>";
          }).join("\n") + "\n</section>";
        }).join("\n");
        files.push({ name: P + "index.html", text: '<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n<title>Your UI system</title>\n' +
          '<link rel="stylesheet" href="tokens.css">\n<link rel="stylesheet" href="styles.css">\n<style>\n' +
          "body { margin: 0; font: 15px/1.5 system-ui, sans-serif; background: var(--bg, #fff); color: var(--fg, #0a0d14); }\n" +
          "main { max-width: 960px; margin: 0 auto; padding: 48px 24px 96px; }\n" +
          "header { display: flex; align-items: center; justify-content: space-between; gap: 16px; flex-wrap: wrap; }\n" +
          "h1 { font-size: 28px; margin: 0; } h2 { font-size: 20px; margin: 56px 0 8px; } h3 { font-size: 15px; margin: 0 0 4px; }\n" +
          ".sys-style { border-top: 1px solid var(--line, #e4e7ec); padding: 24px 0; } .sys-style > p { color: var(--muted, #667085); margin: 0 0 12px; }\n" +
          ".sys-demo { padding: 24px; border: 1px solid var(--line, #e4e7ec); border-radius: 8px; overflow: auto; }\n" +
          "details { margin-top: 8px; } pre { overflow: auto; padding: 12px; background: var(--bg-2, #f8f9fb); border-radius: 6px; font-size: 13px; }\n" +
          ".sys-mode { font: inherit; padding: 8px 12px; min-height: 44px; border: 1px solid var(--line, #e4e7ec); border-radius: 6px; background: transparent; color: inherit; cursor: pointer; }\n" +
          "</style>\n</head>\n<body>\n<main>\n<header><h1>Your UI system</h1>" +
          '<button class="sys-mode" type="button" aria-pressed="false" onclick="var d=document.documentElement,on=d.dataset.theme!==\'dark\';d.dataset.theme=on?\'dark\':\'light\';this.setAttribute(\'aria-pressed\',on)">Dark mode</button></header>\n' +
          "<p>" + list.length + " styles from " + order.length + (order.length === 1 ? " component" : " components") + ", picked in UI Gallery" + (custom ? ", themed with accent " + esc(accent) : "") + ".</p>\n" +
          sections + "\n</main>\n" + shipped.map(function (n) { return '<script src="js/' + n + '" defer></script>'; }).join("\n") + "\n</body>\n</html>\n" });
        files.push({ name: P + "README.md", text: "# Your UI system\n\n" + list.length + " styles from " + order.length + " components, picked in [UI Gallery](" + gallery + ")" +
          (custom ? ", with your theme (accent " + accent + ")" : "") + ". Open `index.html` to see them all, in light and dark.\n\n" +
          "## Use it\n\n1. Link `tokens.css`, then `styles.css`.\n2. Copy a style's markup from `components/<component>/<style>.html`.\n" +
          (shipped.length ? "3. Interactive styles need their script from `js/`: " + shipped.map(function (n) { return "`" + n + "`"; }).join(", ") + ". Load it with `defer`; it finds its elements by `data-ug`.\n" : "") +
          "\nEvery colour reads a token with a fallback, so a style works without `tokens.css`, but only the tokens give you dark mode and your theme.\n\n" +
          "## What's inside\n\n" + order.map(function (c) { return "### " + c + "\n\n" + by[c].map(function (k) { var p = k.split(":"); return "- " + UG.styles[k].name + ": `components/" + p[0] + "/" + p[1] + ".html` ([source](" + gallery + p[0] + "/))"; }).join("\n"); }).join("\n\n") +
          "\n\nMIT licensed, like UI Gallery.\n" });
        return files;
      });
  }
  function slugOf(s) { return String(s).toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, ""); }
  q("[data-coll-zip]").addEventListener("click", function (e) {
    var btn = e.currentTarget, list = keys().filter(function (k) { return UG.styles[k]; });
    if (!list.length || btn.getAttribute("aria-busy") === "true") return;
    btn.setAttribute("aria-busy", "true"); UGCopy.say("Building your system…");
    systemFiles(list).then(function (files) {
      var a = document.createElement("a"); a.href = URL.createObjectURL(zip(files)); a.download = "ui-system.zip";
      document.body.appendChild(a); a.click(); a.remove(); setTimeout(function () { URL.revokeObjectURL(a.href); }, 1000);
      UGCopy.say("Downloaded ui-system.zip · " + list.length + " styles, " + files.length + " files");
    }, function () { UGCopy.say("Couldn't build the zip. Check your connection and try again."); })
      .then(function () { btn.removeAttribute("aria-busy"); });
  });
  q("[data-coll-keep]").addEventListener("click", function () {
    var mine = UGSaved.list(); shared.forEach(function (k) { if (UG.styles[k] && mine.indexOf(k) < 0) mine.push(k); });
    if (sharedC.length) { var fv = favList(); sharedC.forEach(function (k) { if (fv.indexOf(k) < 0) fv.push(k); }); try { localStorage.setItem("ug-fav", JSON.stringify(fv)); } catch (err) {} }
    UGSaved.set(mine); UGCopy.say("Saved · " + mine.length + " styles" + (sharedC.length ? " and " + sharedC.length + " components" : "") + " in your collection");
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
    [].forEach.call(q("[data-coll-bar]").querySelectorAll("[data-coll-share], [data-coll-css], [data-coll-zip], [data-coll-clear]"), function (b) { b.hidden = false; });
    draw().then(function () { q("[data-coll-clear]").focus(); UGCopy.say("Collection restored"); });
  });
  /* another tab changed the list: redraw, unless a clear is waiting for its undo */
  window.addEventListener("storage", function (e) { if (e.key === "ug-saved" && !isShared && !before) draw(); });
  window.UGSystem = { files: systemFiles, zip: zip, oneFile: oneFile, rules: rules };
  draw();
})();
