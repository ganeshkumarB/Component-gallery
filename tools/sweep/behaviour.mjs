// Behaviour checks: copied looks mounted alone (docs/_host/blank.html, with their pattern script) and driven with real
// pointer and keyboard input. One case per functional fix in the Phase 2 plan, written before the fix.
//
//   node tools/sweep/behaviour.mjs              run every case
//   node tools/sweep/behaviour.mjs menu-repeat  run some
//
// A case listed in EXPECTED_FAIL is known broken: it reports XFAIL and doesn't fail the run. When its fix lands, the
// case passes and reports XPASS, which DOES fail the run until the entry is removed in the same commit (so a fixed
// bug can't quietly come back). Any other failure fails the run.
import { readFileSync } from "node:fs";
import { join } from "node:path";
import { args, browser, serve, sleep, DOCS, hostPages } from "./lib.mjs";

const A = args();
const EXPECTED_FAIL = {
  // empty: every known P0 failure is fixed (FG-03, FG-08, FG-06). Add a case here, failing, before its fix.
};

const data = slug => JSON.parse(readFileSync(join(DOCS, slug, "styles.json"), "utf8"));
const looksWith = (slug, test) => Object.entries(data(slug).styles).filter(([, s]) => test(s.html, s.css)).map(([id]) => id);

let BASE; const pageErrors = [];
async function mount(pg, slug, id, copies = 1, width = "") {
  if (pg.errors.length) pageErrors.push(...pg.errors.map(e => `${slug}: ${e}`));
  const d = data(slug), s = d.styles[id];
  await pg.goto(BASE + "_host/blank.html", 50);
  await pg.evaluate(`(async () => {
    const st = document.createElement("style"); st.textContent = ${JSON.stringify(s.css)}; document.head.append(st);
    const host = document.getElementById("host");
    for (let i = 0; i < ${copies}; i++) { const c = document.createElement("div"); c.className = "copy"; c.dataset.copy = i; c.style.marginBottom = "48px"; c.style.maxWidth = ${JSON.stringify(width)}; c.innerHTML = ${JSON.stringify(s.html)}; host.append(c); }
    ${d.script ? `await new Promise((ok, no) => { const sc = document.createElement("script"); sc.src = "../assets/js/patterns/${d.script}"; sc.onload = ok; sc.onerror = no; document.body.append(sc); });` : ""}
  })()`, true);
  await sleep(150);
}
const copy = i => `document.querySelectorAll(".copy")[${i}]`;

