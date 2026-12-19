/* UI Gallery · render-inline.js · the Inline edit anatomy, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_inline_model.py; the data (base, icons, words, parts)
   comes from that file through the page. tools/check.py runs both over every look, size, state, content case,
   edge case and part combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function make(D) {
    function icon(name, size) { return D.svg.replace(/\{s\}/g, String(size || 16)).replace("{p}", D.icons[name]); }

    function render(look, m0, uid) {
      var m = Object.assign({}, D.base, m0); uid = uid || "customer-name";
      var c = "ie-" + look.id;
      var ro = !!m.readonly;
      var st = ro ? "" : (m.state || "");
      var editing = D.editing.indexOf(st) > -1;
      var both = !!m.both;
      var multi = !!m.multiline, opts = m.options;
      var mods = (multi ? " " + c + "--multi" : "") + (m.compact ? " " + c + "--compact" : "") + (ro ? " " + c + "--ro" : "");
      var attrs = ['class="' + c + mods + '"'];
      if (!ro) {
        attrs.push('data-ug="inline"');
        if (st) attrs.push('data-state="' + st + '"');
        if (st === "saving") attrs.push('aria-busy="true"');
        if (m.click) attrs.push('data-open="value"');
        D.words.forEach(function (w) { attrs.push("data-" + w[0] + '="' + esc(m[w[1]]) + '"'); });
        if (m.required) attrs.push('data-required="' + esc(m.required_msg) + '"');
      }
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      var shown = st === "saved" ? m.draft : m.value;
      var out = ["<div " + attrs.join(" ") + ">"];
      out.push(ro ? '  <span class="' + c + '__label">' + esc(m.label) + "</span>"
                  : '  <label class="' + c + '__label" for="' + uid + '">' + esc(m.label) + "</label>");
      out.push('  <div class="' + c + '__view"' + (editing && !both ? " hidden" : "") + ">");
      out.push('    <span class="' + c + "__value" + (shown ? "" : " " + c + "__value--empty") + '">' + esc(shown || m.empty) + "</span>");
      if (ro) out.push('    <span class="' + c + '__lock">' + icon("lock") + "</span>");
      else {
        var word = look.word ? "<span>" + esc(m.edit_word) + "</span>" : "";
        out.push('    <button class="' + c + '__edit" type="button" aria-label="' + esc(m.edit) + '">' + icon("pencil") + word + "</button>");
      }
      out.push("  </div>");
      if (ro) {
        if (m.reason) out.push('  <p class="' + c + '__reason">' + esc(m.reason) + "</p>");
        out.push("</div>");
        return out.join("\n");
      }

      var val = st === "error" ? m.bad : (editing || st === "saved") ? m.draft : m.value;
      var msg = { error: m.error, failed: m.failed, conflict: m.conflict }[st] || "";
      var described = [msg ? uid + "-msg" : "", m.kbd && st !== "conflict" ? uid + "-hint" : ""].filter(Boolean).join(" ");
      var fa = ['class="' + c + '__field"', 'id="' + uid + '"'];
      if (!multi && !opts) fa.push('type="' + m.type + '"', 'value="' + esc(val) + '"', 'autocomplete="off"');
      if (multi) fa.push('rows="3"');
      if (m.required) fa.push("required");
      if (st === "saving" && !opts) fa.push("readonly");
      if (st === "error") fa.push('aria-invalid="true"');
      if (described) fa.push('aria-describedby="' + described + '"');
      var field;
      if (multi) field = "<textarea " + fa.join(" ") + ">" + esc(val) + "</textarea>";
      else if (opts) {
        var blank = !val ? '<option value="" selected>' + esc(m.empty) + "</option>" : "";
        field = '<span class="' + c + '__selbox"><select ' + fa.join(" ") + ">" + blank + opts.map(function (o) { return "<option" + (o === val ? " selected" : "") + ">" + esc(o) + "</option>"; }).join("") + "</select>" + icon("chev", 14) + "</span>";
      } else field = "<input " + fa.join(" ") + ">";
      var dis = st === "saving" ? ' aria-disabled="true"' : "";

      function btn(kind, text, ico) {
        if (look.icons && ico)
          return '<button class="' + c + "__btn " + c + "__btn--" + kind + " " + c + '__btn--icon" type="button" aria-label="' + esc(text) + '" title="' + esc(text) + '"' + dis + ">" + icon(ico) + "</button>";
        return '<button class="' + c + "__btn " + c + "__btn--" + kind + '" type="button"' + dis + ">" + esc(text) + "</button>";
      }

      var btns;
      if (st === "conflict") btns = [btn("save", m.keep, ""), '<button class="' + c + "__btn " + c + '__btn--theirs" type="button" data-value="' + esc(m.theirs) + '">' + esc(m.use_theirs) + "</button>",
        '<button class="' + c + "__btn " + c + '__btn--cancel" type="button" hidden>' + esc(m.cancel) + "</button>"];
      else btns = [st === "failed" ? btn("save", m.retry, "") : btn("save", m.save, "check"), btn("cancel", m.cancel, "x")];
      out.push('  <div class="' + c + '__editor"' + (editing || both ? "" : " hidden") + ">");
      out.push('    <div class="' + c + '__row">');
      out.push("      " + field);
      out.push('      <div class="' + c + '__actions">' + btns.join("") + "</div>");
      out.push("    </div>");
      if (msg) out.push('    <p class="' + c + '__msg" id="' + uid + '-msg">' + icon("alert") + esc(msg) + "</p>");
      if (m.kbd) {
        var keys = multi ? m.keys_multi : m.keys;
        out.push('    <p class="' + c + '__hint" id="' + uid + '-hint">' + keys.map(function (k) { return '<kbd class="' + c + '__key">' + esc(k[0]) + "</kbd> " + esc(k[1]); }).join(" ") + "</p>");
      }
      out.push("  </div>");
      var status = st === "saving" ? '<span class="' + c + '__spin" aria-hidden="true"></span>' + esc(m.saving)
        : st === "saved" ? icon("check", 14) + esc(m.saved) : esc(msg);
      out.push('  <p class="' + c + '__status" role="status">' + status + "</p>");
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
  else (root.UGRender = root.UGRender || {}).inline = make;
})(this);
