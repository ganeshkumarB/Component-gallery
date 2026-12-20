/* UI Gallery · render-permissions.js · the permission matrix, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_permissions_model.py; the data (base, icons, parts)
   comes from that file through the page. tools/check.py runs both over every look, density, header, narrow mode,
   state, content case, edge case and part combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function fill(tpl, kw) { Object.keys(kw).forEach(function (k) { tpl = tpl.split("{" + k + "}").join(kw[k]); }); return tpl; }
  function make(D) {
    var BUSY = ' aria-busy="true"';
    function icon(name, size) {
      return D.svg.replace(/\{s\}/g, String(size || 16)).replace("{p}", D.icons[name]);
    }

    function render(look, m0, uid) {
      var m = Object.assign({}, D.base, m0); uid = uid || "roles";
      var c = "perm-" + look.id;
      var ro = !!m.readonly, busy = !!m.loading;
      var st = (ro || busy) ? "" : (m.state || "");
      var roles = m.roles, areas = m.areas, grants = m.grants;
      var perms = {};
      areas.forEach(function (a) { a.perms.forEach(function (p) { perms[p.id] = p; }); });
      var names = {};
      roles.forEach(function (r) { names[r.id] = r.name; });
      var changes = (st === "dirty" || st === "saving" || st === "error") ? (m.changes || []) : [];
      var changed = {};
      changes.forEach(function (x) { changed[x[0] + " " + x[1]] = x; });

      function kind(r, pid) {
        if (r.locked) return "locked";
        if (r.base && (grants[r.base] || []).indexOf(pid) > -1) return "inherited";
        var on = (grants[r.id] || []).indexOf(pid) > -1;
        var x = changed[r.id + " " + pid];
        if (x) on = x[2] !== "remove";
        return on ? "own" : "";
      }
      function label(r, p) { return fill(m.label, { role: r.name, phrase: p.phrase }); }
      function base(r) { return names[r.base] !== undefined ? names[r.base] : ""; }

      var tag = ro ? "section" : "form";
      var mods = "";
      if (m.size && m.size !== "m") mods += " " + c + "--" + m.size;
      if (m.sticky) mods += " " + c + "--sticky";
      if (m.one) mods += " " + c + "--one";
      if (ro) mods += " " + c + "--ro";
      var attrs = ['class="' + c + mods + '"', 'aria-labelledby="' + uid + '-title"', 'aria-describedby="' + uid + '-desc"', 'data-ug="permissions"'];
      if (!ro) {
        attrs.push("novalidate", 'data-one="' + esc(m.one_change) + '"', 'data-many="' + esc(m.many_changes) + '"', 'data-added="' + esc(m.added) + '"',
          'data-removed="' + esc(m.removed) + '"', 'data-why="' + esc(m.dep_why) + '"', 'data-risk="' + esc(m.risk_text) + '"');
        if (st) attrs.push('data-state="' + st + '"');
      }
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      var out = ["<" + tag + " " + attrs.join(" ") + ">", '  <div class="' + c + '__head">',
        '    <h2 class="' + c + '__title" id="' + uid + '-title">' + esc(m.title) + "</h2>",
        '    <p class="' + c + '__desc" id="' + uid + '-desc">' + esc(m.desc) + "</p>", "  </div>"];
      if (ro && m.ro_note) out.push('  <p class="' + c + '__notice">' + icon("lock") + esc(m.ro_note) + "</p>");
      if (m.one) {
        var opts = "";
        roles.forEach(function (r, i) { opts += '<option value="' + r.id + '"' + (i === m.pick ? " selected" : "") + ">" + esc(r.name) + "</option>"; });
        out.push('  <div class="' + c + '__pick"><label class="' + c + '__picklabel" for="' + uid + '-role">' + esc(m.pick_label) + '</label><span class="' + c + '__selbox"><select class="' + c + '__select" id="' + uid + '-role">' + opts + "</select>" + icon("chev", 14) + "</span></div>");
      }
      out.push('  <div class="' + c + '__scroll" role="region" aria-labelledby="' + uid + '-caption" tabindex="0">');
      if (busy) out.push('    <p class="' + c + '__sr" role="status">' + esc(m.loading_text) + "</p>");
      out.push('    <table class="' + c + '__table"' + (busy ? BUSY : "") + ">");
      out.push('      <caption class="' + c + '__caption" id="' + uid + '-caption">' + esc(m.caption) + "</caption>");
      var head = '<th class="' + c + '__corner" scope="col">' + esc(m.corner) + "</th>";
      roles.forEach(function (r) {
        var note = "";
        if (r.locked) note = '<span class="' + c + '__rolenote" id="' + uid + "-" + r.id + '-note">' + icon("lock", 12) + esc(m.locked_text) + "</span>";
        else if (r.base) note = '<span class="' + c + '__rolenote">' + esc(fill(m.custom_text, { base: base(r) })) + "</span>";
        head += '<th class="' + c + '__role" scope="col"><span class="' + c + '__rolename">' + esc(r.name) + "</span>" + note + "</th>";
      });
      out.push("      <thead><tr>" + head + "</tr></thead>");
      var span = roles.length + 1;
      var cells;
      if (busy) {
        out.push('      <tbody class="' + c + '__area">');
        for (var i = 0; i < 5; i++) {
          cells = '<th class="' + c + '__perm" scope="row"><span class="' + c + '__skel" aria-hidden="true"></span></th>';
          roles.forEach(function () { cells += '<td class="' + c + '__cell"><span class="' + c + "__skel " + c + '__skel--box" aria-hidden="true"></span></td>'; });
          out.push('        <tr class="' + c + '__row">' + cells + "</tr>");
        }
        out.push("      </tbody>");
      } else {
        var edit = !ro;
        areas.forEach(function (a) {
          out.push('      <tbody class="' + c + '__area">');
          if (m.all_on && edit) {
            cells = '<th class="' + c + '__gh" scope="rowgroup">' + esc(a.name) + "</th>";
            roles.forEach(function (r) {
              var ks = a.perms.map(function (p) { return kind(r, p.id); });
              var free = ks.filter(function (k) { return k === "own" || k === ""; });
              var n = free.filter(function (k) { return k === "own"; }).length;
              var extra = "";
              if (r.locked) extra = ' checked disabled aria-describedby="' + uid + "-" + r.id + '-note"';
              else if (!free.length) extra = " checked disabled";
              else if (n === free.length) extra = " checked";
              else if (n) extra = " data-mixed";
              cells += '<td class="' + c + "__cell " + c + '__cell--all"><label class="' + c + '__hit"><input class="' + c + '__check" type="checkbox" ' +
                'aria-label="' + esc(fill(m.all_label, { area: a.name, role: r.name })) + '" data-ug="perm-all" data-role="' + r.id + '"' + extra + "></label></td>";
            });
            out.push('        <tr class="' + c + '__grow">' + cells + "</tr>");
          } else {
            out.push('        <tr class="' + c + '__grow"><th class="' + c + '__gh" scope="rowgroup" colspan="' + span + '">' + esc(a.name) + "</th></tr>");
          }
          a.perms.forEach(function (p) {
            var th = '<span class="' + c + '__name">' + esc(p.name) + "</span>";
            if (p.risk && m.risk_on) th += '<span class="' + c + '__risk">' + icon("alert", 12) + esc(m.risk_text) + "</span>";
            if (m.desc_on && p.desc) th += '<span class="' + c + '__pdesc">' + esc(p.desc) + "</span>";
            if (p.needs) th += '<span class="' + c + '__needs">' + esc(fill(m.needs_text, { perm: perms[p.needs].name })) + "</span>";
            cells = '<th class="' + c + '__perm" scope="row">' + th + "</th>";
            roles.forEach(function (r) {
              var k = kind(r, p.id);
              var x = (k === "own" || k === "") ? changed[r.id + " " + p.id] : null;
              var cls = c + "__cell" + ((k === "locked" || k === "inherited") ? " " + c + "__cell--" + k : "");
              var ch = (x && edit) ? ' data-changed="' + (x[2] === "remove" ? "remove" : "add") + '"' : "";
              var nid = uid + "-" + r.id + "-" + p.id;
              var note = "";
              if (k === "inherited") note = fill(m.inherited_text, { base: base(r) });
              else if (x && edit) note = x[2] === "remove" ? m.removed : x[2] === "add" ? m.added : m.added + ": " + fill(m.dep_why, { perm: perms[x[3]].name });
              var inner;
              if (ro) {
                if (k) inner = '<span class="' + c + "__val " + c + '__val--on">' + icon("check") + '<span class="' + c + '__sr">' + esc(m.allowed) + "</span></span>";
                else inner = '<span class="' + c + "__val " + c + '__val--off"><span aria-hidden="true">—</span><span class="' + c + '__sr">' + esc(m.denied) + "</span></span>";
                if (note) inner += '<span class="' + c + '__note">' + esc(note) + "</span>";
              } else {
                var a2 = ['class="' + c + '__check"', 'type="checkbox"', 'aria-label="' + esc(label(r, p)) + '"', 'data-role="' + r.id + '"', 'data-perm="' + p.id + '"'];
                if (p.needs) a2.push('data-needs="' + p.needs + '"');
                if (p.risk && m.risk_on) a2.push("data-risk");
                if (x && x[2] === "dep") a2.push('data-by="' + x[3] + '"');
                if (k) a2.push("checked");
                if (k === "locked" || k === "inherited") a2.push("disabled");
                if (k === "locked") a2.push('aria-describedby="' + uid + "-" + r.id + '-note"');
                else if (note) a2.push('aria-describedby="' + nid + '"');
                var lock = k === "locked" ? '<span class="' + c + '__lock">' + icon("lock", 14) + "</span>" : "";
                inner = '<label class="' + c + '__hit"><input ' + a2.join(" ") + "></label>" + lock;
                if (note) inner += '<span class="' + c + '__note" id="' + nid + '">' + esc(note) + "</span>";
              }
              cells += '<td class="' + cls + '"' + ch + ">" + inner + "</td>";
            });
            out.push('        <tr class="' + c + '__row">' + cells + "</tr>");
          });
          out.push("      </tbody>");
        });
      }
      out.push("    </table>", "  </div>");
      if (m.bar && !ro && !busy) {
        var n = changes.length;
        var count = n === 1 ? m.one_change : m.many_changes.replace("{n}", String(n));
        var text = ({ dirty: count, saving: m.saving_text, saved: m.saved_text, error: m.failed_text })[st] || "";
        var items = "";
        changes.forEach(function (x) {
          var r = roles.filter(function (y) { return y.id === x[0]; })[0];
          var p = perms[x[1]];
          var gone = x[2] === "remove";
          var why = x[2] === "dep" ? ' <span class="' + c + '__why">(' + esc(fill(m.dep_why, { perm: perms[x[3]].name })) + ")</span>" : "";
          var risk = (p.risk && m.risk_on && !gone) ? ' <span class="' + c + '__risk">' + icon("alert", 12) + esc(m.risk_text) + "</span>" : "";
          items += '<li class="' + c + "__chg " + c + "__chg--" + (gone ? "remove" : "add") + '"><span class="' + c + '__chgword">' + esc(gone ? m.removed : m.added) + "</span> " +
            esc(label(r, p)) + why + risk + "</li>";
        });
        var dis = st === "saving" ? ' aria-disabled="true"' : "";
        out.push('  <div class="' + c + '__bar">',
          '    <div class="' + c + '__sum"><p class="' + c + '__status" role="status">' + esc(text) + '</p><ul class="' + c + '__changes">' + items + "</ul></div>",
          '    <div class="' + c + '__actions"><button class="' + c + "__btn " + c + '__btn--discard" type="reset"' + dis + ">" + esc(m.discard) + "</button>" +
          '<button class="' + c + "__btn " + c + '__btn--primary" type="submit"' + dis + ">" + esc(m.save) + "</button></div>",
          "  </div>");
      }
      out.push("</" + tag + ">");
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
  else (root.UGRender = root.UGRender || {}).permissions = make;
})(this);
