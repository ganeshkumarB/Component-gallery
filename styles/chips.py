"""Chips, covered end to end. The anatomy, the four kinds, six looks, wrap or scroll, sizes, every state and the edge
cases live in styles/_chips_model.py; tools/build.py renders them into the complete component page. STYLES keeps
the default of each look (for counts, the home tile and styles.css) plus the one-job patterns below, which are
hand-built and copied as they are."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_chips_model", _P(__file__).with_name("_chips_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    slug="chips",
    name="Chips",
    prefix="chip",
    blurb="Chips covered end to end: filter, choice, input and action chips in six looks, wrap or scroll, three sizes, every state, and the edge cases of chip rows.",
    families=MODEL.FAMILIES + ["Pattern"],
)

LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "filter", "choice", "chip"],
         html=MODEL.render(L, dict(show_legend=True, counts=True), f"status-{L['id']}"), css=MODEL.look_css(L), note=L["note"], look=True)
    for L in MODEL.LOOKS
]

_HIDE = "position: absolute; width: 1px; height: 1px; margin: -1px; padding: 0; overflow: hidden; clip-path: inset(50%); white-space: nowrap;"
_X = '<svg aria-hidden="true" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"><path d="M17 7 7 17M7 7l10 10"/></svg>'


def _set(c, legend=True):
    leg = (f".{c}__legend {{ float: inline-start; width: 100%; margin: 0 0 8px; padding: 0; font-size: 13px; font-weight: 600; line-height: 18px; }}\n.{c}__legend + * {{ clear: both; }}"
           if legend else f".{c}__legend {{ {_HIDE} }}")
    return f".{c} {{ min-width: 0; margin: 0; padding: 0; border: 0; color: var(--fg, #111318); font-size: 13px; line-height: 18px; }}\n{leg}"


def _hidden_input(c):
    return f".{c}__input {{ position: absolute; opacity: 0; width: 1px; height: 1px; margin: 0; pointer-events: none; }}"


_SLOTS = [("0900", "9:00", False), ("0930", "9:30", True), ("1000", "10:00", False), ("1030", "10:30", False), ("1100", "11:00", True), ("1130", "11:30", False)]
_SIZES = [("xs", "XS", True), ("s", "S", False), ("m", "M", False), ("l", "L", False), ("xl", "XL", False)]
_ACTIVE = [("Status", "Open"), ("Owner", "Priya Nair"), ("Due", "This week")]

PATTERNS = [
    dict(
        id="smart-replies",
        name="Smart replies",
        family="Pattern",
        tags=["action", "suggestion", "ai"],
        html='''<fieldset class="chip-smart-replies">
  <legend class="chip-smart-replies__legend">Suggested replies</legend>
  <div class="chip-smart-replies__list">
    <button class="chip-smart-replies__chip" type="button">Sounds good, thanks!</button>
    <button class="chip-smart-replies__chip" type="button">Can we move it to Friday?</button>
    <button class="chip-smart-replies__chip" type="button">I'll take a look today</button>
  </div>
</fieldset>''',
        css=_set("chip-smart-replies", legend=False) + '''
.chip-smart-replies__list { display: flex; gap: 8px; overflow-x: auto; padding: 3px; margin: -3px; scrollbar-width: none; }
.chip-smart-replies__chip { flex: none; min-height: 36px; padding: 0 14px; border: 1px solid color-mix(in srgb, var(--accent, #2f62e8) 45%, var(--line, #e5e7eb)); border-radius: 17px 17px 17px 4px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; font-weight: 500; white-space: nowrap; cursor: pointer; transition: background-color .15s, border-color .15s; }
.chip-smart-replies__chip:hover { border-color: var(--accent, #2f62e8); background: color-mix(in srgb, var(--accent, #2f62e8) 8%, var(--bg, #fff)); }
.chip-smart-replies__chip:active { scale: .97; }
.chip-smart-replies__chip:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }
.chip-smart-replies__chip:dir(rtl) { border-radius: 17px 17px 4px 17px; }
@media (prefers-reduced-motion: reduce) { .chip-smart-replies__chip { transition: none; } .chip-smart-replies__chip:active { scale: none; } }
@media (forced-colors: active) { .chip-smart-replies__chip { border-color: ButtonText; } }''',
        note="Action chips shaped like the start of a message bubble, in one row that scrolls on narrow screens. Pressing one sends or inserts the reply; each is a real button.",
    ),
    dict(
        id="time-slots",
        name="Time slots",
        family="Pattern",
        tags=["choice", "booking", "grid"],
        html='''<fieldset class="chip-time-slots">
  <legend class="chip-time-slots__legend">Thursday, 24 December</legend>
  <div class="chip-time-slots__list">
''' + "\n".join(f'    <label class="chip-time-slots__chip"><input class="chip-time-slots__input" type="radio" name="time-slots" value="{v}"{" disabled" if off else ""}{" checked" if v == "1000" else ""}><span class="chip-time-slots__label">{t}</span></label>' for v, t, off in _SLOTS) + '''
  </div>
  <p class="chip-time-slots__note">Times in London (GMT). Struck-through times are booked.</p>
</fieldset>''',
        css=_set("chip-time-slots") + "\n" + _hidden_input("chip-time-slots") + '''
.chip-time-slots__list { display: grid; grid-template-columns: repeat(auto-fill, minmax(84px, 1fr)); gap: 8px; }
.chip-time-slots__chip { position: relative; display: grid; place-items: center; min-height: 40px; border: 1px solid var(--muted, #666e7b); border-radius: 8px; font-weight: 600; font-variant-numeric: tabular-nums; cursor: pointer; transition: background-color .15s, border-color .15s; }
.chip-time-slots__chip:hover:not(:has(:checked)):not(:has(:disabled)) { background: var(--bg-2, #f4f5f7); }
.chip-time-slots__chip:has(:checked) { border-color: var(--accent, #2f62e8); background: var(--accent, #2f62e8); }
.chip-time-slots__input:checked + .chip-time-slots__label { color: var(--on-accent, #fff); }
.chip-time-slots__chip:has(:focus-visible) { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }
.chip-time-slots__chip:has(:disabled) { border-style: dashed; color: var(--muted, #666e7b); cursor: not-allowed; }
.chip-time-slots__input:disabled + .chip-time-slots__label { text-decoration: line-through; }
.chip-time-slots__note { margin: 8px 0 0; color: var(--muted, #666e7b); font-size: 12px; line-height: 16px; }
@media (prefers-reduced-motion: reduce) { .chip-time-slots__chip { transition: none; } }
@media (forced-colors: active) { .chip-time-slots__chip { forced-color-adjust: none; border-color: ButtonText; background: Canvas; color: ButtonText; } .chip-time-slots__chip:has(:checked) { border-color: Highlight; background: Highlight; } .chip-time-slots__input:checked + .chip-time-slots__label { color: HighlightText; } .chip-time-slots__chip:has(:disabled) { border-color: GrayText; color: GrayText; } }''',
        note="Choice chips in a grid for booking a time: one radio group, so the arrow keys walk the slots. Booked times are disabled, dashed and struck through, so it isn't colour alone.",
    ),
    dict(
        id="size-picker",
        name="Size picker",
        family="Pattern",
        tags=["choice", "commerce", "compact"],
        html='''<fieldset class="chip-size-picker">
  <legend class="chip-size-picker__legend">Size</legend>
  <div class="chip-size-picker__list">
''' + "\n".join(f'    <label class="chip-size-picker__chip"><input class="chip-size-picker__input" type="radio" name="size-picker" value="{v}"{" disabled" if off else ""}{" checked" if v == "m" else ""}><span class="chip-size-picker__label">{t}</span>{'<span class="chip-size-picker__out">, sold out</span>' if off else ""}</label>' for v, t, off in _SIZES) + '''
  </div>
</fieldset>''',
        css=_set("chip-size-picker") + "\n" + _hidden_input("chip-size-picker") + '''
.chip-size-picker__list { display: flex; flex-wrap: wrap; gap: 8px; }
.chip-size-picker__chip { position: relative; display: grid; place-items: center; min-width: 48px; min-height: 44px; box-sizing: border-box; padding: 0 10px; border: 1px solid var(--line, #e5e7eb); border-radius: 6px; font-weight: 600; cursor: pointer; transition: border-color .15s, box-shadow .15s; }
.chip-size-picker__chip:hover:not(:has(:checked)):not(:has(:disabled)) { border-color: var(--fg, #111318); }
.chip-size-picker__chip:has(:checked) { border-color: var(--fg, #111318); box-shadow: inset 0 0 0 1px var(--fg, #111318); }
.chip-size-picker__chip:has(:focus-visible) { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }
.chip-size-picker__chip:has(:disabled) { color: var(--muted, #666e7b); background: linear-gradient(to top right, transparent calc(50% - .5px), var(--line, #e5e7eb) 50%, transparent calc(50% + .5px)); cursor: not-allowed; }
.chip-size-picker__out { {HIDE} }
@media (prefers-reduced-motion: reduce) { .chip-size-picker__chip { transition: none; } }
@media (forced-colors: active) { .chip-size-picker__chip { forced-color-adjust: none; border-color: ButtonText; color: ButtonText; } .chip-size-picker__chip:has(:checked) { border-color: Highlight; box-shadow: inset 0 0 0 2px Highlight; } .chip-size-picker__input:checked + .chip-size-picker__label { color: Highlight; } .chip-size-picker__chip:has(:disabled) { color: GrayText; background: none; } }'''.replace("{HIDE}", _HIDE),
        note="Sizes as square choice chips with a heavier edge for the chosen one. A sold-out size stays in place, crossed through, and screen readers hear “Sold out”.",
    ),
    dict(
        id="active-filters",
        name="Active filters",
        family="Pattern",
        tags=["input", "removable", "table"],
        html='''<fieldset class="chip-active-filters">
  <legend class="chip-active-filters__legend">Active filters</legend>
  <div class="chip-active-filters__list">
''' + "\n".join(f'    <span class="chip-active-filters__chip"><span class="chip-active-filters__key">{k}:</span> {v}<button class="chip-active-filters__remove" type="button" data-ug="remove" aria-label="Remove filter {k}: {v}">{_X}</button></span>' for k, v in _ACTIVE) + '''
    <button class="chip-active-filters__clear" type="button" data-ug="clear">Clear all</button>
  </div>
</fieldset>''',
        css=_set("chip-active-filters", legend=False) + '''
.chip-active-filters__list { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; }
.chip-active-filters__chip { display: inline-flex; align-items: center; gap: 4px; min-height: 30px; box-sizing: border-box; padding-inline: 10px 3px; border: 1px solid var(--line, #e5e7eb); border-radius: 6px; background: var(--bg-2, #f4f5f7); font-weight: 600; }
.chip-active-filters__key { color: var(--muted, #666e7b); font-weight: 500; }
.chip-active-filters__remove { display: grid; place-items: center; width: 24px; height: 24px; margin-inline-start: 2px; padding: 0; border: 0; border-radius: 4px; background: transparent; color: var(--muted, #666e7b); cursor: pointer; transition: background-color .15s, color .15s; }
.chip-active-filters__remove:hover { background: color-mix(in srgb, var(--fg, #111318) 10%, transparent); color: var(--fg, #111318); }
.chip-active-filters__remove:focus-visible, .chip-active-filters__clear:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }
.chip-active-filters__clear { min-height: 36px; padding: 0 6px; border: 0; background: transparent; color: var(--fg, #111318); font: inherit; font-weight: 500; text-decoration: underline; text-underline-offset: 3px; cursor: pointer; }
.chip-active-filters__clear:hover { text-decoration-thickness: 2px; }
@media (prefers-reduced-motion: reduce) { .chip-active-filters__remove { transition: none; } }
@media (forced-colors: active) { .chip-active-filters__chip { border-color: ButtonText; } .chip-active-filters__remove { color: ButtonText; } }''',
        note="The filters on a table, each as field: value with its own Remove, and Clear all at the end. Remove names the whole filter, and chips.js moves focus to the next one.",
    ),
]

STYLES = LOOK_STYLES + PATTERNS

# Curation (styles/_retired.py): styles that are dated, repeat another style's idea or belong to another component
# are taken off the page here. Their definitions stay above, so removing one line from the list brings one back.
import importlib.util as _ru
from pathlib import Path as _RP
_rs = _ru.spec_from_file_location("_retired", _RP(__file__).with_name("_retired.py"))
_retired = _ru.module_from_spec(_rs)
_rs.loader.exec_module(_retired)
STYLES = _retired.keep(COMPONENT["slug"], STYLES, globals().get("MODEL"), COMPONENT)
