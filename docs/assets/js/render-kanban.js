/* UI Gallery · render-kanban.js · the kanban board, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_kanban_model.py; the data (base strings, columns, cards,
   icons, parts) comes from that file through the page. tools/check.py runs both over every look, layout, size, state,
   content case, edge case and part combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function fill(t, kw) { Object.keys(kw).forEach(function (k) { t = t.split("{" + k + "}").join(String(kw[k])); }); return t; }
  function make(D) {
    var PICKED = D.picked;
    function icon(name, size) { return D.svg.replace(/\{s\}/g, String(size || 16)).replace("{p}", D.icons[name]); }

    function board(m) {
      var cols = {};
      D.cols.forEach(function (k) { cols[k.id] = D.cards.filter(function (x) { return x.col === k.id; }); });
      if (m.over) cols.progress = cols.progress.concat(D.over);
      if (m.many) cols.todo = cols.todo.concat(D.many);
      if (m.empty) cols.review = [];
      if (m.picked) {
        var card = D.cards.filter(function (x) { return x.id === PICKED[0]; })[0];
        D.cols.forEach(function (k) { cols[k.id] = cols[k.id].filter(function (x) { return x.id !== PICKED[0]; }); });
        var lst = cols[PICKED[1]], i = Math.min(PICKED[2], lst.length);
        cols[PICKED[1]] = lst.slice(0, i).concat([card], lst.slice(i));
      }
      return cols;
    }

    function count(c, tpl, n, lim) {
      return esc(tpl).split("{n}").join('<span class="' + c + '__n">' + n + "</span>").split("{max}").join(String(lim));
    }

    function panel(c, m, uid, num, x, pos) {
      var cols, spots, head, ind;
      if (x) {
        var here = board(m)[x.col].length;
        cols = D.cols.map(function (k) {
          return '<option value="' + k.id + '"' + (k.id === x.col ? " selected" : "") + ">" +
            esc(k.id === x.col ? fill(m.current, { col: m.cols[k.id] }) : m.cols[k.id]) + "</option>";
        }).join("");
        spots = "";
        for (var i = 0; i < here; i++) spots += '<option value="' + (i + 1) + '"' + (i === pos ? " selected" : "") + ">" + (i + 1) + "</option>";
        head = '<div class="' + c + '__panel" id="' + uid + '-move" role="group" aria-label="' + esc(fill(m.move_label, { id: num })) + '"';
        ind = "          ";
      } else {
        cols = D.cols.map(function (k) { return '<option value="' + k.id + '">' + esc(m.cols[k.id]) + "</option>"; }).join("");
        spots = '<option value="1">1</option>';
        head = '<div class="' + c + '__panel" id="' + uid + '-move" role="group" aria-label="' + esc(m.move) + '"';
        ind = "  ";
      }
      head += ' data-label="' + esc(m.move_label) + '" data-current="' + esc(m.current) + '"' + (x ? "" : " hidden") + ">";
      return [ind + head,
        ind + '  <label class="' + c + '__field">' + esc(m.field_col) + '<span class="' + c + '__pick"><select class="' + c + '__select">' + cols + "</select>" + icon("chev", 14) + "</span></label>",
        ind + '  <label class="' + c + '__field">' + esc(m.field_pos) + '<span class="' + c + '__pick"><select class="' + c + '__select">' + spots + "</select>" + icon("chev", 14) + "</span></label>",
        ind + '  <div class="' + c + '__actions"><button class="' + c + "__btn " + c + '__btn--primary" type="button">' + esc(m.do_move) + "</button>" +
          '<button class="' + c + '__btn" type="button">' + esc(m.cancel) + "</button></div>",
        ind + "</div>"];
    }

    function card(c, m, x, uid, pos) {
      var cid = x.id, num = "INV-" + x.id, kid = uid + "-k" + cid;
      var locked = !!m.locked && cid === D.locked;
      var picked = !!m.picked && cid === PICKED[0];
      var menu = !!m.menu && cid === PICKED[0] && !locked;
      var why = locked && !!m.locked_why;
      var mods = " " + c + "__card--" + x.prio;
      if (m.blocked && cid === D.blocked) mods += " " + c + "__card--blocked";
      if (locked) mods += " " + c + "__card--locked";
      if (picked) mods += " " + c + "__card--picked";
      if (m.dragging && cid === PICKED[0]) mods += " " + c + "__card--dragging";
      var off = locked ? ' aria-disabled="true"' : "";
      var desc = why ? kid + "-why" : uid + "-hint";
      var grip = '<button class="' + c + '__grip" type="button" aria-label="' + esc(fill(m.pick, { id: num })) + '" aria-pressed="' + (picked ? "true" : "false") + '"' +
        ' aria-describedby="' + desc + '"' + off + ">" + icon("grip", 16) + "</button>";
      var out = ['      <li class="' + c + '__item">',
        '        <article class="' + c + "__card" + mods + '" aria-labelledby="' + kid + "-id " + kid + '">',
        '          <div class="' + c + '__top"><span class="' + c + '__id" id="' + kid + '-id">' + num + '</span><span class="' + c + '__prio">' + icon(x.prio, 14) + esc(m.prio[x.prio]) + "</span>" + grip + "</div>",
        '          <h4 class="' + c + '__ctitle" id="' + kid + '">' + esc(m.titles[cid]) + "</h4>"];
      if (m.labels_on && x.labels.length) {
        out.push('          <ul class="' + c + '__labels" aria-label="' + esc(m.labels_sr) + '">' + x.labels.map(function (lb) { return '<li class="' + c + '__label">' + esc(m.labels[lb]) + "</li>"; }).join("") + "</ul>");
      }
      if (m.blocked && cid === D.blocked) {
        out.push('          <p class="' + c + '__flag">' + icon("block", 14) + "<span><strong>" + esc(m.blocked_word) + "</strong> " + esc(m.blocked_why) + "</span></p>");
      }
      if (m.failed && cid === D.failed) out.push('          <p class="' + c + '__flag">' + icon("alert", 14) + "<span>" + esc(m.failed_text) + "</span></p>");
      if (why) out.push('          <p class="' + c + '__lock" id="' + kid + '-why">' + icon("lock", 14) + "<span>" + esc(m.locked_why) + "</span></p>");
      var who = x.who
        ? '<span class="' + c + '__who" role="img" aria-label="' + esc(fill(m.assignee, { name: m.people[x.who] })) + '">' + esc(m.initials[x.who]) + "</span>"
        : '<span class="' + c + "__who " + c + '__who--none" role="img" aria-label="' + esc(m.unassigned) + '">' + icon("user", 14) + "</span>";
      var meta = who;
      if (m.details_on) {
        var due = m.dues[cid];
        if (x.late) meta += '<span class="' + c + "__due " + c + '__due--late">' + icon("clock", 14) + esc(m.late) + " · " + esc(due) + "</span>";
        else meta += '<span class="' + c + '__due">' + icon("cal", 14) + '<span class="' + c + '__sr">' + esc(m.due_sr) + " </span>" + esc(due) + "</span>";
        if (x.comments) {
          meta += '<span class="' + c + '__comments">' + icon("chat", 14) + '<span aria-hidden="true">' + x.comments + "</span>" +
            '<span class="' + c + '__sr">' + esc(fill(m.comments_sr, { n: x.comments })) + "</span></span>";
        }
      }
      if (!m.no_move) {
        var ctl = menu ? ' aria-expanded="true" aria-controls="' + uid + '-move"' : ' aria-expanded="false"';
        if (locked) ctl += off + (why ? ' aria-describedby="' + kid + '-why"' : "");
        meta += '<button class="' + c + '__move" type="button" aria-label="' + esc(fill(m.move_label, { id: num })) + '"' + ctl + ">" + icon("move", 14) + esc(m.move) + "</button>";
      }
      out.push('          <div class="' + c + '__meta">' + meta + "</div>");
      if (menu) out = out.concat(panel(c, m, uid, num, x, pos));
      out.push("        </article>", "      </li>");
      return out;
    }

    function render(look, m0, uid) {
      var m = Object.assign({}, D.base, m0); uid = uid || "board";
      var c = "kb-" + look.id;
      var busy = !!m.loading, err = !!m.error;
      var lst = m.view === "list";
      var mods = lst ? " " + c + "--list" : "";
      if (m.size && m.size !== "m") mods += " " + c + "--" + m.size;
      var attrs = ['class="' + c + mods + '"', 'aria-labelledby="' + uid + '-title"'];
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      attrs.push('data-ug="kanban"');
      var out = ["<section " + attrs.join(" ") + ">", '  <div class="' + c + '__head">', '    <h2 class="' + c + '__title" id="' + uid + '-title">' + esc(m.board) + "</h2>"];
      if (m.views_on) {
        out.push('    <div class="' + c + '__views" role="group" aria-label="' + esc(m.views) + '">' +
          '<button class="' + c + '__view" type="button" aria-pressed="' + (lst ? "false" : "true") + '">' + icon("board", 16) + esc(m.view_board) + "</button>" +
          '<button class="' + c + '__view" type="button" aria-pressed="' + (lst ? "true" : "false") + '">' + icon("list", 16) + esc(m.view_list) + "</button></div>");
      }
      var hint = c + "__hint" + (m.help_on ? "" : " " + c + "__sr");
      out.push('    <p class="' + hint + '" id="' + uid + '-hint">' + esc(m.hint) + "</p>", "  </div>");
      var cols = board(m), lv = m.live, said = "";
      if (m.picked && !busy && !err) {
        var here = cols[PICKED[1]];
        var at = here.map(function (x) { return x.id; }).indexOf(PICKED[0]);
        said = fill(lv.moved, { col: m.cols[PICKED[1]], pos: at + 1, n: here.length });
      }
      out.push('  <p class="' + c + '__live" role="status" data-picked="' + esc(lv.picked) + '" data-moved="' + esc(lv.moved) + '" data-dropped="' + esc(lv.dropped) + '"' +
        ' data-cancelled="' + esc(lv.cancelled) + '" data-over="' + esc(lv.over) + '">' + esc(said) + "</p>");
      if (err) {
        out.push('  <div class="' + c + "__msg " + c + '__msg--error" role="alert">' + icon("alert", 18) + '<p class="' + c + '__msgtext">' + esc(m.error_text) + "</p>" +
          '<button class="' + c + '__btn" type="button">' + esc(m.retry) + "</button></div>", "</section>");
        return out.join("\n");
      }
      if (busy) out.push('  <p class="' + c + '__msg" role="status">' + esc(m.loading_text) + "</p>");
      out.push('  <div class="' + c + '__cols"' + (busy ? ' aria-busy="true"' : "") + ">");
      D.cols.forEach(function (k, i) {
        var key = k.id, cards = cols[k.id];
        var n = cards.length, name = m.cols[k.id];
        var lim = m.limits_on && k.limit ? k.limit : null;
        var over = !!lim && n > lim && !busy;
        var folded = !!m.collapsed && key === D.collapsed;
        var target = (!!m.picked || !!m.dragging) && key === PICKED[1] && !busy;
        var cm = "";
        if (over) cm += " " + c + "__col--over";
        if (folded) cm += " " + c + "__col--collapsed";
        if (n === 0 && !busy) cm += " " + c + "__col--empty";
        if (target) cm += " " + c + "__col--target";
        var extra = ' data-col="' + key + '"';
        if (lim) extra += ' data-limit="' + lim + '" style="--_fill: ' + Math.min(100, Math.floor(100 * n / lim)) + '%"';
        out.push('    <section class="' + c + "__col" + cm + '" aria-labelledby="' + uid + "-c" + i + '"' + extra + ">");
        var title = '<span class="' + c + '__name">' + esc(name) + "</span>";
        if (!busy) {
          title += '<span class="' + c + '__count" aria-hidden="true">' + count(c, lim ? m.limit_fmt : m.count_fmt, n, lim) + "</span>" +
            '<span class="' + c + '__sr">' + count(c, lim ? m.limit_sr : m.count_sr, n, lim) + "</span>";
          if (lim) title += '<span class="' + c + '__over"' + (over ? "" : " hidden") + ">" + icon("alert", 14) + esc(m.over_word) + "</span>";
        }
        var fold = "";
        if (m.fold_on || folded) {
          fold = '<button class="' + c + '__fold" type="button" aria-expanded="' + (folded ? "false" : "true") + '" aria-controls="' + uid + "-l" + i + '"' +
            ' aria-label="' + esc(fill(m.fold, { col: name })) + '">' + icon("fold", 16) + "</button>";
        }
        out.push('      <div class="' + c + '__colhead"><h3 class="' + c + '__coltitle" id="' + uid + "-c" + i + '">' + title + "</h3>" + fold + "</div>");
        out.push('      <ol class="' + c + '__list" id="' + uid + "-l" + i + '"' + (folded ? " hidden" : "") + ">");
        if (busy) {
          out.push('        <li class="' + c + '__skel" aria-hidden="true"></li><li class="' + c + '__skel" aria-hidden="true"></li>');
        } else {
          cards.forEach(function (x, j) {
            if (m.dragging && key === PICKED[1] && j === PICKED[2]) out.push('        <li class="' + c + '__drop" aria-hidden="true"></li>');
            out = out.concat(card(c, m, x, uid, j));
          });
        }
        out.push("      </ol>");
        if (!busy && m.prompts[key]) out.push('      <p class="' + c + '__empty"' + (n === 0 ? "" : " hidden") + ">" + esc(m.prompts[key]) + "</p>");
        out.push("    </section>");
      });
      out.push("  </div>");
      if (!busy && !m.menu && !m.no_move) out = out.concat(panel(c, m, uid, "", null, 0));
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
  else (root.UGRender = root.UGRender || {}).kanban = make;
})(this);
