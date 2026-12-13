/* UI Gallery · render-notifications.js · notification centres, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_notifications_model.py; the data (base, icons, parts)
   comes from that file through the page. tools/check.py runs both over every look, control, state, content case,
   edge case and part combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function make(D) {
    function icon(name, size) {
      return D.svg.replace("{cls}", "").replace(/\{s\}/g, String(size || 16)).replace("{p}", D.icons[name]);
    }

    function render(look, m0, uid) {
      var m = Object.assign({}, D.base, m0); uid = uid || "notifications";
      var e = esc, c = "notif-" + look.id;
      var T = m.ui;
      var busy = !!m.loading, err = !!m.error;
      var readAll = !!m.read_all, decided = !!m.decided;
      var items = m.items;
      var flt = m.filter || "all";
      function unread(x) { return !!x.unread && !readAll && !(decided && x.type === "approve"); }
      var raw = items.filter(function (x) { return !!x.unread; }).length;
      var nowRaw = items.filter(unread).length;
      var total = m.unread_total || 0;
      var was = total || raw;
      var now = readAll ? 0 : (total ? total - raw + nowRaw : nowRaw);

      var mods = (m.size === "compact" || m.size === "comfortable") ? " " + c + "--" + m.size : "";
      var attrs = 'class="' + c + mods + '" aria-labelledby="' + uid + '-title"';
      if (busy) attrs += ' aria-busy="true"';
      if (m.lang) attrs += ' lang="' + m.lang + '"';
      if (m.dir) attrs += ' dir="' + m.dir + '"';
      var out = ["<section " + attrs + ">"];
      var tools = "";
      if (!busy && !err) {
        var dis = now === 0 ? ' aria-disabled="true"' : "";
        tools += '<button class="' + c + '__read-all" type="button"' + dis + ">" + e(T.mark_all) + "</button>";
      }
      if (m.settings) tools += '<a class="' + c + '__set" href="#notification-settings" aria-label="' + e(T.settings) + '">' + icon("sliders", 16) + "</a>";
      out.push('  <div class="' + c + '__head"><h2 class="' + c + '__title" id="' + uid + '-title">' + e(T.title) + "</h2>" +
        (tools ? '<div class="' + c + '__tools">' + tools + "</div>" : "") + "</div>");
      if (m.filter_ui) {
        out.push('  <fieldset class="' + c + '__filter"><legend class="' + c + '__sr">' + e(T.legend) + "</legend>");
        T.filters.forEach(function (f) {
          var fid = f[0], name = f[1];
          var chk = fid === flt ? " checked" : "";
          var n = "";
          if (fid === "unread" && now && !busy && !err) n = '<span class="' + c + '__n">' + (now > 99 ? "99+" : String(now)) + "</span>";
          out.push('    <label class="' + c + '__chip"><input class="' + c + '__radio" type="radio" name="' + uid + '-show" value="' + fid + '"' + chk + ">" + e(name) + n + "</label>");
        });
        out.push("  </fieldset>");
      }
      /* the status line: in the panel from the start, so what's written into it is announced without moving focus */
      var text = "", btn = "";
      if (busy) text = T.loading;
      else if (err) text = T.error_title;
      else if (m.marked) { text = was === 1 ? T.marked_one : T.marked.split("{n}").join(String(was)); btn = T.undo; }
      else if (decided) text = T.decided;
      else if (m.arrived) { text = T.arrived; btn = T.show_new; }
      var quiet = (busy || err) ? " " + c + "__bar--sr" : "";
      var b = btn ? '<button class="' + c + '__btn" type="button" aria-describedby="' + uid + '-live">' + e(btn) + "</button>" : "";
      out.push('  <div class="' + c + "__bar" + quiet + '"><p class="' + c + '__live" id="' + uid + '-live" role="status">' + e(text) + "</p>" + b + "</div>");

      function state(mod, ic, title, body, action) {
        var s = '  <div class="' + c + "__state" + mod + '">' + ic + '<p class="' + c + '__state-title">' + e(title) + "</p>";
        if (body) s += '<p class="' + c + '__state-text">' + e(body) + "</p>";
        if (action) s += '<button class="' + c + '__btn" type="button">' + e(action) + "</button>";
        return s + "</div>";
      }

      function item(x) {
        var sid = uid + "-" + x.id;
        var isNew = unread(x);
        var t = x.type;
        var flag = t === "system" || t === "failed";
        var cls = c + "__item" + (isNew ? " " + c + "__item--unread" : "") + (flag ? " " + c + "__item--" + t : "");
        var lead = "";
        if (m.lead !== "none") {
          if (flag) lead = '<span class="' + c + "__lead " + c + "__lead--" + t + '" aria-hidden="true">' + icon(t === "system" ? "tool" : "alert", 16) + "</span>";
          else if (t === "run") lead = '<span class="' + c + '__lead" aria-hidden="true">' + e(x.initials) + '<span class="' + c + '__plus">+' + e(x.n) + "</span></span>";
          else lead = '<span class="' + c + '__lead" aria-hidden="true">' + e(x.initials) + "</span>";
        }
        var sentence = "";
        T.tpl[t].split(/\{(\w+)\}/).forEach(function (part, i) {
          if (i % 2 === 0) sentence += e(part);
          else if (part === "actor") sentence += '<span class="' + c + '__actor">' + e(x.actor) + "</span>";
          else if (part === "obj") sentence += '<a class="' + c + '__link" href="' + e(x.href) + '" aria-describedby="' + sid + '">' + e(x.obj) + "</a>";
          else sentence += e(x[part]);
        });
        var sr = isNew ? '<span class="' + c + '__sr">' + e(T.unread) + "</span>" : "";
        var body = '<p class="' + c + '__text" id="' + sid + '">' + sr + sentence + "</p>";
        if (m.detail && x.detail) body += '<p class="' + c + '__detail">' + e(x.detail) + "</p>";
        var tag = flag ? '<span class="' + c + '__tag">' + e(T.tags[t]) + "</span>" : "";
        body += '<p class="' + c + '__meta"><time class="' + c + '__time" datetime="' + e(x.iso) + '">' + e(x.time) + "</time>" + tag + "</p>";
        if (t === "approve" && decided) {
          body += '<p class="' + c + '__result" tabindex="-1">' + icon("check", 14) + e(T.approved) + "</p>";
        } else if (t === "approve") {
          body += '<div class="' + c + '__do"><button class="' + c + "__btn " + c + '__btn--primary" type="button" aria-describedby="' + sid + '">' + e(T.approve) + "</button>" +
            '<button class="' + c + '__btn" type="button" aria-describedby="' + sid + '">' + e(T.decline) + "</button></div>";
        } else if (t === "failed") {
          body += '<div class="' + c + '__do"><button class="' + c + '__btn" type="button" aria-describedby="' + sid + '">' + e(T.retry) + "</button></div>";
        }
        var dot = isNew ? '<span class="' + c + '__dot" aria-hidden="true"></span>' : "";
        var acts = "";
        if (m.acts) {
          var rd = isNew ? '<button class="' + c + '__act" type="button" aria-label="' + e(T.read) + '" aria-describedby="' + sid + '">' + icon("check", 16) + "</button>" : "";
          acts = '<div class="' + c + '__acts">' + rd + '<button class="' + c + '__act" type="button" aria-label="' + e(T.more) + '" aria-describedby="' + sid + '">' +
            icon("dots", 16) + "</button></div>";
        }
        return '<li class="' + cls + '">' + lead + '<div class="' + c + '__body">' + body + "</div>" + dot + acts + "</li>";
      }

      if (busy) {
        var sk = m.lead !== "none" ? '<span class="' + c + "__skel " + c + '__skel--lead"></span>' : "";
        out.push('  <ul class="' + c + '__list" aria-hidden="true">');
        for (var k = 0; k < 3; k++) {
          out.push('    <li class="' + c + '__item">' + sk + '<div class="' + c + '__body"><span class="' + c + "__skel " + c + '__skel--a"></span><span class="' + c + "__skel " + c + '__skel--b"></span></div></li>');
        }
        out.push("  </ul>");
      } else if (err) {
        out.push(state(" " + c + "__state--error", icon("alert", 20), T.error_title, T.error_text, T.try_again));
      } else {
        var vis = items.filter(function (x) { return flt === "all" || (flt === "unread" && unread(x)) || (flt === "mentions" && x.type === "mention"); });
        if (!vis.length && flt === "unread") out.push(state("", icon("done", 20), T.caught_title, T.caught_text, T.show_all));
        else if (!vis.length && flt === "mentions") out.push(state("", "", T.mentions_title, T.mentions_text, T.show_all));
        else if (!vis.length) out.push(state("", "", T.none_title, T.none_text, ""));
        else {
          var groups = m.days
            ? T.days.map(function (label, d) { return [label, vis.filter(function (x) { return x.day === d; })]; })
            : [["", vis]];
          groups.forEach(function (g) {
            if (!g[1].length) return;
            if (g[0]) out.push('  <h3 class="' + c + '__day">' + e(g[0]) + "</h3>");
            out.push('  <ul class="' + c + '__list" role="list">');
            g[1].forEach(function (x) { out.push("    " + item(x)); });
            out.push("  </ul>");
          });
        }
      }
      if (m.foot && !busy && !err) out.push('  <div class="' + c + '__foot"><a class="' + c + '__view-all" href="#notifications">' + e(T.view_all) + "</a></div>");
      out.push("</section>");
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
  else (root.UGRender = root.UGRender || {}).notifications = make;
})(this);
