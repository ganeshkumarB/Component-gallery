// Confirm the sweep's contrast flags from pixels. Computed colours can't see gradients, images, blur or overlays, so
// each flagged text is made transparent, its box screenshotted, and the median pixel taken as the real background.
// The ratio is then text colour (with every ancestor's opacity) over that background.
//
//   node tools/sweep/pixel.mjs [tools/sweep/out/gallery.json]    confirm flags in looks; prints the confirmed list
//   node tools/sweep/pixel.mjs out/host.json --compare           exit 1 if more confirmed failures than the baseline
//   node tools/sweep/pixel.mjs out/host.json --write-baseline
//
// Frame flags are measured from a sample of each group (place + computed ratio). Phone-width and forced-colours runs
// are skipped (the same looks are measured at 1440; forced colours repaint every colour).
import { readFileSync, writeFileSync, existsSync } from "node:fs";
import { join, basename } from "node:path";
import { args, browser, serve, sleep, ROOT, RUNSETS, urlOf, compareTotals, reportComparison } from "./lib.mjs";

const A = args();
const IN = A._[0] || join(ROOT, "tools/sweep/out/gallery.json");
const MODE = basename(IN, ".json");  // gallery, gallery-tabs, host: one baseline entry each
const BASELINE = process.env.UG_BASELINE || join(ROOT, "tools/sweep/baseline.json");  // another file for tests
const results = JSON.parse(readFileSync(IN, "utf8"));

// Looks: every flagged look on a page is re-measured. Frame (shell) flags: grouped by place, text kind and computed
// ratio, and up to two of each group are measured; a group is confirmed when one of them fails.
const jobs = {}; const shellJobs = {};
for (const v of results) {
  const run = RUNSETS[v.run]; if (!run || run.w < 500 || run.forced) continue;
  for (const x of v.contrast || []) {
    if (x.at.startsWith("look:")) (jobs[v.run + "|" + v.page] ||= new Set()).add(x.at.slice(5).split(" @")[0]);
    else { const g = (shellJobs[v.run + "|" + v.page] ||= {}); const k = x.at + "|" + x.ratio; (g[k] ||= { at: x.at, ratio: x.ratio, need: x.need, texts: [], count: 0 }); g[k].count++; if (g[k].texts.length < 2) g[k].texts.push(x.text); }
  }
}
for (const key of Object.keys(shellJobs)) jobs[key] ||= new Set();

const PREP = ids => String.raw`(() => { const ids = ${JSON.stringify(ids)}; const out = []; let k = 0;
  const vis = el => { const r = el.getBoundingClientRect(); const s = getComputedStyle(el); return r.width >= 1 && r.height >= 1 && s.visibility !== "hidden" && s.display !== "none" && +s.opacity > 0.05; };
  // the States table's own cell (a look can hold a table of its own, like a calendar grid, inside that cell)
  const matrixCell = el => { const m = el.closest(".matrix"); if (!m) return null;
    for (let td = el.closest("td"); td; td = td.parentElement && td.parentElement.closest("td")) if (td.closest("table").parentElement === m) return td; return null; };
  // visually hidden text (an sr-only span, a skip link before focus): a 1px box, or clipped away, up to the look's card
  const srOnly = el => { for (let p = el; p && p.nodeType === 1 && !p.matches("[data-id],[data-look]") || p === matrixCell(el); p = p.parentElement) {
      const r = p.getBoundingClientRect(), s = getComputedStyle(p);
      if (r.width <= 1 || r.height <= 1 || /inset\(50%\)/.test(s.clipPath) || s.clip === "rect(0px, 0px, 0px, 0px)") return true; } return false; };
  const inactiveCell = el => { const td = matrixCell(el); const th = td && td.closest("table").tHead?.rows[0]?.cells[td.cellIndex];
    return !!th && /^(disabled|unavailable)$/i.test(th.textContent.trim()); };
  const cardsOf = id => [...document.querySelectorAll('[data-id="' + CSS.escape(id) + '"],[data-look="' + CSS.escape(id) + '"]'),
    ...[...document.querySelectorAll(".matrix > table > tbody > tr")].filter(tr => tr.cells[0] && tr.cells[0].textContent.replace(/\s+/g, " ").trim() === id).flatMap(tr => [...tr.cells].slice(1))];
  for (const id of ids) for (const card of cardsOf(id)) {
    const tw = document.createTreeWalker(card, NodeFilter.SHOW_TEXT, { acceptNode: n => n.textContent.trim() ? 1 : 2 }); const seen = new Set();
    for (let n = tw.nextNode(); n; n = tw.nextNode()) { const el = n.parentElement;
      if (!el || seen.has(el) || el.closest("pre,code,svg,.card__head,.card__foot,[hidden],[aria-hidden=true],[inert],:disabled,[aria-disabled=true],label:has(:disabled),details:not([open]) > :not(summary)") || !vis(el) || srOnly(el) || inactiveCell(el)) continue;
      seen.add(el); el.setAttribute("data-px", k);
      const s = getComputedStyle(el); let op = 1; for (let p = el; p && p.nodeType === 1; p = p.parentElement) op *= +getComputedStyle(p).opacity;
      out.push({ k: k++, id, text: n.textContent.trim().slice(0, 30), color: s.color, op, px: parseFloat(s.fontSize), wt: +s.fontWeight || 400 }); } }
  return out; })()`;

