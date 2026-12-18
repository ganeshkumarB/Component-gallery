// Every declaration in every shipped look, checked with the browser's own CSS.supports(property, value).
// A declaration the browser rejects is dropped whole, silently: `font: 500 14px/1 inherit` loses the size and weight
// along with the keyword (audit §4.6).
//
//   node tools/sweep/css.mjs                 list invalid declarations by look; exit 0 (a report)
//   node tools/sweep/css.mjs --compare       exit 1 if more looks have invalid CSS than tools/sweep/baseline.json says
//   node tools/sweep/css.mjs --write-baseline
//
// Skipped: custom properties (anything is valid), vendor prefixes of other engines (-moz-, -ms-), and descriptors
// inside @font-face, @property, @page and @counter-style.
import { readFileSync, writeFileSync, existsSync } from "node:fs";
import { join } from "node:path";
import { args, browser, serve, ROOT, DOCS, COMPONENTS, compareTotals, reportComparison } from "./lib.mjs";

const A = args();
const BASELINE = process.env.UG_BASELINE || join(ROOT, "tools/sweep/baseline.json");  // another file for tests

function declarations(css) {
  const out = []; const stack = []; let buf = "";
  css = css.replace(/\/\*[\s\S]*?\*\//g, "");
  for (let i = 0; i < css.length; i++) {
    const ch = css[i];
    if (ch === "(") { const j = matchParen(css, i); buf += css.slice(i, j + 1); i = j; continue; }
    if (ch === "{") { stack.push(buf.trim()); buf = ""; }
    else if (ch === ";" || ch === "}") {
      const d = buf.trim(); buf = "";
      if (d && stack.length && d.includes(":") && !stack.some(s => /^@(font-face|property|page|counter-style)/.test(s))) {
        const k = d.slice(0, d.indexOf(":")).trim().toLowerCase(), v = d.slice(d.indexOf(":") + 1).trim().replace(/\s*!important$/, "");
        if (!k.startsWith("--") && !/^-(moz|ms|o)-/.test(k) && !/^@/.test(stack[stack.length - 1])) out.push({ sel: stack[stack.length - 1].slice(0, 70), k, v });
      }
      if (ch === "}") stack.pop();
    } else buf += ch;
  }
  return out;
}
function matchParen(s, i) { let d = 0; for (let j = i; j < s.length; j++) { if (s[j] === "(") d++; else if (s[j] === ")" && --d === 0) return j; } return s.length - 1; }

async function main() {
  const jobs = [];
  for (const slug of COMPONENTS()) {
    const st = JSON.parse(readFileSync(join(DOCS, slug, "styles.json"), "utf8")).styles;
    for (const [id, s] of Object.entries(st)) for (const d of declarations(s.css || "")) jobs.push({ look: `${slug}/${id}`, ...d });
  }
  const srv = await serve(); const b = await browser();
  let bad;
  try {
    const pg = await b.page();
    await pg.goto(srv.base + "_host/blank.html", 200).catch(() => {});
    // also fine: another engine's prefix of something this browser supports (-webkit-backdrop-filter for Safari),
    // and a standard name not shipped yet next to its prefixed twin in the same rule (line-clamp beside -webkit-line-clamp)
    bad = await pg.evaluate(`(() => { const J = ${JSON.stringify(jobs.map(j => [j.k, j.v, j.sel, j.look]))};
      const has = new Set(J.map(([k, v, sel, look]) => look + "|" + sel + "|" + k));
      return J.map(([k, v, sel, look], i) => {
        if (CSS.supports(k, v)) return -1;
        if (k.startsWith("-webkit-") && CSS.supports(k.slice(8), v)) return -1;
        if (!k.startsWith("-") && has.has(look + "|" + sel + "|-webkit-" + k) && CSS.supports("-webkit-" + k, v)) return -1;
        return i; }).filter(i => i >= 0); })()`);
    await pg.close();
  } finally { await b.close(); srv.close(); }
  const byLook = {};
  for (const i of bad) (byLook[jobs[i].look] ||= []).push(`${jobs[i].sel} { ${jobs[i].k}: ${jobs[i].v} }`);
  for (const [look, ds] of Object.entries(byLook)) { console.log(look); ds.slice(0, 4).forEach(d => console.log("   " + d.slice(0, 140))); if (ds.length > 4) console.log(`   … ${ds.length - 4} more`); }
  const looks = Object.keys(byLook).length;
  const comps = new Set(Object.keys(byLook).map(k => k.split("/")[0])).size;
  console.log(`== ${jobs.length} declarations checked; ${bad.length} invalid in ${looks} look(s) across ${comps} component(s)`);
  const base = existsSync(BASELINE) ? JSON.parse(readFileSync(BASELINE, "utf8")) : {};
  if (A["write-baseline"]) { base.css = { invalidLooks: looks, invalidDeclarations: bad.length }; writeFileSync(BASELINE, JSON.stringify(base, null, 2) + "\n"); console.log("baseline updated"); }
  if (A.compare) reportComparison(compareTotals({ all: { invalidLooks: looks, invalidDeclarations: bad.length } }, base.css ? { all: base.css } : null));
}
main().catch(e => { console.error(e); process.exit(1); });
