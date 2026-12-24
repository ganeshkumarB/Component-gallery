/* UI Gallery · render-mappins.js · map pins, rendered in the browser for the Inspector.
   A line-for-line port of markers(), render() and compose() in styles/_mappins_model.py; the data (base, icons, the
   stand-in drawings, parts, looks) comes from that file through the page. tools/check.py runs both over every look,
   state, content case, edge case, part and control combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function sub(s, k, v) { return String(s).split(k).join(String(v)); }

  // The pins in the list's order, a cluster standing where its first place would be
  function markers(m) {
    var have = {}, groups = [], member = {}, out = [], seen = [];
    m.places.forEach(function (p, i) { have[p.key] = i; });
    m.clusters.forEach(function (g) {
      var keys = g.keys.filter(function (k) { return have[k] !== undefined; });
      if (keys.length < 2) return;
      var title = sub(sub(m.near, "{n}", keys.length), "{near}", g.near);
      var names = keys.map(function (k) { return m.places[have[k]].name; }).join(m.join);
      groups.push({ x: g.x, y: g.y, keys: keys, title: title, names: names, short: sub(m.many, "{n}", keys.length) });
      keys.forEach(function (k) { member[k] = groups.length - 1; });
    });
    m.places.forEach(function (p, i) {
      if (member[p.key] === undefined) {
        out.push({ i: i, p: p, g: null });
      } else if (seen.indexOf(member[p.key]) < 0) {
        seen.push(member[p.key]);
        out.push({ i: i, p: p, g: groups[member[p.key]] });
      }
    });
    return out;
  }

  function make(D) {
    function icon(name, cls, size) {
      return sub(sub(sub(D.svg, "{c}", cls ? ' class="' + cls + '"' : ""), "{s}", size || 18), "{p}", D.icons[name]);
    }

    function render(look, m0, uid) {
      uid = uid || "mappins";
      var m = Object.assign({}, D.base, m0);
      var c = "pin-" + look.id, face = look.face, state = m.state || "";
      var loading = state === "loading", failed = state === "error", none = state === "empty";
      var places = none ? [] : m.places;
      var pins = none || failed || loading ? [] : markers(m);
      var isOff = function (p) { return m.off.indexOf(p.kind) > -1; };
      var attrs = ['class="' + c + '"', m.title_on ? 'aria-labelledby="' + uid + '-title"' : 'aria-label="' + esc(m.title) + '"'];
      if (m.lang) attrs.push('lang="' + m.lang + '"');
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      if (!m.nojs) attrs.push('data-ug="mappins"');
      var out = ["<section " + attrs.join(" ") + ">"];
      if (m.title_on) out.push('  <h3 class="' + c + '__title" id="' + uid + '-title">' + esc(m.title) + "</h3>");
      if (m.find) {
        var f = m.find;
        out.push('  <form class="' + c + '__find" action="' + esc(f.action) + '" method="get"><label class="' + c + '__field"><span class="' + c + '__label">' + esc(f.label) + "</span>" +
                 '<input class="' + c + '__input" type="search" name="near" value="' + esc(f.value) + '"></label><button class="' + c + '__button" type="submit">' + esc(f.button) + "</button></form>");
      }
      out.push('  <div class="' + c + '__body"' + (loading ? ' aria-busy="true"' : "") + ">");
      // the open place: the pin that stands for it, and what the card says
      var now = null;
      pins.forEach(function (k) {
        if (m.open && (k.g ? k.g.keys.indexOf(m.open) > -1 : m.open === k.p.key)) now = k;
      });
      var at = "";
      if (now) {
        var spot = now.g || now.p;
        at = ' data-open style="--_x: ' + spot.x + "%; --_y: " + spot.y + '%"';
      }
      out.push('    <div class="' + c + '__plan" role="group" aria-label="' + esc(m.map_label) + '"' + at + ">");
      if (failed) {
        out.push('      <div class="' + c + '__fail" role="alert">' + icon("alert", c + "__warn", 20) + '<p class="' + c + '__error" id="' + uid + '-error">' + esc(m.error) + "</p>" +
                 '<button class="' + c + "__button " + c + '__retry" type="button" aria-describedby="' + uid + '-error" hidden>' + esc(m.retry) + "</button></div>");
      } else if (loading) {
        var dots = places.map(function (p) { return '<span class="' + c + "__bone " + c + '__bone--pin" style="--_x: ' + p.x + "%; --_y: " + p.y + '%"></span>'; }).join("");
        out.push('      <div class="' + c + '__ground"></div>' + dots);
      } else {
        var art = D.art[m.art || look.art].map(function (a) { return '<path class="' + c + "__" + a[0] + '" d="' + a[1] + '"/>'; }).join("");
        if (m.route) art += '<path class="' + c + '__route" d="M' + places.map(function (p) { return p.x + " " + p.y; }).join("L") + '"/>';
        out.push("      " + D.note);
        out.push('      <svg class="' + c + '__ground" aria-hidden="true" viewBox="0 0 100 100" preserveAspectRatio="none">' + art + "</svg>");
        pins.forEach(function (k) {
          var p = k.p, g = k.g, on = k === now ? ' aria-current="true" data-open' : "";
          if (g) {
            out.push('      <a class="' + c + "__pin " + c + '__pin--many" href="#' + uid + "-" + g.keys[0] + '" data-places="' + g.keys.join(" ") + '" data-title="' + esc(g.title) + '" data-names="' + esc(g.names) + '" ' +
                     'style="--_x: ' + g.x + "%; --_y: " + g.y + '%" aria-label="' + esc(g.title) + '"' + on + '><span class="' + c + '__face" aria-hidden="true">' + (face === "number" ? esc(g.short) : g.keys.length) + "</span></a>");
            return;
          }
          var said = face === "number" ? [String(k.i + 1)] : [];
          said.push(p.name);
          if (face === "label" && p.name.indexOf(p.tag) < 0) said.push(p.tag);
          said.push(m.words[p.kind]);
          var text = face === "label" ? esc(p.tag) : face === "number" ? String(k.i + 1) : "";
          out.push('      <a class="' + c + "__pin" + (isOff(p) ? " " + c + "__pin--off" : "") + '" href="#' + uid + "-" + p.key + '" data-place="' + p.key + '" style="--_x: ' + p.x + "%; --_y: " + p.y + '%" aria-label="' + esc(said.join(m.join)) + '"' + on + ">" +
                   '<span class="' + c + '__face" aria-hidden="true">' + text + "</span></a>");
        });
        if (look.grid) {
          var cells = function (s) { return s.split("").map(function (x) { return "<span>" + x + "</span>"; }).join(""); };
          out.push('      <span class="' + c + '__axis" aria-hidden="true">' + cells("ABCDEF") + '</span><span class="' + c + "__axis " + c + '__axis--y" aria-hidden="true">' + cells("1234") + "</span>");
        }
        if (pins.length) {
          var side = "top", name = "", addr = "", status = "", off = "", go = m.go, href = "#" + uid + "-" + places[0].key;
          if (now) {
            side = (now.g || now.p).y >= 52 ? "top" : "bottom";
            if (now.g) {
              name = now.g.title; addr = now.g.names; go = m.see; href = "#" + uid + "-" + now.g.keys[0];
            } else {
              name = now.p.name; addr = m.addr_on ? now.p.addr : ""; status = now.p.status; href = m.base + now.p.key;
              off = isOff(now.p) ? " " + c + "__state--off" : "";
            }
          }
          out.push('      <div class="' + c + '__card" id="' + uid + '-card" role="group" aria-labelledby="' + uid + '-card-name" data-side="' + side + '" data-go="' + esc(m.go) + '" data-see="' + esc(m.see) + '"' + (now ? "" : " hidden") + ">" +
                   '<p class="' + c + '__cname" id="' + uid + '-card-name">' + esc(name) + '</p><p class="' + c + '__caddr">' + esc(addr) + '</p><p class="' + c + "__state" + off + '">' + esc(status) + "</p>" +
                   '<a class="' + c + '__go" href="' + esc(href) + '">' + esc(go) + '</a><button class="' + c + '__close" type="button" aria-label="' + esc(m.close) + '">' + icon("close") + "</button></div>");
        }
      }
      out.push("    </div>");
      var region = places.length > 8 && !loading ? ' role="region" aria-label="' + esc(m.list_label) + '" tabindex="0"' : "";
      out.push('    <div class="' + c + '__side"' + region + ">");
      if (none) {
        out.push('      <div class="' + c + '__empty" role="status"><p class="' + c + '__lead">' + esc(m.empty) + '</p><a class="' + c + '__button" href="' + esc(m.empty_href) + '">' + esc(m.empty_link) + "</a></div>");
      } else if (loading) {
        var row = '<li class="' + c + '__place"><div class="' + c + '__text"><span class="' + c + '__bone"></span><span class="' + c + "__bone " + c + '__bone--s"></span></div></li>';
        out.push('      <ul class="' + c + '__list" aria-hidden="true">' + places.map(function () { return row; }).join("") + "</ul>");
      } else {
        var tag = look.ol ? "ol" : "ul";
        out.push("      <" + tag + ' class="' + c + '__list" role="list">');
        places.forEach(function (p, i) {
          var here = now && (now.g ? now.g.keys.indexOf(p.key) > -1 : p.key === now.p.key);
          var key = face === "number" ? String(i + 1) : "";
          if (look.grid) key = "ABCDEF".charAt(Math.min(5, Math.floor(p.x * 6 / 100))) + Math.min(4, Math.floor(p.y / 25) + 1);
          out.push('        <li class="' + c + '__place" id="' + uid + "-" + p.key + '" data-place="' + p.key + '"' + (here ? ' aria-current="true"' : "") + ">" +
                   (key ? '<span class="' + c + '__key" aria-hidden="true">' + key + "</span>" : "") +
                   '<div class="' + c + '__text"><a class="' + c + '__name" href="' + esc(m.base + p.key) + '">' + esc(p.name) + '</a><p class="' + c + '__line">' +
                   (m.addr_on ? '<span class="' + c + '__addr">' + esc(p.addr) + "</span>" : "") +
                   '<span class="' + c + "__state" + (isOff(p) ? " " + c + "__state--off" : "") + '">' + esc(p.status) + "</span></p></div>" +
                   (m.show_on ? '<button class="' + c + '__show" type="button" aria-label="' + esc(sub(m.show, "{name}", p.name)) + '" hidden>' + icon("show") + "</button>" : "") +
                   "</li>");
        });
        out.push("      </" + tag + ">");
      }
      out.push("    </div>");
      out.push("  </div>");
      out.push('  <p class="' + c + '__status" role="status">' + (loading ? esc(m.loading) : "") + "</p>");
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
  else (root.UGRender = root.UGRender || {}).mappins = make;
})(this);
