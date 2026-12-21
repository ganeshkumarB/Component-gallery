/* UI Gallery · render-lightbox.js · lightboxes, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_lightbox_model.py; the data (base, scenes, icons, parts,
   looks) comes from that file through the page. tools/check.py runs both over every look, state, content case, edge
   case, part and control combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function sub(s, k, v) { return String(s).split(k).join(String(v)); }
  function make(D) {
    function pic(c, part, scene, alt, fit) {
      return '<svg class="' + c + "__" + part + '" role="img" aria-label="' + esc(alt) + '" viewBox="0 0 160 120" preserveAspectRatio="xMidYMid ' + fit + '">' +
        D.scenes[scene] + "</svg>";
    }
    function render(look, m0, uid) {
      var m = Object.assign({}, D.base, look.m || {}, m0); uid = uid || "lb";
      var c = "lb-" + look.id;
      var photos = m.single ? m.photos.slice(0, 1) : m.photos;
      var n = photos.length;
      var at = Math.min(Math.max(m.at, 1), n) - 1;
      var opened = !!m.open;
      var many = n > 1 || !!m.dead;
      var wrap = !!m.wrap && n > 1;
      var mods = "";
      ["single", "compact"].forEach(function (k) { if (m[k]) mods += " " + c + "--" + k; });
      var attrs = ['class="' + c + mods + '"', 'data-ug="lightbox"', 'data-lb-count="' + esc(m.count_text) + '"'];
      if (wrap) attrs.push("data-lb-wrap");
      if (m.lang) attrs.push('lang="' + m.lang + '"');
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      var out = ["<div " + attrs.join(" ") + ">", '  <ul class="' + c + '__grid" aria-label="' + esc(m.title) + '">'];
      photos.forEach(function (p, i) {
        var cur = opened && i === at ? ' aria-current="true"' : "";
        var label = m.labels ? '<span class="' + c + '__label">' + esc(p.label) + "</span>" : "";
        out.push('    <li class="' + c + '__cell"><a class="' + c + '__thumb" href="photos/' + esc(p.file) + '" data-lb-caption="' + esc(p.cap) + '"' + cur + ">" +
                 pic(c, "pic", p.scene, p.alt, "slice") + label + "</a></li>");
      });
      out.push("  </ul>");
      var p = photos[at];
      var load = m.load || "";
      out.push('  <dialog class="' + c + '__view" aria-label="' + esc(m.view_label) + '" ' + (opened ? "open" : "hidden") + ">");
      out.push('    <form class="' + c + '__form" method="dialog">');
      out.push('      <div class="' + c + '__bar">');
      if (many) {
        var count = sub(sub(m.count_text, "{n}", at + 1), "{total}", n);
        out.push('        <p class="' + c + '__count">' + esc(count) + "</p>");
      }
      if (m.download) out.push('        <a class="' + c + '__dl" href="photos/' + esc(p.file) + '" download>' + esc(m.download_label) + "</a>");
      out.push('        <button class="' + c + '__close" type="submit" value="close" data-lb="close" aria-label="' + esc(m.close_label) + '">' + D.icons.x + "</button>");
      out.push("      </div>");
      out.push('      <figure class="' + c + '__fig">');
      var busy = load === "loading" ? ' aria-busy="true"' : "";
      out.push('        <div class="' + c + '__stage"' + busy + ">");
      if (!load) out.push("          " + pic(c, "img", p.scene, p.alt, "meet"));
      out.push('          <p class="' + c + '__wait"' + (load === "loading" ? "" : " hidden") + '><span class="' + c + '__spin" aria-hidden="true"></span>' + esc(m.wait_text) + "</p>");
      out.push('          <p class="' + c + '__fail"' + (load === "error" ? "" : " hidden") + ">" + D.icons.alert + esc(m.fail_text) + "</p>");
      out.push("        </div>");
      if (m.caption) out.push('        <figcaption class="' + c + '__cap">' + esc(p.cap) + "</figcaption>");
      out.push("      </figure>");
      if (many && m.nav) {
        var first = at === 0 && !wrap ? ' aria-disabled="true"' : "";
        var last = at === n - 1 && !wrap ? ' aria-disabled="true"' : "";
        out.push('      <button class="' + c + '__prev" type="button" data-lb="prev" aria-label="' + esc(m.prev_label) + '"' + first + ">" + D.icons.prev + "</button>");
        out.push('      <button class="' + c + '__next" type="button" data-lb="next" aria-label="' + esc(m.next_label) + '"' + last + ">" + D.icons.next + "</button>");
      }
      out.push('      <p class="' + c + '__live" role="status"></p>');
      out.push("    </form>", "  </dialog>", "</div>");
      return out.join("\n");
    }

    function compose(content, state, parts, controls) {
      var m = Object.assign({}, content || {}, controls || {}, state || {});
      D.parts.forEach(function (p) {
        if (parts.indexOf(p.id) > -1) Object.assign(m, p.m || {});
        else if (p.off) Object.assign(m, p.off);
      });
      return m;
    }
    return { render: render, compose: compose };
  }
  if (typeof module !== "undefined" && module.exports) module.exports = make;
  else (root.UGRender = root.UGRender || {}).lightbox = make;
})(this);
