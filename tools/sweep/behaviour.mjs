// Behaviour checks: copied looks mounted alone (docs/_host/blank.html, with their pattern script) and driven with real
// pointer and keyboard input. One case per functional fix in the Phase 2 plan, written before the fix.
//
//   node tools/sweep/behaviour.mjs              run every case
//   node tools/sweep/behaviour.mjs menu-repeat  run some
//   node tools/sweep/behaviour.mjs --except a,b  every case but these, so a new case is always in one of CI's jobs
//   … --slugs button,menu                        the cases that go through every component, on these only
//   … --part 1/3                                 the same, on one third of them; the parts together are all of them
//
// A case listed in EXPECTED_FAIL is known broken: it reports XFAIL and doesn't fail the run. When its fix lands, the
// case passes and reports XPASS, which DOES fail the run until the entry is removed in the same commit (so a fixed
// bug can't quietly come back). Any other failure fails the run.
import { readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { args, browser, serve, sleep, DOCS, hostPages, COMPONENTS } from "./lib.mjs";

const A = args();
const PART = A.part ? String(A.part).split("/").map(Number) : null;
if (PART && !(PART.length === 2 && PART[1] >= 1 && PART[0] >= 1 && PART[0] <= PART[1] && PART.every(Number.isInteger))) { console.error(`--part ${A.part}: write it as 1/3`); process.exit(2); }
// the components this run goes through
const SLUGS = () => A.slugs ? String(A.slugs).split(",") : COMPONENTS().filter((_, i) => !PART || i % PART[1] === PART[0] - 1);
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

// A state that only the complete page draws (a clear button, bulk's More): its specimen markup, mounted alone with the
// component's styles.css and script.
async function mountState(pg, slug, sel) {
  if (pg.errors.length) pageErrors.push(...pg.errors.map(e => `${slug}: ${e}`));
  const d = data(slug);
  await pg.goto(BASE + "_host/blank.html", 50);
  return pg.evaluate(`(async () => {
    const doc = new DOMParser().parseFromString(await (await fetch("../${slug}/index.html")).text(), "text/html");
    let hit = doc.querySelector(${JSON.stringify(sel)});
    if (!hit) {  // FG-24B: States ships one look's row; the others are drawn by the page's renderer, as the page draws them
      const src = [...doc.scripts].map(s => s.textContent).find(s => s.startsWith("window.UG = "));
      if (src) { new Function(src)();
        await new Promise(ok => { const sc = document.createElement("script"); sc.src = "../assets/js/render-${slug}.js"; sc.onload = ok; sc.onerror = ok; document.body.append(sc); });
        const I = window.UG && UG.inspect, RD = I && window.UGRender && UGRender[${JSON.stringify(slug)}] && UGRender[${JSON.stringify(slug)}](I.model);
        if (RD) { const box = doc.createElement("div");
          box.innerHTML = I.model.looks.map(L => Object.values(I.states).map(st => '<div class="specimen">' + RD.render(L, st.m) + "</div>").join("")).join("");
          hit = box.querySelector(${JSON.stringify(sel)}); } }
      if (!hit) return false;
    }
    const spec = hit.closest(".specimen") || hit.parentElement;
    await new Promise(ok => { const l = document.createElement("link"); l.rel = "stylesheet"; l.href = "../${slug}/styles.css"; l.onload = ok; l.onerror = ok; document.head.append(l); });
    const c = document.createElement("div"); c.className = "copy"; c.innerHTML = spec.innerHTML; document.getElementById("host").append(c);
    ${d.script ? `await new Promise((ok, no) => { const sc = document.createElement("script"); sc.src = "../assets/js/patterns/${d.script}"; sc.onload = ok; sc.onerror = no; document.body.append(sc); });` : ""}
    return true;
  })()`, true);
}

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

  // FG-09: in forced colours (Windows high contrast) state and focus still show. Every look, copied alone, in a
  // forced-colours page, in pixels (native controls, siblings and pseudo-elements all count): each on-state item
  // (checked, selected, pressed, checked menu item, current) must look different once that same item is switched off,
  // over the item, its label and the sibling that draws it; and the first focusable must change when Tab reaches it.
  async "forced-state"(pg0, b) {
    const out = [], pg = await b.page({ w: 1280, h: 900, forced: true });
    const STATE = `input:checked, [aria-selected="true"], [aria-pressed="true"], [aria-checked="true"], [aria-checked="mixed"], [aria-current]:not([aria-current="false"])`;
    const diff = (a, z) => pg.evaluate(`(async () => { const ld = s => new Promise(r => { const i = new Image(); i.onload = () => r(i); i.src = "data:image/png;base64," + s; });
      const [A, Z] = await Promise.all([ld(${JSON.stringify(a)}), ld(${JSON.stringify(z)})]); const w = Math.min(A.width, Z.width), h = Math.min(A.height, Z.height);
      const c = document.createElement("canvas"); c.width = w; c.height = h; const x = c.getContext("2d");
      x.drawImage(A, 0, 0); const da = x.getImageData(0, 0, w, h).data; x.clearRect(0, 0, w, h); x.drawImage(Z, 0, 0); const dz = x.getImageData(0, 0, w, h).data;
      let n = 0; for (let i = 0; i < da.length; i += 4) if (Math.max(Math.abs(da[i] - dz[i]), Math.abs(da[i + 1] - dz[i + 1]), Math.abs(da[i + 2] - dz[i + 2])) > 40) n++; return n; })()`, true);
    // the whole look, clipped to the viewport: only the one change happens between two pictures, so a ring drawn on a
    // stretched ::after (a list row) or a far sibling still counts
    const LOOK = `(() => { const r = document.querySelector(".copy").firstElementChild.getBoundingClientRect(); const y0 = Math.max(0, r.top - 8), y1 = Math.min(innerHeight, r.bottom + 8); return { x: Math.max(0, r.left - 8), y: y0, width: Math.min(innerWidth, r.width + 16), height: Math.max(1, y1 - y0) }; })()`;
    // the area that shows an item's state: the item, its label, the sibling that draws a hidden input, and the parent of a hidden input
    const REGION = `(el => { const rs = [el, el.closest("label"), el.nextElementSibling, el.previousElementSibling && el.previousElementSibling.matches("label") ? el.previousElementSibling : null];
      const r0 = el.getBoundingClientRect(); if (r0.width < 6 || r0.height < 6 || getComputedStyle(el).opacity === "0") rs.push(el.parentElement);
      let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9; for (const n of rs) { if (!n) continue; const r = n.getBoundingClientRect(); if (!r.width && !r.height) continue; if (r.width > 900 || r.height > 600) continue; x0 = Math.min(x0, r.left); y0 = Math.min(y0, r.top); x1 = Math.max(x1, r.right); y1 = Math.max(y1, r.bottom); }
      return x0 > 1e8 ? null : { x: Math.max(0, x0 - 6), y: Math.max(0, y0 - 6), width: x1 - x0 + 12, height: y1 - y0 + 12 }; })`;
    for (const slug of SLUGS()) {
      const ids = Object.keys(data(slug).styles);
      for (const id of ids) {
        await mount(pg, slug, id);
        await pg.evaluate(`(() => { const z = document.createElement("style"); z.textContent = "*, *::before, *::after { transition-duration: 0s !important; transition-delay: 0s !important; animation-duration: 0s !important; animation-delay: 0s !important; animation-iteration-count: 1 !important; caret-color: transparent !important; }"; document.head.append(z); })()`);
        await sleep(60);
        // state: one item per kind (tag + first class), visible, outside closed popups
        const items = await pg.evaluate(`(() => { const seen = new Set(), out = []; document.querySelectorAll(".copy :is(${STATE.replace(/"/g, '\\"')})").forEach((el, i) => {
            if (el.closest("[hidden], [inert]")) return; const r = el.getBoundingClientRect(), p = el.parentElement.getBoundingClientRect(); if (!(r.width || p.width)) return;
            const k = el.tagName + "." + String(el.className).split(" ")[0] + (el.getAttribute("role") || ""); if (seen.has(k)) return; seen.add(k); el.setAttribute("data-fs", i); out.push([i, k]); }); return out; })()`);
        const lost = [];
        for (const [i, k] of items) {
          const sel = `document.querySelector('[data-fs="${i}"]')`;
          await pg.evaluate(`${sel}.scrollIntoView({ block: "center" })`); await sleep(40);
          const reg = await pg.evaluate(`${REGION}(${sel})`); if (!reg) continue; const lk = await pg.evaluate(LOOK);
          // the look and the item together (a listbox in a popup can hang outside the look's own box)
          const x0 = Math.min(lk.x, reg.x), y0 = Math.max(0, Math.min(lk.y, reg.y)), clip = { x: x0, y: y0, width: Math.max(lk.x + lk.width, reg.x + reg.width) - x0, height: Math.max(lk.y + lk.height, reg.y + reg.height) - y0 };
          const on = await pg.shot(clip);
          // the current item of a trail that isn't itself a link, among links, is told apart by forced colours already (LinkText)
          if (await pg.evaluate(`(el => el.hasAttribute("aria-current") && !el.matches("a[href], button, input, [role], [tabindex]") && !!el.closest("ol, ul, nav") && !!el.closest("ol, ul, nav").querySelector("a[href]"))(${sel})`)) continue;
          // switch it off: the attribute, and a state modifier class that styles it (step--current, tab--active, is-selected)
          await pg.evaluate(`(el => { if (el.matches("input")) el.checked = false; else if (el.hasAttribute("aria-current")) el.removeAttribute("aria-current"); else for (const a of ["aria-selected", "aria-pressed", "aria-checked"]) if (el.hasAttribute(a)) el.setAttribute(a, "false");
            [...el.classList].filter(c => /(--|^is-)(current|active|selected|checked|on|pressed)$/.test(c)).forEach(c => el.classList.remove(c)); })(${sel})`);
          await sleep(60); const off = await pg.shot(clip);
          if ((await diff(on, off)) < 12) { lost.push(k); if (A.save) { writeFileSync(join(A.save, `${slug}-${id}-on.png`), Buffer.from(on, "base64")); writeFileSync(join(A.save, `${slug}-${id}-off.png`), Buffer.from(off, "base64")); } }
        }
        // focus: Tab from the top of the page to the look's first focusable
        await pg.evaluate(`document.activeElement && document.activeElement.blur(); window.scrollTo(0, 0)`);
        const fclip = await pg.evaluate(`(() => { const f = [...document.querySelectorAll(".copy :is(a[href], button, input:not([type=hidden]), select, textarea, [tabindex]:not([tabindex='-1']))")].find(e => !e.disabled && !e.closest("[hidden], [inert]") && e.getBoundingClientRect().width); if (!f) return null; f.setAttribute("data-ff", ""); f.scrollIntoView({ block: "center" }); return true; })()`) && await pg.evaluate(LOOK);
        let focusOk = true;
        if (fclip) { const a = await pg.shot(fclip); await pg.key("Tab"); await sleep(60);
          const at = await pg.evaluate(`document.activeElement && document.activeElement.hasAttribute("data-ff")`);
          if (at) focusOk = (await diff(a, await pg.shot(fclip))) >= 12; }
        out.push({ look: `${slug}/${id}`, pass: !lost.length && focusOk, detail: (lost.length ? "state lost: " + lost.join(", ") : "state ok") + (focusOk ? "" : "; focus not visible") });
      }
    }
    await pg.close();
    return out;
  },

  // FG-11 (1.4.11): a selected / pressed / checked / current item differs from the same item switched off by 3:1 (an
  // edge, a fill or the ink), in light and in dark. Pixels over the item, its label and the sibling that draws it:
  // at least 20 pixels must change by 3:1 or more (a 2px tick in an 18px box, the smallest real indicator here, is 21). A state shown by something outside that area (a pill that slides
  // between items) is measured over the whole look instead.
  async "state-contrast"(pg0, b) {
    const out = [], STATE = `input:checked, [aria-selected="true"], [aria-pressed="true"], [aria-checked="true"], [aria-current]:not([aria-current="false"])`;
    const ratio = (a, z) => pg0.evaluate(`(async () => { const ld = s => new Promise(r => { const i = new Image(); i.onload = () => r(i); i.src = "data:image/png;base64," + s; });
      const [A, Z] = await Promise.all([ld(${JSON.stringify(a)}), ld(${JSON.stringify(z)})]); const w = Math.min(A.width, Z.width), h = Math.min(A.height, Z.height);
      const c = document.createElement("canvas"); c.width = w; c.height = h; const x = c.getContext("2d");
      x.drawImage(A, 0, 0); const da = x.getImageData(0, 0, w, h).data; x.clearRect(0, 0, w, h); x.drawImage(Z, 0, 0); const dz = x.getImageData(0, 0, w, h).data;
      const lin = v => { v /= 255; return v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; }, L = (d, i) => .2126 * lin(d[i]) + .7152 * lin(d[i + 1]) + .0722 * lin(d[i + 2]);
      let n = 0; for (let i = 0; i < da.length; i += 4) { const p = L(da, i), q = L(dz, i); if ((Math.max(p, q) + .05) / (Math.min(p, q) + .05) >= 3) n++; } return n; })()`, true);
    const REGION = `(el => { const rs = [el, el.closest("label"), el.nextElementSibling, el.previousElementSibling && el.previousElementSibling.matches("label") ? el.previousElementSibling : null];
      const r0 = el.getBoundingClientRect(); if (r0.width < 6 || r0.height < 6 || getComputedStyle(el).opacity === "0") rs.push(el.parentElement);
      let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9; for (const n of rs) { if (!n) continue; const r = n.getBoundingClientRect(); if (!r.width && !r.height) continue; if (r.width > 900 || r.height > 600) continue; x0 = Math.min(x0, r.left); y0 = Math.min(y0, r.top); x1 = Math.max(x1, r.right); y1 = Math.max(y1, r.bottom); }
      return x0 > 1e8 ? null : { x: Math.max(0, x0 - 4), y: Math.max(0, y0 - 4), width: x1 - x0 + 8, height: y1 - y0 + 8 }; })`;
    const LOOK = `(() => { const r = document.querySelector(".copy").firstElementChild.getBoundingClientRect(); const y0 = Math.max(0, r.top - 8), y1 = Math.min(innerHeight, r.bottom + 8); return { x: Math.max(0, r.left - 8), y: y0, width: Math.min(innerWidth, r.width + 16), height: Math.max(1, y1 - y0) }; })()`;
    for (const theme of String(A.themes || "light,dark").split(",")) {
      const pg = await b.page({ w: 1280, h: 900, theme });
      for (const slug of SLUGS()) {
        for (const id of Object.keys(data(slug).styles)) {
          if (A.looks && !String(A.looks).split(",").includes(`${slug}/${id}`)) continue;
          await mount(pg, slug, id);
          if (theme === "dark") { await pg.evaluate(`document.documentElement.className = "dark"`); await sleep(40); }  // the host page's dark mode (?mode=dark)
          await pg.evaluate(`(() => { const z = document.createElement("style"); z.textContent = "*, *::before, *::after { transition-duration: 0s !important; transition-delay: 0s !important; animation-duration: 0s !important; animation-delay: 0s !important; animation-iteration-count: 1 !important; caret-color: transparent !important; }"; document.head.append(z); })()`);
          await sleep(60);
          const items = await pg.evaluate(`(() => { const seen = new Set(), out = []; document.querySelectorAll(".copy :is(${STATE.replace(/"/g, '\\"')})").forEach((el, i) => {
              if (el.closest("[hidden], [inert]")) return; const r = el.getBoundingClientRect(), p = el.parentElement.getBoundingClientRect(); if (!(r.width || p.width)) return;
              if (el.matches("input[type=radio], input[type=checkbox]") && getComputedStyle(el).appearance !== "none" && r.width >= 8) return;  // native: the browser draws it
              if (el.hasAttribute("aria-current") && !el.matches("a[href], button, input, [role], [tabindex]") && el.closest("ol, ul, nav") && el.closest("ol, ul, nav").querySelector("a[href]")) return;  // a plain current crumb among links
              const k = el.tagName + "." + String(el.className).split(" ")[0] + (el.getAttribute("role") || ""); if (seen.has(k)) return; seen.add(k); el.setAttribute("data-sc", i); out.push([i, k]); }); return out; })()`);
          const weak = [];
          for (const [i, k] of items) {
            const sel = `document.querySelector('[data-sc="${i}"]')`;
            await pg.evaluate(`${sel}.scrollIntoView({ block: "center" })`); await sleep(40);
            const reg = await pg.evaluate(`${REGION}(${sel})`); if (!reg) continue; const lk = await pg.evaluate(LOOK);
            const onR = await pg.shot(reg), onL = await pg.shot(lk);
            await pg.evaluate(`(el => { const peer = el.matches("input[type=radio][name]") && [...document.querySelectorAll('input[type=radio]')].find(p => p !== el && p.name === el.name && !p.disabled);
              if (peer) peer.checked = true;  // a radio is switched off by choosing another, as a person would (a sliding pill moves)
              else if (el.matches("input")) el.checked = false; else if (el.hasAttribute("aria-current")) el.removeAttribute("aria-current"); else for (const a of ["aria-selected", "aria-pressed", "aria-checked"]) if (el.hasAttribute(a)) el.setAttribute(a, "false");
              [...el.classList].filter(c => /(--|^is-)(current|active|selected|checked|on|pressed)$/.test(c)).forEach(c => el.classList.remove(c)); })(${sel})`);
            await sleep(60);
            const nR = await ratio(onR, await pg.shot(reg));
            const n = nR >= 20 ? nR : Math.max(nR, await ratio(onL, await pg.shot(lk)));
            if (n < 20) weak.push(`${k} (${n} px)`);
          }
          out.push({ look: `${theme} ${slug}/${id}`, pass: !weak.length, detail: weak.length ? "under 3:1: " + weak.join(", ") : `${items.length} state item(s) ok` });
        }
      }
      await pg.close();
    }
    return out;
  },

  // FG-10 (2.4.7): an invalid field still shows where focus is. Pixels, so focus drawn on ::before/::after counts: with
  // the field filled (floating labels stay put), count the pixels that change by 3:1 or more when the field takes
  // keyboard focus, valid and invalid. The invalid change must be at least half the valid one and at least 100 px.
  async "error-focus"(pg) {
    const out = [];
    // the text field itself; a combobox button (select) only when there is no text field (phone's country button comes first)
    const F = `(document.querySelector(".copy :is(input:not([type=checkbox], [type=radio], [type=hidden], [type=file], [type=range], [type=submit], [type=button]), textarea, [contenteditable=true])") || document.querySelector(".copy [role=combobox]"))`;
    const box = async () => { const r = await pg.evaluate(`(() => { const b = document.querySelector(".copy").firstElementChild.getBoundingClientRect(); return [b.x, b.y, b.width, b.height]; })()`); return { x: Math.max(0, r[0] - 8), y: Math.max(0, r[1] - 8), width: r[2] + 16, height: r[3] + 16 }; };
    // a pattern script may re-validate the sample value on focus or blur (phone.js clears aria-invalid on a valid
    // number), so the invalid state is set again after the focus change and checked when the picture is taken
    const shoot = async (focus, invalid) => {
      if (focus) { await pg.key("Shift"); await pg.evaluate(`${F}.focus()`); } else await pg.evaluate(`document.activeElement && document.activeElement.blur()`);
      if (invalid) await pg.evaluate(`${F}.setAttribute("aria-invalid", "true")`);
      await sleep(120);
      if (invalid && !(await pg.evaluate(`${F}.getAttribute("aria-invalid") === "true"`))) throw new Error("aria-invalid was removed before the screenshot");
      return pg.shot(await box());
    };
    const changed = (a, z) => pg.evaluate(`(async () => { const ld = s => new Promise(r => { const i = new Image(); i.onload = () => r(i); i.src = "data:image/png;base64," + s; });
      const [A, Z] = await Promise.all([ld(${JSON.stringify(a)}), ld(${JSON.stringify(z)})]); const w = Math.min(A.width, Z.width), h = Math.min(A.height, Z.height);
      const c = document.createElement("canvas"); c.width = w; c.height = h; const x = c.getContext("2d");
      x.drawImage(A, 0, 0); const da = x.getImageData(0, 0, w, h).data; x.clearRect(0, 0, w, h); x.drawImage(Z, 0, 0); const dz = x.getImageData(0, 0, w, h).data;
      const L = (d, i) => [d[i], d[i + 1], d[i + 2]].map(v => { v /= 255; return v <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; }).reduce((s, v, k) => s + v * [.2126, .7152, .0722][k], 0);
      let n = 0; for (let i = 0; i < da.length; i += 4) { const p = L(da, i), q = L(dz, i); if ((Math.max(p, q) + .05) / (Math.min(p, q) + .05) >= 3) n++; } return n; })()`, true);
    for (const slug of ["input", "select", "tags", "phone", "datepicker", "time", "number", "form"]) for (const id of looksWith(slug, h => /<input(?![^>]*type="(checkbox|radio|hidden|file|range|submit|button)")|<textarea\b|role="combobox"/.test(h))) {
      await mount(pg, slug, id);
      await pg.evaluate(`(() => { const z = document.createElement("style"); z.textContent = "*, *::before, *::after { transition-duration: 0s !important; transition-delay: 0s !important; animation-duration: 0s !important; animation-delay: 0s !important; caret-color: transparent !important; }"; document.head.append(z);
        // a copy that ships open (select) draws its open state like focus: close it, so only focus changes
        document.querySelectorAll(".copy [aria-expanded=true]").forEach(t => { t.setAttribute("aria-expanded", "false"); const p = t.getAttribute("aria-controls") && document.getElementById(t.getAttribute("aria-controls")); if (p) p.hidden = true; });
        const f = ${F}; if ("value" in f && f.tagName !== "SELECT") f.value = f.type === "tel" ? "7700 900123" : f.type === "email" ? "ana@example.com" : f.type === "number" ? "12" : "Sample"; })()`);
      const v0 = await shoot(false), v1 = await shoot(true);
      const i0 = await shoot(false, true), i1 = await shoot(true, true);
      const valid = await changed(v0, v1), invalid = await changed(i0, i1);
      const pass = invalid >= 100 && invalid >= valid / 2;
      out.push({ look: `${slug}/${id}`, pass, detail: `focus changes ${invalid} px when invalid, ${valid} px when valid` + (valid < 100 ? " (weak even when valid)" : "") });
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

  // FG-13 (1.4.13, 2.5.8): a tooltip stays open while the pointer travels from its trigger onto the bubble, and Esc
  // closes it. A popover or coachmark (a dialog with buttons) opens on click, not hover, says so with aria-expanded,
  // closes from its button (focus back on the trigger) and on Esc, and its button is at least 24px.
  async "tip-reach"(pg) {
    const out = [];
    for (const id of Object.keys(data("tooltip").styles)) {
      await mount(pg, "tooltip", id);
      await pg.move(4, 4);
      const ok = await pg.evaluate(`(() => { document.getElementById("host").style.paddingTop = "200px"; document.getElementById("host").style.paddingLeft = "200px";
        const h = ${copy(0)}.firstElementChild; for (const e of [h, ...h.querySelectorAll("*")]) [...e.classList].filter(c => c.endsWith("--open")).forEach(c => e.classList.remove(c));
        const b = h.querySelector('[data-ug="tip"]'); if (!b) return false;
        const t = [...h.querySelectorAll("button, a[href], input, [tabindex]")].find(e => !b.contains(e)); if (!t) return false;
        if (b.getAttribute("role") === "dialog" && t.hasAttribute("aria-expanded")) t.setAttribute("aria-expanded", "false");
        window.__b = b; window.__t = t; return true; })()`);
      if (!ok) { out.push({ look: `tooltip/${id}`, pass: false, detail: "no bubble or trigger" }); continue; }
      await sleep(200);
      const vis = () => pg.evaluate(`(() => { const s = getComputedStyle(__b); return s.visibility === "visible" && +s.opacity > .5; })()`);
      const at = sel => pg.evaluate(`(() => { const r = ${sel}.getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; })()`);
      const dialog = await pg.evaluate(`__b.getAttribute("role") === "dialog"`);
      if (!dialog) {
        const [tx, ty] = await at("__t"); await pg.move(tx, ty); await sleep(500); const shown = await vis();
        const [bx, by] = await at("__b");
        for (let i = 1; i <= 12; i++) { await pg.move(tx + (bx - tx) * i / 12, ty + (by - ty) * i / 12); await sleep(16); }
        await sleep(400);
        const stays = await vis(), onIt = await pg.evaluate(`__b.contains(document.elementFromPoint(${bx}, ${by}))`);
        await pg.key("Escape"); await sleep(300); const esc = !(await vis());
        out.push({ look: `tooltip/${id}`, pass: shown && stays && onIt && esc, detail: `hover shows ${shown}; still open on the bubble ${stays} (pointer reaches it ${onIt}); Esc closes ${esc}` });
      } else {
        const [tx, ty] = await at("__t"); await pg.move(tx, ty); await sleep(500); const hoverOpens = await vis();
        await pg.click("__t"); await sleep(300);
        const opened = (await vis()) && (await pg.evaluate(`__t.getAttribute("aria-expanded")`)) === "true";
        const size = await pg.evaluate(`(() => { const r = __b.querySelector("button").getBoundingClientRect(); return [Math.round(r.width * 10) / 10, Math.round(r.height * 10) / 10]; })()`);
        await pg.click(`__b.querySelector("button")`); await sleep(300);
        const closed = !(await vis()) && (await pg.evaluate(`__t.getAttribute("aria-expanded") === "false" && document.activeElement === __t`));
        await pg.click("__t"); await sleep(300); await pg.key("Escape"); await sleep(300);
        const esc = !(await vis()) && (await pg.evaluate(`document.activeElement === __t`));
        const big = size[0] >= 24 && size[1] >= 24;
        out.push({ look: `tooltip/${id}`, pass: !hoverOpens && opened && closed && esc && big, detail: `hover opens ${hoverOpens}; click opens with aria-expanded ${opened}; its button closes, focus back ${closed}; Esc ${esc}; button ${size.join("x")}` });
      }
    }
    return out;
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
  // FG-15 (4.1.2, 1.3.1): structures say what they are. A tablist holds only tabs (and a close still works, by click and
  // Delete); a progress stepper is a list with aria-current, not radios; jelly tabs fit any count; a copied menu starts
  // closed; a menu holds only items; Add filter announces its menu; a multi-select tree says so; a reveal button has a
  // state; a meter's numbers match its words.
  // FG-22: a field's hint or message is never part of its name, and is linked with aria-describedby. Every look of
  // every component, from the copied HTML. Exempt: keyboard-shortcut footers (a hint holding <kbd>), and a --modifier
  // variant of a linked hint (Upload burst's "Ready" line, shown in its place once a file is chosen).
  async "field-hints"(pg) {
    await pg.goto(BASE + "_host/blank.html", 50);
    const out = [];
    for (const slug of COMPONENTS()) {
      const looks = Object.entries(data(slug).styles);
      const bad = await pg.evaluate(`(() => {
        const HINT = /__(hint|msg|error|help|note)(\\s|$)/, res = {};
        for (const [id, html] of ${JSON.stringify(looks.map(([id, s]) => [id, s.html]))}) {
          const d = document.createElement("div"); d.innerHTML = html;
          const ctrls = [...d.querySelectorAll("input, select, textarea")].filter(c => !/^(hidden|radio|checkbox)$/.test(c.type));
          if (!ctrls.length) continue;
          const linked = new Set([...d.querySelectorAll("[aria-describedby]")].flatMap(e => e.getAttribute("aria-describedby").split(/\\s+/)));
          const hints = [...d.querySelectorAll("[class]")].filter(h => HINT.test(h.className) && h.getAttribute("aria-hidden") !== "true" && !h.querySelector("kbd"));
          const isLinked = h => h.id && linked.has(h.id);
          const probs = [];
          for (const h of hints) {
            const cls = h.className.split(/\\s+/)[0];
            const lab = h.closest("label");
            if (lab && [...lab.querySelectorAll("input, select, textarea")].some(c => !c.hasAttribute("aria-labelledby") && !c.hasAttribute("aria-label")))
              probs.push(cls.split("__")[1] + " inside the label");
            const variant = h.className.split(/\\s+/).some(c => c.includes("--")) && hints.some(o => o !== h && isLinked(o));
            if (!isLinked(h) && !variant) probs.push(cls.split("__")[1] + " not linked");
          }
          if (probs.length) res[id] = probs.join(", ");
        }
        return res;
      })()`);
      for (const [id, why] of Object.entries(bad)) out.push({ look: `${slug}/${id}`, pass: false, detail: why });
    }
    if (!out.length) out.push({ look: "every look", pass: true, detail: "hints and messages are descriptions, not part of the name" });
    return out;
  },

  // FG-21: the spec says what the code does. An unavailable tab takes arrow focus (so its linked reason is read)
  // without being selected; sentences the code doesn't back are gone from the pages.
  async "spec-truth"(pg) {
    const out = [];
    for (const id of ["underline", "boxed"]) {
      const ok = await mountState(pg, "tabs", `.tabs-${id} [role="tab"][aria-disabled="true"]`);
      if (!ok) { out.push({ look: `tabs/${id}`, pass: false, detail: "no disabled-tab specimen" }); continue; }
      out.push(await pg.evaluate(`(() => {
        const list = document.querySelector('.copy [role="tablist"]'), tabs = [...list.querySelectorAll('[role="tab"]')];
        const dis = tabs.find(t => t.getAttribute("aria-disabled") === "true"), sel = tabs.find(t => t.getAttribute("aria-selected") === "true");
        sel.focus(); let n = 0;
        while (document.activeElement !== dis && n++ < tabs.length) document.activeElement.dispatchEvent(new KeyboardEvent("keydown", { key: "ArrowRight", bubbles: true }));
        const reached = document.activeElement === dis, notSel = dis.getAttribute("aria-selected") !== "true";
        const panel = document.getElementById(dis.getAttribute("aria-controls") || ""), shut = !panel || panel.hidden;
        const why = (dis.getAttribute("aria-describedby") || "").split(/\\s+/).map(i => document.getElementById(i)).filter(Boolean).map(e => e.textContent.trim()).join(" ");
        const still = tabs.filter(t => t.getAttribute("aria-selected") === "true").length === 1;
        return { look: "tabs/${id}", pass: reached && notSel && shut && !!why && still,
          detail: "arrows reach the unavailable tab " + reached + "; selected " + !notSel + "; its panel shown " + !shut + "; reason \\"" + why + "\\"" };
      })()`));
    }
    const gone = [["datepicker", "opens as a full-width sheet"], ["select", "Open upward"], ["select", "at least 44px tall at size L"], ["toggle", "further presses are ignored until it settles"]];
    for (const [slug, text] of gone) {
      const has = readFileSync(join(DOCS, slug, "index.html"), "utf8").includes(text);
      out.push({ look: `${slug} spec`, pass: !has, detail: has ? `still claims “${text}”` : `no “${text}”` });
    }
    return out;
  },

  // FG-20: VoiceOver (checked by hand, 2026-12-20) stays silent about a status line inside an aria-busy element. No
  // States page may draw one, and inline edit still ignores a second Enter while saving without marking its root busy.
  async "busy-status"(pg) {
    const out = [];
    await pg.goto(BASE + "_host/blank.html", 50);
    const comps = COMPONENTS();
    for (const slug of comps) {
      const n = await pg.evaluate(`(async () => {
        const doc = new DOMParser().parseFromString(await (await fetch("../${slug}/index.html")).text(), "text/html");
        return [...doc.querySelectorAll('[role=status],[role=alert],[aria-live]')].filter(el => el.parentElement && el.parentElement.closest('[aria-busy="true"]')).length;
      })()`, true);
      if (n) out.push({ look: `${slug} page`, pass: false, detail: `${n} status regions inside aria-busy` });
    }
    out.push({ look: "every page", pass: !out.length, detail: `${comps.length} pages scanned` });
    const id = looksWith("inline", h => /__edit/.test(h))[0];
    await mount(pg, "inline", id);
    out.push(await pg.evaluate(`(async () => {
      const r = ${copy(0)}.querySelector('[data-ug="inline"]'), c = r.classList[0];
      let saves = 0; r.addEventListener("inline:save", e => { saves++; e.preventDefault(); window.__done = e.detail.done; });
      r.querySelector("." + c + "__edit").click();
      await new Promise(ok => setTimeout(ok, 50));
      const f = r.querySelector("." + c + "__editor input, ." + c + "__editor textarea, ." + c + "__editor select");
      if (!f) return { look: "inline/${id}", pass: false, detail: "no field after Edit" };
      f.focus();
      for (let i = 0; i < 2; i++) f.dispatchEvent(new KeyboardEvent("keydown", { key: "Enter", ctrlKey: true, metaKey: true, bubbles: true }));
      await new Promise(ok => setTimeout(ok, 150));  /* say() writes the status line 60ms later */
      const st = r.querySelector("." + c + "__status").textContent.trim(), busyRoot = r.closest('[aria-busy="true"]') !== null;
      window.__done && window.__done();
      return { look: "inline/${id}", pass: saves === 1 && !busyRoot && /\\S/.test(st),
        detail: "saves " + saves + "; root busy " + busyRoot + "; status \\"" + st + "\\"" };
    })()`, true));
    return out;
  },

  // FG-24A: page weight. Edge cases and the anatomy are drawn in another look on demand by the component's renderer
  // (the one check.py holds to render()), not shipped as a prebuilt copy of every case in every look. Every page stays
  // under 3 MB, and picking a look still redraws every edge case and the anatomy, with unique ids.
  async "look-on-demand"(pg) {
    const out = [], MAX = 3e6, comps = COMPONENTS();
    await pg.goto(BASE + "_host/blank.html", 50);
    const heavy = [];
    for (const slug of comps) {
      const r = await pg.evaluate(`(async () => {
        const t = await (await fetch("../${slug}/index.html")).text();
        return { bytes: new TextEncoder().encode(t).length, tpl: (t.match(/<template data-look=/g) || []).length };
      })()`, true);
      if (r.bytes > MAX || r.tpl) heavy.push(`${slug} ${(r.bytes / 1e6).toFixed(2)} MB, ${r.tpl} look templates`);
    }
    out.push({ look: "every page", pass: !heavy.length, detail: heavy.length ? heavy.slice(0, 6).join("; ") + (heavy.length > 6 ? ` (+${heavy.length - 6})` : "") : `${comps.length} pages under 3 MB, no look templates` });
    for (const slug of comps) {
      await pg.goto(BASE + slug + "/index.html", 300);
      out.push(await pg.evaluate(`(async () => {
        const pick = document.querySelector("[data-edge-look]"), anat = document.querySelector(".anat__demo");
        if (!pick) return { look: "${slug}", pass: true, detail: "no edge cases" };
        const looks = [...pick.options].map(o => o.value), bad = [];
        for (const look of [looks[looks.length - 1], looks[0]]) {
          pick.value = look; pick.dispatchEvent(new Event("change"));
          const base = anat ? anat.dataset.base : "";
          document.querySelectorAll(".edges > li.edge .edge__demo").forEach(cv => {
            const sp = cv.querySelector(".specimen");
            if (!sp || !sp.children.length) bad.push(look + ": " + cv.closest("li").id + " empty");
            else if (base && !sp.querySelector("." + base + look)) bad.push(look + ": " + cv.closest("li").id + " not in this look");
          });
          if (anat && window.UG && UG.anat) {
            UG.anat(look === anat.dataset.look ? "" : look);
            const sp = anat.querySelector(".specimen");
            if (!sp || !sp.querySelector("." + base + look)) bad.push(look + ": anatomy not in this look");
          }
          const seen = {}, dup = [];
          document.querySelectorAll("[id]").forEach(el => { if (seen[el.id]) dup.push(el.id); seen[el.id] = 1; });
          if (dup.length) bad.push(look + ": duplicate ids " + dup.slice(0, 3).join(", "));
          const lost = [];  /* a redrawn demo's references still reach their targets (a Select chip's data-option, say) */
          document.querySelectorAll(".edges .specimen [for], .edges .specimen [aria-controls], .edges .specimen [data-option], .anat__demo [for], .anat__demo [aria-controls], .anat__demo [data-option]").forEach(el => {
            ["for", "aria-controls", "data-option"].forEach(a => { const v = el.getAttribute(a); if (v && v.split(" ").some(i => !document.getElementById(i))) lost.push(a + "=" + v); });
          });
          if (lost.length) bad.push(look + ": references with no target " + lost.slice(0, 3).join(", "));
        }
        return { look: "${slug}", pass: !bad.length, detail: bad.length ? bad.slice(0, 3).join("; ") : looks.length + " looks; edges and anatomy follow the pick" };
      })()`, true));
    }
    return out;
  },

  // FG-24B: States shows one look at a time, picked like Edge cases, so the heaviest pages stay under 2 MB. The sweep
  // sets window.__ugAllStates and gets every look's row, so it still measures every look in every state.
  async "states-on-demand"(pg, b) {
    const out = [], MAX = 2e6, comps = COMPONENTS(), heavy = [];
    await pg.goto(BASE + "_host/blank.html", 50);
    for (const slug of comps) {
      const bytes = await pg.evaluate(`(async () => new TextEncoder().encode(await (await fetch("../${slug}/index.html")).text()).length)()`, true);
      if (bytes > MAX) heavy.push(`${slug} ${(bytes / 1e6).toFixed(2)} MB`);
    }
    out.push({ look: "every page", pass: !heavy.length, detail: heavy.length ? heavy.join("; ") : `${comps.length} pages at 2 MB or less` });
    const plain = await b.page({ w: 1280, h: 900, allStates: false });
    try {
      for (const slug of comps) {
        // a visitor's page: one row, the picker lists every core look, and each pick draws a whole row in that look
        await plain.goto(BASE + slug + "/index.html#states", 300);  // its tab, or nothing in it has a size
        out.push(await plain.evaluate(`(async () => {
          const mx = document.querySelector("#states .matrix table"); if (!mx) return { look: "${slug}", pass: true, detail: "no states" };
          const pick = document.querySelector("[data-state-look]"), I = UG.inspect, want = Object.keys(I.states).length, bad = [];
          const anat = document.querySelector(".anat__demo"), base = anat ? anat.dataset.base : "";
          const ids = I.model.looks.map(L => L.id), names = Object.fromEntries(ids.map(id => [id, (I.looks[id] || {}).name]));
          if (!pick) return { look: "${slug}", pass: false, detail: "no look picker in States" };
          if ([...pick.options].map(o => o.value).join() !== ids.join()) bad.push("picker looks " + [...pick.options].map(o => o.value).join() + " vs " + ids.join());
          if (mx.tBodies[0].rows.length !== 1) bad.push(mx.tBodies[0].rows.length + " rows on load, not 1");
          // a drawn row behaves as the shipped one: its scripts set it up the same (a toolbar folds into More), so it shows as many controls
          const shown = row => [...row.cells].slice(1).map(td => [...td.querySelectorAll("button, a[href], input, select, [role=tab]")].filter(e => { const r = e.getBoundingClientRect(); return r.width > 1 && r.height > 1 && getComputedStyle(e).visibility !== "hidden"; }).length).join();
          const shipped = shown(mx.tBodies[0].rows[0]);
          for (const look of [ids[ids.length - 1], ids[0]]) {
            pick.value = look; pick.dispatchEvent(new Event("change"));
            const rows = mx.tBodies[0].rows, row = rows[0];
            if (rows.length !== 1) bad.push(look + ": " + rows.length + " rows");
            if (row.cells[0].textContent.trim() !== names[look]) bad.push(look + ": row says " + row.cells[0].textContent.trim());
            if (row.cells.length - 1 !== want) bad.push(look + ": " + (row.cells.length - 1) + " cells, not " + want);
            if (look === ids[0]) { await new Promise(r => setTimeout(r, 100)); const now = shown(row); if (now !== shipped) bad.push(look + ": drawn row shows " + now + " controls, shipped " + shipped); }
            [...row.cells].slice(1).forEach((td, i) => { const sp = td.querySelector(".specimen");
              if (!sp || !sp.children.length) bad.push(look + ": cell " + i + " empty");
              else if (base && !sp.querySelector("." + base + look)) bad.push(look + ": cell " + i + " not in this look"); });
            const seen = {}, dup = []; document.querySelectorAll("[id]").forEach(el => { if (seen[el.id]) dup.push(el.id); seen[el.id] = 1; });
            if (dup.length) bad.push(look + ": duplicate ids " + dup.slice(0, 3).join(", "));
            const lost = []; mx.querySelectorAll("[for], [aria-controls], [aria-labelledby], [aria-describedby], [data-option]").forEach(el => {
              ["for", "aria-controls", "aria-labelledby", "aria-describedby", "data-option"].forEach(a => { const v = el.getAttribute(a); if (v && v.split(" ").some(i => !document.getElementById(i))) lost.push(a + "=" + v); }); });
            if (lost.length) bad.push(look + ": references with no target " + lost.slice(0, 3).join(", "));
          }
          return { look: "${slug}", pass: !bad.length, detail: bad.length ? bad.slice(0, 3).join("; ") : ids.length + " looks, one row, each pick draws " + want + " states" };
        })()`, true));
        // the sweep's page: every core look has its row
        await pg.goto(BASE + slug + "/index.html", 300);
        const all = await pg.evaluate(`(() => { const mx = document.querySelector("#states .matrix table"); if (!mx) return null;
          return { rows: [...mx.tBodies[0].rows].map(r => r.cells[0].textContent.trim()).join("|"), want: UG.inspect.model.looks.map(L => (UG.inspect.looks[L.id] || {}).name).join("|") }; })()`);
        if (all && all.rows !== all.want) out.push({ look: slug + " (sweep)", pass: false, detail: "rows " + all.rows + " vs " + all.want });
      }
    } finally { await plain.close(); }
    return out;
  },

  // FG-24B step 2: edge case demos ship empty and are drawn as they come near the screen, in the picked look. A link to an
  // edge case draws them all first, so nothing above it moves; the sweep's page (window.__ugAllStates) has them all drawn.
  async "edges-near-screen"(pg, b) {
    const out = [], comps = SLUGS(), NODES = 12000, nodes = [];
    const plain = await b.page({ w: 1280, h: 900, allStates: false });
    try {
      for (const slug of comps) {
        await plain.goto(BASE + slug + "/index.html#edges", 300);  // its tab: a demo is drawn when it comes near the screen
        const r = await plain.evaluate(`(async () => {
          const lis = [...document.querySelectorAll(".edges > li.edge[id^='edge-']")], n = document.getElementsByTagName("*").length;
          if (!lis.length) return { look: "${slug}", pass: true, detail: "no edge cases", n };
          const empty = cv => !cv.querySelector(".specimen").children.length, bad = [];
          const pend = lis.filter(li => empty(li.querySelector(".edge__demo")));
          if (!pend.length) bad.push("every demo drawn on load");
          const pick = document.querySelector("[data-edge-look]"), anat = document.querySelector(".anat__demo"), base = anat ? anat.dataset.base : "";
          if (pick) { pick.value = pick.options[pick.options.length - 1].value; pick.dispatchEvent(new Event("change")); }
          const look = pick ? pick.value : "";
          for (const li of lis) { li.scrollIntoView({ block: "center" }); await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))); await new Promise(r => setTimeout(r, 30)); }
          lis.forEach(li => { const sp = li.querySelector(".edge__demo .specimen");
            if (!sp.children.length) bad.push(li.id + " not drawn when on screen");
            else if (base && look && !sp.querySelector("." + base + look)) bad.push(li.id + " not in the picked look"); });
          const seen = {}, dup = []; document.querySelectorAll("[id]").forEach(el => { if (seen[el.id]) dup.push(el.id); seen[el.id] = 1; });
          if (dup.length) bad.push("duplicate ids " + dup.slice(0, 3).join(", "));
          return { look: "${slug}", pass: !bad.length, detail: bad.length ? bad.slice(0, 3).join("; ") : pend.length + " of " + lis.length + " demos waited; each drawn on screen in " + (look || "the first look"), n };
        })()`, true);
        nodes.push([slug, r.n]); delete r.n; out.push(r);
        // a link to the last edge case: everything above it is drawn before the page lands there
        const last = await plain.evaluate(`(() => { const l = [...document.querySelectorAll(".edges > li.edge[id^='edge-']")].pop(); return l ? l.id : ""; })()`);
        if (last) {
          await plain.goto(BASE + "_host/blank.html", 0);  // opened afresh, as from a shared link; a hash change alone loads nothing and waits 20 s
          await plain.goto(BASE + slug + "/index.html#" + last, 300);
          const left = await plain.evaluate(`[...document.querySelectorAll(".edges > li.edge[id^='edge-'] .edge__demo .specimen")].filter(s => !s.children.length).length`);
          if (left) out.push({ look: slug + " #" + last, pass: false, detail: left + " demos still empty after a link to an edge case" });
        }
      }
    } finally { await plain.close(); }
    const heavy = nodes.filter(([, n]) => n > NODES).sort((a, b) => b[1] - a[1]);
    const k = nodes.find(([s]) => s === "kanban");
    if (k || !A.slugs && !COMPONENTS().filter(s => !comps.includes(s)).includes("kanban")) out.push({ look: "kanban nodes", pass: !!k && k[1] <= NODES, detail: (k ? k[1] : "?") + " elements on load (target " + NODES + "); over it: " + (heavy.map(([s, n]) => s + " " + n).join(", ") || "none") });
    // the sweep's page: every demo drawn
    await pg.goto(BASE + "kanban/index.html", 300);
    const sw = await pg.evaluate(`[...document.querySelectorAll(".edges > li.edge[id^='edge-'] .edge__demo .specimen")].filter(s => !s.children.length).length`);
    out.push({ look: "kanban (sweep)", pass: sw === 0, detail: sw + " empty demos on the sweep's page" });
    return out;
  },

  // 0.48.0: Styles, States, Edge cases and Guidelines are tabs. One panel shows at a time; the hash, the arrow keys, Back and a
  // link into a panel all land on the right one, and a new panel starts at its top.
  async "page-tabs"(pg, b) {
    const out = [], plain = await b.page({ w: 1280, h: 900, allStates: false });
    const see = `(() => { const on = e => !!e && e.getClientRects().length > 0, T = [...document.querySelectorAll("[data-jump] [role=tab]")];
      return { shown: ["looks", "states", "edges", "guidelines"].filter(i => on(document.getElementById(i))).join(), sel: T.filter(t => t.getAttribute("aria-selected") === "true").map(t => t.dataset.tab).join(),
        stops: T.filter(t => t.tabIndex === 0).length, focus: document.activeElement.dataset ? document.activeElement.dataset.tab || "" : "", panels: T.every(t => { const p = document.getElementById(t.getAttribute("aria-controls")); return p && p.getAttribute("role") === "tabpanel" && p.getAttribute("aria-labelledby") === t.id; }) }; })()`;
    const at = async want => { const r = await plain.evaluate(see); return r.shown === want && r.sel === want && r.stops === 1 && r.panels ? "" : want + ": " + JSON.stringify(r); };
    try {
      for (const slug of SLUGS()) {
        const bad = [], note = v => { if (v) bad.push(v); };
        await plain.goto(BASE + slug + "/index.html", 200); note(await at("looks"));
        await plain.evaluate(`document.querySelector('[data-jump] [data-tab="looks"]').focus()`);
        for (const t of ["states", "edges", "guidelines", "looks"]) {
          await plain.evaluate(`document.activeElement.dispatchEvent(new KeyboardEvent("keydown", { key: "ArrowRight", bubbles: true, cancelable: true }))`);
          note(await at(t)); if (await plain.evaluate("document.activeElement.dataset.tab") !== t) bad.push("focus not on " + t);
        }
        const down = await plain.evaluate(`(async () => { scrollTo(0, document.documentElement.scrollHeight); document.querySelector('[data-jump] [data-tab="guidelines"]').click(); await new Promise(r => requestAnimationFrame(r));
          const p = document.getElementById("guidelines").getBoundingClientRect().top, bar = document.querySelector("[data-tabsbar]").getBoundingClientRect().bottom; return Math.round(p - bar); })()`, true);
        if (down < -2 || down > 80) bad.push("Guidelines starts " + down + "px from the tabs"); note(await at("guidelines"));
        await plain.evaluate(`(async () => { history.back(); await new Promise(r => setTimeout(r, 150)); })()`, true); note(await at("looks"));
        const inner = await plain.evaluate(`(async () => { const l = document.querySelector(".edges > li.edge[id^='edge-']"); if (!l) return ""; location.hash = l.id; await new Promise(r => setTimeout(r, 100)); const r = l.getBoundingClientRect(); return r.height && r.top < innerHeight ? "ok" : "not in view"; })()`, true);
        if (inner) { note(await at("edges")); if (inner !== "ok") bad.push("a link to an edge case: " + inner); }
        out.push({ look: slug, pass: !bad.length, detail: bad.length ? bad.slice(0, 2).join("; ") : "4 tabs, arrows, Back and links land right" });
      }
    } finally { await plain.close(); }
    return out;
  },

  // 0.49.3: the open style's tools. The toolbar is one row on a desktop, the settings are tabs with one panel showing, Text is
  // there only when the style has words, every format in More draws code and takes the focus, Esc closes a menu and not the
  // style, and on a phone no menu leaves the screen. Asked of a look with a model and of a fixed style.
  async "inspector-tools"(pg, b) {
    const out = [], wide = await b.page({ w: 1440, h: 900, allStates: false }), phone = await b.page({ w: 320, h: 700, allStates: false });
    const open = `const W = ms => new Promise(r => setTimeout(r, ms)), I = UG.inspect, q = s => document.querySelector(s), qa = s => [...document.querySelectorAll(s)], on = e => !!e && e.getClientRects().length > 0;
      const key = (el, k) => el.dispatchEvent(new KeyboardEvent("keydown", { key: k, bubbles: true, cancelable: true }));
      const L = Object.keys(I.looks || {}).filter(id => !(I.free || {})[id])[0], F = Object.keys(I.free || {})[0], ids = [L && "look-" + L, F && "style-" + F].filter(Boolean), bad = [];`;
    try {
      for (const slug of SLUGS()) {
        await wide.goto(BASE + slug + "/index.html", 150);
        const a = await wide.evaluate(`(async () => { ${open}
          for (const id of ids) { location.hash = id; await W(120); const no = t => bad.push(id + ": " + t);
            if (!on(q("[data-insp]"))) { no("did not open"); continue; }
            const bar = q(".insp__bar"), br = bar.getBoundingClientRect(); if (br.height > 66) no("toolbar is " + Math.round(br.height) + "px tall");
            if (qa(".insp__bar *").some(e => on(e) && !e.closest(".imenu__pop") && e.getBoundingClientRect().right > br.right + 1)) no("toolbar runs past its edge");
            q('[data-ptab="setup"]').click(); q('[data-ptab="setup"]').focus();
            const T = qa("[data-ptab]").filter(on), words = !q("[data-insp-text]").hidden;
            if (T.some(t => t.dataset.ptab === "text") !== words) no("Text tab and the style's words disagree");
            for (let i = 0; i < T.length; i++) { const P = qa("[data-pp]").filter(on), t = T[i];
              if (P.length !== 1 || P[0].id !== t.getAttribute("aria-controls") || t.getAttribute("aria-selected") !== "true" || document.activeElement !== t) no(t.dataset.ptab + " tab shows " + P.map(p => p.dataset.pp).join());
              else if (P[0].getBoundingClientRect().height < 60) no(t.dataset.ptab + " panel is empty");
              key(t, "ArrowRight"); }
            if (document.activeElement !== T[0]) no("the arrows don't come round to Setup");
            const more = q(".insp__codebar .imenu");
            for (const p of qa("[data-lang-pick]")) { more.open = true; p.focus(); p.click(); const k = p.dataset.langPick, sel = qa(".insp__tabs [role=tab][aria-selected=true]");
              if (more.open || sel.length !== 1 || sel[0].dataset.lang !== k || !on(sel[0]) || document.activeElement !== sel[0] || !q("[data-insp-code]").textContent.trim() || qa(".insp__tabs [role=tab]").filter(on).length !== 5) no("More, " + k); }
            for (const m of qa("[data-insp] .imenu")) { m.open = true; const s = m.querySelector("summary"), c = m.querySelector("button, select"); c.focus(); key(c, "Escape");
              if (m.open || document.activeElement !== s || !on(q("[data-insp]"))) no("Esc in " + s.textContent.trim()); }
          } return bad; })()`, true);
        await phone.goto(BASE + slug + "/index.html", 150);
        const c = await phone.evaluate(`(async () => { ${open}
          for (const id of ids.concat(Object.keys(I.free || {}).slice(1).map(f => "style-" + f))) { location.hash = id; await W(40);
            for (const m of qa("[data-insp] .imenu")) { m.open = true; const r = m.querySelector(".imenu__pop").getBoundingClientRect(); if (r.left < 0 || r.right > innerWidth || !r.width) bad.push(id + ": a menu leaves the phone's screen"); m.open = false; }
            const h = q(".insp__view").getBoundingClientRect().height; if (h > 50) bad.push(id + ": the phone toolbar is " + Math.round(h) + "px, more than one row"); const rp = q(".insp__bar .act--replay"), nm = q(".insp__bar .insp__name"); if (on(rp) && on(nm)) { const A = rp.getBoundingClientRect(), R = document.createRange(); R.selectNodeContents(nm); const B = R.getBoundingClientRect(); if (A.left < B.right && B.left < A.right && A.top < B.bottom && B.top < A.bottom) bad.push(id + ": Replay covers the name"); }
            if (document.documentElement.scrollWidth > innerWidth) bad.push(id + ": the phone page scrolls sideways"); } return bad; })()`, true);
        const bad = [...(a || ["no answer"]), ...(c || ["no answer on the phone"])];
        out.push({ look: slug, pass: !bad.length, detail: bad.length ? bad.length + ": " + bad.slice(0, 3).join("; ") : "toolbar, 4 tabs, 8 formats, 3 menus" });
      }
    } finally { await wide.close(); await phone.close(); }
    return out;
  },

  // 0.48.0: with reduced motion asked for, no part of a copied look slides, grows, turns or runs an animation (colours may still
  // fade where a look's own rule keeps that). The browser is asked, not the text: a rule that loses to a more specific state
  // passes a search for "prefers-reduced-motion" and still moves. MEANT: the movement shows how long to hold.
  async "reduced-motion-rule"(pg0, b) {
    const MEANT = ["button/hold-confirm", "button/hold-ring"], out = [], pg = await b.page({ w: 1280, h: 900, reduce: true });
    try {
      for (const slug of SLUGS()) {
        const looks = Object.entries(data(slug).styles).filter(([id]) => !MEANT.includes(slug + "/" + id));
        await pg.goto(BASE + "_host/blank.html", 30);
        const bad = await pg.evaluate(`(() => { const o = [], host = document.getElementById("host"), st = document.createElement("style"); document.head.append(st);
          const names = () => { const n = new Set(), walk = l => { for (const r of l) { if (r.type === CSSRule.KEYFRAMES_RULE) n.add(r.name); else if (r.cssRules) walk(r.cssRules); } }; walk(st.sheet.cssRules); return n; };
          for (const [id, html, css] of ${JSON.stringify(looks.map(([id, s]) => [id, s.html, s.css]))}) { st.textContent = css; host.innerHTML = html; const frames = names(), hit = new Set();
            for (const e of host.querySelectorAll("*")) { if (!e.getClientRects().length) continue;
              for (const p of [null, "::before", "::after"]) { const c = getComputedStyle(e, p); if (c.display === "none" || p && c.content === "none") continue;
                const D = c.transitionDuration.split(", ").map(parseFloat), me = (e.className.baseVal ?? e.className) + (p || "");
                c.transitionProperty.split(", ").forEach((q, i) => { if (D[i % D.length] > 0 && /^(all|translate|transform|scale|rotate|width|height|clip-path|left|right|top|bottom|inset|margin|grid-template|max-height|border-radius|background-position|background-size|stroke-dash)/.test(q)) hit.add(me + " " + q); });
                if (frames.has(c.animationName) && parseFloat(c.animationDuration) > 0) hit.add(me + " " + c.animationName); } }
            if (hit.size) o.push(id + ": " + [...hit].slice(0, 2).join(", ")); }
          return o; })()`);
        out.push({ look: slug, pass: !bad.length, detail: bad.length ? "still moves: " + bad.slice(0, 3).join("; ") : looks.length + " looks stay still" });
      }
    } finally { await pg.close(); }
    return out;
  },

  // 0.49.1: a button's words stay readable (4.5:1) while it is hovered and while it is pressed, in light and dark, in every tone.
  // A general `.x__btn:hover` that outranks `.x__btn--primary` leaves white words on a pale fill, and black mixed into a fill
  // that carries dark words does the same in dark mode; neither shows at rest. The browser holds the state (forcePseudoState).
  // Left out, because their own colour is not what is behind the words: a fill drawn by ::before or ::after, an image, a
  // see-through colour. Disabled controls are exempt in WCAG.
  async "pressed-contrast"(pg0, b) {
    const out = [], lin = v => (v /= 255) <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4, L = c => .2126 * lin(c[0]) + .7152 * lin(c[1]) + .0722 * lin(c[2]);
    const ratio = (a, z) => { const [x, y] = [L(a), L(z)].sort((p, q) => q - p); return (x + .05) / (y + .05); }, bad = {}, seen = {};
    for (const theme of String(A.themes || "light,dark").split(",")) {
      const pg = await b.page({ w: 1280, h: 900, theme });
      try {
        await pg.S("DOM.enable"); await pg.S("CSS.enable");
        for (const slug of SLUGS()) {
          await pg.goto(BASE + "_host/blank.html", 30);
          await pg.evaluate(`(() => { document.documentElement.classList.toggle("dark", ${theme === "dark"}); const st = document.createElement("style"); st.id = "pc"; document.head.append(st);
            const v = document.createElement("canvas").getContext("2d", { willReadFrequently: true }), px = x => { v.clearRect(0, 0, 1, 1); v.fillStyle = x; v.fillRect(0, 0, 1, 1); return [...v.getImageData(0, 0, 1, 1).data]; };
            window.__pc = i => { const e = document.querySelector('[data-pc="' + i + '"]'), c = getComputedStyle(e), over = ["::before", "::after"].some(p => { const q = getComputedStyle(e, p); return q.content !== "none" && q.display !== "none" && (q.backgroundImage !== "none" || px(q.backgroundColor)[3] > 0) && q.position === "absolute" && parseFloat(q.width) >= e.clientWidth * .9 && parseFloat(q.height) >= e.clientHeight * .9; });
              // the words may sit in a child: its ink on the control's fill, unless something between them paints its own
              const w = document.createTreeWalker(e, 4); let t = null, own = false; while (w.nextNode()) { const q = w.currentNode.parentElement; if (w.currentNode.data.trim() && q.getClientRects().length && q.offsetWidth > 1 && getComputedStyle(q).opacity === "1") { t = q; break; } }
              for (let q = t; q && q !== e; q = q.parentElement) { const z = getComputedStyle(q); if (z.backgroundImage !== "none" || px(z.backgroundColor)[3] > 0) own = true; }
              return { fg: px(getComputedStyle(t || e).color), bg: px(c.backgroundColor), skip: !t || own || over || c.backgroundImage !== "none", cls: String(e.className).split(" ").pop(), text: e.textContent.trim().replace(/\\s+/g, " ").slice(0, 24) }; }; })()`);
          bad[slug] ??= []; seen[slug] ??= 0;
          for (const [id, s] of Object.entries(data(slug).styles)) {
            const root = (s.html.match(/class="([\w-]+)/) || [])[1] || "", tones = root && s.css.includes(`.${root}--danger `) ? ["", "tone"] : [""];
            for (const tone of tones) {
              const n = await pg.evaluate(`(() => { document.getElementById("pc").textContent = ${JSON.stringify(s.css)} + " *, *::before, *::after { transition: none !important; animation: none !important }";
                const h = document.getElementById("host"), kinds = new Set(); h.innerHTML = ${JSON.stringify(s.html)}; ${tone ? `h.querySelector(".${root}").classList.toggle("${root}--danger");` : ""}
                h.querySelectorAll("dialog").forEach(e => e.setAttribute("open", "")); h.querySelectorAll("[popover]").forEach(e => e.removeAttribute("popover")); let i = 0;
                h.querySelectorAll("button:not(:disabled):not([aria-disabled='true']), a[href]:not([aria-disabled='true'])").forEach(e => { if (!e.getClientRects().length || !e.textContent.trim()) return;
                  const k = e.className + ["aria-current", "aria-pressed", "aria-selected", "aria-checked"].map(a => e.getAttribute(a)).join(); if (kinds.has(k)) return; kinds.add(k); e.setAttribute("data-pc", i++); }); return i; })()`);
              if (!n) continue;
              const { result: { root: doc } } = await pg.S("DOM.getDocument", { depth: 0 });
              for (let i = 0; i < n; i++) {
                const { result: { nodeId } } = await pg.S("DOM.querySelector", { nodeId: doc.nodeId, selector: `[data-pc="${i}"]` });
                for (const f of [["hover"], ["active"], ["hover", "active"]]) {
                  await pg.S("CSS.forcePseudoState", { nodeId, forcedPseudoClasses: f }); const c = await pg.evaluate(`__pc(${i})`);
                  if (c.skip || c.bg[3] < 255 || c.fg[3] < 255) continue;
                  seen[slug]++; const r = ratio(c.fg, c.bg); if (r < 4.5) bad[slug].push(`${id} .${c.cls} "${c.text}" ${theme} ${f.join("+")} ${r.toFixed(2)}`);
                }
                await pg.S("CSS.forcePseudoState", { nodeId, forcedPseudoClasses: [] });
              }
            }
          }
        }
      } finally { await pg.close(); }
    }
    for (const slug of SLUGS()) out.push({ look: slug, pass: !bad[slug].length, detail: bad[slug].length ? bad[slug].length + " under 4.5: " + bad[slug].slice(0, 6).join("; ") : seen[slug] + " states measured" });
    return out;
  },

  // FG-26: pattern scripts on a host page. A gallery script must not search the whole page each time the host app adds
  // something, must still set up a component the app adds later, and must leave keys and values to what owns them.
  async "script-robustness"(pg) {
    const out = [];
    const spec = async (slug, sel) => `(async () => {
      const doc = new DOMParser().parseFromString(await (await fetch("../${slug}/index.html")).text(), "text/html");
      const hit = doc.querySelector(${JSON.stringify(sel)}); return (hit.closest(".specimen") || hit.parentElement).innerHTML;
    })()`;
    // the component, its styles and its script on a blank page, with document-wide searches and observer callbacks counted
    async function stage(slug, htmlExpr) {
      const d = data(slug);
      await pg.goto(BASE + "_host/blank.html", 50);
      await pg.evaluate(`(async () => {
        window.__q = 0; window.__cb = 0; window.__count = false;
        const qsa = Document.prototype.querySelectorAll;
        Document.prototype.querySelectorAll = function (s) { if (window.__count && this === document) window.__q++; return qsa.call(this, s); };
        const MO = window.MutationObserver;
        window.MutationObserver = class extends MO { constructor(f) { super((l, o) => { if (window.__count) window.__cb++; f(l, o); }); } };
        window.__html = await ${htmlExpr};
        await new Promise(ok => { const l = document.createElement("link"); l.rel = "stylesheet"; l.href = "../${slug}/styles.css"; l.onload = ok; l.onerror = ok; document.head.append(l); });
        const c = document.createElement("div"); c.className = "copy"; c.innerHTML = window.__html; document.getElementById("host").append(c);
        await new Promise((ok, no) => { const sc = document.createElement("script"); sc.src = "../assets/js/patterns/${d.script}"; sc.onload = ok; sc.onerror = no; document.body.append(sc); });
      })()`, true);
      await sleep(150);
    }
    const busyHost = `(async () => {
      window.__count = true;
      for (let i = 0; i < 30; i++) { const x = document.createElement("div"); x.innerHTML = "<span>row " + i + "</span>"; document.body.append(x); await new Promise(ok => setTimeout(ok, 0)); }
      await new Promise(ok => setTimeout(ok, 50)); window.__count = false;
      return { q: window.__q, cb: window.__cb };
    })()`;
    const later = `(async () => {
      const c = document.createElement("div"); c.className = "copy late"; c.innerHTML = window.__html; document.getElementById("host").append(c);
      await new Promise(ok => setTimeout(ok, 50)); return c;
    })()`;
    const apple = await pg.evaluate(`/mac|iphone|ipad|ipod/i.test((navigator.userAgentData && navigator.userAgentData.platform) || navigator.platform || "")`);

    const hosts = [
      ["checkbox", await spec("checkbox", 'input[data-ug="all"]'),
        `(() => { const a = document.querySelector('.late input[data-ug="all"]'), box = [...a.closest("fieldset").querySelectorAll('input[type="checkbox"]:not([data-ug="all"])')].filter(i => !i.disabled);
          const n = box.filter(i => i.checked).length; return { ok: !a.hasAttribute("data-mixed") && a.indeterminate === (n > 0 && n < box.length), what: "Select all synced " + !a.hasAttribute("data-mixed") }; })()`],
      ["permissions", `Promise.resolve(${JSON.stringify(data("permissions").styles.ruled.html)})`,
        `(() => { const a = [...document.querySelectorAll('.late input[data-ug="perm-all"]')]; return { ok: a.length > 0 && a.every(x => !x.hasAttribute("data-mixed")), what: a.length + " Select all boxes synced " + a.every(x => !x.hasAttribute("data-mixed")) }; })()`],
      ["appbar", `Promise.resolve(${JSON.stringify(data("appbar").styles.quiet.html)})`,
        `(() => { const b = document.querySelector('.late [aria-keyshortcuts]'); const want = ${apple} ? "Meta+K" : "Control+K"; return { ok: !!b && b.getAttribute("aria-keyshortcuts") === want, what: "shortcut " + (b && b.getAttribute("aria-keyshortcuts")) + " (want " + want + ")" }; })()`],
      ["form", `Promise.resolve(${JSON.stringify(data("form").styles.classic.html)})`,
        `(async () => { const f = document.querySelector('.late form'); f.addEventListener("submit", e => e.preventDefault()); f.requestSubmit ? f.dispatchEvent(new SubmitEvent("submit", { bubbles: true, cancelable: true })) : 0;
          await new Promise(ok => setTimeout(ok, 30)); const s = document.createElement("div"); s.setAttribute("data-ug", "form-summary"); s.tabIndex = -1; s.textContent = "Fix 1 error"; f.prepend(s);
          await new Promise(ok => setTimeout(ok, 50)); return { ok: document.activeElement === s, what: "summary shown after submit focused " + (document.activeElement === s) }; })()`],
    ];
    for (const [slug, html, check] of hosts) {
      await stage(slug, html);
      const cost = await pg.evaluate(busyHost, true);
      await pg.evaluate(later, true);
      const late = await pg.evaluate(check, true);
      const idle = slug === "form" ? cost.cb === 0 : true;
      out.push({ look: `${slug}.js`, pass: cost.q === 0 && idle && late.ok,
        detail: `30 host changes: ${cost.q} whole-page searches, ${cost.cb} observer calls; added later: ${late.what}` });
    }

    // palette: ⌘K typed in a text field stays with the field, unless the palette opts in
    await stage("palette", `Promise.resolve(${JSON.stringify(data("palette").styles.classic.html)})`);
    out.push(await pg.evaluate(`(async () => {
      const d = document.querySelector('dialog[data-ug="palette"]'); if (d.open) d.close();
      const f = document.createElement("textarea"); document.body.append(f); f.focus();
      const press = t => t.dispatchEvent(new KeyboardEvent("keydown", { key: "k", metaKey: true, ctrlKey: false, bubbles: true, cancelable: true }));
      const kept = press(f), inField = d.open;
      if (d.open) d.close(); d.setAttribute("data-keys", "anywhere"); press(f); const optIn = d.open; d.close(); d.removeAttribute("data-keys");
      document.body.focus(); press(document.body); const outside = d.open; d.close();
      return { look: "palette.js", pass: !inField && kept && optIn && outside,
        detail: "in a field: opened " + inField + "; opted in: opened " + optIn + "; elsewhere: opened " + outside };
    })()`, true));

    // slider: the sign and the decimals stay out of the thousands grouping
    await stage("slider", `Promise.resolve(${JSON.stringify(data("slider").styles.accent.html)})`);
    out.push(await pg.evaluate(`(() => {
      const r = document.querySelector('[data-ug="slider"]'), i = r.querySelector('input[type="range"]');
      r.setAttribute("data-format", "{v}"); i.min = "-5000"; i.max = "5000"; i.step = "0.5";
      const got = ["-123", "1234.5", "-1234", "4321"].map(v => { i.value = v; i.dispatchEvent(new Event("input", { bubbles: true })); return i.getAttribute("aria-valuetext"); });
      const want = ["-123", "1,234.5", "-1,234", "4,321"];
      return { look: "slider.js", pass: got.join("|") === want.join("|"), detail: "got " + got.join(" ") + "; want " + want.join(" ") };
    })()`));

    // calendar: a grid redrawn inside the same root and wired again answers the arrow keys
    await stage("calendar", `Promise.resolve(${JSON.stringify(data("calendar").styles.ruled.html)})`);
    out.push(await pg.evaluate(`(() => {
      const root = document.querySelector('[data-ug="calendar"]'), g = root.querySelector('[role="grid"]');
      g.replaceWith(g.cloneNode(true)); window.UGCalendar.wire(root);
      const ds = [...root.querySelectorAll('[role="grid"] button[data-date]')], a = ds.find(b => b.tabIndex === 0) || ds[0];
      a.focus(); a.dispatchEvent(new KeyboardEvent("keydown", { key: "ArrowRight", bubbles: true, cancelable: true }));
      const moved = document.activeElement !== a && document.activeElement.hasAttribute("data-date");
      return { look: "calendar.js", pass: moved, detail: "redrawn grid: ArrowRight moved focus " + moved };
    })()`));

    // time: Esc closes the open list only, not the dialog the picker sits in
    await stage("time", `Promise.resolve(${JSON.stringify(data("time").styles.outline.html)})`);
    await pg.evaluate(`(() => {
      const c = document.querySelector(".copy"), dlg = document.createElement("dialog"); dlg.append(...c.childNodes); c.append(dlg); dlg.showModal();
      dlg.querySelector('[role="combobox"]').focus();
    })()`);
    await pg.key("ArrowDown"); await sleep(80);   // real key input: only a trusted Esc can close a dialog
    const opened = await pg.evaluate(`document.querySelector('dialog [role="combobox"]').getAttribute("aria-expanded") === "true"`);
    await pg.key("Escape"); await sleep(80);
    const [shut, still] = await pg.evaluate(`[document.querySelector('dialog [role="combobox"]').getAttribute("aria-expanded") !== "true", document.querySelector("dialog").open]`);
    out.push({ look: "time.js", pass: opened && shut && still, detail: "list opened " + opened + ", closed by Esc " + shut + "; dialog still open " + still });
    return out;
  },

  async semantics(pg) {
    const out = [];
    await mount(pg, "tabs", "closable-tabs");
    out.push(await pg.evaluate(`(() => {
      const list = ${copy(0)}.querySelector('[role="tablist"]');
      const stray = [...list.querySelectorAll("button, a, input")].filter(e => e.getAttribute("role") !== "tab" && !e.closest('[aria-hidden="true"]')).length;
      const tabs = () => [...list.querySelectorAll('[role="tab"]')];
      const before = tabs().length; tabs()[1].focus();
      tabs()[1].dispatchEvent(new KeyboardEvent("keydown", { key: "Delete", bubbles: true }));
      const afterKey = tabs().length, focusOk = document.activeElement && document.activeElement.getAttribute("role") === "tab";
      const x = list.querySelector('[class$="__close"]'); x && x.click(); const afterClick = tabs().length;
      return { look: "tabs/closable-tabs", pass: stray === 0 && afterKey === before - 1 && focusOk && afterClick === before - 2,
        detail: "non-tab controls in the tablist " + stray + "; tabs " + before + " → Delete " + afterKey + " (focus on a tab " + focusOk + ") → × " + afterClick };
    })()`));
    // water-fill and burst-finish were retired in the curation (styles/_retired.py: "= classic", "= bars"); the looks
    // they were folded into are held to the same structure
    for (const id of ["classic", "jelly", "bars"]) {
      await mount(pg, "stepper", id);
      out.push(await pg.evaluate(`(() => {
        const r = ${copy(0)}; const radios = r.querySelectorAll('[role="radiogroup"], input[type="radio"]').length;
        const steps = [...r.querySelectorAll('[class$="__step"]')], cur = steps.findIndex(s => s.closest('[aria-current="step"]'));   // on the step, or on the list item around it
        const done = steps.filter(s => { const sr = s.querySelector('[class$="__sr"]'); return sr && getComputedStyle(sr).display !== "none"; }).length;
        return { look: "stepper/${id}", pass: radios === 0 && r.querySelector("ol") && cur > -1 && done === cur,
          detail: "radios/radiogroups " + radios + "; list " + !!r.querySelector("ol") + "; current step " + cur + ", steps read done " + done };
      })()`));
    }
    await mount(pg, "tabs", "jelly");
    await pg.evaluate(`(() => { const l = ${copy(0)}.querySelector('[role="tablist"]'), t = l.querySelector('[role="tab"]');
      for (const w of ["Year", "All time"]) { const c = t.cloneNode(true); c.textContent = w; c.removeAttribute("id"); c.removeAttribute("aria-controls"); l.append(c); }
      l.querySelectorAll('[role="tab"]').forEach((x, i, a) => x.setAttribute("aria-selected", String(i === a.length - 1))); })()`);
    await sleep(900);
    out.push(await pg.evaluate(`(() => { const l = ${copy(0)}.querySelector('[role="tablist"]'), tabs = l.querySelectorAll('[role="tab"]'), last = tabs[tabs.length - 1].getBoundingClientRect();
      const lr = l.getBoundingClientRect(), cs = getComputedStyle(l, "::before"), w = parseFloat(cs.width), tx = cs.translate === "none" ? "0px" : cs.translate.split(" ")[0];
      const left = lr.left + 3 + (tx.endsWith("%") ? w * parseFloat(tx) / 100 : parseFloat(tx));
      return { look: "tabs/jelly (6 tabs)", pass: Math.abs(left - last.left) < 3 && Math.abs(w - last.width) < 3,
        detail: "card " + Math.round(left - lr.left) + "px +" + Math.round(w) + "px, last tab " + Math.round(last.left - lr.left) + "px +" + Math.round(last.width) + "px" }; })()`));
    for (const [id, s] of Object.entries(data("menu").styles).filter(([, s]) => s.look)) {
      await mount(pg, "menu", id);
      out.push(await pg.evaluate(`(() => { const t = ${copy(0)}.querySelector('[aria-haspopup="menu"]'), m = ${copy(0)}.querySelector('[role="menu"]');
        const shut = t && t.getAttribute("aria-expanded") === "false" && m && m.hidden; t && t.click();
        const opens = t && t.getAttribute("aria-expanded") === "true" && !m.hidden;
        return { look: "menu/${id}", pass: !!(shut && opens), detail: "copied closed " + !!shut + "; trigger opens it " + !!opens }; })()`));
    }
    await mount(pg, "menu", "account-header");
    out.push(await pg.evaluate(`(() => { const m = ${copy(0)}.querySelector('[role="menu"]');
      const odd = [...m.children].filter(c => c.getAttribute("aria-hidden") !== "true" && !/^(menuitem|menuitemradio|menuitemcheckbox|separator|group)$/.test(c.getAttribute("role") || "")).length;
      const name = m.getAttribute("aria-label") || "";
      return { look: "menu/account-header", pass: odd === 0 && name.includes("Asha Kapoor"), detail: "non-item children " + odd + "; menu named \\"" + name + "\\"" }; })()`));
    for (const id of looksWith("filter", h => /__add"/.test(h))) {
      const r = await pg.evaluate(`(() => { const d = document.createElement("div"); d.innerHTML = ${JSON.stringify(data("filter").styles[id].html)};
        const b = [...d.querySelectorAll('button[class$="__add"]')]; return b.map(x => !!x.getAttribute("aria-expanded")).every(Boolean) ? "" : b.length + " Add filter button(s), " + b.filter(x => !x.getAttribute("aria-expanded")).length + " without aria-expanded"; })()`);
      out.push({ look: `filter/${id}`, pass: !r, detail: r || "Add filter announces its menu" });
    }
    for (const [id, s] of Object.entries(data("tree").styles)) {
      const r = await pg.evaluate(`(() => { const d = document.createElement("div"); d.innerHTML = ${JSON.stringify(s.html)}; const t = d.querySelector('[role="tree"]'); if (!t) return null;
        const many = t.querySelector('[role="treeitem"][aria-checked]') || t.querySelectorAll('[role="treeitem"][aria-selected="true"]').length > 1;
        return many ? (t.getAttribute("aria-multiselectable") === "true" ? "" : "selects many, no aria-multiselectable") : null; })()`);
      if (r !== null) out.push({ look: `tree/${id}`, pass: !r, detail: r || "aria-multiselectable" });
    }
    for (const [id, s] of Object.entries(data("description").styles)) {
      const r = await pg.evaluate(`(() => { const d = document.createElement("div"); d.innerHTML = ${JSON.stringify(s.html)}; const b = d.querySelectorAll('button[class$="__reveal"]');
        return b.length ? [...b].filter(x => !x.hasAttribute("aria-pressed")).length + "/" + b.length : null; })()`);
      if (r !== null) out.push({ look: `description/${id}`, pass: r.startsWith("0/"), detail: "reveal buttons without a state " + r });
    }
    for (const [id, s] of Object.entries(data("meter").styles)) {
      const bad = await pg.evaluate(`(() => { const d = document.createElement("div"); d.innerHTML = ${JSON.stringify(s.html)}; const num = x => parseFloat(String(x).replace(/,/g, ""));
        return [...d.querySelectorAll('[role="meter"], [role="progressbar"]')].map(e => { const m = (e.getAttribute("aria-valuetext") || "").match(/([\\d][\\d,.]*)\\s*(?:[A-Za-z]+\\s+)?of\\s+([\\d][\\d,.]*)/);
          return m && (num(m[1]) !== num(e.getAttribute("aria-valuenow")) || num(m[2]) !== num(e.getAttribute("aria-valuemax"))) ? (e.getAttribute("aria-label") || "?") + ": " + e.getAttribute("aria-valuenow") + "/" + e.getAttribute("aria-valuemax") + " vs \\"" + e.getAttribute("aria-valuetext") + "\\"" : ""; }).filter(Boolean); })()`);
      out.push({ look: `meter/${id}`, pass: !bad.length, detail: bad.join("; ") || "numbers match the words" });
    }
    await mount(pg, "meter", "spotlight");
    out.push(await pg.evaluate(`(() => { const e = ${copy(0)}.querySelector('[aria-label="Tasks done"]'); return { look: "meter/spotlight role", pass: e && e.getAttribute("role") === "progressbar", detail: "tasks done is role=" + (e && e.getAttribute("role")) }; })()`));
    return out;
  },
  // FG-14: copied looks whose behaviour was broken or faked. Each row fails on the FG-15 build and passes after.
  async "fake-behaviour"(pg) {
    const out = [];
    // 1. stagger custom property: --_i was "2s", so calc(var(--_i) * 45ms) was invalid and the transition dropped
    for (const [slug, id, sel, sub, pseudo, want] of [["table", "water-select", '[class$="__input"]', "tr", '[class$="__td"]:nth-child(3)', ""],
        // stepper/water-fill and stepper/burst-finish had the same fault; both looks were retired in the curation
        // (styles/_retired.py) and no stepper left uses a stagger property
        ]) {
      await mount(pg, slug, id);
      const r = await pg.evaluate(`(() => { const c = ${copy(0)}; ${sel ? `const i = c.querySelector(${JSON.stringify(sel)}); i.checked = true;` : ""}
        const el = c.querySelector(${JSON.stringify(pseudo)}); const cs = getComputedStyle(el, ${JSON.stringify(want || null)});
        return cs.transitionDuration + " delay " + cs.transitionDelay; })()`);
      out.push({ look: `${slug}/${id} stagger`, pass: !/^0s(,|\s|$)/.test(r), detail: "transition " + r });
    }
    // 2. tree.js: a lazy folder opens into a loading group and says so; selection, opening and "Show more" fire events
    const treeId = Object.entries(data("tree").styles).find(([, s]) => /data-ug="tree"/.test(s.html))[0];
    await mount(pg, "tree", treeId);
    out.push(await pg.evaluate(`(() => { const t = ${copy(0)}.querySelector('[role="tree"]'), got = [];
      ["ug-tree-open", "ug-tree-select", "ug-tree-more"].forEach(n => t.addEventListener(n, e => got.push(n + (e.detail && e.detail.lazy ? "(lazy)" : ""))));
      const lazy = [...t.querySelectorAll('[role="treeitem"][aria-expanded="false"]')].find(i => ![...i.children].some(k => k.getAttribute("role") === "group"));
      let busy = false, row = false, said = "";
      if (lazy) { lazy.querySelector('[class$="__toggle"]').click(); const g = [...lazy.children].find(k => k.getAttribute("role") === "group");
        busy = !!g && g.getAttribute("aria-busy") === "true"; row = !!g && !!g.querySelector('[role="treeitem"]');
        const st = t.parentElement.querySelector('[role="status"]'); said = st ? st.textContent : ""; }
      const file = [...t.querySelectorAll('[role="treeitem"]')].find(i => !i.hasAttribute("aria-expanded") && i.getAttribute("aria-disabled") !== "true" && !/__item--/.test(i.className));
      file && file.click();
      const grp = t.querySelector('[role="group"]:not([aria-busy])'), more = document.createElement("li");
      more.className = t.querySelector('[role="treeitem"]').className.split(" ")[0] + " " + t.querySelector('[role="treeitem"]').className.split(" ")[0] + "--more";
      more.setAttribute("role", "treeitem"); more.tabIndex = -1; more.innerHTML = '<span class="x__label">Show 240 more</span>'; grp && grp.append(more); more.click();
      const ok = got.includes("ug-tree-open(lazy)") && got.includes("ug-tree-select") && got.includes("ug-tree-more") && busy && row && !!said;
      return { look: "tree/" + ${JSON.stringify(treeId)} + " events", pass: ok, detail: "events " + (got.join(", ") || "none") + "; lazy group busy " + busy + ", loading row " + row + ", status \\"" + said + "\\"" }; })()`));
    // 3. a control that announces a menu must open one: bulk More (complete page state)
    if (await mountState(pg, "bulk", 'button[class$="__more"]')) {
      out.push(await pg.evaluate(`(() => { const b = ${copy(0)}.querySelector('[class$="__more"]'); const claims = b.hasAttribute("aria-haspopup");
        b.click(); const id = b.getAttribute("aria-controls"), m = id && document.getElementById(id);
        const opens = b.getAttribute("aria-expanded") === "true" && m && !m.hidden;
        return { look: "bulk/More", pass: !claims || !!opens, detail: claims ? "announces a menu; opens one " + !!opens : "no menu announced (a plain button for your menu)" }; })()`));
    } else out.push({ look: "bulk/More", pass: false, detail: "no More state on the complete page" });
    // 4. D3: fake affordances relabelled
    { const s = data("kanban").styles["jelly-lift"]; out.push({ look: "kanban/jelly-lift", pass: !/Pick up/i.test(s.html) && /visual demo/i.test(s.note || ""), detail: `"Pick up" in markup ${/Pick up/i.test(s.html)}; note says visual demo ${/visual demo/i.test(s.note || "")}` }); }
    for (const [id, s] of Object.entries(data("palette").styles).filter(([, s]) => !/data-ug="palette"/.test(s.html)))
      out.push({ look: `palette/${id}`, pass: /^visual demo/i.test(s.note || ""), detail: "unwired; note starts " + JSON.stringify((s.note || "").slice(0, 30)) });
    // 5. a dialog's closing buttons close it with no script (method="dialog")
    const CLOSE = /^(close|cancel|later|discard|keep editing|only necessary|accept all|explore features|show \d+ results|last edited|date created|name)$/i;
    for (const id of Object.keys(data("modal").styles)) {
      await mount(pg, "modal", id);
      const r = await pg.evaluate(`(() => { const d = ${copy(0)}.querySelector("dialog"); if (!d) return null; const res = [];
        for (const b of d.querySelectorAll("button")) { const n = (b.getAttribute("aria-label") || b.textContent).trim(); if (!${CLOSE}.test(n)) continue;
          d.showModal(); b.click(); res.push(n + (d.open ? " stays open" : " closes")); d.open && d.close(); }
        return res; })()`);
      if (r && r.length) out.push({ look: `modal/${id}`, pass: r.every(x => x.endsWith("closes")), detail: r.join("; ") });
    }
    // 6. [hidden] wins over the look's display: input's clear button while empty, number's empty message
    if (await mountState(pg, "input", '[data-ug="clear"]')) {
      out.push(await pg.evaluate(`(() => { const b = ${copy(0)}.querySelector('[data-ug="clear"]'), f = b.parentElement.querySelector("input, textarea");
        f.value = ""; f.dispatchEvent(new Event("input", { bubbles: true })); const empty = getComputedStyle(b).display;
        f.value = "Acme"; f.dispatchEvent(new Event("input", { bubbles: true })); const full = getComputedStyle(b).display;
        return { look: "input/clear button", pass: empty === "none" && full !== "none", detail: "empty field: display " + empty + "; with text: " + full }; })()`));
    } else out.push({ look: "input/clear button", pass: false, detail: "no clear state on the complete page" });
    for (const id of Object.keys(data("number").styles)) {
      await mount(pg, "number", id);
      // wrong, then right again: number.js hides the message it showed (when the field has no helper text)
      const r = await pg.evaluate(`(() => { const f = ${copy(0)}.querySelector("input"); const good = f.value;
        const m = ${copy(0)}.querySelector('[class$="__msg"]'); if (m) m.textContent = "";  // a field without helper text
        f.value = "abc"; f.dispatchEvent(new Event("change", { bubbles: true })); const shown = f.getAttribute("aria-invalid") === "true";
        f.value = good; f.dispatchEvent(new Event("input", { bubbles: true }));
        const drawn = [...${copy(0)}.querySelectorAll("[hidden]")].filter(e => getComputedStyle(e).display !== "none").map(e => e.className.split(" ")[0]);
        return shown ? (drawn.length ? "hidden but drawn: " + drawn.join(", ") : "") : null; })()`);  // null: no number.js message (range-pair)
      if (r !== null) out.push({ look: `number/${id}`, pass: !r, detail: r || "error shown, then its message hidden again" });
    }
    // 7. comments: Cancel never wipes a draft in one press
    for (const id of looksWith("comments", h => /type="reset"/.test(h))) {
      await mount(pg, "comments", id);
      out.push(await pg.evaluate(`(async () => { const f = ${copy(0)}.querySelector('form textarea'), b = f.form.querySelector('[type="reset"]');
        f.value = "A long draft reply"; f.dispatchEvent(new Event("input", { bubbles: true })); b.click(); await new Promise(r => setTimeout(r, 30));
        const kept = f.value, label = b.textContent; b.click(); await new Promise(r => setTimeout(r, 30));
        return { look: "comments/${id}", pass: kept === "A long draft reply" && f.value === "", detail: "after one Cancel \\"" + kept + "\\" (button \\"" + label + "\\"); after two \\"" + f.value + "\\"" }; })()`, true));
    }
    // 8. permissions: one save at a time
    for (const id of Object.keys(data("permissions").styles)) {
      await mount(pg, "permissions", id);
      const r = await pg.evaluate(`(() => { const form = ${copy(0)}.querySelector('form[data-ug="permissions"]'); if (!form) return null; let n = 0;
        form.addEventListener("submit", e => { e.preventDefault(); n++; form.setAttribute("data-state", "saving"); });
        const box = form.querySelector('input[type="checkbox"][data-perm]:not(:disabled)');
        form.requestSubmit(); form.requestSubmit(); const was = box.checked; box.click(); const edited = box.checked !== was;
        return { n, edited }; })()`);
      if (r) out.push({ look: `permissions/${id}`, pass: r.n === 1 && !r.edited, detail: `submits reaching the handler: ${r.n} of 2; box changed mid-save ${r.edited}` });
    }
    return out;
  },
};

async function main() {
  hostPages();
  const skip = A.except ? String(A.except).split(",") : [], unknown = [...skip, ...A._].filter(n => !CASES[n]);
  if (unknown.length) { console.error("no such case: " + unknown.join(", ")); process.exit(2); }
  const pick = (A._.length ? A._ : Object.keys(CASES)).filter(n => !skip.includes(n));
  const srv = await serve(); BASE = srv.base; const b = await browser();
  let failed = false;
  try {
    const pg = await b.page({ w: 1280, h: 900 });
    for (const name of pick) {
      let rows;
      try { rows = await CASES[name](pg, b); } catch (e) { rows = [{ look: "-", pass: false, detail: "crashed: " + e.message }]; }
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
