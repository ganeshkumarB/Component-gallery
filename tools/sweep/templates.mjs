// The template modules (docs/templates/<module>.html), driven in headless Chrome.
//
//   node tools/sweep/templates.mjs                     every module: its scenes, then its journeys
//   node tools/sweep/templates.mjs --only files,team   some modules
//   node tools/sweep/templates.mjs --scenes | --journeys
//
// Scenes: every step and state of every layout is opened at a wide and a phone width. It must raise no error, leave no
// placeholder, repeat no id, show one title for each pane, fit the width, and mark its own place in the list beside it.
// Journeys: each module is used from start to end with a real pointer and keyboard, through at least one thing going
// wrong, in each layout. After every journey the focus must still be on something.
import { execFileSync } from "node:child_process";
import { join } from "node:path";
import { args, browser, serve, sleep, ROOT } from "./lib.mjs";

const A = args(), ONLY = A.only ? String(A.only).split(",") : null;
const MODULES = JSON.parse(execFileSync("python3", ["-c", "import json, tpl; print(json.dumps([dict(id=m['id'], layouts=[l[0] for l in m['layouts']], scenes=[s[0] for s in m['steps'] + m['states']], home=m.get('home')) for m in tpl.MODULES]))"], { cwd: join(ROOT, "tools"), encoding: "utf8" }))
  .filter(m => !ONLY || ONLY.includes(m.id));
const FILES = MODULES.flatMap(m => m.layouts.map((l, i) => ({ ...m, layout: l, file: m.id + (i ? "-" + l : "") + ".html" })));

// A journey: the scene it starts from, then what is done and what must follow. "click X" finds the button, link, box or
// field with that name (in the open dialog, if there is one; "A || B" takes whichever the layout has); "fill #id text" types; "see X" waits for words on screen.
const J = {
  "sign-in": [["signin", "fill #in-email priya@example.com", "fill #in-pass guess", "click Sign in", "see don't match", "click Forgot password?", "see Forgot your password?", "fill #fo-email priya@example.com", "click Email me a code", "see code"]],
  start: [["workspace", "click Continue", "see !", "fill #ws-name Harbour Crew", "click Continue", "see taken", "fill #ws-url kelp-crew", "click Continue", "see Who works with you?", "click Skip for now", "see Add the first task", "click Back", "see Who works with you?"]],
  records: [["list", "click INV-2058 || Halcyon Health", "see Mark as paid", "back", "see New invoice"], ["list", "click New invoice", "see Cancel", "click Cancel", "see New invoice"], ["list", "fill [type=search] zzzz", "see Clear"]],
  dashboard: [["today", "click 30 days", "see 597 in 30 days", "click Show as table", "see Show as chart"], ["today", "click Tuesday 17 March, 24 visits", "see Tuesday 17 March"]],
  chat: [["list", "click Theo Grant", "fill #write-msg On my way", "click Send", "see On my way", "gone Sending"]],
  settings: [["view", "fill #s-name ", "click Save", "see !", "fill #s-name Harbour Crew", "click Save", "gone Save changes"]],
  team: [["list", "click Invite people", "click Send invite", "see !", "fill #invite-email kim@example.com", "click Send invite", "see kim@example.com"], ["list", "click Remove Sam Ortiz", "see Remove", "key Escape", "see Sam Ortiz"]],
  approvals: [["list", "see Two spare pumps", "click Approve", "see approved", "click Undo", "see Two spare pumps"]],
  planning: [
    ["view", "click Add visit", "click Save", "see Say who or what", "fill #task-title Cobalt Gym", "select #task-who Aiko Tanaka", "fill #task-time 14:45", "click Save", "see Aiko Tanaka is at Juniper Foods", "click Use a free time", "click Save", "see Cobalt Gym added", "click Undo", "gone Cobalt Gym added"],
    ["empty", "see No visits yet", "click Add visit", "fill #task-title Cobalt Gym", "click Save", "see Cobalt Gym added"],
    ["task", "click Mark as done", "see is done"], ["task", "key Escape", "see Planning"]],
  files: [
    ["list", "click dock-3-photo.jpg", "see Who can open it", "click Share", "fill #share-to nope", "click Send link", "see Enter an email address", "fill #share-to kim@example.com", "click Send link", "see Link sent to kim@example.com", "click Delete", "see deleted", "click Deleted", "see Kept for 30 days", "click Restore dock-3-photo.jpg", "see is back"],
    ["failed", "see The connection dropped", "click Retry", "gone Retry", "see Roof photos.zip"], ["same", "click Keep both", "see dock-3-photo 2.jpg"], ["same", "key Escape", "see dock-3-photo.jpg"], ["full", "click See the biggest files", "gone Storage is full"], ["none", "click Clear search", "see Winter photos.zip"]],
  billing: [
    ["home", "click Change plan", "click Choose Starter", "see Remove 5 people", "click Close", "click Choose Business", "see To pay today", "click Change card", "fill #card-name Priya Nair", "fill #card-number 5555555555554444", "fill #card-exp 0126", "fill #card-cvc 123", "click Save card", "see This card has expired", "fill #card-exp 0928", "click Save card", "see Mastercard ending 4444", "click Pay $92.91", "see on Business", "see B-0319"],
    ["declined", "see Your bank said no", "click Use another card", "key Escape", "see Your bank said no"], ["home", "click Cancel plan", "click Cancel plan", "see Ends on 1 April", "click Keep my plan", "see Next payment on 1 April"], ["overdue", "click Pay $192.00", "see Thank you"], ["home", "click B-0305", "see Amount due", "back", "see Next payment"]],
  booking: [
    ["look", "click Continue", "see Choose at least one seat", "click Row E, seat 1, standard, £18.00", "click Row A, seat 1, front, £32.00", "see £50.00", "click Continue", "see Pay for your seats", "click Pay £50.00", "see Enter your name", "fill #bk-name Maya Lindqvist", "fill #bk-mail maya@example.com", "fill #bk-card 4242424242424242", "fill #bk-exp 0927", "fill #bk-cvc 123", "click I need more time", "see 8 more minutes", "click Pay £50.00", "see going", "see Row A · 1; Row E · 1", "click Book more seats", "see No seats chosen"],
    ["pay", "click Remove Row C, seat 4", "see £18.00", "click Remove Row C, seat 5", "see No seats chosen"], ["timeout", "click Choose seats again", "see No seats chosen"], ["gone", "see has just been taken"], ["pay", "click Change seats", "see 2 seats, £36.00"]],
};

