"""Stat cards, covered end to end. The anatomy, the looks, the panel controls, every state and the edge cases live in
styles/_stat_model.py; tools/build.py renders them into the complete component page. STYLES keeps the default of
each look (for counts, the home tile and styles.css) plus the one-job patterns below, which are hand-built and
copied as they are."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_stat_model", _P(__file__).with_name("_stat_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    slug="stat",
    name="Stat cards",
    short="Stat cards",
    prefix="stat",
    blurb="KPI tiles covered end to end: six looks, link tiles, metrics where up is bad, loading, empty, failed, stale and hidden figures, and real number formats.",
    families=MODEL.FAMILIES + ["Pattern"],
)

LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "kpi"],
         html=MODEL.render(L, {"spark": True}, f"mrr-{L['id']}"), css=MODEL.look_css(L), note=L["note"], look=True)
    for L in MODEL.LOOKS
]

PATTERNS = [
    dict(
        id="goal-meter",
        name="Goal meter",
        family="Pattern",
        tags=["target", "quota", "progress"],
        html='''<article class="stat-goal-meter">
  <h3 class="stat-goal-meter__label">Q4 quota, Marcus Lee</h3>
  <p class="stat-goal-meter__value">$1.08M <span class="stat-goal-meter__of">of $1.5M target</span></p>
  <span class="stat-goal-meter__track" aria-hidden="true"><span class="stat-goal-meter__fill"></span><span class="stat-goal-meter__pace"></span></span>
  <p class="stat-goal-meter__foot"><span>72% reached</span><span>On pace for 81%</span></p>
</article>''',
        css='''.stat-goal-meter { --_k: var(--density, 1); box-sizing: border-box; width: 256px; max-width: 100%; padding: calc(16px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #ffffff); color: var(--fg, #111318); }
.stat-goal-meter__label { margin: 0 0 calc(6px * var(--_k)); color: var(--muted, #666e7b); font-size: 13px; font-weight: 500; line-height: 18px; }
.stat-goal-meter__value { display: flex; flex-wrap: wrap; align-items: baseline; gap: 0 6px; margin: 0 0 calc(10px * var(--_k)); font-size: 28px; font-weight: 600; line-height: 32px; letter-spacing: -.015em; font-variant-numeric: tabular-nums; }
.stat-goal-meter__of { color: var(--muted, #666e7b); font-size: 13px; font-weight: 500; letter-spacing: 0; }
.stat-goal-meter__track { position: relative; display: block; height: 8px; border-radius: 4px; background: var(--bg-2, #f4f5f7); box-shadow: inset 0 0 0 1px var(--line, #e5e7eb); }
.stat-goal-meter__fill { display: block; width: 72%; height: 100%; border-radius: inherit; background: var(--accent, #2f62e8); }
.stat-goal-meter__pace { position: absolute; inset-block: -3px; inset-inline-start: 81%; width: 2px; border-radius: 1px; background: var(--fg, #111318); }
.stat-goal-meter__foot { display: flex; flex-wrap: wrap; justify-content: space-between; gap: 2px 12px; margin: calc(8px * var(--_k)) 0 0; color: var(--muted, #666e7b); font-size: 12px; line-height: 16px; font-variant-numeric: tabular-nums; }
.stat-goal-meter__foot span:first-child { color: var(--fg, #111318); font-weight: 600; }
@media (forced-colors: active) { .stat-goal-meter { border-color: CanvasText; } .stat-goal-meter__track { border: 1px solid CanvasText; } .stat-goal-meter__fill, .stat-goal-meter__pace { background: CanvasText; } }''',
        note="Progress against a target, with a tick where the current pace will land. The bar is decorative: both percentages are written underneath, so set the fill width and the words together.",
    ),
    dict(
        id="two-periods",
        name="Two periods",
        family="Pattern",
        tags=["compare", "absolute", "periods"],
        html='''<article class="stat-two-periods">
  <h3 class="stat-two-periods__label">Work orders closed</h3>
  <dl class="stat-two-periods__pair">
    <div><dt>This month</dt><dd>1,284</dd></div>
    <div><dt>Last month</dt><dd>1,190</dd></div>
  </dl>
  <p class="stat-two-periods__delta"><svg aria-hidden="true" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 19V5M6 11l6-6 6 6"/></svg>Up 94 (7.9%)<span class="stat-two-periods__sr">, better</span></p>
</article>''',
        css='''.stat-two-periods { --_k: var(--density, 1); position: relative; box-sizing: border-box; width: 256px; max-width: 100%; padding: calc(16px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #ffffff); color: var(--fg, #111318); }
.stat-two-periods__label { margin: 0 0 calc(8px * var(--_k)); color: var(--muted, #666e7b); font-size: 13px; font-weight: 500; line-height: 18px; }
.stat-two-periods__pair { display: grid; grid-template-columns: 1fr 1fr; gap: calc(12px * var(--_k)); margin: 0 0 calc(10px * var(--_k)); }
.stat-two-periods__pair > div + div { padding-inline-start: calc(12px * var(--_k)); border-inline-start: 1px solid var(--line, #e5e7eb); }
.stat-two-periods__pair dt { color: var(--muted, #666e7b); font-size: 12px; line-height: 16px; }
.stat-two-periods__pair dd { margin: 2px 0 0; font-size: 24px; font-weight: 600; line-height: 28px; letter-spacing: -.01em; font-variant-numeric: tabular-nums; }
.stat-two-periods__pair > div + div dd { color: var(--muted, #666e7b); font-weight: 500; }
.stat-two-periods__delta { display: inline-flex; align-items: center; gap: 3px; margin: 0; padding: 1px 6px 1px 4px; border-radius: 999px; background: color-mix(in srgb, var(--success, #067647) 8%, transparent); color: var(--success, #067647); font-size: 12px; font-weight: 600; line-height: 16px; font-variant-numeric: tabular-nums; }
.stat-two-periods__sr { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }
@media (forced-colors: active) { .stat-two-periods { border-color: CanvasText; } .stat-two-periods__delta { border: 1px solid CanvasText; } }''',
        note="Both figures side by side when the absolute numbers matter more than the percentage: a 50% rise from 2 to 3 is still 3. A description list, so each figure is read with its period.",
    ),
]

STYLES = LOOK_STYLES + PATTERNS


# Creative set: styles/_creative.py and styles/_creative_*.py
import importlib.util as _cu
from pathlib import Path as _CP
_cs = _cu.spec_from_file_location("_creative", _CP(__file__).with_name("_creative.py"))
_creative = _cu.module_from_spec(_cs)
_cs.loader.exec_module(_creative)
if _creative.CREATIVE.get("stat"):
    STYLES = list(STYLES) + _creative.CREATIVE["stat"]
    COMPONENT["families"] = list(COMPONENT["families"]) + ["Creative"]

# Spotlight set: styles/_spotlight.py
import importlib.util as _su
from pathlib import Path as _SP
_ss = _su.spec_from_file_location("_spotlight", _SP(__file__).with_name("_spotlight.py"))
_spotlight = _su.module_from_spec(_ss)
_ss.loader.exec_module(_spotlight)
if _spotlight.SPOTLIGHT.get("stat"):
    STYLES = list(STYLES) + _spotlight.SPOTLIGHT["stat"]
    COMPONENT["families"] = list(COMPONENT["families"]) + ["Spotlight"]

# Curation (styles/_retired.py): styles that are dated, repeat another style's idea or belong to another component
# are taken off the page here. Their definitions stay above, so removing one line from the list brings one back.
import importlib.util as _ru
from pathlib import Path as _RP
_rs = _ru.spec_from_file_location("_retired", _RP(__file__).with_name("_retired.py"))
_retired = _ru.module_from_spec(_rs)
_rs.loader.exec_module(_retired)
STYLES = _retired.keep(COMPONENT["slug"], STYLES, globals().get("MODEL"), COMPONENT)
