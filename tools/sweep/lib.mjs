// Shared plumbing for the rendered checks: a static server for docs/, one headless Chrome driven over the DevTools
// protocol, and small page helpers. Node 22+ (built-in WebSocket and fetch), no npm dependencies.
import { spawn, execFileSync } from "node:child_process";
import { createServer } from "node:http";
import { existsSync, mkdtempSync, readdirSync, readFileSync, rmSync, statSync } from "node:fs";
import { tmpdir } from "node:os";
import { extname, join, normalize, resolve, dirname } from "node:path";
import { fileURLToPath } from "node:url";

export const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "../..");
export const DOCS = join(ROOT, "docs");
// The runs every rendered check can use: gallery pages by theme and width, host pages (docs/_host) by mode.
export const RUNSETS = {
  light: { theme: "light", w: 1440, h: 900 }, dark: { theme: "dark", w: 1440, h: 900 },
  phone: { theme: "light", w: 390, h: 844, mobile: true }, narrow: { theme: "light", w: 320, h: 720, mobile: true },
  forced: { theme: "light", w: 1440, h: 900, forced: true },
  "host-light": { mode: "light", w: 1440, h: 900 }, "host-dark": { mode: "dark", w: 1440, h: 900, theme: "dark" },
  "host-bare": { mode: "bare", w: 1440, h: 900 }, "host-narrow": { mode: "light", w: 320, h: 720, mobile: true },
  "host-dark-narrow": { mode: "dark", w: 320, h: 720, mobile: true, theme: "dark" },
};
export const urlOf = (base, run, page) => run.mode ? `${base}_host/${page.split("#")[0]}.html?mode=${run.mode}` : base + (page.split("#")[0] === "home" ? "" : page.split("#")[0] + (page.startsWith("templates/") ? ".html" : "/")) + (page.includes("#") ? "#" + page.split("#")[1] : "");

export const sleep = ms => new Promise(r => setTimeout(r, ms));
const CALL_TIMEOUT = Number(process.env.UG_CALL_TIMEOUT || 120000);  // ms for one browser call

export const COMPONENTS = () => readdirSync(DOCS).filter(d => !d.startsWith("_") && existsSync(join(DOCS, d, "styles.json"))).sort();

export function args(argv = process.argv.slice(2)) {
  const out = { _: [] };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a.startsWith("--")) { const k = a.slice(2); const n = argv[i + 1]; if (n === undefined || n.startsWith("--")) out[k] = true; else { out[k] = n; i++; } }
    else out._.push(a);
  }
  return out;
}

const TYPES = { ".html": "text/html; charset=utf-8", ".css": "text/css", ".js": "text/javascript", ".json": "application/json",
  ".svg": "image/svg+xml", ".png": "image/png", ".webp": "image/webp", ".woff2": "font/woff2", ".ttf": "font/ttf", ".zip": "application/zip" };

// Serve docs/ on 127.0.0.1 (a free port). Fonts from Google load only with network; the checks don't depend on them.
export function serve(root = DOCS) {
  return new Promise(ok => {
    const srv = createServer((req, res) => {
      let p = decodeURIComponent(new URL(req.url, "http://x").pathname);
      let f = normalize(join(root, p));
      if (!f.startsWith(root)) { res.writeHead(403).end(); return; }
      if (existsSync(f) && statSync(f).isDirectory()) f = join(f, "index.html");
      if (!existsSync(f)) { res.writeHead(404).end("not found"); return; }
      res.writeHead(200, { "content-type": TYPES[extname(f)] || "application/octet-stream", "cache-control": "no-store" });
      res.end(readFileSync(f));
    });
    srv.listen(0, "127.0.0.1", () => ok({ base: `http://127.0.0.1:${srv.address().port}/`, close: () => srv.close() }));
  });
}

