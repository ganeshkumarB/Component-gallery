/* UI Gallery: the same look as a React component (JSX + its CSS file), a Vue single-file component, a Svelte
   component, an Angular standalone component or a web component (custom element).
   Made from the HTML and CSS the copy buttons give, so all three always match. */
(function () {
  "use strict";
  var VOID = /^(area|base|br|col|embed|hr|img|input|link|meta|source|track|wbr)$/;
  var BOOL = /^(allowfullscreen|async|autofocus|checked|controls|default|defer|disabled|formnovalidate|hidden|inert|ismap|loop|multiple|muted|novalidate|open|playsinline|readonly|required|reversed|selected)$/;
  var REACT_ATTR = {
    "class": "className", "for": "htmlFor", tabindex: "tabIndex", readonly: "readOnly", maxlength: "maxLength", minlength: "minLength",
    colspan: "colSpan", rowspan: "rowSpan", autocomplete: "autoComplete", autofocus: "autoFocus", contenteditable: "contentEditable",
    spellcheck: "spellCheck", enterkeyhint: "enterKeyHint", inputmode: "inputMode", datetime: "dateTime", novalidate: "noValidate",
    formnovalidate: "formNoValidate", accesskey: "accessKey", srcset: "srcSet", usemap: "useMap", allowfullscreen: "allowFullScreen",
    crossorigin: "crossOrigin", playsinline: "playsInline", "xlink:href": "xlinkHref", "xml:space": "xmlSpace", "xmlns:xlink": "xmlnsXlink"
  };
  /* attributes React types as numbers: written as {n} so they type-check in TypeScript too */
  var NUM = /^(tabindex|rows|cols|size|span|colspan|rowspan|maxlength|minlength|start|high|low|optimum|aria-(level|posinset|setsize|valuenow|valuemin|valuemax|colcount|colindex|colspan|rowcount|rowindex|rowspan))$/;
  function camel(s) { return s.replace(/-([a-z])/g, function (_, c) { return c.toUpperCase(); }); }
  function q(s) { return JSON.stringify(s); }
  function pascal(s) { return String(s).replace(/&.*$/, "").replace(/[^A-Za-z0-9]+/g, " ").trim().split(/\s+/).map(function (w) { return w.charAt(0).toUpperCase() + w.slice(1); }).join(""); }
  function singular(w) { return /(x|ch|sh)es$/i.test(w) ? w.slice(0, -2) : /ies$/i.test(w) ? w.slice(0, -3) + "y" : /s$/i.test(w) && !/ss$/i.test(w) ? w.slice(0, -1) : w; }
  function names(s) {
    var comp = pascal(singular((s.componentName || window.UG && UG.componentName || "").replace(/\s*&.*$/, "").trim())), look = pascal(s.name || "Look");
    var fn = look + (comp && look.indexOf(comp) < 0 ? comp : "");
    if (!/^[A-Z]/.test(fn)) fn = "Ui" + fn;
    return { fn: fn, file: fn.replace(/([a-z0-9])([A-Z])/g, "$1-$2").toLowerCase() };
  }
  function parse(html) { var t = document.createElement("template"); t.innerHTML = html; return t.content; }

  /* ---- JSX */
  function styleObj(v) {
    var parts = [];
    v.split(";").forEach(function (d) {
      var i = d.indexOf(":"); if (i < 0) return;
      var k = d.slice(0, i).trim(), val = d.slice(i + 1).trim(); if (!k) return;
      parts.push((k.indexOf("--") === 0 ? q(k) : camel(k.toLowerCase())) + ": " + q(val));
    });
    return "{{ " + parts.join(", ") + " }}";
  }
  /* JSX drops whitespace that holds a line break, so a space that renders between inline parts is written out */
  function jsxText(node) {
    var raw = node.nodeValue, prev = node.previousSibling, next = node.nextSibling;
    if (!/\S/.test(raw)) return !/\n/.test(raw) && prev && next ? '{" "}' : "";
    var core = raw.replace(/[ \t\n\r\f]+/g, " ").trim();
    core = /[{}<>]/.test(core) ? "{" + q(core) + "}" : core.replace(/ /g, "&nbsp;");
    var lead = prev && /^[ \t]/.test(raw) ? '{" "}' : "", trail = next && /[ \t]$/.test(raw) ? '{" "}' : "";
    return lead + core + trail;
  }
  function jsxAttrs(el) {
    var tag = el.localName, svg = el.namespaceURI === "http://www.w3.org/2000/svg", out = [];
    var selVal = tag === "select" && el.querySelector("option[selected]");
    Array.prototype.forEach.call(el.attributes, function (a) {
      var n = a.name, v = a.value;
      if (/^on/i.test(n)) return; /* no inline handlers in the gallery; never carry one over */
      if (n === "style") { out.push("style=" + styleObj(v)); return; }
      if (tag === "option" && n === "selected") return; /* the select gets defaultValue */
      if ((tag === "input" || tag === "textarea") && n === "value") { out.push("defaultValue=" + q(v)); return; }
      if (tag === "input" && n === "checked") { out.push("defaultChecked"); return; }
      var k = REACT_ATTR[n] || (n.indexOf("aria-") === 0 || n.indexOf("data-") === 0 ? n : svg && n.indexOf("-") > 0 ? camel(n) : n);
      if (BOOL.test(n) && (v === "" || v === n)) { out.push(k); return; }
      if (NUM.test(n) && /^-?\d+(\.\d+)?$/.test(v.trim())) { out.push(k + "={" + v.trim() + "}"); return; }
      out.push(k + "=" + q(v));
    });
    if (selVal) out.push("defaultValue=" + q(selVal.getAttribute("value") != null ? selVal.getAttribute("value") : selVal.textContent));
    if (tag === "textarea" && el.textContent) out.push("defaultValue=" + q(el.textContent));
    return out.length ? " " + out.join(" ") : "";
  }
  function jsx(node, pad, rootAttrs) {
    if (node.nodeType === 3) { var t = jsxText(node); return t ? pad + t : ""; }
    if (node.nodeType === 8) return pad + "{/*" + node.nodeValue.replace(/\*\//g, "* /") + "*/}";
    if (node.nodeType !== 1) return "";
    var tag = node.localName, open = "<" + tag + (rootAttrs ? rootAttrs(jsxAttrs(node)) : jsxAttrs(node));
    var kids = tag === "textarea" ? [] : Array.prototype.map.call(node.childNodes, function (c) { return jsx(c, pad + "  "); }).filter(Boolean);
    if (VOID.test(tag) || !kids.length) return pad + open + " />";
    var flat = kids.length === 1 && node.childNodes.length === 1 && node.firstChild.nodeType === 3;
    if (flat && (pad + open + ">" + kids[0].trim() + "</" + tag + ">").length <= 100) return pad + open + ">" + kids[0].trim() + "</" + tag + ">";
    return pad + open + ">\n" + kids.join("\n") + "\n" + pad + "</" + tag + ">";
  }
  function react(s) {
    var n = names(s), frag = parse(s.html), roots = Array.prototype.filter.call(frag.childNodes, function (c) { return c.nodeType === 1 || c.nodeType === 3 && /\S/.test(c.nodeValue); });
    var body = roots.length === 1 ? jsx(roots[0], "    ") : "    <>\n" + roots.map(function (c) { return jsx(c, "      "); }).filter(Boolean).join("\n") + "\n    </>";
    var lines = ['import "./' + n.file + '.css"; // the CSS tab, saved next to this file', ""];
    if (s.html.indexOf("data-ug=") > -1) lines.push("// The data-ug parts get their behaviour from " + (s.script || (window.UG && UG.script) || "the component's script") + ". Load it once, or rebuild them as state.");
    lines.push("export function " + n.fn + "() {", "  return (", body, "  );", "}", "");
    return lines.join("\n");
  }

  /* ---- React with TypeScript: the root element's own props, typed, so a className merges and the rest
     (id, aria-*, handlers, ref in React 19) reach the element */
  function tsStyles(code) {
    var cast = false;
    code = code.replace(/style=\{\{ ((?:"[^"]*"|[^}"])*) \}\}/g, function (m, body) { if (body.indexOf('"--') < 0) return m; cast = true; return "style={{ " + body + " } as CSSProperties}"; });
    if (cast) code = code.replace(/^import type \{ ComponentPropsWithoutRef \} from "react";/m, 'import type { ComponentPropsWithoutRef, CSSProperties } from "react";')
                         .replace(/^import type React from "react";/m, 'import type React from "react";\nimport type { CSSProperties } from "react";');
    return code;
  }
  function reactTs(s) { return tsStyles(reactTsRaw(s)); }
  function reactTsRaw(s) {
    var n = names(s), frag = parse(s.html), roots = Array.prototype.filter.call(frag.childNodes, function (c) { return c.nodeType === 1 || c.nodeType === 3 && /\S/.test(c.nodeValue); });
    var one = roots.length === 1 && roots[0].nodeType === 1 ? roots[0] : null, lines = [];
    if (one) {
      var tag = one.localName;
      var merge = function (attrs) {
        var m = attrs.match(/ className="([^"]*)"/);
        attrs = m ? attrs.replace(m[0], " className={[" + q(m[1]) + ", className].filter(Boolean).join(\" \")}") : attrs + " className={className}";
        return attrs + " {...rest}";
      };
      lines.push('import type { ComponentPropsWithoutRef } from "react";', 'import "./' + n.file + '.css"; // the CSS tab, saved next to this file', "");
      if (s.html.indexOf("data-ug=") > -1) lines.push("// The data-ug parts get their behaviour from " + (s.script || (window.UG && UG.script) || "the component's script") + ". Load it once, or rebuild them as state.");
      lines.push("export type " + n.fn + "Props = Omit<ComponentPropsWithoutRef<" + q(tag) + '>, "children">;', "",
        "export function " + n.fn + "({ className, ...rest }: " + n.fn + "Props) {", "  return (", jsx(one, "    ", merge), "  );", "}", "");
      return lines.join("\n");
    }
    return react(s).replace("export function " + n.fn + "() {", "export function " + n.fn + "(): React.JSX.Element {").replace(/^/, 'import type React from "react";\n');
  }

  /* ---- Vue: the markup is already a valid template */
  function vue(s) {
    var tpl = s.html.trim().split("\n").map(function (l) { return "  " + l; }).join("\n");
    var lines = ["<template>", tpl, "</template>", ""];
    if (s.html.indexOf("data-ug=") > -1) lines.splice(0, 0, "<!-- The data-ug parts get their behaviour from " + (s.script || (window.UG && UG.script) || "the component's script") + ". Load it once, or rebuild them with refs. -->");
    lines.push("<style>", s.css.trim(), "</style>", "");
    return lines.join("\n");
  }

  function behaviourNote(s, how) {
    return s.html.indexOf("data-ug=") > -1 ? "The data-ug parts get their behaviour from " + (s.script || (window.UG && UG.script) || "the component's script") + ". " + how : "";
  }
  /* braces start an expression in Svelte and Angular templates, and @ starts a block in Angular: write them as entities */
  function braceSafe(html, at) {
    var out = html.replace(/[{}]/g, function (c) { return c === "{" ? "&#123;" : "&#125;"; });
    return at ? out.replace(/@/g, "&#64;") : out;
  }
  function indent(text, pad) { return text.trim().split("\n").map(function (l) { return pad + l; }).join("\n"); }

  /* ---- Svelte: the markup as the template; the CSS as a plain imported file, because a component <style> is scoped
     and drops selectors it can't see in the markup (state classes the script adds, [data-theme] on <html>) */
  function svelte(s) {
    var n = names(s), note = behaviourNote(s, "Load it once in your layout, or rebuild them with Svelte state.");
    return (note ? "<!-- " + note + " -->\n" : "") + "<script>\n  import \"./" + n.file + ".css\"; // the CSS tab, saved next to this file\n</script>\n\n" + braceSafe(s.html.trim(), false) + "\n";
  }

  /* ---- Angular: a standalone component. Encapsulation off, because the class names are already unique and
     the script and the theme read them as written */
  function angular(s) {
    var n = names(s), note = behaviourNote(s, "Load it once in angular.json scripts, or rebuild them with signals.");
    var tpl = braceSafe(s.html.trim(), true).replace(/\\/g, "\\\\").replace(/`/g, "\\`").replace(/\$\{/g, "\\${");
    return [
      'import { Component, ViewEncapsulation } from "@angular/core";',
      note ? "// " + note : null,
      "",
      "@Component({",
      '  selector: "ui-' + n.file + '",',
      "  standalone: true,",
      "  template: `",
      indent(tpl, "    "),
      "  `,",
      '  styleUrl: "./' + n.file + '.css", // the CSS tab, saved next to this file',
      "  encapsulation: ViewEncapsulation.None,",
      "})",
      "export class " + n.fn + "Component {}",
      ""
    ].filter(function (l) { return l !== null; }).join("\n");
  }

  /* ---- Web component: a custom element that draws the markup in the light DOM, so the page's tokens.css and
     the component scripts reach it as they reach plain HTML. The CSS tab goes in a normal stylesheet. */
  function webComponent(s) {
    var n = names(s), tag = "ui-" + n.file, cls = "Ui" + n.fn;
    var note = behaviourNote(s, "Load it once; it finds these parts after the element connects.");
    var tpl = s.html.trim().replace(/\\/g, "\\\\").replace(/`/g, "\\`").replace(/\$\{/g, "\\${");
    return [
      "// <" + tag + "></" + tag + "> · link the CSS tab as a stylesheet on the page",
      note ? "// " + note : null,
      "const template = `",
      indent(tpl, "  "),
      "`;",
      "",
      "class " + cls + " extends HTMLElement {",
      "  connectedCallback() {",
      "    if (this.childElementCount) return; // already drawn, or given its own markup",
      '    this.style.display = "contents"; // the element adds no box of its own',
      "    this.innerHTML = template;",
      "  }",
      "}",
      'if (!customElements.get("' + tag + '")) customElements.define("' + tag + '", ' + cls + ");",
      ""
    ].filter(function (l) { return l !== null; }).join("\n");
  }

  /* ---- Tailwind: the same CSS in Tailwind's components layer. Nothing is rewritten as utilities, so it draws exactly
     what the preview draws; being in the layer, any utility in the markup still wins over it. */
  function tailwind(s) {
    var first = (s.html.match(/class="([^"\s]+)/) || [])[1] || "the-class";
    return [
      "/* Tailwind v4: paste into your CSS file, after @import \"tailwindcss\";",
      "   The markup is the HTML tab, unchanged. The style sits in the components layer,",
      "   so utilities still win: class=\"" + first + " w-full mt-4\".",
      "   For bg-accent, text-muted and the other tokens as utilities, add tokens/tailwind.css. */",
      "@layer components {",
      indent(s.css, "  "),
      "}",
      ""
    ].join("\n");
  }

  /* ---- Prompt: the style as a brief for an AI coding assistant, so it lands in the reader's own stack and conventions */
  function prompt(s) {
    var comp = s.componentName || (window.UG && UG.componentName) || "component", js = s.script || (window.UG && UG.script);
    var lines = [
      "Add this " + singular(comp.replace(/\s*&.*$/, "").trim()).toLowerCase() + " (\"" + (s.name || "style") + "\" from UI Gallery) to my project.",
      "",
      "- Use my project's framework, file layout and naming; turn the markup into a component if that's how my code works.",
      "- Keep the class names, and keep the CSS custom properties (--accent, --bg, --fg, --line…) with their fallbacks, so my theme tokens restyle it.",
      "- Keep the :focus-visible, disabled, forced-colors and prefers-reduced-motion rules, and the native elements and ARIA attributes as they are.",
      js && s.html.indexOf("data-ug=") > -1 ? "- The data-ug parts get their keyboard and open/close behaviour from " + js + " (MIT, no dependencies). Port that behaviour or load the script; don't drop it." : null,
      "- Replace the sample words with my real content, and tell me what you changed.",
      s.note ? "" : null,
      s.note ? "What it is: " + s.note : null,
      "",
      "HTML:",
      "```html", s.html.trim(), "```",
      "",
      "CSS:",
      "```css", s.css.trim(), "```",
      ""
    ];
    return lines.filter(function (l) { return l !== null; }).join("\n");
  }
  /* ---- Embed: an iframe of the style on its own page (docs/embed/), for docs, a blog or a design review */
  function embed(s) {
    if (!s.slug || !s.sid) return "<!-- Open a style from its component page to embed it. -->";
    var base = new URL("../embed/", location.href).href, src = base + "?c=" + encodeURIComponent(s.slug) + "&s=" + encodeURIComponent(s.sid);
    return [
      "<!-- " + (s.name || "Style") + " from UI Gallery, live. Add &theme=dark or &theme=light to fix the theme; otherwise it follows the reader's system. -->",
      '<iframe src="' + src + '" title="' + (s.name || "UI Gallery style").replace(/"/g, "&quot;") + ', from UI Gallery" width="100%" height="240" loading="lazy" style="border: 0; border-radius: 12px;"></iframe>',
      ""
    ].join("\n");
  }

  window.UGFormats = {
    react: react, tsx: reactTs, prompt: prompt, embed: embed, vue: vue, svelte: svelte, angular: angular, wc: webComponent, tailwind: tailwind, names: names,
    get: function (s, lang) {
      var f = { tailwind: tailwind, react: react, tsx: reactTs, vue: vue, svelte: svelte, angular: angular, wc: webComponent, prompt: prompt, embed: embed }[lang];
      return f ? f(s) : lang === "css" ? s.css : s.html;
    },
    label: { html: "HTML", css: "CSS", tailwind: "Tailwind", react: "React", tsx: "React TS", prompt: "Prompt", embed: "Embed code", vue: "Vue", svelte: "Svelte", angular: "Angular", wc: "Web component" }
  };
})();
