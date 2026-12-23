/* UI Gallery · render-onboarding.js · onboarding checklists, rendered in the browser for the Inspector.
   A line-for-line port of render(), tally() and compose() in styles/_onboarding_model.py; the data (base, the padlock,
   parts, looks) comes from that file through the page. tools/check.py runs both over every look, state, content case,
   edge case, part and control combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function sub(s, k, v) { return String(s).split(k).join(String(v)); }
  function make(D) {
    /* the state of each step, then done, total and skipped: a skipped step leaves the total, and a step is locked
       only while the step it needs is unfinished */
    function tally(m) {
      var states = m.steps.map(function (s) {
        var sid = s[0];
        return m.done_ids.indexOf(sid) > -1 ? "done" : m.skipped_ids.indexOf(sid) > -1 ? "skipped"
          : sid === m.locked_id && m.done_ids.indexOf(m.requires) < 0 ? "locked" : "todo";
      });
      var k = states.filter(function (x) { return x === "skipped"; }).length;
      return { states: states, n: states.filter(function (x) { return x === "done"; }).length, total: states.length - k, k: k };
    }

    function render(look, m0, uid) {
      var m = Object.assign({}, D.base, m0);
      uid = uid || "setup";
      var c = "onb-" + look.id;
      var t = tally(m), n = t.n, total = t.total, k = t.k;
      var loading = m.state === "loading";
      var complete = !loading && total > 0 && n === total;
      var state = loading ? "loading" : complete ? "complete" : (m.state || "");
      var optional = m.show_optional ? m.optional_ids : [];
      var attrs = ['class="' + c + '"'];
      if (m.lang) attrs.push('lang="' + m.lang + '"');
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      attrs.push('aria-labelledby="' + uid + '-title"');
      if (!m.nojs) attrs.push('data-ug="onboarding"');
      if (m.demo) attrs.push("data-onb-demo");
      if (state) attrs.push('data-state="' + state + '"');
      var out = ["<section " + attrs.join(" ") + ">",
                 '  <div class="' + c + '__head">',
                 '    <h3 class="' + c + '__title" id="' + uid + '-title">' + esc(m.title) + "</h3>"];
      if (m.show_fold && !loading) {
        out.push('    <button class="' + c + '__fold" type="button" aria-controls="' + uid + '-body" data-hide="' + esc(m.hide) + '" data-show="' + esc(m.show) + '" hidden>' +
                 esc(state === "collapsed" ? m.show : m.hide) + "</button>");
      }
      out.push("  </div>");
      if (loading) {
        out.push('  <div class="' + c + '__body" id="' + uid + '-body" aria-busy="true">');
        out.push('    <p class="' + c + '__loading">' + esc(m.loading_text) + "</p>");
        out.push('    <div class="' + c + '__skel" aria-hidden="true">' + new Array(4).join('<span class="' + c + '__bone"></span>') + "</div>");
        out.push("  </div>");
      } else {
        var count = sub(sub(sub(k ? m.count_skipped : m.count_text, "{n}", n), "{total}", total), "{k}", k);
        var pct = total ? Math.floor((200 * n + total) / (2 * total)) : 0;
        var w = m.words;
        out.push('  <div class="' + c + '__progress">');
        out.push('    <p class="' + c + '__count" data-text="' + esc(m.count_text) + '" data-skipped-text="' + esc(m.count_skipped) + '">' + esc(count) + "</p>");
        out.push('    <div class="' + c + '__bar" aria-hidden="true" style="--_p: ' + pct + '"><span class="' + c + '__fill"></span></div>');
        out.push("  </div>");
        out.push('  <div class="' + c + '__body" id="' + uid + '-body">');
        out.push('    <ol class="' + c + '__steps" data-done="' + esc(w.done) + '" data-todo="' + esc(w.todo) + '" data-locked="' + esc(w.locked) + '" data-skipped="' + esc(w.skipped) + '"' +
                 (complete ? " hidden" : "") + ">");
        m.steps.forEach(function (s, i) {
          var sid = s[0], st = t.states[i];
          var opt = optional.indexOf(sid) > -1;
          var a = ['class="' + c + '__step"', 'data-step="' + esc(sid) + '"', 'data-state="' + st + '"'];
          if (opt) a.push("data-optional");
          if (sid === m.locked_id) a.push('data-requires="' + esc(m.requires) + '"');
          if (sid === m.open_id) a.push("data-open");
          var tag = opt ? ' <span class="' + c + '__tag">' + esc(m.tag) + "</span>" : "";
          var why = sid === m.locked_id && m.why ? ' <span class="' + c + '__why"' + (st === "locked" ? "" : " hidden") + ">" + esc(m.why) + "</span>" : "";
          var skip = opt ? '<button class="' + c + '__skip" type="button" hidden>' + esc(m.skip) + "</button>" : "";
          out.push("      <li " + a.join(" ") + ">");
          out.push('        <p class="' + c + '__toggle"><span class="' + c + '__mark" aria-hidden="true">' + (sid === m.locked_id ? D.lock : "") + "</span>" +
                   ' <span class="' + c + '__label"><span class="' + c + '__name">' + esc(s[1]) + "</span>" + tag + why + '</span> <span class="' + c + '__status">' + esc(w[st]) + "</span></p>");
          out.push('        <div class="' + c + '__panel" id="' + uid + "-p" + (i + 1) + '">');
          out.push('          <p class="' + c + '__text">' + esc(s[2]) + "</p>");
          out.push('          <div class="' + c + '__acts"><a class="' + c + '__action" href="' + esc(s[4]) + '">' + esc(s[3]) + "</a>" + skip + "</div>");
          out.push("        </div>");
          out.push("      </li>");
        });
        out.push("    </ol>");
        out.push('    <p class="' + c + '__complete"' + (complete ? "" : " hidden") + '><span class="' + c + '__mark" aria-hidden="true"></span>' +
                 '<span class="' + c + '__complete-text">' + esc(m.complete_text) + '</span> <a class="' + c + '__next" href="' + esc(m.next_href) + '">' + esc(m.next_label) + "</a></p>");
        if (m.show_dismiss) {
          out.push('    <div class="' + c + '__foot" hidden><button class="' + c + '__dismiss" type="button" aria-describedby="' + uid + '-where">' + esc(m.dismiss) + "</button>" +
                   '<p class="' + c + '__where" id="' + uid + '-where">' + esc(m.where) + "</p></div>");
        }
        out.push("  </div>");
        if (m.show_dismiss) {
          out.push('  <p class="' + c + '__gone" hidden><span class="' + c + '__gone-text">' + esc(m.gone_text) + "</span> " +
                   '<button class="' + c + '__restore" type="button">' + esc(m.restore) + "</button></p>");
        }
      }
      out.push('  <p class="' + c + '__live" role="status" data-done="' + esc(m.say_done) + '" data-skipped="' + esc(m.say_skipped) + '" ' +
               'data-complete="' + esc(m.say_complete) + '" data-locked="' + esc(m.say_locked) + '"></p>');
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
  else (root.UGRender = root.UGRender || {}).onboarding = make;
})(this);