function chromePath() {
  if (process.env.CHROME_PATH) return process.env.CHROME_PATH;
  const mac = ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"];
  for (const p of mac) if (existsSync(p)) return p;
  for (const n of ["google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge"]) {
    try { return execFileSync("which", [n]).toString().trim(); } catch { /* next */ }
  }
  throw new Error("Chrome not found: set CHROME_PATH");
}

// Start headless Chrome and wait for its DevTools port. A cold CI runner's first launch can take well over 10 s (it
// builds font and profile caches), so wait up to 30 s, and try once more with a fresh profile before giving up. Only
// the start is retried: nothing is measured until Chrome is up.
async function launch() {
  const profile = mkdtempSync(join(tmpdir(), "ug-sweep-"));
  const proc = spawn(chromePath(), ["--headless=new", "--remote-debugging-port=0", `--user-data-dir=${profile}`, "--no-first-run",
    "--no-default-browser-check", "--disable-extensions", "--no-proxy-server", "--hide-scrollbars", "--mute-audio", ...(process.env.CI ? ["--no-sandbox"] : []),
    // SWEEP_NO_MOUSE=1 draws pages as GitHub's Linux Chrome does: no mouse there, so (hover: none) rules apply
    ...(process.env.SWEEP_NO_MOUSE ? ["--blink-settings=primaryHoverType=1,availableHoverTypes=1,primaryPointerType=1,availablePointerTypes=1"] : []), "about:blank"],
    { stdio: "ignore" });
  let port;
  for (let i = 0; i < 300 && !port && proc.exitCode === null; i++) {
    try { port = readFileSync(join(profile, "DevToolsActivePort"), "utf8").split("\n")[0]; } catch { await sleep(100); }
  }
  if (!port) { proc.kill(); try { rmSync(profile, { recursive: true, force: true }); } catch { /* locked */ } }
  return { profile, proc, port };
}

// the requests page reads its list from the real database: here it gets a few made-up rows, so a check never depends on it
const REQUESTS = `;window.UGRequestsBackend=window.UGRequestsBackend||{list:function(){return Promise.resolve([{id:"a",name:"Date range picker",status:"planned",component:"",at:1766000000000,changed:0},{id:"b",name:"Image comparison slider",status:"building",component:"",at:1765000000000,changed:0},{id:"c",name:"Seat map",status:"added",component:"seats",at:1764000000000,changed:1766000000000}])}}`;