const CASES = {
  // FG-03: each copy's trigger opens its own menu; Esc returns focus to that trigger. Copied looks share fixed ids.
  async "menu-repeat"(pg) {
    const out = [];
    for (const slug of ["menu", "split", "toolbar"]) for (const id of looksWith(slug, h => /aria-haspopup="menu"/.test(h))) {
      await mount(pg, slug, id, 3, slug === "toolbar" ? "240px" : "");  // a toolbar shows its More menu only when it overflows
      const T = i => `${copy(i)}.querySelector('[aria-haspopup="menu"]:not([role^="menuitem"])')`;
      // menus open at load are drawn over the next copy; make room so a click on a button reaches that button
      await pg.evaluate(`document.querySelectorAll(".copy").forEach(c => { const top = c.getBoundingClientRect().top; let b = 0; c.querySelectorAll("*").forEach(e => { b = Math.max(b, e.getBoundingClientRect().bottom - top); }); c.style.minHeight = Math.ceil(b) + "px"; })`);
      const state = () => pg.evaluate(`[0, 1, 2].map(i => { const t = ${T("i")}; const m = t && t.getAttribute("aria-controls") ? ${copy("i")}.querySelector('[id="' + t.getAttribute("aria-controls") + '"]') : null; return m ? m.hidden : null; })`);
      const before = await state();
      await pg.click(T(1)); await sleep(250);
      const after = await state();
      const own = before[1] !== after[1], others = before[0] === after[0] && before[2] === after[2];
      let focusBack = true, keys = true, sub = true;
      if (own && after[1] === false) {
        // arrows move within this copy's menu; a submenu, if any, opens inside this copy only
        await pg.key("ArrowDown"); await sleep(80);
        keys = await pg.evaluate(`${copy(1)}.contains(document.activeElement) && document.activeElement.matches('[role^="menuitem"]')`);
        const hasSub = await pg.evaluate(`!!${copy(1)}.querySelector('[role^="menuitem"][aria-haspopup="menu"]')`);
        if (hasSub) {
          await pg.evaluate(`(() => { const p = ${copy(1)}.querySelector('[role^="menuitem"][aria-haspopup="menu"]'); const m = p.closest('[role="menu"]'); m.querySelectorAll('[role^="menuitem"]').forEach(i => i.tabIndex = i === p ? 0 : -1); p.focus(); })()`);
          await pg.key(await pg.evaluate(`getComputedStyle(${copy(1)}.querySelector('[role="menu"]')).direction === "rtl" ? "ArrowLeft" : "ArrowRight"`)); await sleep(150);
          sub = await pg.evaluate(`(() => { const ids = [0, 1, 2].map(i => { const p = document.querySelectorAll(".copy")[i].querySelector('[role^="menuitem"][aria-haspopup="menu"]'); const s = p && document.querySelectorAll(".copy")[i].querySelector('[id="' + p.getAttribute("aria-controls") + '"]'); return s ? s.hidden : null; }); return ids[1] === false && ids[0] !== false && ids[2] !== false && ${copy(1)}.contains(document.activeElement); })()`);
          await pg.key("Escape"); await sleep(80);  // closes the submenu, back to its item
        }
        await pg.key("Escape"); await sleep(150); focusBack = await pg.evaluate(`document.activeElement === ${T(1)}`);
      }
      out.push({ look: `${slug}/${id}`, pass: own && others && keys && sub && focusBack, detail: `menus hidden before ${JSON.stringify(before)} after ${JSON.stringify(after)}${keys ? "" : ", arrows left this copy"}${sub ? "" : ", submenu not in this copy"}${focusBack ? "" : ", Esc did not return focus"}` });
    }
    return out;
  },

  // FG-08: the copy carries no hard-coded "today", starts closed, and an impossible date is reported as invalid.
  async "datepicker-copy"(pg) {
    const out = [];
    const M = looksWith("datepicker", h => /role="grid"/.test(h));
    for (const id of M) {
      const html = data("datepicker").styles[id].html;
      const pinned = /aria-current="date"/.test(html);
      await mount(pg, "datepicker", id);
      const open = await pg.evaluate(`(() => { const t = ${copy(0)}.querySelector("[aria-expanded]"); return t ? t.getAttribute("aria-expanded") : "none"; })()`);
      const ph = await pg.evaluate(`(${copy(0)}.querySelector("input") || {}).placeholder || "DD/MM/YYYY"`);
      const bad = /^[YJ]/i.test(ph) ? "2026/02/31" : /^M/i.test(ph) ? "02/31/2026" : "31/02/2026";
      await pg.evaluate(`(() => { const f = ${copy(0)}.querySelector("input"); f.focus(); f.value = ""; })()`);
      await pg.type(bad); await pg.key("Tab"); await sleep(150);
      const invalid = await pg.evaluate(`(${copy(0)}.querySelector("input") || {}).getAttribute?.("aria-invalid")`);
      // the error is in words too: the field's message (aria-describedby) changed
      const said = await pg.evaluate(`(() => { const f = ${copy(0)}.querySelector("input"), id = f.getAttribute("aria-describedby"), b = id && document.getElementById(id); return b ? b.textContent.trim() : ""; })()`);
      const told = said !== "" && !/^Use DD\/MM\/YYYY\.?$/.test(said);
      // emptied and opened, the calendar lands on the visitor's real today, marked aria-current="date"
      await pg.evaluate(`(() => { const f = ${copy(0)}.querySelector("input"); f.value = ""; f.dispatchEvent(new Event("change", { bubbles: true })); ${copy(0)}.querySelector("[aria-haspopup=dialog]").click(); })()`); await sleep(200);
      const real = await pg.evaluate(`(() => { const d = new Date(), p = n => String(n).padStart(2, "0"); return d.getFullYear() + "-" + p(d.getMonth() + 1) + "-" + p(d.getDate()); })()`);
      const shown = await pg.evaluate(`(${copy(0)}.querySelector('[aria-current="date"]') || {}).dataset?.date || ""`);
      const pass = !pinned && open !== "true" && invalid === "true" && told && shown === real;
      out.push({ look: `datepicker/${id}`, pass, detail: `today pinned in markup: ${pinned}; trigger aria-expanded=${open}; after "${bad}" + Tab aria-invalid=${invalid}, message "${said}"; today shown ${shown || "none"} (real ${real})` });
    }
    return out;
  },

  // FG-06: Clear must not be a native reset (it would re-check the chips checked at load and fire no change). This
  // look ships no script, so like every Clear all in the filter bars it is a plain button the product wires: with
  // nothing attached, pressing it leaves the chips as they are. (Plan's "unchecks all and fires change" needs a
  // script the component doesn't have; see the Step 1 report.)
  async "filter-clear"(pg) {
    await mount(pg, "filter", "jelly-chips");
    await pg.evaluate(`(() => { const c = ${copy(0)}; c.querySelectorAll("input").forEach((x, i) => x.checked = i === 1); })()`);  // the visitor's own choice: only the 2nd
    await pg.click(`${copy(0)}.querySelector(".filter-jelly-chips__clear")`); await sleep(150);
    const r = await pg.evaluate(`({ type: ${copy(0)}.querySelector(".filter-jelly-chips__clear").type, checked: [...${copy(0)}.querySelectorAll("input")].map(x => x.checked ? 1 : 0).join("") })`);
    return [{ look: "filter/jelly-chips", pass: r.type === "button" && r.checked === "0100", detail: `Clear is type=${r.type}; chips after Clear ${r.checked} (visitor had 0100; a reset puts back the load-time 1001)` }];
  },

  // FG-06 (WCAG 2.5.3): the visible label, as a phrase, is part of the accessible name.
  async "burst-save-name"(pg) {
    await mount(pg, "filter", "burst-save");
    const r = await pg.evaluate(`(() => { const lab = ${copy(0)}.querySelector(".filter-burst-save__save"), inp = lab.querySelector("input");
      const vis = e => { const s = getComputedStyle(e), b = e.getBoundingClientRect(); return s.display !== "none" && s.visibility !== "hidden" && +s.opacity > .05 && b.width > 1 && b.height > 1; };
      const shown = [...lab.querySelectorAll("*")].filter(e => !e.children.length && vis(e) && e.textContent.trim()).map(e => e.textContent.trim()).join(" ");
      const name = inp.getAttribute("aria-label") || lab.textContent; const n = s => s.toLowerCase().replace(/\\s+/g, " ").trim();
      return { shown, name, ok: !shown || n(name).includes(n(shown)) }; })()`);
    return [{ look: "filter/burst-save", pass: r.ok, detail: `shows "${r.shown}", named "${r.name}"` }];
  },

  // FG-06 (WCAG 2.2.1): a timed toast with an action pauses while the pointer is on it.
  async "toast-pause"(pg) {
    await mount(pg, "alert", "toast-progress");
    await sleep(600);
    await pg.hover(`${copy(0)}.querySelector(".alert-toast-progress")`);
    const read = () => pg.evaluate(`getComputedStyle(${copy(0)}.querySelector(".alert-toast-progress__bar")).transform`);
    const a = await read(); await sleep(1500); const b = await read();
    // and while keyboard focus is inside it (on View), with the pointer away
    await pg.evaluate(`(() => { const x = document.createElement("div"); x.id = "away"; x.style.cssText = "position:fixed;right:0;bottom:0;width:20px;height:20px"; document.body.append(x); })()`);
    await pg.hover("document.getElementById('away')"); await pg.evaluate(`${copy(0)}.querySelector(".alert-toast-progress__action").focus()`); await sleep(100);
    const c = await read(); await sleep(1500); const d = await read();
    return [{ look: "alert/toast-progress", pass: a === b && c === d, detail: `bar while hovered: ${a} → ${b}; while View has focus: ${c} → ${d} (1.5s each)` }];
  },

  // FG-06 (WCAG 2.4.3): opening "+N more" puts the revealed events next in focus order.
  async "calendar-more-focus"(pg) {
    const out = [];
    for (const id of looksWith("calendar", h => /__more\b/.test(h))) {
      await mount(pg, "calendar", id);
      const sel = `${copy(0)}.querySelector('[class*="__more"][aria-expanded]')`;
      if (!(await pg.evaluate(`!!${sel}`))) continue;
      await pg.click(sel); await sleep(250);
      const r = await pg.evaluate(`(() => { const more = ${sel}; const list = document.getElementById(more.getAttribute("aria-controls")) || more.closest("td,[role=gridcell]")?.querySelector('[class*="__events"]');
        const first = list && list.querySelector("button,a[href],[tabindex]:not([tabindex='-1'])");
        const a = document.activeElement;
        return { expanded: more.getAttribute("aria-expanded"), inList: !!(list && list.contains(a)), after: !!(first && (more.compareDocumentPosition(first) & Node.DOCUMENT_POSITION_FOLLOWING)), active: a && (a.className || a.tagName) }; })()`);
      out.push({ look: `calendar/${id}`, pass: r.expanded === "true" && (r.inList || r.after), detail: `expanded=${r.expanded}; focus on ${String(r.active).split(" ")[0]}; revealed events ${r.after ? "follow" : "precede"} the button` });
    }
    return out;
  },
};

