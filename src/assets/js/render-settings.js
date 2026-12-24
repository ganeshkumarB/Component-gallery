/* UI Gallery · render-settings.js · settings panels, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_settings_model.py; the data (base, icons, svg, the poses,
   parts, looks) comes from that file through the page. tools/check.py runs both over every look, state, content case,
   edge case and part combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function sub(s, k, v) { return String(s).split(k).join(String(v)); }
  function make(D) {
    function icon(name, cls, size) {
      return sub(sub(sub(D.svg, "{c}", cls ? ' class="' + cls + '"' : ""), "{s}", size || 14), "{p}", D.icons[name]);
    }

    /* One row. st is the state posed on it ("" for none), parentOff says the setting it depends on is off. */
    function row(c, uid, r, m, st, parentOff, on) {
      var rid = uid + "-" + r.name;
      var kind = r.kind || "switch";
      var saves = kind !== "button";
      var label = String(r.label);
      var locked = !!r.locked || st === "locked";
      var off = !!r.off || st === "disabled" || parentOff;
      var why = r.why || (st === "disabled" ? m.why : "");
      var live = saves && !locked;   /* a row that can change: only these carry the Saved mark and the failure panel */
      var state = (D.row_states.indexOf(st) > -1 && live) ? st : "";
      var attrs = ['class="' + c + "__row" + (r.parent ? " " + c + "__row--child" : "") + '"', 'data-name="' + esc(r.name) + '"'];
      if (r.parent) attrs.push('data-parent="' + esc(r.parent) + '"');
      if (state) attrs.push('data-state="' + state + '"');
      if (r.fail && !m.nojs) attrs.push('data-demo="fail"');
      var said = [rid + "-desc"];
      if (locked) said.push(rid + "-lock");
      if (why && off) said.push(rid + "-why");
      var by = ' aria-describedby="' + said.join(" ") + '"';
      var dis = (locked || off) ? " disabled" : "";
      var out = ["      <div " + attrs.join(" ") + ">", '        <div class="' + c + '__text">'];
      if (saves) {
        var mark = live ? '<span class="' + c + '__mark" aria-hidden="true"><span class="' + c + '__busy"><span class="' + c + '__spin"></span>' + esc(m.saving) + "</span>" +
                   '<span class="' + c + '__done">' + icon("check", "", 12) + esc(m.saved) + "</span></span>" : "";
        out.push('          <div class="' + c + '__name"><label class="' + c + '__label" for="' + rid + '">' + esc(label) + "</label>" + mark + "</div>");
      } else {
        out.push('          <div class="' + c + '__name"><p class="' + c + '__label" id="' + rid + '-label">' + esc(label) + "</p></div>");
      }
      out.push('          <p class="' + c + '__desc" id="' + rid + '-desc">' + esc(r.desc) + "</p>");
      if (locked) out.push('          <p class="' + c + '__lock" id="' + rid + '-lock">' + icon("lock", c + "__key") + "<span>" + esc(r.lock || m.lock) + "</span></p>");
      if (why) out.push('          <p class="' + c + '__why" id="' + rid + '-why"' + (off ? "" : " hidden") + ">" + esc(why) + "</p>");
      out.push("        </div>");
      var ctl;
      if (kind === "switch") {
        ctl = '<input class="' + c + '__input" type="checkbox" role="switch" id="' + rid + '" name="' + esc(r.name) + '"' + by + (on ? " checked" : "") + dis + ">";
      } else if (kind === "select") {
        var opts = r.options.map(function (o) {
          return '<option value="' + esc(o[0]) + '"' + (o[0] === r.value ? " selected" : "") + ">" + esc(o[1]) + "</option>";
        }).join("");
        ctl = '<span class="' + c + '__pick"><select class="' + c + '__select" id="' + rid + '" name="' + esc(r.name) + '"' + by + dis + ">" + opts + "</select>" +
              icon("chev", c + "__chev", 16) + "</span>";
      } else {
        var namedBy = r.full ? "" : ' aria-labelledby="' + rid + " " + rid + '-label"';
        ctl = '<button class="' + c + "__btn" + (r.danger ? " " + c + "__btn--danger" : "") + '" type="button" id="' + rid + '"' + namedBy + by + dis + ">" +
              esc(r.act) + "</button>";
      }
      out.push('        <div class="' + c + '__end">' + ctl + "</div>");
      if (live) {
        var err = sub(r.error || m.error, "{label}", label);
        out.push('        <div class="' + c + '__fail"' + (state === "error" ? "" : " hidden") + ">" + icon("alert", c + "__warn", 16) + '<p class="' + c + '__error" id="' + rid + '-error">' + esc(err) + "</p>" +
                 '<button class="' + c + '__retry" type="button" aria-describedby="' + rid + '-error">' + esc(m.retry) + "</button></div>");
      }
      out.push("      </div>");
      return out;
    }

    function render(look, m0, uid) {
      var m = Object.assign({}, D.base, m0);
      uid = uid || "set";
      var c = "set-" + look.id;
      var secs = m.sections.slice();
      if (m.danger_on && m.danger) secs.push(m.danger);
      var rows = [];
      secs.forEach(function (s) { s.rows.forEach(function (r) { rows.push(r); }); });
      var pose = m.pose || "";
      var target = m.pose_row || (rows.length ? rows[0].name : "");
      var on = {};
      rows.forEach(function (r) { on[r.name] = (D.on_poses.indexOf(pose) > -1 && r.name === target) ? true : !!r.on; });
      var attrs = ['class="' + c + '"'];
      if (m.lang) attrs.push('lang="' + m.lang + '"');
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      if (!m.nojs) attrs.push('data-ug="settings"');
      attrs.push('action="' + esc(m.action) + '" method="post" aria-labelledby="' + uid + '-title"');
      var out = ["<form " + attrs.join(" ") + ">", '  <div class="' + c + '__head">', '    <h2 class="' + c + '__title" id="' + uid + '-title">' + esc(m.title) + "</h2>"];
      if (m.lead_on && m.lead) out.push('    <p class="' + c + '__lead">' + esc(m.lead) + "</p>");
      out.push("  </div>");
      secs.forEach(function (s) {
        out.push('  <section class="' + c + "__section" + (s.danger ? " " + c + "__section--danger" : "") + '" aria-labelledby="' + uid + "-" + s.id + '">');
        out.push('    <h3 class="' + c + '__heading" id="' + uid + "-" + s.id + '">' + esc(s.title) + "</h3>");
        out.push('    <div class="' + c + '__rows">');
        s.rows.forEach(function (r) {
          var st = (pose && r.name === target) ? pose : "";
          var parentOff = !!r.parent && !on[r.parent];
          out = out.concat(row(c, uid, r, m, st, parentOff, on[r.name]));
        });
        out.push("    </div>");
        out.push("  </section>");
      });
      out.push('  <div class="' + c + '__foot"><button class="' + c + '__save" type="submit">' + esc(m.save) + "</button></div>");
      out.push('  <p class="' + c + '__status" role="status" data-on="' + esc(m.said_on) + '" data-off="' + esc(m.said_off) + '" data-set="' + esc(m.said_set) + '"></p>');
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
  else (root.UGRender = root.UGRender || {}).settings = make;
})(this);
