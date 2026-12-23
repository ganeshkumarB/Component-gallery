"""Radio buttons, covered end to end. The anatomy, the seven looks, layouts, sizes, every state and the edge cases
live in styles/_radio_model.py; tools/build.py renders them into the complete component page. STYLES keeps the
default of each look (for counts, the home tile and styles.css) plus the one-job patterns below, which are
hand-built and copied as they are. Every pattern is a real radio group: one name, one tab stop, arrow keys."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_radio_model", _P(__file__).with_name("_radio_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    slug="radio",
    name="Radio buttons",
    prefix="radio",
    blurb="Radio groups covered end to end: seven looks from a plain list to plan cards, three layouts, every state, and the edge cases of choosing exactly one.",
    families=MODEL.FAMILIES + ["Pattern"],
)

LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "choice", "form", "single"],
         html=MODEL.render(L, L.get("demo", {}), f"plan-{L['id']}"), css=MODEL.look_css(L), note=L["note"], look=True)
    for L in MODEL.LOOKS
]


def _ring(c):
    """The shared ring: a real radio drawn with appearance: none."""
    return (f".{c}__input {{ -webkit-appearance: none; appearance: none; flex: none; box-sizing: border-box; display: grid; place-content: center; width: 18px; height: 18px; margin: 0; border: 1.5px solid var(--muted, #666e7b); border-radius: 50%; background: var(--bg, #fff); cursor: inherit; transition: border-color .12s; }}\n"
            f".{c}__input::before {{ content: \"\"; width: 8px; height: 8px; border-radius: 50%; background: var(--accent, #2f62e8); transform: scale(0); transition: transform .12s ease-out; }}\n"
            f".{c}__input:checked {{ border-color: var(--accent, #2f62e8); }}\n"
            f".{c}__input:checked::before {{ transform: scale(1); }}\n"
            f".{c}__input:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}")


def _legend(c):
    return (f".{c} {{ min-width: 0; margin: 0; padding: 0; border: 0; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}\n"
            f".{c}__legend {{ float: inline-start; width: 100%; margin: 0 0 10px; padding: 0; font-size: 13px; font-weight: 600; line-height: 18px; }}\n"
            f".{c}__legend + * {{ clear: both; }}")


PATTERNS = [
    dict(
        id="plan-picker",
        name="Plan picker",
        family="Pattern",
        tags=["pricing", "cards", "billing"],
        html='''<fieldset class="radio-plan-picker">
  <legend class="radio-plan-picker__legend">Choose a plan</legend>
  <div class="radio-plan-picker__list">
    <label class="radio-plan-picker__plan"><input class="radio-plan-picker__input" type="radio" name="plan-picker" value="starter"><span class="radio-plan-picker__name">Starter</span><span class="radio-plan-picker__price">$0<small> / month</small></span><span class="radio-plan-picker__desc">3 projects, 5 members</span></label>
    <label class="radio-plan-picker__plan"><input class="radio-plan-picker__input" type="radio" name="plan-picker" value="team" checked><span class="radio-plan-picker__name">Team <span class="radio-plan-picker__tag">Most chosen</span></span><span class="radio-plan-picker__price">$12<small> / seat</small></span><span class="radio-plan-picker__desc">Unlimited projects, SSO</span></label>
    <label class="radio-plan-picker__plan"><input class="radio-plan-picker__input" type="radio" name="plan-picker" value="enterprise"><span class="radio-plan-picker__name">Enterprise</span><span class="radio-plan-picker__price">Custom</span><span class="radio-plan-picker__desc">SCIM, data residency</span></label>
  </div>
</fieldset>''',
        css=_legend("radio-plan-picker") + "\n" + _ring("radio-plan-picker") + '''
.radio-plan-picker__list { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 150px), 1fr)); gap: 8px; }
.radio-plan-picker__plan { position: relative; display: grid; align-content: start; gap: 4px; padding: 14px; padding-inline-end: 40px; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg, #fff); cursor: pointer; transition: border-color .15s, box-shadow .15s; }
.radio-plan-picker__plan .radio-plan-picker__input { position: absolute; top: 14px; inset-inline-end: 14px; }
.radio-plan-picker__plan:hover:not(:has(:checked)) { border-color: var(--muted, #666e7b); }
.radio-plan-picker__plan:has(:checked) { border-color: var(--accent, #2f62e8); box-shadow: inset 0 0 0 1px var(--accent, #2f62e8); }
.radio-plan-picker__name { display: flex; flex-wrap: wrap; align-items: center; gap: 6px; font-weight: 600; }
.radio-plan-picker__tag { padding: 1px 6px; border-radius: 999px; background: var(--bg-2, #f4f5f7); color: var(--muted, #666e7b); font-size: 11px; font-weight: 600; line-height: 16px; }
.radio-plan-picker__price { font-size: 22px; font-weight: 700; line-height: 28px; font-variant-numeric: tabular-nums; }
.radio-plan-picker__price small { color: var(--muted, #666e7b); font-size: 12px; font-weight: 500; }
.radio-plan-picker__desc { color: var(--muted, #666e7b); font-size: 12px; line-height: 16px; }
@media (prefers-reduced-motion: reduce) { .radio-plan-picker__plan, .radio-plan-picker__input, .radio-plan-picker__input::before { transition: none; } }
@media (forced-colors: active) { .radio-plan-picker__input { forced-color-adjust: none; border-color: ButtonText; background: Canvas; } .radio-plan-picker__input::before { background: HighlightText; } .radio-plan-picker__input:checked { border-color: Highlight; background: Highlight; } .radio-plan-picker__plan:has(:checked) { border: 2px solid Highlight; } }''',
        note="Plans side by side with the price as the biggest thing on each card. The whole card is the label; links like Compare plans go after the group, never inside a card.",
    ),
    dict(
        id="delivery",
        name="Delivery options",
        family="Pattern",
        tags=["checkout", "list", "icon"],
        html='''<fieldset class="radio-delivery">
  <legend class="radio-delivery__legend">Delivery</legend>
  <div class="radio-delivery__list">
    <label class="radio-delivery__row"><input class="radio-delivery__input" type="radio" name="delivery" value="standard" checked><span class="radio-delivery__text"><span class="radio-delivery__label">Standard</span><span class="radio-delivery__desc">Arrives Thu, 24 Dec</span></span><span class="radio-delivery__price">Free</span></label>
    <label class="radio-delivery__row"><input class="radio-delivery__input" type="radio" name="delivery" value="express"><span class="radio-delivery__text"><span class="radio-delivery__label">Express</span><span class="radio-delivery__desc">Arrives tomorrow by 6 pm</span></span><span class="radio-delivery__price">$9.00</span></label>
    <label class="radio-delivery__row"><input class="radio-delivery__input" type="radio" name="delivery" value="pickup"><span class="radio-delivery__text"><span class="radio-delivery__label">Pick up in store</span><span class="radio-delivery__desc">Ready in 2 hours, Market St</span></span><span class="radio-delivery__price">Free</span></label>
  </div>
</fieldset>''',
        css=_legend("radio-delivery") + "\n" + _ring("radio-delivery") + '''
.radio-delivery__list { border: 1px solid var(--line, #e5e7eb); border-radius: 10px; overflow: hidden; }
.radio-delivery__row { display: flex; align-items: flex-start; gap: 12px; padding: 12px 14px; cursor: pointer; transition: background-color .15s; }
.radio-delivery__row + .radio-delivery__row { border-top: 1px solid var(--line, #e5e7eb); }
.radio-delivery__row .radio-delivery__input { margin-top: 1px; }
.radio-delivery__row:hover:not(:has(:checked)) { background: var(--bg-2, #f4f5f7); }
.radio-delivery__row:has(:checked) { background: color-mix(in srgb, var(--accent, #2f62e8) 8%, var(--bg, #fff)); }
.radio-delivery__text { display: grid; gap: 2px; min-width: 0; }
.radio-delivery__label { font-weight: 500; }
.radio-delivery__desc { color: var(--muted, #666e7b); font-size: 12px; line-height: 16px; }
.radio-delivery__price { margin-inline-start: auto; padding-inline-start: 12px; font-weight: 600; font-variant-numeric: tabular-nums; white-space: nowrap; }
@media (prefers-reduced-motion: reduce) { .radio-delivery__row, .radio-delivery__input, .radio-delivery__input::before { transition: none; } }
@media (forced-colors: active) { .radio-delivery__input { forced-color-adjust: none; border-color: ButtonText; background: Canvas; } .radio-delivery__input::before { background: HighlightText; } .radio-delivery__input:checked { border-color: Highlight; background: Highlight; } }''',
        note="A joined list for checkout: the date says what each option means, the price sits at the end where the eye compares it. Rows tint when chosen.",
    ),
    dict(
        id="likert",
        name="Agreement scale",
        family="Pattern",
        tags=["survey", "scale", "research"],
        html='''<fieldset class="radio-likert">
  <legend class="radio-likert__legend">The new navigation is easy to use</legend>
  <div class="radio-likert__scale">
    <label class="radio-likert__point"><input class="radio-likert__input" type="radio" name="likert" value="1"><span class="radio-likert__label">Strongly disagree</span></label>
    <label class="radio-likert__point"><input class="radio-likert__input" type="radio" name="likert" value="2"><span class="radio-likert__label">Disagree</span></label>
    <label class="radio-likert__point"><input class="radio-likert__input" type="radio" name="likert" value="3"><span class="radio-likert__label">Neutral</span></label>
    <label class="radio-likert__point"><input class="radio-likert__input" type="radio" name="likert" value="4" checked><span class="radio-likert__label">Agree</span></label>
    <label class="radio-likert__point"><input class="radio-likert__input" type="radio" name="likert" value="5"><span class="radio-likert__label">Strongly agree</span></label>
  </div>
</fieldset>''',
        css=_legend("radio-likert") + "\n" + _ring("radio-likert") + '''
.radio-likert__scale { position: relative; display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); }
.radio-likert__scale::before { content: ""; position: absolute; top: 20px; inset-inline: 10%; height: 1px; background: var(--line, #e5e7eb); }
.radio-likert__point { position: relative; display: grid; justify-items: center; gap: 6px; padding: 10px 2px 6px; border-radius: 8px; text-align: center; cursor: pointer; }
.radio-likert__point .radio-likert__input { width: 22px; height: 22px; margin-top: -2px; }
.radio-likert__point .radio-likert__input::before { width: 10px; height: 10px; }
.radio-likert__point:hover:not(:has(:checked)) { background: var(--bg-2, #f4f5f7); }
.radio-likert__label { color: var(--muted, #666e7b); font-size: 12px; line-height: 16px; overflow-wrap: anywhere; }
.radio-likert__point:has(:checked) .radio-likert__label { color: var(--fg, #111318); font-weight: 600; }
@media (max-width: 420px) { .radio-likert__scale { grid-template-columns: 1fr; } .radio-likert__scale::before { display: none; } .radio-likert__point { grid-auto-flow: column; justify-content: start; justify-items: start; text-align: start; } }
@media (prefers-reduced-motion: reduce) { .radio-likert__input, .radio-likert__input::before { transition: none; } }
@media (forced-colors: active) { .radio-likert__input { forced-color-adjust: none; border-color: ButtonText; background: Canvas; } .radio-likert__input::before { background: HighlightText; } .radio-likert__input:checked { border-color: Highlight; background: Highlight; } }''',
        note="Five points on a line, every one labelled in words, so the scale doesn't depend on reading the ends. Stacks into a list on narrow screens; nothing preselected in a real survey.",
    ),
    dict(
        id="layout-choice",
        name="Picture choice",
        family="Pattern",
        tags=["visual", "settings", "layout"],
        html='''<fieldset class="radio-layout-choice">
  <legend class="radio-layout-choice__legend">Default view</legend>
  <div class="radio-layout-choice__list">
    <label class="radio-layout-choice__item"><input class="radio-layout-choice__input" type="radio" name="layout-choice" value="list" checked><span class="radio-layout-choice__art radio-layout-choice__art--list" aria-hidden="true"><i></i><i></i><i></i></span><span class="radio-layout-choice__label">List</span></label>
    <label class="radio-layout-choice__item"><input class="radio-layout-choice__input" type="radio" name="layout-choice" value="board"><span class="radio-layout-choice__art radio-layout-choice__art--board" aria-hidden="true"><i></i><i></i><i></i></span><span class="radio-layout-choice__label">Board</span></label>
    <label class="radio-layout-choice__item"><input class="radio-layout-choice__input" type="radio" name="layout-choice" value="grid"><span class="radio-layout-choice__art radio-layout-choice__art--grid" aria-hidden="true"><i></i><i></i><i></i><i></i></span><span class="radio-layout-choice__label">Grid</span></label>
  </div>
</fieldset>''',
        css=_legend("radio-layout-choice") + "\n" + _ring("radio-layout-choice") + '''
.radio-layout-choice__list { display: flex; flex-wrap: wrap; gap: 10px; }
.radio-layout-choice__item { display: grid; grid-template-columns: auto 1fr; align-items: center; gap: 8px 8px; width: 120px; max-width: 100%; cursor: pointer; }
.radio-layout-choice__art { grid-column: 1 / -1; order: -1; box-sizing: border-box; display: grid; gap: 4px; height: 72px; padding: 10px; border: 1px solid var(--line, #e5e7eb); border-radius: 8px; background: var(--bg-2, #f4f5f7); transition: border-color .15s, box-shadow .15s; }
.radio-layout-choice__art i { border-radius: 3px; background: color-mix(in srgb, var(--muted, #666e7b) 35%, transparent); }
.radio-layout-choice__art--list { grid-template-rows: repeat(3, 1fr); }
.radio-layout-choice__art--board { grid-template-columns: repeat(3, 1fr); }
.radio-layout-choice__art--grid { grid-template-columns: repeat(2, 1fr); }
.radio-layout-choice__item:hover:not(:has(:checked)) .radio-layout-choice__art { border-color: var(--muted, #666e7b); }
.radio-layout-choice__item:has(:checked) .radio-layout-choice__art { border-color: var(--accent, #2f62e8); box-shadow: inset 0 0 0 1px var(--accent, #2f62e8); }
.radio-layout-choice__item:has(:checked) .radio-layout-choice__art i { background: color-mix(in srgb, var(--accent, #2f62e8) 45%, transparent); }
.radio-layout-choice__label { font-weight: 500; }
@media (prefers-reduced-motion: reduce) { .radio-layout-choice__art, .radio-layout-choice__input, .radio-layout-choice__input::before { transition: none; } }
@media (forced-colors: active) { .radio-layout-choice__input { forced-color-adjust: none; border-color: ButtonText; background: Canvas; } .radio-layout-choice__input::before { background: HighlightText; } .radio-layout-choice__input:checked { border-color: Highlight; background: Highlight; } .radio-layout-choice__art i { forced-color-adjust: none; background: GrayText; } .radio-layout-choice__item:has(:checked) .radio-layout-choice__art { border: 2px solid Highlight; } }''',
        note="A small picture of each option above a labelled radio. The picture is decoration (aria-hidden); the word under it is the name, so it still works for a screen reader.",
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
