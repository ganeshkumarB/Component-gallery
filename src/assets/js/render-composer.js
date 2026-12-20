/* UI Gallery · render-composer.js · the message composer, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_composer_model.py; the data (base, icons, parts, looks)
   comes from that file through the page. tools/check.py runs both over every look, state, content case, edge case,
   part and control combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function sub(s, k, v) { return String(s).split(k).join(String(v)); }
  function make(D) {
    function svg(cls, name, size) {
      return D.svg.split("{c}").join(cls ? ' class="' + cls + '"' : "").split("{s}").join(String(size || 16)).split("{p}").join(D.icons[name]);
    }
    function mark(name, q) {
      if (q && name.toLowerCase().indexOf(q.toLowerCase()) === 0) return "<mark>" + esc(name.slice(0, q.length)) + "</mark>" + esc(name.slice(q.length));
      return esc(name);
    }

    function render(look, m0, uid) {
      var m = Object.assign({}, D.base, look.m || {}, m0); uid = uid || "compose";
      var c = "compose-" + look.id;
      var text = m.value;
      if (m.over) text = m.over_draft;
      else if (m.mention) text = m.mention_draft;
      else if (m.filled) text = m.draft;
      var n = Array.from(text).length, mx = m.max;
      var counter = !!(m.counter || m.over), over = counter && n > mx, busy = !!m.sending, off = m.disabled;
      var dis = off ? " disabled" : "", mods = "";
      if (m.size && m.size !== "m") mods += " " + c + "--" + m.size;
      if (m.fill) mods += " " + c + "--fill";
      if (m.dock) mods += " " + c + "--dock";
      var attrs = ['class="' + c + mods + '"', 'data-ug="composer"'];
      if (m.lang) attrs.push('lang="' + m.lang + '"');
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      var hidden = m.show_label ? "" : " " + c + "__label--hidden";
      var out = ["<form " + attrs.join(" ") + ">", '  <label class="' + c + "__label" + hidden + '" for="' + uid + '-msg">' + esc(m.label) + "</label>"];
      var desc = [];
      if (m.reply) {
        var who = sub(m.reply_label, "{name}", m.reply_name);
        out.push('  <div class="' + c + '__reply">',
                 "    " + svg("", "reply", 16),
                 '    <p class="' + c + '__replytext" id="' + uid + '-reply"><span class="' + c + '__reply-to">' + esc(who) + '</span><span class="' + c + '__quote">' + esc(m.quote) + "</span></p>",
                 '    <button class="' + c + '__cancel" type="button" aria-label="' + esc(m.cancel_label) + '"' + dis + ">" + svg("", "x", 16) + "</button>",
                 "  </div>");
        desc.push(uid + "-reply");
      }
      if (m.files || m.uploading) {
        out.push('  <ul class="' + c + '__files" aria-label="' + esc(m.files_label) + '">');
        if (m.files) {
          m.attachments.forEach(function (f) {
            out.push('    <li class="' + c + '__file">' + svg("", "file", 14) + '<span class="' + c + '__file-name">' + esc(f.name) + '</span><span class="' + c + '__file-size">' + esc(f.size) + "</span>" +
                     '<button class="' + c + '__remove" type="button" aria-label="' + esc(sub(m.remove_label, "{name}", f.name)) + '"' + dis + ">" + svg("", "x", 14) + "</button></li>");
          });
        }
        if (m.uploading) {
          var u = m.upload_file;
          out.push('    <li class="' + c + "__file " + c + '__file--up">' + svg("", "file", 14) + '<span class="' + c + '__file-name">' + esc(u.name) + "</span>" +
                   '<span class="' + c + '__bar" role="progressbar" aria-label="' + esc(sub(m.upload_label, "{name}", u.name)) + '" aria-valuemin="0" aria-valuemax="100" aria-valuenow="' + u.pct + '">' +
                   '<span class="' + c + '__barfill" style="--_p: ' + u.pct + '%"></span></span><span class="' + c + '__file-size" aria-hidden="true">' + u.pct + "%</span>" +
                   '<button class="' + c + '__remove" type="button" aria-label="' + esc(sub(m.remove_label, "{name}", u.name)) + '"' + dis + ">" + svg("", "x", 14) + "</button></li>");
        }
        out.push("  </ul>");
      }
      if (m.mention) {
        var q = text.indexOf("@") > -1 ? text.slice(text.lastIndexOf("@") + 1) : "";
        out.push('  <ul class="' + c + '__list" id="' + uid + '-list" role="listbox" aria-label="' + esc(m.list_label) + '">');
        m.people.forEach(function (p, i) {
          out.push('    <li class="' + c + '__option" id="' + uid + "-opt-" + i + '" role="option" aria-selected="' + (i === 0 ? "true" : "false") + '"><span>' + mark(p.name, q) + '</span><span class="' + c + '__meta">' + esc(p.meta) + "</span></li>");
        });
        out.push("  </ul>");
      }
      var foot = [];
      if (off && m.reason_text) {
        foot.push('<p class="' + c + "__note " + c + '__note--lock" id="' + uid + '-note">' + svg("", "lock", 14) + "<span>" + esc(m.reason_text) + "</span></p>");
        desc.push(uid + "-note");
      }
      if (counter) {
        var msg = over ? sub(m.over_text, "{n}", n - mx) : "";
        foot.push('<p class="' + c + "__note " + c + '__note--error" id="' + uid + '-err"' + (over ? "" : " hidden") + ">" + svg("", "alert", 14) + "<span>" + esc(msg) + "</span></p>");
        desc.push(uid + "-err");
      }
      if (m.hint && !off) {
        foot.push('<p class="' + c + '__hint" id="' + uid + '-hint">' + esc(m.hint_text) + "</p>");
        desc.push(uid + "-hint");
      }
      if (counter) {
        var cnt = sub(sub(m.count_text, "{n}", n), "{max}", mx);
        foot.push('<p class="' + c + "__count" + (over ? " " + c + "__count--over" : "") + '" id="' + uid + '-count" data-count="' + esc(m.count_text) + '" ' +
                  'data-left="' + esc(m.left_text) + '" data-over="' + esc(m.over_text) + '">' + esc(cnt) + "</p>");
        desc.push(uid + "-count");
      }
      out.push('  <div class="' + c + '__box">');
      var a = ['class="' + c + '__field"', 'id="' + uid + '-msg"', 'name="message"', 'rows="1"', 'placeholder="' + esc(m.placeholder) + '"', "required"];
      if (counter) a.push('data-max="' + mx + '"');
      if (m.mention) a.push('aria-autocomplete="list"', 'aria-controls="' + uid + '-list"', 'aria-activedescendant="' + uid + '-opt-0"');
      if (desc.length) a.push('aria-describedby="' + desc.join(" ") + '"');
      if (over) a.push('aria-invalid="true"');
      if (busy) a.push("readonly");
      if (off) a.push("disabled");
      out.push("    <textarea " + a.join(" ") + ">" + esc(text) + "</textarea>");
      out.push('    <div class="' + c + '__tools">');
      out.push('      <button class="' + c + '__tool" type="button" aria-label="' + esc(m.attach_label) + '"' + dis + ">" + svg("", "clip", 18) + "</button>");
      if (m.emoji) out.push('      <button class="' + c + '__tool" type="button" aria-label="' + esc(m.emoji_label) + '"' + dis + ">" + svg("", "smile", 18) + "</button>");
      var sa = ['class="' + c + "__send" + (busy ? " " + c + "__send--busy" : "") + '"', 'type="submit"'];
      if (off) sa.push("disabled");
      else if (busy || over || m.uploading || (text && !text.trim())) sa.push('aria-disabled="true"');
      var inner = busy
        ? '<span class="' + c + '__spin" aria-hidden="true"></span><span class="' + c + '__sendtext">' + esc(m.sending_label) + "</span>"
        : svg(c + "__sendicon", "send", 16) + '<span class="' + c + '__sendtext">' + esc(m.send_label) + "</span>";
      out.push("      <button " + sa.join(" ") + ">" + inner + "</button>");
      out.push("    </div>", "  </div>");
      if (foot.length) out.push.apply(out, ['  <div class="' + c + '__foot">'].concat(foot.map(function (x) { return "    " + x; }), ["  </div>"]));
      out.push('  <p class="' + c + '__status" role="status"></p>');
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
  else (root.UGRender = root.UGRender || {}).composer = make;
})(this);