export async function browser() {
  let { profile, proc, port } = await launch();
  if (!port) { console.error("Chrome did not start; trying once more with a fresh profile"); ({ profile, proc, port } = await launch()); }
  if (!port) throw new Error("Chrome did not start (two attempts, 30 s each)");
  // never leave a headless Chrome behind: on exit, Ctrl-C or a kill, take it (and its profile) down too
  const reap = () => { try { proc.kill(); } catch { /* gone */ } try { rmSync(profile, { recursive: true, force: true }); } catch { /* locked */ } };
  process.once("exit", reap);
  for (const sig of ["SIGINT", "SIGTERM", "SIGHUP"]) process.once(sig, () => { reap(); process.exit(130); });
  const { webSocketDebuggerUrl } = await (await fetch(`http://127.0.0.1:${port}/json/version`)).json();
  const ws = new WebSocket(webSocketDebuggerUrl);
  await new Promise((ok, no) => { ws.onopen = ok; ws.onerror = no; });
  let id = 0; const pending = new Map(); const listeners = new Set();
  ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); } else listeners.forEach(f => f(m)); };
  // every call has a deadline: a reply lost (Chrome hung, the machine slept) fails the run instead of hanging it forever
  const send = (method, params = {}, sessionId) => new Promise((r, no) => {
    const i = ++id;
    const t = setTimeout(() => { pending.delete(i); no(new Error(`Chrome did not answer ${method} within ${CALL_TIMEOUT / 1000}s`)); }, CALL_TIMEOUT);
    pending.set(i, m => { clearTimeout(t); r(m); });
    ws.send(JSON.stringify({ id: i, method, params, sessionId }));
  });
  ws.onclose = () => { for (const [i, f] of pending) f({ error: { message: "Chrome connection closed" } }); pending.clear(); };

  async function page({ w = 1440, h = 900, mobile = false, theme = "light", forced = false, reduce = false, allStates = true } = {}) {
    const { result: { targetId } } = await send("Target.createTarget", { url: "about:blank" });
    const { result: { sessionId } } = await send("Target.attachToTarget", { targetId, flatten: true });
    const S = (m, p) => send(m, p, sessionId);
    await Promise.all(["Page.enable", "Runtime.enable", "Network.enable", "Log.enable"].map(m => S(m)));
    await S("Emulation.setDeviceMetricsOverride", { width: w, height: h, deviceScaleFactor: 1, mobile });
    const features = [{ name: "prefers-color-scheme", value: theme }];
    if (forced) features.push({ name: "forced-colors", value: "active" });
    if (reduce) features.push({ name: "prefers-reduced-motion", value: "reduce" });
    await S("Emulation.setEmulatedMedia", { features });
    await S("Page.addScriptToEvaluateOnNewDocument", { source: `try{localStorage.setItem("ug-theme","${theme}")}catch(e){}` + (allStates ? ";window.__ugAllStates=true" : "") + REQUESTS });
    // allStates: States draws every core look's row (a visitor sees one look at a time), so the sweep measures every look in every state
    let errors = [];
    const L = m => {
      if (m.sessionId !== sessionId) return;
      if (m.method === "Page.javascriptDialogOpening") S("Page.handleJavaScriptDialog", { accept: true });   // "Leave this page?" would hold the next goto
      if (m.method === "Runtime.exceptionThrown") errors.push("exception: " + (m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text).slice(0, 200));
      if (m.method === "Runtime.consoleAPICalled" && m.params.type === "error") errors.push("console: " + m.params.args.map(a => a.value ?? a.description).join(" ").slice(0, 200));
      if (m.method === "Network.responseReceived" && m.params.response.status >= 400 && !/fonts\.g|\/favicon\.ico$/.test(m.params.response.url)) errors.push("http " + m.params.response.status + " " + m.params.response.url);
    };
    listeners.add(L);
    const evaluate = async (expression, awaitPromise = false) => {
      const r = await S("Runtime.evaluate", { expression, returnByValue: true, awaitPromise });
      if (r.result?.exceptionDetails) throw new Error("page eval: " + (r.result.exceptionDetails.exception?.description || r.result.exceptionDetails.text).slice(0, 300));
      return r.result?.result?.value;
    };
    const center = async sel => evaluate(`(() => { const e = ${sel}; if (!e) return null; e.scrollIntoView({ block: "center" }); const r = e.getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; })()`);
    const KEYS = { Tab: [9, "Tab"], Enter: [13, "Enter"], Escape: [27, "Escape"], ArrowDown: [40, "ArrowDown"], ArrowUp: [38, "ArrowUp"], " ": [32, "Space"] };
    return {
      S, evaluate,
      get errors() { return errors; },
      async goto(url, settle = 1000) {
        errors = [];
        const loaded = new Promise(r => { const f = m => { if (m.sessionId === sessionId && m.method === "Page.loadEventFired") { listeners.delete(f); r(); } }; listeners.add(f); });
        await S("Page.navigate", { url });
        await Promise.race([loaded, sleep(20000)]);
        await sleep(settle);
      },
      async move(x, y) { await S("Input.dispatchMouseEvent", { type: "mouseMoved", x, y }); },
      async hover(sel) { const c = await center(sel); if (!c) return false; await S("Input.dispatchMouseEvent", { type: "mouseMoved", x: c[0], y: c[1] }); return true; },
      async click(sel) {
        const c = await center(sel); if (!c) return false;
        for (const type of ["mouseMoved", "mousePressed", "mouseReleased"]) await S("Input.dispatchMouseEvent", { type, x: c[0], y: c[1], button: "left", clickCount: 1 });
        return true;
      },
      async key(name, mods = 0) {
        const [code, key] = KEYS[name] || [0, name];
        await S("Input.dispatchKeyEvent", { type: "rawKeyDown", key: name, code: key, windowsVirtualKeyCode: code, modifiers: mods });
        if (name === " " || name.length === 1) await S("Input.dispatchKeyEvent", { type: "char", text: name });
        await S("Input.dispatchKeyEvent", { type: "keyUp", key: name, code: key, windowsVirtualKeyCode: code, modifiers: mods });
      },
      async type(text) { await S("Input.insertText", { text }); },
      // one retry: Chrome has failed a capture once in ~30k without a cause we could reproduce; a retry is printed, never silent
      async shot(clip) {
        for (let attempt = 1; ; attempt++) {
          const m = await S("Page.captureScreenshot", { format: "png", clip: { ...clip, scale: 1 } });
          if (m.result) return m.result.data;
          const why = `screenshot failed (${m.error && m.error.message}) for clip ${JSON.stringify(clip)}`;
          if (attempt === 2) throw new Error(why);
          console.error("retrying once: " + why); await sleep(300);
        }
      },
      async close() { listeners.delete(L); await send("Target.closeTarget", { targetId }); },
    };
  }

  return {
    page,
    async close() { try { ws.close(); } catch { /* gone */ } proc.kill(); await sleep(300); try { rmSync(profile, { recursive: true, force: true }); } catch { /* still locked */ } },
  };
}

