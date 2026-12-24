/* UI Gallery · render-signature.js · signature pads, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_signature_model.py; the data (base, parts, looks)
   comes from that file through the page. tools/check.py runs both over every look, state, content case, edge case,
   part and control combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }

  function make(D) {
    function render(look, m0, uid) {
      uid = uid || "sig";
      var m = Object.assign({}, D.base, look.m || {}, m0);
      var c = "sig-" + look.id;
      var state = String(m.state || ""), ways = String(m.ways);
      var draw = ways !== "type", typ = ways !== "draw";
      var mode = draw && typ ? String(m.mode) : draw ? "draw" : "type";
      var off = state === "disabled", bad = state === "error";
      var dis = off ? " disabled" : "";
      var strokes = draw ? m.strokes : [];
      var told = 'aria-describedby="' + uid + "-error " + uid + '-hint"';
      var attrs = ['class="' + c + '"'];
      if (m.lang) attrs.push('lang="' + m.lang + '"');
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      if (!m.nojs) attrs.push('data-ug="signature"');
      if (draw) attrs.push('data-start="' + mode + '"');
      if (state === "drawing" || state === "signed" || state === "error") attrs.push('data-state="' + state + '"');
      if (off) attrs.push('aria-disabled="true"');
      attrs.push('aria-labelledby="' + uid + '-title"');
      var terms = m.terms_on && m.terms;
      if (terms) attrs.push('aria-describedby="' + uid + '-terms"');
      attrs.push('action="' + esc(m.action) + '" method="post"');
      var out = ["<form " + attrs.join(" ") + ">"];
      out.push('  <div class="' + c + '__head">');
      out.push('    <h3 class="' + c + '__title" id="' + uid + '-title">' + esc(m.title) + "</h3>");
      if (draw && typ) {
        out.push('    <fieldset class="' + c + '__modes" aria-describedby="' + uid + '-hint"><legend class="' + c + '__legend">' + esc(m.modes_label) + "</legend>");
        out.push('      <label class="' + c + '__mode"><input class="' + c + '__pick" type="radio" name="' + uid + '-mode" value="draw" disabled><span class="' + c + '__mode-name">' + esc(m.draw) + "</span></label>");
        out.push('      <label class="' + c + '__mode"><input class="' + c + '__pick" type="radio" name="' + uid + '-mode" value="type" checked' + dis + '><span class="' + c + '__mode-name">' + esc(m.type) + "</span></label>");
        out.push("    </fieldset>");
      }
      out.push("  </div>");
      if (terms) out.push('  <p class="' + c + '__terms" id="' + uid + '-terms">' + esc(m.terms) + "</p>");
      out.push('  <div class="' + c + '__pad">');
      if (draw) {
        var paths = strokes.map(function (d) { return '<path class="' + c + '__stroke" d="' + esc(d) + '"/>'; }).join("");
        out.push('    <div class="' + c + '__draw" hidden>');
        out.push('      <svg class="' + c + '__surface" viewBox="0 0 ' + esc(m.box) + '" role="img" aria-label="' + esc(strokes.length ? m.pad_drawn : m.pad_empty) + '" data-empty="' + esc(m.pad_empty) + '" data-drawn="' + esc(m.pad_drawn) + '" ' +
                 told + ' tabindex="-1" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">' + paths + "</svg>");
        out.push('      <span class="' + c + '__cue" aria-hidden="true">' + esc(m.cue) + "</span>");
        out.push("    </div>");
      }
      if (typ) {
        var value = m.value ? ' value="' + esc(m.value) + '"' : "";
        var invalid = bad && mode === "type" ? ' aria-invalid="true"' : "";
        out.push('    <label class="' + c + '__typed"><span class="' + c + '__label">' + esc(m.field_label) + '</span><input class="' + c + '__input" type="text" name="signature"' + value + ' autocomplete="' + esc(m.autocomplete) + '" ' +
                 'autocapitalize="' + esc(m.caps) + '" spellcheck="false" required ' + told + invalid + dis + "></label>");
      }
      out.push('    <span class="' + c + '__line" aria-hidden="true">×</span>');
      out.push("  </div>");
      if (m.who_on && (m.name || m.date)) {
        var name = m.name ? '<span class="' + c + '__name">' + esc(m.name) + "</span>" : "";
        var date = m.date ? '<time class="' + c + '__date" datetime="' + esc(m.datetime) + '">' + esc(m.date) + "</time>" : "";
        out.push('  <p class="' + c + '__who">' + name + date + "</p>");
      }
      var shown = off ? m.locked : !draw ? m.hint_type : typ ? m.hint_off : m.hint_none;
      var words = function (a, b) {
        return (draw ? ' data-draw="' + esc(m[a]) + '"' : "") + (typ ? ' data-type="' + esc(m[b]) + '"' : "");
      };
      out.push('  <p class="' + c + '__hint" id="' + uid + '-hint"' + words("hint_draw", "hint_type") + ">" + esc(shown) + "</p>");
      var wrong = bad ? (mode === "draw" ? m.error_draw : m.error_type) : "";
      out.push('  <p class="' + c + '__error" id="' + uid + '-error"' + words("error_draw", "error_type") + (bad ? "" : " hidden") + ">" + esc(wrong) + "</p>");
      out.push('  <div class="' + c + '__acts">');
      if (draw) out.push('    <button class="' + c + '__undo" type="button" hidden' + dis + ">" + esc(m.undo) + "</button>");
      out.push('    <button class="' + c + '__clear" type="button" hidden' + dis + ">" + esc(m.clear) + "</button>");
      out.push('    <button class="' + c + '__adopt" type="submit"' + dis + ">" + esc(m.adopt) + "</button>");
      out.push("  </div>");
      if (draw) out.push('  <input class="' + c + '__store" type="hidden" name="strokes" value="">');
      out.push('  <p class="' + c + '__status" role="status" data-added="' + esc(m.s_added) + '" data-undone="' + esc(m.s_undone) + '" data-cleared="' + esc(m.s_cleared) + '" data-restored="' + esc(m.s_restored) + '">' +
               (state === "signed" ? esc(m.s_added) : "") + "</p>");
      out.push("</form>");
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
  else (root.UGRender = root.UGRender || {}).signature = make;
})(this);
