/* UI Gallery · render-tree.js · the tree view, rendered in the browser for the Inspector.
   A line-for-line port of render() and compose() in styles/_tree_model.py; the data (base, icons, parts)
   comes from that file through the page. tools/check.py runs both over every look, selection mode, size, state,
   content case, edge case and part combination and fails the build if one character differs. */
(function (root) {
  "use strict";
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }
  function make(D) {
    function svg(cls, s, p) {
      return D.svg.replace("{cls}", cls).replace(/\{s\}/g, String(s)).replace("{p}", p);
    }
    function kids(nd, m) {
      if (m.empty && nd.id === m.empty_in) return [];
      if (nd.lazy) return null;
      return nd.kids;
    }
    function state(nd, m) {
      var ks = nd.kids || [];
      if (!ks.length) return m.checked.indexOf(nd.id) > -1 ? "true" : "false";
      var got = ks.map(function (k) { return state(k, m); });
      if (got.every(function (g) { return g === "true"; })) return "true";
      if (got.every(function (g) { return g === "false"; })) return "false";
      return "mixed";
    }
    function visible(nodes, m, out) {
      nodes.forEach(function (nd) {
        out.push(nd.id);
        var ks = kids(nd, m);
        if (m.expanded.indexOf(nd.id) > -1 && ks && ks.length) visible(ks, m, out);
      });
      return out;
    }
    function note(c, level, text, spin, pad) {
      var s = spin ? '<span class="' + c + '__spin" aria-hidden="true"></span>' : "";
      return pad + '<li class="' + c + "__item " + c + '__item--note" role="treeitem" aria-level="' + level + '" aria-setsize="1" aria-posinset="1" aria-disabled="true" tabindex="-1" style="--_d: ' + (level - 1) + '">' +
        '<span class="' + c + '__row"><span class="' + c + '__toggle" aria-hidden="true"></span>' + s + '<span class="' + c + '__label">' + esc(text) + "</span></span></li>";
    }
    function items(c, uid, nodes, level, m, stop, pad) {
      var out = [];
      var more = (level > 1 && m.more_in === m._parent) ? m.more : 0;
      var size = nodes.length + more;
      nodes.forEach(function (nd, i) { out = out.concat(item(c, uid, nd, level, i + 1, size, m, stop, pad)); });
      if (more) {
        out.push(pad + '<li class="' + c + "__item " + c + '__item--more" role="treeitem" aria-level="' + level + '" aria-setsize="' + size + '" aria-posinset="' + (nodes.length + 1) + '" tabindex="-1" style="--_d: ' + (level - 1) + '">' +
          '<span class="' + c + '__row"><span class="' + c + '__toggle" aria-hidden="true"></span><span class="' + c + '__label">' + esc(m.more_label.replace("{}", String(more))) + "</span></span></li>");
      }
      return out;
    }
    function item(c, uid, nd, level, pos, size, m, stop, pad) {
      var nid = nd.id;
      var folder = "kids" in nd || !!nd.lazy;
      var ks = kids(nd, m);
      var exp = folder && m.expanded.indexOf(nid) > -1;
      var multi = m.mode === "multi";
      var n = (folder && m.counts && ks && ks.length) ? ks.length : 0;
      var a = ['class="' + c + '__item"', 'role="treeitem"', 'aria-level="' + level + '"', 'aria-setsize="' + size + '"', 'aria-posinset="' + pos + '"'];
      if (folder) a.push('aria-expanded="' + (exp ? "true" : "false") + '"');
      if (multi) a.push('aria-checked="' + state(nd, m) + '"');
      else a.push('aria-selected="' + (nid === m.selected ? "true" : "false") + '"');
      if (m.disabled.indexOf(nid) > -1) a.push('aria-disabled="true"');
      a.push('aria-labelledby="' + uid + "-" + nid + (n ? " " + uid + "-" + nid + "-n" : "") + '"');
      a.push('tabindex="' + (nid === stop ? "0" : "-1") + '"');
      a.push('style="--_d: ' + (level - 1) + '"');
      var row = '<span class="' + c + '__toggle" aria-hidden="true">' + (folder ? svg("", 14, D.icons.chev).replace(' class=""', "") : "") + "</span>";
      if (multi) {
        var st = state(nd, m);
        row += '<span class="' + c + '__check" aria-hidden="true">' + (st !== "false" ? svg("", 12, D.icons[st]).replace(' class=""', "") : "") + "</span>";
      }
      if (m.icons) row += svg(c + "__icon", 16, D.icons[folder ? "folder" : "file"]);
      row += '<span class="' + c + '__label" id="' + uid + "-" + nid + '">' + esc(m.labels[nid]) + "</span>";
      if (n) row += '<span class="' + c + '__count" id="' + uid + "-" + nid + '-n">' + n + '<span class="' + c + '__sr">' + esc(m.items) + "</span></span>";
      var out = [pad + "<li " + a.join(" ") + ">", pad + '  <span class="' + c + '__row">' + row + "</span>"];
      if (exp && !(ks && ks.length)) {
        var busy = ks === null && m.loading;
        out.push(pad + '  <ul class="' + c + '__group" role="group"' + (busy ? ' aria-busy="true"' : "") + ">");
        out.push(note(c, level + 1, busy ? m.loading_label : m.empty_label, busy, pad + "    "));
        out.push(pad + "  </ul>");
      } else if (ks && ks.length) {
        out.push(pad + '  <ul class="' + c + '__group" role="group"' + (exp ? "" : " hidden") + ">");
        out = out.concat(items(c, uid, ks, level + 1, Object.assign({}, m, { _parent: nid }), stop, pad + "    "));
        out.push(pad + "  </ul>");
      }
      out.push(pad + "</li>");
      return out;
    }
    function render(look, m0, uid) {
      uid = uid || "files";
      var m = Object.assign({}, D.base, m0, { _parent: "" });
      var c = "tree-" + look.id;
      var mods = "";
      if (m.size && m.size !== "m") mods += " " + c + "--" + m.size;
      if (m.lines) mods += " " + c + "--lines";
      var vis = visible(m.nodes, m, []);
      var stop = (m.mode !== "multi" && vis.indexOf(m.selected) > -1) ? m.selected : vis[0];
      var attrs = 'class="' + c + mods + '"' + (m.dir ? ' dir="' + m.dir + '"' : "");
      var status = m.loading ? m.status_loading : "";
      var out = ["<div " + attrs + ">", '  <ul class="' + c + '__tree" role="tree" aria-label="' + esc(m.name) + '"' + (m.mode === "multi" ? ' aria-multiselectable="true"' : "") + ' data-loading="' + esc(m.loading_label) + '" data-ug="tree">'];
      out = out.concat(items(c, uid, m.nodes, 1, m, stop, "    "));
      out.push("  </ul>", '  <span class="' + c + '__status" role="status">' + esc(status) + "</span>", "</div>");
      return out.join("\n");
    }

    function compose(content, st, parts, controls) {
      var m = Object.assign({}, content || {}, controls || {}, st || {});
      D.parts.forEach(function (p) {
        if (parts.indexOf(p.id) > -1) Object.assign(m, p.m || {});
        else if (p.off) Object.assign(m, p.off);
      });
      return m;
    }
    return { render: render, compose: compose };
  }
  if (typeof module !== "undefined" && module.exports) module.exports = make;
  else (root.UGRender = root.UGRender || {}).tree = make;
})(this);
