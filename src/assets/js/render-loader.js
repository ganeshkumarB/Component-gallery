/* UI Gallery · render-loader.js · the loader, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_loader_model.py; the data (base, parts) comes from
   that file through the page. tools/check.py runs both over every look, kind, progress, size, label, state,
   content case, edge case and part combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function make(D) {
    function render(look, m0, uid) {
      var m = Object.assign({}, D.base, m0); uid = uid || "upload";
      var c = "loader-" + look.id;
      var kind = m.kind || "bar";
      var known = !m.indeterminate;
      var state = m.state || "";
      var running = state !== "done" && state !== "error";
      var v = (state === "done" || (!known && !running)) ? 100 : m.value;
      var mods = " " + c + "--" + kind;
      if (!known && running) mods += " " + c + "--indeterminate";
      if (m.size && m.size !== "m") mods += " " + c + "--" + m.size;
      if (m.quiet) mods += " " + c + "--quiet";
      if (state) mods += " " + c + "--" + state;
      var attrs = ['class="' + c + mods + '"'];
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      var showV = known || state === "done";
      var text = '<span class="' + c + '__label" id="' + uid + '-label">' + esc(m.label) + "</span>";
      if (m.value_on && showV) text += '<span class="' + c + '__value" aria-hidden="true">' + v + "%</span>";
      var t = ['class="' + c + '__track"', 'role="progressbar"', 'aria-labelledby="' + uid + '-label"'];
      if (showV) t.push('aria-valuenow="' + v + '"', 'aria-valuemin="0"', 'aria-valuemax="100"', 'style="--_v: ' + v + '"');
      var fill = kind === "bar" ? '<span class="' + c + '__fill"></span>' : "";
      var out = ['  <span class="' + c + '__text">' + text + "</span>", "  <span " + t.join(" ") + ">" + fill + "</span>"];
      if (m.cancel_on && running) out.push('  <button class="' + c + '__cancel" type="button">' + esc(m.cancel) + "</button>");
      var msg = state === "slow" ? m.slow : ((state === "done" || state === "error") ? m[state] : "");
      out.push('  <span class="' + c + '__status" role="status">' + esc(msg) + "</span>");
      return "<div " + attrs.join(" ") + ">\n" + out.join("\n") + "\n</div>";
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
  else (root.UGRender = root.UGRender || {}).loader = make;
})(this);
