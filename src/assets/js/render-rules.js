/* Kalai Kit · render-rules.js · the rule builder, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_rules_model.py; the data (base, parts) comes from that
   file through the page. tools/check.py runs both over every look, size, state, content case, edge case and part
   combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function e(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function opsOf(text) {
    return text.split("|").map(function (x) { var n = x.indexOf(":"), k = x.slice(0, n); return [k.replace(/!+$/, ""), x.slice(n + 1), /!$/.test(k)]; });
  }
  function make(D) {
    function render(look, m0, uid) {
      var m = Object.assign({}, D.base, m0), c = "rules-" + look.id, mods = m.size && m.size !== "m" ? " " + c + "--" + m.size : "";
      uid = uid || "rules";
      var attrs = ['class="' + c + mods + '"', 'aria-label="' + e(m.title) + '"', 'data-ug="rules"'].concat(Object.keys(m.ops).map(function (k) { return "data-ops-" + e(k) + '="' + e(m.ops[k]) + '"'; }));
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      function find(list, k) { return list.filter(function (y) { return y.k === k; })[0]; }
      function opts(fields, now) {
        return fields.map(function (x) {
          var more = (x.type ? ' data-type="' + e(x.type) + '"' : "") + (x.options ? ' data-options="' + e(x.options) + '"' : "") + (x.pre ? ' data-pre="' + e(x.pre) + '"' : "");
          return '<option value="' + e(x.k) + '"' + more + (x.k === now ? " selected" : "") + ">" + e(x.t) + "</option>";
        }).join("");
      }
      function value(x, r, bad, noval) {
        if (noval || !x.type) return '<span class="' + c + '__val"></span>';
        var name = ' aria-label="' + e(m.w_value) + ": " + e(x.t) + '"', wrong = bad ? ' aria-invalid="true" aria-describedby="' + uid + '-why"' : "";
        if (x.type === "choice") {
          var o = x.options.split("|").map(function (y) { return "<option" + (y === r.v ? " selected" : "") + ">" + e(y) + "</option>"; }).join("");
          return '<span class="' + c + '__val"><label class="' + c + '__pick"><span class="' + c + '__sr">' + e(m.w_value) + ": " + e(x.t) + '</span><select class="' + c + '__in"' + wrong + ">" + o + "</select></label></span>";
        }
        var kind = x.type === "date" ? ' type="date"' : x.type === "number" ? ' type="text" inputmode="decimal"' : ' type="text"', pre = x.pre ? ' data-pre="' + e(x.pre) + '"' : "";
        return '<span class="' + c + '__val"' + pre + '><input class="' + c + '__in"' + kind + ' value="' + e(r.v) + '" autocomplete="off"' + name + wrong + "></span>";
      }
      function cross(what) { return '<button class="' + c + '__remove" type="button" aria-label="' + e(m.remove) + ": " + e(what) + '"></button>'; }
      function joiner(i, join) { return i === 0 ? "" : join === "all" ? m.w_and : m.w_or; }
      function row(r, i, join, pad) {
        var x = find(m.fields, r.f), bad = !!r.bad, o = opsOf(m.ops[x.type]);
        var ops = o.map(function (y) { return '<option value="' + e(y[0]) + '"' + (y[0] === r.o ? " selected" : "") + ">" + e(y[1]) + "</option>"; }).join("");
        var noval = o.some(function (y) { return y[0] === r.o && y[2]; });
        var why = bad ? "\n" + pad + '  <p class="' + c + '__why" id="' + uid + '-why">' + e(m.why) + "</p>" : "";
        return pad + '<li class="' + c + '__row">\n' + pad + '  <span class="' + c + '__and">' + e(joiner(i, join)) + "</span>\n" +
          pad + '  <label class="' + c + '__pick"><span class="' + c + '__sr">' + e(m.w_when) + '</span><select class="' + c + "__in " + c + '__field">' + opts(m.fields, r.f) + "</select></label>\n" +
          pad + '  <label class="' + c + '__pick"><span class="' + c + '__sr">' + e(m.w_op) + '</span><select class="' + c + "__in " + c + '__op">' + ops + "</select></label>\n" +
          pad + "  " + value(x, r, bad, noval) + "\n" + pad + "  " + cross(x.t) + why + "\n" + pad + "</li>";
      }
      function group(rows, join, pad, deep) {
        var out = [], lead = deep ? "" : e(m.w_when) + " ";
        var pick = '<label class="' + c + "__pick " + c + '__pick--join"><span class="' + c + '__sr">' + e(m.w_match) + '</span><select class="' + c + "__in " + c + '__join"><option value="all"' + (join === "all" ? " selected" : "") + ">" + e(m.w_all) + "</option>" +
          '<option value="any"' + (join === "any" ? " selected" : "") + ">" + e(m.w_any) + '</option></select></label> <span class="' + c + '__rest">' + e(m.w_rest) + "</span>";
        out.push(rows.length ? pad + '<p class="' + c + '__word">' + lead + pick + "</p>" : pad + '<p class="' + c + '__word">' + lead + '<span class="' + c + '__rest">' + e(m.w_empty) + "</span></p>");
        out.push(pad + '<ul class="' + c + '__list">' + (rows.length ? "" : "</ul>"));
        rows.forEach(function (r, i) {
          if (r.rows) {
            out.push(pad + '  <li class="' + c + "__row " + c + '__row--nest">\n' + pad + '    <span class="' + c + '__and">' + e(joiner(i, join)) + "</span>\n" + pad + '    <div class="' + c + '__group" role="group" aria-label="' + e(m.add_group) + '">');
            out = out.concat(group(r.rows, r.join, pad + "      ", true));
            out.push(pad + "    </div>\n" + pad + "  </li>");
          } else out.push(row(r, i, join, pad + "  "));
        });
        if (rows.length) out.push(pad + "</ul>");
        var more = deep || !m.group_on ? "" : ' <button class="' + c + '__add" type="button" data-add="group">' + e(m.add_group) + "</button>";
        out.push(pad + '<div class="' + c + '__adds"><button class="' + c + '__add" type="button" data-add="row">' + e(m.add) + "</button>" + more + "</div>");
        return out;
      }
      var out = ["<form " + attrs.join(" ") + ">"];
      if (m.title_on) out.push('  <h3 class="' + c + '__title">' + e(m.title) + "</h3>");
      out.push('  <div class="' + c + "__part " + c + '__part--if" role="group" aria-label="' + e(m.w_when) + '">');
      out = out.concat(group(m.rows, m.join, "    ", false));
      out.push("  </div>", '  <div class="' + c + "__part " + c + '__part--then" role="group" aria-label="' + e(m.w_then) + '">', '    <p class="' + c + '__word">' + e(m.w_then) + "</p>", '    <ul class="' + c + '__list">');
      m["do"].forEach(function (r, i) {
        var x = find(m.acts, r.f), gone = m["do"].length > 1 ? " " + cross(x.t) : "";
        out.push('      <li class="' + c + "__row " + c + '__row--do"><span class="' + c + '__and">' + (i ? e(m.w_and) : "") + '</span> <label class="' + c + '__pick"><span class="' + c + '__sr">' + e(m.w_then) + '</span><select class="' + c + "__in " + c + '__field">' + opts(m.acts, r.f) + "</select></label> " + value(x, r, false) + gone + "</li>");
      });
      out.push("    </ul>", '    <div class="' + c + '__adds"><button class="' + c + '__add" type="button" data-add="do">' + e(m.add_do) + "</button></div>", "  </div>");
      if (m.count_on || m.bad || m.undo_on) {
        var cls = m.bad ? " " + c + "__count--bad" : "", undo = m.undo_on ? ' <button class="' + c + '__undo" type="button">' + e(m.undo) + "</button>" : "";
        out.push('  <div class="' + c + '__foot"><p class="' + c + "__count" + cls + '" role="status">' + e(m.bad || m.count) + "</p>" + undo + "</div>");
      }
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
  else (root.UGRender = root.UGRender || {}).rules = make;
})(this);
