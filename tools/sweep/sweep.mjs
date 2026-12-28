// Rendered sweep: every page in headless Chrome, measured the way the 0.24.3 audit measured it.
//
//   node tools/sweep/sweep.mjs                           gallery pages: light@1440, dark@1440, light@390
//   node tools/sweep/sweep.mjs --runs forced,narrow      forced colours (Windows high contrast) @1440, light@320
//   node tools/sweep/sweep.mjs --tabs                    also open every section tab (States, Edge cases, Guidelines) that is hidden on load; a section already on the page is measured once, with it
//   node tools/sweep/sweep.mjs --host                    copied code alone (docs/_host/): light, dark without
//                                                        color-scheme, and no tokens; @1440 and @320
//   node tools/sweep/sweep.mjs --host --regen            rewrite docs/_host/ first (it is also rewritten whenever a styles.json is newer)
//   node tools/sweep/sweep.mjs --pages button,menu       only these pages ("home", "icons", a component slug)
//   node tools/sweep/sweep.mjs --look glass            the templates in that theme (crisp, soft, glass, warm, mono); use with --pages templates/…
//   node tools/sweep/sweep.mjs --out f.json              full results (default tools/sweep/out/<mode>.json)
//   node tools/sweep/sweep.mjs --compare                 compare totals with tools/sweep/baseline.json: exit 1 if any got
//                                                        worse, 2 if it can't compare (--pages, or no baseline for a run)
//   node tools/sweep/sweep.mjs --write-baseline          store this run's totals in tools/sweep/baseline.json
//
// Contrast flags here come from computed colours and can't see gradients or images: tools/sweep/pixel.mjs confirms
// them from screenshots. Totals are counts of findings, so "better" is always "lower".
import { mkdirSync, readFileSync, writeFileSync, existsSync } from "node:fs";
import { join } from "node:path";
import { args, browser, serve, sleep, COMPONENTS, MODULES, ROOT, hostPages, RUNSETS, urlOf, compareTotals, reportComparison } from "./lib.mjs";

const A = args();
const HOST = !!A.host;
const OTHER = ["home", "templates", "templates/dashboard", "templates/chat", "templates/settings", "templates/records", "templates/sign-in", "icons", "backgrounds", "changelog", "collection", "describe", "design-tokens", "accessibility", "guidelines"];
const ALL = HOST ? COMPONENTS() : [...OTHER, ...COMPONENTS()];
// --templates: every step and state of every template, and the page that shows it. Neighbours in the list are different
// files, so each one is a fresh load. No baseline: anything but a control between 24 and 36px fails (--part 1/2 for half)
const T = A.templates ? MODULES() : [], [PART, PARTS] = String(A.part || "1/1").split("/").map(Number);
const SCENES = [...T.map(m => `templates/${m.id}/index`), ...Array.from({ length: Math.max(0, ...T.map(m => m.scenes.length)) }, (_, i) => [0, 1].flatMap(l => T.filter(m => m.scenes[i]).map(m => `templates/${m.files[l]}#${m.scenes[i]}`))).flat()].filter((_, i) => i % PARTS === PART - 1);
const PAGES = A.templates ? SCENES : A.pages ? String(A.pages).split(",") : ALL;

const RUNS = (A.runs ? String(A.runs).split(",") : HOST ? ["host-light", "host-dark", "host-bare", "host-narrow"] : ["light", "dark", "phone"])
  .map(k => ({ key: k, ...RUNSETS[k] }));
const MODE = HOST ? "host" : "gallery";
const OUT = A.out || join(ROOT, "tools/sweep/out", `${A.templates ? "templates" : MODE}${A.pages ? "-part" : ""}.json`);
const BASELINE = process.env.UG_BASELINE || join(ROOT, "tools/sweep/baseline.json");

