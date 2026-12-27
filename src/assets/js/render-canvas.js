/* Kalai Kit: the node canvas renderer for the Inspector. A line-for-line port of render() and compose() in
   styles/_canvas_model.py; tools/check.py runs both over every state, content case, edge case and Inspector
   combination and fails the build if a single character differs. Data (base model, bones, icons, the geometry) comes
   from the page, so the two can't drift apart. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function fill(s, key, v) { return String(s).split("{" + key + "}").join(v); }
  function pairs(list) { var o = {}; list.forEach(function (p) { o[p[0]] = p[1]; }); return o; }

  function make(D) {
    var W = D.w, P = D.p, TIP = D.tip, H0 = D.h0, SAY0 = pairs(D.base.say);

    function svg(c, part, key) {
      return '<svg class="' + c + "__" + part + '" aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" ' +
        'stroke-linecap="round" stroke-linejoin="round">' + D.icons[key] + "</svg>";
    }

    /* a cubic that leaves its start and reaches its end level, so the arrowhead always points along the row */
    function curve(sx, sy, ex, ey) {
      var d = Math.floor(Math.abs(ex - sx) / 2);
      d = ex >= sx ? Math.max(24, d) : Math.min(120, Math.max(56, d));   /* a line that goes back swings out and around */
      return "M" + sx + " " + sy + "C" + (sx + d) + " " + sy + " " + (ex - d) + " " + ey + " " + ex + " " + ey;
    }

    /* a step's connections in words, for the people the drawn lines say nothing to */
    function links(m, n, by, say) {
      var ins = [], outs = [], parts = [];
      m.edges.forEach(function (e) {
        if (e[1] === n.id && by[e[0]]) ins.push(by[e[0]].t);
      });
      m.edges.forEach(function (e) {
        if (e[0] === n.id && by[e[1]]) outs.push(by[e[1]].t + (e[2] ? " (" + e[2] + ")" : ""));
      });
      if (ins.length) parts.push(fill(say.comes, "list", ins.join(say.sep)));
      if (outs.length) parts.push(fill(say.goes, "list", outs.join(say.sep)));
      return parts.join(" ") || say.alone;
    }

    /* Move, Remove and one button for each connection that leaves the selected step */
    function tools(c, m, n, by, say) {
      var t = n.t;
      var out = D.moves.map(function (act) {
        return '<button class="' + c + '__tool" type="button" data-act="' + act + '" aria-label="' + esc(fill(say[act], "name", t)) + '">' + svg(c, "tico", act) + "</button>";
      }).join("");
      out += '<button class="' + c + "__tool " + c + '__tool--remove" type="button" data-act="remove" aria-label="' + esc(fill(say.remove, "name", t)) + '">' + svg(c, "tico", "remove") + "</button>";
      var cuts = m.edges.filter(function (e) { return e[0] === n.id && by[e[1]]; }).map(function (e) {
        return '<button class="' + c + '__cut" type="button" data-to="' + esc(e[1]) + '" aria-label="' + esc(fill(say.cut, "to", by[e[1]].t)) + '">' + svg(c, "tico", "cut") + "<span>" + esc(by[e[1]].t) + "</span></button>";
      }).join("");
      return '<span class="' + c + '__tools"><span class="' + c + '__moves">' + out + "</span>" + (cuts ? '<span class="' + c + '__cuts">' + cuts + "</span>" : "") + "</span>";
    }

    function render(look, model) {
      var m = Object.assign({}, D.base, model);
      var c = "canvas-" + look.id;
      var w = look.w || W;
      var ro = m.readonly || m.nojs;
      var say = pairs(m.say);
      var by = {};
      m.nodes.forEach(function (n) { by[n.id] = n; });
      var link = by[m.link] && !ro ? m.link : "";
      var a = ['class="' + c + (m.wide ? " " + c + "--wide" : "") + (m.cap ? " " + c + "--cap" : "") + (ro ? " " + c + "--ro" : "") + (link && m.state !== "loading" ? " " + c + "--linking" : "") + '"'];
      if (m.lang) a.push('lang="' + m.lang + '"');
      if (m.dir) a.push('dir="' + m.dir + '"');
      var st = ro ? "ro" : "edit";
      var head = m.head_on ? ['  <div class="' + c + '__head"><strong class="' + c + '__name">' + esc(m.name) + '</strong><span class="' + c + '__state">' + svg(c, "sico", st) + esc(m.states[st]) + "</span></div>"] : [];
      var out, pw, ph;
      if (m.state === "loading") {
        pw = Math.max.apply(null, D.bones.map(function (b) { return b[0]; })) + w;
        ph = Math.max.apply(null, D.bones.map(function (b) { return b[1]; })) + H0;
        out = ["<div " + a.join(" ") + ">"].concat(head, ['  <div class="' + c + '__scroll" aria-busy="true"><div class="' + c + '__plane" style="--_pw: ' + pw + "; --_ph: " + ph + '"><ol class="' + c + '__nodes" role="list" aria-hidden="true">']);
        D.bones.forEach(function (b) {
          out.push('    <li class="' + c + '__node" style="--_x: ' + b[0] + "; --_y: " + b[1] + '">' + b[2].map(function (x) { return '<span class="' + c + '__bone" style="--_b: ' + x + 'px"></span>'; }).join("") + "</li>");
        });
        /* beside the busy box, never inside it: a busy region silences the live regions it holds */
        return out.concat(["  </ol></div></div>", '  <p class="' + c + '__wait" role="status">' + esc(m.loading_text) + "</p>", "</div>"]).join("\n");
      }
      if (!m.nojs) {
        a.push('data-ug="canvas"');
        if (ro) a.push("data-readonly");
        m.say.forEach(function (p) { if (p[1] !== SAY0[p[0]]) a.push("data-" + p[0] + '="' + esc(p[1]) + '"'); });
      }
      if (m.state === "empty" || !m.nodes.length) {
        return ["<div " + a.join(" ") + ">"].concat(head, [
          '  <div class="' + c + '__scroll"><div class="' + c + '__none">', '    <button class="' + c + '__start" type="button">' + svg(c, "plus", "add") + "<span>" + esc(m.start) + "</span></button>",
          '    <p class="' + c + '__empty">' + esc(m.empty) + "</p>", "  </div></div>", "</div>"]).join("\n");
      }
      pw = Math.max.apply(null, m.nodes.map(function (n) { return n.x; })) + w;
      ph = Math.max.apply(null, m.nodes.map(function (n) { return n.y; })) + H0;
      out = ["<div " + a.join(" ") + ">"].concat(head, ['  <div class="' + c + '__scroll" role="region" aria-label="' + esc(m.name) + '" tabindex="0">', '    <div class="' + c + '__plane" style="--_pw: ' + pw + "; --_ph: " + ph + '">',
        '      <svg class="' + c + '__edges" aria-hidden="true" focusable="false">']);
      var labels = [], bad = {};
      m.edges.forEach(function (e) {
        var f = e[0], t = e[1], lab = e[2];
        if (!by[f] || !by[t]) return;
        var sx = by[f].x + w, sy = by[f].y + P, ex = by[t].x, ey = by[t].y + P;
        var on = m.sel === f || m.sel === t ? " " + c + "__wire--on" : "";
        out.push('        <g class="' + c + "__wire" + on + '" data-from="' + esc(f) + '" data-to="' + esc(t) + '"><path class="' + c + '__edge" d="' + curve(sx, sy, ex - TIP, ey) + '"/><path class="' + c + '__tip" d="M' + ex + " " + ey + "l-" + TIP + ' -4v8z"/></g>');
        if (lab && m.labels_on) {
          labels.push('<span class="' + c + '__label" data-from="' + esc(f) + '" data-to="' + esc(t) + '" style="--_x: ' + Math.floor((sx + ex - TIP) / 2) + "; --_y: " + Math.floor((sy + ey) / 2) + '">' + esc(lab) + "</span>");
        }
        if (f === link) bad[t] = true;
      });
      if (link && m.band) out.push('        <path class="' + c + '__band" d="' + curve(by[link].x + w, by[link].y + P, m.band[0], m.band[1]) + '"/>');
      out.push("      </svg>");
      if (labels.length) out.push('      <div class="' + c + '__labels" aria-hidden="true">' + labels.join("") + "</div>");
      out.push('      <ol class="' + c + '__nodes" role="list">');
      m.nodes.forEach(function (n) {
        var i = n.id, t = n.t, mark = m.marks[n.id] || "";
        var cls = c + "__node" + (mark ? " " + c + "__node--" + mark : "");
        if (link) cls += (i === link ? " " + c + "__node--from" : "") + (bad[i] ? " " + c + "__node--bad" : "") + (i === m.over ? " " + c + "__node--over" : "");
        var h = '        <li class="' + cls + '" data-id="' + esc(i) + '" style="--_x: ' + n.x + "; --_y: " + n.y + '">\n';
        h += "          " + svg(c, "icon", n.kind) + '<span class="' + c + '__kind">' + esc(m.kinds[n.kind]) + "</span>";
        h += '<a class="' + c + '__title" href="' + esc(m.base + i) + '"' + (m.sel === i ? ' aria-current="true"' : "") + ">" + esc(t) + "</a>";
        if (m.sums_on && n.sum) h += '<span class="' + c + '__sum">' + esc(n.sum) + "</span>";
        if (mark) h += '<span class="' + c + "__status " + c + "__status--" + mark + '">' + svg(c, "sico", mark) + esc(m.status[mark]) + "</span>";
        h += '<span class="' + c + '__links">' + esc(links(m, n, by, say)) + "</span>\n";
        if (!ro) {
          h += '          <button class="' + c + '__port" type="button" aria-label="' + esc(fill(say.port, "name", t)) + '" aria-pressed="' + (i === link ? "true" : "false") + '"></button>\n';
          if (m.sel === i) h += "          " + tools(c, m, n, by, say) + "\n";
        }
        out.push(h + "        </li>");
      });
      out = out.concat(["      </ol>", "    </div>", "  </div>"]);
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
  else (root.UGRender = root.UGRender || {}).canvas = make;
})(this);
