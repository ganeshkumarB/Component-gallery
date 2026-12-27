/* Kalai Kit · render-mapper.js · the import mapper, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_mapper_model.py; the data (base, parts) comes from that
   file through the page. tools/check.py runs both over every look, size, state, content case, edge case and part
   combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function e(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;").replace(/\n/g, "&#10;");
  }
  function make(D) {
    function render(look, m0, uid) {
      var m = Object.assign({}, D.base, m0), c = "mapper-" + look.id, mods = m.size && m.size !== "m" ? " " + c + "--" + m.size : "";
      uid = uid || "mapper";
      var attrs = ['class="' + c + mods + '"', 'data-ug="mapper"', 'data-csv="' + e(m.csv) + '"', m.title_on ? 'aria-labelledby="' + uid + '-title"' : 'aria-label="' + e(m.title) + '"'];
      if (m.state) attrs.push('data-state="' + m.state + '"');
      if (m.dir) attrs.push('dir="' + m.dir + '"');
      var out = ["<section " + attrs.join(" ") + ">"];
      if (m.title_on) out.push('  <h3 class="' + c + '__title" id="' + uid + '-title">' + e(m.title) + "</h3>");
      if (m.end_title) {
        out.push('  <div class="' + c + '__end"><b>' + e(m.end_title) + "</b>" + (m.end_text ? " <span>" + e(m.end_text) + "</span>" : "") + "</div>");
      } else {
        out.push('  <div class="' + c + '__map">');
        if (m.heads_on) out.push('    <div class="' + c + '__heads" aria-hidden="true"><span>' + e(m.w_file) + "</span><span>" + e(m.w_to) + "</span></div>");
        out.push('    <ul class="' + c + '__list">');
        m.cols.forEach(function (x) {
          if (m.state === "reading") {
            out.push('      <li class="' + c + '__row" aria-hidden="true"><span class="' + c + '__col"><span class="' + c + '__bone" style="width: 55%; margin-block: 14px"></span></span> <span class="' + c + '__line"></span> <span class="' + c + '__bone"></span></li>');
            return;
          }
          var opts = '<option value="">' + e(m.w_none) + "</option>";
          m.fields.forEach(function (f) {
            var more = (f.type ? ' data-type="' + f.type + '"' : "") + (f.need ? " data-need" : "") + (f.like ? ' data-like="' + e(f.like) + '"' : "") + (f.options ? ' data-options="' + e(f.options) + '"' : "");
            opts += '<option value="' + f.k + '"' + more + (f.k === x.f ? " selected" : "") + ">" + e(f.t) + "</option>";
          });
          var sample = m.sample_on ? ' <span class="' + c + '__sample">' + e(x.sample) + "</span>" : "";
          out.push('      <li class="' + c + '__row" data-is="' + x.is_ + '">',
            '        <span class="' + c + '__col"><b class="' + c + '__name">' + e(x.n) + "</b>" + sample + "</span>",
            '        <span class="' + c + '__line" aria-hidden="true"></span>',
            '        <label class="' + c + '__pick"><span class="' + c + '__sr">' + e(m.w_into.split("{}").join(x.n)) + '</span><select class="' + c + '__in">' + opts + "</select></label>",
            '        <span class="' + c + '__is">' + e(x.said) + "</span>", "      </li>");
        });
        out.push("    </ul>", "  </div>");
        if (m.bad.length) {
          out.push('  <div class="' + c + '__bad" role="group" aria-label="' + e(m.w_fix) + '">', '    <ul class="' + c + '__fixes">');
          m.bad.forEach(function (b, i) {
            var f = m.fields.filter(function (y) { return y.k === b.f; })[0];
            var name = m.w_value.replace("{}", function () { return f.t; }).replace("{}", function () { return b.row; });
            out.push('      <li class="' + c + '__fix" data-row="' + b.row + '" data-field="' + b.f + '"><span class="' + c + '__where">' + e(m.w_row.split("{}").join(b.row)) + "</span>",
              '        <input class="' + c + '__in" type="text" value="' + e(b.v) + '" autocomplete="off" aria-label="' + e(name) + '" aria-invalid="true" aria-describedby="' + uid + "-why" + i + '">',
              '        <button class="' + c + "__btn " + c + '__skip" type="button" aria-label="' + e(m.w_skip + ", " + b.row) + '">' + e(m.w_skip) + "</button>",
              '        <p class="' + c + '__why" id="' + uid + "-why" + i + '">' + e(b.why) + "</p></li>");
          });
          out.push("    </ul>");
          if (m.more) out.push('    <p class="' + c + '__more">' + e(m.more) + "</p>");
          out.push("  </div>");
        }
      }
      var bar = m.progress ? '<progress class="' + c + '__bar" value="' + m.progress + '" max="100" aria-label="' + e(m.title) + '"></progress>' : "";
      var undo = m.undo_on ? ' <button class="' + c + "__btn " + c + '__undo" type="button">' + e(m.w_undo) + "</button>" : "";
      var go = m.go ? ' <button class="' + c + "__btn " + c + '__go" type="button">' + e(m.go) + "</button>" : "";
      out.push('  <div class="' + c + '__foot">' + bar + '<p class="' + c + "__count" + (m.count_bad ? " " + c + "__count--bad" : "") + '" role="status">' + e(m.count) + "</p>" + undo + go + "</div>", "</section>");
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
  else (root.UGRender = root.UGRender || {}).mapper = make;
})(this);
