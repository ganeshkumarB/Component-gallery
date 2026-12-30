/* Kalai Kit · render-approval.js · the approval chain, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_approval_model.py; the data (base, parts) comes from that
   file through the page. tools/check.py runs both over every look, viewer, size, state, content case, edge case and
   part combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function make(D) {
    function render(look, m0) {
      var m = Object.assign({}, D.base, m0), c = "approval-" + look.id, mods = m.size && m.size !== "m" ? " " + c + "--" + m.size : "";
      var attrs = ['class="' + c + mods + '"', 'aria-label="' + esc(m.title) + '"', 'data-ug="approval"', 'data-state="' + m.state + '"'];
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      var out = ["<section " + attrs.join(" ") + ">", '  <div class="' + c + '__head">', '    <h3 class="' + c + '__title">' + esc(m.title) + "</h3>", '    <p class="' + c + '__status" role="status">' + esc(m.status) + "</p>", "  </div>",
        '  <ol class="' + c + '__steps">'];
      m.steps.forEach(function (s) {
        var now = s.is === "waiting" ? ' aria-current="step"' : "", when = s.when ? ' <span class="' + c + '__when">' + esc(s.when) + "</span>" : "";
        out.push('    <li class="' + c + '__step" data-is="' + s.is + '"' + now + ">");
        out.push('      <span class="' + c + '__face" aria-hidden="true">' + esc(s.ini) + '<span class="' + c + '__mark"></span></span>');
        out.push('      <div class="' + c + '__who"><b class="' + c + '__name">' + esc(s.name) + '</b> <span class="' + c + '__role">' + esc(s.role) + "</span></div>");
        out.push('      <div class="' + c + '__said"><span class="' + c + '__is">' + esc(s.word) + "</span>" + when + "</div>");
        if (s.note && m.note_on) out.push('      <p class="' + c + '__note">' + esc(s.note) + "</p>");
        out.push("    </li>");
      });
      out.push("  </ol>");
      function btn(part, value, text, off) { return '      <button class="' + c + "__btn " + c + "__" + part + '" type="submit" name="decision" value="' + value + '"' + (off || "") + ">" + esc(text) + "</button>"; }
      function dis(k) { return m.busy === k || m.busy === "all" ? ' aria-disabled="true"' : ""; }
      var acts = [];
      if (m.undo_on) acts.push(btn("undo", "undo", m.undo));
      else if (m.state === "open" && m.me === "approver") acts = m.asking ? [btn("cancel", "cancel", m.cancel), btn("back", "back", m.back)] : [btn("back", "back", m.back, dis("back")), btn("approve", "approve", m.approve, dis("approve"))];
      else if (m.state === "open" && m.me === "asker") acts = [btn("withdraw", "withdraw", m.withdraw, dis("withdraw")), btn("remind", "remind", m.remind, dis("remind"))];
      if (acts.length) {
        out.push('  <form class="' + c + '__form">');
        if (m.asking) {
          var wrong = m.bad ? ' aria-invalid="true"' : "";
          var opts = m.steps.filter(function (s) { return s.is === "sent" || s.is === "approved"; }).map(function (s) { return "<option>" + esc(s.name) + "</option>"; }).join("");
          out.push('    <div class="' + c + '__ask">',
            '      <label class="' + c + '__field">' + esc(m.q_why) + ' <textarea class="' + c + '__input" name="reason" rows="2"' + wrong + ">" + esc(m.why) + "</textarea></label>",
            '      <label class="' + c + '__field">' + esc(m.q_to) + ' <span class="' + c + '__pick"><select class="' + c + '__input" name="to">' + opts + "</select></span></label>",
            "    </div>");
        }
        if (m.bad) out.push('    <p class="' + c + '__bad" role="alert">' + esc(m.bad) + "</p>");
        out = out.concat(['    <div class="' + c + '__acts">'], acts, ["    </div>", "  </form>"]);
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
  else (root.UGRender = root.UGRender || {}).approval = make;
})(this);
