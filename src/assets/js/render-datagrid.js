/* Kalai Kit · render-datagrid.js · data grids, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_datagrid_model.py; the data (base, icons, parts) comes from
   that file through the page. tools/check.py runs both over every look, density, state, content case, edge case and part
   combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function num(n, col, m) {
    var s = String(Math.abs(n)), out = "";
    while (s.length > 3) { out = esc(m.sep) + s.slice(-3) + out; s = s.slice(0, -3); }
    return (n < 0 ? "−" : "") + esc(col.pre || "") + s + out + esc(col.post || "");
  }
  function make(D) {
    function icon(name, size) {
      return '<svg aria-hidden="true" width="' + size + '" height="' + size + '" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round">' + D.icons[name] + "</svg>";
    }
    function render(look, m0, uid) {
      var m = Object.assign({}, D.base, m0);
      uid = uid || "grid";
      var c = "datagrid-" + look.id, cols = m.cols, rows = m.rows, pinned = m.pinned;
      if (m.wide_cols) cols = cols.map(function (x) { return Object.assign({}, x, { w: x.w + (m.wide_cols[x.k] || 0) }); });
      var add = function (a, b) { return a + b; }, width = function (list) { return list.map(function (x) { return x.w; }).reduce(add, 0); };
      var mods = m.size && m.size !== "m" ? " " + c + "--" + m.size : "";
      var attrs = ['class="' + c + mods + '"', 'data-ug="datagrid"', 'data-pinned="' + pinned + '"'];
      if (m.sep !== ",") attrs.push('data-sep="' + esc(m.sep) + '"');
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      if (m.loading_on) attrs.push('data-busy="true"');
      var hide = m.title_on ? "" : ' style="position: absolute; clip-path: inset(50%)"';
      var out = ["<div " + attrs.join(" ") + ">", '  <p class="' + c + '__title" id="' + uid + '-title"' + hide + ">" + esc(m.title) + "</p>",
        '  <div class="' + c + '__scroll" role="region" aria-labelledby="' + uid + '-title" tabindex="0"' + (m.loading_on ? ' aria-busy="true"' : "") + ">",
        '    <table class="' + c + '__table" aria-labelledby="' + uid + '-title" style="width: ' + width(cols) + 'px">',
        "      <colgroup>" + cols.map(function (x) { return '<col style="width: ' + x.w + 'px">'; }).join("") + "</colgroup>"];

      function pin(i, part) {
        if (i >= pinned) return ["", ""];
        var at = width(cols.slice(0, i));
        return [" " + c + "__" + part + "--pin" + (i === pinned - 1 ? " " + c + "__" + part + "--edge" : ""), at ? ' style="--_at: ' + at + 'px"' : ""];
      }

      var head = "";
      cols.forEach(function (x, i) {
        var kind = x.type || "text", p = pin(i, "th");
        var cls = (kind === "number" ? " " + c + "__th--num" : "") + p[0] + (m.head_at === i ? " " + c + "__th--on" : "");
        var a = ' data-key="' + esc(x.k) + '"' + (kind !== "text" ? ' data-type="' + kind + '"' : "");
        if (x.options) a += ' data-options="' + esc(x.options.join("|")) + '"';
        if (x.min !== undefined) a += ' data-min="' + x.min + '"';
        if (x.max !== undefined) a += ' data-max="' + x.max + '"';
        ["whole", "required", "readonly"].forEach(function (f) { if (x[f]) a += " data-" + f; });
        ["pre", "post"].forEach(function (s) { if (x[s]) a += " data-" + s + '="' + esc(x[s]) + '"'; });
        if (m.sort && m.sort[0] === x.k) a += ' aria-sort="' + esc(m.sort[1]) + '"';
        head += '\n        <th class="' + c + "__th" + cls + '" scope="col"' + a + p[1] + '><span class="' + c + '__label">' + esc(x.t) + "</span>" +
          '<button class="' + c + '__pin" type="button" tabindex="-1" aria-pressed="' + (i === pinned - 1) + '" aria-label="' + esc(m.freeze.replace("{}", x.t)) + '">' + icon("pin", 14) + "</button>" +
          '<span class="' + c + "__grip" + (m.grip === i ? " " + c + "__grip--on" : "") + '" aria-hidden="true"></span></th>';
      });
      out.push("      <thead><tr>" + head + "\n      </tr></thead>");
      var body = [], kind;
      if (m.empty_on || m.error_on) {
        kind = m.error_on ? "error" : "empty";
        var role = m.error_on ? ' role="alert"' : "", more = m.error_on ? '<br><button class="' + c + '__retry" type="button">' + esc(m.retry) + "</button>" : "";
        body.push('        <tr><td class="' + c + '__state" colspan="' + cols.length + '"' + role + '><div class="' + c + '__note"><b>' + esc(m[kind + "_title"]) + "</b>" + esc(m[kind + "_text"]) + more + "</div></td></tr>");
        rows = [];
      }
      var at = m.at, rng = m.range;
      rows.forEach(function (row, r) {
        var cells = "";
        cols.forEach(function (x, i) {
          var kind = x.type || "text", v = row[i], p = pin(i, "cell"), st = p[1], a = "", inner;
          var cls = (kind !== "text" ? " " + c + "__cell--" + (kind === "number" ? "num" : kind) : "") + p[0], here = at && at[0] === r && at[1] === i;
          if (m.loading_on) inner = '<span class="' + c + '__bone"></span>';
          else if (v === null) inner = "";
          else if (kind === "number") { a += ' data-v="' + esc(v) + '"'; inner = typeof v === "string" ? esc(v) : num(v, x, m); }
          else if (kind === "check") {
            a += ' data-v="' + !!v + '"';
            inner = '<span class="' + c + "__tick" + (v ? " " + c + "__tick--yes" : "") + '" role="img" aria-label="' + esc(v ? m.yes : m.no) + '">' + (v ? icon("tick", 14) : "") + "</span>";
          } else inner = esc(v);
          if (x.readonly) a += " data-readonly";
          if (here) {
            cls += " " + c + "__cell--on " + c + "__cell--show";
            if (m.mark) cls += " " + c + "__cell--" + m.mark;
            if (m.edit !== undefined) {
              cls += " " + c + "__cell--edit";
              inner = '<input class="' + c + '__input" value="' + esc(m.edit) + '" aria-label="' + esc(x.t) + ", " + esc(row[0]) + '">';
            }
            if (m.bad) a += ' aria-invalid="true"';
          }
          if (rng && rng[0] <= r && r <= rng[2] && rng[1] <= i && i <= rng[3]) a += ' aria-selected="true"';
          var head = i === 0 && !m.loading_on, tag = head ? "th" : "td", scope = head ? ' scope="row"' : "";
          cells += "<" + tag + ' class="' + c + "__cell" + cls + '"' + scope + a + st + ">" + inner + "</" + tag + ">";
        });
        body.push('        <tr class="' + c + '__row">' + cells + "</tr>");
      });
      out = out.concat(["      <tbody>"], body, ["      </tbody>"]);
      if (m.total_on && rows.length && !m.loading_on) {
        var cells = "";
        cols.forEach(function (x, i) {
          var p = pin(i, "cell");
          if (i === 0) cells += '<th class="' + c + "__sum" + p[0] + '" scope="row"' + p[1] + ">" + esc(m.total) + "</th>";
          else if (x.type === "number" && (m.sum_of || ["stock"]).indexOf(x.k) > -1) cells += '<td class="' + c + "__sum " + c + '__sum--num" data-sum>' + num(rows.map(function (r) { return typeof r[i] === "number" ? r[i] : 0; }).reduce(add, 0), x, m) + "</td>";
          else cells += '<td class="' + c + '__sum"></td>';
        });
        out.push("      <tfoot><tr>" + cells + "</tr></tfoot>");
      }
      out.push("    </table>", "  </div>");
      if ((m.add_on || m.status_on) && !m.error_on) {
        out.push('  <div class="' + c + '__foot">');
        if (m.add_on && !m.loading_on) out.push('    <button class="' + c + '__add" type="button">' + icon("plus", 14) + esc(m.add) + "</button>");
        if (m.status_on) {
          var text = m.loading_on ? m.loading : m.empty_on ? "" : m.said || m.status;
          out.push('    <p class="' + c + "__status" + (m.bad ? " " + c + "__status--bad" : "") + '" role="status">' + esc(text) + "</p>");
          out.push('    <button class="' + c + '__undo" type="button"' + (m.undo_on ? "" : " hidden") + ">" + esc(m.undo) + "</button>");
        }
        out.push("  </div>");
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
  else (root.UGRender = root.UGRender || {}).datagrid = make;
})(this);
