/* UI Gallery · the server behind "Describe it" (docs/describe/). A Cloudflare Worker: it holds the Claude API key,
   keeps the limits and passes on only what ai/assemble.js accepts. Setup, cost and limits: ai/README.md.

   POST  { ask: "dark pricing cards, three plans, middle one highlighted" }        → build it from the gallery
         { image: "<base64>", type: "image/jpeg" }                                 → the styles closest to a screenshot
   reply { say, fits, mode, pieces: [{ s, i, parts, m } | { s, i, words }], matches: [{ s, i, seen }], leftOut, left }
   error { error: "minute" | "day" | "budget" | "off" | "busy" | "bad" | "size", wait? }

   What people type and the pictures they send are not stored or logged here. */

import Anthropic from "@anthropic-ai/sdk";
import { systemText, readPick, fillText, readFill, PICK, FILL, line } from "./assemble.js";
import { Budget } from "./budget.js";
export { Budget };

const MAX_ASK = 300, MAX_IMAGE = 900000 /* base64 characters: the page sends about 100–300 KB */;
/* US dollars per million tokens: input, 5-minute cache write, cache read, output (platform.claude.com, December 2026) */
const PRICES = {
  "claude-opus-5-6": [4, 5, 0.2, 20], "claude-opus-5-5": [4, 5, 0.2, 20],
  "claude-sonnet-5-6": [2, 2.5, 0.1, 10], "claude-haiku-5-5": [0.1, 0.125, 0.01, 0.5],
};
const DEAREST = [10, 12.5, 1, 50];
const priceOf = (model) => PRICES[model] || DEAREST;
export function costOf(model, u) {
  const [i, w, r, o] = priceOf(model);
  return ((u.input_tokens || 0) * i + (u.cache_creation_input_tokens || 0) * w + (u.cache_read_input_tokens || 0) * r + (u.output_tokens || 0) * o) / 1e6;
}
/* The most a call can cost. Text runs at about three characters a token, counted here at two to be safe; an image is at most 4,784. */
export function mostOf(model, chars, image, maxTokens) {
  const [, w, , o] = priceOf(model);
  return ((chars / 2 + (image ? 4784 : 0) + 1500) * w + maxTokens * o) / 1e6;
}

class Stop extends Error { constructor(code, status, more) { super(code); this.code = code; this.status = status; this.more = more; } }

const origins = (env) => String(env.ORIGINS || "").split(",").map((s) => s.trim()).filter(Boolean);
function reply(body, status, origin, extra) {
  return new Response(JSON.stringify(body), { status, headers: { "Content-Type": "application/json", "Cache-Control": "no-store", "X-Content-Type-Options": "nosniff", "Access-Control-Allow-Origin": origin, Vary: "Origin", ...extra } });
}

/* the gallery's own files say what exists, so the server never needs a new deploy when a style is added */
const kept = new Map();
async function gallery(env, path, load) {
  const hit = kept.get(path);
  if (hit && hit.until > Date.now()) return hit.value;
  const r = await load(new URL("describe/" + path, env.GALLERY).href);
  if (!r.ok) throw new Stop("busy", 502);
  const value = await r.json();
  kept.set(path, { value, until: Date.now() + 300000 });
  return value;
}

/* load and ask are given in tests; in production they are fetch and the Claude API */
export function handler({ load = (u) => fetch(u), ask = callClaude } = {}) {
  return async function (request, env) {
    const origin = request.headers.get("Origin") || "";
    if (!origins(env).includes(origin)) return new Response("Not allowed", { status: 403 });
    if (request.method === "OPTIONS") return new Response(null, { status: 204, headers: { "Access-Control-Allow-Origin": origin, "Access-Control-Allow-Methods": "POST", "Access-Control-Allow-Headers": "Content-Type", "Access-Control-Max-Age": "86400", Vary: "Origin" } });
    if (request.method !== "POST") return reply({ error: "bad" }, 405, origin);
    try { return reply(await answer(request, env, load, ask), 200, origin); }
    catch (e) {
      if (e instanceof Stop) return reply({ error: e.code, ...e.more }, e.status, origin);
      console.error("describe:", e && e.name, e && e.status);  /* never the request itself */
      return reply({ error: "busy" }, 502, origin);
    }
  };
}

