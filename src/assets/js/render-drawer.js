/* UI Gallery · render-drawer.js · the drawer, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_drawer_model.py; the data (base, icons, parts)
   comes from that file through the page. tools/check.py runs both over every look, view, side, size, state,
   content case, edge case and part combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function make(D) {
    function icon(name, size, cls) {
      return D.svg.replace("{cls}", cls ? ' class="' + cls + '"' : "").replace(/\{s\}/g, String(size || 16)).replace("{p}", D.icons[name]);
    }

    function render(look, m0, uid) {
      var m = Object.assign({}, D.base, m0); uid = uid || "invoice";
      var c = "drawer-" + look.id;
      var busy = !!m.saving, loading = !!m.loading, err = !!m.error, dirty = !!m.dirty;
      var details = m.view === "details";
      var mods = "";
      if (m.side === "start" || m.side === "bottom") mods += " " + c + "--" + m.side;
      if (m.size && m.size !== "m") mods += " " + c + "--" + m.size;
      if (busy) mods += " " + c + "--busy";
      var attrs = ['class="' + c + mods + '"', 'aria-labelledby="' + uid + '-title"'];
      if (m.meta_on) attrs.push('aria-describedby="' + uid + '-meta"');
      if (busy || loading) attrs.push('aria-busy="true"');
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      var dis = busy ? " disabled" : "";
      var out = ["<dialog " + attrs.join(" ") + ">", '  <form class="' + c + '__form" method="dialog">'];
      if (m.side === "bottom") out.push('    <span class="' + c + '__handle" aria-hidden="true"></span>');
      var head = '<div class="' + c + '__heading"><h2 class="' + c + '__title" id="' + uid + '-title">' + esc(m.title) + "</h2>";
      if (m.meta_on) head += '<p class="' + c + '__meta" id="' + uid + '-meta">' + esc(m.meta) + "</p>";
      head += "</div>";
      if (m.nav) {
        head += '<div class="' + c + '__nav"><button class="' + c + '__step" type="button" aria-label="' + esc(m.prev) + '"' + dis + ">" + icon("up", 18) + "</button>" +
          '<button class="' + c + '__step" type="button" aria-label="' + esc(m.next) + '"' + dis + ">" + icon("down", 18) + "</button></div>";
      }
      head += '<button class="' + c + '__close" type="submit" value="cancel" formnovalidate aria-label="' + esc(m.close_label) + '"' +
        dis + (details ? " autofocus" : "") + ">" + icon("x", 18) + "</button>";
      out.push('    <div class="' + c + '__header">' + head + "</div>");
      out.push('    <div class="' + c + '__body">');
      if (loading) {
        out.push('      <div class="' + c + '__skeleton" aria-hidden="true"><span></span><span></span><span></span></div>');
        out.push('      <p class="' + c + '__sr" role="status">' + esc(m.loading_text) + "</p>");
      } else {
        if (err) out.push('      <p class="' + c + '__alert" role="alert">' + icon("alert", 16) + esc(m.error_text) + "</p>");
        if (details) {
          var rows = ["customer", "amount", "status"].map(function (k) {
            return '<div class="' + c + '__row"><dt>' + esc(m[k + "_label"]) + "</dt><dd>" + esc(m[k]) + "</dd></div>";
          }).join("");
          out.push('      <dl class="' + c + '__list">' + rows + "</dl>");
        } else {
          var auto = busy ? "" : " autofocus";
          out.push('      <div class="' + c + '__field"><label class="' + c + '__label" for="' + uid + '-customer">' + esc(m.customer_label) + "</label>" +
            '<input class="' + c + '__input" id="' + uid + '-customer" type="text" value="' + esc(m.customer) + '" autocomplete="organization"' + dis + auto + "></div>");
          out.push('      <div class="' + c + '__field"><label class="' + c + '__label" for="' + uid + '-amount">' + esc(m.amount_label) + "</label>" +
            '<input class="' + c + '__input" id="' + uid + '-amount" type="text" inputmode="decimal" value="' + esc(m.amount) + '"' + dis + "></div>");
          out.push('      <div class="' + c + '__field"><label class="' + c + '__label" for="' + uid + '-notes">' + esc(m.notes_label) + "</label>" +
            '<textarea class="' + c + "__input " + c + '__input--area" id="' + uid + '-notes" rows="3"' + dis + ">" + esc(m.notes) + "</textarea></div>");
        }
      }
      out.push("    </div>");
      if (!details) {
        var foot = "";
        if (dirty && !busy) foot += '<p class="' + c + '__note"><span class="' + c + '__dot" aria-hidden="true"></span>' + esc(m.dirty_text) + "</p>";
        foot += '<button class="' + c + '__btn" type="submit" value="cancel" formnovalidate' + dis + ">" + esc(m.cancel) + "</button>";
        if (busy) {
          foot += '<button class="' + c + "__btn " + c + '__btn--primary" type="submit" value="save" disabled><span class="' + c + '__spin" aria-hidden="true"></span>' + esc(m.busy) + "</button>";
        } else {
          foot += '<button class="' + c + "__btn " + c + '__btn--primary" type="submit" value="save"' + (loading ? " disabled" : "") + ">" + esc(m.primary) + "</button>";
        }
        out.push('    <div class="' + c + '__footer">' + foot + "</div>");
        if (busy) out.push('    <p class="' + c + '__sr" role="status">' + esc(m.busy) + "</p>");
      }
      out.push("  </form>", "</dialog>");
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
  else (root.UGRender = root.UGRender || {}).drawer = make;
})(this);
