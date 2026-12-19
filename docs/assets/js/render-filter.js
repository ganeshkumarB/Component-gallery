/* UI Gallery · render-filter.js · the filter bar, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_filter_model.py; the data (base, icons, parts)
   comes from that file through the page. tools/check.py runs both over every look, layout, size, state,
   content case, edge case and part combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function make(D) {
    function svg(cls, s, p) {
      return D.svg.replace("{cls}", cls).replace(/\{s\}/g, String(s)).replace("{p}", p);
    }
    function select(c, cls, label, items) {
      var opts = items.map(function (x) { return "<option>" + esc(x) + "</option>"; }).join("");
      return '<label class="' + c + "__" + cls + '"><span class="' + c + '__sr">' + esc(label) + '</span><select class="' + c + '__select">' + opts + "</select>" + svg(c + "__caret", 14, D.icons.chev) + "</label>";
    }
    function render(look, m0) {
      var m = Object.assign({}, D.base, m0);
      var c = "filter-" + look.id;
      var applied = !!m.applied;
      var shown = m.filters.concat(m.many ? m.extra : []);
      var mods = "";
      if (m.compact) mods += " " + c + "--compact";
      if (m.size && m.size !== "m") mods += " " + c + "--" + m.size;
      if (m.empty) mods += " " + c + "--empty";
      var attrs = ['class="' + c + mods + '"', 'role="search"', 'aria-label="' + esc(m.label) + '"'];
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      var out = ["<div " + attrs.join(" ") + ">", '  <div class="' + c + '__row">'];
      out.push('    <label class="' + c + '__search"><span class="' + c + '__sr">' + esc(m.search_label) + "</span>" + svg(c + "__icon", 16, D.icons.search) +
               '<input class="' + c + '__input" type="search" placeholder="' + esc(m.placeholder) + '" value="' + esc(m.query) + '"></label>');
      if (m.views_on) out.push("    " + select(c, "view", m.views_label, m.views));
      if (m.compact) {
        var n = applied ? ' <span class="' + c + '__n">' + shown.length + '<span class="' + c + '__sr">' + esc(m.applied_sr) + "</span></span>" : "";
        out.push('    <button class="' + c + '__add" type="button" aria-expanded="false">' + svg(c + "__icon", 16, D.icons.funnel) + esc(m.toggle) + n + "</button>");
      } else {
        out.push('    <button class="' + c + '__add" type="button" aria-haspopup="menu" aria-expanded="false">' + svg(c + "__icon", 16, D.icons.plus) + esc(m.add) + "</button>");
      }
      if (m.sort_on) out.push("    " + select(c, "sort", m.sort_label, m.sorts));
      out.push("  </div>");
      if (applied && !m.compact) {
        out.push('  <ul class="' + c + '__chips" aria-label="' + esc(m.chips_label) + '">');
        var cap = m.many && !m.expanded ? 3 : shown.length;
        shown.slice(0, cap).forEach(function (f) {
          var name = m.remove.replace("{f}", function () { return f[0] + " " + f[1] + " " + f[2]; });
          out.push('    <li class="' + c + '__chip"><span class="' + c + '__field">' + esc(f[0]) + '</span> <span class="' + c + '__op">' + esc(f[1]) + "</span> " +
                   '<span class="' + c + '__value">' + esc(f[2]) + '</span><button class="' + c + '__remove" type="button" aria-label="' + esc(name) + '">' + svg("", 14, D.icons.x) + "</button></li>");
        });
        if (cap < shown.length) {
          var k = String(shown.length - cap);
          out.push('    <li><button class="' + c + '__more" type="button" aria-label="' + esc(m.more_label.replace("{n}", k)) + '">' + esc(m.more.replace("{n}", k)) + "</button></li>");
        }
        out.push('    <li><button class="' + c + '__clear" type="button">' + esc(m.clear) + "</button></li>");
        out.push("  </ul>");
      }
      if (m.count_on) {
        var text;
        if (m.loading) text = '<span class="' + c + '__spin" aria-hidden="true"></span>' + esc(m.updating);
        else if (m.empty) text = esc(m.count_none);
        else text = esc(applied ? m.count_filtered : m.count);
        out.push('  <p class="' + c + '__count" role="status">' + text + "</p>");
      }
      out.push("</div>");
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
  else (root.UGRender = root.UGRender || {}).filter = make;
})(this);
