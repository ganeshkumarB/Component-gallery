/* UI Gallery · render-video.js · video players, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_video_model.py; the data (base, svg, icons, poster, says,
   parts, looks) comes from that file through the page. tools/check.py runs both over every look, state, content case,
   edge case and part combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function sub(s, k, v) { return String(s).split(k).join(String(v)); }
  function two(n) { return (n < 10 ? "0" : "") + n; }
  function clock(s, long) {
    s = Math.max(0, Math.floor(s));
    var h = Math.floor(s / 3600), m = Math.floor(s % 3600 / 60), x = s % 60;
    return (h || long ? h + ":" + two(m) : String(m)) + ":" + two(x);
  }
  function make(D) {
    function ico(c, name, hidden) { return sub(sub(sub(D.svg, "{c}", c), "{h}", hidden ? " hidden" : ""), "{p}", D.icons[name]); }

    function render(look, m0, uid) {
      uid = uid || "video";
      var m = Object.assign({}, D.base, m0);
      var c = "vid-" + look.id;
      var state = m.state || "";
      var d = Math.floor(m.duration);
      var at = state === "ended" ? d : Math.min(Math.floor(m.at), d);
      var on = state === "playing" || state === "buffering", long = d >= 3600;
      var attrs = ['class="' + c + '"'];
      if (m.lang) attrs.push('lang="' + m.lang + '"');
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      if (!m.nojs) attrs.push('data-ug="video"');
      if (d) attrs.push('data-duration="' + d + '"');
      if (state) attrs.push('data-state="' + state + '"');
      if (!m.show_title) attrs.push('aria-label="' + esc(m.title) + '"');
      var out = ["<figure " + attrs.join(" ") + ">", '  <div class="' + c + '__frame">'];
      if (m.poster) out.push("    " + sub(D.poster, "{c}", c));
      out.push('    <video class="' + c + '__media" controls playsinline preload="metadata"' + (m.muted ? " muted" : "") + ' aria-label="' + esc(m.title) + '"></video>');
      if (m.show_cc) {
        var showing = !!m.cc_on && !!m.track;
        var track = m.track ? ' data-cue="' + esc(m.cue) + '"' : "";
        out.push('    <p class="' + c + '__cue"' + track + (showing ? "" : " hidden") + ">" + (showing ? esc(m.cue) : "") + "</p>");
      }
      out.push('    <p class="' + c + '__wait"' + (state === "buffering" ? "" : " hidden") + ">" + esc(m.wait) + "</p>");
      out.push('    <div class="' + c + '__fail"' + (state === "error" ? "" : " hidden") + '><p class="' + c + '__error" id="' + uid + '-error">' + esc(m.error) + "</p>" +
               '<button class="' + c + '__retry" type="button" aria-describedby="' + uid + '-error">' + esc(m.retry) + "</button></div>");
      out.push("  </div>");
      out.push('  <div class="' + c + '__bar"' + (state === "error" ? " inert" : "") + " hidden>");
      var name = state === "ended" ? m.replay : on ? m.pause : m.play;
      var face = state === "ended" ? "replay" : on ? "pause" : "play";
      var icons = ["play", "pause", "replay"].map(function (k) { return ico(c, k, k !== face); }).join("");
      out.push('    <button class="' + c + '__play" type="button" data-play="' + esc(m.play) + '" data-pause="' + esc(m.pause) + '" data-replay="' + esc(m.replay) + '" aria-label="' + esc(name) + '">' + icons + "</button>");
      out.push('    <span class="' + c + '__time"><span class="' + c + '__cur">' + clock(at, long) + '</span><span class="' + c + '__sep" aria-hidden="true">/</span><span class="' + c + '__dur">' + clock(d, long) + "</span></span>");
      out.push('    <input class="' + c + '__seek" type="range" min="0" max="' + d + '" step="1" value="' + at + '" aria-label="' + esc(m.seek) + '" data-of="' + esc(m.of) + '">');
      var muted = !!m.muted;
      var level = m.show_volume ? '<input class="' + c + '__level" type="range" min="0" max="100" step="5" value="' + Math.floor(m.volume) + '" aria-label="' + esc(m.level) + '">' : "";
      out.push('    <span class="' + c + '__vol"><button class="' + c + "__mute " + c + '__btn" type="button" aria-pressed="' + (muted ? "true" : "false") + '" aria-label="' + esc(m.mute) + '">' +
               ico(c, "sound", muted) + ico(c, "muted", !muted) + "</button>" + level + "</span>");
      var opts = [];
      if (m.show_cc) {
        var pressed = m.cc_on && m.track ? "true" : "false";
        opts.push('      <button class="' + c + "__cc " + c + '__btn" type="button" aria-pressed="' + pressed + '" aria-label="' + esc(m.cc) + '" data-none="' + esc(m.cc_none) + '">' + ico(c, "cc") + "</button>");
      }
      if (m.show_speed) {
        var options = m.rates.map(function (r) { return '<option value="' + r + '"' + (r === String(m.rate) ? " selected" : "") + ">" + r + "×</option>"; }).join("");
        opts.push('      <select class="' + c + '__speed" aria-label="' + esc(m.speed) + '">' + options + "</select>");
      }
      if (m.show_full) {
        opts.push('      <button class="' + c + "__full " + c + '__btn" type="button" data-enter="' + esc(m.enter) + '" data-exit="' + esc(m.exit) + '" aria-label="' + esc(m.enter) + '">' +
                  ico(c, "enter") + ico(c, "exit", true) + "</button>");
      }
      if (opts.length) out = out.concat(['    <span class="' + c + '__opts">'], opts, ["    </span>"]);
      out.push("  </div>");
      var says = D.says.map(function (k) { return " data-" + sub(k, "_", "-") + '="' + esc(m["say_" + k]) + '"'; }).join("");
      out.push('  <p class="' + c + '__live" role="status"' + says + "></p>");
      if (m.show_title) {
        var meta = m.meta ? ' <span class="' + c + '__meta">' + esc(m.meta) + "</span>" : "";
        out.push('  <figcaption class="' + c + '__title"><span class="' + c + '__name">' + esc(m.title) + "</span>" + meta + "</figcaption>");
      }
      out.push("</figure>");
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
  else (root.UGRender = root.UGRender || {}).video = make;
})(this);
