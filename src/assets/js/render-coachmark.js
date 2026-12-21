/* UI Gallery · render-coachmark.js · coachmarks, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_coachmark_model.py; the data (base, media, parts, looks)
   comes from that file through the page. tools/check.py runs both over every look, state, content case, edge case,
   part and control combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function sub(s, k, v) { return String(s).split(k).join(String(v)); }
  function make(D) {
    function render(look, m0, uid) {
      var m = Object.assign({}, D.base, look.m || {}, m0); uid = uid || "coach";
      var c = "coach-" + look.id;
      var single = !!m.single, closed = !!m.closed;
      var tips = single ? [m.single_tip] : m.steps;
      var live = tips.filter(function (s) { return s.tour !== m.missing; });
      var n = live.length;
      var cur = single ? 0 : Math.min(Math.max(m.step, 1), n) - 1;
      var on = live[cur], last = cur === n - 1;
      var mods = "";
      ["dim", "sheet", "scroll"].forEach(function (k) { if (m[k]) mods += " " + c + "--" + k; });
      var attrs = ['class="' + c + mods + '"', 'data-ug="coachmark"'];
      if (!single) attrs.push('data-coach-count="' + esc(m.count_text) + '"');
      if (m.again) attrs.push('data-coach-id="' + esc(m.tour_id) + '"');
      if (m.lang) attrs.push('lang="' + m.lang + '"');
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      var out = ["<div " + attrs.join(" ") + ">", '  <div class="' + c + '__page">'];
      var beacon = closed || !!m.beacon;
      m.steps.forEach(function (s, i) {
        if (s.tour === m.missing) return;
        var cls = c + "__item" + (s.tour === m.primary ? " " + c + "__item--primary" : "");
        var hit = s.tour === on.tour;
        var a = hit && !closed ? " data-coach-on" : "";
        out.push('    <button class="' + cls + '" type="button" data-tour="' + esc(s.tour) + '"' + a + ">" + esc(s.label) + "</button>");
        if (hit && beacon) {
          var name = sub(m.show_text, "{title}", on.title);
          out.push('    <button class="' + c + '__beacon" type="button" data-coach="open" aria-label="' + esc(name) + '" aria-expanded="' + (closed ? "false" : "true") + '" ' +
                   'aria-controls="' + uid + '-tip"><span class="' + c + '__pulse" aria-hidden="true"></span></button>');
        }
        if (m.scroll && i === 0) {
          m.views.forEach(function (v) { out.push('    <button class="' + c + '__item" type="button">' + esc(v) + "</button>"); });
        }
      });
      out.push("  </div>");
      var ta = ['class="' + c + '__tip"', 'id="' + uid + '-tip"', 'aria-labelledby="' + uid + "-t" + (tips.indexOf(on) + 1) + '"', closed ? "hidden" : "open"];
      out.push("  <dialog " + ta.join(" ") + ">");
      if (m.arrow) out.push('    <span class="' + c + '__arrow" aria-hidden="true"></span>');
      out.push('    <form class="' + c + '__form" method="dialog">');
      if (m.dots && !single) {
        var dots = "";
        for (var i = 0; i < n; i++) dots += i === cur ? "<span data-on></span>" : "<span></span>";
        out.push('      <span class="' + c + '__dots" aria-hidden="true">' + dots + "</span>");
      }
      if (m.media) out.push("      " + sub(D.media, "{c}", c));
      var pos = 0;
      tips.forEach(function (s, k) {
        var ok = s.tour !== m.missing;
        if (ok) pos += 1;
        var hid = s === on ? "" : " hidden";
        out.push('      <section class="' + c + '__step" data-coach-target="[data-tour=' + esc(s.tour) + ']"' + hid + ">");
        var count = "";
        if (!single) {
          var num = ok ? pos : k + 1;
          count = '<span class="' + c + '__count">' + esc(sub(sub(m.count_text, "{n}", num), "{total}", n)) + "</span> ";
        }
        out.push('        <h2 class="' + c + '__title" id="' + uid + "-t" + (k + 1) + '" tabindex="-1">' + count + '<span class="' + c + '__name">' + esc(s.title) + "</span></h2>");
        out.push('        <p class="' + c + '__body">' + esc(s.body) + "</p>");
        out.push("      </section>");
      });
      if (m.again) out.push('      <label class="' + c + '__again"><input class="' + c + '__check" type="checkbox" name="coach-off" value="1"><span>' + esc(m.again_label) + "</span></label>");
      out.push('      <div class="' + c + '__foot">');
      if (!single) {
        out.push('        <button class="' + c + '__skip" type="submit" value="skip"' + (last ? " hidden" : "") + ">" + esc(m.skip_label) + "</button>");
        out.push('        <button class="' + c + '__back" type="button" data-coach="back"' + (cur === 0 ? " hidden" : "") + ">" + esc(m.back_label) + "</button>");
        out.push('        <button class="' + c + '__next" type="button" data-coach="next"' + (last ? " hidden" : "") + ">" + esc(m.next_label) + "</button>");
      }
      var done = single ? m.got_label : m.done_label;
      out.push('        <button class="' + c + '__done" type="submit" value="done"' + (last ? "" : " hidden") + ">" + esc(done) + "</button>");
      out.push("      </div>", "    </form>", "  </dialog>", "</div>");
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
  else (root.UGRender = root.UGRender || {}).coachmark = make;
})(this);