const PREP_SHELL = groups => String.raw`(() => { const G = ${JSON.stringify(groups)}; const out = []; let k = 100000;
  const vis = el => { const r = el.getBoundingClientRect(); const s = getComputedStyle(el); return r.width >= 1 && r.height >= 1 && s.visibility !== "hidden" && s.display !== "none"; };
  const place = el => { const s = el.closest("header,nav,aside,footer,dialog,section[id],main"); return "shell:" + (s ? (s.tagName.toLowerCase() + (s.id ? "#" + s.id : s.className ? "." + String(s.className).split(" ")[0] : "")) : "body"); };
  G.forEach((g, gi) => { const want = new Set(g.texts); const tw = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, { acceptNode: n => want.has(n.textContent.trim()) ? 1 : 2 });
    let found = 0;
    for (let n = tw.nextNode(); n && found < 2; n = tw.nextNode()) { const el = n.parentElement;
      if (!el || el.closest("[data-id],[data-look],.matrix,pre,code,svg,[hidden],[aria-hidden=true]") || !vis(el) || place(el) !== g.at) continue;
      el.setAttribute("data-px", k); const s = getComputedStyle(el); let op = 1; for (let p = el; p && p.nodeType === 1; p = p.parentElement) op *= +getComputedStyle(p).opacity;
      out.push({ k: k++, group: gi, text: n.textContent.trim().slice(0, 30), color: s.color, op, px: parseFloat(s.fontSize), wt: +s.fontWeight || 400 }); found++; } });
  return out; })()`;

const MEASURE = (k, png, color, op) => String.raw`(async () => {
  const img = new Image(); img.src = "data:image/png;base64,${png}"; await img.decode();
  const c = document.createElement("canvas"); c.width = img.width; c.height = img.height; const x = c.getContext("2d", { willReadFrequently: true }); x.drawImage(img, 0, 0);
  const d = x.getImageData(0, 0, c.width, c.height).data; const L = [];
  for (let i = 0; i < d.length; i += 4) L.push([d[i], d[i + 1], d[i + 2]]);
  const Y = p => .2126 * p[0] + .7152 * p[1] + .0722 * p[2]; L.sort((a, b) => Y(a) - Y(b)); const bg = L[Math.floor(L.length / 2)];
  const cv = document.createElement("canvas"); cv.width = cv.height = 1; const cx = cv.getContext("2d", { willReadFrequently: true });
  cx.fillStyle = "rgba(0,0,0,0)"; cx.fillStyle = ${JSON.stringify(color)}; cx.fillRect(0, 0, 1, 1); const f = cx.getImageData(0, 0, 1, 1).data;
  const a = f[3] / 255 * ${op}; const fg = [0, 1, 2].map(i => f[i] * a + bg[i] * (1 - a));
  const lum = p => { const g = v => { v /= 255; return v <= .03928 ? v / 12.92 : Math.pow((v + .055) / 1.055, 2.4); }; return .2126 * g(p[0]) + .7152 * g(p[1]) + .0722 * g(p[2]); };
  const A = lum(fg), B = lum(bg); return { ratio: +((Math.max(A, B) + .05) / (Math.min(A, B) + .05)).toFixed(2), bg: "rgb(" + bg + ")" };
})()`;

