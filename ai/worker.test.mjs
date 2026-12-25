/* node --test (from ai/). No network and no key: Claude is a stand-in that answers what each test says.
   Run a build first (python3 tools/build.py): the catalogue and the renderers are read from docs/. */
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync, readdirSync } from "node:fs";
import { createRequire } from "node:module";
import { fits, readPick, readFill, systemText, fillText, line, PICK, FILL } from "./assemble.js";
import { Budget } from "./budget.js";
import { handler, costOf, mostOf } from "./worker.js";

const DOCS = new URL("../docs/", import.meta.url), require = createRequire(import.meta.url);
const read = (p) => JSON.parse(readFileSync(new URL(p, DOCS), "utf8"));
const catalog = read("describe/catalog.json"), slugs = readdirSync(new URL("describe/data/", DOCS)).map((f) => f.slice(0, -5));
const DATA = Object.fromEntries(slugs.map((s) => [s, read(`describe/data/${s}.json`)]));
const renderer = (s) => require(new URL(`assets/js/render-${s}.js`, DOCS).pathname)(DATA[s].model);
const ON = (d) => d.parts.filter((p) => p.on).map((p) => p.id);
const E = (path, value) => ({ path, value: JSON.stringify(value) });
const pricing = [{ s: "pricing", i: "classic", look: true }];
const fill = (edits, parts) => readFill({ pieces: [{ parts: parts || ON(DATA.pricing), edits }], left_out: "" }, pricing, [DATA.pricing]);

/* ---------- the field shapes ---------- */
test("every component's own values fit the shape worked out for them", () => {
  const all = new Set(); const bad = [];
  for (const s of slugs) for (const [k, v] of Object.entries({ ...DATA[s].also, ...DATA[s].now })) {
    const sh = DATA[s].shape[k]; if (sh.k === "x") continue;
    const open = (x, h) => h.k === "x" ? true : x === null ? !!h.z : h.k === "u" ? open(x, h.a[typeof x === "string" ? 0 : 1]) : h.k === "l" ? Array.isArray(x) && x.every((y) => open(y, h.i)) : h.k === "t" ? x.every((y, i) => open(y, h.i[i])) : h.k === "o" ? Object.keys(x).every((y) => open(x[y], h.p[y])) : x === "" || x === null || fits(x, h, all);
    if (!open(v, sh)) bad.push(`${s}.${k}`);
  }
  assert.deepEqual(bad, []);
});

test("text sent as HTML comes out as text in every look of every component", () => {
  const evil = `"><img src=x onerror=alert(1)>'`, bad = [];
  let looks = 0, fields = 0; const none = new Set(), broke = new Set();
  const poison = (v, sh) => {
    if (v === null || v === undefined) return v;
    if (sh.k === "s") { if (sh.c || sh.has) { assert.equal(fits(evil, sh, none), false); return v; } fields++; return evil; }
    if (sh.k === "u") return poison(v, sh.a[typeof v === "string" ? 0 : 1]);
    if (sh.k === "l") return v.map((x) => poison(x, sh.i));
    if (sh.k === "t") return v.map((x, i) => poison(x, sh.i[i]));
    if (sh.k === "o") return Object.fromEntries(Object.entries(v).map(([k, x]) => [k, poison(x, sh.p[k])]));
    return v;
  };
  for (const s of slugs) {
    const d = DATA[s], R = renderer(s), m = {};
    for (const [k, v] of Object.entries({ ...d.also, ...d.now })) m[k] = poison(v, d.shape[k]);
    for (const l of d.model.looks) { looks++; 
      const all = d.parts.map((p) => p.id), draw = (x) => R.render(l, { ...R.compose(null, null, all, {}), ...x }, "t");
      try { if (/<img src=x/i.test(draw(m))) bad.push(`${s}/${l.id}`); }
      catch { /* a field it can't read stops the drawing (the page then shows the style as designed): every field on its own instead */
        for (const k in m) try { if (/<img src=x/i.test(draw({ [k]: m[k] }))) bad.push(`${s}/${l.id} ${k}`); } catch { broke.add(`${s} ${k}`); }
      }
    }
  }
  assert.deepEqual(bad, []); assert.deepEqual([...broke].sort(), [], "fields that stop a drawing"); assert.ok(looks > 400 && fields > 500, `${looks} looks, ${fields} fields`);
});

