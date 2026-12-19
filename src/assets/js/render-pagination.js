/* UI Gallery · render-pagination.js · the pager, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_pagination_model.py; the data (base, icons, parts)
   comes from that file through the page. tools/check.py runs both over every look, layout, size, state,
   content case, edge case and part combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function num(n, sep) { return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, sep === undefined ? "," : sep); }
  function fill(tpl, kw) { Object.keys(kw).forEach(function (k) { tpl = tpl.split("{" + k + "}").join(kw[k]); }); return tpl; }
  function win(page, total) {
    var out = [], lo, hi, n;
    if (total <= 7) { for (n = 1; n <= total; n++) out.push(n); return out; }
    if (page <= 4) { lo = 2; hi = 5; }
    else if (page >= total - 3) { lo = total - 4; hi = total - 1; }
    else { lo = page - 1; hi = page + 1; }
    out.push(1);
    if (lo > 2) out.push(0);
    for (n = lo; n <= hi; n++) out.push(n);
    if (hi < total - 1) out.push(0);
    out.push(total);
    return out;
  }
  function make(D) {
    function icon(name, size, cls) {
      return D.svg.replace("{cls}", cls ? ' class="' + cls + '"' : "").replace(/\{s\}/g, String(size || 16)).replace("{p}", D.icons[name]);
    }
    function end(c, kind, target, ok, m) {
      var labelled = m.labels && (kind === "prev" || kind === "next");
      var a = ['class="' + c + "__link " + c + "__link--" + kind + '"'];
      a.push(ok ? 'href="?page=' + target + '"' : 'role="link" aria-disabled="true"');
      if (ok && (kind === "prev" || kind === "next")) a.push('rel="' + kind + '"');
      if (!labelled) a.push('aria-label="' + esc(kind === "prev" || kind === "next" ? m[kind + "_aria"] : m[kind]) + '"');
      var inner = icon(kind, 16, c + "__icon");
      if (labelled) {
        var text = '<span class="' + c + '__text">' + esc(m[kind]) + "</span>";
        inner = kind === "prev" ? inner + text : text + inner;
      }
      return '    <li class="' + c + '__item"><a ' + a.join(" ") + ">" + inner + "</a></li>";
    }

    function render(look, m0) {
      var m = Object.assign({}, D.base, m0);
      var c = "pager-" + look.id;
      var per = m.per, count = m.count, sep = m.sep;
      var total = Math.ceil(count / per);
      var page = m.at_end ? total : m.at_start ? 1 : m.page;
      var mods = m.size && m.size !== "m" ? " " + c + "--" + m.size : "";
      var attrs = ['class="' + c + mods + '"', 'aria-label="' + esc(m.aria) + '"'];
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      if (m.loading) attrs.push('aria-busy="true"');
      var out = ["<nav " + attrs.join(" ") + ">"];
      if (m.range) {
        var r = num((page - 1) * per + 1, sep) + "–" + num(Math.min(page * per, count), sep);
        var parts = m.range_tpl.split("{r}"), n = num(count, sep);
        out.push('  <p class="' + c + '__range">' + esc(fill(parts[0], { n: n })) + "<b>" + esc(r) + "</b>" + esc(fill(parts[1], { n: n })) + "</p>");
      }
      out.push('  <ul class="' + c + '__list" role="list">');
      if (m.first_last) out.push(end(c, "first", 1, page > 1, m));
      out.push(end(c, "prev", page - 1, page > 1, m));
      if (m.layout === "compact") {
        out.push('    <li class="' + c + '__item"><span class="' + c + '__status">' + esc(fill(m.status, { p: num(page, sep), t: num(total, sep) })) + "</span></li>");
      } else {
        win(page, total).forEach(function (k) {
          if (!k) { out.push('    <li class="' + c + "__item " + c + '__item--gap" aria-hidden="true"><span class="' + c + '__gap">…</span></li>'); return; }
          var cur = k === page ? ' aria-current="page"' : "";
          var inner = cur && m.loading ? '<span class="' + c + '__spinner" aria-hidden="true"></span>' : esc(num(k, sep));
          out.push('    <li class="' + c + '__item"><a class="' + c + '__link" href="?page=' + k + '" aria-label="' + esc(fill(m.page_label, { n: num(k, sep) })) + '"' + cur + ">" + inner + "</a></li>");
        });
      }
      out.push(end(c, "next", page + 1, page < total, m));
      if (m.first_last) out.push(end(c, "last", total, page < total, m));
      out.push("  </ul>");
      if (m.per_page) {
        var opts = [10, 25, 50].map(function (v) { return '<option value="' + v + '"' + (v === per ? " selected" : "") + ">" + v + "</option>"; }).join("");
        out.push('  <label class="' + c + '__per">' + esc(m.per_label) + ' <select class="' + c + '__select" name="per">' + opts + "</select>" + icon("chev", 14, c + "__caret") + "</label>");
      }
      if (m.jump) {
        out.push('  <form class="' + c + '__jump" method="get"><label class="' + c + '__field">' + esc(m.jump_label) + " " +
          '<input class="' + c + '__input" name="page" inputmode="numeric" pattern="[0-9]*" autocomplete="off" placeholder="' + esc(num(page, sep)) + '"></label></form>');
      }
      if (m.loading) out.push('  <span class="' + c + '__sr" role="status">' + esc(fill(m.loading_text, { n: num(page, sep) })) + "</span>");
      out.push("</nav>");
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
  else (root.UGRender = root.UGRender || {}).pagination = make;
})(this);
