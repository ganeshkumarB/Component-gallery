/* UI Gallery · render-orgchart.js · org charts, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_orgchart_model.py; the data (base, parts, looks) comes
   from that file through the page. tools/check.py runs both over every look, state, content case, edge case, part and
   control combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function sub(s, k, v) { return String(s).split(k).join(String(v)); }

  // The plural category of n, as Intl.PluralRules names it
  function plural(n, lang) {
    if ((lang || "").slice(0, 2) === "ar") {
      if (n === 0) return "zero";
      if (n === 1) return "one";
      if (n === 2) return "two";
      if (n % 100 >= 3 && n % 100 <= 10) return "few";
      if (n % 100 >= 11 && n % 100 <= 99) return "many";
      return "other";
    }
    return n === 1 ? "one" : "other";
  }
  // The sentence for n: its own plural form, or the last one
  function count(forms, n, lang) {
    var form = plural(n, lang), said = forms[forms.length - 1][1];
    forms.forEach(function (f) { if (f[0] === form) said = f[1]; });
    return sub(said, "{n}", n);
  }
  // The first letters of the first and the last word of a name, unless the person brings their own
  function initials(n) {
    if (n.ini) return n.ini;
    var words = String(n.name).split(" ");
    return words[0].slice(0, 1) + (words.length > 1 ? words[words.length - 1].slice(0, 1) : "");
  }
  function isOpen(n, m) { return !!n.vac || m.vacant.indexOf(n.id) > -1; }
  // How many people and how many open roles there are in these branches
  function tally(nodes, m) {
    var people = 0, roles = 0;
    nodes.forEach(function (n) {
      var t = tally(n.kids, m);
      people += t[0];
      roles += t[1];
      if (isOpen(n, m)) roles += 1;
      else people += 1;
    });
    return [people, roles];
  }
  // "3 reports", "1 report, 1 open" or "2 open": a part that is zero is left out
  function said(people, roles, a, b, m) {
    var out = [];
    if (people || !roles) out.push(count(a, people, m.lang));
    if (roles) out.push(count(b, roles, m.lang));
    return out.join(m.join);
  }

  // One person and their reports, as lines of HTML
  function node(c, look, n, m, uid, depth, pad) {
    var kids = n.kids;
    var vac = isOpen(n, m);
    var name = n.name;
    var role = n.role;
    if (vac) {
      name = n.vac ? n.name : n.role;
      role = m.open_role + (n.when ? m.join + n.when : "");
    }
    var href = n.href !== undefined ? n.href : vac ? "" : "#";
    var tag = href ? "a" : "span";
    var a = 'class="' + c + '__person"' + (href ? ' href="' + esc(href) + '"' : "") + (n.id === m.current ? ' aria-current="true"' : "");
    var face = m.avatars && !look.bare ? '<span class="' + c + '__avatar" aria-hidden="true">' + (vac ? "" : esc(initials(n))) + "</span>" : "";
    var card = "<" + tag + " " + a + ">" + face + '<span class="' + c + '__who"><span class="' + c + '__name" id="' + uid + "-" + n.id + '">' + esc(name) + "</span> " +
               '<span class="' + c + '__role">' + esc(role) + "</span></span></" + tag + ">";
    if (m.also_on && n.also) card += '<p class="' + c + '__also">' + esc(sub(m.also, "{name}", n.also)) + "</p>";
    if (m.count_on && (kids.length || n.size)) {
      var people = 0, roles = 0;
      kids.forEach(function (k) {
        if (isOpen(k, m)) roles += 1;
        else people += 1;
      });
      card += '<span class="' + c + '__count">' + esc(n.size ? n.size : said(people, roles, m.s_reports, m.s_open, m)) + "</span>";
    }
    var fold = kids.length && m.fold.indexOf(n.id) > -1 ? " data-folded" : "";
    var head = pad + '<li class="' + c + '__node"' + fold + '><div class="' + c + "__card" + (vac ? " " + c + "__card--vacant" : "") + '">' + card + "</div>";
    if (!kids.length) return [head + "</li>"];
    var row = kids.some(function (k) { return k.kids.length; }) || (depth === 0 && kids.length <= 4);
    var out = [head, pad + '  <ul class="' + c + "__reports" + (row ? " " + c + "__reports--row" : "") + '" role="list" id="' + uid + "-" + n.id + '-team">'];
    kids.forEach(function (k) { out = out.concat(node(c, look, k, m, uid, depth + 1, pad + "    ")); });
    out.push(pad + "  </ul></li>");
    return out;
  }

  // The loading chart: the same lists with bars in place of words
  function bones(c, look, m, spread, depth, pad) {
    var face = m.avatars && !look.bare ? '<span class="' + c + "__avatar " + c + '__bone"></span>' : "";
    var card = pad + '<li class="' + c + '__node"><div class="' + c + '__card"><span class="' + c + '__person">' + face + '<span class="' + c + '__who">' +
               '<span class="' + c + '__bone"></span><span class="' + c + "__bone " + c + '__bone--b"></span></span></span></div>';
    if (depth >= spread.length) return [card + "</li>"];
    var out = [card, pad + '  <ul class="' + c + "__reports" + (depth === 0 ? " " + c + "__reports--row" : "") + '" role="list">'];
    for (var i = 0; i < spread[depth]; i++) out = out.concat(bones(c, look, m, spread, depth + 1, pad + "    "));
    out.push(pad + "  </ul></li>");
    return out;
  }

  function make(D) {
    function render(look, m0, uid) {
      uid = uid || "org";
      var m = Object.assign({}, D.base, m0);
      var c = "org-" + look.id;
      var state = m.state || "";
      var attrs = ['class="' + c + '"'];
      if (m.lang) attrs.push('lang="' + m.lang + '"');
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      if (!m.nojs) attrs.push('data-ug="orgchart"');
      var out = ["<div " + attrs.join(" ") + ">"];
      if (m.head_on) {
        var t = tally(m.nodes, m);
        var size = m.sub || said(t[0], t[1], m.s_people, m.s_roles, m);
        var line = state ? "" : '<p class="' + c + '__sub">' + esc(size) + "</p>";
        out.push('  <div class="' + c + '__head"><h3 class="' + c + '__title">' + esc(m.title) + "</h3>" + line + "</div>");
      }
      if (state === "empty") {
        out.push('  <div class="' + c + '__empty"><p class="' + c + '__etitle">' + esc(m.e_title) + '</p><p class="' + c + '__etext">' + esc(m.e_text) + "</p>" +
                 '<button class="' + c + '__button" type="button">' + esc(m.e_button) + "</button></div>");
        out.push("</div>");
        return out.join("\n");
      }
      var loading = state === "loading";
      var name = ' aria-label="' + esc(m.title) + '"';
      var region = look.region && !loading ? ' role="region"' + name + ' tabindex="0"' : "";
      out.push('  <div class="' + c + '__scroll"' + region + (loading ? ' aria-busy="true"' : "") + ">");
      if (loading) {
        out.push('    <ul class="' + c + '__tree" role="list" aria-hidden="true">');
        out = out.concat(bones(c, look, m, m.bones, 0, "      "));
      } else {
        out.push('    <ul class="' + c + '__tree" role="list"' + (look.region ? "" : name) + ">");
        m.nodes.forEach(function (n) { out = out.concat(node(c, look, n, m, uid, 0, "      ")); });
      }
      out.push("    </ul>");
      out.push("  </div>");
      if (loading) out.push('  <p class="' + c + '__load" role="status">' + esc(m.s_loading) + "</p>");
      out.push("</div>");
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
  else (root.UGRender = root.UGRender || {}).orgchart = make;
})(this);
