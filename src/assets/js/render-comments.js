/* UI Gallery · render-comments.js · comment threads, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_comments_model.py; the data (base, icons, parts)
   comes from that file through the page. tools/check.py runs both over every look, time format, size, state,
   content case, edge case and part combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function fill(s, k, v) { return s.split("{" + k + "}").join(v); }
  function num(n, sep) {
    var s = String(n), out = "";
    while (s.length > 3) {
      out = sep + s.slice(-3) + out;
      s = s.slice(0, -3);
    }
    return s + out;
  }
  function make(D) {
    function icon(name, size, cls) {
      return D.svg.replace("{cls}", cls ? ' class="' + cls + '"' : "").replace(/\{s\}/g, String(size || 14)).replace("{p}", D.icons[name]);
    }

    function body(c, segs) {
      var out = "";
      segs.forEach(function (s) {
        if (typeof s === "string") out += esc(s);
        else if (s.mention != null) out += '<a class="' + c + '__mention" href="#people/' + s.to + '">@' + esc(s.mention) + "</a>";
        else out += '<a class="' + c + '__link" href="#files/' + s.to + '" dir="ltr">' + esc(s.link) + "</a>";
      });
      return out;
    }

    function when(c, eid, e, m) {
      var t = '<time datetime="' + e.iso + '" title="' + esc(e.exact) + '">';
      if (m.time === "exact") return '<span class="' + c + '__when">' + t + esc(e.exact) + "</time></span>";
      return '<a class="' + c + "__when " + c + '__when--link" href="#' + eid + '">' + t + esc(e.rel) + '</time> <span class="' + c + '__exact">' + esc(e.exact) + "</span></a>";
    }

    function meta(c, eid, e, m, T, state, isNew) {
      var s = '<span class="' + c + '__by" id="' + eid + '-by"><b class="' + c + '__name">' + esc(e.name) + "</b>";
      if (e.guest) s += ' <span class="' + c + '__badge">' + esc(T.guest) + "</span>";
      s += "</span>";
      if (state === "pending") s += ' <span class="' + c + '__sending"><span class="' + c + '__spinner" aria-hidden="true"></span>' + esc(T.sending) + "</span>";
      else if (state !== "failed") s += " " + when(c, eid, e, m);
      if (e.edited) s += ' <span class="' + c + '__edited">' + esc(T.edited) + "</span>";
      if (isNew) s += ' <span class="' + c + '__new">' + esc(T["new"]) + "</span>";
      if (m.vis) s += ' <span class="' + c + "__vis " + c + "__vis--" + e.vis + '">' + icon(e.vis === "internal" ? "lock" : "eye", 14) + esc(T[e.vis]) + "</span>";
      return s;
    }

    function bar(c, eid, e, m, T, top, deleted, resolved, own) {
      var ro = m.readonly, name = e.name, out = "", lab;
      if (top && !ro && !resolved) {
        lab = deleted ? "" : ' aria-label="' + esc(fill(T.reply_label, "name", name)) + '"';
        out += '<button class="' + c + '__act" type="button"' + lab + ">" + esc(T.reply) + "</button>";
      }
      if (top && m.resolve && !ro) {
        var k = resolved ? "reopen" : "resolve";
        lab = deleted ? "" : ' aria-label="' + esc(fill(T[k + "_label"], "name", name)) + '"';
        out += '<button class="' + c + '__act" type="button"' + lab + ">" + esc(T[k]) + "</button>";
      }
      return out;
    }

    function more(c, eid, e, m, T, own) {
      var mid = eid + "-menu";
      var shown = !!m.actions && e.id === "c1";
      var items = (own ? [["edit", T.edit, ""]] : []).concat([["copy", T.copy, ""]]).concat(own ? [["delete", T["delete"], " " + c + "__item--danger"]] : []);
      var lis = items.map(function (x) {
        return '<li><button class="' + c + "__item" + x[2] + '" type="button" data-action="' + x[0] + '">' + esc(x[1]) + "</button></li>";
      }).join("");
      return '<div class="' + c + '__more"><button class="' + c + "__act " + c + '__act--more" type="button" aria-expanded="' + (shown ? "true" : "false") + '" ' +
        'aria-controls="' + mid + '" aria-label="' + esc(fill(T.more, "name", e.name)) + '">' + icon("more", 16) + "</button>" +
        '<ul class="' + c + '__menu" id="' + mid + '"' + (shown ? "" : " hidden") + ">" + lis + "</ul></div>";
    }

    function comment(c, p, e, m, T, ind, top, resolved) {
      var deleted = top && !!m.deleted && e.id === "c1";
      var state = e.state;
      var own = e.own && !m.readonly;
      var isNew = !!m["new"] && e.id === "r3";
      var cls = c + "__comment";
      if (m.vis && !deleted) cls += " " + c + "__comment--" + e.vis;
      if (e.guest && !deleted) cls += " " + c + "__comment--guest";
      if (own && !deleted) cls += " " + c + "__comment--own";
      if (deleted) cls += " " + c + "__comment--deleted";
      if (state) cls += " " + c + "__comment--" + state;
      if (isNew) cls += " " + c + "__comment--new";
      var eid = p + "-" + e.id;
      var head = ind + '<article class="' + cls + '" id="' + eid + '"';
      if (!deleted) head += ' aria-labelledby="' + eid + '-by"';
      if (state === "pending") head += ' aria-busy="true"';
      var out = [head + ">"];
      if (m.avatars) {
        if (deleted) out.push(ind + '  <span class="' + c + "__avatar " + c + '__avatar--none" aria-hidden="true"></span>');
        else out.push(ind + '  <span class="' + c + '__avatar" aria-hidden="true">' + esc(e.initials) + "</span>");
      }
      out.push(ind + '  <div class="' + c + '__main">');
      if (deleted) out.push(ind + '    <p class="' + c + "__body " + c + '__body--deleted">' + esc(T.deleted) + "</p>");
      else {
        var mo = state ? "" : more(c, eid, e, m, T, own);
        out.push(ind + '    <div class="' + c + '__head"><p class="' + c + '__meta">' + meta(c, eid, e, m, T, state, isNew) + "</p>" + mo + "</div>");
        out.push(ind + '    <p class="' + c + '__body">' + body(c, e.body) + "</p>");
      }
      if (state === "failed") {
        out.push(ind + '    <div class="' + c + '__failed">' + icon("alert", 16) + '<p class="' + c + '__note">' + esc(T.failed) + "</p>" +
          '<button class="' + c + "__act " + c + '__act--retry" type="button">' + esc(T.retry) + "</button></div>");
      } else if (state !== "pending") {
        var b = bar(c, eid, e, m, T, top, deleted, resolved, own);
        if (b) out.push(ind + '    <div class="' + c + '__bar">' + b + "</div>");
      }
      out.push(ind + "  </div>", ind + "</article>");
      return out;
    }

    function composer(c, p, m, T, ind, t) {
      var reply = t != null;
      var fid = reply ? p + "-" + t.id + "-reply" : p + "-new";
      var draft = m.over && !reply ? m.data.draft_over : "";
      var n = draft.length, mx = m.max, sep = T.sep, over = n > mx;
      var out = [ind + '<form class="' + c + "__composer" + (reply ? " " + c + "__composer--reply" : "") + '">'];
      if (!reply && m.vis) {
        var opts = ["internal", "customer"].map(function (v) {
          return '<label class="' + c + '__opt"><input class="' + c + '__radio" type="radio" name="' + p + '-vis" value="' + v + '"' + (v === "internal" ? " checked" : "") + ">" +
            icon(v === "internal" ? "lock" : "eye", 14) + esc(T["opt_" + v]) + "</label>";
        }).join("");
        out.push(ind + '  <fieldset class="' + c + '__pick"><legend class="' + c + '__legend">' + esc(T.legend) + "</legend>" + opts + "</fieldset>");
      }
      var label;
      if (reply) label = (!!m.deleted && t.id === "c1") ? T.reply_thread : fill(T.reply_to, "name", t.name);
      else label = T.label;
      var hint = !!m.hint && !reply;
      var desc = fid + "-count" + (hint ? " " + fid + "-hint" : "");
      var inv = over ? ' aria-invalid="true"' : "";
      out.push(ind + '  <label class="' + c + '__label" for="' + fid + '">' + esc(label) + "</label>");
      out.push(ind + '  <textarea class="' + c + '__field" id="' + fid + '" name="comment" rows="' + (reply ? 2 : 3) + '" required data-max="' + mx + '" aria-describedby="' + desc + '"' + inv + ">" + esc(draft) + "</textarea>");
      out.push(ind + '  <div class="' + c + '__foot">');
      if (hint) out.push(ind + '    <p class="' + c + '__hint" id="' + fid + '-hint">' + esc(T.hint) + "</p>");
      var text = over ? fill(T.over, "n", num(n - mx, sep)) : fill(fill(T.count, "n", num(n, sep)), "max", num(mx, sep));
      out.push(ind + '    <p class="' + c + "__count" + (over ? " " + c + "__count--over" : "") + '" id="' + fid + '-count" data-count="' + esc(T.count) + '" data-over="' + esc(T.over) + '">' +
        icon("alert", 14, c + "__warn") + '<span class="' + c + '__num">' + esc(text) + "</span></p>");
      out.push(ind + '    <div class="' + c + '__buttons"><button class="' + c + '__button" type="reset" data-discard="' + esc(T.discard) + '">' + esc(T.cancel) + "</button>" +
        '<button class="' + c + "__button " + c + '__button--primary" type="submit">' + esc(reply ? T.send_reply : T.send) + "</button></div>");
      out.push(ind + "  </div>");
      out.push(ind + "</form>");
      return out;
    }

    function thread(c, p, t, m, T, first) {
      var resolved = !!m.resolved && t.id === "c1";
      var out = ["    <li class=\"" + c + "__thread" + (resolved ? " " + c + "__thread--resolved" : "") + '">'];
      var ind = "      ";
      if (resolved) {
        var r = m.data.resolver;
        var w = m.time === "exact" ? r.exact : r.rel;
        var n = String(1 + t.replies.length);
        var who = m.deleted ? "" : '<b class="' + c + '__name">' + esc(t.name) + "</b> · ";
        out.push(ind + '<details class="' + c + '__fold"' + (m.open ? " open" : "") + '><summary class="' + c + '__summary">' + icon("check", 16) +
          '<span class="' + c + '__sum">' + who + esc(fill(T.resolved, "name", r.name)) + ' · <time datetime="' + r.iso + '" title="' + esc(r.exact) + '">' + esc(w) + "</time>" +
          " · " + esc(fill(T.count_n, "n", n)) + "</span>" + icon("chevron", 16, c + "__chev") + "</summary>");
        ind = "        ";
      }
      out = out.concat(comment(c, p, t, m, T, ind, true, resolved));
      if (t.replies.length) {
        out.push(ind + '<ol class="' + c + '__replies">');
        t.replies.forEach(function (r) {
          out.push(ind + "  <li>");
          out = out.concat(comment(c, p, r, m, T, ind + "    ", false, resolved));
          out.push(ind + "  </li>");
        });
        out.push(ind + "</ol>");
      }
      if (m.replying && first && !resolved && !m.readonly) out = out.concat(composer(c, p, m, T, ind, t));
      if (resolved) out.push("      </details>");
      out.push("    </li>");
      return out;
    }

    function render(look, m0, uid) {
      var m = Object.assign({}, D.base, m0);
      var c = "cmt-" + look.id, p = uid || "discussion", T = m.ui, Dt = m.data;
      var mods = m.size && m.size !== "m" ? " " + c + "--" + m.size : "";
      var attrs = 'class="' + c + mods + '" aria-labelledby="' + p + '-title" data-ug="comments"';
      if (m.loading) attrs += ' aria-busy="true"';
      if (m.lang) attrs += ' lang="' + m.lang + '"';
      if (m.dir) attrs += ' dir="' + m.dir + '"';
      var busy = !!(m.loading || m.empty);
      var shown = busy ? [] : Dt.threads.filter(function (t) { return m.only == null || m.only.indexOf(t.id) > -1; });
      var mine = null;
      if (!busy && (m.pending || m.failed)) mine = Object.assign({}, Dt.mine, { state: m.failed ? "failed" : "pending" });
      var total = 0;
      shown.forEach(function (t) {
        total += 1 + t.replies.length;
        if (m.deleted && t.id === "c1") total -= 1;
      });
      var title = esc(T.title) + (shown.length ? ' <span class="' + c + '__total">' + total + "</span>" : "");
      var out = ["<section " + attrs + ">", '  <h2 class="' + c + '__title" id="' + p + '-title">' + title + "</h2>"];
      var status = "";
      if (m.loading) status = T.loading;
      else if (mine && m.failed) status = T.st_failed;
      else if (m["new"] && shown.some(function (t) { return t.id === "c2"; })) status = fill(T.st_new, "name", Dt.new_by);
      out.push('  <p class="' + c + '__status" role="status">' + esc(status) + "</p>");
      if (m.loading) {
        out.push('  <div class="' + c + '__skeleton" aria-hidden="true"><span class="' + c + '__bone"></span><span class="' + c + '__bone"></span><span class="' + c + '__bone"></span></div>');
      } else if (m.list === false) {
        // the list is left out (the composer on its own)
      } else if (!shown.length && !mine) {
        out.push('  <div class="' + c + '__empty">' + icon("comment", 20) + '<p class="' + c + '__note">' + esc(m.readonly ? T.empty_ro : T.empty) + "</p></div>");
      } else {
        out.push('  <ol class="' + c + '__list">');
        shown.forEach(function (t, i) { out = out.concat(thread(c, p, t, m, T, i === 0)); });
        if (mine) {
          out.push('    <li class="' + c + '__thread">');
          out = out.concat(comment(c, p, mine, m, T, "      ", true, false));
          out.push("    </li>");
        }
        out.push("  </ol>");
      }
      if (m.readonly) {
        out.push('  <p class="' + c + '__locked">' + icon("lock", 16) + "<span>" + esc(T.locked) + ' <a class="' + c + '__link" href="#request-access">' + esc(T.access) + "</a></span></p>");
      } else if (m.composer !== false) {
        out = out.concat(composer(c, p, m, T, "  "));
      }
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
  else (root.UGRender = root.UGRender || {}).comments = make;
})(this);