// Compare this run's totals with a baseline entry. Every total is a count of findings, so higher is worse.
// Returns { status: "worse" | "not-compared" | "not-worse", lines }. "not-worse" only when every run and every metric
// had a baseline value to compare against; a partial run (--pages) or a run the baseline lacks is "not-compared".
export function compareTotals(totals, ref, { partial = false } = {}) {
  if (partial) return { status: "not-compared", lines: [typeof partial === "string" ? partial : "a partial run (--pages) can't be compared with whole-site totals"] };
  if (!ref || !Object.keys(ref).length) return { status: "not-compared", lines: ["the baseline has no entry for this mode: run with --write-baseline first"] };
  const worse = [], missing = [];
  for (const [run, t] of Object.entries(totals)) {
    if (!ref[run]) { missing.push(`run "${run}" has no baseline`); continue; }
    for (const [m, v] of Object.entries(t)) {
      if (!(m in ref[run])) missing.push(`${run} ${m} has no baseline`);
      else if (v > ref[run][m]) worse.push(`${run} ${m}: ${ref[run][m]} → ${v}`);
    }
  }
  if (worse.length) return { status: "worse", lines: [...worse, ...missing] };
  if (missing.length) return { status: "not-compared", lines: missing };
  // a --runs subset is compared for the runs it measured, and says which runs it makes no claim about
  const notRun = Object.keys(ref).filter(r => !(r in totals));
  return { status: "not-worse", lines: notRun.length ? [`compared: ${Object.keys(totals).join(", ")}`, `not run, no claim made: ${notRun.join(", ")}`] : [] };
}
export function reportComparison(result) {
  const head = { worse: "WORSE than baseline:", "not-compared": "NOT COMPARED:", "not-worse": "no total is worse than the baseline" }[result.status];
  console.log(head + result.lines.map(l => "\n  " + l).join(""));
  process.exitCode = result.status === "worse" ? 1 : result.status === "not-compared" ? 2 : 0;
}

// Ensure the host-context pages exist and are newer than every built styles.json (tools/hostpages.py writes
// docs/_host/), so a sweep after a fix and a rebuild never measures stale copies.
export function hostPages(force = false) {
  const blank = join(DOCS, "_host", "blank.html");
  const stale = !existsSync(blank) || COMPONENTS().some(s => statSync(join(DOCS, s, "styles.json")).mtimeMs > statSync(blank).mtimeMs);
  if (force || stale) execFileSync("python3", ["tools/hostpages.py"], { cwd: ROOT, stdio: "inherit" });
}
