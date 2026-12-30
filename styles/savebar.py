"""Save bars, covered end to end. The anatomy, the six looks, every state and the edge cases live in
styles/_savebar_model.py; tools/build.py renders them into the complete component page. STYLES keeps one bar per look
(for counts and styles.css) plus the patterns below: a whole form with its bar, hand-built and copied as it is."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_savebar_model", _P(__file__).with_name("_savebar_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    roomy=True,
    slug="savebar",
    name="Save bars",
    short="Save bar",
    prefix="savebar",
    blurb="A bar that appears when something changed: what is unsaved, Discard with Undo, and Save.",
    families=MODEL.FAMILIES + ["Pattern"],
)

LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "save", "unsaved", "settings"],
         html=MODEL.render(L, MODEL.compose(None, None, [p["id"] for p in MODEL.PARTS if p.get("on")]), L["id"]),
         css=MODEL.look_css(L), note=L["note"], look=True, wide=True)
    for L in MODEL.LOOKS
]

# ------------------------------------------------------------------ patterns
_RING = "outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px;"
_ALERT = ':is([data-state="failed"], [data-state="invalid"], [data-state="conflict"])'


def _core(c, width):
    """What every pattern shares: the form's surface, its fields, and the bar's words and buttons in every state."""
    return [
        f".{c} {{ box-sizing: border-box; width: {width}; max-width: 100%; border: 1px solid var(--line, #e5e7eb); border-radius: 18px; background: var(--bg, #ffffff); box-shadow: 0 1px 2px rgba(16, 24, 40, .04); color: var(--fg, #111318); font-size: 14px; line-height: 20px; text-align: start; }}",
        f".{c}__title {{ margin: 0; font-size: 18px; font-weight: 650; line-height: 26px; letter-spacing: -.015em; }}",
        f".{c}__field {{ display: grid; gap: 6px; min-width: 0; font-weight: 500; }}",
        f".{c}__input {{ box-sizing: border-box; width: 100%; min-width: 0; height: 40px; padding: 0 12px; border: 1px solid var(--muted, #666e7b); border-radius: 10px; background: var(--bg, #ffffff); color: var(--fg, #111318); font: inherit; font-weight: 400; transition: border-color .15s; }}",
        f".{c}__input:hover {{ border-color: var(--fg, #111318); }}",
        f".{c}__input:focus-visible {{ border-color: var(--accent, #2f62e8); outline: 2px solid var(--accent, #2f62e8); outline-offset: 0; }}",
        f".{c}__dock {{ --_tone: var(--warning, #b54708); --_dot: #f79009; transition: opacity .2s, transform .25s cubic-bezier(.2, 0, 0, 1), visibility 0s; }}",
        f'.{c}__dock[data-state="saving"] {{ --_tone: var(--accent, #2f62e8); --_dot: var(--_tone); }}  .{c}__dock[data-state="saved"] {{ --_tone: var(--success, #067647); --_dot: var(--_tone); }}  .{c}__dock{_ALERT} {{ --_tone: var(--danger, #b42318); --_dot: var(--_tone); }}',
        f'.{c}__dock[data-state="clean"] {{ visibility: hidden; opacity: 0; transform: translateY(10px); transition: opacity .2s, transform .2s, visibility 0s .2s; }}',
        f".{c}__status {{ margin: 0; font-weight: 600; font-variant-numeric: tabular-nums; }}",
    ]


def _buttons(c, h="40px", r="10px"):
    return [
        f".{c}__btn {{ box-sizing: border-box; height: {h}; padding: 0 16px; border: 0; border-radius: {r}; background: none; color: var(--fg, #111318); font: inherit; font-weight: 600; white-space: nowrap; cursor: pointer; transition: background-color .15s, transform .15s; }}",
        f".{c}__btn:hover {{ background: color-mix(in srgb, var(--fg, #111318) 7%, transparent); }}  .{c}__btn:active {{ transform: translateY(1px); }}  .{c}__btn:focus-visible {{ {_RING} }}",
        f".{c}__save {{ background: var(--accent, #2f62e8); color: var(--on-accent, #ffffff); }}  .{c}__save:hover {{ background: color-mix(in srgb, var(--accent, #2f62e8) 88%, var(--fg, #111318)); }}",
        f'.{c}__btn[aria-disabled="true"] {{ opacity: .55; cursor: progress; transform: none; }}  .{c}__btn[hidden] {{ display: none; }}',
    ]


def _tail(c, calm="", forced=""):
    return [f"@media (prefers-reduced-motion: reduce) {{ .{c}__dock, .{c}__dock[data-state=\"clean\"], .{c}__btn {{ transition: none; transform: none; }} {calm}}}",
            f"@media (forced-colors: active) {{ .{c}, .{c}__dock {{ border: 1px solid CanvasText; }} .{c}__btn {{ border: 1px solid ButtonText; }} {forced}}}"]


def _keep(c):
    """Saved hides the buttons but keeps their place, so nothing around the bar moves."""
    return [f'.{c}__dock[data-state="saved"] .{c}__btn[hidden] {{ display: block; visibility: hidden; }}']


def _acts(c, save="Save"):
    return (f'<button class="{c}__btn {c}__discard" type="reset">Discard</button>\n      '
            f'<button class="{c}__btn {c}__save" type="submit">{save}</button>')


PATTERNS = []

# 1. A settings page: the bar is the card's own last row
c = "savebar-profile"
PATTERNS.append(dict(
    id="profile", name="Profile settings", family="Pattern", wide=True, tags=["pattern", "form", "settings", "undo"],
    html=f'''<form class="{c}" aria-label="Profile">
  <h3 class="{c}__title">Profile</h3>
  <div class="{c}__fields">
    <label class="{c}__field">Name <input class="{c}__input" name="name" value="Aiko Tanaka-Reyes" data-was="Aiko Tanaka" required autocomplete="off"></label>
    <label class="{c}__field">Work email <input class="{c}__input" type="email" name="email" value="aiko@example.com" required autocomplete="off"></label>
    <label class="{c}__field">Time zone <span class="{c}__pick"><select class="{c}__input" name="zone"><option>London</option><option selected>Lisbon</option><option>Tokyo</option></select></span></label>
    <label class="{c}__field">Language <span class="{c}__pick"><select class="{c}__input" name="lang"><option selected>English</option><option>Japanese</option><option>Portuguese</option></select></span></label>
  </div>
  <div class="{c}__dock" role="region" aria-label="Unsaved changes" data-ug="savebar" data-state="dirty">
    <div class="{c}__text"><p class="{c}__status" role="status">1 unsaved change</p><p class="{c}__detail">Name</p></div>
    <div class="{c}__acts">
      {_acts(c)}
    </div>
  </div>
</form>''',
    css="\n".join(_core(c, "560px") + _buttons(c) + _keep(c) + [
        f".{c}__title {{ padding: 24px 24px 0; }}",
        f".{c}__fields {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(min(210px, 100%), 1fr)); gap: 20px 16px; padding: 20px 24px 28px; }}",
        f".{c}__pick {{ position: relative; display: block; }}  .{c}__pick .{c}__input {{ padding-inline-end: 34px; appearance: none; cursor: pointer; }}  .{c}__pick::after {{ content: \"\"; position: absolute; inset-block-start: 14px; inset-inline-end: 15px; width: 7px; height: 7px; border: solid var(--muted, #666e7b); border-width: 0 1.5px 1.5px 0; transform: rotate(45deg); pointer-events: none; }}",
        f".{c}__dock {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px 16px; box-sizing: border-box; min-height: 56px; margin: 0 8px 8px; padding: 8px 8px 8px 16px; border-radius: 12px; background: color-mix(in srgb, var(--_dot) 11%, var(--bg, #ffffff)); }}",
        f".{c}__text {{ flex: 1 1 160px; min-width: 0; }}  .{c}__detail {{ margin: 0; color: color-mix(in srgb, var(--muted, #666e7b) 70%, var(--fg, #111318)); font-size: 13px; }}  .{c}__detail[hidden] {{ display: none; }}",
        f".{c}__acts {{ display: flex; gap: 6px; }}",
    ] + _tail(c)),
    note="Four fields and their bar, ready to try: change something, save it, or discard it and press Undo. The bar’s place is kept, so the card never changes height.",
))

# 2. Review: the bar opens to show each change, old and new
c = "savebar-review"
PATTERNS.append(dict(
    id="review", name="Review changes", family="Pattern", wide=True, tags=["pattern", "diff", "review", "settings"],
    html=f'''<form class="{c}" aria-label="Expense limits">
  <h3 class="{c}__title">Expense limits</h3>
  <div class="{c}__fields">
    <label class="{c}__field">Per person <input class="{c}__input" name="person" value="£400" data-was="£250" autocomplete="off"></label>
    <label class="{c}__field">Per team <input class="{c}__input" name="team" value="£6,000" data-was="£5,000" autocomplete="off"></label>
    <label class="{c}__field">Approval above <input class="{c}__input" name="above" value="£150" autocomplete="off"></label>
  </div>
  <div class="{c}__dock" role="region" aria-label="Unsaved changes" data-ug="savebar" data-state="dirty">
    <details class="{c}__more">
      <summary class="{c}__sum"><span class="{c}__status" role="status">2 unsaved changes</span></summary>
      <ul class="{c}__list"><li><span class="{c}__name">Per person</span> <del class="{c}__from">£250</del> <ins class="{c}__to">£400</ins></li><li><span class="{c}__name">Per team</span> <del class="{c}__from">£5,000</del> <ins class="{c}__to">£6,000</ins></li></ul>
    </details>
    <div class="{c}__acts">
      {_acts(c, "Save limits")}
    </div>
  </div>
</form>''',
    css="\n".join(_core(c, "520px") + _buttons(c, "36px", "999px") + _keep(c) + [
        f".{c}__title {{ padding: 24px 24px 0; }}",
        f".{c}__fields {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(min(130px, 100%), 1fr)); align-items: end; gap: 16px; padding: 20px 24px 28px; }}",
        f".{c}__dock {{ display: flex; flex-wrap: wrap; align-items: start; justify-content: space-between; gap: 8px; margin: 0 12px 12px; padding: 8px; border: 1px solid var(--line, #e5e7eb); border-radius: 22px; background: var(--bg, #ffffff); box-shadow: 0 16px 32px -18px rgba(16, 24, 40, .3); }}",
        f".{c}__more {{ flex: 1 1 180px; min-width: 0; }}  .{c}__sum {{ display: flex; align-items: center; gap: 8px; width: fit-content; min-height: 36px; padding-inline: 12px; border-radius: 999px; color: var(--_tone); cursor: pointer; list-style: none; }}  .{c}__sum::-webkit-details-marker {{ display: none; }}",
        f".{c}__sum:hover {{ background: color-mix(in srgb, var(--fg, #111318) 6%, transparent); }}  .{c}__sum:focus-visible {{ {_RING} }}",
        f".{c}__sum::after {{ content: \"\"; width: 7px; height: 7px; margin-top: -4px; border: solid currentColor; border-width: 0 1.5px 1.5px 0; transform: rotate(45deg); transition: transform .2s; }}  .{c}__more[open] .{c}__sum::after {{ margin-top: 3px; transform: rotate(-135deg); }}",
        f".{c}__list {{ display: grid; gap: 10px; margin: 0; padding: 12px 12px 8px; list-style: none; }}  .{c}__list:empty {{ display: none; }}",
        f".{c}__name {{ display: block; color: var(--muted, #666e7b); font-size: 13px; }}  .{c}__from {{ color: var(--muted, #666e7b); }}  .{c}__to {{ margin-inline-start: 6px; font-weight: 600; text-decoration: none; }}",
        f".{c}__acts {{ display: flex; gap: 4px; }}",
    ] + _tail(c, f".{c}__sum::after {{ transition: none; }} ")),
    note="The count opens into a list of every change, old value and new, so a mistake is seen before it is saved. For limits, prices and permissions.",
))

# 3. No buttons: it saves on its own and says so
c = "savebar-auto"
PATTERNS.append(dict(
    id="auto", name="Saves itself", family="Pattern", wide=True, tags=["pattern", "autosave", "draft", "note"],
    html=f'''<form class="{c}" aria-label="Meeting note">
  <div class="{c}__head">
    <h3 class="{c}__title">Tuesday planning</h3>
    <div class="{c}__dock" role="region" aria-label="Save status" data-ug="savebar" data-state="saved" data-auto="900" data-one="Editing…" data-other="Editing…" data-saved="Saved">
      <span class="{c}__mark" aria-hidden="true"></span>
      <p class="{c}__status" role="status">Saved</p>
      <button class="{c}__btn {c}__save" type="submit">Save</button>
    </div>
  </div>
  <textarea class="{c}__pad" name="note" rows="4" aria-label="Note">Move the Harbour visit to Thursday. Ask Priya for the new site map before then.</textarea>
</form>''',
    css="\n".join(_core(c, "460px") + _buttons(c, "28px", "999px") + [
        f".{c}__head {{ display: flex; align-items: center; justify-content: space-between; gap: 12px; padding: 20px 20px 0 24px; }}",
        f".{c}__dock {{ display: flex; flex: none; align-items: center; gap: 8px; padding: 4px 12px 4px 10px; border-radius: 999px; background: color-mix(in srgb, var(--_dot) 11%, var(--bg, #ffffff)); }}",
        f".{c}__status {{ color: color-mix(in srgb, var(--_tone) 88%, var(--fg, #111318)); font-size: 13px; }}",
        f".{c}__mark {{ box-sizing: border-box; width: 10px; height: 10px; border: 2px solid var(--_dot); border-radius: 50%; }}  .{c}__dock[data-state=\"saved\"] .{c}__mark {{ background: var(--_dot); }}",
        f".{c}__dock[data-state=\"saving\"] .{c}__mark {{ border-inline-end-color: transparent; animation: {c}-turn .8s linear infinite; }}",
        f"@keyframes {c}-turn {{ to {{ transform: rotate(1turn); }} }}",
        f".{c}__pad {{ display: block; box-sizing: border-box; width: calc(100% - 16px); margin: 8px; padding: 8px 16px 16px; border: 0; border-radius: 10px; background: none; color: var(--fg, #111318); font: inherit; font-size: 15px; line-height: 24px; resize: vertical; }}",
        f".{c}__pad:hover {{ background: color-mix(in srgb, var(--fg, #111318) 3%, transparent); }}  .{c}__pad:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }}",
    ] + _tail(c, f".{c}__dock[data-state=\"saving\"] .{c}__mark {{ animation-duration: 2.4s; }} ")),
    note="Nothing to press: it saves a moment after the last key and says Saved. Good for notes and drafts; not for prices or access, where people should decide.",
))

# 4. On a phone: switches, and two thumb-sized buttons across the bottom
c = "savebar-phone"
PATTERNS.append(dict(
    id="phone", name="Phone", family="Pattern", tags=["pattern", "phone", "touch", "switches"],
    html=f'''<form class="{c}" aria-label="Notifications">
  <h3 class="{c}__title">Notifications</h3>
  <div class="{c}__rows">
    <label class="{c}__row"><span data-label>Mentions</span><input class="{c}__switch" type="checkbox" role="switch" name="mentions" checked></label>
    <label class="{c}__row"><span data-label>Weekly summary</span><input class="{c}__switch" type="checkbox" role="switch" name="weekly"></label>
    <label class="{c}__row"><span data-label>New sign-in</span><input class="{c}__switch" type="checkbox" role="switch" name="sign-in" checked></label>
    <label class="{c}__row"><span data-label>Quiet hours</span><input class="{c}__input {c}__time" name="quiet" value="20:00 to 08:00" data-was="22:00 to 07:00" autocomplete="off"></label>
  </div>
  <div class="{c}__dock" role="region" aria-label="Unsaved changes" data-ug="savebar" data-state="dirty">
    <p class="{c}__status" role="status">1 unsaved change</p>
    <div class="{c}__acts">
      {_acts(c)}
    </div>
  </div>
</form>''',
    css="\n".join(_core(c, "340px") + _buttons(c, "48px", "14px") + _keep(c) + [
        f".{c} {{ border-radius: 28px; }}  .{c}__title {{ padding: 28px 24px 8px; font-size: 22px; line-height: 28px; }}",
        f".{c}__rows {{ padding: 0 24px 12px; }}  .{c}__row {{ display: flex; align-items: center; justify-content: space-between; gap: 12px; min-height: 52px; font-size: 15px; cursor: pointer; }}",
        f".{c}__switch {{ position: relative; box-sizing: border-box; flex: none; width: 46px; height: 28px; margin: 0; border: 2px solid var(--muted, #666e7b); border-radius: 999px; background: none; cursor: pointer; appearance: none; transition: background-color .2s, border-color .2s; }}",
        f".{c}__switch::before {{ content: \"\"; position: absolute; inset-block-start: 4px; inset-inline-start: 4px; width: 16px; height: 16px; border-radius: 50%; background: var(--muted, #666e7b); transition: inset-inline-start .2s cubic-bezier(.2, 0, 0, 1), background-color .2s; }}",
        f".{c}__switch:checked {{ border-color: var(--accent, #2f62e8); background: var(--accent, #2f62e8); }}  .{c}__switch:checked::before {{ inset-inline-start: 22px; background: var(--on-accent, #ffffff); }}  .{c}__switch:focus-visible {{ {_RING} }}",
        f".{c}__time {{ width: 150px; text-align: center; }}",
        f".{c}__dock {{ display: grid; gap: 10px; padding: 16px 16px calc(16px + env(safe-area-inset-bottom)); border-top: 1px solid var(--line, #e5e7eb); text-align: center; }}  .{c}__status {{ min-height: 20px; color: var(--_tone); }}",
        f".{c}__acts {{ display: grid; grid-template-columns: 1fr 1fr; gap: 8px; min-height: 48px; }}  .{c}__discard {{ background: color-mix(in srgb, var(--fg, #111318) 6%, transparent); }}",
    ] + _tail(c, f".{c}__switch, .{c}__switch::before {{ transition: none; }} ",
              f".{c}__switch {{ border-color: ButtonText; }} .{c}__switch:checked {{ border-color: Highlight; background: Highlight; forced-color-adjust: none; }} .{c}__switch::before {{ background: ButtonText; }} .{c}__switch:checked::before {{ background: HighlightText; }} ")),
    note="The message on its own line and two 48px buttons across the bottom, clear of the home bar. Flip a switch back and it stops counting.",
))

for _p in PATTERNS:
    _p["css"] = MODEL._flat.flat(_p["css"])
STYLES = LOOK_STYLES + PATTERNS

# Curation (styles/_retired.py): styles that are dated, repeat another style's idea or belong to another component
# are taken off the page here. Their definitions stay above, so removing one line from the list brings one back.
import importlib.util as _ru
from pathlib import Path as _RP
_rs = _ru.spec_from_file_location("_retired", _RP(__file__).with_name("_retired.py"))
_retired = _ru.module_from_spec(_rs)
_rs.loader.exec_module(_retired)
STYLES = _retired.keep(COMPONENT["slug"], STYLES, globals().get("MODEL"), COMPONENT)