/* ---------- what the AI may change ---------- */
test("three plans, the middle one highlighted, with new names", () => {
  const r = fill([E("rec", "team"), E("plans.0.name", "Starter"), E("plans.1.month", "$19"), E("plans.1.feats", ["10 projects", "Email support"])]);
  assert.equal(r.refused, 0);
  const h = renderer("pricing").render({ id: "classic" }, { ...renderer("pricing").compose(null, null, r.pieces[0].parts, {}), ...r.pieces[0].m }, "t");
  assert.equal((h.match(/price-classic__plan(?=[ "])/g) || []).length, 3); assert.match(h, /plan--rec/); assert.match(h, />Starter</); assert.match(h, /\$19/); assert.match(h, /10 projects/);
  assert.ok(h.indexOf("plan--rec") > h.indexOf(">Starter<") && h.indexOf("plan--rec") < h.indexOf(">Business<"));
});
test("a new item needs every field the others have, and may be pointed at", () => {
  const p = { ...DATA.pricing.now.plans[1], id: "scale", name: "Scale" };
  assert.equal(fill([E("plans", [...DATA.pricing.now.plans.slice(0, 2), p]), E("show", ["free", "team", "scale"]), E("rec", "scale")]).refused, 0);
  assert.equal(fill([E("plans", [{ id: "scale", name: "Scale" }])]).refused, 1);
});
test("a new id is letters, digits and dashes, whatever it is used for", () => {
  const p = { ...DATA.pricing.now.plans[1], id: '"><img src=x>' }, list = [...DATA.pricing.now.plans.slice(0, 2), p];
  assert.equal(fill([E("plans", list), E("rec", p.id)]).refused, 2); assert.equal(fill([E("plans.0.id", "a b")]).refused, 1);
});
test("anything that isn't a field of the style is refused", () => {
  for (const e of [E("css", "body{}"), E("html", "<b>x</b>"), E("__proto__.x", "1"), E("constructor", "x"), E("plans.__proto__.name", "x"), E("plans.9.name", "x"), E("plans.0.nope", "x"), E("plans.0.name", 3), E("plans.0.name", "x".repeat(400)),
    E("billing_on", "yes"), E("rec", "nobody"), E("dir", "rtl"), E("cycle", "week"), E("plans", Array(40).fill(DATA.pricing.now.plans[0])), { path: "plans", value: "[{" }, { path: "plans.0.name", value: "{bad" }])
    assert.equal(fill([e]).refused, 1, JSON.stringify(e).slice(0, 80));
  assert.equal({}.x, undefined);
  assert.deepEqual(fill([E("legend", "Billing\u202E period")]).pieces[0].m, {});
});
test("links stay the style's own", () => {
  const p = [{ s: "stat", i: "outline", look: true }], items = [{ label: "Revenue", value: "$10", trend: "up", better: "up", period: "vs May", foot: "Now" }];
  assert.equal(readFill({ pieces: [{ parts: [], edits: [E("href", "https://evil.example")] }] }, p, [DATA.stat]).refused, 1);
  assert.equal(readFill({ pieces: [{ parts: [], edits: [E("row_items", [{ ...items[0], href: "javascript:alert(1)" }])] }] }, p, [DATA.stat]).refused, 1);
  const ok = readFill({ pieces: [{ parts: [], edits: [E("row_items", items)] }] }, p, [DATA.stat]);
  assert.equal(ok.refused, 0); assert.match(ok.pieces[0].m.row_items[0].href, /^#/);
});
test("a fixed design changes its words only", () => {
  const s = catalog.find((c) => c.s === "button"), i = s.l.find((l) => !l.o && DATA.button.words[l.i].length).i, was = DATA.button.words[i][0];
  const r = readFill({ pieces: [{ parts: ["x"], edits: [E("words.0", "Send"), E("words.99", "x"), E("label", "x")] }] }, [{ s: "button", i, look: false }], [DATA.button]);
  assert.deepEqual(r.pieces, [{ s: "button", i, words: { [was]: "Send" } }]); assert.equal(r.refused, 2);
});
test("styles that don't exist never reach the page", () => {
  const r = readPick({ fits: true, say: "Here\n<b>you</b> go", mode: "neon", pieces: ["pricing/gold", "../x", "pricing/classic"], matches: [{ style: "pricing/classic", seen: "" }, { style: "nope/x", seen: "" }, { style: "table/hairline", seen: "the list" }] }, catalog);
  assert.deepEqual(r.pieces, pricing); assert.deepEqual(r.matches, [{ s: "table", i: "hairline", seen: "the list" }]); assert.equal(r.mode, "");
  assert.equal(readPick({ fits: true, pieces: ["pricing/gold"], matches: [] }, catalog).fits, false);
});

/* ---------- the limits ---------- */
function store() { const m = new Map(); return { get: async (k) => structuredClone(m.get(k)), put: async (k, v) => void m.set(k, structuredClone(v)), m }; }
function budget(env) { const s = store(), b = new Budget({ storage: s }, env); b.s = s; return b; }
test("one address: a few a minute, a set number a day, and it starts again tomorrow", async () => {
  const b = budget({ PER_MINUTE: "2", PER_DAY: "3" }); let t = Date.UTC(2026, 11, 25, 10); b.now = () => t;
  assert.equal((await b.handle({ who: "a" })).ok, true); assert.equal((await b.handle({ who: "a" })).left, 1);
  const no = await b.handle({ who: "a" }); assert.equal(no.why, "minute"); assert.ok(no.wait > 0 && no.wait <= 60);
  assert.equal((await b.handle({ who: "b" })).ok, true);
  t += 61000; assert.equal((await b.handle({ who: "a" })).ok, true); t += 61000; assert.equal((await b.handle({ who: "a" })).why, "day");
  assert.ok(!JSON.stringify([...b.s.m]).includes('"a"'), "the address itself is not kept");
  t += 86400000; assert.equal((await b.handle({ who: "a" })).ok, true);
});
test("requests that arrive together can't spend past the day or the month", async () => {
  const b = budget({ DAY_USD: "1", MONTH_USD: "1.5" }); let t = Date.UTC(2026, 11, 25); b.now = () => t;
  const r = await Promise.all(Array.from({ length: 50 }, () => b.handle({ reserve: true, usd: .3 })));
  assert.equal(r.filter((x) => x.ok).length, 3);
  await b.handle({ settle: true, held: .3, usd: .05 }); assert.equal((await b.handle({ reserve: true, usd: .3 })).ok, true);
  t += 86400000; assert.equal((await Promise.all([1, 2, 3].map(() => b.handle({ reserve: true, usd: .3 })))).filter((x) => x.ok).length, 1, "the month holds");
  t = Date.UTC(2027, 0, 1); assert.equal((await b.handle({ reserve: true, usd: .3 })).ok, true);
});
test("what is held is never less than what a call can cost", () => {
  const sys = systemText(catalog);
  for (const m of ["claude-opus-5-6", "claude-haiku-5-5", "unknown"]) assert.ok(mostOf(m, sys.length, true, 2500) >= costOf(m, { cache_creation_input_tokens: sys.length / 2.6, input_tokens: 4784 + 400, output_tokens: 2500 }));
});

/* ---------- the server ---------- */
const PICKED = { fits: true, say: "Pricing cards with the middle plan highlighted.", mode: "dark", pieces: ["pricing/classic"], matches: [{ style: "pricing/columns", seen: "" }] };
const FILLED = { pieces: [{ parts: ["billing", "for"], edits: [E("rec", "team")] }], left_out: "" };
function rig(env = {}, answers = [PICKED, FILLED], usage = { input_tokens: 500, output_tokens: 300 }) {
  const b = budget(env), calls = [];
  const h = handler({ load: async (u) => Response.json(read(new URL(u).pathname.slice(1))), ask: async (c) => { calls.push(c); const a = answers[Math.min(calls.length - 1, answers.length - 1)]; if (a instanceof Error) throw a; return { stop: "end_turn", usage, text: typeof a === "string" ? a : JSON.stringify(a), ...(a.stop ? { stop: a.stop } : {}) }; } });
  const full = { AI: "on", ANTHROPIC_API_KEY: "test", ORIGINS: "https://gallery.ganeshuxcraft.in", GALLERY: "https://gallery.ganeshuxcraft.in/", BUDGET: { idFromName: (n) => n, get: () => ({ fetch: (u, i) => b.fetch(new Request(u, i)) }) }, ...env };
  return { b, calls, send: (body, o = {}) => h(new Request("https://ai.example/", { method: o.method || "POST", headers: { Origin: o.origin ?? "https://gallery.ganeshuxcraft.in", "CF-Connecting-IP": o.ip || "203.0.113.5" }, ...(o.method ? {} : { body: typeof body === "string" ? body : JSON.stringify(body) }) }), full) };
}
test("a description comes back as a style, its parts and its fields", async () => {
  const r = rig(), res = await r.send({ ask: "dark pricing cards" }), d = await res.json();
  assert.equal(res.status, 200); assert.equal(res.headers.get("Access-Control-Allow-Origin"), "https://gallery.ganeshuxcraft.in");
  assert.deepEqual(d.pieces, [{ s: "pricing", i: "classic", parts: ["billing", "for"], m: { rec: "team" } }]); assert.equal(d.mode, "dark"); assert.equal(d.left, 14);
  assert.equal(r.calls.length, 2); assert.equal(r.calls[0].model, "claude-opus-5-6");
  assert.ok(!JSON.stringify(d).includes("<"));
});
test("a screenshot is one call and only matches", async () => {
  const r = rig({}, [{ fits: true, say: "A pricing page.", mode: "light", pieces: ["pricing/classic"], matches: [{ style: "pricing/classic", seen: "the plans" }] }]);
  const d = await (await r.send({ image: "iVBORw0KGgo=", type: "image/png" })).json(); assert.equal(r.calls.length, 1); assert.equal(r.calls[0].image.type, "image/png"); assert.deepEqual(d.pieces, []);
  assert.equal(r.calls[0].system, systemText(catalog), "both tasks share one cached prompt");
});
test("other sites, other methods and broken or oversized requests never reach Claude", async () => {
  const r = rig();
  assert.equal((await r.send({ ask: "table" }, { origin: "https://evil.example" })).status, 403); assert.equal((await r.send({ ask: "table" }, { origin: "" })).status, 403);
  assert.equal((await r.send(null, { method: "GET" })).status, 405); assert.equal((await r.send(null, { method: "OPTIONS" })).status, 204);
  for (const b of ["{", "null", { ask: "" }, { ask: 5 }, { image: "x y", type: "image/png" }, { image: "AAAA", type: "image/svg+xml" }]) assert.equal((await r.send(b)).status, 400, JSON.stringify(b));
  assert.equal((await r.send({ image: "A".repeat(950000), type: "image/png" })).status, 413); assert.equal(r.calls.length, 0);
});
test("the limits, the switch and a spent budget stop a request before Claude is called", async () => {
  let r = rig({ PER_MINUTE: "1" }); await r.send({ ask: "table" }); let res = await r.send({ ask: "table" }); assert.equal(res.status, 429); assert.equal((await res.json()).error, "minute"); assert.equal(r.calls.length, 2);
  r = rig({ DAY_USD: "0.01" }); assert.equal((await (await r.send({ ask: "table" })).json()).error, "budget"); assert.equal(r.calls.length, 0);
  r = rig({ AI: "off" }); assert.equal((await (await r.send({ ask: "table" })).json()).error, "off"); r = rig({ ANTHROPIC_API_KEY: "" }); assert.equal((await r.send({ ask: "table" })).status, 503);
});
test("only what was used is counted, and a call that never answered stays counted in full", async () => {
  let r = rig(); await r.send({ ask: "pricing" }); const spent = (await r.b.today()).d.usd; assert.ok(Math.abs(spent - 2 * costOf("claude-opus-5-6", { input_tokens: 500, output_tokens: 300 })) < 1e-9);
  r = rig({}, [new Error("lost")]); const e = console.error; console.error = () => {}; try { assert.equal((await r.send({ ask: "pricing" })).status, 502); } finally { console.error = e; } assert.ok((await r.b.today()).d.usd > .05);
});
test("if the words can't be filled in, the style still comes, as designed", async () => {
  const r = rig({}, [PICKED, "not json"]), d = await (await r.send({ ask: "pricing" })).json(); assert.deepEqual(d.pieces[0].m, {}); assert.match(d.leftOut, /couldn't be changed/);
});
test("an answer that was cut off or declined is an error, not a guess", async () => {
  const r = rig({}, [{ ...PICKED, stop: "refusal" }]); assert.equal((await r.send({ ask: "pricing" })).status, 502);
});
test("prompts name every style and hide the fixed fields", () => {
  const s = systemText(catalog); for (const c of catalog) for (const l of c.l) assert.ok(s.includes(`${c.s}/${l.i}`));
  const f = fillText("x", [{ s: "stat", i: "outline", look: true }], [DATA.stat]); assert.ok(!/#revenue|"href"/.test(f));
  assert.equal(line("a\u0000\n b", 9), "a b"); assert.ok(PICK.additionalProperties === false && FILL.additionalProperties === false);
});

/* ---------- what really goes to the Claude API, through its own SDK, with the network replaced ---------- */
test("the call to Claude: model, cached list of styles, answer format, picture, and the key only in its header", async () => {
  const sent = [], real = globalThis.fetch;
  globalThis.fetch = async (u, i) => {
    sent.push({ url: String(u), key: new Headers(i.headers).get("authorization"), body: JSON.parse(i.body) });
    return Response.json({ id: "m", type: "message", role: "assistant", model: "claude-opus-5-6", stop_reason: "end_turn", content: [{ type: "thinking", thinking: "", signature: "s" }, { type: "text", text: JSON.stringify(sent.length === 2 ? FILLED : PICKED) }], usage: { input_tokens: 900, output_tokens: 200, cache_read_input_tokens: 18000, cache_creation_input_tokens: 0 } });
  };
  try {
    const b = budget({}), h = handler({ load: async (u) => Response.json(read(new URL(u).pathname.slice(1))) });
    const env = { AI: "on", ANTHROPIC_API_KEY: "not-a-real-key", ORIGINS: "https://g.example", GALLERY: "https://g.example/", BUDGET: { idFromName: (n) => n, get: () => ({ fetch: (u, i) => b.fetch(new Request(u, i)) }) } };
    const go = (x) => h(new Request("https://ai.example/", { method: "POST", headers: { Origin: "https://g.example" }, body: JSON.stringify(x) }), env);
    const r = await go({ ask: "pricing" }), d = await r.json(); assert.equal(r.status, 200); assert.equal(d.pieces[0].m.rec, "team");
    await go({ image: "iVBORw0KGgo=", type: "image/png" });
    assert.equal(sent.length, 3); const [one, two, three] = sent;
    assert.match(one.url, /^https:\/\/api\.anthropic\.com\/v1\/messages/); assert.equal(one.key, "Bearer not-a-real-key"); assert.ok(!JSON.stringify([one.body, d]).includes("not-a-real-key"));
    assert.equal(one.body.model, "claude-opus-5-6"); assert.deepEqual(one.body.output_config, { effort: "low", format: { type: "json_schema", schema: PICK } }); assert.equal(one.body.system[0].cache_control.type, "ephemeral");
    assert.ok(!("thinking" in one.body) && !("temperature" in one.body)); assert.deepEqual(two.body.output_config.format.schema, FILL);
    assert.equal(three.body.messages[0].content[0].source.media_type, "image/png"); assert.deepEqual(three.body.system, one.body.system);
    const spent = (await b.today()).d.usd; assert.ok(Math.abs(spent - 3 * (900 * 4 + 200 * 20 + 18000 * .2) / 1e6) < 1e-9, String(spent));
  } finally { globalThis.fetch = real; }
});
