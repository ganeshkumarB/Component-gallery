"""Usage meters, covered end to end. The anatomy, the looks, the panel controls, every state and the edge cases live in
styles/_meter_model.py; tools/build.py renders them into the complete component page. STYLES keeps the default of
each look (for counts, the home tile and styles.css) plus the one-job patterns below, which are hand-built and
copied as they are."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_meter_model", _P(__file__).with_name("_meter_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    slug="meter",
    name="Usage meters",
    short="Meters",
    prefix="meter",
    blurb="Quota and capacity meters covered end to end: seats, storage and API calls in six looks, with words near and over the limit, breakdowns, unlimited plans and reset dates.",
    families=MODEL.FAMILIES + ["Pattern"],
)

LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "meter", "quota"],
         html=MODEL.pair(L), css=MODEL.look_css(L), note=L["note"], look=True)
    for L in MODEL.LOOKS
]

PATTERNS = [
    dict(
        id="native",
        name="Native meter",
        family="Pattern",
        tags=["native", "meter", "no-aria"],
        html='''<div class="meter-native">
  <label class="meter-native__row"><span class="meter-native__label">Storage</span>
    <meter class="meter-native__meter" min="0" max="100" low="90" high="100" optimum="0" value="94" aria-valuetext="94 GB of 100 GB, Almost full">94 GB of 100 GB</meter></label>
  <span class="meter-native__value" aria-hidden="true">94 GB of 100 GB · Almost full</span>
</div>''',
        css='''.meter-native { display: grid; gap: 6px; width: 100%; max-width: 320px; color: var(--fg, #111318); font-size: 13px; line-height: 1.4; }
.meter-native__row { display: grid; gap: 6px; }
.meter-native__label { font-weight: 500; }
.meter-native__meter { display: block; width: 100%; height: 10px; border: 0; border-radius: 999px; background: var(--line, #e5e7eb); }
.meter-native__meter::-webkit-meter-bar { height: 10px; border: 0; border-radius: 999px; background: var(--line, #e5e7eb); }
.meter-native__meter::-webkit-meter-optimum-value { border-radius: 999px; background: var(--accent, #2f62e8); }
.meter-native__meter::-webkit-meter-suboptimum-value { border-radius: 999px; background: var(--warning, #b54708); }
.meter-native__meter::-webkit-meter-even-less-good-value { border-radius: 999px; background: var(--danger, #b42318); }
.meter-native__meter::-moz-meter-bar { border-radius: 999px; background: var(--accent, #2f62e8); }
.meter-native__meter:-moz-meter-sub-optimum::-moz-meter-bar { background: var(--warning, #b54708); }
.meter-native__meter:-moz-meter-sub-sub-optimum::-moz-meter-bar { background: var(--danger, #b42318); }
.meter-native__value { color: var(--muted, #666e7b); font-variant-numeric: tabular-nums; }
@media (forced-colors: active) { .meter-native__meter { outline: 1px solid CanvasText; } }''',
        note="No ARIA needed: low, high and optimum pick the colour. It clamps at max, so it can't show over-limit usage; write the threshold word yourself.",
    ),
    dict(
        id="plan-usage",
        name="Plan usage list",
        family="Pattern",
        tags=["billing", "list", "aligned"],
        html='''<ul class="meter-plan-usage">
  <li class="meter-plan-usage__row"><span class="meter-plan-usage__name" aria-hidden="true">Seats</span><span class="meter-plan-usage__track" role="meter" aria-label="Seats" aria-valuemin="0" aria-valuemax="10" aria-valuenow="8" aria-valuetext="8 of 10" style="--_v: 80"></span><span class="meter-plan-usage__value" aria-hidden="true">8 of 10</span></li>
  <li class="meter-plan-usage__row meter-plan-usage__row--near"><span class="meter-plan-usage__name" aria-hidden="true">Storage <b class="meter-plan-usage__flag">Almost full</b></span><span class="meter-plan-usage__track" role="meter" aria-label="Storage" aria-valuemin="0" aria-valuemax="100" aria-valuenow="94" aria-valuetext="94 GB of 100 GB, Almost full" style="--_v: 94"></span><span class="meter-plan-usage__value" aria-hidden="true">94 GB of 100 GB</span></li>
  <li class="meter-plan-usage__row"><span class="meter-plan-usage__name" aria-hidden="true">API calls this month</span><span class="meter-plan-usage__track" role="meter" aria-label="API calls this month" aria-valuemin="0" aria-valuemax="50000" aria-valuenow="41200" aria-valuetext="41,200 of 50,000" style="--_v: 82"></span><span class="meter-plan-usage__value" aria-hidden="true">41,200 of 50,000</span></li>
</ul>''',
        css='''.meter-plan-usage { display: grid; grid-template-columns: minmax(0, 1fr) minmax(64px, 2fr) auto; gap: 12px 16px; align-items: center; width: 100%; max-width: 520px; margin: 0; padding: 0; list-style: none; color: var(--fg, #111318); font-size: 13px; line-height: 1.4; }
.meter-plan-usage__row { display: grid; grid-column: 1 / -1; grid-template-columns: subgrid; align-items: center; }
.meter-plan-usage__name { min-width: 0; font-weight: 500; overflow-wrap: anywhere; }
.meter-plan-usage__flag { display: block; color: var(--warning, #b54708); font-size: 12px; font-weight: 600; }
.meter-plan-usage__track { position: relative; height: 6px; overflow: hidden; border-radius: 999px; background: var(--line, #e5e7eb); }
.meter-plan-usage__track::before { content: ""; position: absolute; inset-block: 0; inset-inline-start: 0; width: calc(var(--_v, 0) * 1%); border-radius: inherit; background: var(--accent, #2f62e8); }
.meter-plan-usage__row--near .meter-plan-usage__track::before { background: var(--warning, #b54708); }
.meter-plan-usage__value { color: var(--muted, #666e7b); font-variant-numeric: tabular-nums; text-align: end; white-space: nowrap; }
@media (forced-colors: active) { .meter-plan-usage__track { forced-color-adjust: none; background: Canvas; outline: 1px solid CanvasText; } .meter-plan-usage__track::before { background: Highlight; } }''',
        note="Every quota of a plan in aligned columns, for a billing overview. Each meter carries its own name and value text, so the list reads as three meters.",
    ),
]

STYLES = LOOK_STYLES + PATTERNS


# Creative set: styles/_creative.py and styles/_creative_*.py
import importlib.util as _cu
from pathlib import Path as _CP
_cs = _cu.spec_from_file_location("_creative", _CP(__file__).with_name("_creative.py"))
_creative = _cu.module_from_spec(_cs)
_cs.loader.exec_module(_creative)
if _creative.CREATIVE.get("meter"):
    STYLES = list(STYLES) + _creative.CREATIVE["meter"]
    COMPONENT["families"] = list(COMPONENT["families"]) + ["Creative"]

# Spotlight set: styles/_spotlight.py
import importlib.util as _su
from pathlib import Path as _SP
_ss = _su.spec_from_file_location("_spotlight", _SP(__file__).with_name("_spotlight.py"))
_spotlight = _su.module_from_spec(_ss)
_ss.loader.exec_module(_spotlight)
if _spotlight.SPOTLIGHT.get("meter"):
    STYLES = list(STYLES) + _spotlight.SPOTLIGHT["meter"]
    COMPONENT["families"] = list(COMPONENT["families"]) + ["Spotlight"]

# Curation (styles/_retired.py): styles that are dated, repeat another style's idea or belong to another component
# are taken off the page here. Their definitions stay above, so removing one line from the list brings one back.
import importlib.util as _ru
from pathlib import Path as _RP
_rs = _ru.spec_from_file_location("_retired", _RP(__file__).with_name("_retired.py"))
_retired = _ru.module_from_spec(_rs)
_rs.loader.exec_module(_retired)
STYLES = _retired.keep(COMPONENT["slug"], STYLES, globals().get("MODEL"), COMPONENT)
