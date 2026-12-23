"""Coachmarks, covered end to end. The anatomy, the six looks, every state and the edge cases live in
styles/_coachmark_model.py; tools/build.py renders them into the complete component page. STYLES keeps the default of
each look (for counts, the home tile and styles.css) plus the one-job patterns below, which are hand-built and copied
as they are. coachmark.js (optional) steps through a tour, skips missing targets, moves focus to each step's heading
and back, closes on Esc and remembers "Don't show tips again"."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_coachmark_model", _P(__file__).with_name("_coachmark_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    slug="coachmark",
    name="Coachmarks",
    prefix="coach",
    blurb="Short tips that point at part of the screen, one step at a time, to show what's new.",
    families=MODEL.FAMILIES + ["Pattern"],
)

_DEMO = {"card": {}, "beacon": dict(single=True), "spotlight": dict(media=True), "minimal": dict(step=1),
         "accent": dict(single=True), "brutalist": dict(step=3)}
LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "coachmark", "tour", "onboarding"],
         html=MODEL.render(L, _DEMO.get(L["id"], {}), f"coach-{L['id']}"), css=MODEL.look_css(L), note=L["note"], look=True)
    for L in MODEL.LOOKS
]

_RING = "outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px;"
_TIP = ("border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #ffffff); color: var(--fg, #111318); "
        "box-shadow: 0 12px 32px -8px rgba(17, 19, 24, .3);")


def _buttons(c, primary, secondary=None):
    """Primary (accent) and secondary (outline) buttons of a pattern, written out."""
    sel = f".{c}__{primary}" + (f", .{c}__{secondary}" if secondary else "")
    out = f'''{sel} {{ min-height: calc(32px * var(--_k)); margin: 0; padding: 0 calc(14px * var(--_k)); border-radius: 8px; font: inherit; font-size: 13px; font-weight: 600; white-space: nowrap; cursor: pointer; transition: background-color .15s, scale .1s; }}
.{c}__{primary} {{ border: 0; background: var(--accent, #2f62e8); color: var(--on-accent, #ffffff); }}
.{c}__{primary}:hover {{ background: color-mix(in srgb, var(--accent, #2f62e8) 86%, var(--fg, #111318)); }}
.{c}__{primary}:active {{ scale: .97; }}
.{c}__{primary}:focus-visible {{ {_RING} }}'''
    if secondary:
        out += f'''
.{c}__{secondary} {{ border: 1px solid var(--muted, #666e7b); background: transparent; color: var(--fg, #111318); }}
.{c}__{secondary}:hover {{ background: var(--bg-2, #f4f5f7); }}
.{c}__{secondary}:active {{ scale: .97; }}
.{c}__{secondary}:focus-visible {{ {_RING} }}'''
    return out


PATTERNS = []

# ------------------------------------------------------------------ a "New" pill on a nav item, with a one-step tip
c = "coach-new-badge"
PATTERNS.append(dict(
    id="new-badge",
    name="New feature badge",
    family="Pattern",
    tags=["new", "badge", "navigation", "announcement"],
    html=f'''<div class="{c}">
  <nav class="{c}__nav" aria-label="Billing">
    <a class="{c}__link" href="#">Invoices</a>
    <a class="{c}__link" href="#">Customers</a>
    <a class="{c}__link {c}__link--on" href="#">Reports <span class="{c}__new">New</span></a>
    <a class="{c}__link" href="#">Settings</a>
  </nav>
  <dialog class="{c}__tip" open aria-label="New: scheduled reports">
    <span class="{c}__arrow" aria-hidden="true"></span>
    <form class="{c}__form" method="dialog">
      <h2 class="{c}__title">New: scheduled reports</h2>
      <p class="{c}__body">Email the aged-debt report to your team every Monday at 9:00.</p>
      <div class="{c}__foot"><button class="{c}__ok" type="submit" value="done">Got it</button></div>
    </form>
  </dialog>
</div>''',
    css=f'''.{c} {{ --_k: var(--density, 1); container-type: inline-size; display: flex; flex-wrap: wrap; align-items: flex-start; gap: 16px; box-sizing: border-box; width: 460px; max-width: 100%; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}
.{c}__nav {{ display: grid; flex: 0 0 168px; gap: 2px; box-sizing: border-box; padding: 6px; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg, #ffffff); }}
.{c}__link {{ display: flex; align-items: center; gap: 8px; min-height: 36px; padding: 0 10px; border-radius: 6px; color: inherit; font-weight: 500; text-decoration: none; }}
.{c}__link:hover {{ background: var(--bg-2, #f4f5f7); }}
.{c}__link:focus-visible {{ {_RING} }}
.{c}__link--on {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.{c}__new {{ padding: 1px 7px; border-radius: 999px; background: var(--accent, #2f62e8); color: var(--on-accent, #ffffff); font-size: 11px; font-weight: 700; line-height: 16px; }}
.{c}__tip {{ position: relative; flex: 1 1 200px; box-sizing: border-box; max-width: 260px; margin: 70px 0 0; padding: 0; {_TIP} }}
.{c}__tip:not([open]) {{ display: none; }}
.{c}__arrow {{ position: absolute; inset-block-start: 24px; inset-inline-start: -7px; box-sizing: border-box; width: 12px; height: 12px; border: 1px solid; border-color: transparent transparent var(--line, #e5e7eb) var(--line, #e5e7eb); background: var(--bg, #ffffff); rotate: 45deg; }}
.{c}:dir(rtl) .{c}__arrow {{ scale: -1 1; }}
.{c}__form {{ display: grid; gap: 6px; margin: 0; padding: calc(14px * var(--_k)) calc(16px * var(--_k)); }}
.{c}__title {{ margin: 0; font-size: 15px; font-weight: 600; line-height: 20px; }}
.{c}__body {{ margin: 0; color: var(--muted, #666e7b); }}
.{c}__foot {{ display: flex; justify-content: flex-end; margin-block-start: 4px; }}
{_buttons(c, "ok")}
@container (max-width: 400px) {{ .{c}__tip {{ flex-basis: 100%; max-width: none; margin: 0; }} .{c}__arrow {{ display: none; }} }}
@media (prefers-reduced-motion: reduce) {{ .{c}__ok {{ transition: none; }} .{c}__ok:active {{ scale: none; }} }}
@media (forced-colors: active) {{ .{c}__tip, .{c}__nav {{ border: 1px solid CanvasText; }} .{c}__arrow {{ border-color: transparent transparent CanvasText CanvasText; }} .{c}__new {{ border: 1px solid CanvasText; }} .{c}__link--on {{ outline-color: Highlight; }} .{c}__ok {{ border: 1px solid ButtonText; }} }}''',
    note="A “New” pill on the nav item and one tip beside it: the lightest way to announce a feature. Got it is a submit button of the tip's method=\"dialog\" form, so it closes with no script; keep the pill until people have visited the page.",
))

# ------------------------------------------------------------------ the card that offers a tour
c = "coach-tour-start"
PATTERNS.append(dict(
    id="tour-start",
    name="Tour start card",
    family="Pattern",
    tags=["tour", "onboarding", "start", "first-run"],
    html=f'''<div class="{c}">
  <dialog class="{c}__card" open aria-label="Product tour">
    <form class="{c}__form" method="dialog">
      <svg class="{c}__art" aria-hidden="true" viewBox="0 0 240 72" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M36 36h168" stroke-dasharray="4 6"/><circle cx="36" cy="36" r="10"/><circle cx="92" cy="36" r="10"/><circle cx="148" cy="36" r="10"/><circle cx="204" cy="36" r="10"/></svg>
      <p class="{c}__meta">4 steps · about 1 minute</p>
      <h2 class="{c}__title">Take a 1-minute tour</h2>
      <p class="{c}__body">See where filters, export and reminders live. You can stop at any step.</p>
      <div class="{c}__foot">
        <button class="{c}__later" type="submit" value="later">Not now</button>
        <button class="{c}__start" type="submit" value="start">Start tour</button>
      </div>
      <p class="{c}__hint">You can take it later from Help › Product tour.</p>
    </form>
  </dialog>
</div>''',
    css=f'''.{c} {{ --_k: var(--density, 1); box-sizing: border-box; width: 340px; max-width: 100%; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}
.{c}__card {{ position: static; box-sizing: border-box; width: 100%; margin: 0; padding: 0; {_TIP} }}  /* an open <dialog> is absolute by default: keep it in the flow */
.{c}__card:not([open]) {{ display: none; }}
.{c}__form {{ display: grid; gap: 6px; margin: 0; padding: calc(18px * var(--_k)); }}
.{c}__art {{ display: block; width: 100%; height: auto; margin-block-end: 6px; border-radius: 8px; background: var(--bg-2, #f4f5f7); color: var(--accent, #2f62e8); }}
.{c}:dir(rtl) .{c}__art {{ scale: -1 1; }}
.{c}__meta {{ margin: 0; color: var(--muted, #666e7b); font-size: 12px; font-weight: 500; line-height: 16px; }}
.{c}__title {{ margin: 0; font-size: 17px; font-weight: 600; line-height: 24px; }}
.{c}__body {{ margin: 0; }}
.{c}__foot {{ display: flex; flex-wrap: wrap; justify-content: flex-end; gap: 8px; margin-block-start: 10px; }}
{_buttons(c, "start", "later")}
.{c}__hint {{ margin: 4px 0 0; color: var(--muted, #666e7b); font-size: 12px; line-height: 16px; }}
@media (prefers-reduced-motion: reduce) {{ .{c}__start, .{c}__later {{ transition: none; }} .{c}__start:active, .{c}__later:active {{ scale: none; }} }}
@media (forced-colors: active) {{ .{c}__card {{ border: 1px solid CanvasText; }} .{c}__start, .{c}__later {{ border: 1px solid ButtonText; }} }}''',
    note="Ask before a tour starts: what it covers, how long it takes, Start tour and Not now. Both are submit buttons of a method=\"dialog\" form; your script reads returnValue (start or later) and starts the tour or remembers the answer. Say where to find it again.",
))

# ------------------------------------------------------------------ a hint row inside a form that folds away
c = "coach-inline-hint"
PATTERNS.append(dict(
    id="inline-hint",
    name="Inline hint",
    family="Pattern",
    tags=["hint", "form", "inline", "dismissible"],
    html=f'''<form class="{c}">
  <h2 class="{c}__heading">Invoice defaults</h2>
  <details class="{c}__fold" open>
    <summary class="{c}__sum"><svg aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 18h6M10 21h4"/><path d="M12 3a6 6 0 0 0-3.5 10.9c.6.5 1 1.2 1 2.1h5c0-.9.4-1.6 1-2.1A6 6 0 0 0 12 3z"/></svg><span class="{c}__lead">Tip: set a default due date</span><span class="{c}__hide">Hide tip</span><span class="{c}__show">Show tip</span></summary>
    <p class="{c}__text">Every new invoice uses it. Customers with their own payment terms keep theirs.</p>
  </details>
  <label class="{c}__field"><span>Default due date</span><select class="{c}__select" name="due"><option>On receipt</option><option selected>30 days after issue</option><option>60 days after issue</option></select></label>
  <button class="{c}__save" type="submit">Save defaults</button>
</form>''',
    css=f'''.{c} {{ --_k: var(--density, 1); display: grid; justify-items: start; gap: calc(12px * var(--_k)); box-sizing: border-box; width: 380px; max-width: 100%; padding: calc(18px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #ffffff); color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}
.{c}__heading {{ margin: 0; font-size: 16px; font-weight: 600; line-height: 22px; }}
.{c}__fold {{ box-sizing: border-box; width: 100%; border: 1px solid color-mix(in srgb, var(--accent, #2f62e8) 35%, var(--bg, #ffffff)); border-radius: 8px; background: color-mix(in srgb, var(--accent, #2f62e8) 7%, var(--bg, #ffffff)); }}
.{c}__sum {{ display: flex; align-items: center; gap: 8px; min-height: 36px; padding: 0 10px; border-radius: 7px; font-size: 13px; font-weight: 600; list-style: none; cursor: pointer; }}
.{c}__sum::-webkit-details-marker {{ display: none; }}
.{c}__sum > svg {{ flex: none; color: var(--accent, #2f62e8); }}
.{c}__lead {{ flex: 1 1 auto; min-width: 0; }}
.{c}__hide, .{c}__show {{ flex: none; color: var(--accent, #2f62e8); font-weight: 500; text-decoration: underline; text-underline-offset: 3px; }}
.{c}__show, .{c}__fold[open] .{c}__hide {{ display: inline; }}
.{c}__fold[open] .{c}__show, .{c}__hide {{ display: none; }}
.{c}__sum:hover .{c}__hide, .{c}__sum:hover .{c}__show {{ text-decoration-thickness: 2px; }}
.{c}__sum:focus-visible {{ {_RING} }}
.{c}__text {{ margin: 0; padding: 0 10px 10px 34px; font-size: 13px; }}
.{c}__field {{ display: grid; gap: 6px; width: 100%; font-size: 13px; font-weight: 600; }}
.{c}__select {{ box-sizing: border-box; width: 100%; min-height: 40px; padding: 0 10px; border: 1px solid var(--muted, #666e7b); border-radius: 8px; background: var(--bg, #ffffff); color: inherit; font: inherit; font-weight: 400; }}
.{c}__select:hover {{ border-color: var(--fg, #111318); }}
.{c}__select:focus-visible {{ {_RING} }}
{_buttons(c, "save")}
@media (prefers-reduced-motion: reduce) {{ .{c}__save {{ transition: none; }} .{c}__save:active {{ scale: none; }} }}
@media (forced-colors: active) {{ .{c}, .{c}__fold {{ border: 1px solid CanvasText; }} .{c}__sum > svg {{ color: CanvasText; }} .{c}__save {{ border: 1px solid ButtonText; }} }}''',
    note="A tip inside the form it's about, as a <details> row that's open the first time: Hide tip folds it to one line, Show tip brings it back. Nothing to dismiss for good, and no script; store the open state if you want it to stay folded.",
))

# ------------------------------------------------------------------ numbered hotspots on a picture of a dashboard
c = "coach-hotspot"
_SHOT = (f'<svg class="{c}__shot" role="img" aria-label="Invoices dashboard" viewBox="0 0 480 270" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
         '<rect x="1" y="1" width="478" height="268" rx="10"/><path d="M96 1v268M20 40h56M20 64h44M20 88h52M20 112h40"/>'
         '<path d="M122 24h92a6 6 0 0 1 6 6v44a6 6 0 0 1-6 6h-92a6 6 0 0 1-6-6V30a6 6 0 0 1 6-6zM242 24h92a6 6 0 0 1 6 6v44a6 6 0 0 1-6 6h-92a6 6 0 0 1-6-6V30a6 6 0 0 1 6-6zM362 24h92a6 6 0 0 1 6 6v44a6 6 0 0 1-6 6h-92a6 6 0 0 1-6-6V30a6 6 0 0 1 6-6z"/>'
         '<path d="M130 44h40M130 62h64M250 44h40M250 62h56M370 44h40M370 62h48"/>'
         '<rect x="116" y="100" width="224" height="148" rx="6"/><rect x="356" y="100" width="104" height="148" rx="6"/>'
         '<path d="M370 124h76M370 148h60M370 172h70M370 196h52M370 220h64"/>'
         f'<path class="{c}__bars" d="M144 228v-56M174 228v-88M204 228v-40M234 228v-104M264 228v-68M294 228v-48M324 228v-30" stroke-width="14" stroke-linecap="butt"/></svg>')
PATTERNS.append(dict(
    id="hotspot",
    name="Hotspot",
    family="Pattern",
    tags=["hotspot", "beacon", "tour", "dashboard"],
    html=f'''<div class="{c}">
  <div class="{c}__stage">
    {_SHOT}
    <button class="{c}__spot {c}__spot--1" type="button" aria-expanded="false" aria-label="1: Outstanding total">1</button>
    <button class="{c}__spot {c}__spot--2" type="button" aria-expanded="true" aria-label="2: Overdue by customer">2</button>
    <button class="{c}__spot {c}__spot--3" type="button" aria-expanded="false" aria-label="3: Recent payments">3</button>
  </div>
  <dialog class="{c}__tip" open aria-label="Overdue by customer">
    <form class="{c}__form" method="dialog">
      <h2 class="{c}__title"><span class="{c}__count">2 of 3</span> Overdue by customer</h2>
      <p class="{c}__body">The customers who owe the most, oldest debt first. Select a bar to see their invoices.</p>
      <div class="{c}__foot"><button class="{c}__ok" type="submit" value="done">Got it</button></div>
    </form>
  </dialog>
</div>''',
    css=f'''.{c} {{ --_k: var(--density, 1); container-type: inline-size; position: relative; box-sizing: border-box; width: 480px; max-width: 100%; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}
.{c}__stage {{ position: relative; }}
.{c}__shot {{ display: block; width: 100%; height: auto; border-radius: 10px; background: var(--bg-2, #f4f5f7); color: var(--muted, #666e7b); }}
.{c}__bars {{ stroke: color-mix(in srgb, var(--accent, #2f62e8) 55%, var(--bg-2, #f4f5f7)); }}
.{c}:dir(rtl) .{c}__shot {{ scale: -1 1; }}
.{c}__spot {{ position: absolute; display: grid; place-items: center; width: 28px; height: 28px; margin: -14px; padding: 0; border: 2px solid var(--bg, #ffffff); border-radius: 999px; background: var(--accent, #2f62e8); color: var(--on-accent, #ffffff); font: inherit; font-size: 12px; font-weight: 700; cursor: pointer; transition: scale .15s; }}
.{c}__spot::after {{ content: ""; position: absolute; inset: -2px; border-radius: inherit; border: 2px solid var(--accent, #2f62e8); animation: {c}-ping 2s ease-out infinite; }}
@keyframes {c}-ping {{ to {{ scale: 1.9; opacity: 0; }} }}
.{c}__spot--1 {{ inset-block-start: 9%; inset-inline-start: 45.8%; }}
.{c}__spot--2 {{ inset-block-start: 37%; inset-inline-start: 47.5%; }}
.{c}__spot--3 {{ inset-block-start: 37%; inset-inline-start: 74.2%; }}
.{c}__spot:hover {{ scale: 1.12; }}
.{c}__spot:active {{ scale: .95; }}
.{c}__spot:focus-visible {{ {_RING} }}
.{c}__spot[aria-expanded="true"] {{ background: var(--fg, #111318); color: var(--bg, #ffffff); }}
.{c}__spot[aria-expanded="true"]::after {{ animation: none; opacity: 0; }}
.{c}__tip {{ position: absolute; inset-block-start: calc(37% + 22px); inset-inline-start: clamp(8px, calc(47.5% - 36px), calc(100% - 248px)); z-index: 1; box-sizing: border-box; width: min(240px, calc(100% - 16px)); margin: 0; padding: 0; {_TIP} }}
.{c}__tip:not([open]) {{ display: none; }}
.{c}__form {{ display: grid; gap: 6px; margin: 0; padding: calc(14px * var(--_k)); }}
.{c}__title {{ margin: 0; font-size: 15px; font-weight: 600; line-height: 20px; }}
.{c}__count {{ display: block; color: var(--muted, #666e7b); font-size: 12px; font-weight: 500; line-height: 16px; }}
.{c}__body {{ margin: 0; font-size: 13px; }}
.{c}__foot {{ display: flex; justify-content: flex-end; }}
{_buttons(c, "ok")}
@container (max-width: 440px) {{ .{c}__tip {{ position: static; width: 100%; margin-block-start: 12px; }} }}
@media (prefers-reduced-motion: reduce) {{ .{c}__spot::after {{ animation: none; opacity: .4; }} .{c}__spot, .{c}__ok {{ transition: none; }} .{c}__ok:active, .{c}__spot:active {{ scale: none; }} }}
@media (forced-colors: active) {{ .{c}__spot {{ forced-color-adjust: none; border-color: Canvas; background: ButtonText; color: ButtonFace; }} .{c}__spot[aria-expanded="true"] {{ background: Highlight; color: HighlightText; }} .{c}__tip {{ border: 1px solid CanvasText; }} .{c}__ok {{ border: 1px solid ButtonText; }} }}''',
    note="Numbered beacons on a picture of the screen, each a real button named with its number and what it marks (“2: Overdue by customer”); the open one is filled and says aria-expanded. The tip moves under the picture on narrow screens; the pings stop under reduced motion.",
))
del c

STYLES = LOOK_STYLES + PATTERNS

# Curation (styles/_retired.py): styles that are dated, repeat another style's idea or belong to another component
# are taken off the page here. Their definitions stay above, so removing one line from the list brings one back.
import importlib.util as _ru
from pathlib import Path as _RP
_rs = _ru.spec_from_file_location("_retired", _RP(__file__).with_name("_retired.py"))
_retired = _ru.module_from_spec(_rs)
_rs.loader.exec_module(_retired)
STYLES = _retired.keep(COMPONENT["slug"], STYLES, globals().get("MODEL"), COMPONENT)
