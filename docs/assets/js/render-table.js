/* UI Gallery · render-table.js · the table, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_table_model.py; the data (base, icons, parts)
   comes from that file through the page. tools/check.py runs both over every look, density, header, stacking,
   state, content case, edge case and part combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function fill(tpl, kw) { Object.keys(kw).forEach(function (k) { tpl = tpl.split("{" + k + "}").join(kw[k]); }); return tpl; }
  function make(D) {
    var NUM = D.num, SORTED = D.sorted, SORTABLE = D.sortable;
    function icon(name, size, cls) {
      return D.svg.replace("{cls}", cls ? ' class="' + cls + '"' : "").replace(/\{s\}/g, String(size || 16)).replace("{p}", D.icons[name]);
    }

    function render(look, m0, uid) {
      var m = Object.assign({}, D.base, m0); uid = uid || "invoices";
      var c = "table-" + look.id;
      var busy = !!m.loading, empty = !!m.empty, err = !!m.error;
      var rows = (empty || err) ? [] : m.rows;
      var sel = (m.select && !busy) ? (m.selected || []) : [];
      var mods = "";
      if (m.size && m.size !== "m") mods += " " + c + "--" + m.size;
      if (m.sticky) mods += " " + c + "--sticky";
      if (m.stack) mods += " " + c + "--stack";
      if (busy) mods += " " + c + "--loading";
      var attrs = ['class="' + c + mods + '"', 'role="region"'];
      attrs.push(m.caption_on ? 'aria-labelledby="' + uid + '-caption"' : 'aria-label="' + esc(m.caption) + '"');
      attrs.push('tabindex="0"');
      if (busy) attrs.push('aria-busy="true"');
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      var out = ["<div " + attrs.join(" ") + ">"];
      if (busy) out.push('  <p class="' + c + '__sr" role="status">' + esc(m.loading_text) + "</p>");
      if (sel.length) {
        var btns = m.bulk.map(function (b) { return '<button class="' + c + '__btn" type="button">' + esc(b) + "</button>"; }).join("");
        out.push('  <div class="' + c + '__bar"><p class="' + c + '__count" aria-live="polite">' + esc(fill(m.selected_text, { n: String(sel.length) })) + "</p>" + btns + "</div>");
      }
      out.push('  <table class="' + c + '__table">');
      if (m.caption_on) out.push('    <caption class="' + c + '__caption" id="' + uid + '-caption">' + esc(m.caption) + "</caption>");
      var head = [];
      if (m.select) {
        var dis = (busy || !rows.length) ? " disabled" : "";
        head.push('<th class="' + c + "__th " + c + '__th--check" scope="col"><input class="' + c + '__check" type="checkbox" aria-label="' + esc(m.select_all) + '"' + dis + "></th>");
      }
      m.cols.forEach(function (col, i) {
        var num = i === NUM ? " " + c + "__th--num" : "";
        if (m.sort && SORTABLE.indexOf(i) > -1) {
          var on = i === SORTED;
          var sort = on ? ' aria-sort="descending"' : "";
          head.push('<th class="' + c + "__th" + num + '" scope="col"' + sort + '><button class="' + c + '__sort" type="button">' + esc(col) + icon(on ? "down" : "updown", 14) + "</button></th>");
        } else {
          head.push('<th class="' + c + "__th" + num + '" scope="col">' + esc(col) + "</th>");
        }
      });
      if (m.actions) head.push('<th class="' + c + "__th " + c + '__th--act" scope="col"><span class="' + c + '__sr">' + esc(m.actions_col) + "</span></th>");
      out.push("    <thead><tr>" + head.join("") + "</tr></thead>");
      var span = m.cols.length + (m.select ? 1 : 0) + (m.actions ? 1 : 0);
      out.push("    <tbody>");
      var cells, i, r;
      if (busy) {
        for (r = 0; r < 4; r++) {
          cells = m.select ? '<td class="' + c + "__td " + c + '__td--check"><span class="' + c + '__skel" aria-hidden="true"></span></td>' : "";
          for (i = 0; i < m.cols.length; i++) {
            cells += '<td class="' + c + "__td" + (i === NUM ? " " + c + "__td--num" : "") + '"><span class="' + c + '__skel" aria-hidden="true"></span></td>';
          }
          if (m.actions) cells += '<td class="' + c + "__td " + c + '__td--act"></td>';
          out.push('      <tr class="' + c + '__row">' + cells + "</tr>");
        }
      } else if (empty || err) {
        var body = err
          ? icon("alert", 20) + '<p class="' + c + '__state-title">' + esc(m.error_title) + '</p><p class="' + c + '__state-text">' + esc(m.error_text) + "</p>" +
            '<button class="' + c + '__btn" type="button">' + esc(m.retry) + "</button>"
          : '<p class="' + c + '__state-title">' + esc(m.empty_title) + '</p><p class="' + c + '__state-text">' + esc(m.empty_text) + "</p>" +
            '<button class="' + c + "__btn " + c + '__btn--primary" type="button">' + esc(m.empty_action) + "</button>";
        out.push('      <tr><td class="' + c + '__state" colspan="' + span + '">' + body + "</td></tr>");
      } else {
        var stack = !!m.stack;
        rows.forEach(function (row, r) {
          cells = "";
          if (m.select) {
            cells += '<td class="' + c + "__td " + c + '__td--check"><input class="' + c + '__check" type="checkbox" aria-label="' + esc(fill(m.select_row, { id: row[0] })) + '"' +
              (sel.indexOf(r) > -1 ? " checked" : "") + "></td>";
          }
          row.forEach(function (val, i) {
            var lab = stack ? ' data-label="' + esc(m.cols[i]) + '"' : "";
            var inner;
            if (i === 0) inner = '<span class="' + c + '__id">' + esc(val) + "</span>";
            else if (i === 2) inner = '<span class="' + c + "__status " + c + "__status--" + val + '"><span class="' + c + '__dot" aria-hidden="true"></span>' + esc(m.status[val]) + "</span>";
            else inner = esc(val);
            cells += '<td class="' + c + "__td" + (i === NUM ? " " + c + "__td--num" : "") + '"' + lab + ">" + inner + "</td>";
          });
          if (m.actions) {
            cells += '<td class="' + c + "__td " + c + '__td--act"><button class="' + c + '__act" type="button" aria-label="' + esc(fill(m.actions_label, { id: row[0] })) + '">' +
              icon("dots", 16) + "</button></td>";
          }
          out.push('      <tr class="' + c + '__row">' + cells + "</tr>");
        });
      }
      out.push("    </tbody>");
      if (m.total_on && rows.length && !busy) {
        var lead = span - (m.cols.length - NUM) - (m.actions ? 1 : 0);
        var tail = m.actions ? '<td class="' + c + "__td " + c + '__td--act"></td>' : "";
        out.push('    <tfoot class="' + c + '__foot"><tr><th class="' + c + '__total" scope="row" colspan="' + lead + '">' + esc(m.total_label) + "</th>" +
          '<td class="' + c + "__td " + c + '__td--num">' + esc(m.total) + "</td>" + tail + "</tr></tfoot>");
      }
      out.push("  </table>");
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
  else (root.UGRender = root.UGRender || {}).table = make;
})(this);
