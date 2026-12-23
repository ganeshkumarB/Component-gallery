"""Comment threads, covered end to end. The anatomy, the looks, the panel controls, every state and the edge cases live in
styles/_comments_model.py; tools/build.py renders them into the complete component page. STYLES keeps the default of
each look (for counts, the home tile and styles.css) plus the one-job pattern below, which is hand-built and copied
as it is."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_comments_model", _P(__file__).with_name("_comments_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    slug="comments",
    name="Comment threads",
    short="Comments",
    prefix="cmt",
    blurb="Discussion on a record: replies one level deep, internal or customer-visible, resolve, and a composer with a limit.",
    families=MODEL.FAMILIES + ["Pattern"],
)

LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "comments", "thread"], wide=True,
         html=MODEL.render(L, {}, L["id"]), css=MODEL.look_css(L), note=L["note"], look=True)
    for L in MODEL.LOOKS
]

SR = "position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap;"

PATTERNS = [
    dict(
        id="count-button",
        name="Count button",
        family="Pattern",
        tags=["entry", "count", "table"],
        html='''<button class="cmt-count-button" type="button" aria-expanded="false">
<svg class="cmt-count-button__icon" aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 12a8 8 0 0 1-11.5 7.2L4 20l.8-4.5A8 8 0 1 1 20 12z"/></svg>
<span class="cmt-count-button__n">5</span><span class="cmt-count-button__sr"> comments,</span>
<span class="cmt-count-button__open">2 open</span>
</button>''',
        css=f'''.cmt-count-button {{ display: inline-flex; align-items: center; gap: 6px; box-sizing: border-box; min-height: 28px; padding: 0 8px; border: 1px solid var(--line, #e5e7eb); border-radius: 6px; background: var(--bg, #ffffff); color: var(--fg, #111318); font: inherit; font-size: 13px; font-weight: 500; line-height: 1; white-space: nowrap; cursor: pointer; transition: background-color .15s; }}
.cmt-count-button:hover {{ background: var(--bg-2, #f4f5f7); }}
.cmt-count-button:active {{ transform: translateY(1px); }}
.cmt-count-button:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.cmt-count-button[aria-expanded="true"] {{ border-color: var(--fg, #111318); background: var(--bg-2, #f4f5f7); }}
.cmt-count-button:disabled {{ opacity: .55; cursor: not-allowed; }}
.cmt-count-button__icon {{ flex: none; color: var(--muted, #666e7b); }}
.cmt-count-button__n {{ font-variant-numeric: tabular-nums; }}
.cmt-count-button__open {{ padding: 2px 6px; border-radius: 999px; background: var(--fg, #111318); color: var(--bg, #ffffff); font-size: 11px; font-weight: 600; }}
.cmt-count-button__sr {{ {SR} }}
@media (prefers-reduced-motion: reduce) {{ .cmt-count-button {{ transition: none; }} .cmt-count-button:active {{ transform: none; }} }}
@media (forced-colors: active) {{ .cmt-count-button {{ border-color: CanvasText; }} .cmt-count-button__open {{ border: 1px solid CanvasText; }} .cmt-count-button:focus-visible {{ outline-color: Highlight; }} }}''',
        note="The way into a record's comments from a table row or a record header: the total, and how many threads are still open, in words. Screen readers hear “5 comments, 2 open”; aria-expanded follows the panel it opens.",
    ),
]

STYLES = LOOK_STYLES + PATTERNS


# Creative set: styles/_creative.py and styles/_creative_*.py
import importlib.util as _cu
from pathlib import Path as _CP
_cs = _cu.spec_from_file_location("_creative", _CP(__file__).with_name("_creative.py"))
_creative = _cu.module_from_spec(_cs)
_cs.loader.exec_module(_creative)
if _creative.CREATIVE.get("comments"):
    STYLES = list(STYLES) + _creative.CREATIVE["comments"]
    COMPONENT["families"] = list(COMPONENT["families"]) + ["Creative"]

# Curation (styles/_retired.py): styles that are dated, repeat another style's idea or belong to another component
# are taken off the page here. Their definitions stay above, so removing one line from the list brings one back.
import importlib.util as _ru
from pathlib import Path as _RP
_rs = _ru.spec_from_file_location("_retired", _RP(__file__).with_name("_retired.py"))
_retired = _ru.module_from_spec(_rs)
_rs.loader.exec_module(_retired)
STYLES = _retired.keep(COMPONENT["slug"], STYLES, globals().get("MODEL"), COMPONENT)
