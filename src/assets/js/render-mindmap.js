/* UI Gallery: the mind map renderer for the Inspector. A line-for-line port of render() and compose() in
   styles/_mindmap_model.py; tools/check.py runs both over every state, content case, edge case and Inspector
   combination and fails the build if a single character differs. Data (base model, bones, parts) comes from the page,
   so the two can't drift apart. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }

  function make(D) {
    /* where branch k of n is drawn: its modifiers and its inline style (none in the looks without curves) */
    function place(look, n, k) {
      var c = "mind-" + look.id;
      var a = look.sides === 2 ? Math.floor(n / 2) : 0;
      if (look.sides === 0) return [k % 2 === 0 ? " " + c + "__branch--start" : "", ""];
      var start = k < a;
      var size = start ? a : n - a, i = start ? k : k - a;
      var away = size - 1 - 2 * i;
      var mods = start ? " " + c + "__branch--start" : "";
      if (!look.line) return [mods, ""];
      if (away < 0) {
        mods += " " + c + "__branch--down";
        away = -away;
      } else if (away === 0 && look.line === "mid") mods += " " + c + "__branch--mid";
      var style = "--_d: " + Math.floor(away / 2) + (away % 2 ? ".5" : "");
      if (a && a !== n - a) style += "; --_s: " + (start ? n - a : a);
      return [mods, ' style="' + style + '"'];
    }

    function rows(look, n) {
      var a = look.sides === 2 ? Math.floor(n / 2) : 0;
      if (!look.line) return "";
      return ' style="--_rows: ' + (!a ? n : a === n - a ? a : a * (n - a)) + '"';
    }

    function idea(c, m, x, path) {
      var plain = typeof x === "string";
      var t = plain ? x : x.t;
      var now = m.now && t === m.now ? ' aria-current="true"' : "";
      var word = m.links ? '<a class="' + c + '__text" href="' + esc(m.base + path) + '"' + now + ">" + esc(t) + "</a>" : '<span class="' + c + '__text"' + now + ">" + esc(t) + "</span>";
      var more = plain ? [] : x.more;
      if (more.length) word += '<ul class="' + c + '__more" role="list">' + more.map(function (y, j) { return idea(c, m, y, path + "-" + (j + 1)); }).join("") + "</ul>";
      return '<li class="' + c + '__idea">' + word + "</li>";
    }

    function render(look, model) {
      var m = Object.assign({}, D.base, model);
      var c = "mind-" + look.id;
      var a = ['class="' + c + (m.wide ? " " + c + "--wide" : "") + '"'];
      if (m.lang) a.push('lang="' + m.lang + '"');
      if (m.dir) a.push('dir="' + m.dir + '"');
      var topic = '<strong class="' + c + '__topic"><span class="' + c + '__word">' + esc(m.topic) + (m.sub_on && m.sub ? ' <span class="' + c + '__sub">' + esc(m.sub) + "</span>" : "") + "</span></strong>";
      var out;
      if (m.state === "loading") {
        out = ["<div " + a.join(" ") + ">", '  <div class="' + c + '__scroll" aria-busy="true"><div class="' + c + '__map" aria-hidden="true">',
          '    <span class="' + c + '__topic"><span class="' + c + '__bone"></span></span>', '    <ul class="' + c + '__branches" role="list"' + rows(look, D.bones.length) + ">"];
        D.bones.forEach(function (b, k) {
          var p = place(look, D.bones.length, k);
          out.push('      <li class="' + c + "__branch" + p[0] + '"' + p[1] + '><div class="' + c + '__node"><span class="' + c + '__head"><span class="' + c + '__bone" style="--_b: ' + b[0] + 'px"></span></span><ul class="' + c + '__ideas" role="list">' +
            b[1].map(function (x) { return '<li class="' + c + '__idea"><span class="' + c + '__text"><span class="' + c + '__bone" style="--_b: ' + x + 'px"></span></span></li>'; }).join("") + "</ul></div></li>");
        });
        /* beside the busy box, never inside it: a busy region silences the live regions it holds */
        return out.concat(["    </ul>", "  </div></div>", '  <p class="' + c + '__status" role="status">' + esc(m.loading_text) + "</p>", "</div>"]).join("\n");
      }
      var branches = m.branches;
      if (m.state === "empty" || !branches.length) {
        return ["<div " + a.join(" ") + ">", '  <div class="' + c + '__scroll"><div class="' + c + '__none">', "    " + topic, '    <p class="' + c + '__empty">' + esc(m.empty) + "</p>", "  </div></div>", "</div>"].join("\n");
      }
      if (!m.nojs) {
        a.push('data-ug="mindmap"');
        m.hidden.forEach(function (h) { a.push("data-" + h[0] + '="' + esc(h[1]) + '"'); });
      }
      var region = m.wide ? ' role="region" aria-label="' + esc(m.topic) + '" tabindex="0"' : "";
      out = ["<div " + a.join(" ") + ">", '  <div class="' + c + '__scroll"' + region + '><div class="' + c + '__map">', "    " + topic, '    <ul class="' + c + '__branches" role="list"' + rows(look, branches.length) + ">"];
      branches.forEach(function (b, k) {
        var p = place(look, branches.length, k);
        var ideas = b.ideas.map(function (x, j) { return "\n          " + idea(c, m, x, (k + 1) + "-" + (j + 1)); }).join("");
        if (ideas) ideas = '\n        <ul class="' + c + '__ideas" role="list">' + ideas + "\n        </ul>\n      ";
        out.push('      <li class="' + c + "__branch" + p[0] + '"' + (m.folded.indexOf(k) > -1 ? " data-folded" : "") + p[1] + '><div class="' + c + '__node">' +
          '<span class="' + c + '__head"><span class="' + c + '__name">' + esc(b.name) + "</span></span>" + ideas + "</div></li>");
      });
      return out.concat(["    </ul>", "  </div></div>", "</div>"]).join("\n");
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
  else (root.UGRender = root.UGRender || {}).mindmap = make;
})(this);
