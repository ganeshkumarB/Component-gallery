/* UI Gallery · render-chat.js · chat bubbles, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_chat_model.py; the data (base, icons, parts) comes
   from that file through the page. tools/check.py runs both over every look, state, content case, edge case,
   control and part combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function make(D) {
    function icon(name, size, cls) {
      return D.svg.replace("{cls}", cls ? ' class="' + cls + '"' : "").split("{s}").join(String(size || 16)).replace("{p}", D.icons[name]);
    }
    function text(c, segs) {
      var out = "";
      segs.forEach(function (s) {
        if (typeof s === "string") out += esc(s);
        else if (s.code != null) out += '<code class="' + c + '__code">' + esc(s.code) + "</code>";
        else out += '<a class="' + c + '__link" href="#' + s.to + '" dir="ltr">' + esc(s.link) + "</a>";
      });
      return out;
    }

    function items(m) {
      var Dt = m.data;
      var msgs = m.msgs && m.msgs.length ? m.msgs : Dt.msgs;
      if (m.arrived) msgs = msgs.concat([Dt.arrive]);
      msgs = msgs.filter(function (x) { return m.only == null || m.only.indexOf(x.id) > -1; }).map(function (x) { return Object.assign({}, x); });
      var mine = msgs.filter(function (x) { return x.side === "mine"; });
      if (mine.length) {
        var f = mine[mine.length - 1];
        if (m.status) f.status = m.status;
        if (m.edited) f.edited = true;
      }
      msgs.forEach(function (x) { if (m.deleted === x.id) x.deleted = true; });
      var out = m.day ? [{ kind: "day" }] : [];
      msgs.forEach(function (x) {
        if (m.unread === x.id) out.push({ kind: "unread" });
        out.push(Object.assign({}, x, { kind: "msg" }));
      });
      out.forEach(function (x, i) {
        if (x.kind !== "msg") return;
        var who = x.side + "|" + x.name;
        var prev = i > 0 && out[i - 1].kind === "msg" && out[i - 1].side + "|" + out[i - 1].name === who;
        var nxt = i + 1 < out.length && out[i + 1].kind === "msg" && out[i + 1].side + "|" + out[i + 1].name === who;
        if (m.ungroup) prev = nxt = false;
        x.pos = prev ? (nxt ? "middle" : "last") : (nxt ? "first" : "single");
      });
      return out;
    }

    /* one attachment, by type (image, audio, or a file card) and state (ready, loading, failed) */
    function att(c, a, T) {
      var k = a.k, st = a.st || "ready";
      var retry = '<button class="' + c + '__retry" type="button">' + esc(T.retry) + "</button>";
      if (k === "image") {
        if (st === "loading") return '<span class="' + c + "__image " + c + '__image--loading" role="img" aria-label="' + esc(a.alt) + '"><span class="' + c + '__spin" aria-hidden="true"></span></span>';
        if (st === "failed") return '<div class="' + c + "__image " + c + '__image--failed">' + icon("alert", 20) + '<span class="' + c + "__fsize " + c + '__ferr">' + esc(a.err) + "</span>" + retry + "</div>";
        return '<span class="' + c + '__image" role="img" aria-label="' + esc(a.alt) + '"></span>';
      }
      if (k === "video") {
        if (st === "failed") return '<div class="' + c + "__poster " + c + '__poster--failed">' + icon("alert", 20) + '<span class="' + c + "__fsize " + c + '__ferr">' + esc(a.err) + "</span>" + retry + "</div>";
        if (st === "loading") {
          return '<div class="' + c + "__video " + c + '__video--loading"><span class="' + c + "__poster " + c + '__poster--loading" role="img" aria-label="' + esc(a.alt) + '"><span class="' + c + '__spin" aria-hidden="true"></span></span>' +
                 '<span class="' + c + '__vrow"><span class="' + c + '__fbody"><span class="' + c + '__fsize">' + esc(a.note) + '</span><span class="' + c + '__bar" role="progressbar" aria-label="' + esc(a.bar) + '" aria-valuemin="0" ' +
                 'aria-valuemax="100" aria-valuenow="' + a.pct + '"><span class="' + c + '__barfill" style="inline-size: ' + a.pct + '%"></span></span></span>' +
                 '<button class="' + c + '__fbtn" type="button" aria-label="' + esc(a.cancel) + '">' + icon("x", 16) + "</button></span></div>";
        }
        return '<div class="' + c + '__video"><span class="' + c + '__poster" role="img" aria-label="' + esc(a.alt) + '"></span><button class="' + c + "__play " + c + '__vplay" type="button" aria-label="' + esc(a.play) + '">' +
               icon("play", 20) + '</button><span class="' + c + "__fsize " + c + '__vdur">' + esc(a.note) + "</span></div>";
      }
      if (k === "audio") {
        if (st === "failed") return '<div class="' + c + "__audio " + c + '__audio--failed">' + icon("alert", 20) + '<span class="' + c + "__fsize " + c + '__ferr">' + esc(a.err) + "</span>" + retry + "</div>";
        var wait = st === "loading", bars = "";
        for (var i = 0; i < 24; i++) bars += "<i></i>";
        return '<div class="' + c + "__audio" + (wait ? " " + c + "__audio--loading" : "") + '"><button class="' + c + '__play" type="button" aria-label="' + esc(a.play) + '"' + (wait ? " disabled" : "") + ">" +
               icon("play", 16) + '</button><span class="' + c + '__wave" aria-hidden="true">' + bars + '</span><span class="' + c + "__fsize " + c + '__dur">' + esc(a.note) + "</span></div>";
      }
      var head = '<span class="' + c + "__ftype " + c + "__ftype--" + k + '" aria-hidden="true">' + esc(a.badge) + "</span>";
      var body = '<span class="' + c + '__fname">' + esc(a.name) + "</span>";
      if (st === "loading") {
        body += '<span class="' + c + '__fsize">' + esc(a.note) + '</span><span class="' + c + '__bar" role="progressbar" aria-label="' + esc(a.bar) + '" aria-valuemin="0" aria-valuemax="100" ' +
                'aria-valuenow="' + a.pct + '"><span class="' + c + '__barfill" style="inline-size: ' + a.pct + '%"></span></span>';
        return '<div class="' + c + "__file " + c + "__file--card " + c + '__file--loading">' + head + '<span class="' + c + '__fbody">' + body + "</span>" +
               '<button class="' + c + '__fbtn" type="button" aria-label="' + esc(a.cancel) + '">' + icon("x", 16) + "</button></div>";
      }
      if (st === "failed") {
        body += '<span class="' + c + "__fsize " + c + '__ferr">' + esc(a.err) + "</span>";
        return '<div class="' + c + "__file " + c + "__file--card " + c + '__file--failed">' + head + '<span class="' + c + '__fbody">' + body + "</span>" + (a.retry ? retry : "") + "</div>";
      }
      body += '<span class="' + c + '__fsize">' + esc(a.note) + "</span>";
      var out = '<a class="' + c + "__file " + c + '__file--card" href="#' + a.to + '">' + head + '<span class="' + c + '__fbody">' + body + "</span></a>";
      if (a.pre) out += '<pre class="' + c + '__pre" tabindex="0" role="group" aria-label="' + esc(T.code) + '" dir="ltr"><code>' + esc(a.pre) + "</code></pre>";
      return out;
    }

    function row(c, x, m, T) {
      var status = x.side === "mine" ? (x.status || null) : null;
      var gone = !!x.deleted;
      var cls = c + "__row " + c + "__row--" + x.side + " " + c + "__row--" + x.pos;
      if ((status === "sending" || status === "failed") && !gone) cls += " " + c + "__row--" + status;
      var out = ['      <li class="' + cls + '">'];
      if (m.avatars && x.side === "theirs") out.push('        <span class="' + c + '__avatar" aria-hidden="true">' + esc(x.ini) + "</span>");
      out.push('        <div class="' + c + '__main">');
      out.push('          <p class="' + c + '__name">' + esc(x.name) + "</p>");
      if (gone) {
        out.push('          <div class="' + c + "__bubble " + c + '__bubble--deleted"><p class="' + c + '__text">' + esc(T.deleted) + "</p></div>");
      } else {
        var b = c + "__bubble" + (x.emoji ? " " + c + "__bubble--emoji" : "");
        var inner = "";
        if (m.quotes && x.quote) {
          inner += '<p class="' + c + '__quote"><span class="' + c + '__sr">' + esc(T.quoting) + ' </span><b class="' + c + '__qname">' + esc(x.quote.name) + "</b>" +
                   '<span class="' + c + '__qtext">' + esc(x.quote.text) + "</span></p>";
        }
        inner += '<p class="' + c + "__text" + (x.long ? " " + c + "__text--long" : "") + '">' + text(c, x.text) + "</p>";
        if (x.pre) inner += '<pre class="' + c + '__pre" tabindex="0" role="group" aria-label="' + esc(T.code) + '" dir="ltr"><code>' + esc(x.pre) + "</code></pre>";
        if (x.long) {
          inner += '<details class="' + c + '__long"><summary class="' + c + '__show"><span class="' + c + '__more">' + esc(T.show_more) + "</span>" +
                   '<span class="' + c + '__less">' + esc(T.show_less) + "</span></summary></details>";
        }
        if (m.files && x.file) {
          inner += '<a class="' + c + '__file" href="#' + x.file.to + '">' + icon("file", 20) + '<span class="' + c + '__fname">' + esc(x.file.name) + "</span>" +
                   '<span class="' + c + '__fsize">' + esc(x.file.size) + "</span></a>";
        }
        if (m.files && x.image) inner += '<span class="' + c + '__image" role="img" aria-label="' + esc(x.image) + '"></span>';
        if (m.files && x.att) inner += att(c, x.att, T);
        out.push('          <div class="' + b + '" tabindex="-1">' + inner + "</div>");
      }
      var meta = '<time class="' + c + '__time" datetime="' + x.iso + '">' + esc(x.time) + "</time>";
      if (x.edited && !gone) meta += ' <span class="' + c + '__edited">' + esc(T.edited) + "</span>";
      if (status && !gone) {
        meta += ' <span class="' + c + "__status " + c + "__status--" + status + '">' + icon(D.statusIcon[status], 14) + "<span>" + esc(T.st[status]) + "</span></span>";
        if (status === "failed") meta += ' <button class="' + c + '__retry" type="button">' + esc(T.retry) + "</button>";
      }
      out.push('          <p class="' + c + '__meta">' + meta + "</p>");
      var live = !gone && status !== "sending" && status !== "failed";
      if (live && m.reactions && x.reacts && x.reacts.length) {
        var btns = x.reacts.map(function (r) {
          return '<button class="' + c + '__reaction" type="button" aria-pressed="' + (r.on ? "true" : "false") + '" aria-label="' + esc(r.label) + ", " + r.n + '">' +
                 '<span aria-hidden="true">' + r.e + "</span><span>" + r.n + "</span></button>";
        }).join("");
        out.push('          <div class="' + c + '__reactions" role="group" aria-label="' + esc(T.reactions) + '">' + btns + "</div>");
      }
      if (live) {
        out.push('          <div class="' + c + '__actions">' +
                 '<button class="' + c + "__act " + c + '__act--react" type="button" aria-label="' + esc(T.react) + '">' + icon("smile") + "</button>" +
                 '<button class="' + c + "__act " + c + '__act--reply" type="button" aria-label="' + esc(T.reply) + '">' + icon("reply") + "</button>" +
                 '<button class="' + c + "__act " + c + '__act--more" type="button" aria-label="' + esc(T.more) + '">' + icon("more") + "</button></div>");
      }
      out.push("        </div>", "      </li>");
      return out;
    }

    function render(look, m0, uid) {
      var m = Object.assign({}, D.base, m0);
      var c = "chat-" + look.id;
      var T = m.data;
      var mods = m.size && m.size !== "m" ? " " + c + "--" + m.size : "";
      var attrs = 'class="' + c + mods + '"';
      if (m.lang) attrs += ' lang="' + m.lang + '"';
      if (m.dir) attrs += ' dir="' + m.dir + '"';
      var out = ["<div " + attrs + ">",
                 '  <div class="' + c + '__log" role="log" aria-label="' + esc(T.label) + '" aria-live="polite">',
                 '    <ol class="' + c + '__list">'];
      items(m).forEach(function (x) {
        if (x.kind === "day") out.push('      <li class="' + c + '__day"><h3 class="' + c + '__dayname"><time datetime="2026-12-20">' + esc(T.today) + "</time></h3></li>");
        else if (x.kind === "unread") out.push('      <li class="' + c + '__unread"><span>' + esc(T.unread) + "</span></li>");
        else out = out.concat(row(c, x, m, T));
      });
      out.push("    </ol>", "  </div>");
      if (m.typing) {
        var av = m.avatars ? '<span class="' + c + '__avatar" aria-hidden="true">' + esc(T.them[1]) + "</span>" : "";
        out.push('  <div class="' + c + '__typing">' + av + '<span class="' + c + "__bubble " + c + '__bubble--typing"><span class="' + c + '__dots" aria-hidden="true">' +
                 '<span class="' + c + '__dot"></span><span class="' + c + '__dot"></span><span class="' + c + '__dot"></span></span>' +
                 '<span class="' + c + '__sr">' + esc(T.typing) + "</span></span></div>");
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
  else (root.UGRender = root.UGRender || {}).chat = make;
})(this);
