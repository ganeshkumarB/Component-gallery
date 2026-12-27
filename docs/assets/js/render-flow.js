/* Kalai Kit: the workflow builder renderer for the Inspector. A line-for-line port of render() and compose() in
   styles/_flow_model.py; tools/check.py runs both over every state, content case, edge case and Inspector
   combination and fails the build if a single character differs. Data (base model, bones, icons, parts) comes from the
   page, so the two can't drift apart. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function fill(s, key, v) { return String(s).split("{" + key + "}").join(v); }

  function make(D) {
    function svg(c, part, key) {
      return '<svg class="' + c + "__" + part + '" aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" ' +
        'stroke-linecap="round" stroke-linejoin="round">' + D.icons[key] + "</svg>";
    }

    /* the list does not join the flow again: its last step is an End, or a condition whose branches all end */
    function ends(steps) {
      if (!steps.length) return false;
      var s = steps[steps.length - 1];
      return s.kind === "end" || (!!(s.branches && s.branches.length) && s.branches.every(function (b) { return ends(b.steps); }));
    }

    /* Move up, Move down and Remove for the selected step. A move that can't happen stays focusable (aria-disabled) */
    function tools(c, m, steps, k, top) {
      var say = {}, t = steps[k].t;
      m.say.forEach(function (p) { say[p[0]] = p[1]; });
      function b(act, off) {
        return '<button class="' + c + "__tool" + (act === "remove" ? " " + c + "__tool--remove" : "") + '" type="button" data-act="' + act + '" aria-label="' + esc(fill(say[act], "name", t)) + '"' +
          (off ? ' aria-disabled="true"' : "") + ">" + svg(c, "tico", act) + "</button>";
      }
      var out = "";
      if (steps[k].kind !== "end") out = b("up", k === 0 || (top && k === 1)) + b("down", k === steps.length - 1 || steps[k + 1].kind === "end");
      return '<span class="' + c + '__tools">' + out + b("remove", false) + "</span>";
    }

    function branches(c, m, s, p, ind) {
      var br = s.branches, n = br.length, J = [];
      br.forEach(function (b, i) { if (!ends(b.steps)) J.push(i); });   /* the branches that join the flow again */
      var a = J.length ? J[0] : 0, z = J.length ? J[J.length - 1] : n - 1;
      var cls = c + "__branches" + (J.length ? "" : " " + c + "__branches--end") + (2 * a >= n - 1 ? " " + c + "__branches--cs" : "") + (2 * z <= n - 1 ? " " + c + "__branches--ce" : "");
      var h = ind + '<ul class="' + cls + '" role="list" aria-label="' + esc(fill(m.branches_of, "name", s.t)) + '" style="--_n: ' + n + "; --_a1: " + a + "; --_b1: " + (n - 1 - z) + '">\n';
      br.forEach(function (b, i) {
        var turn = !!J.length && ((i === a && 2 * a < n - 1) || (i === z && 2 * z > n - 1));
        h += ind + '  <li class="' + c + "__branch" + (J.indexOf(i) > -1 ? "" : " " + c + "__branch--end") + (turn ? " " + c + "__branch--turn" : "") + '">\n';
        h += ind + '    <span class="' + c + '__label">' + esc(b.label) + "</span>\n";
        if (m.adds_on) h += ind + '    <button class="' + c + '__add" type="button" aria-label="' + esc(fill(fill(m.add_first, "label", b.label), "name", s.t)) + '">' + svg(c, "plus", "add") + "</button>\n";
        if (b.steps.length) h += ind + '    <ol class="' + c + '__steps" role="list">\n' + items(c, m, b.steps, p + "-" + (i + 1) + "-", ind + "      ", false) + "\n" + ind + "    </ol>\n";
        h += ind + "  </li>\n";
      });
      return h + ind + "</ul>\n";
    }

    function items(c, m, steps, path, ind, top) {
      return steps.map(function (s, k) {
        var p = path + (k + 1), t = s.t, kind = s.kind;
        var mark = m.marks[t] || "", sel = m.sel === t;
        var fixed = top && k === 0 ? "start" : kind === "end" ? "end" : "";
        var h = ind + '<li class="' + c + '__item"' + (fixed ? ' data-fixed="' + fixed + '"' : "") + ">\n";
        h += ind + '  <div class="' + c + "__step" + (mark ? " " + c + "__step--" + mark : "") + '">' + svg(c, "icon", kind) + '<span class="' + c + '__kind">' + esc(m.kinds[kind]) + "</span>";
        h += '<a class="' + c + '__title" href="' + esc(m.base + p) + '"' + (sel ? ' aria-current="true"' : "") + ">" + esc(t) + "</a>";
        if (m.sums_on && s.sum) h += '<span class="' + c + '__sum">' + esc(s.sum) + "</span>";
        if (mark) h += '<span class="' + c + "__status " + c + "__status--" + mark + '">' + svg(c, "sico", mark) + esc(m.status[mark]) + "</span>";
        if (sel && !m.nojs && fixed !== "start") h += tools(c, m, steps, k, top);
        h += "</div>\n";
        var br = s.branches || [];
        if (br.length) h += branches(c, m, s, p, ind + "  ");
        if (m.adds_on && kind !== "end" && !(br.length && br.every(function (b) { return ends(b.steps); }))) {
          h += ind + '  <button class="' + c + '__add" type="button" aria-label="' + esc(fill(br.length ? m.add_join : m.add_after, "name", t)) + '">' + svg(c, "plus", "add") + "</button>\n";
        }
        return h + ind + "</li>";
      }).join("\n");
    }

    function render(look, model) {
      var m = Object.assign({}, D.base, model);
      var c = "flow-" + look.id;
      var a = ['class="' + c + (m.wide ? " " + c + "--wide" : "") + (m.cap ? " " + c + "--cap" : "") + (m.on ? "" : " " + c + "--off") + '"'];
      if (m.lang) a.push('lang="' + m.lang + '"');
      if (m.dir) a.push('dir="' + m.dir + '"');
      var st = m.on ? "on" : "off";
      var head = m.head_on ? ['  <div class="' + c + '__head"><strong class="' + c + '__name">' + esc(m.name) + '</strong><span class="' + c + '__state">' + svg(c, "sico", st) + esc(m.states[st]) + "</span></div>"] : [];
      var out;
      if (m.state === "loading") {
        out = ["<div " + a.join(" ") + ">"].concat(head, ['  <div class="' + c + '__scroll" aria-busy="true"><ol class="' + c + '__steps" role="list" aria-hidden="true">']);
        D.bones.forEach(function (ws) {
          out.push('    <li class="' + c + '__item"><div class="' + c + '__step">' + ws.map(function (w) { return '<span class="' + c + '__bone" style="--_b: ' + w + 'px"></span>'; }).join("") + "</div></li>");
        });
        /* beside the busy box, never inside it: a busy region silences the live regions it holds */
        return out.concat(["  </ol></div>", '  <p class="' + c + '__wait" role="status">' + esc(m.loading_text) + "</p>", "</div>"]).join("\n");
      }
      if (!m.nojs) {
        a.push('data-ug="flow"');
        m.say.forEach(function (p) { a.push("data-" + p[0] + '="' + esc(p[1]) + '"'); });
      }
      if (m.state === "empty" || !m.steps.length) {
        return ["<div " + a.join(" ") + ">"].concat(head, [
          '  <div class="' + c + '__scroll"><div class="' + c + '__none">', '    <button class="' + c + '__start" type="button">' + svg(c, "plus", "add") + "<span>" + esc(m.start) + "</span></button>",
          '    <p class="' + c + '__empty">' + esc(m.empty) + "</p>", "  </div></div>", "</div>"]).join("\n");
      }
      var region = ' role="region" aria-label="' + esc(m.name) + '"' + (m.scroll || m.cap ? ' tabindex="0"' : "");
      out = ["<div " + a.join(" ") + ">"].concat(head, ['  <div class="' + c + '__scroll"' + region + ">", '    <ol class="' + c + '__steps" role="list">',
        items(c, m, m.steps, "", "      ", true), "    </ol>", "  </div>"]);
      if (!m.nojs) out.push('  <p class="' + c + '__live" role="status"></p>');
      return out.concat(["</div>"]).join("\n");
    }

    /* the panel choices, then content, then state, then the parts switched on: compose() in the model */
    function compose(content, state, parts, controls) {
      var m = Object.assign({}, controls || {}, content || {}, state || {});
      D.parts.forEach(function (p) {
        if (parts.indexOf(p.id) > -1) Object.assign(m, p.m || {});
        else if (p.off) Object.assign(m, p.off);
      });
      return m;
    }
    return { render: render, compose: compose };
  }

  if (typeof module !== "undefined" && module.exports) module.exports = make;
  else (root.UGRender = root.UGRender || {}).flow = make;
})(this);
