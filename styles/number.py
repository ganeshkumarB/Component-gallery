"""Number inputs, covered end to end. The anatomy, the six looks, stepper placement, sizes, every state and the
edge cases live in styles/_number_model.py; tools/build.py renders them into the complete component page. STYLES
keeps the default of each look (for counts, the home tile and styles.css) plus the one-job pattern below, which
is hand-built and copied as it is. Every look is a text input with role="spinbutton"; number.js adds the keys,
the − and + buttons, checking and locale formatting."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_number_model", _P(__file__).with_name("_number_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    slug="number",
    name="Number inputs",
    prefix="num",
    blurb="Number fields covered end to end: six looks, steppers, locale formats, limits and the edge cases real forms hit.",
    families=MODEL.FAMILIES + ["Pattern"],
)

LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "number", "stepper", "form"],
         html=MODEL.render(L, {}), css=MODEL.look_css(L), note=L["note"], look=True)
    for L in MODEL.LOOKS
]

PATTERNS = [
    dict(
        id="range-pair",
        name="Min and max",
        family="Pattern",
        tags=["filter", "range", "currency"],
        html='''<fieldset class="num-range-pair">
  <legend class="num-range-pair__legend">Order value (USD)</legend>
  <label class="num-range-pair__item"><span class="num-range-pair__text">From</span>
    <span class="num-range-pair__box"><span class="num-range-pair__affix" aria-hidden="true">$</span><input class="num-range-pair__field" type="text" inputmode="decimal" value="250" autocomplete="off" spellcheck="false"></span></label>
  <span class="num-range-pair__dash" aria-hidden="true">–</span>
  <label class="num-range-pair__item"><span class="num-range-pair__text">To</span>
    <span class="num-range-pair__box"><span class="num-range-pair__affix" aria-hidden="true">$</span><input class="num-range-pair__field" type="text" inputmode="decimal" value="5,000" autocomplete="off" spellcheck="false"></span></label>
</fieldset>''',
        css='''.num-range-pair { --_k: var(--density, 1); display: grid; grid-template-columns: 1fr auto 1fr; align-items: end; gap: calc(6px * var(--_k)) calc(8px * var(--_k)); width: 280px; max-width: 100%; min-width: 0; margin: 0; padding: 0; border: 0; color: var(--fg, #111318); font-size: 14px; }
.num-range-pair__legend { grid-column: 1 / -1; margin-bottom: 6px; padding: 0; font-size: 13px; font-weight: 500; line-height: 18px; }
.num-range-pair__item { display: grid; gap: 4px; min-width: 0; }
.num-range-pair__text { color: var(--muted, #666e7b); font-size: 12px; line-height: 16px; }
.num-range-pair__box { display: flex; align-items: center; box-sizing: border-box; min-height: calc(40px * var(--_k)); padding-inline: calc(10px * var(--_k)); border: 1px solid var(--muted, #666e7b); border-radius: 8px; background: var(--bg, #ffffff); cursor: text; transition: border-color .15s; }
.num-range-pair__box:hover { border-color: var(--fg, #111318); }
.num-range-pair__box:focus-within { border-color: var(--accent, #2f62e8); outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }
.num-range-pair__affix { flex: none; padding-inline-end: 4px; color: var(--muted, #666e7b); }
.num-range-pair__field { flex: 1; width: 100%; min-width: 0; align-self: stretch; margin: 0; padding: 0; border: 0; background: transparent; color: inherit; font: inherit; font-variant-numeric: tabular-nums; }
.num-range-pair__field:focus-visible { outline: none; }
.num-range-pair__dash { padding-bottom: calc(10px * var(--_k)); color: var(--muted, #666e7b); }
@media (pointer: coarse) { .num-range-pair__box { min-height: 44px; } .num-range-pair__field { font-size: 16px; } }
@media (prefers-reduced-motion: reduce) { .num-range-pair__box { transition: none; } }
@media (forced-colors: active) { .num-range-pair__box { border-color: CanvasText; } .num-range-pair__box:focus-within { outline-color: Highlight; } }''',
        note="For filters: two plain fields in a fieldset, without steppers, because a range is typed, not nudged. Check that From is no more than To on blur, and say which one to change.",
    ),
]

STYLES = LOOK_STYLES + PATTERNS


# Creative set: styles/_creative.py and styles/_creative_*.py
import importlib.util as _cu
from pathlib import Path as _CP
_cs = _cu.spec_from_file_location("_creative", _CP(__file__).with_name("_creative.py"))
_creative = _cu.module_from_spec(_cs)
_cs.loader.exec_module(_creative)
if _creative.CREATIVE.get("number"):
    STYLES = list(STYLES) + _creative.CREATIVE["number"]
    COMPONENT["families"] = list(COMPONENT["families"]) + ["Creative"]

# Curation (styles/_retired.py): styles that are dated, repeat another style's idea or belong to another component
# are taken off the page here. Their definitions stay above, so removing one line from the list brings one back.
import importlib.util as _ru
from pathlib import Path as _RP
_rs = _ru.spec_from_file_location("_retired", _RP(__file__).with_name("_retired.py"))
_retired = _ru.module_from_spec(_rs)
_rs.loader.exec_module(_retired)
STYLES = _retired.keep(COMPONENT["slug"], STYLES, globals().get("MODEL"), COMPONENT)