const TOP = `(document.querySelectorAll("dialog[open]").length ? [...document.querySelectorAll("dialog[open]")].pop() : document)`;
const VISIBLE = `(e => e.checkVisibility({ visibilityProperty: true }) || e.matches("input") && e.closest("label")?.checkVisibility())`;
const named = name => name.includes(" || ") ? `(${name.split(" || ").map(named).join(" || ")})` : `(() => { const want = ${JSON.stringify(name)}, all = [...${TOP}.querySelectorAll("button,a[href],summary,label,input")].concat(${TOP} === document ? [] : [...document.querySelectorAll("[data-toasts] button")]).filter(${VISIBLE});
  const say = e => (e.getAttribute("aria-label") || e.textContent).replace(/\\s+/g, " ").trim(); const e = all.find(e => say(e) === want) || all.find(e => say(e).replace(/^[←+ ]+/, "") === want) || all.find(e => say(e).includes(want)); return e && e.matches("input") && !e.offsetWidth ? e.closest("label") : e; })()`;
const SEEN = `[...document.querySelectorAll("body, dialog[open]")].map(e => e.innerText).join("\\n").replace(/\\s+/g, " ")`;
const BAD = `[...document.querySelectorAll('[aria-invalid="true"], [role="alert"]')].some(e => ${VISIBLE}(e) && (e.matches("[aria-invalid]") || e.textContent.trim()))`;

async function until(pg, test, ms = 3500) { for (let t = 0; t < ms; t += 80) { if (await pg.evaluate(test)) return true; await sleep(80); } return false; }

