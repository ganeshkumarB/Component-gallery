/* The server on this computer, with a stand-in for Claude, to try the page without a key or any cost:
     node ai/dev.mjs            then open  http://localhost:8813/describe/?ai=local
   The stand-in knows a few requests by heart. It shows that the page, the checks and the limits work,
   not how well Claude chooses. Add  --off, --busy, --broke or --slow  to see how the page takes each. */
import { createServer } from "node:http";
import { readFileSync } from "node:fs";
import { handler } from "./worker.js";
import { Budget } from "./budget.js";

const has = (x) => process.argv.includes("--" + x), PORT = 8830, DOCS = new URL("../docs/", import.meta.url), m = new Map();
const env = { AI: has("off") ? "off" : "on", ANTHROPIC_API_KEY: "stand-in", PER_MINUTE: has("broke") ? "2" : "60", PER_DAY: "500", ORIGINS: "http://localhost:8813,http://localhost:8790", GALLERY: "http://localhost:8813/" };
const box = new Budget({ storage: { get: async (k) => structuredClone(m.get(k)), put: async (k, v) => void m.set(k, structuredClone(v)) } }, env);
env.BUDGET = { idFromName: (n) => n, get: () => ({ fetch: (u, i) => box.fetch(new Request(u, i)) }) };
const E = (path, value) => ({ path, value: JSON.stringify(value) }), M = (...s) => s.map((x) => ({ style: x, seen: "" }));
const KNOWN = [
  [/pric|plan/i, { say: "Three pricing cards with the middle plan highlighted.", pieces: ["pricing/classic"], matches: M("pricing/columns", "pricing/brutalist", "pricing/rows") }, { pieces: [{ parts: ["billing", "for"], edits: [E("rec", "team"), E("plans.0.name", "Starter"), E("plans.1.month", "$19"), E("plans.1.name", "<b>Pro</b>")] }], left_out: "" }],
  [/stat|revenue/i, { say: "A row of figures for revenue and orders.", pieces: ["stat/outline"], matches: M("meter/stat", "table/hairline") }, { pieces: [{ parts: ["delta", "foot"], edits: [E("label", "Monthly revenue"), E("value", "$82,400")] }], left_out: "A live connection to your numbers isn't part of the style." }],
  [/spaceship|hologram/i, { fits: false, say: "Nothing in the gallery does that. These come closest.", pieces: [], matches: M("loader/ring", "video/docked") }, null],
];
const PICTURE = { say: "A dashboard with figures above a table.", mode: "light", pieces: [], matches: [{ style: "stat/outline", seen: "the figures on top" }, { style: "table/hairline", seen: "the list of invoices" }, { style: "sidenav/quiet", seen: "the menu on the left" }] };
const asked = (t) => (/<request>([^]*?)<\/request>/.exec(t) || ["", ""])[1];
async function ask(c) {
  await new Promise((r) => setTimeout(r, has("slow") ? 20000 : 700));
  if (has("busy")) throw new Error("stand-in: no answer");
  let a;
  if (!c.system) a = (KNOWN.find((k) => k[0].test(asked(c.text))) || KNOWN[2])[2];
  else { const hit = c.image ? [0, PICTURE] : KNOWN.find((k) => k[0].test(asked(c.text))) || KNOWN[2]; a = { fits: true, mode: /dark/i.test(c.text) ? "dark" : "any", ...hit[1] }; }
  return { stop: "end_turn", usage: { input_tokens: 500, output_tokens: 300 }, text: JSON.stringify(a) };
}
const run = handler({ ask, load: async (u) => new Response(readFileSync(new URL(new URL(u).pathname.slice(1), DOCS))) });
createServer(async (q, s) => {
  const parts = []; for await (const p of q) parts.push(p);
  const r = await run(new Request("http://localhost:" + PORT, { method: q.method, headers: { Origin: q.headers.origin || "", "Content-Type": "application/json" }, ...(parts.length ? { body: Buffer.concat(parts) } : {}) }), env);
  s.writeHead(r.status, Object.fromEntries(r.headers)); s.end(await r.text());
}).listen(PORT, "127.0.0.1", () => console.log("stand-in server on http://localhost:" + PORT));
