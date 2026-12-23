"""Activity timelines, covered end to end. The anatomy, the looks, the panel controls, every state and the edge cases live in
styles/_timeline_model.py; tools/build.py renders them into the complete component page. STYLES keeps the default of
each look (for counts, the home tile and styles.css) plus the one-job patterns below, which are hand-built and
copied as they are."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_timeline_model", _P(__file__).with_name("_timeline_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    slug="timeline",
    name="Activity timelines",
    short="Timelines",
    prefix="tl",
    blurb="Audit trails and activity feeds: who did what and when, by day, with filters, grouped updates and Load earlier.",
    families=MODEL.FAMILIES + ["Pattern"],
)

SR = "position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap;"

LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "timeline", "audit"], wide=True,
         html=MODEL.render(L, {}, L["id"]), css=MODEL.look_css(L), note=L["note"], look=True)
    for L in MODEL.LOOKS
]

PATTERNS = [
    dict(
        id="field-history",
        name="Field history",
        family="Pattern",
        tags=["field", "audit", "popover"],
        html='''<section class="tl-field-history" aria-label="History of Status">
<p class="tl-field-history__title">Status <span class="tl-field-history__count">3 changes</span></p>
<ol class="tl-field-history__list">
<li class="tl-field-history__item tl-field-history__item--now"><span class="tl-field-history__value">Approved</span><span class="tl-field-history__tag">Current</span><span class="tl-field-history__meta">Priya Nair · <time datetime="2026-12-11T11:05">11 Dec 2026, 11:05</time></span></li>
<li class="tl-field-history__item"><span class="tl-field-history__value">Pending review</span><span class="tl-field-history__meta">Marcus Lee · <time datetime="2026-12-10T09:12">10 Dec 2026, 09:12</time></span></li>
<li class="tl-field-history__item"><span class="tl-field-history__value">Draft</span><span class="tl-field-history__meta">Priya Nair, when the order was created · <time datetime="2026-12-08T16:20">8 Dec 2026, 16:20</time></span></li>
</ol>
</section>''',
        css='''.tl-field-history { box-sizing: border-box; width: 300px; max-width: 100%; padding: 12px 14px; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg, #ffffff); color: var(--fg, #111318); font-size: 13px; line-height: 18px; }
.tl-field-history__title { display: flex; justify-content: space-between; gap: 8px; margin: 0 0 10px; font-weight: 600; }
.tl-field-history__count { color: var(--muted, #666e7b); font-size: 12px; font-weight: 500; }
.tl-field-history__list { margin: 0; padding: 0; list-style: none; }
.tl-field-history__item { position: relative; display: flex; flex-wrap: wrap; align-items: baseline; column-gap: 8px; padding: 0 0 12px; padding-inline-start: 18px; }
.tl-field-history__item::before { content: ""; position: absolute; inset-inline-start: 3px; top: 5px; width: 8px; height: 8px; box-sizing: border-box; border: 2px solid var(--muted, #666e7b); border-radius: 50%; background: var(--bg, #ffffff); }
.tl-field-history__item:not(:last-child)::after { content: ""; position: absolute; inset-inline-start: 6px; top: 15px; bottom: 0; width: 2px; background: var(--line, #e5e7eb); }
.tl-field-history__item:last-child { padding-bottom: 0; }
.tl-field-history__item--now::before { border-color: var(--fg, #111318); background: var(--fg, #111318); }
.tl-field-history__value { font-weight: 600; overflow-wrap: anywhere; }
.tl-field-history__item:not(.tl-field-history__item--now) .tl-field-history__value { font-weight: 500; }
.tl-field-history__tag { padding: 0 5px; border: 1px solid var(--line, #e5e7eb); border-radius: 4px; color: var(--muted, #666e7b); font-size: 11px; font-weight: 600; line-height: 16px; }
.tl-field-history__meta { flex-basis: 100%; color: var(--muted, #666e7b); font-size: 12px; }
@media (forced-colors: active) { .tl-field-history { border-color: CanvasText; } .tl-field-history__item--now::before { background: CanvasText; } }''',
        note="The history of one field, opened from a History button beside it: each value it has held, newest first, with who set it and the exact time. The current value says Current in words, not only with the filled dot.",
    ),
    dict(
        id="text-diff",
        name="Text change",
        family="Pattern",
        tags=["diff", "description", "ins-del"],
        html='''<article class="tl-text-diff" aria-label="Change to Delivery instructions">
<p class="tl-text-diff__line"><b class="tl-text-diff__actor">Marcus Lee</b> edited Delivery instructions · <time class="tl-text-diff__time" datetime="2026-12-11T09:52" title="11 Dec 2026, 09:52 CET">5 h ago</time></p>
<p class="tl-text-diff__text">Deliver to <del class="tl-text-diff__del"><span class="tl-text-diff__sr">removed: </span>dock 3</del> <ins class="tl-text-diff__ins"><span class="tl-text-diff__sr">added: </span>docks 3 and 7, split evenly</ins> between 06:00 and 14:00. Call the yard office 30 minutes before arrival.</p>
<p class="tl-text-diff__key" aria-hidden="true"><span class="tl-text-diff__del">Removed</span> <span class="tl-text-diff__ins">Added</span></p>
</article>''',
        css=f'''.tl-text-diff {{ box-sizing: border-box; width: 420px; max-width: 100%; color: var(--fg, #111318); font-size: 14px; line-height: 22px; }}
.tl-text-diff__line {{ margin: 0 0 6px; color: var(--muted, #666e7b); font-size: 13px; }}
.tl-text-diff__actor {{ color: var(--fg, #111318); font-weight: 600; }}
.tl-text-diff__text {{ margin: 0; padding: 10px 12px; border: 1px solid var(--line, #e5e7eb); border-radius: 8px; overflow-wrap: anywhere; }}
.tl-text-diff__del {{ padding: 1px 2px; border-radius: 3px; background: color-mix(in srgb, var(--danger, #b42318) 12%, var(--bg, #ffffff)); color: var(--fg, #111318); text-decoration: line-through; text-decoration-color: var(--danger, #b42318); }}
.tl-text-diff__ins {{ padding: 1px 2px; border-radius: 3px; background: color-mix(in srgb, var(--success, #067647) 14%, var(--bg, #ffffff)); color: var(--fg, #111318); text-decoration: underline; text-decoration-color: var(--success, #067647); text-underline-offset: 3px; }}
.tl-text-diff__key {{ display: flex; gap: 8px; margin: 6px 0 0; font-size: 12px; }}
.tl-text-diff__sr {{ {SR} }}
@media (forced-colors: active) {{ .tl-text-diff__text {{ border-color: CanvasText; }} .tl-text-diff__del, .tl-text-diff__ins {{ border: 1px solid CanvasText; }} }}''',
        note="For long text fields, where “from … to …” would repeat a whole paragraph: the edit shown in place with del and ins. Struck through and underlined as well as tinted, and screen readers hear “removed” and “added”, which they don't announce for del and ins on their own.",
    ),
]

STYLES = LOOK_STYLES + PATTERNS


# Creative set: styles/_creative.py and styles/_creative_*.py
import importlib.util as _cu
from pathlib import Path as _CP
_cs = _cu.spec_from_file_location("_creative", _CP(__file__).with_name("_creative.py"))
_creative = _cu.module_from_spec(_cs)
_cs.loader.exec_module(_creative)
if _creative.CREATIVE.get("timeline"):
    STYLES = list(STYLES) + _creative.CREATIVE["timeline"]
    COMPONENT["families"] = list(COMPONENT["families"]) + ["Creative"]

# Curation (styles/_retired.py): styles that are dated, repeat another style's idea or belong to another component
# are taken off the page here. Their definitions stay above, so removing one line from the list brings one back.
import importlib.util as _ru
from pathlib import Path as _RP
_rs = _ru.spec_from_file_location("_retired", _RP(__file__).with_name("_retired.py"))
_retired = _ru.module_from_spec(_rs)
_rs.loader.exec_module(_retired)
STYLES = _retired.keep(COMPONENT["slug"], STYLES, globals().get("MODEL"), COMPONENT)
