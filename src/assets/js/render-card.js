/* UI Gallery · render-card.js · the card, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_card_model.py; the data (base, icons, parts)
   comes from that file through the page. tools/check.py runs both over every look, interaction, layout, density,
   state, content case, edge case and part combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function fill(tpl, kw) { Object.keys(kw).forEach(function (k) { tpl = tpl.split("{" + k + "}").join(kw[k]); }); return tpl; }
  function make(D) {
    function icon(name, size, cls) {
      return D.svg.replace("{cls}", cls ? ' class="' + cls + '"' : "").replace(/\{s\}/g, String(size || 16)).replace("{p}", D.icons[name]);
    }

    function render(look, m0, uid) {
      var m = Object.assign({}, D.base, m0); uid = uid || "project";
      var c = "card-" + look.id;
      var off = !!m.disabled, inter = m.interaction, busy = !!m.loading, err = !!m.error;
      var link = inter === "link" && !off && !busy && !err;
      var pick = inter === "select" && !busy && !err;
      var mods = "";
      if (link) mods += " " + c + "--link";
      if (pick && !off) mods += " " + c + "--select";
      if (m.layout === "horizontal") mods += " " + c + "--horizontal";
      if (m.size && m.size !== "m") mods += " " + c + "--" + m.size;
      if (off) mods += " " + c + "--disabled";
      if (busy) mods += " " + c + "--loading";
      if (err) mods += " " + c + "--error";
      var attrs = ['class="' + c + mods + '"'];
      if (!busy) attrs.push('aria-labelledby="' + uid + '-title"');
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      var out = ["<article " + attrs.join(" ") + ">"];
      if (m.media) out.push('  <div class="' + c + "__media" + (busy ? " " + c + "__media--skel" : "") + '" aria-hidden="true"></div>');
      out.push(busy ? '  <div class="' + c + '__body" aria-busy="true">' : '  <div class="' + c + '__body">');
      if (busy) {
        out.push('    <span class="' + c + "__skel " + c + '__skel--title" aria-hidden="true"></span>',
          '    <span class="' + c + '__skel" aria-hidden="true"></span>',
          '    <span class="' + c + "__skel " + c + '__skel--short" aria-hidden="true"></span>',
          "  </div>",
          '  <span class="' + c + '__sr" role="status">' + esc(m.loading_text) + "</span>", "</article>");
        return out.join("\n");
      }
      if (err) {
        out.push('    <div class="' + c + '__header">' + icon("alert", 18, c + "__alert") + '<h3 class="' + c + '__title" id="' + uid + '-title">' + esc(m.error_title) + "</h3></div>",
          '    <p class="' + c + '__text">' + esc(m.error_text) + "</p>",
          "  </div>",
          '  <div class="' + c + '__footer"><button class="' + c + '__btn" type="button">' + esc(m.retry) + "</button></div>",
          "</article>");
        return out.join("\n");
      }
      var check = pick ? '<input class="' + c + '__check" type="checkbox" id="' + uid + '-check"' + (m.selected ? " checked" : "") + (off ? " disabled" : "") + ">" : "";
      var title = link ? '<a class="' + c + '__link" href="' + m.href + '">' + esc(m.title) + "</a>"
        : pick ? '<label class="' + c + '__pick" for="' + uid + '-check">' + esc(m.title) + "</label>"
        : esc(m.title);
      var menu = m.menu ? '<button class="' + c + '__menu" type="button" aria-label="' + esc(fill(m.menu_label, { t: m.title })) + '"' + (off ? " disabled" : "") + ">" + icon("dots", 16) + "</button>" : "";
      out.push('    <div class="' + c + '__header">' + check + '<h3 class="' + c + '__title" id="' + uid + '-title">' + title + "</h3>" + menu + "</div>");
      if (m.meta_on) out.push('    <p class="' + c + '__meta">' + esc(m.meta) + "</p>");
      if (m.text) out.push('    <p class="' + c + '__text">' + esc(m.text) + "</p>");
      if (off) out.push('    <p class="' + c + '__reason">' + icon("lock", 14) + esc(m.reason) + "</p>");
      if (m.tags_on && m.tags.length) {
        var tags = m.tags.map(function (t) { return '<li class="' + c + '__tag">' + esc(t) + "</li>"; }).join("");
        out.push('    <ul class="' + c + '__tags" aria-label="' + esc(m.tags_label) + '">' + tags + "</ul>");
      }
      out.push("  </div>");
      if (m.footer) {
        var dis = off ? " disabled" : "";
        out.push('  <div class="' + c + '__footer"><button class="' + c + '__btn" type="button"' + dis + ">" + esc(m.secondary) + "</button>" +
          '<button class="' + c + "__btn " + c + '__btn--primary" type="button"' + dis + ">" + esc(m.primary) + "</button></div>");
      }
      out.push("</article>");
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
  else (root.UGRender = root.UGRender || {}).card = make;
})(this);
