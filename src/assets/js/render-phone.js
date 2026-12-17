/* UI Gallery · render-phone.js · the phone input, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_phone_model.py; the data (base, icons, parts)
   comes from that file through the page. tools/check.py runs both over every look, state, content case,
   edge case, panel control and part combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  var DIGITS = "0123456789";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function sub(s, key, val) { return s.split(key).join(val); }
  function digits(s) {
    var out = "";
    for (var i = 0; i < s.length; i++) if (DIGITS.indexOf(s.charAt(i)) > -1) out += s.charAt(i);
    return out;
  }
  function cut(s, n) {
    var out = s;
    while (n > 0 && out) {
      if (DIGITS.indexOf(out.charAt(out.length - 1)) > -1) n -= 1;
      out = out.slice(0, -1);
    }
    return out.replace(/[ \-()]+$/, "");
  }
  function match(x, q) {
    q = q.trim().toLowerCase();
    if (!q) return true;
    var d = q.charAt(0) === "+" ? q.slice(1) : q;
    if (d && digits(d) === d) return x.dial.indexOf(d) === 0;
    return x.name.toLowerCase().indexOf(q) > -1 || q === x.iso.toLowerCase();
  }
  function lens(x) { return x.min === x.max ? String(x.max) : x.min + "–" + x.max; }

  function make(D) {
    function icon(cls, size, name) {
      return D.svg.replace("{cls}", cls).replace(/\{s\}/g, String(size)).replace("{p}", D.icons[name]);
    }

    function flag(iso) { return String(iso || "").toUpperCase().replace(/[A-Z]/g, function (ch) { return String.fromCodePoint(0x1F1E6 + ch.charCodeAt(0) - 65); }); }

    function option(c, uid, x, sel, active) {
      var a = ['class="' + c + "__option" + (x.iso === active ? " " + c + "__option--active" : "") + '"', 'role="option"',
        'id="' + uid + "-" + x.iso.toLowerCase() + '"', 'aria-selected="' + (x.iso === sel ? "true" : "false") + '"',
        'data-iso="' + x.iso + '" data-dial="' + x.dial + '" data-min="' + x.min + '" data-max="' + x.max + '" data-fmt="' + esc(x.fmt) + '"'];
      if (x.trunk) a.push('data-trunk="' + x.trunk + '"');
      if (x.main) a.push("data-main");
      a.push('data-ex="' + esc(x.ex) + '"');
      return "          <div " + a.join(" ") + ">" + icon(c + "__check", 16, "check") + '<span class="' + c + '__flag" aria-hidden="true">' + flag(x.iso) + "</span>" + '<span class="' + c + '__text">' + esc(x.name) + "</span>" +
        '<span class="' + c + '__meta" dir="ltr">+' + x.dial + "</span></div>";
    }

    function render(look, m0, uid) {
      uid = uid || "mobile";
      var m = Object.assign({}, D.base, m0);
      var c = "phone-" + look.id;
      var cs = m.countries;
      var cty = cs.filter(function (x) { return x.iso === m.country; })[0] || cs[0];
      var off = !!m.disabled;
      var ro = !!m.readonly;
      var shut = !m.open || off || ro;
      var q = m.query || "";
      var num = m.number || "";
      if (!num && (m.filled || m.too_short)) num = cty.ex;
      if (m.too_short) num = cut(num, 2);
      var nsn = digits(num);
      if (cty.trunk && nsn.indexOf(cty.trunk) === 0) nsn = nsn.slice(cty.trunk.length);
      var e164 = nsn ? "+" + cty.dial + nsn : "";
      var code = '<bdi dir="ltr">+' + cty.dial + "</bdi>";
      var err;
      if (m.error) err = esc(m.error);
      else if (m.too_short) err = sub(sub(sub(esc(m.short), "{country}", esc(cty.name)), "{len}", '<bdi dir="ltr">' + lens(cty) + "</bdi>"), "{code}", code);
      else err = "";
      var busy = !!m.loading && !err;
      var hint = m.hint || "";
      var saved = "";
      if (m.show_e164 && e164) {
        saved = '<span class="' + c + '__e164">' + sub(esc(m.saved), "{n}", '<bdi class="' + c + '__num" dir="ltr">' + e164 + "</bdi>") + "</span>";
      }
      var hasMsg = !!(err || busy || hint || saved);
      var shown = cs.filter(function (x) { return match(x, q); });
      var active = "";
      if (!shut) active = shown.indexOf(cty) > -1 ? cty.iso : (shown.length ? shown[0].iso : "");
      var mods = m.size && m.size !== "m" ? " " + c + "--" + m.size : "";
      var attrs = ['class="' + c + mods + '"'];
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      attrs.push('data-ug="phone"');
      if (hint) attrs.push('data-hint="' + esc(hint) + '"');
      if (m.show_e164) attrs.push('data-saved="' + esc(m.saved) + '"');
      attrs.push('data-short="' + esc(m.short) + '" data-long="' + esc(m.long) + '" data-empty="' + esc(m.empty) + '" data-switched="' + esc(m.switched) + '"');
      var optHtml = m.optional ? ' <span class="' + c + '__opt">' + esc(m.optional_text) + "</span>" : "";
      var out = ["<div " + attrs.join(" ") + ">",
        '  <div class="' + c + '__row">',
        '    <div class="' + c + '__main">',
        '      <label class="' + c + '__label" for="' + uid + '">' + esc(m.label) + optHtml + "</label>",
        '      <div class="' + c + '__anchor">',
        '        <div class="' + c + '__control" dir="ltr">'];
      var ca = ['class="' + c + '__cc"', 'type="button"', 'role="combobox"', 'id="' + uid + '-cc"', 'aria-label="' + esc(m.country_label) + '"',
        'aria-haspopup="listbox"', 'aria-expanded="' + (shut ? "false" : "true") + '"', 'aria-controls="' + uid + '-list"'];
      if (active) ca.push('aria-activedescendant="' + uid + "-" + active.toLowerCase() + '"');
      if (ro) ca.push('aria-readonly="true"');
      if (off) ca.push("disabled");
      out.push("          <button " + ca.join(" ") + '><span class="' + c + '__flag" aria-hidden="true">' + flag(cty.iso) + "</span>" +
        '<span class="' + c + '__sr">' + esc(cty.name) + ' </span><span class="' + c + '__dial">+' + cty.dial + "</span>" +
        icon(c + "__caret", 16, "caret") + "</button>");
      var fa = ['class="' + c + '__field"', 'type="tel"', 'id="' + uid + '"', 'autocomplete="tel"'];
      if (num) fa.push('value="' + esc(num) + '"');
      fa.push('placeholder="' + esc(cty.ex) + '"');
      if (hasMsg) fa.push('aria-describedby="' + uid + '-msg"');
      if (err || m.invalid) fa.push('aria-invalid="true"');
      if (m.required) fa.push("required");
      if (ro) fa.push("readonly");
      if (off) fa.push("disabled");
      out.push("          <input " + fa.join(" ") + ">");
      if (busy) out.push('          <span class="' + c + '__spin" aria-hidden="true"></span>');
      out.push("        </div>");
      out.push('        <div class="' + c + '__pop"' + (shut ? " hidden" : "") + ">");
      out.push('          <div class="' + c + '__search">' + icon(c + "__glass", 16, "glass") +
        '<input class="' + c + '__find" type="text" role="combobox" aria-label="' + esc(m.search_label) + '" aria-autocomplete="list" aria-expanded="true" aria-controls="' + uid + '-list"' +
        (q ? ' value="' + esc(q) + '"' : "") + ' placeholder="' + esc(m.search_placeholder) + '" autocomplete="off"></div>');
      out.push('          <div class="' + c + '__list" role="listbox" id="' + uid + '-list" aria-label="' + esc(m.country_label) + '" data-none="' + esc(m.none) + '">');
      shown.forEach(function (x) { out.push("  " + option(c, uid, x, cty.iso, active)); });
      out.push("          </div>");
      if (q && !shown.length) out.push('          <p class="' + c + '__note" role="status">' + esc(m.none) + " “" + esc(q) + "”.</p>");
      out.push("        </div>");
      out.push("      </div>");
      out.push("    </div>");
      if (m.extension) {
        var ea = ['class="' + c + "__field " + c + '__ext"', 'type="text"', 'id="' + uid + '-ext"', 'inputmode="numeric"', 'maxlength="6"', 'autocomplete="off"'];
        if (m.ext_value) ea.push('value="' + esc(m.ext_value) + '"');
        if (ro) ea.push("readonly");
        if (off) ea.push("disabled");
        out.push('    <div class="' + c + '__extbox">');
        out.push('      <label class="' + c + '__label" for="' + uid + '-ext">' + esc(m.ext_label) + "</label>");
        out.push('      <div class="' + c + '__control"><input ' + ea.join(" ") + "></div>");
        out.push("    </div>");
      }
      out.push("  </div>");
      if (hasMsg) {
        var body;
        if (err) body = icon(c + "__alert", 14, "alert") + err;
        else if (busy) body = esc(m.loading_text);
        else body = esc(hint) + (hint && saved ? " " + saved : saved);
        out.push('  <p class="' + c + '__msg" id="' + uid + '-msg"' + (busy ? ' role="status"' : "") + ">" + body + "</p>");
      }
      out.push('  <span class="' + c + '__live" role="status"></span>');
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
  else (root.UGRender = root.UGRender || {}).phone = make;
})(this);
