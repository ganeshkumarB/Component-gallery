/* UI Gallery · render-meter.js · the usage meter, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_meter_model.py; the data (base, parts) comes from
   that file through the page. tools/check.py runs both over every look, quota, kind, plan, viewer, size, state,
   content case, edge case and part combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function fill(s, k, v) { return s.split("{" + k + "}").join(v); }
  /* an escaped template with its {placeholders} filled by HTML that is already escaped */
  function tpl(t, kv) {
    var s = esc(t);
    Object.keys(kv).forEach(function (k) { s = fill(s, k, kv[k]); });
    return s;
  }
  function make(D) {
    function render(look, m0, uid) {
      var m = Object.assign({}, D.base, m0); uid = uid || "usage";
      var c = "meter-" + look.id;
      var q = m.quotas[m.quota || "api"];
      var status = m.status || "";
      var kind = m.kind || "bar";
      var unl = m.plan === "unlimited";
      var mx = m.max || q.max;
      var v = m.value != null ? m.value : q.levels[m.level || "ok"];
      function num(n) {
        return fill(q.unit, "n", String(n).replace(/\B(?=(\d{3})+(?!\d))/g, function () { return m.sep; }));
      }
      var tone = "";
      if (!unl && !status) tone = v > mx ? "over" : (v === mx ? "full" : (v * 100 >= m.warn * mx ? "near" : ""));
      var word = unl ? m.unlimited : (tone ? m[tone] : "");
      var meter = !unl && !status;
      var hide = meter ? ' aria-hidden="true"' : "";
      var mods = " " + c + "--" + kind;
      if (tone) mods += " " + c + "--" + tone;
      if (unl) mods += " " + c + "--unlimited";
      if (status) mods += " " + c + "--" + status;
      if (m.size && m.size !== "m") mods += " " + c + "--" + m.size;
      var attrs = ['class="' + c + mods + '"'];
      if (status === "loading") attrs.push('aria-busy="true"');
      if (m.dir) attrs.push('dir="' + m.dir + '"');

      var head = '<span class="' + c + '__label" id="' + uid + '-label">' + esc(q.label) + "</span>";
      if (status === "loading") {
        head += '<span class="' + c + '__msg">' + esc(m.loading) + "</span>";
      } else if (!status) {
        var used = '<span class="' + c + '__used">' + esc(num(v)) + "</span>";
        var val = unl ? tpl(m.used, { used: used }) : tpl(m.of, { used: used, limit: esc(num(mx)) });
        head += '<span class="' + c + '__value"' + hide + ">" + val + "</span>";
        if (m.percent_on && !unl) {
          var share = Math.floor(v * 100 / mx);
          head += '<span class="' + c + '__pct"' + hide + ">" + (v > 0 && share === 0 ? "&lt;1" : share) + "%</span>";
        }
        if (word) head += '<span class="' + c + '__flag"' + hide + ">" + esc(word) + "</span>";
      }
      var out = ['  <div class="' + c + '__head">' + head + "</div>"];

      /* the breakdown: every category but the last takes its share, the last takes the rest */
      var scale = unl ? Math.max(v, 1) : Math.max(v, mx);
      function pc(x) {
        var p = Math.floor(x * 100 / scale);
        return x > 0 && p === 0 ? 1 : p;
      }
      var parts = [], rest = v;
      q.cats.forEach(function (cat, i) {
        var x = i === q.cats.length - 1 ? rest : Math.floor(v * cat[1] / 100);
        rest -= x;
        parts.push([cat[0], x]);
      });
      var segs = parts.map(function (p) { return '<span class="' + c + '__seg" style="--_s: ' + pc(p[1]) + '"></span>'; }).join("");

      if (status === "loading") {
        out.push('  <div class="' + c + '__track" aria-hidden="true"></div>');
      } else if (meter) {
        var inner = kind === "segmented" ? segs : '<span class="' + c + '__fill"></span>';
        var style = "--_v: " + pc(v);
        if (v > mx) {
          inner += '<span class="' + c + '__limit"></span>';
          style += "; --_l: " + Math.floor(mx * 100 / v);
        }
        var vt = fill(fill(m.of, "used", num(v)), "limit", num(mx)) + (word ? m.join + word : "");
        out.push('  <div class="' + c + '__track" role="meter" aria-labelledby="' + uid + '-label" aria-valuemin="0" aria-valuemax="' + mx + '" ' +
                 'aria-valuenow="' + Math.min(v, mx) + '" aria-valuetext="' + esc(vt) + '" style="' + style + '">' + inner + "</div>");
      } else if (unl && kind === "segmented" && !status) {
        out.push('  <div class="' + c + '__track" aria-hidden="true">' + segs + "</div>");
      }
      if (status === "error") {
        out.push('  <p class="' + c + '__msg">' + esc(m.error) + ' <button class="' + c + '__retry" type="button">' + esc(m.retry) + "</button></p>");
      }
      if (kind === "segmented" && !status) {
        var keys = parts.map(function (p) {
          return '<li class="' + c + '__key"><span class="' + c + '__swatch" aria-hidden="true"></span><span class="' + c + '__name">' + esc(p[0]) + "</span> " +
                 '<span class="' + c + '__amount">' + esc(num(p[1])) + "</span></li>";
        }).join("");
        out.push('  <ul class="' + c + '__legend">' + keys + "</ul>");
      }
      if (!status) {
        var foot = "";
        if (m.reset_on && q.reset) foot += '<span class="' + c + '__reset">' + esc(q.reset) + "</span>";
        if (m.action_on) {
          var urgent = tone === "near" || tone === "full" || tone === "over";
          if (m.member) {
            if (urgent) foot += '<span class="' + c + '__ask">' + esc(q.ask) + "</span>";
          } else {
            foot += '<a class="' + c + '__action" href="/settings/billing">' + esc(urgent ? q.upgrade : q.manage) + "</a>";
          }
        }
        if (foot) out.push('  <div class="' + c + '__foot">' + foot + "</div>");
      }
      return "<div " + attrs.join(" ") + ">\n" + out.join("\n") + "\n</div>";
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
  else (root.UGRender = root.UGRender || {}).meter = make;
})(this);
