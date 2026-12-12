/* UI Gallery · render-code.js · the code input anatomy, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_code_model.py; the data (base, icons, parts) comes
   from that file through the page. tools/check.py runs both over every look, code type, state, content case,
   edge case and part combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function pad(n) { return (n < 10 ? "0" : "") + n; }
  function make(D) {
    function icon(name, size) { return D.svg.replace(/\{s\}/g, String(size || 16)).replace("{p}", D.icons[name]); }

    function render(look, m0, uid) {
      uid = uid || "otp";
      var m = Object.assign({}, D.base, m0);
      var c = "otp-" + look.id;
      var bk = !!m.backup;
      var st = m.status || "";
      var n = bk ? 8 : 6;
      var value;
      if (m.value != null) value = m.value;
      else {
        var full = bk ? m.backup_code : m.code;
        value = ({ partial: full.slice(0, Math.floor(n / 2)), full: full, wrong: bk ? m.backup_wrong : m.wrong })[m.fill || ""] || "";
      }
      var label = bk ? m.backup_label : m.label;
      var hint = (bk ? m.backup_hint : m.hint) || "";
      var bad = st === "error" || st === "expired";
      var said = { verifying: m.verifying, success: m.success_msg, error: m.error, expired: m.expired, locked: m.locked, sent: m.sent };
      var msg = m.msg || (Object.prototype.hasOwnProperty.call(said, st) ? said[st] : "") || hint;
      var msgIcon = bad || st === "locked" ? icon("alert") : st === "success" ? icon("check") : "";
      var mods = bk ? " " + c + "--backup" : "";
      if (st === "verifying" || st === "success") mods += " " + c + "--" + st;
      var dir = m.dir ? ' dir="' + m.dir + '"' : "";
      var a = ['class="' + c + '__field"', 'id="' + uid + '"', 'name="code"', 'type="text"', 'inputmode="' + (bk ? "text" : "numeric") + '"',
        'autocomplete="one-time-code"'];
      if (bk) a.push('autocapitalize="characters"');
      a.push('spellcheck="false"', 'dir="ltr"', 'data-length="' + n + '"');
      if (value) a.push('value="' + esc(value) + '"');
      if (bad) a.push('aria-invalid="true"');
      a.push('aria-describedby="' + uid + '-msg"');
      if (st === "verifying" || st === "success") a.push("readonly");
      if (st === "locked") a.push("disabled");
      var out = ['<div class="' + c + mods + '"' + dir + ' data-ug="code">',
        '  <label class="' + c + '__label" for="' + uid + '">' + esc(label) + "</label>",
        '  <div class="' + c + '__control">',
        "    <input " + a.join(" ") + ">"];
      if (st === "verifying") out.push('    <span class="' + c + '__status"><span class="' + c + '__spin" aria-hidden="true"></span></span>');
      else if (st === "success") out.push('    <span class="' + c + '__status">' + icon("check") + "</span>");
      out.push("  </div>");
      var keep = bad ? ' data-hint="' + esc(hint) + '"' : "";
      out.push('  <p class="' + c + '__msg" id="' + uid + '-msg" aria-live="polite"' + keep + ">" + msgIcon + esc(msg) + "</p>");
      var resend = !!m.resend_on && !bk && st !== "locked" && st !== "success";
      var alt = !!m.alt_on && st !== "success";
      if (resend || alt) {
        var foot = ['<div class="' + c + '__foot">'];
        if (resend) {
          var cd = parseInt(m.cooldown || 0, 10) || 0;
          var b = ['class="' + c + '__resend"', 'type="button"', 'data-action="resend"', 'data-wait="' + esc(m.resend_in) + '"', 'data-ready="' + esc(m.resend) + '"'];
          if (cd) b.push('aria-disabled="true"', 'data-cooldown="' + cd + '"');
          if (m.resend_disabled) b.push("disabled");
          var text = cd ? m.resend_in.replace("{t}", Math.floor(cd / 60) + ":" + pad(cd % 60)) : m.resend;
          foot.push('<span class="' + c + '__ask">' + esc(m.ask) + "</span><button " + b.join(" ") + ">" + esc(text) + "</button>");
        }
        if (alt) foot.push('<button class="' + c + '__alt" type="button">' + esc(bk ? m.alt_backup : m.alt) + "</button>");
        foot.push("</div>");
        out.push("  " + foot.join(""));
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
  else (root.UGRender = root.UGRender || {}).code = make;
})(this);
