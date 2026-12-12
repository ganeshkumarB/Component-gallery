/* UI Gallery · render-bulk.js · the bulk action bar, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_bulk_model.py; the data (base, icons, parts)
   comes from that file through the page. tools/check.py runs both over every look, placement, size, state,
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
    function sub(s, m) {
      return s.split("{n}").join(m.n).split("{total}").join(m.total);
    }
    function render(look, m0, uid) {
      var m = Object.assign({}, D.base, m0);
      uid = uid || "bulk";
      var c = "bulk-" + look.id;
      var mods = "";
      if (m.floating) mods += " " + c + "--floating";
      if (m.size && m.size !== "m") mods += " " + c + "--" + m.size;
      if (m.all) mods += " " + c + "--all";
      var attrs = ['class="' + c + mods + '"', 'role="group"', 'aria-label="' + esc(m.label) + '"'];
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      var out = ["<div " + attrs.join(" ") + ">"];
      var count;
      if (m.busy) count = sub(m.working, m);
      else if (m.all) count = sub(m.all_selected, m);
      else count = sub(m.selected, m);
      out.push('  <p class="' + c + '__count" role="status">' + esc(count) + "</p>");
      if (m.all_on && !m.all) out.push('  <button class="' + c + '__all" type="button">' + esc(sub(m.select_all, m)) + "</button>");
      out.push('  <div class="' + c + '__actions">');
      m.actions.forEach(function (a, i) {
        var aid = a[0], label = a[1];
        var icon = m.icons ? svg(c + "__icon", 16, D.icons[aid]) : "";
        if (i === 0 && m.busy) {
          out.push('    <button class="' + c + '__action" type="button" disabled><span class="' + c + '__spin" aria-hidden="true"></span>' + esc(m.busy_label) + "</button>");
        } else if (aid === "archive" && m.archive_off) {
          var why = m.why_on ? ' aria-describedby="' + uid + '-why"' : "";
          out.push('    <button class="' + c + '__action" type="button" aria-disabled="true"' + why + ">" + icon + esc(label) + "</button>");
        } else {
          out.push('    <button class="' + c + '__action" type="button">' + icon + esc(label) + "</button>");
        }
      });
      if (m.more_on) out.push('    <button class="' + c + "__action " + c + '__more" type="button" aria-haspopup="menu" aria-expanded="false">' + esc(m.more) + svg(c + "__icon", 16, D.icons.more) + "</button>");
      if (m.delete_on) {
        var dicon = m.icons ? svg(c + "__icon", 16, D.icons["delete"]) : "";
        out.push('    <span class="' + c + '__sep" aria-hidden="true"></span><button class="' + c + "__action " + c + '__danger" type="button">' + dicon + esc(m["delete"]) + "</button>");
      }
      out.push("  </div>");
      if (m.archive_off && m.why_on) out.push('  <span class="' + c + '__why" id="' + uid + '-why">' + esc(m.why) + "</span>");
      if (m.clear_on) out.push('  <button class="' + c + '__clear" type="button" aria-label="' + esc(m.clear) + '">' + svg(c + "__icon", 16, D.icons.x) + "</button>");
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
  else (root.UGRender = root.UGRender || {}).bulk = make;
})(this);