// Runs in the page. Returns one record of findings; window.__ugForced marks a forced-colours run.
const EVAL = String.raw`(() => {
  // measure a still frame, settled in this same task so no timer can start a new animation before the readings:
  // entrances and timed bars run to their end, loops (spinners, shimmer) are held at their start
  document.getAnimations().forEach(a => { try { if (a.effect && a.effect.getComputedTiming().iterations === Infinity) { a.pause(); a.currentTime = 0; } else a.finish(); } catch (e) {} });
  const cv = document.createElement("canvas"); cv.width = cv.height = 1; const cx = cv.getContext("2d", { willReadFrequently: true });
  const rgba = c => { cx.clearRect(0,0,1,1); cx.fillStyle = "rgba(0,0,0,0)"; cx.fillStyle = c; cx.fillRect(0,0,1,1); const d = cx.getImageData(0,0,1,1).data; return [d[0], d[1], d[2], d[3] / 255]; };
  const over = (top, bot) => { const a = top[3] + bot[3] * (1 - top[3]); if (!a) return [0,0,0,0]; return [0,1,2].map(i => (top[i]*top[3] + bot[i]*bot[3]*(1-top[3])) / a).concat(a); };
  const lum = c => { const f = v => { v /= 255; return v <= .03928 ? v / 12.92 : Math.pow((v + .055) / 1.055, 2.4); }; return .2126*f(c[0]) + .7152*f(c[1]) + .0722*f(c[2]); };
  const ratio = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x,y) + .05) / (Math.min(x,y) + .05); };
  const pageBg = rgba(getComputedStyle(document.body).backgroundColor);
  const canvasBg = pageBg[3] ? pageBg : rgba(getComputedStyle(document.documentElement).backgroundColor);
  const vis = el => { const r = el.getBoundingClientRect(); if (r.width < 1 || r.height < 1) return false; const s = getComputedStyle(el); return s.visibility !== "hidden" && s.display !== "none" && +s.opacity > 0.05; };
  const hiddenUp = el => !!el.closest("[hidden],[aria-hidden=true],[inert],dialog:not([open]),details:not([open]) > :not(summary)");
  // the States table's own cell (a look can hold a table of its own, like a calendar grid, inside that cell)
  const matrixCell = el => { const m = el.closest(".matrix"); if (!m) return null;
    for (let td = el.closest("td"); td; td = td.parentElement && td.parentElement.closest("td")) if (td.closest("table").parentElement === m) return td; return null; };
  const where = el => { const c = el.closest("[data-id],[data-look]"); if (c) { const sec = el.closest("[data-pane],section[id]"); return "look:" + (c.getAttribute("data-id") || c.getAttribute("data-look")) + (sec && sec.id ? " @" + sec.id : ""); }
    const td = matrixCell(el); if (td) { const head = td.closest("table").tHead; const col = head ? head.rows[0].cells[td.cellIndex] : null; return "look:" + td.parentElement.cells[0].textContent.replace(/\s+/g, " ").trim() + " @states/" + (col ? col.textContent.replace(/\s+/g, " ").trim() : td.cellIndex); }
    const s = el.closest("header,nav,aside,footer,dialog,section[id],main"); return "shell:" + (s ? (s.tagName.toLowerCase() + (s.id ? "#" + s.id : s.className ? "." + String(s.className).split(" ")[0] : "")) : "body"); };
  const tag = el => "<" + el.tagName.toLowerCase() + (el.getAttribute("role") ? " role=" + el.getAttribute("role") : "") + (el.className && typeof el.className === "string" ? " ." + el.className.split(" ")[0] : "") + ">";
  const bgOf = el => { const layers = []; let unknown = null; let op = 1;
    for (let n = el; n && n.nodeType === 1; n = n.parentElement) { const s = getComputedStyle(n); op *= +s.opacity;
      if (s.backgroundImage && s.backgroundImage !== "none") unknown = unknown || (s.backgroundImage.includes("gradient") ? "gradient" : "image");
      const c = rgba(s.backgroundColor); if (c[3] > 0) { layers.push(c); if (c[3] >= 0.999) break; } }
    let bg = canvasBg.slice(); for (let i = layers.length - 1; i >= 0; i--) bg = over(layers[i], bg); return { bg, unknown, op }; };
  const t = s => (s || "").replace(/\s+/g, " ").trim();
  const nameOf = el => {
    if (el.getAttribute("aria-label")) return t(el.getAttribute("aria-label"));
    const lb = el.getAttribute("aria-labelledby"); if (lb) { const s = lb.split(/\s+/).map(i => document.getElementById(i)).filter(Boolean).map(n => n.textContent).join(" "); if (t(s)) return t(s); }
    if (el.labels && el.labels.length) { const s = [...el.labels].map(l => l.textContent).join(" "); if (t(s)) return t(s); }
    if (el.tagName === "INPUT" && /^(button|submit|reset)$/.test(el.type) && el.value) return el.value;
    if (/^(INPUT|TEXTAREA|SELECT)$/.test(el.tagName)) return t(el.getAttribute("title")) || (el.placeholder ? "[placeholder] " + el.placeholder : "");
    return visText(el) || t(el.getAttribute("title")); };
  const visText = el => { let s = ""; const walk = n => { if (n.nodeType === 3) s += n.textContent; else if (n.nodeType === 1) { if (n.getAttribute("aria-hidden") === "true") return; if (n.tagName === "IMG") s += n.alt || ""; else if (n.getAttribute("aria-label")) s += " " + n.getAttribute("aria-label") + " "; else n.childNodes.forEach(walk); } }; walk(el); return t(s); };
  const plainText = el => { let s = ""; const walk = n => { if (n.nodeType === 3) s += n.textContent; else if (n.nodeType === 1 && n.getAttribute("aria-hidden") !== "true" && !/^(svg|SVG)$/.test(n.tagName) && !(getComputedStyle(n).position === "absolute" && n.getBoundingClientRect().width <= 1)) { s += " "; n.childNodes.forEach(walk); s += " "; } }; el.childNodes.forEach(walk); return t(s); };
  const missingWords = (shown, name) => { const nm = name.toLowerCase(); return (shown.toLowerCase().match(/[\p{L}\p{N}+]+/gu) || []).filter(w => !nm.includes(w)); };

  // the layout viewport: on a phone, innerWidth grows to fit content that overflows (shrink-to-fit), clientWidth doesn't
  const vw = document.documentElement.clientWidth;
  const out = { url: location.pathname + location.search + location.hash, overflowX: document.documentElement.scrollWidth - vw,
    dupIds: [], unnamed: [], small: [], under36: [], contrast: [], wideEls: [], badRefs: [], labelInName: [], busyStatus: [], stateLost: [], counts: {} };
  const ids = {}; document.querySelectorAll("[id]").forEach(e => { ids[e.id] = (ids[e.id] || 0) + 1; });
  out.dupIds = Object.entries(ids).filter(([k, v]) => v > 1).map(([k, v]) => k + "×" + v);
  document.querySelectorAll("[aria-labelledby],[aria-describedby],[aria-controls],label[for]").forEach(e => { ["aria-labelledby","aria-describedby","aria-controls","for"].forEach(a => { const v = e.getAttribute(a); if (!v) return; v.split(/\s+/).forEach(id => { if (id && !document.getElementById(id)) out.badRefs.push(where(e) + " " + a + "=" + id); }); }); });
  const SEL = "a[href],button,input:not([type=hidden]),select,textarea,summary,[tabindex]:not([tabindex='-1']),[role=button],[role=tab],[role=menuitem],[role=menuitemcheckbox],[role=menuitemradio],[role=checkbox],[role=switch],[role=option],[role=link],[role=slider],[role=radio],[role=combobox],[role=gridcell][tabindex]";
  const CONTROL = "a[href],button,input,select,textarea,summary,[role=button],[role=tab],[role=menuitem],[role=menuitemcheckbox],[role=menuitemradio],[role=checkbox],[role=switch],[role=option],[role=link],[role=radio]";  // not regions or groups: their text is their content
  let nInt = 0; const tgts = [];
  document.querySelectorAll(SEL).forEach(el => { if (!vis(el) || hiddenUp(el)) return; nInt++;
    const nm = nameOf(el);
    if (!nm) out.unnamed.push(where(el) + " " + tag(el));
    else if (nm.startsWith("[placeholder]")) out.unnamed.push(where(el) + " placeholder-only " + tag(el));
    // WCAG 2.5.3: a visible text label must be part of the accessible name
    const al = el.getAttribute("aria-label"); const shown = plainText(el);
    if (al && shown && el.matches(CONTROL) && el.tagName !== "TEXTAREA" &&  /* a textarea's text is what was typed, not a label */ /[a-z]{2}/i.test(shown) && missingWords(shown, al).length) out.labelInName.push(where(el) + " " + tag(el) + " shows \"" + shown.slice(0, 30) + "\", named \"" + al.slice(0, 30) + "\"");
    const r = el.getBoundingClientRect(); const inline = el.tagName === "A" && getComputedStyle(el).display === "inline" && el.closest("p,li,td,dd");
    const srOnly = /inset\(50%\)|rect\(0/.test(getComputedStyle(el).clipPath + getComputedStyle(el).clip);  // visually hidden until focus (skip links)
    if (!inline && !srOnly && el.type !== "hidden" && !(el.tagName === "INPUT" && /^(checkbox|radio)$/.test(el.type) && el.labels && el.labels.length && el.labels[0].getBoundingClientRect().height >= 24)) {
      if (r.width < 24 || r.height < 24) tgts.push({ el, r, small: where(el) + " " + tag(el) + " " + Math.round(r.width) + "x" + Math.round(r.height) });
      else if (r.height < 36 && where(el).startsWith("look:")) out.under36.push(where(el) + " " + tag(el) + " " + Math.round(r.height));
    }
    if (r.width && r.height) tgts.push({ el, r });
  });
  // WCAG 2.5.8 spacing exception (FG-16): an undersized target passes when a 24px circle centred on it meets no
  // other target and no other undersized target's circle. Those go to smallSpaced, the rest stay in small.
  out.smallSpaced = [];
  const ctr = r => [r.x + r.width / 2, r.y + r.height / 2];
  const hitsRect = (c, r) => { const dx = Math.max(r.x - c[0], 0, c[0] - r.right), dy = Math.max(r.y - c[1], 0, c[1] - r.bottom); return dx * dx + dy * dy < 144; };
  for (const t of tgts) if (t.small) {
    const c = ctr(t.r);
    const clear = tgts.every(o => o === t || o.el === t.el || o.el.contains(t.el) || t.el.contains(o.el) ||
      (o.small ? Math.hypot(...ctr(o.r).map((v, i) => v - c[i])) >= 24 && !hitsRect(c, o.r) : !hitsRect(c, o.r)));
    (clear ? out.smallSpaced : out.small).push(t.small);
  }
  out.counts.interactive = nInt;
  // R11: a live region inside a busy region is silenced by it
  document.querySelectorAll('[role=status],[role=alert],[aria-live]').forEach(el => { if (el.parentElement && el.parentElement.closest('[aria-busy="true"]')) out.busyStatus.push(where(el) + " " + tag(el)); });
  // a States table cell whose column shows the whole look inactive ("Disabled", "Unavailable"); a column that disables one part
  // ("Disabled item", "Unavailable row") is measured, its inactive part caught by the :disabled check below
  const inactiveCell = el => { const td = matrixCell(el); const th = td && td.closest("table").tHead?.rows[0]?.cells[td.cellIndex];
    return !!th && /^(disabled|unavailable)$/i.test(th.textContent.trim()); };
  // text contrast (computed colours; pixel.mjs confirms)
  const seen = new Set(); let nText = 0;
  const tw = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, { acceptNode: n => n.textContent.trim() ? 1 : 2 });
  for (let n = tw.nextNode(); n; n = tw.nextNode()) { const el = n.parentElement; if (!el || seen.has(el)) continue; seen.add(el);
    if (/^(SCRIPT|STYLE|NOSCRIPT|TEMPLATE|CODE|PRE|TEXTAREA|OPTION)$/.test(el.tagName) || el.closest("pre,code,svg,[data-copy-src]")) continue;
    if (!vis(el) || hiddenUp(el)) continue;
    if (el.closest(":disabled,[aria-disabled=true],.is-disabled,[data-state=disabled],label:has(:disabled)")) continue;  // inactive controls are exempt (WCAG 1.4.3)
    if (inactiveCell(el)) { out.counts.inactiveText = (out.counts.inactiveText || 0) + 1; continue; }  // same, for a States cell showing the whole look inactive
    const s = getComputedStyle(el); nText++;
    const fg0 = rgba(s.color); const { bg, unknown, op } = bgOf(el);
    if (op < 0.05) { out.counts.fadedText = (out.counts.fadedText || 0) + 1; continue; }  // faded out by an ancestor (a hover-only tag at opacity 0): nothing on screen to read, so no contrast to measure
    const fg = over([fg0[0], fg0[1], fg0[2], fg0[3] * op], bg);
    const r = ratio(fg, bg); const px = parseFloat(s.fontSize), wt = +s.fontWeight || 400;
    const need = (px >= 24 || (px >= 18.66 && wt >= 700)) ? 3 : 4.5;
    if (r < need - 0.005) out.contrast.push({ at: where(el), text: n.textContent.trim().slice(0, 40), ratio: +r.toFixed(2), need, px, unknown,
      fg: "rgb(" + fg.slice(0,3).map(Math.round) + ")", bg: "rgb(" + bg.slice(0,3).map(Math.round) + ")" }); }
  out.counts.textEls = nText;
  // sideways overflow that nothing clips (phone and narrow widths)
  if (vw < 500) { document.querySelectorAll("main *").forEach(e => { const r = e.getBoundingClientRect(); if (r.right > vw + 2 && r.width > 0 && vis(e) && !hiddenUp(e)) { let clip = false; for (let p = e.parentElement; p; p = p.parentElement) { const o = getComputedStyle(p).overflowX; if (o !== "visible") { clip = true; break; } } if (!clip) out.wideEls.push(where(e) + " " + tag(e) + " right=" + Math.round(r.right)); } }); }
  // forced colours: a selected / pressed / checked / current item must differ from an unselected sibling
  if (window.__ugForced) {
    const STATE = 'input:checked,[aria-selected="true"],[aria-pressed="true"],[aria-checked="true"],[aria-checked="mixed"],[aria-current]:not([aria-current="false"])';
    const OFF = el => el.matches("input") ? el.matches(":not(:checked)") : el.hasAttribute("aria-current") ? !el.hasAttribute("aria-current") || el.getAttribute("aria-current") === "false" : ["aria-selected","aria-pressed","aria-checked"].some(a => el.getAttribute(a) === "false");
    const box = n => { if (!n) return ""; const s = getComputedStyle(n), b = getComputedStyle(n, "::before"), a = getComputedStyle(n, "::after");
      return [s.outlineStyle !== "none" ? s.outlineStyle + s.outlineColor + s.outlineWidth : "", s.borderTopStyle + s.borderTopColor + s.borderTopWidth, s.borderBottomStyle + s.borderBottomColor + s.borderBottomWidth,
        s.borderLeftStyle + s.borderLeftWidth, s.backgroundColor, s.color, s.textDecorationLine, s.fontWeight, s.opacity, s.visibility,
        b.content + b.backgroundColor + b.borderTopColor + b.borderTopWidth + b.opacity + b.width, a.content + a.backgroundColor + a.borderTopColor + a.borderTopWidth + a.opacity + a.width].join("|"); };
    const sig = el => { const nx = el.nextElementSibling, lab = el.closest("label"); return [box(el), box(nx), box(nx && nx.firstElementChild), box(lab), [...el.querySelectorAll("svg,[class*=check],[class*=tick],[class*=dot]")].slice(0, 3).map(box).join("~")].join("#"); };
    const same = (a, b) => a.tagName === b.tagName && (a.getAttribute("role") || "") === (b.getAttribute("role") || "") && (a.type || "") === (b.type || "") && String(a.className).split(" ")[0] === String(b.className).split(" ")[0];
    document.querySelectorAll("[data-id],[data-look],.matrix tbody tr").forEach(card => {
      const on = [...card.querySelectorAll(STATE)].filter(e => (vis(e) || e.matches("input")) && !hiddenUp(e));
      const seenPeer = new Set();
      on.forEach(el => { const key = tag(el); if (seenPeer.has(key)) return;
        // a visible native radio or checkbox paints its own checked state in forced colours, which no computed style shows
        if (el.matches("input[type=radio], input[type=checkbox]") && getComputedStyle(el).appearance !== "none" && el.getBoundingClientRect().width >= 8) return;
        // not rendered at all (inside a tab panel that isn't shown): nothing to see in any mode
        if (!el.getClientRects().length) return;
        const peer = [...card.querySelectorAll(el.tagName)].find(p => p !== el && same(p, el) && OFF(p) && (vis(p) || p.matches("input")) && !hiddenUp(p));
        if (!peer) return; seenPeer.add(key);
        if (sig(el) === sig(peer)) out.stateLost.push(where(el) + " " + tag(el) + " " + (el.matches("input") ? ":checked" : [...el.attributes].map(a => a.name).find(n => /aria-(selected|pressed|checked|current)/.test(n)))); });
    });
  }
  out.imgNoAlt = [...document.images].filter(i => !i.hasAttribute("alt")).length;
  // one main heading a page. A template holds all its views in one file, so there it is one on screen in every state
  out.h1 = [...document.querySelectorAll("h1")].filter(e => !/\/templates\/[\w-]+\.html$/.test(location.pathname) || (e.textContent.trim() && !hiddenUp(e) && e.checkVisibility())).length;
  return out;
})()`;

