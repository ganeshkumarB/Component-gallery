/* UI Gallery · render-carousel.js · the carousel, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_carousel_model.py; the data (base, icons, parts, looks)
   comes from that file through the page. tools/check.py runs both over every look, view, state, content case,
   edge case and part combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function fmt(t, kw) {
    Object.keys(kw).forEach(function (k) { t = t.split("{" + k + "}").join(String(kw[k])); });
    return t;
  }
  function make(D) {
    function icon(name) { return D.svg.split("{p}").join(D.icons[name]); }
    function perOf(look) {
      for (var i = 0; i < D.looks.length; i++) if (D.looks[i].id === look.id) return D.looks[i].n;
      return look.n;
    }

    function render(look, m0, uid) {
      var m = Object.assign({}, D.base, m0); uid = uid || "carousel";
      var c = "car-" + look.id;
      var n = parseInt(m.view || perOf(look), 10);
      var total = m.slides.length;
      var stops = Math.max(1, total - n + 1);
      var mods = m.view ? " " + c + "--" + m.view : "";
      var attrs = ['class="' + c + mods + '"', 'aria-roledescription="carousel"'];
      attrs.push(m.title_on ? 'aria-labelledby="' + uid + '-title"' : 'aria-label="' + esc(m.label) + '"');
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      if (m.autoplay) {
        attrs.push('data-autoplay="' + m.delay + '"');
        if (m.paused) attrs.push("data-paused");
      }
      var out = ["<section " + attrs.join(" ") + ">"];
      if (m.title_on) out.push('  <h3 class="' + c + '__title" id="' + uid + '-title">' + esc(m.label) + "</h3>");
      var busy = m.loading ? ' aria-busy="true"' : "";
      out.push('  <ul class="' + c + '__track" id="' + uid + '-track"' + busy + ">");
      m.slides.forEach(function (s, k) {
        var lab = esc(fmt(m.slide_label, { i: k + 1, n: total })), body, card;
        if (m.loading) {
          body = '<div class="' + c + '__body"><span class="' + c + '__bar"></span><span class="' + c + '__bar"></span></div>';
          card = '<article class="' + c + "__card " + c + '__card--loading"><div class="' + c + '__media" aria-hidden="true"></div>' + body + "</article>";
        } else {
          body = '<div class="' + c + '__body"><a class="' + c + '__name" href="' + m.href + '">' + esc(s.name) + "</a>" +
                 '<p class="' + c + '__text">' + esc(s.text) + "</p></div>";
          card = '<article class="' + c + '__card"><div class="' + c + '__media" aria-hidden="true"></div>' + body + "</article>";
        }
        out.push('    <li class="' + c + '__slide" role="group" aria-roledescription="slide" aria-label="' + lab + '">' + card + "</li>");
      });
      out.push("  </ul>");
      out.push('  <div class="' + c + '__controls">');
      if (m.autoplay) {
        var word = m.paused ? m.play : m.pause, ico = m.paused ? "play" : "pause";
        var words = 'data-pause="' + esc(m.pause) + '" data-play="' + esc(m.play) + '"';
        out.push('    <button class="' + c + '__rotate" type="button" aria-controls="' + uid + '-track" ' + words + ">" + icon(ico) + "<span>" + esc(word) + "</span></button>");
      }
      var ctl = 'aria-controls="' + uid + '-track"';
      out.push('    <button class="' + c + "__arrow " + c + '__prev" type="button" ' + ctl + ' aria-label="' + esc(m.prev_label) + '" aria-disabled="true">' + icon("prev") + "</button>");
      if (!m.dots_off) {
        out.push('    <div class="' + c + '__dots" role="group" aria-label="' + esc(m.dots_label) + '">');
        for (var i = 1; i <= total; i++) {
          var cur = i === 1 ? ' aria-current="true"' : "";
          var hid = i > stops ? " hidden" : "";
          out.push('      <button class="' + c + '__dot" type="button" ' + ctl + ' aria-label="' + esc(fmt(m.dot_label, { i: i })) + '"' + cur + hid + "></button>");
        }
        out.push("    </div>");
      }
      if (m.count_on) {
        var t = n === 1 ? fmt(m.count, { a: 1, n: total }) : fmt(m.count_range, { a: 1, b: n, n: total });
        out.push('    <span class="' + c + '__count">' + esc(t) + "</span>");
      }
      var dis = stops === 1 ? ' aria-disabled="true"' : "";
      out.push('    <button class="' + c + "__arrow " + c + '__next" type="button" ' + ctl + ' aria-label="' + esc(m.next_label) + '"' + dis + ">" + icon("next") + "</button>");
      out.push("  </div>");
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
  else (root.UGRender = root.UGRender || {}).carousel = make;
})(this);
