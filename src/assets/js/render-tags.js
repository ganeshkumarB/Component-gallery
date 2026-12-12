/* UI Gallery · render-tags.js · the tag input, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_tags_model.py; the data (base, icons, parts)
   comes from that file through the page. tools/check.py runs both over every look, size, state, content
   case, edge case and part combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function fill(t, kw) {
    Object.keys(kw).forEach(function (k) { t = t.split("{" + k + "}").join(String(kw[k])); });
    return t;
  }
  function make(D) {
    function icon(cls, size, name) {
      return D.svg.replace("{cls}", cls).replace(/\{s\}/g, String(size)).replace("{p}", D.icons[name]);
    }

    function tag(c, m, t, hide, dup, off) {
      var cls = c + "__tag" + (t.invalid ? " " + c + "__tag--invalid" : "") + (t.locked ? " " + c + "__tag--locked" : "") + (dup ? " " + c + "__tag--dup" : "");
      var s = '      <li class="' + cls + '"' + (hide ? " hidden" : "") + ">";
      if (t.invalid) s += icon(c + "__icon", 14, "alert");
      else if (t.locked) s += icon(c + "__icon", 14, "lock");
      s += '<span class="' + c + '__text" dir="auto">' + esc(t.text) + "</span>";
      if (t.invalid) s += '<span class="' + c + '__sr">' + esc(m.invalid_sr) + "</span>";
      else if (t.locked) s += '<span class="' + c + '__sr">' + esc(m.locked_sr) + "</span>";
      if (!t.locked && !off) s += '<button class="' + c + '__x" type="button" aria-label="' + esc(fill(m.remove, { name: t.text })) + '">' + icon(c + "__xi", 12, "x") + "</button>";
      return s + "</li>";
    }

    function render(look, m0, uid) {
      uid = uid || "recipients";
      var m = Object.assign({}, D.base, m0);
      var c = "tags-" + look.id;
      var tags = m.tags;
      var sel = (m.value || []).slice();
      var off = !!m.disabled;
      var ro = !!m.readonly && !off;
      var busy = !!m.loading;
      var dup = m.dup_at == null ? -1 : m.dup_at;
      var fold = !!m.collapse && sel.length > m.chips;
      var count = !!m.count;
      var notice = m.notice || "";
      var msg = m.error || notice || (busy ? m.loading_text : "") || m.hint || "";
      var mods = "";
      if (m.size && m.size !== "m") mods += " " + c + "--" + m.size;
      var attrs = ['class="' + c + mods + '"'];
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      attrs.push('data-ug="tags"', 'data-max="' + m.max + '"', 'data-kind="' + m.kind + '"',
        'data-remove="' + esc(m.remove) + '"', 'data-more="' + esc(m.more) + '"');
      if (count) attrs.push('data-count="' + esc(m.count_text) + '"');
      attrs.push('data-invalid="' + esc(m.invalid_sr) + '"', 'data-bad="' + esc(m.bad) + '"',
        'data-added="' + esc(m.added) + '"', 'data-added-n="' + esc(m.added_n) + '"',
        'data-removed="' + esc(m.removed) + '"', 'data-dup="' + esc(m.dup) + '"', 'data-full="' + esc(m.full) + '"');
      var optHtml = m.optional ? ' <span class="' + c + '__opt">' + esc(m.optional_text) + "</span>" : "";
      var out = ["<div " + attrs.join(" ") + ">",
        '  <label class="' + c + '__label" id="' + uid + '-label" for="' + uid + '">' + esc(m.label) + optHtml + "</label>",
        '  <div class="' + c + '__control">'];
      var la = ['class="' + c + '__list"', 'role="list"', 'aria-labelledby="' + uid + '-label"'];
      if (busy) la.push('aria-busy="true"');
      out.push("    <ul " + la.join(" ") + (sel.length ? "" : " hidden") + ">");
      sel.forEach(function (i, n) { out.push(tag(c, m, tags[i], fold && n >= m.chips, i === dup, off || ro)); });
      if (fold) out.push('      <li class="' + c + '__fold"><button class="' + c + '__more" type="button">' + esc(fill(m.more, { n: sel.length - m.chips })) + "</button></li>");
      out.push("    </ul>");
      var fa = ['class="' + c + '__field"', 'type="text"', 'id="' + uid + '"'];
      var desc = [];
      if (msg) desc.push(uid + "-msg");
      if (count) desc.push(uid + "-count");
      if (desc.length) fa.push('aria-describedby="' + desc.join(" ") + '"');
      if (m.error || m.invalid) fa.push('aria-invalid="true"');
      if (m.required) fa.push('aria-required="true"');
      if (off) fa.push("disabled");
      if (ro) fa.push("readonly");
      if (m.query) fa.push('value="' + esc(m.query) + '"');
      if (!sel.length && !ro) fa.push('placeholder="' + esc(m.placeholder) + '"');
      fa.push('autocomplete="off"', 'spellcheck="false"');
      out.push("    <input " + fa.join(" ") + ">");
      out.push("  </div>");
      if (msg || count) {
        out.push('  <div class="' + c + '__foot">');
        if (msg) {
          var lead = "";
          if (m.error || notice) lead = icon(c + "__alert", 14, "alert");
          else if (busy) lead = '<span class="' + c + '__spin" aria-hidden="true"></span>';
          var kind = notice && !m.error ? " " + c + "__msg--notice" : "";
          out.push('    <p class="' + c + "__msg" + kind + '" id="' + uid + '-msg">' + lead + esc(msg) + "</p>");
        }
        if (count) {
          var full = sel.length >= m.max ? " " + c + "__count--full" : "";
          out.push('    <span class="' + c + "__count" + full + '" id="' + uid + '-count">' + esc(fill(m.count_text, { n: sel.length, max: m.max })) + "</span>");
        }
        out.push("  </div>");
      }
      out.push('  <p class="' + c + '__live" role="status">' + esc(m.announce || "") + "</p>");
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
  else (root.UGRender = root.UGRender || {}).tags = make;
})(this);
