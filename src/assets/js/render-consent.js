/* UI Gallery · render-consent.js · cookie consent, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_consent_model.py; the data (base, icons, parts, looks)
   comes from that file through the page. tools/check.py runs both over every look, state, content case, edge case,
   part and control combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function sub(s, k, v) { return String(s).split(k).join(String(v)); }
  function make(D) {
    function icon(name, cls, size) {
      return sub(sub(sub(D.svg, "{c}", cls ? ' class="' + cls + '"' : ""), "{s}", String(size || 16)), "{p}", D.icons[name]);
    }

    function render(look, m0, uid) {
      uid = uid || "cookies";
      var m = Object.assign({}, D.base, look.m || {}, m0);
      var c = "consent-" + look.id;
      var saved = m.state === "saved";
      var keys = m.cats.map(function (x) { return x[0]; });
      var on;
      if (saved && m.choice === "accept") on = keys;
      else if (saved && m.choice === "reject") on = [];
      else on = keys.filter(function (k) { return m.on.indexOf(k) > -1; });
      var attrs = ['class="' + c + (look.at || "") + '"'];
      attrs.push(m.title_on ? 'aria-labelledby="' + uid + '-title"' : 'aria-label="' + esc(m.title) + '"');
      if (m.lang) attrs.push('lang="' + m.lang + '"');
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      if (!m.nojs) attrs.push('data-ug="consent"');
      if (m.inline) attrs.push('data-consent-prefs="inline"');
      if (saved) attrs.push('data-state="saved"');
      var tag = look.tag || "section";
      var out = ["<" + tag + " " + attrs.join(" ") + ">"];
      out.push('  <form class="' + c + '__form" method="post" action="' + esc(m.action) + '">');
      out.push('    <div class="' + c + '__copy">');
      if (m.title_on) out.push('      <h2 class="' + c + '__title" id="' + uid + '-title">' + esc(m.title) + "</h2>");
      out.push('      <p class="' + c + '__text">' + esc(m.compact ? m.brief : m.text) + "</p>");
      out.push("    </div>");
      out.push('    <div class="' + c + '__acts">');
      out.push('      <button class="' + c + '__btn" type="submit" name="consent" value="reject">' + esc(m.reject) + "</button>");
      out.push('      <button class="' + c + '__btn" type="submit" name="consent" value="accept">' + esc(m.accept) + "</button>");
      out.push("    </div>");
      out.push("  </form>");
      if (m.prefs_on) {
        out.push('  <details class="' + c + '__fold"' + (m.open && !saved ? " open" : "") + ">");
        out.push('    <summary class="' + c + '__toggle">' + esc(m.choose) + icon("chev", c + "__chev") + "</summary>");
        out.push('    <dialog class="' + c + '__prefs" open aria-labelledby="' + uid + '-prefs">');
        out.push('      <form class="' + c + '__pform" method="post" action="' + esc(m.action) + '">');
        out.push('        <h3 class="' + c + '__ptitle" id="' + uid + '-prefs">' + esc(m.prefs_title) + "</h3>");
        var scroll = keys.length > 3;
        if (scroll) out.push('        <div class="' + c + '__scroll" role="group" aria-label="' + esc(m.cats_label) + '" tabindex="0">');
        out.push('        <ul class="' + c + '__cats">');
        out.push('          <li class="' + c + '__cat">');
        out.push('            <p class="' + c + "__row " + c + '__row--fixed"><span class="' + c + '__name">' + esc(m.necessary) + '</span><span class="' + c + '__always">' + esc(m.always) + "</span></p>");
        if (m.desc_on) out.push('            <p class="' + c + '__desc">' + esc(m.necessary_text) + "</p>");
        out.push("          </li>");
        m.cats.forEach(function (x) {
          var key = x[0], name = x[1], text = x[2];
          var by = m.desc_on ? ' aria-describedby="' + uid + "-" + key + '"' : "";
          out.push('          <li class="' + c + '__cat">');
          out.push('            <label class="' + c + '__row"><span class="' + c + '__name">' + esc(name) + '</span><input class="' + c + '__input" type="checkbox" role="switch" name="cookies" value="' + esc(key) + '"' + by +
                   (on.indexOf(key) > -1 ? " checked" : "") + '><span class="' + c + '__track" aria-hidden="true"><span class="' + c + '__thumb"></span></span></label>');
          if (m.desc_on) out.push('            <p class="' + c + '__desc" id="' + uid + "-" + key + '">' + esc(text) + "</p>");
          out.push("          </li>");
        });
        out.push("        </ul>");
        if (scroll) out.push("        </div>");
        out.push('        <div class="' + c + '__pacts">');
        out.push('          <button class="' + c + '__save" type="submit" name="consent" value="custom">' + esc(m.save) + "</button>");
        out.push('          <button class="' + c + '__cancel" type="button" hidden>' + esc(m.cancel) + "</button>");
        out.push("        </div>");
        out.push("      </form>");
        out.push("    </dialog>");
        out.push("  </details>");
      }
      var said = "";
      if (saved) {
        if (!on.length) said = m.s_reject;
        else if (on.length === keys.length) said = m.s_accept;
        else {
          var names = [m.necessary].concat(m.cats.filter(function (x) { return on.indexOf(x[0]) > -1; }).map(function (x) { return x[1]; }));
          said = sub(m.s_custom, "{list}", names.slice(0, -1).join(", ") + m.list_and + names[names.length - 1]);
        }
      }
      out.push('  <div class="' + c + '__done">');
      out.push("    " + icon("tick", c + "__tick") + '<p class="' + c + '__status" role="status" data-reject="' + esc(m.s_reject) + '" data-accept="' + esc(m.s_accept) + '" ' +
               'data-custom="' + esc(m.s_custom) + '">' + esc(said) + "</p>");
      out.push('    <button class="' + c + '__reopen" type="button"' + (saved ? "" : " hidden") + ">" + esc(m.settings) + "</button>");
      out.push("  </div>");
      out.push("</" + tag + ">");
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
  else (root.UGRender = root.UGRender || {}).consent = make;
})(this);
