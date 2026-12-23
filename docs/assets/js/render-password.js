/* UI Gallery · render-password.js · password strength, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_password_model.py; the data (base, rule sets, the short
   list of common passwords, icons, parts, looks) comes from that file through the page. tools/check.py runs both
   over every look, state, content case, edge case, part and control combination and fails the build if one
   character differs. The level only counts the listed rules: there is no scoring here either. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function sub(s, k, v) { return String(s).split(k).join(String(v)); }
  function make(D) {
    function met(kind, arg, v) {
      if (kind === "length") return Array.from(v).length >= arg;
      if (kind === "mix") return /\p{L}/u.test(v) && /\p{Nd}/u.test(v);
      return D.common.indexOf(v.trim().toLowerCase()) < 0;
    }
    function level(n, total) { return n === total ? 2 : n && n === total - 1 ? 1 : 0; }

    function render(look, m0, uid) {
      var m = Object.assign({}, D.base, m0); uid = uid || "new-password";
      var c = "pw-" + look.id;
      var off = !!m.disabled, nojs = !!m.nojs, shown = !!m.shown;
      var v = m.value || "";
      var rules = D.rulesets[m.ruleset || "standard"];
      var texts = rules.map(function (r) { return sub(m.rule_texts[r[0]], "{n}", r[1]); });
      var rated = !!v && !nojs;
      var oks = rules.map(function (r) { return rated && met(r[0], r[1], v); });
      var n = oks.filter(Boolean).length, total = rules.length;
      var lv = rated ? level(n, total) : -1;
      var unmet = texts.filter(function (t, i) { return !oks[i]; });
      var err = m.error && rated && unmet.length ? sub(m.error_text, "{rules}", unmet.join(m.sep)) : "";
      var hint = m.show_hint ? (m.hint != null ? m.hint : m.hints[m.ruleset || "standard"]) : "";
      var kind = shown ? "text" : "password";
      var dis = off ? " disabled" : "";
      var attrs = ['class="' + c + '"'];
      if (m.lang) attrs.push('lang="' + m.lang + '"');
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      if (!nojs) attrs.push('data-ug="password"');
      attrs.push('data-levels="' + esc(m.levels.join("|")) + '"');
      var out = ["<div " + attrs.join(" ") + ">",
                 '  <label class="' + c + '__label" for="' + uid + '">' + esc(m.label) + "</label>"];
      if (hint) out.push('  <p class="' + c + '__hint" id="' + uid + '-hint">' + esc(hint) + "</p>");
      var f = ['class="' + c + '__field"', 'id="' + uid + '"', 'name="new-password"', 'type="' + kind + '"'];
      if (v) f.push('value="' + esc(v) + '"');
      f.push('autocomplete="new-password"');
      rules.forEach(function (r) { if (r[0] === "length") f.push('minlength="' + r[1] + '"'); });
      f.push("required", 'spellcheck="false"', 'autocapitalize="none"',
             'aria-describedby="' + uid + "-err" + (hint ? " " + uid + "-hint" : "") + " " + uid + '-rules"', 'data-error="' + esc(m.error_text) + '"');
      if (err) f.push('aria-invalid="true"');
      if (off) f.push("disabled");
      out.push('  <div class="' + c + '__control">');
      out.push("    <input " + f.join(" ") + ">");
      if (m.show_toggle) {
        out.push('    <button class="' + c + '__toggle" type="button" aria-controls="' + uid + '" data-show="' + esc(m.show) + '" data-hide="' + esc(m.hide) + '" ' +
                 'data-shown-text="' + esc(m.shown_text) + '" data-hidden-text="' + esc(m.hidden_text) + '"' + dis + ">" +
                 '<span class="' + c + '__verb">' + esc(shown ? m.hide : m.show) + '</span><span class="' + c + '__sr">' + esc(m.toggle_sr) + "</span></button>");
      }
      out.push("  </div>");
      if (m.show_meter) {
        var segs = "";
        for (var i = 0; i < total; i++) segs += '<span class="' + c + '__seg"' + (i < n ? " data-on" : "") + "></span>";
        var word = lv >= 0 ? m.levels[lv] : "";
        var count = sub(sub(m.count_text, "{n}", n), "{total}", total);
        out.push('  <div class="' + c + '__strength"' + (lv >= 0 ? ' data-level="' + ["weak", "fair", "strong"][lv] + '"' : "") + ">",
                 '    <div class="' + c + '__meter" aria-hidden="true">' + segs + "</div>",
                 '    <p class="' + c + '__level" data-text="' + esc(m.count_text) + '"><span class="' + c + '__cap">' + esc(m.strength_label) + "</span>" +
                 '<span class="' + c + '__word">' + esc(word) + '</span><span class="' + c + '__count">' + esc(count) + "</span></p>",
                 "  </div>");
      }
      out.push('  <p class="' + c + '__err" id="' + uid + '-err"' + (err ? "" : " hidden") + ">" + D.icons.alert + "<span>" + esc(err) + "</span></p>");
      if (m.show_caps) out.push('  <p class="' + c + '__caps"' + (m.caps && !nojs ? "" : " hidden") + ">" + D.icons.caps + "<span>" + esc(m.caps_text) + "</span></p>");
      out.push('  <p class="' + c + '__space"' + (rated && v !== v.trim() ? "" : " hidden") + ">" + D.icons.info + "<span>" + esc(m.space_text) + "</span></p>");
      out.push('  <ul class="' + c + '__rules" id="' + uid + '-rules" data-met-text="' + esc(m.met_text) + '" data-unmet-text="' + esc(m.unmet_text) + '" data-sep="' + esc(m.sep) + '">');
      rules.forEach(function (r, j) {
        var ok = oks[j];
        var state = rated ? ' data-state="' + (ok ? "met" : "unmet") + '"' : "";
        var said = rated ? (ok ? m.met_text : m.unmet_text) : "";
        out.push('    <li class="' + c + '__rule" data-rule="' + r[0] + '"' + (r[0] === "length" ? ' data-min="' + r[1] + '"' : "") + state + ">" +
                 '<span class="' + c + '__mark" aria-hidden="true"></span><span class="' + c + '__text">' + esc(texts[j]) + '</span><span class="' + c + '__sr">' + esc(said) + "</span></li>");
      });
      out.push("  </ul>");
      if (m.show_confirm) {
        var cv = m.confirm_value != null ? m.confirm_value : v;
        var same = !!cv && cv === v;
        var bad = !!cv && !same && !!m.confirm_error && !nojs;
        var g = ['class="' + c + '__confirm"', 'id="' + uid + '-confirm"', 'name="confirm-password"', 'type="' + kind + '"'];
        if (cv) g.push('value="' + esc(cv) + '"');
        g.push('autocomplete="new-password"', 'spellcheck="false"', 'autocapitalize="none"', 'aria-describedby="' + uid + '-match"');
        if (bad) g.push('aria-invalid="true"');
        if (off) g.push("disabled");
        var st = same && !nojs ? "match" : bad ? "mismatch" : "";
        out.push('  <label class="' + c + '__label" for="' + uid + '-confirm">' + esc(m.confirm_label) + "</label>",
                 '  <div class="' + c + '__control">',
                 "    <input " + g.join(" ") + ">",
                 "  </div>",
                 '  <p class="' + c + '__match" id="' + uid + '-match" data-match="' + esc(m.match_text) + '" data-mismatch="' + esc(m.mismatch_text) + '"' +
                 (st ? ' data-state="' + st + '"' : "") + "><span>" + esc(st === "match" ? m.match_text : st ? m.mismatch_text : "") + "</span></p>");
      }
      out.push('  <p class="' + c + '__live" role="status" data-text="' + esc(m.live_text) + '" data-need="' + esc(m.need_text) + '"></p>');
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
  else (root.UGRender = root.UGRender || {}).password = make;
})(this);