const METRICS = ["errors", "overflowPages", "wideEls", "unnamed", "badRefs", "dupIds", "imgNoAlt", "h1Bad", "contrast", "small",
  "under36", "labelInName", "busyStatus", "stateLost"];

function total(results) {
  const by = {};
  for (const v of results) {
    const t = by[v.run] ||= Object.fromEntries(METRICS.map(m => [m, 0]));
    t.errors += (v.errors || []).length + (v.error ? 1 : 0);
    t.overflowPages += v.overflowX > 0 ? 1 : 0;
    for (const m of ["wideEls", "unnamed", "badRefs", "dupIds", "contrast", "small", "under36", "labelInName", "busyStatus", "stateLost"]) t[m] += (v[m] || []).length;
    t.imgNoAlt += v.imgNoAlt || 0;
    t.h1Bad += (!HOST && v.h1 !== undefined && v.h1 !== 1) ? 1 : 0;
  }
  return by;
}


async function main() {
  if (HOST) hostPages(!!A.regen);
  const srv = await serve(); const b = await browser(); const results = [];
  try {
    for (const run of RUNS) {
      const pg = await b.page(run);
      if (run.forced) await pg.S("Page.addScriptToEvaluateOnNewDocument", { source: "window.__ugForced = true" });
      if (A.look) {  // picked the way a visitor does; the templates read it from there
        await pg.goto(srv.base + "templates/", 800);
        await pg.evaluate(`(r => { if (!r) return; r.checked = true; r.dispatchEvent(new Event("change", { bubbles: true })); })(document.querySelector('input[name="tp-style"][value=${JSON.stringify(A.look)}]'))`);
        if (!await pg.evaluate(`!!localStorage.getItem("ug-page")`)) throw new Error(`--look ${A.look}: no such theme`);
      }
      for (const p of PAGES) {
        await pg.goto(urlOf(srv.base, run, p), HOST ? 600 : 1200);
        const views = [""];
        if (A.tabs && !HOST) views.push(...(await pg.evaluate(`[...document.querySelectorAll("[data-jump] a[data-tab]")].map(a => a.dataset.tab).filter(t => { if (t === "looks") return false; const s = document.getElementById(t); return !s || s.hidden || !s.getClientRects().length; })`) || []));
        for (const view of views) {
          // the gallery counts numbers up for 0.5-1s when they first come into view: wait past that before measuring
          if (view) { await pg.evaluate(`location.hash = ${JSON.stringify(view)}`); await sleep(1200); }
          let v;
          try { v = await pg.evaluate(EVAL); }
          catch (e) {  // one retry on a fresh load; a page that fails twice is recorded and makes the run incomplete
            console.error(`retrying ${run.key} ${p}${view ? "#" + view : ""} once: ${e.message}`);
            try { await pg.goto(urlOf(srv.base, run, p), HOST ? 600 : 1200); if (view) { await pg.evaluate(`location.hash = ${JSON.stringify(view)}`); await sleep(1200); } v = await pg.evaluate(EVAL); }
            catch (e2) { v = { error: String(e2.message).slice(0, 300) }; }
          }
          v.run = run.key; v.page = p + (view ? "#" + view : ""); v.errors = pg.errors.slice(); results.push(v);
          process.stdout.write(`${v.run} ${v.page} contrast=${v.contrast?.length} small=${v.small?.length} unnamed=${v.unnamed?.length} errors=${v.errors.length}${run.forced ? " stateLost=" + v.stateLost?.length : ""}${v.wideEls?.length ? " wide=" + v.wideEls.length : ""}\n`);
        }
      }
      await pg.close();
    }
  } finally { await b.close(); srv.close(); }
  mkdirSync(join(ROOT, "tools/sweep/out"), { recursive: true });
  writeFileSync(OUT, JSON.stringify(results, null, 1));
  const totals = total(results);
  console.log("\n== totals by run (lower is better)"); console.table(totals);
  console.log("full results: " + OUT);
  const base = existsSync(BASELINE) ? JSON.parse(readFileSync(BASELINE, "utf8")) : {};
  // a page whose measurement failed has no findings: the run is incomplete, like a --pages run
  const failed = results.filter(v => v.error).map(v => `${v.run} ${v.page}: ${v.error}`);
  if (failed.length) console.error("MEASUREMENT FAILED on " + failed.length + " page(s):\n  " + failed.join("\n  "));
  if (A.templates) {   // strict: nothing here is old enough to be excused
    const bad = results.flatMap(v => METRICS.filter(m => !["errors", "overflowPages", "imgNoAlt", "h1Bad", "under36"].includes(m) && (v[m] || []).length).map(m => `${v.run} ${v.page} ${m}: ${JSON.stringify(v[m][0]).slice(0, 220)}${v[m].length > 1 ? ` (+${v[m].length - 1})` : ""}`)
      .concat((v.errors || []).map(e => `${v.run} ${v.page} error: ${e}`), v.overflowX > 0 ? [`${v.run} ${v.page} is ${v.overflowX}px too wide`] : [], v.imgNoAlt ? [`${v.run} ${v.page}: ${v.imgNoAlt} images without alt`] : [], v.h1 !== 1 ? [`${v.run} ${v.page} has ${v.h1} main headings on screen`] : []));
    console.log(bad.length ? bad.map(x => "FAIL " + x).join("\n") : "nothing wrong in " + results.length + " template states"); process.exitCode = bad.length || failed.length ? 1 : 0; return;
  }
  if (A["write-baseline"]) {
    if (A.pages) { console.error("--write-baseline needs a full run (no --pages)"); process.exit(2); }
    if (failed.length) { console.error("--write-baseline refused: the run is incomplete"); process.exit(2); }
    base[MODE + (A.tabs ? "+tabs" : "")] = { ...(base[MODE + (A.tabs ? "+tabs" : "")] || {}), ...totals };
    writeFileSync(BASELINE, JSON.stringify(base, null, 2) + "\n"); console.log("baseline updated: " + BASELINE);
  }
  if (A.compare) reportComparison(compareTotals(totals, base[MODE + (A.tabs ? "+tabs" : "")],
    { partial: A.pages ? "a partial run (--pages) can't be compared with whole-site totals" : failed.length ? `${failed.length} page(s) could not be measured` : false }));
  else if (failed.length) process.exitCode = 2;
}
main().catch(e => { console.error(e); process.exit(1); });
