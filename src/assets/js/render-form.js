/* UI Gallery · render-form.js · the form section, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_form_model.py; the data (base, icons, parts)
   comes from that file through the page. tools/check.py runs both over every look, layout, state, content
   case, edge case and part combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function make(D) {
    function icon(name, size) { return D.svg.replace(/\{s\}/g, String(size || 16)).replace("{p}", D.icons[name]); }

    function render(look, m0, uid) {
      var m = Object.assign({}, D.base, m0); uid = uid || "workspace";
      var c = "form-" + look.id;
      var ro = !!m.readonly, off = !!m.disabled;
      var st = ro || off ? "" : (m.state || "");
      var group = m.group_on ? m.group : null;
      var every = m.fields.concat(group ? [group] : []);
      var invalid = m.invalid || [];
      var bad = st === "error" ? every.filter(function (f) { return invalid.indexOf(f.id) > -1; }) : [];
      var ids = bad.map(function (f) { return f.id; });
      var n = bad.length;
      var req = m.required || [];
      var tag = ro ? "section" : "form";
      var mods = (m.cols ? " " + c + "--cols" : "") + (ro ? " " + c + "--ro" : "");
      var attrs = ['class="' + c + mods + '"', 'aria-labelledby="' + uid + '-title"'];
      if (m.desc_on) attrs.push('aria-describedby="' + uid + '-desc"');
      if (!ro) {
        attrs.push("novalidate", 'data-ug="form"', 'data-unsaved="' + esc(m.unsaved) + '"');
        if (st) attrs.push('data-state="' + (st === "failed" ? "error" : st) + '"');
        if (st === "saving") attrs.push('aria-busy="true"');
      }
      if (m.dir) attrs.push('dir="' + m.dir + '"');

      function has(list, x) { return list.indexOf(x) > -1; }
      function mark(f) {
        if (m.mark === "required") return has(req, f.id) ? ' <span class="' + c + '__mark">(' + esc(m.req_text) + ")</span>" : "";
        return has(req, f.id) ? "" : ' <span class="' + c + '__mark">(' + esc(m.opt_text) + ")</span>";
      }
      function err(f) { return m.err_text || f.err; }
      function described(f, fid) {
        var out = (m.hints && f.hint ? [fid + "-hint"] : []).concat(has(ids, f.id) ? [fid + "-msg"] : []);
        return out.length ? ' aria-describedby="' + out.join(" ") + '"' : "";
      }
      function hintLines(f, fid) {
        return m.hints && f.hint ? ['          <p class="' + c + '__hint" id="' + fid + '-hint">' + esc(f.hint) + "</p>"] : [];
      }
      function msgLines(f, fid) {
        return has(ids, f.id) ? ['          <p class="' + c + '__msg" id="' + fid + '-msg">' + icon("alert") + esc(err(f)) + "</p>"] : [];
      }
      function value(f) { return has(ids, f.id) ? f.bad : f.value; }

      function field(f) {
        var fid = uid + "-" + f.id;
        var a = ['class="' + c + '__input"', 'id="' + fid + '"', 'name="' + f.id + '"'];
        if (f.type !== "select") a.push('type="' + (f.type || "text") + '"', 'value="' + esc(value(f)) + '"');
        if (f.auto) a.push('autocomplete="' + f.auto + '"');
        if (has(req, f.id)) a.push("required");
        if (has(ids, f.id)) a.push('aria-invalid="true"');
        var tail = described(f, fid) + (off ? " disabled" : "");
        var out = ['      <div class="' + c + '__field">',
          '        <label class="' + c + '__label" for="' + fid + '">' + esc(f.label) + mark(f) + "</label>",
          '        <div class="' + c + '__control">'];
        if (f.type === "select") {
          var opts = f.options.map(function (o) {
            return '<option value="' + o.value + '"' + (o.value === value(f) ? " selected" : "") + ">" + esc(o.label) + "</option>";
          }).join("");
          out.push('          <span class="' + c + '__pick"><select ' + a.join(" ") + tail + ">" + opts + "</select></span>");
        } else {
          out.push("          <input " + a.join(" ") + tail + ">");
        }
        return out.concat(hintLines(f, fid), msgLines(f, fid), ["        </div>", "      </div>"]);
      }

      function radios(g) {
        var gid = uid + "-" + g.id;
        var out = ['      <fieldset class="' + c + "__field " + c + "__field--wide " + c + '__group" id="' + gid + '"' + described(g, gid) + ">",
          '        <legend class="' + c + '__label">' + esc(g.legend) + mark(g) + "</legend>",
          '        <div class="' + c + '__control">'].concat(hintLines(g, gid), ['          <div class="' + c + '__options">']);
        g.options.forEach(function (o) {
          var a = ['class="' + c + '__radio"', 'type="radio"', 'name="' + g.id + '"', 'value="' + o.value + '"'];
          if (o.value === value(g)) a.push("checked");
          if (has(req, g.id)) a.push("required");
          if (has(ids, g.id)) a.push('aria-invalid="true"');
          if (off) a.push("disabled");
          out.push('            <label class="' + c + '__option"><input ' + a.join(" ") + "><span>" + esc(o.label) + "</span></label>");
        });
        return out.concat(["          </div>"], msgLines(g, gid), ["        </div>", "      </fieldset>"]);
      }

      function shown(f) {
        if (f.options && f.options.length) {
          var hit = f.options.filter(function (o) { return o.value === f.value; });
          return hit.length ? hit[0].label : "";
        }
        return f.value;
      }
      function row(label, text, wide) {
        var empty = text ? "" : " " + c + "__value--empty";
        return '      <div class="' + c + "__field" + (wide ? " " + c + "__field--wide" : "") + '"><dt class="' + c + '__label">' + esc(label) + "</dt>" +
          '<dd class="' + c + "__control " + c + "__value" + empty + '">' + esc(text || m.empty_value) + "</dd></div>";
      }

      var out = ["<" + tag + " " + attrs.join(" ") + ">", '  <div class="' + c + '__head">',
        '    <h2 class="' + c + '__title" id="' + uid + '-title">' + esc(m.title) + "</h2>"];
      if (m.desc_on) out.push('    <p class="' + c + '__desc" id="' + uid + '-desc">' + esc(m.desc) + "</p>");
      out.push("  </div>", '  <div class="' + c + '__body">');
      if (n && !m.summary_off) {
        var title = n === 1 ? m.sum_one : m.sum_many.replace("{n}", String(n));
        out.push('    <div class="' + c + '__summary" role="alert" tabindex="-1" aria-labelledby="' + uid + '-sum" data-ug="form-summary">');
        out.push('      <h3 class="' + c + '__sumtitle" id="' + uid + '-sum">' + icon("alert") + esc(title) + "</h3>");
        out.push('      <ul class="' + c + '__sumlist">');
        bad.forEach(function (f) { out.push('        <li><a class="' + c + '__sumlink" href="#' + uid + "-" + f.id + '">' + esc(err(f)) + "</a></li>"); });
        out.push("      </ul>", "    </div>");
      }
      var note = ro ? m.ro_note : off ? m.off_note : "";
      if (note) out.push('    <p class="' + c + '__notice">' + icon(ro ? "lock" : "info") + esc(note) + "</p>");
      if (ro) {
        out.push('    <dl class="' + c + '__grid">');
        m.fields.forEach(function (f) { out.push(row(f.label, shown(f), false)); });
        if (group) out.push(row(group.legend, shown(group), true));
        out.push("    </dl>");
      } else {
        out.push('    <div class="' + c + '__grid">');
        m.fields.forEach(function (f) { out = out.concat(field(f)); });
        if (group) out = out.concat(radios(group));
        out.push("    </div>");
        if (m.bar) {
          var texts = { dirty: m.unsaved, saving: m.saving_text, saved: m.saved_text, failed: m.failed_text,
            error: n === 1 ? m.bar_one : m.bar_many.replace("{n}", String(n)) };
          var text = Object.prototype.hasOwnProperty.call(texts, st) ? texts[st] : "";
          var dis = st === "saving" ? ' aria-disabled="true"' : off ? " disabled" : "";
          out.push('    <div class="' + c + '__bar">',
            '      <p class="' + c + '__status" role="status">' + esc(text) + "</p>",
            '      <div class="' + c + '__actions"><button class="' + c + "__btn " + c + '__btn--discard" type="reset"' + dis + ">" + esc(m.discard) + "</button>" +
            '<button class="' + c + "__btn " + c + '__btn--primary" type="submit"' + dis + ">" + esc(m.save) + "</button></div>",
            "    </div>");
        }
      }
      out.push("  </div>", "</" + tag + ">");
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
  else (root.UGRender = root.UGRender || {}).form = make;
})(this);
