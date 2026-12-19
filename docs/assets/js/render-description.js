/* UI Gallery · render-description.js · the description list, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_description_model.py; the data (base, rows, icons,
   parts) comes from that file through the page. tools/check.py runs both over every look, layout, size, state,
   content case, edge case and part combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function make(D) {
    function svg(s, p) {
      return D.svg.replace(/\{s\}/g, String(s)).replace("{p}", p);
    }
    function value(c, rid, kind, m, unset) {
      var term = m.terms[rid], val = m.values[rid], out;
      if (m.loading) return '<span class="' + c + '__skeleton" aria-hidden="true"></span>';
      if (unset) out = '<span class="' + c + "__text " + c + '__text--empty">' + esc(m.not_set) + "</span>";
      else if (kind === "id") {
        out = '<span class="' + c + "__text " + c + '__text--mono">' + esc(val) + "</span>";
        if (m.copy_on) {
          var done = !!m.copied;
          out += '<button class="' + c + "__copy" + (done ? " " + c + "__copy--done" : "") + '" type="button" aria-label="' + esc(m.copy.replace("{}", term)) + '">' +
            svg(16, D.icons[done ? "done" : "copy"]) + "</button>";
        }
      } else if (kind === "status") out = '<span class="' + c + '__badge"><span class="' + c + '__dot" aria-hidden="true"></span>' + esc(val) + "</span>";
      else if (kind === "date") out = '<time class="' + c + '__text" datetime="' + m.date + '">' + esc(val) + "</time>";
      else if (kind === "number") out = '<span class="' + c + "__text " + c + '__text--num">' + esc(val) + "</span>";
      else if (kind === "secret") {
        out = '<span class="' + c + "__text " + c + '__text--mono"><span aria-hidden="true">' + esc(m.masked) + " " + esc(val) + "</span>" +
          '<span class="' + c + '__sr">' + esc(m.masked_sr.replace("{}", val)) + "</span></span>" +
          '<button class="' + c + '__reveal" type="button" aria-pressed="false" aria-label="' + esc(m.show_label.replace("{}", term)) + '">' + esc(m.show) + "</button>";
      } else out = '<span class="' + c + '__text">' + esc(val) + "</span>";
      if (m.edit_on && m.editable.indexOf(rid) > -1) out += '<button class="' + c + '__edit" type="button" aria-label="' + esc(m.edit_label.replace("{}", term)) + '">' + esc(m.edit) + "</button>";
      return out;
    }
    function render(look, m0, uid) {
      uid = uid || "account";
      var m = Object.assign({}, D.base, m0);
      var c = "desc-" + look.id;
      var mods = " " + c + "--" + m.layout;
      if (m.size && m.size !== "m") mods += " " + c + "--" + m.size;
      var dir = m.dir ? ' dir="' + m.dir + '"' : "";
      var rows = D.rows.concat(m.secret_on ? [["key", "secret"]] : []);
      var out;
      if (m.title_on) out = ['<section class="' + c + mods + '" aria-labelledby="' + uid + '-title"' + dir + ">",
        '  <div class="' + c + '__head"><h3 class="' + c + '__title" id="' + uid + '-title">' + esc(m.title) + "</h3></div>"];
      else out = ['<div class="' + c + mods + '"' + dir + ">"];
      out.push('  <dl class="' + c + '__list"' + (m.loading ? ' aria-busy="true"' : "") + ">");
      rows.forEach(function (r) {
        var rid = r[0], kind = r[1];
        var unset = m.unset.indexOf(rid) > -1 || !m.values[rid];
        out.push('    <div class="' + c + '__pair">',
          '      <dt class="' + c + '__term">' + esc(m.terms[rid]) + "</dt>",
          '      <dd class="' + c + '__value">' + value(c, rid, kind, m, unset) + "</dd>",
          "    </div>");
      });
      out.push("  </dl>");
      var status = m.loading ? m.loading_label : ((m.copied && m.copy_on) ? m.copied_msg.replace("{}", m.terms.account) : "");
      out.push('  <span class="' + c + '__status" role="status">' + esc(status) + "</span>");
      out.push(m.title_on ? "</section>" : "</div>");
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
  else (root.UGRender = root.UGRender || {}).description = make;
})(this);