async function main() {
  const srv = await serve(); const b = await browser(); const confirmed = [], shell = [], occluded = [];
  try {
    for (const [key, set] of Object.entries(jobs)) {
      const [runKey, page] = key.split("|"); const run = RUNSETS[runKey];
      const pg = await b.page({ ...run, reduce: true });
      await pg.goto(urlOf(srv.base, run, page), 2000);
      const groups = Object.values(shellJobs[key] || {});
      const items = [...(await pg.evaluate(PREP([...set])) || []), ...(groups.length ? await pg.evaluate(PREP_SHELL(groups)) || [] : [])];
      let n = 0;
      for (const it of items) {
        // something drawn on top (an open popup from the look above, a sticky bar) would be measured instead: skip it
        const box = await pg.evaluate(`(() => { const e = document.querySelector('[data-px="${it.k}"]'); e.scrollIntoView({ block: "center", inline: "center" }); const r = e.getBoundingClientRect();
          const hit = document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2);
          // the look a node belongs to (a States table cell is one look in one state); its own overlays don't count
          const m = n => n && n.closest(".matrix"), cell = n => { for (let td = n.closest("td"); td; td = td.parentElement && td.parentElement.closest("td")) if (td.closest("table").parentElement === m(n)) return td; return null; };
          const card = n => n && ((m(n) && cell(n)) || n.closest("[data-id],[data-look]"));
          if (hit && hit !== e && !e.contains(hit) && !hit.contains(e) && card(hit) !== card(e)) return { covered: (hit.getAttribute("class") || hit.tagName).split(" ")[0] };
          for (const p of ["color", "-webkit-text-fill-color"]) e.style.setProperty(p, "transparent", "important"); e.style.setProperty("text-shadow", "none", "important");
          return [r.x + scrollX, r.y + scrollY, r.width, r.height]; })()`);
        if (!Array.isArray(box)) { occluded.push({ run: runKey, page, look: it.id ?? "frame", text: it.text, by: box.covered }); continue; }
        await sleep(60);
        const png = await pg.shot({ x: box[0], y: box[1], width: Math.max(1, box[2]), height: Math.max(1, box[3]) });
        await pg.evaluate(`(() => { const e = document.querySelector('[data-px="${it.k}"]'); for (const p of ["color", "-webkit-text-fill-color", "text-shadow"]) e.style.removeProperty(p); })()`);
        const m = await pg.evaluate(MEASURE(it.k, png, it.color, it.op), true);
        const need = (it.px >= 24 || (it.px >= 18.66 && it.wt >= 700)) ? 3 : 4.5;
        if (m.ratio < need - 0.005) {
          if (it.group !== undefined) { const g = groups[it.group]; if (!g.confirmed) { g.confirmed = { ratio: m.ratio, bg: m.bg, text: it.text }; shell.push({ run: runKey, page, at: g.at, count: g.count, ...g.confirmed, need, color: it.color }); } }
          else { confirmed.push({ run: runKey, page, look: it.id, text: it.text, ratio: m.ratio, need, bg: m.bg, color: it.color }); n++; }
        }
      }
      process.stdout.write(`${key}: ${items.length} texts measured, ${n} confirmed\n`);
      await pg.close();
    }
  } finally { await b.close(); srv.close(); }
  const looks = new Set(confirmed.map(c => c.run + " " + c.page + "/" + c.look));
  console.log("\n== confirmed in looks: " + confirmed.length + " texts in " + looks.size + " look-run(s)");
  for (const c of confirmed) console.log(`  ${c.run} ${c.page}/${c.look}  "${c.text}"  ${c.ratio}:1 (needs ${c.need}) on ${c.bg}`);
  const shellCount = shell.reduce((n, s) => n + s.count, 0);
  console.log("== confirmed in the frame: " + shellCount + " texts in " + shell.length + " group(s)");
  for (const s of shell) console.log(`  ${s.run} ${s.page} ${s.at}  "${s.text}" ×${s.count}  ${s.ratio}:1 (needs ${s.need}) on ${s.bg}`);
  console.log("== not measured, covered by something drawn on top: " + occluded.length + (occluded.length ? " (" + [...new Set(occluded.map(o => o.page + "/" + o.look + " under ." + o.by))].slice(0, 6).join(", ") + ")" : ""));
  writeFileSync(IN.replace(/\.json$/, ".pixel.json"), JSON.stringify({ confirmed, shell, occluded }, null, 1));
  const base = existsSync(BASELINE) ? JSON.parse(readFileSync(BASELINE, "utf8")) : {};
  const now = { confirmedTexts: confirmed.length, confirmedLookRuns: looks.size, frameTexts: shellCount, frameGroups: shell.length };
  if (A["write-baseline"]) { base[MODE + "-pixel"] = now; writeFileSync(BASELINE, JSON.stringify(base, null, 2) + "\n"); console.log("baseline updated"); }
  if (A.compare) reportComparison(compareTotals({ all: now }, base[MODE + "-pixel"] ? { all: base[MODE + "-pixel"] } : null));
}
main().catch(e => { console.error(e); process.exit(1); });
