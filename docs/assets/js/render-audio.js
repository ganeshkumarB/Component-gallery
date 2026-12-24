/* UI Gallery · the audio player renderer, in the browser. A line-for-line port of render() and compose() in
   styles/_audio_model.py: the Inspector calls it on every change. tools/check.py renders every state both ways and
   fails the build if they differ. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function sub(s, k, v) { return String(s).split(k).join(v); }
  function clock(s) {
    s = Math.floor(s);
    var h = Math.floor(s / 3600), m = Math.floor(s % 3600 / 60), x = s % 60;
    return (h ? h + ":" + (m < 10 ? "0" : "") + m : String(m)) + ":" + (x < 10 ? "0" : "") + x;
  }

  function make(D) {
    function icon(name, cls, size) {
      return sub(sub(sub(D.svg, "{c}", cls ? ' class="' + cls + '"' : ""), "{s}", String(size || 18)), "{p}", D.icons[name]);
    }

    function render(look, m0, uid) {
      uid = uid || "player";
      var m = Object.assign({}, D.base, look.m || {}, m0);
      var c = "aud-" + look.id;
      var title = String(m.title), d = parseInt(m.duration, 10);
      var name = function (k) { return esc(sub(m[k], "{title}", title)); };
      var attrs = ['class="' + c + (look.at || "") + '"'];
      if (m.lang) attrs.push('lang="' + m.lang + '"');
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      if (!m.nojs) attrs.push('data-ug="audio"');
      attrs.push('data-duration="' + d + '"');
      if (m.demo) attrs.push('data-demo="' + esc(m.demo) + '"');
      var out = ["<div " + attrs.join(" ") + ">"];
      if (look.art) out.push('  <span class="' + c + '__art" aria-hidden="true"></span>');
      out.push('  <button class="' + c + '__play" type="button" aria-label="' + name("play") + '" data-play="' + name("play") + '" data-pause="' + name("pause") + '" data-again="' + name("again") + '" hidden>' +
               icon("go", c + "__go") + icon("pause", c + "__pause") + icon("again", c + "__again") + "</button>");
      out.push('  <div class="' + c + '__head">');
      out.push('    <p class="' + c + '__title">' + esc(title) + "</p>");
      if (m.meta_on && m.meta) out.push('    <p class="' + c + '__meta">' + esc(m.meta) + "</p>");
      out.push("  </div>");
      out.push('  <audio class="' + c + '__media" controls preload="none" aria-label="' + esc(title) + '"' + (m.muted ? " muted" : "") + "></audio>");
      out.push('  <div class="' + c + '__controls" role="group" aria-label="' + esc(m.group) + '" hidden>');
      out.push('    <span class="' + c + "__time " + c + '__time--now" aria-hidden="true">' + clock(0) + "</span>");
      var wave = "";
      if (look.bars) {
        wave = '<span class="' + c + '__wave" aria-hidden="true">' +
          D.wave.slice(0, look.bars).map(function (h) { return '<span class="' + c + '__bar" style="--_h: ' + h + '"></span>'; }).join("") + "</span>";
      }
      out.push('    <span class="' + c + '__scrub">' + wave + '<input class="' + c + '__seek" type="range" min="0" max="' + d + '" step="' + (d >= 300 ? 5 : 1) + '" value="0" ' +
               'aria-label="' + esc(m.seek) + '" aria-valuetext="' + esc(m.seek_now) + '" data-text="' + esc(m.seek_text) + '"></span>');
      out.push('    <span class="' + c + "__time " + c + '__time--left" aria-hidden="true">' + D.minus + clock(d) + "</span>");
      if (m.skip_on) {
        out.push('    <button class="' + c + '__skip" type="button" data-skip="-15" aria-label="' + esc(m.back) + '">' + icon("back", "", 16) + '<span aria-hidden="true">15</span></button>');
        out.push('    <button class="' + c + '__skip" type="button" data-skip="30" aria-label="' + esc(m.fwd) + '"><span aria-hidden="true">30</span>' + icon("fwd", "", 16) + "</button>");
      }
      var vol = m.volume_on
        ? '<input class="' + c + '__vol" type="range" min="0" max="100" step="5" value="100" aria-label="' + esc(m.volume) + '" aria-valuetext="100%">'
        : "";
      out.push('    <span class="' + c + '__sound"><button class="' + c + '__mute" type="button" aria-pressed="' + (m.muted ? "true" : "false") + '" aria-label="' + esc(m.mute) + '">' +
               icon("loud", c + "__loud") + icon("off", c + "__off") + "</button>" + vol + "</span>");
      if (m.speed_on) {
        var opts = m.rates.map(function (r) { return '<option value="' + r + '"' + (r === String(m.rate) ? " selected" : "") + ">" + r + "×</option>"; }).join("");
        out.push('    <label class="' + c + '__speed"><span class="' + c + '__sr">' + esc(m.speed) + '</span><select class="' + c + '__rate">' + opts + "</select></label>");
      }
      out.push("  </div>");
      out.push('  <p class="' + c + '__status" role="status" data-playing="' + esc(m.s_playing) + '" data-paused="' + esc(m.s_paused) + '" ' +
               'data-buffering="' + esc(m.s_buffering) + '" data-ended="' + esc(m.s_ended) + '"></p>');
      out.push('  <div class="' + c + '__fail" hidden>' + icon("alert", c + "__warn") + '<p class="' + c + '__error" id="' + uid + '-error">' + esc(m.error) + "</p>" +
               '<button class="' + c + '__retry" type="button" aria-describedby="' + uid + '-error">' + esc(m.retry) + "</button></div>");
      if (m.transcript_on && m.transcript && m.transcript.length) {
        out.push('  <details class="' + c + '__fold"' + (m.open ? " open" : "") + ">");
        out.push('    <summary class="' + c + '__toggle">' + esc(m.transcript_label) + icon("chev", c + "__chev", 16) + "</summary>");
        m.transcript.forEach(function (line) { out.push('    <p class="' + c + '__text">' + esc(line) + "</p>"); });
        out.push("  </details>");
      }
      out.push("</div>");
      return out.join("\n");
    }

    function compose(content, state, parts, controls) {
      var m = {};
      [content || {}, controls || {}, state || {}].forEach(function (x) { Object.assign(m, x); });
      D.parts.forEach(function (p) {
        if (parts.indexOf(p.id) > -1) Object.assign(m, p.m || {});
        else if (p.off) Object.assign(m, p.off);
      });
      return m;
    }

    return { render: render, compose: compose };
  }

  if (typeof module !== "undefined" && module.exports) module.exports = make;
  else (root.UGRender = root.UGRender || {}).audio = make;
})(this);
