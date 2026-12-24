/* Comparison tables: the browser's copy of render() and compose() in styles/_compare_model.py. The Inspector uses it
   to redraw the specimen and the code as controls change. It must return the same string as the Python: tools/check.py
   runs both over every state and fails the build when they differ. Change one, change the other. */
(function (root) {
  "use strict";

  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }

  function fill(tpl, kw) {
    Object.keys(kw).forEach(function (k) { tpl = tpl.split("{" + k + "}").join(kw[k]); });
    return tpl;
  }

  function make(D) {
    function svg(name) {
      return D.svg.split("{s}").join("16").split("{p}").join(D.icons[name]);
    }

    /* The note a cell value carries (0 for none). */
    function note(v) {
      return v !== null && typeof v === "object" ? parseInt(v.n || 0, 10) : 0;
    }

    /* One value cell: text as it is, or an icon with the words; a note marker and its sentence when the cell has one. */
    function cell(c, m, v, used) {
      if (m.loading) return '<td class="' + c + '__cell"><span class="' + c + '__bone" aria-hidden="true"></span></td>';
      var n = note(v), mod, inner;
      if (v !== null && typeof v === "object") v = v.v;
      if (v === true) {
        mod = " " + c + "__cell--yes";
        inner = svg("yes") + '<span class="' + c + '__word">' + esc(m.yes) + "</span>";
      } else if (v === false) {
        mod = " " + c + "__cell--no";
        inner = svg("no") + '<span class="' + c + '__word">' + esc(m.no) + "</span>";
      } else {
        mod = "";
        inner = esc(v);
      }
      if (used.indexOf(n) > -1) {
        var k = String(used.indexOf(n) + 1);
        inner += '<sup class="' + c + '__ref" aria-hidden="true">' + k + "</sup>" +
          '<span class="' + c + '__sr">' + esc(fill(m.note_sr, { n: k, text: m.notes[n - 1] })) + "</span>";
      }
      return '<td class="' + c + "__cell" + mod + '">' + inner + "</td>";
    }

    /* The row of buttons: a link per plan, and plain text where the plan is the one they have. */
    function acts(c, m, plans) {
      var cells = "";
      plans.forEach(function (p) {
        var inner;
        if (m.loading) {
          inner = '<span class="' + c + '__bone" aria-hidden="true"></span>';
        } else if (p.id === m.current) {
          inner = '<span class="' + c + '__now">' + svg("yes") + esc(m.current_text) + "</span>";
        } else {
          var prim = p.id === m.rec ? " " + c + "__cta--primary" : "";
          inner = '<a class="' + c + "__cta" + prim + '" href="#' + p.id + '">' + esc(p.cta) + "</a>";
        }
        cells += '<td class="' + c + '__cell">' + inner + "</td>";
      });
      return '<tr class="' + c + '__row"><th class="' + c + '__feat" scope="row"><span class="' + c + '__sr">' + esc(m.act_label) + "</span></th>" + cells + "</tr>";
    }

    function render(look, m0, uid) {
      var m = Object.assign({}, D.base, m0 || {});
      var c = "cmp-" + look.id;
      uid = uid || "compare";
      var busy = !!m.loading;
      var idx = [];
      m.plans.forEach(function (p, i) { if (m.show.indexOf(p.id) > -1) idx.push(i); });
      idx = idx.slice(0, D.maxPlans);
      var plans = idx.map(function (i) { return m.plans[i]; });
      var ids = plans.map(function (p) { return p.id; });
      var shown = m.shown || m.rec || "";
      if (ids.indexOf(shown) < 0) shown = ids[0];
      var groups = m.groups;
      if (!m.groups_on) {
        var all = [];
        m.groups.forEach(function (g) { g.rows.forEach(function (r) { all.push(r); }); });
        groups = [{ name: "", rows: all }];
      }
      /* the notes the cells on screen point at, numbered in the order they appear */
      var used = [];
      if (m.notes_on && !busy) {
        groups.forEach(function (g) {
          g.rows.forEach(function (r) {
            idx.forEach(function (i) {
              var n = note(r.vals[i]);
              if (n && n <= m.notes.length && used.indexOf(n) < 0) used.push(n);
            });
          });
        });
      }
      var mods = (m.sticky ? " " + c + "--sticky" : "") + (busy ? " " + c + "--loading" : "");
      var attrs = ['class="' + c + mods + '"'];
      if (m.lang) attrs.push('lang="' + m.lang + '"');
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      var out = ["<div " + attrs.join(" ") + ">"];
      if (m.switch_on && plans.length > 1) {
        out.push('  <fieldset class="' + c + '__switch">', '    <legend class="' + c + '__legend">' + esc(m.legend) + "</legend>");
        var said = "";
        plans.forEach(function (p, i) {
          var ck = p.id === shown ? " checked" : "";
          out.push('    <label class="' + c + '__pick"><input class="' + c + '__radio" type="radio" name="' + uid + '-plan" value="' + (i + 1) + '"' + ck + "><span>" + esc(p.name) + "</span></label>");
          said += "<span>" + esc(fill(m.said, { plan: p.name, i: String(i + 1), n: String(plans.length) })) + "</span>";
        });
        out.push("  </fieldset>", '  <p class="' + c + '__said" role="status">' + said + "</p>");
      }
      if (busy) out.push('  <p class="' + c + '__sr" role="status">' + esc(m.loading_text) + "</p>");
      out.push('  <div class="' + c + '__scroll" role="region" aria-label="' + esc(m.caption) + '" tabindex="0">');
      out.push('    <table class="' + c + '__table"' + (busy ? ' aria-busy="true"' : "") + ">");
      var cap = c + "__caption" + (m.caption_on ? "" : " " + c + "__sr");
      out.push('      <caption class="' + cap + '">' + esc(m.caption) + "</caption>");
      var cols = "";
      for (var k = 0; k < plans.length + 1; k++) cols += '<col class="' + c + '__col">';
      out.push('      <colgroup class="' + c + '__cols">' + cols + "</colgroup>");
      out.push('      <thead class="' + c + '__head">');
      var head = '<th class="' + c + '__corner" scope="col"><span class="' + c + '__sr">' + esc(m.corner) + "</span></th>";
      plans.forEach(function (p) {
        var rec = p.id === m.rec, cur = p.id === m.current;
        var cls = c + "__plan" + (rec ? " " + c + "__plan--rec" : "") + (cur ? " " + c + "__plan--current" : "");
        var badge = (rec ? ' <span class="' + c + '__badge">' + esc(m.rec_label) + "</span>" : "") +
          (cur ? ' <span class="' + c + "__badge " + c + '__badge--now">' + esc(m.current_label) + "</span>" : "");
        head += '<th class="' + cls + '" scope="col"><span class="' + c + '__name">' + esc(p.name) + "</span>" + badge + "</th>";
      });
      out.push('        <tr class="' + c + '__plans">' + head + "</tr>");
      if (m.prices_on) {
        var cells = "";
        plans.forEach(function (p) {
          if (busy) {
            cells += '<td class="' + c + '__cell"><span class="' + c + '__bone" aria-hidden="true"></span></td>';
          } else {
            var per = p.per ? ' <span class="' + c + '__per">' + esc(p.per) + "</span>" : "";
            cells += '<td class="' + c + '__cell"><span class="' + c + '__num">' + esc(p.price) + "</span>" + per + "</td>";
          }
        });
        out.push('        <tr class="' + c + '__row"><th class="' + c + '__feat" scope="row">' + esc(m.price_label) + "</th>" + cells + "</tr>");
      }
      if (m.actions_on) out.push("        " + acts(c, m, plans));
      out.push("      </thead>");
      groups.forEach(function (g) {
        out.push('      <tbody class="' + c + '__group">');
        if (g.name) out.push('        <tr class="' + c + '__grow"><th class="' + c + '__ghead" scope="rowgroup">' + esc(g.name) + "</th></tr>");
        g.rows.forEach(function (r) {
          var cells = idx.map(function (i) { return cell(c, m, r.vals[i], used); }).join("");
          out.push('        <tr class="' + c + '__row"><th class="' + c + '__feat" scope="row">' + esc(r.name) + "</th>" + cells + "</tr>");
        });
        out.push("      </tbody>");
      });
      if (m.foot_on && m.actions_on) out.push('      <tfoot class="' + c + '__foot">', "        " + acts(c, m, plans), "      </tfoot>");
      out.push("    </table>", "  </div>");
      if (used.length) {
        out.push('  <ol class="' + c + '__notes">' + used.map(function (n) { return '<li class="' + c + '__note">' + esc(m.notes[n - 1]) + "</li>"; }).join("") + "</ol>");
      }
      out.push("</div>");
      return out.join("\n");
    }

    /* The model the Inspector shows: content, then the panel control, then state, then the parts switched on. */
    function compose(content, state, parts, controls) {
      var m = Object.assign({}, content || {}, controls || {}, state || {});
      parts = parts || [];
      D.parts.forEach(function (p) {
        if (parts.indexOf(p.id) > -1) Object.assign(m, p.m || {});
        else if (p.off) Object.assign(m, p.off);
      });
      return m;
    }

    return { render: render, compose: compose };
  }

  if (typeof module !== "undefined" && module.exports) module.exports = make;
  else (root.UGRender = root.UGRender || {}).compare = make;
})(this);
