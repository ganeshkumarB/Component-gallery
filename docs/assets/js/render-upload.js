/* UI Gallery · render-upload.js · the file upload, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_upload_model.py; the data (base, icons, parts)
   comes from that file through the page. tools/check.py runs both over every look, state, content case,
   edge case and part combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function make(D) {
    function svg(cls, s, p) { return D.svg.replace("{cls}", cls).replace(/\{s\}/g, String(s)).replace("{p}", p); }
    function sub(t, k, v) { return t.split(k).join(v); }

    function rowsFor(m) {
      if (m.rows && m.rows.length) return m.rows;
      var fs = m.files, ph = m.phase;
      if (ph === "uploading") return [Object.assign({}, fs[0], { status: "done" }), Object.assign({}, fs[1], { status: "uploading", pct: 64 })];
      if (ph === "done") return [Object.assign({}, fs[0], { status: "done" }), Object.assign({}, fs[1], { status: "done" })];
      if (ph === "error") return [Object.assign({}, fs[0], { status: "done" }), Object.assign({}, fs[2], { status: "failed" })];
      return [Object.assign({}, fs[0], { status: "done" })];
    }

    function statusText(rows, m) {
      if (!rows.length) return "";
      var sts = rows.map(function (r) { return r.status || "done"; });
      if (sts.indexOf("failed") > -1) return m.st_failed;
      if (sts.indexOf("uploading") > -1) return m.st_busy;
      return m.st_done;
    }

    function fileRow(c, f, m) {
      var st = f.status || "done", name = f.name, dot = name.lastIndexOf(".");
      var base = dot > 0 ? name.slice(0, dot) : name, ext = dot > 0 ? name.slice(dot) : "";
      var row = '<li class="' + c + "__file " + c + "__file--" + st + '">' + svg(c + "__ficon", 20, D.icons.file);
      row += '<span class="' + c + '__name" title="' + esc(name) + '"><span class="' + c + '__base">' + esc(base) + '</span><span class="' + c + '__ext">' + esc(ext) + "</span></span>";
      var meta;
      if (st === "failed") meta = svg(c + "__state", 14, D.icons.alert) + "<span>" + esc(f.error || m.failed) + "</span>";
      else if (st === "uploading") meta = "<span>" + esc(sub(sub(m.progress, "{size}", f.size), "{pct}", String(f.pct))) + "</span>";
      else meta = svg(c + "__state", 14, D.icons.check) + "<span>" + esc(f.size) + "</span>";
      row += '<span class="' + c + '__meta">' + meta + "</span>";
      if (st === "uploading") {
        row += '<span class="' + c + '__bar" role="progressbar" aria-label="' + esc(sub(m.uploading, "{name}", name)) + '" aria-valuemin="0" aria-valuemax="100" aria-valuenow="' + f.pct + '">' +
          '<span class="' + c + '__fill" style="--_v: ' + f.pct + '"></span></span>';
      }
      var acts = "";
      if (st === "failed") acts += '<button class="' + c + "__btn " + c + '__btn--text" type="button" aria-label="' + esc(sub(m.retry_sr, "{name}", name)) + '">' + esc(m.retry) + "</button>";
      var key = st === "uploading" ? "cancel" : "remove";
      acts += '<button class="' + c + '__btn" type="button" aria-label="' + esc(sub(m[key], "{name}", name)) + '">' + svg(c + "__x", 16, D.icons.x) + "</button>";
      return row + '<span class="' + c + '__acts">' + acts + "</span></li>";
    }

    function render(look, m0, uid) {
      uid = uid || "files";
      var m = Object.assign({}, D.base, m0);
      var c = "upload-" + look.id;
      var single = m.mode === "single", off = !!m.disabled;
      var drag = !!m.dragover && !off;
      var attrs = ['class="' + c + (drag ? " " + c + "--dragover" : "") + '"'];
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      var rej = m.rejected || (m.phase === "error" ? m.rej_type : "");
      var inp = ['class="' + c + '__input"', 'type="file"'];
      if (!single) inp.push("multiple");
      inp.push('accept="' + m.accept + '"');
      inp.push('aria-labelledby="' + uid + '-label"');
      inp.push('aria-describedby="' + uid + "-cta " + uid + "-hint" + (rej ? " " + uid + "-err" : "") + '"');
      if (rej) inp.push('aria-invalid="true"');
      if (off) inp.push("disabled");
      var zone = "<input " + inp.join(" ") + ">";
      if (m.icon_on) zone += svg(c + "__icon", 20, D.icons.upload);
      if (drag) zone += '<span class="' + c + '__cta" id="' + uid + '-cta">' + esc(m.drop) + "</span>";
      else {
        var orr = m.touch ? "" : '<span class="' + c + '__or">' + esc(single ? m.or_one : m.or) + "</span>";
        zone += '<span class="' + c + '__cta" id="' + uid + '-cta"><span class="' + c + '__link">' + esc(single ? m.choose_one : m.choose) + "</span>" + orr + "</span>";
      }
      zone += '<span class="' + c + '__hint" id="' + uid + '-hint">' + esc(off ? m.disabled_hint : m.hint) + "</span>";
      var out = '<span class="' + c + '__label" id="' + uid + '-label">' + esc(m.label) + '</span><label class="' + c + '__zone">' + zone + "</label>";
      if (rej) out += '<p class="' + c + '__error" id="' + uid + '-err">' + svg(c + "__erricon", 16, D.icons.alert) + "<span>" + esc(rej) + "</span></p>";
      var rows = m.list_on ? rowsFor(m) : [];
      if (rows.length) out += '<ul class="' + c + '__list" aria-label="' + esc(m.list_label) + '">' + rows.map(function (f) { return fileRow(c, f, m); }).join("") + "</ul>";
      out += '<p class="' + c + '__sr" role="status">' + esc(statusText(rows, m)) + "</p>";
      return "<div " + attrs.join(" ") + ">" + out + "</div>";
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
  else (root.UGRender = root.UGRender || {}).upload = make;
})(this);
