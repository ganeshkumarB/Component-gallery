/* UI Gallery · render-stepper.js · the stepper, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_stepper_model.py; the data (base, icons, parts)
   comes from that file through the page. tools/check.py runs both over every look, orientation, marker, size,
   state, content case, edge case and part combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function fill(tpl, kw) { Object.keys(kw).forEach(function (k) { tpl = tpl.split("{" + k + "}").join(kw[k]); }); return tpl; }
  function make(D) {
    function icon(name, size, cls, width) {
      return D.svg.replace("{cls}", cls ? ' class="' + cls + '"' : "").replace(/\{s\}/g, String(size || 14))
        .replace("{w}", String(width || 2.5)).replace("{p}", D.icons[name]);
    }

    function render(look, m0) {
      var m = Object.assign({}, D.base, m0);
      var c = "step-" + look.id;
      var steps = m.steps, t = steps.length;
      var cur = m.complete ? t + 1 : m.at_start ? 1 : m.current;
      var mods = "";
      if (m.orientation === "vertical") mods += " " + c + "--vertical";
      if (m.marker === "dots") mods += " " + c + "--dots";
      if (m.size && m.size !== "m") mods += " " + c + "--" + m.size;
      var d = m.dir ? ' dir="' + m.dir + '"' : "";
      var out = ['<div class="' + c + mods + '"' + d + ">"];
      if (m.count) {
        var text = cur > t ? m.all_done : fill(m.count_tpl, { n: String(cur), t: String(t) });
        out.push('  <p class="' + c + '__count">' + esc(text) + "</p>");
      }
      out.push('  <ol class="' + c + '__list" aria-label="' + esc(m.aria) + '">');
      steps.forEach(function (s, k) {
        var i = k + 1;
        var state = i < cur ? "done" : i === cur ? "current" : "todo";
        var err = !!m.error && i === cur, busy = !!m.loading && i === cur;
        var cls = c + "__item " + c + "__item--" + state + (err ? " " + c + "__item--error" : "");
        var aria = state === "current" ? ' aria-current="step"' : "";
        var inner;
        if (m.marker === "dots") inner = "";
        else if (busy) inner = '<span class="' + c + '__spinner"></span>';
        else if (err) inner = icon("alert", 14);
        else if (state === "done") inner = icon("check", 14);
        else inner = String(i);
        var txt = '<span class="' + c + '__label">' + esc(s.label) + "</span>";
        if (m.optional && i === m.optional_at) txt += '<span class="' + c + '__optional">' + esc(m.optional_text) + "</span>";
        var sr = err ? m.error_sr : busy ? m.saving_sr : state === "done" ? m.done_sr : "";
        if (sr) txt += '<span class="' + c + '__sr">, ' + esc(sr) + "</span>";
        if (err) txt += '<span class="' + c + '__error">' + esc(m.error_text) + "</span>";
        else if (m.descs) txt += '<span class="' + c + '__desc">' + esc(s.desc) + "</span>";
        var body = '<span class="' + c + '__marker" aria-hidden="true">' + inner + '</span><span class="' + c + '__text">' + txt + "</span>";
        var step = m.links && state === "done"
          ? '<a class="' + c + "__step " + c + '__step--link" href="#' + s.id + '">' + body + "</a>"
          : '<span class="' + c + '__step">' + body + "</span>";
        out.push('    <li class="' + cls + '"' + aria + ">" + step + "</li>");
      });
      out.push("  </ol>", "</div>");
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
  else (root.UGRender = root.UGRender || {}).stepper = make;
})(this);
