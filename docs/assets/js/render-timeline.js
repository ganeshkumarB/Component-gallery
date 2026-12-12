/* UI Gallery · render-timeline.js · the activity timeline, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_timeline_model.py; the data (base, icons, parts)
   comes from that file through the page. tools/check.py runs both over every look, time format, size, state,
   content case, edge case and part combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  var KINDS = { comment: "comment", file: "file" };
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function make(D) {
    function icon(name, size, cls, width) {
      return D.svg.replace("{cls}", cls ? ' class="' + cls + '"' : "").replace(/\{s\}/g, String(size || 14))
        .replace("{w}", String(width || 2)).replace("{p}", D.icons[name]);
    }

    function sentence(c, e, T) {
      var bits = T.tpl[e.type].split(/\{(\w+)\}/), out = "";
      bits.forEach(function (b, i) {
        if (i % 2 === 0) out += esc(b);
        else if (b === "actor") {
          out += '<span class="' + c + '__actor">' + esc(e.actor) + "</span>";
          if (e.system) out += ' <span class="' + c + '__tag">' + esc(T.auto) + "</span>";
        } else if (b === "field") out += '<span class="' + c + '__field">' + esc(e.field) + "</span>";
        else if (e[b] == null) out += '<span class="' + c + "__value " + c + '__value--empty">' + esc(T.none) + "</span>";
        else out += '<span class="' + c + "__value " + c + "__value--" + b + '">' + esc(e[b]) + "</span>";
      });
      return out;
    }

    function entry(c, p, e, m, ind) {
      var T = m.ui;
      var body = '<p class="' + c + '__line">' + sentence(c, e, T) + "</p>";
      if (e.text) body += '<p class="' + c + '__comment">' + esc(e.text) + "</p>";
      if (e.file) {
        body += '<a class="' + c + '__file" href="#' + p + "-" + e.id + '-file">' + icon("doc", 16) + '<span class="' + c + '__filename">' + esc(e.file) + "</span>" +
          '<span class="' + c + '__meta">' + esc(e.meta) + "</span></a>";
      }
      var t = '<time datetime="' + e.iso + '" title="' + esc(e.exact) + '">';
      var when = m.time === "clock"
        ? '<span class="' + c + '__when">' + t + esc(e.clock) + "</time></span>"
        : '<a class="' + c + "__when " + c + '__when--link" href="#' + p + "-" + e.id + '">' + t + esc(e.rel) + '</time> <span class="' + c + '__exact">' + esc(e.exact) + "</span></a>";
      var head = ind + '<li class="' + c + "__entry " + c + "__entry--" + e.type + '" id="' + p + "-" + e.id + '"><span class="' + c + '__icon" aria-hidden="true">' + icon(e.type) + "</span>" +
        '<div class="' + c + '__body">' + body + "</div>" + when;
      var run = m.runs ? e.run : null;
      if (!run || !run.length) return [head + "</li>"];
      var more = T.more.split("{n}").join(String(run.length));
      var out = [head, ind + '  <details class="' + c + '__run"' + (m.open ? " open" : "") + '><summary class="' + c + '__more">' + icon("chevron") + esc(more) + "</summary>",
        ind + '    <ol class="' + c + '__sub">'];
      run.forEach(function (x) { out = out.concat(entry(c, p, x, m, ind + "      ")); });
      out.push(ind + "    </ol>", ind + "  </details>", ind + "</li>");
      return out;
    }

    function error(c, text, retry, mod) {
      return '<div class="' + c + "__error" + mod + '" role="alert">' + icon("alert", 16) + '<p class="' + c + '__note">' + esc(text) + "</p>" +
        '<button class="' + c + '__button" type="button">' + esc(retry) + "</button></div>";
    }

    function render(look, m0, uid) {
      var m = Object.assign({}, D.base, m0);
      var c = "tl-" + look.id, p = uid || "activity", T = m.ui;
      var flt = m.filter || "all", opt = T.types[0];
      T.types.forEach(function (o) { if (o.id === flt) opt = o; });
      var mods = m.size && m.size !== "m" ? " " + c + "--" + m.size : "";
      var attrs = 'class="' + c + mods + '" aria-labelledby="' + p + '-title"';
      if (m.loading) attrs += ' aria-busy="true"';
      if (m.lang) attrs += ' lang="' + m.lang + '"';
      if (m.dir) attrs += ' dir="' + m.dir + '"';
      var out = ["<section " + attrs + ">", '  <div class="' + c + '__head">', '    <h2 class="' + c + '__title" id="' + p + '-title">' + esc(T.title) + "</h2>"];
      if (m.filter_ui) {
        out.push('    <fieldset class="' + c + '__filter"><legend class="' + c + '__legend">' + esc(T.legend) + "</legend>");
        T.types.forEach(function (o) {
          var chk = o.id === flt ? " checked" : "";
          out.push('      <label class="' + c + '__chip"><input class="' + c + '__radio" type="radio" name="' + p + '-type" value="' + o.id + '"' + chk + ">" + esc(o.name) + "</label>");
        });
        out.push("    </fieldset>");
      }
      out.push("  </div>");
      var days = [], n = 0;
      if (!(m.loading || m.error || m.empty)) {
        m.days.forEach(function (d) {
          var evs = [];
          d.events.forEach(function (e) {
            var group = [e].concat(e.run && e.run.length && !m.runs ? e.run : []);
            group.forEach(function (x) {
              if (flt === "all" || (KINDS[x.type] || "change") === flt) {
                evs.push(x);
                n += 1 + (x.run && x.run.length && m.runs ? x.run.length : 0);
              }
            });
          });
          if (evs.length) days.push([d, evs]);
        });
      }
      var status = "";
      if (m.loading) status = T.loading;
      else if (flt !== "all" && !m.error) status = opt.status.split("{n}").join(String(n));
      out.push('  <p class="' + c + '__status" role="status">' + esc(status) + "</p>");
      if (m.loading) {
        out.push('  <div class="' + c + '__skeleton" aria-hidden="true"><span class="' + c + '__bone"></span><span class="' + c + '__bone"></span><span class="' + c + '__bone"></span></div>');
      } else if (m.error) {
        out.push("  " + error(c, T.error, T.retry, ""));
      } else if (!days.length) {
        var reset = flt !== "all" ? '<button class="' + c + '__button" type="button">' + esc(T.reset) + "</button>" : "";
        out.push('  <div class="' + c + '__empty"><p class="' + c + '__note">' + esc(flt !== "all" ? opt.none : T.empty) + "</p>" + reset + "</div>");
      } else {
        out.push('  <ol class="' + c + '__days">');
        days.forEach(function (de) {
          var d = de[0];
          out.push('    <li class="' + c + '__day">');
          out.push('      <h3 class="' + c + '__date"><time datetime="' + d.iso + '">' + esc(d.label) + "</time></h3>");
          out.push('      <ol class="' + c + '__list">');
          de[1].forEach(function (e) { out = out.concat(entry(c, p, e, m, "        ")); });
          out.push("      </ol>");
          out.push("    </li>");
        });
        out.push("  </ol>");
        if (m.more_error) out.push("  " + error(c, T.more_error, T.retry, " " + c + "__error--more"));
        else if (m.more) out.push('  <button class="' + c + "__button " + c + '__button--load" type="button" aria-disabled="true"><span class="' + c + '__spinner" aria-hidden="true"></span>' + esc(T.loading_more) + "</button>");
        else if (m.end) out.push('  <p class="' + c + "__note " + c + '__note--end">' + esc(T.end) + "</p>");
        else if (m.load) out.push('  <button class="' + c + "__button " + c + '__button--load" type="button">' + esc(T.load) + "</button>");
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
  else (root.UGRender = root.UGRender || {}).timeline = make;
})(this);
