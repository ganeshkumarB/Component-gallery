/* Kalai Kit: the version compare renderer for the Inspector. A line-for-line port of render() and compose() in
   styles/_diff_model.py; tools/check.py runs both over every state, content case, edge case and Inspector
   combination and fails the build if a single character differs. Data (base model, bones, parts) comes from the page,
   so the two can't drift apart. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }

  function fill(tpl, kw) {
    Object.keys(kw).forEach(function (k) { tpl = tpl.split("{" + k + "}").join(String(kw[k])); });
    return tpl;
  }

  function make(D) {
    function label(m, v) {
      return v.name + (m.dates && v.date ? " · " + v.date : "");
    }

    /* [[…]] around the words that differ becomes <del> on the older side and <ins> on the newer one */
    function marks(c, t, tag) {
      return esc(t).split("[[").join("<" + tag + ' class="' + c + "__" + tag + '">').split("]]").join("</" + tag + ">");
    }

    /* what changed, in words: "3 lines added, 2 removed" */
    function summary(m, na, nr) {
      if (m.summary) return m.summary;
      var a = fill(m.sum_added[na === 1 ? 0 : 1], { n: na });
      if (!nr) return a;
      if (!na) return fill(m.sum_removed[nr === 1 ? 0 : 1], { n: nr });
      return fill(m.sum_join, { a: a, r: fill(m.sum_also[nr === 1 ? 0 : 1], { n: nr }) });
    }

    /* the cells of one version in one row: line number, sign, text. kind: "" unchanged, "add" or "del" */
    function side(c, m, s, n, kind, text, tag) {
      var mid = s === "b" ? " " + c + "__mid" : "";
      var no = m.numbers ? '<td class="' + c + "__no " + c + "__" + s + mid + '" role="cell">' + n + "</td>" : "";
      var sign = "";
      if (kind) sign = '<span aria-hidden="true">' + (kind === "add" ? "+" : "−") + '</span><span class="' + c + '__sr">' + esc(kind === "add" ? m.added : m.removed) + "</span>";
      var note = tag ? ' <span class="' + c + '__tag">' + esc(tag) + "</span>" : "";
      var ltr = m.code ? ' dir="ltr"' : "";       /* code reads left to right, whatever the page does */
      return no + '<td class="' + c + "__sign " + c + "__" + s + (m.numbers ? "" : mid) + '" role="cell">' + sign + "</td>" +
        '<td class="' + c + "__text " + c + "__" + s + '" role="cell"' + ltr + ">" + text + note + "</td>";
    }

    /* the side that has no such line: one empty cell that says so */
    function empty(c, m, s) {
      var mid = s === "b" ? " " + c + "__mid" : "";
      return '<td class="' + c + "__void " + c + "__" + s + mid + '" role="cell" colspan="' + (m.numbers ? 3 : 2) + '"><span class="' + c + '__sr">' + esc(m.absent) + "</span></td>";
    }

    function heads(c, m, s, v) {
      var mid = s === "b" ? " " + c + "__mid" : "";
      var no = m.numbers ? '<th class="' + c + "__col " + c + "__col--no " + c + "__" + s + mid + '" role="columnheader" scope="col"><span class="' + c + '__sr">' + esc(fill(m.col_no, { v: v.name })) + "</span></th>" : "";
      var when = m.dates && v.date ? ' <span class="' + c + '__when">' + esc(v.date) + "</span>" : "";
      return no + '<th class="' + c + "__col " + c + "__col--sign " + c + "__" + s + (m.numbers ? "" : mid) + '" role="columnheader" scope="col"><span class="' + c + '__sr">' + esc(fill(m.col_sign, { v: v.name })) + "</span></th>" +
        '<th class="' + c + "__col " + c + "__col--text " + c + "__" + s + '" role="columnheader" scope="col">' + esc(v.name) + when + "</th>";
    }

    function render(look, model, uid) {
      var m = Object.assign({}, D.base, model);
      uid = uid || "diff";
      var c = "diff-" + look.id;
      var old = m.old, neu = m["new"], rows = m.rows;
      var na = rows.filter(function (r) { return "+~".indexOf(r.k) > -1; }).length;
      var nr = rows.filter(function (r) { return "-~".indexOf(r.k) > -1; }).length;
      var state = m.state;
      if (!state && !na && !nr) state = "same";
      var table = !state;
      var vs;
      if (m.only === "new") vs = fill(m.vs_new, { b: label(m, neu) });
      else if (m.only === "old") vs = fill(m.vs_old, { a: label(m, old), b: neu.name });
      else vs = fill(m.vs, { a: label(m, old), b: label(m, neu) });
      var count = state === "loading" ? "" : state === "error" ? m.error_title : state === "same" ? m.same_title : summary(m, na, nr);
      /* the lines, numbered on each side, then gathered into parts: a long run of unchanged lines is a part that can fold */
      var items = [], a = m.start[0], b = m.start[1];
      (table ? rows : []).forEach(function (r, i) {
        var k = r.k, cells;
        if (k === "=") cells = side(c, m, "a", a, "", esc(r.t), "") + side(c, m, "b", b, "", esc(r.t), "");
        else if (k === "-") cells = side(c, m, "a", a, "del", marks(c, r.t, "del"), r.tag) + empty(c, m, "b");
        else if (k === "+") cells = empty(c, m, "a") + side(c, m, "b", b, "add", marks(c, r.t, "ins"), r.tag);
        else cells = side(c, m, "a", a, "del", marks(c, r.a, "del"), "") + side(c, m, "b", b, "add", marks(c, r.b, "ins"), r.tag);
        if (k !== "+") a += 1;
        if (k !== "-") b += 1;
        var kind = k === "=" ? "same" : k === "-" ? "del" : k === "+" ? "add" : "chg";
        var cur = m.sel === i ? ' aria-current="true"' : "";
        var lines = ['<tr class="' + c + "__row " + c + "__row--" + kind + '" role="row"' + cur + ">" + cells + "</tr>"];
        if (m.comment.at === i) {
          lines.push('<tr class="' + c + '__talk" role="row"><td class="' + c + '__remark" role="cell" colspan="' + (m.numbers ? 6 : 4) + '">' +
            '<strong class="' + c + '__who">' + esc(m.comment.who) + '</strong> <span class="' + c + '__said">' + esc(m.comment.text) + "</span></td></tr>");
        }
        items.push([k, lines]);
      });
      var parts = [], i = 0, j, run, got;
      while (i < items.length) {
        j = i;
        while (j < items.length && items[j][0] === "=") j += 1;
        run = !!m.fold_min && j - i >= m.fold_min;
        if (!run) j = i + 1;          /* a changed line, or an unchanged one in a run too short to fold */
        got = [];
        items.slice(i, j).forEach(function (it) { got = got.concat(it[1]); });
        if (!run && parts.length && !parts[parts.length - 1][0]) parts[parts.length - 1][1] = parts[parts.length - 1][1].concat(got);
        else parts.push([run, got]);
        i = j;
      }
      var runs = parts.some(function (p) { return p[0]; });
      var stack = !!m.only || (m.view === "unified" && !m["switch"]);
      var mods = "";
      if (table) mods = (m.code ? " " + c + "--code" : "") + (m.numbers ? "" : " " + c + "--plain") + (stack ? " " + c + "--stack" : "");
      var attrs = ['class="' + c + mods + '"'];
      if (m.lang) attrs.push('lang="' + m.lang + '"');
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      if (runs && !m.nojs) {
        attrs.push('data-ug="diff"');
        m.unchanged.forEach(function (u) { attrs.push("data-" + u[0] + '="' + esc(u[1]) + '"'); });
      }
      var out = ["<div " + attrs.join(" ") + ">", '  <div class="' + c + '__top">',
        '    <p class="' + c + '__sum">' + (count ? '<strong class="' + c + '__what">' + esc(count) + "</strong> " : "") + '<span class="' + c + '__vs">' + esc(vs) + "</span></p>"];
      if (table && m["switch"] && !m.only) {
        var picks = ["split", "unified"].map(function (v) {
          return '<label class="' + c + '__pick"><input class="' + c + '__radio" type="radio" name="' + uid + '-view" value="' + v + '"' + (m.view === v ? " checked" : "") + '><span class="' + c + '__opt">' + esc(m[v]) + "</span></label>";
        }).join("");
        out.push('    <fieldset class="' + c + '__switch"><legend class="' + c + '__sr">' + esc(m.legend) + "</legend>" + picks + "</fieldset>");
      }
      out.push("  </div>");
      if (state === "loading") {
        var bones = D.bones.map(function (w) { return '<span class="' + c + '__bone" style="--_b: ' + w + '%"></span>'; }).join("");
        /* the status sits beside the busy box, never inside it: a busy region silences the live regions it holds */
        return out.concat(['  <div class="' + c + '__scroll" aria-busy="true"><div class="' + c + '__bones" aria-hidden="true">' + bones + "</div></div>",
          '  <p class="' + c + '__status" role="status">' + esc(m.loading_text) + "</p>", "</div>"]).join("\n");
      }
      if (state === "error") {
        var bad = m.failed === "old" ? old : neu, good = m.failed === "old" ? neu : old;
        return out.concat(['  <div class="' + c + '__scroll"><div class="' + c + "__state " + c + '__state--fail" role="alert">',
          '    <p class="' + c + '__msg"><strong class="' + c + '__lead">' + esc(fill(m.error_lead, { v: bad.name })) + "</strong> " + esc(fill(m.error_text, { v: good.name })) + "</p>",
          '    <a class="' + c + '__retry" href="' + esc(m.retry_href) + '">' + esc(m.retry) + "</a>", "  </div></div>", "</div>"]).join("\n");
      }
      if (state === "same") {
        return out.concat(['  <div class="' + c + '__scroll"><div class="' + c + '__state">',
          '    <p class="' + c + '__msg"><strong class="' + c + '__lead">' + esc(m.same_lead) + "</strong> " + esc(m.same_text) + "</p>", "  </div></div>", "</div>"]).join("\n");
      }
      var cap = esc(fill(m.caption, { a: old.name, b: neu.name }));
      var region = m.code ? ' role="region" aria-label="' + cap + '" tabindex="0"' : "";
      out = out.concat(['  <div class="' + c + '__scroll"' + region + ">", '    <table class="' + c + '__table" role="table">', '      <caption class="' + c + '__sr">' + cap + "</caption>",
        '      <thead class="' + c + '__head" role="rowgroup"><tr class="' + c + '__cols" role="row">' + heads(c, m, "a", old) + heads(c, m, "b", neu) + "</tr></thead>"]);
      parts.forEach(function (p) {
        out.push('      <tbody class="' + c + "__part" + (p[0] ? " " + c + "__run" : "") + '" role="rowgroup"' + (p[0] && m.folded ? " data-folded" : "") + ">");
        p[1].forEach(function (x) { out.push("        " + x); });
        out.push("      </tbody>");
      });
      return out.concat(["    </table>", "  </div>", "</div>"]).join("\n");
    }

    /* the panel choices, then content, then state, then the parts switched on: compose() in the model */
    function compose(content, state, parts, controls) {
      var m = Object.assign({}, controls || {}, content || {}, state || {});
      D.parts.forEach(function (p) {
        if (parts.indexOf(p.id) > -1) Object.assign(m, p.m || {});
        else if (p.off) Object.assign(m, p.off);
      });
      return m;
    }
    return { render: render, compose: compose };
  }

  if (typeof module !== "undefined" && module.exports) module.exports = make;
  else (root.UGRender = root.UGRender || {}).diff = make;
})(this);