async function answer(request, env, load, ask) {
  if (env.AI !== "on" || !env.ANTHROPIC_API_KEY) throw new Stop("off", 503);
  if (+(request.headers.get("Content-Length") || 0) > MAX_IMAGE + 2000) throw new Stop("size", 413);
  const text = await request.text();
  if (text.length > MAX_IMAGE + 2000) throw new Stop("size", 413);
  let body; try { body = JSON.parse(text); } catch { throw new Stop("bad", 400); }
  if (!body || typeof body !== "object") throw new Stop("bad", 400);
  const want = typeof body.ask === "string" ? line(body.ask, MAX_ASK) : "", image = typeof body.image === "string" ? body.image : "";
  if (image ? !/^image\/(jpeg|png|webp)$/.test(body.type) || !/^[A-Za-z0-9+/]+={0,2}$/.test(image) : want.length < 3) throw new Stop("bad", 400);

  const box = env.BUDGET.get(env.BUDGET.idFromName("all"));
  const tell = async (m) => (await box.fetch("https://budget/", { method: "POST", body: JSON.stringify(m) })).json();
  const inn = await tell({ who: request.headers.get("CF-Connecting-IP") || "unknown" });
  if (!inn.ok) throw new Stop(inn.why, 429, inn.wait ? { wait: inn.wait } : {});

  const model = env.MODEL || "claude-opus-5-6";
  async function paid(call) {
    const chars = JSON.stringify(call.system || "").length + call.text.length + JSON.stringify(call.schema).length;
    const held = mostOf(model, chars, !!call.image, call.max), took = await tell({ reserve: true, usd: held });
    if (!took.ok) throw new Stop("budget", 429);
    let r;
    try { r = await ask({ ...call, model }, env); }
    catch (e) {
      if (e instanceof Anthropic.APIError && e.status) { await tell({ settle: true, held, usd: 0 }); throw new Stop(e.status === 429 || e.status >= 500 ? "busy" : "off", 503); }
      throw e;  /* no answer came back: it may have been billed, so it stays counted */
    }
    await tell({ settle: true, held, usd: costOf(model, r.usage) });
    if (r.stop !== "end_turn") throw new Stop("busy", 502);
    try { return JSON.parse(r.text); } catch { throw new Stop("busy", 502); }
  }

  const catalog = await gallery(env, "catalog.json", load);
  const pick = readPick(await paid({
    system: systemText(catalog), schema: PICK, max: 2500, image: image ? { type: body.type, data: image } : null,
    text: image ? "SCREENSHOT: match the picture above." : `DESCRIBE:\n<request>${want.replace(/[<>]/g, " ")}</request>`,
  }), catalog);
  const out = { say: pick.say, fits: pick.fits, mode: pick.mode, pieces: [], matches: pick.matches, leftOut: "", left: inn.left };
  if (image || !pick.pieces.length) return out;

  const data = await Promise.all(pick.pieces.map((p) => gallery(env, `data/${p.s}.json`, load)));
  let filled;
  try { filled = readFill(await paid({ schema: FILL, max: 6000, text: fillText(want.replace(/[<>]/g, " "), pick.pieces, data) }), pick.pieces, data); }
  catch (e) { if (!(e instanceof Stop)) throw e; filled = { ...readFill({}, pick.pieces, data), leftOut: "The words and options are the style's own: they couldn't be changed this time." }; }
  return { ...out, pieces: filled.pieces, leftOut: filled.leftOut };
}

async function callClaude({ system, schema, max, image, text, model }, env) {
  const client = new Anthropic({ apiKey: env.ANTHROPIC_API_KEY, maxRetries: 0, timeout: 40000 });
  const r = await client.messages.create({
    model, max_tokens: max,
    output_config: { effort: "low", format: { type: "json_schema", schema } },
    ...(system ? { system: [{ type: "text", text: system, cache_control: { type: "ephemeral" } }] } : {}),
    messages: [{ role: "user", content: [...(image ? [{ type: "image", source: { type: "base64", media_type: image.type, data: image.data } }] : []), { type: "text", text }] }],
  });
  return { stop: r.stop_reason, usage: r.usage, text: r.content.filter((b) => b.type === "text").map((b) => b.text).join("") };
}

export default { fetch: handler() };