async function main() {
  hostPages();
  const pick = A._.length ? A._ : Object.keys(CASES);
  const srv = await serve(); BASE = srv.base; const b = await browser();
  let failed = false;
  try {
    const pg = await b.page({ w: 1280, h: 900 });
    for (const name of pick) {
      let rows;
      try { rows = await CASES[name](pg); } catch (e) { rows = [{ look: "-", pass: false, detail: "crashed: " + e.message }]; }
      const pass = rows.length > 0 && rows.every(r => r.pass), xf = EXPECTED_FAIL[name];
      const verdict = pass ? (xf ? "XPASS" : "PASS") : (xf ? "XFAIL" : "FAIL");
      if (verdict === "FAIL" || verdict === "XPASS") failed = true;
      console.log(`${verdict.padEnd(5)} ${name}${xf ? ` (${xf})` : ""}: ${rows.filter(r => r.pass).length}/${rows.length} looks pass`);
      for (const r of rows) if (!r.pass || A.v) console.log(`        ${r.pass ? "ok  " : "fail"} ${r.look}: ${r.detail}`);
      if (verdict === "XPASS") console.log(`        fixed: remove "${name}" from EXPECTED_FAIL in tools/sweep/behaviour.mjs`);
      pageErrors.push(...pg.errors);
      if (pageErrors.length) { failed = true; console.log(`        page errors (fail the run): ${pageErrors.slice(0, 3).join(" | ")}`); }
      pageErrors.length = 0;
    }
    await pg.close();
  } finally { await b.close(); srv.close(); }
  process.exit(failed ? 1 : 0);
}
main().catch(e => { console.error(e); process.exit(1); });
