/* UI Gallery · render-files.js · file managers, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_files_model.py; the data (base, icons, parts, looks)
   comes from that file through the page. tools/check.py runs both over every look, state, content case, edge case
   and part combination and fails the build if one character differs. */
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
  // The sentence for n from [[category, text], …]: its own plural form, or "other"
  function said(forms, n, lang) {
    var want = plural(n, lang), text = "";
    for (var i = 0; i < forms.length; i++) {
      var k = forms[i][0];
      if (k === want || k === "other") {
        text = forms[i][1];
        if (k === want) break;
      }
    }
    return sub(text, "{n}", n);
  }

  function make(D) {
    function icon(name, cls, size) {
      return sub(sub(sub(D.svg, "{c}", cls ? ' class="' + cls + '"' : ""), "{s}", size || 18), "{p}", D.icons[name]);
    }

    function render(look, m0, uid) {
      uid = uid || "files";
      var m = Object.assign({}, D.base, m0);
      var c = "fm-" + look.id;
      var state = m.state || "";
      var view = m.view || look.view || "list";
      var lang = m.lang;
      var cols = ["name"].concat(m.owner_on ? ["owner"] : [], m.when_on ? ["modified"] : [], m.size_on ? ["size"] : []);
      var labels = { name: m.name_label, owner: m.owner_label, modified: m.when, size: m.size_label };
      var caption = esc(sub(m.caption, "{title}", m.title));
      var attrs = ['class="' + c + (m.scroll ? " " + c + "--scroll" : "") + '"'];
      if (lang) attrs.push('lang="' + lang + '"');
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      if (!m.nojs) attrs.push('data-ug="files"');
      attrs.push('data-view="' + view + '"');
      if (state) attrs.push('data-state="' + state + '"');
      attrs.push('aria-labelledby="' + (m.lead ? uid + "-lead " : "") + uid + '-title"');
      var out = ["<section " + attrs.join(" ") + ">"];
      if (m.lead) out.push('  <p class="' + c + '__lead" id="' + uid + '-lead">' + esc(m.lead) + "</p>");
      out.push('  <div class="' + c + '__top">');
      var title = '<h3 class="' + c + '__title" id="' + uid + '-title">' + esc(m.title) + "</h3>";
      if (m.path.length) {
        out.push('    <nav class="' + c + '__path" aria-label="' + esc(m.path_label) + '">');
        out.push('      <ol class="' + c + '__crumbs">');
        m.path.forEach(function (p) {
          out.push('        <li class="' + c + '__crumb"><a class="' + c + '__up" href="' + esc(p[1]) + '">' + esc(p[0]) + "</a></li>");
        });
        out.push('        <li class="' + c + '__crumb" aria-current="page">' + title + "</li>");
        out.push("      </ol>");
        out.push("    </nav>");
      } else {
        out.push("    " + title);
      }
      if (m.views_on && !state) {
        out.push('    <div class="' + c + '__views" role="group" aria-label="' + esc(m.views_label) + '" hidden>' +
                 '<button class="' + c + '__view" type="button" data-view="list" aria-pressed="' + (view === "list" ? "true" : "false") + '" aria-label="' + esc(m.list_view) + '">' + icon("list") + "</button>" +
                 '<button class="' + c + '__view" type="button" data-view="grid" aria-pressed="' + (view === "grid" ? "true" : "false") + '" aria-label="' + esc(m.grid_view) + '">' + icon("grid") + "</button></div>");
      }
      out.push("  </div>");
      if (m.fine) out.push('  <p class="' + c + '__fine">' + esc(m.fine) + "</p>");
      out.push('  <div class="' + c + '__fail"' + (state === "error" ? "" : " hidden") + ">" + icon("alert", c + "__warn") + '<p class="' + c + '__error" id="' + uid + '-error">' + esc(m.error) + "</p>" +
               '<button class="' + c + "__button " + c + '__retry" type="button" aria-describedby="' + uid + '-error">' + esc(m.retry) + "</button></div>");
      if (state === "loading") {
        out.push('  <div class="' + c + '__bones" aria-busy="true"><span class="' + c + '__bone"></span><span class="' + c + "__bone " + c + '__bone--short"></span>' +
                 '<span class="' + c + '__bone"></span><span class="' + c + "__bone " + c + '__bone--short"></span></div>');
      } else if (!state) {
        var allBox = '<input class="' + c + '__all" type="checkbox" aria-label="' + esc(m.select_all) + '">';
        var order = function (k, grid) {
          var on = m.sort.key === k;
          return '<button class="' + c + '__order" type="button" data-key="' + k + '"' + (on ? ' data-dir="' + m.sort.dir + '"' : "") +
                 (grid ? (on ? ' aria-pressed="true"' : ' aria-pressed="false"') : " hidden") + ">" + esc(labels[k]) + "</button>";
        };
        var entry = function (it) {
          var pic = m.icons_on ? '<span class="' + c + '__icon" aria-hidden="true">' + icon(it.icon || "doc", "", 20) + "</span>" : "";
          var name = m.open ? '<a class="' + c + '__name" href="' + esc(m.base + it.id) + '">' + esc(it.name) + "</a>"
                            : '<span class="' + c + '__name">' + esc(it.name) + "</span>";
          var meta = '<span class="' + c + '__kind">' + esc(it.type) + "</span>";
          if (m.owner_on) meta += '<span class="' + c + '__by">' + esc(it.owner || "") + "</span>";
          if (m.when_on) meta += '<time class="' + c + '__date" datetime="' + it.modified + '">' + esc(it.date) + "</time>";
          if (m.size_on) meta += '<span class="' + c + '__weight">' + esc(it.size) + "</span>";
          return '<div class="' + c + '__entry">' + pic + name + '<span class="' + c + '__meta">' + meta + "</span></div>";
        };
        var check = function (it) {
          return '<label class="' + c + '__check"><input class="' + c + '__box" type="checkbox" name="items" value="' + esc(it.id) + '" ' +
                 'aria-label="' + esc(sub(m.select, "{name}", it.name)) + '"' + (m.selected.indexOf(it.id) > -1 ? " checked" : "") + "></label>";
        };
        var data = function (it) {
          return 'class="' + c + '__item" data-kind="' + (it.kind === "folder" ? "folder" : "file") + '" data-modified="' + it.modified + '" data-size="' + it.bytes + '"';
        };
        out.push('  <form class="' + c + '__form" action="' + esc(m.action) + '" method="post">');
        out.push('    <div class="' + c + '__list" data-sortby="' + esc(m.sortby) + '">');
        if (view === "grid") {
          out.push('      <div class="' + c + '__gridhead" hidden>');
          out.push('        <label class="' + c + "__check " + c + '__check--all">' + allBox + "</label>");
          out.push('        <div class="' + c + '__sortby" role="group" aria-label="' + esc(m.sortby) + '">' + cols.map(function (k) { return order(k, true); }).join("") + "</div>");
          out.push("      </div>");
          out.push('      <ul class="' + c + '__tiles" role="list" aria-label="' + caption + '">');
          m.items.forEach(function (it) {
            out.push("        <li " + data(it) + ">");
            out.push("          " + check(it));
            out.push("          " + entry(it));
            out.push("        </li>");
          });
          out.push("      </ul>");
        } else {
          out.push('      <table class="' + c + '__table">');
          out.push('        <caption class="' + c + '__caption">' + caption + "</caption>");
          out.push("        <thead>");
          out.push("          <tr>");
          out.push('            <td class="' + c + "__col " + c + '__col--pick"><label class="' + c + "__check " + c + '__check--all" hidden>' + allBox + "</label></td>");
          cols.forEach(function (k) {
            var sort = m.sort.key === k ? ' aria-sort="' + m.sort.dir + '"' : "";
            out.push('            <th class="' + c + "__col " + c + "__col--" + k + '" scope="col"' + sort + '><span class="' + c + '__label">' + esc(labels[k]) + "</span>" + order(k, false) + "</th>");
          });
          out.push("          </tr>");
          out.push("        </thead>");
          out.push('        <tbody class="' + c + '__body">');
          m.items.forEach(function (it) {
            out.push("          <tr " + data(it) + ">");
            out.push('            <td class="' + c + '__pick">' + check(it) + "</td>");
            out.push('            <th class="' + c + '__cell" scope="row">' + entry(it) + "</th>");
            var rest = "";
            if (m.owner_on) rest += '<td class="' + c + '__owner">' + esc(it.owner || "") + "</td>";
            if (m.when_on) rest += '<td class="' + c + '__modified"><time datetime="' + it.modified + '">' + esc(it.date) + "</time></td>";
            if (m.size_on) rest += '<td class="' + c + '__size">' + esc(it.size) + "</td>";
            if (rest) out.push("            " + rest);
            out.push("          </tr>");
          });
          out.push("        </tbody>");
          out.push("      </table>");
        }
        out.push("    </div>");
        var n = m.items.filter(function (it) { return m.selected.indexOf(it.id) > -1; }).length;
        var forms = m.count.map(function (p) { return " data-count-" + p[0] + '="' + esc(p[1]) + '"'; }).join("") +
                    m.picked.map(function (p) { return " data-picked-" + p[0] + '="' + esc(p[1]) + '"'; }).join("");
        out.push('    <div class="' + c + '__bar">');
        out.push('      <p class="' + c + '__selected" role="status"' + forms + ">" + esc(n ? said(m.picked, n, lang) : said(m.count, m.items.length, lang)) + "</p>");
        if (m.cancel) out.push('      <button class="' + c + "__button " + c + '__cancel" type="submit" formmethod="dialog" value="cancel">' + esc(m.cancel) + "</button>");
        var acts = m.actions.map(function (a) {
          return '<button class="' + c + "__act" + (a.danger ? " " + c + "__act--danger" : "") + (a.primary ? " " + c + "__act--primary" : "") + '" type="submit" name="action" value="' + esc(a.id) + '">' + esc(a.label) + "</button>";
        }).join("");
        out.push('      <div class="' + c + '__actions">' + acts + "</div>");
        out.push("    </div>");
        out.push("  </form>");
      }
      out.push('  <div class="' + c + '__empty"' + (state === "empty" ? "" : " hidden") + '><p class="' + c + '__none">' + esc(m.empty_title) + "</p>" +
               '<a class="' + c + "__button " + c + '__add" href="' + esc(m.upload_href) + '">' + esc(m.empty_link) + "</a></div>");
      out.push('  <p class="' + c + '__status" role="status" data-sorted="' + esc(m.s_sorted) + '" data-ascending="' + esc(m.ascending) + '" data-descending="' + esc(m.descending) + '">' +
               (state === "loading" ? esc(m.s_loading) : "") + "</p>");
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
  else (root.UGRender = root.UGRender || {}).files = make;
})(this);