async function journey(pg, base, f, steps) {
  const [scene, ...todo] = steps; let was = "";
  await pg.goto(`${base}templates/${f.file}?${Math.random()}#${scene}`, 700);
  for (const s of todo) {
    const [verb, ...r] = s.split(" "), rest = r.join(" ");
    let ok = true;
    if (verb === "click") { ok = await until(pg, `!!${named(rest)}`, 2500); if (ok) { await sleep(320); await pg.evaluate(`${named(rest)}.scrollIntoView({ block: "center" })`); await sleep(120); await pg.click(named(rest)); } }
    else if (verb === "fill") { const [sel, ...t] = r, q = `document.querySelector(${JSON.stringify(sel)})`, v = t.join(" "); ok = await until(pg, `!!${q}`); if (ok) { await sleep(300); await pg.click(q); await pg.evaluate(`(() => { const e = ${q}; e.focus(); if (/time|date/.test(e.type)) { e.value = ${JSON.stringify(v)}; e.dispatchEvent(new Event("input", { bubbles: true })); } else { e.select(); if (!${JSON.stringify(v)}) document.execCommand("delete"); } })()`); if (v && !/time|date/.test(await pg.evaluate(`${q}.type`))) await pg.type(v); } }
    else if (verb === "select") ok = await pg.evaluate(`(() => { const e = document.querySelector(${JSON.stringify(r[0])}); e.value = ${JSON.stringify(r.slice(1).join(" "))}; e.dispatchEvent(new Event("input", { bubbles: true })); e.dispatchEvent(new Event("change", { bubbles: true })); return !!e.value; })()`);
    else if (verb === "key") await pg.key(rest);
    else if (verb === "back") { await sleep(250); await pg.evaluate("history.back()"); }
    else if (verb === "see") ok = await until(pg, rest === "!" ? BAD : `${SEEN}.includes(${JSON.stringify(rest)})`);
    else if (verb === "gone") ok = await until(pg, `!${SEEN}.includes(${JSON.stringify(rest)})`);
    else throw new Error("unknown step: " + s);
    if (!ok) return `at "${s}"${was ? ` (after "${was}")` : ""}`;
    was = s;
  }
  await sleep(500);
  if (pg.errors.length) return pg.errors[0];
  if (await pg.evaluate("document.activeElement === document.body")) return `the focus was lost after "${was}"`;
  return "";
}

async function scenes(pg, base, f, w, h) {
  await pg.goto(base + "embed/index.html", 100);
  const all = f.scenes;
  const out = await pg.evaluate(`(async () => {
    const at = {}, bad = []; addEventListener("message", e => { if (e.data && e.data.kk === "at") for (const f of frames) if (f.contentWindow === e.source) (at[f.name] = at[f.name] || []).push(e.data.at); });
    document.body.innerHTML = ${JSON.stringify(all)}.map(s => '<iframe name="' + s + '" width="${w}" height="${h}" src="${base}templates/${f.file}#' + s + '"></iframe>').join(""); const frames = [...document.querySelectorAll("iframe")];
    await new Promise(r => setTimeout(r, 3200));
    for (const f of frames) { const d = f.contentDocument, no = t => bad.push(f.name + ": " + t), live = [...d.querySelectorAll("body *:not(template):not(script):not(style)")].filter(e => e.checkVisibility());
      if (d.documentElement.scrollWidth > ${w} + 1) no("wider than the screen, " + d.documentElement.scrollWidth);
      if (/\\{\\{|undefined|NaN|\\[object/.test([...d.querySelectorAll("body, dialog[open]")].map(e => e.innerText).join(" "))) no("a placeholder shows");
      const h1 = live.filter(e => e.localName === "h1"), panes = live.filter(e => e.matches(".tpl-pane, .tpl-open")).length || 1; if (h1.length > panes || !live.some(e => /^h[123]$/.test(e.localName))) no(h1.length + " page titles");
      const ids = [...d.querySelectorAll("[id]")].map(e => e.id), twice = ids.filter((x, i) => ids.indexOf(x) !== i); if (twice.length) no("id used twice: " + twice[0]);
      const mute = live.filter(e => e.matches("button, a[href]") && !(e.getAttribute("aria-label") || e.textContent.trim() || e.title)); if (mute.length) no("a control has no name: " + mute[0].className);
      if (!(at[f.name] || []).includes(f.name)) no("marks " + (at[f.name] || "nothing") + " in the list");
    }
    return bad; })()`, true);
  return [...out, ...pg.errors];
}

const srv = await serve(), jobs = [], failed = []; let ran = 0;
if (!A.journeys) for (const f of FILES) for (const [w, h] of [[1280, 800], [390, 844]]) jobs.push(async pg => (await scenes(pg, srv.base, f, w, h)).map(x => `${f.file} at ${w}: ${x}`));
if (!A.scenes) for (const f of FILES) for (const j of J[f.id] || []) jobs.push(async pg => { const r = await journey(pg, srv.base, f, j); return r ? [`${f.file} journey from ${j[0]}: ${r}`] : []; });
const missing = FILES.filter(f => !J[f.id]).map(f => f.id); if (missing.length) failed.push("no journey for " + missing.join(", "));
const total = jobs.length;
await Promise.all(Array.from({ length: Number(A.workers || 4) }, async () => {
  const b = await browser(), pg = await b.page({ w: 1280, h: 900, allStates: false });
  while (jobs.length) { const job = jobs.shift(); try { failed.push(...await job(pg)); } catch (e) { failed.push(String(e.message)); } ran++; }
}));
for (const x of failed) console.log("FAIL " + x);
console.log(`${ran} of ${total} checks run, ${failed.length} problems`);
process.exit(failed.length || ran !== total ? 1 : 0);
