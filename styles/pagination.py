"""Pagination, covered end to end. The anatomy, the looks, the panel controls, every state and the edge cases live in
styles/_pagination_model.py; tools/build.py renders them into the complete component page. STYLES keeps the default of
each look (for counts, the home tile and styles.css) plus the one-job patterns below, which are hand-built and
copied as they are."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_pagination_model", _P(__file__).with_name("_pagination_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    slug="pagination",
    name='Pagination',
    short='Pagination',
    prefix="pager",
    blurb='Pagination covered end to end: real links, seven looks, a compact layout, three sizes, a loading state, and the edge cases long lists hit.',
    families=MODEL.FAMILIES + (["Pattern"] if True else []),
)

_SVG = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{p}</svg>'
_PREV = _SVG.format(p='<path d="M15 6l-6 6 6 6"/>')
_NEXT = _SVG.format(p='<path d="M9 6l6 6-6 6"/>')
_FIRST = _SVG.format(p='<path d="M17 6l-6 6 6 6"/><path d="M11 6l-6 6 6 6"/>')
_LAST = _SVG.format(p='<path d="M7 6l6 6-6 6"/><path d="M13 6l6 6-6 6"/>')
_DOWN = _SVG.format(p='<path d="M6 9l6 6 6-6"/>')

def nav(sid, rows, label="Pagination"):
    return "\n".join([f'<nav class="pager-{sid}" aria-label="{label}">', *rows, "</nav>"])

def arrow(sid, kind, disabled=False, mod="", label=None):
    """Prev / next / first / last icon button. `kind` picks the icon and the default aria-label."""
    icon = {"prev": _PREV, "next": _NEXT, "first": _FIRST, "last": _LAST}[kind]
    label = label or {"prev": "Previous page", "next": "Next page", "first": "First page", "last": "Last page"}[kind]
    cls = f"pager-{sid}__btn pager-{sid}__btn--{kind}" + (f" pager-{sid}__btn--{mod}" if mod else "")
    dis = " disabled" if disabled else ""
    return f'<button class="{cls}" type="button" aria-label="{label}"{dis}>{icon}</button>'

def page(sid, n, current=False, mod=""):
    cls = f"pager-{sid}__btn pager-{sid}__btn--page" + (f" pager-{sid}__btn--{mod}" if mod else "")
    cur = ' aria-current="page"' if current else ""
    return f'<button class="{cls}" type="button"{cur}>{n}</button>'

def gap(sid):
    return f'<span class="pager-{sid}__gap" aria-hidden="true">…</span>'

def pages(sid, nums, current, mod=""):
    """Render a list like [1, 2, 3, None, 12]: None becomes the ellipsis."""
    return [gap(sid) if n is None else page(sid, n, n == current, mod) for n in nums]

def _cell(sid, size=30, radius=6, font=13):
    return (f".pager-{sid}__btn {{ display: inline-flex; align-items: center; justify-content: center; min-width: {size}px; height: {size}px; padding: 0 6px; border: 0; border-radius: {radius}px; background: none; color: var(--fg, #111318); "
            f"font: inherit; font-size: {font}px; font-weight: 500; line-height: 1; font-variant-numeric: tabular-nums; cursor: pointer; transition: background-color .15s, color .15s; }}")


LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "pagination"], wide=True,
         html=MODEL.render(L, {}), css=MODEL.look_css(L), note=L["note"], look=True)
    for L in MODEL.LOOKS
]

PATTERNS = [
    dict(
        id="progress-count",
        name="Progress count",
        family="Pattern",
        tags=["progress", "bar", "reading"],
        html=nav("progress-count", [
            '<div class="pager-progress-count__row">', arrow("progress-count", "prev"), '<span class="pager-progress-count__status"><strong class="pager-progress-count__n">3</strong> / 12</span>', arrow("progress-count", "next"), "</div>",
            '<div class="pager-progress-count__bar" aria-hidden="true"><span class="pager-progress-count__fill"></span></div>',
        ]),
        css='''.pager-progress-count { display: grid; gap: 8px; width: 200px; }
.pager-progress-count__row { display: flex; align-items: center; justify-content: space-between; }
.pager-progress-count__btn { display: inline-grid; place-items: center; width: 30px; height: 30px; border: 0; border-radius: 50%; background: none; color: var(--fg, #111318); cursor: pointer; transition: background-color .15s; }
.pager-progress-count__btn:hover:not(:disabled) { background: var(--bg-2, #f4f5f7); }
.pager-progress-count__btn:active:not(:disabled) { transform: scale(.94); }
.pager-progress-count__btn:disabled { color: var(--muted, #666e7b); opacity: .5; cursor: not-allowed; }
.pager-progress-count__status { color: var(--muted, #666e7b); font-size: 13px; font-variant-numeric: tabular-nums; }
.pager-progress-count__n { color: var(--fg, #111318); font-weight: 600; font-size: 15px; }
.pager-progress-count__bar { height: 3px; border-radius: 2px; background: var(--line, #e5e7eb); overflow: hidden; }
.pager-progress-count__fill { display: block; width: 25%; height: 100%; border-radius: 2px; background: var(--accent, #2f62e8); transition: width .25s ease-out; }
.pager-progress-count__btn:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }''',
        note="For stepped reading (onboarding, a quiz, a slideshow): the bar shows how far there is to go, which numbers alone do not. Set the fill width from the page index.",
    ),
    dict(
        id="dots-indicator",
        name="Dots indicator",
        family="Pattern",
        tags=["dots", "carousel", "slides"],
        html=nav("dots-indicator", [
            '<button class="pager-dots-indicator__dot" type="button" aria-label="Slide 1 of 5"></button>',
            '<button class="pager-dots-indicator__dot" type="button" aria-label="Slide 2 of 5" aria-current="page"></button>',
            '<button class="pager-dots-indicator__dot" type="button" aria-label="Slide 3 of 5"></button>',
            '<button class="pager-dots-indicator__dot" type="button" aria-label="Slide 4 of 5"></button>',
            '<button class="pager-dots-indicator__dot" type="button" aria-label="Slide 5 of 5"></button>',
        ], "Slides"),
        css='''.pager-dots-indicator { display: inline-flex; align-items: center; gap: 4px; padding: 4px; }
.pager-dots-indicator__dot { position: relative; width: 24px; height: 24px; padding: 0; border: 0; background: none; cursor: pointer; }
.pager-dots-indicator__dot::before { content: ""; position: absolute; left: 50%; top: 50%; width: 8px; height: 8px; border-radius: 4px; background: var(--muted, #666e7b); opacity: .75; transform: translate(-50%, -50%); transition: width .2s ease-out, opacity .15s, background-color .15s; }
.pager-dots-indicator__dot:hover::before { opacity: 1; }
.pager-dots-indicator__dot:active::before { transform: translate(-50%, -50%) scale(.85); }
.pager-dots-indicator__dot[aria-current="page"]::before { width: 20px; background: var(--fg, #111318); opacity: 1; }
.pager-dots-indicator__dot:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 0; border-radius: 12px; }
@media (prefers-reduced-motion: reduce) { .pager-dots-indicator__dot::before { transition: none; } }
@media (forced-colors: active) { /* + forced.py */ .pager-dots-indicator__dot::before { forced-color-adjust: none; background: CanvasText; opacity: 1; } .pager-dots-indicator__dot[aria-current="page"]::before { background: Highlight; } }''',
        note="Each dot is a 24px button around an 8px mark, so the target is usable while the visual stays small. The current dot stretches to a 20px pill so position reads without colour.",
    ),
    dict(
        id="newer-older",
        name="Newer older",
        family="Pattern",
        tags=["cursor", "feed", "timeline"],
        html=nav("newer-older", [
            f'<button class="pager-newer-older__btn" type="button" disabled>{_PREV}Newer</button>',
            f'<button class="pager-newer-older__btn" type="button">Older{_NEXT}</button>',
        ]),
        css='''.pager-newer-older { display: inline-flex; border: 1px solid var(--line, #e5e7eb); border-radius: 8px; background: var(--bg, #fff); overflow: hidden; }
.pager-newer-older__btn { display: inline-flex; align-items: center; gap: 6px; height: 34px; padding: 0 14px 0 10px; border: 0; background: none; color: var(--fg, #111318); font: inherit; font-size: 13px; font-weight: 500; line-height: 1; white-space: nowrap; cursor: pointer; transition: background-color .15s; }
.pager-newer-older__btn + .pager-newer-older__btn { padding: 0 10px 0 14px; border-left: 1px solid var(--line, #e5e7eb); }
.pager-newer-older__btn:hover:not(:disabled) { background: var(--bg-2, #f4f5f7); }
.pager-newer-older__btn:active:not(:disabled) { background: color-mix(in srgb, var(--fg, #111318) 10%, var(--bg, #fff)); }
.pager-newer-older__btn:disabled { color: var(--muted, #666e7b); opacity: .5; cursor: not-allowed; }
.pager-newer-older__btn:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }''',
        note="Keyset pagination has no page numbers, only a direction. 'Newer' is disabled on the first page: the control stays in the layout so the pair never jumps.",
    ),
    dict(
        id="load-more",
        name="Load more",
        family="Pattern",
        tags=["load-more", "count", "button"],
        html=nav("load-more", [
            '<p class="pager-load-more__status">Showing <strong class="pager-load-more__n">25</strong> of 300</p>',
            f'<button class="pager-load-more__btn" type="button">Load 25 more{_DOWN}</button>',
        ]),
        css='''.pager-load-more { display: grid; justify-items: center; gap: 8px; }
.pager-load-more__status { margin: 0; color: var(--muted, #666e7b); font-size: 12px; font-variant-numeric: tabular-nums; }
.pager-load-more__n { color: var(--fg, #111318); font-weight: 600; }
.pager-load-more__btn { display: inline-flex; align-items: center; gap: 6px; height: 36px; padding: 0 16px 0 18px; border: 1px solid var(--line, #e5e7eb); border-radius: 999px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; font-size: 14px; font-weight: 500; line-height: 1; white-space: nowrap; cursor: pointer; transition: background-color .15s, border-color .15s; }
.pager-load-more__btn:hover:not(:disabled) { background: var(--bg-2, #f4f5f7); border-color: var(--muted, #666e7b); }
.pager-load-more__btn:active:not(:disabled) { transform: translateY(1px); }
.pager-load-more__btn:disabled { color: var(--muted, #666e7b); opacity: .5; cursor: not-allowed; }
.pager-load-more__btn:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }''',
        note="Tell people how much is loaded and how much the click adds. Disable the button and change its label when the last batch is in, instead of hiding it.",
    ),
    dict(
        id="infinite-sentinel",
        name="Infinite sentinel",
        family="Pattern",
        tags=["infinite", "loading", "sentinel"],
        html=nav("infinite-sentinel", [
            '<div class="pager-infinite-sentinel__row" role="status" aria-live="polite"><span class="pager-infinite-sentinel__spin" aria-hidden="true"></span>Loading more…</div>',
            '<button class="pager-infinite-sentinel__btn" type="button">Load manually</button>',
        ]),
        css='''.pager-infinite-sentinel { display: grid; justify-items: center; gap: 6px; width: 220px; padding: 10px 0; }
.pager-infinite-sentinel__row { display: inline-flex; align-items: center; gap: 8px; color: var(--muted, #666e7b); font-size: 13px; }
.pager-infinite-sentinel__spin { width: 14px; height: 14px; border: 2px solid var(--line, #e5e7eb); border-top-color: var(--accent, #2f62e8); border-radius: 50%; animation: pager-infinite-sentinel-turn .8s linear infinite; }
@keyframes pager-infinite-sentinel-turn { to { transform: rotate(360deg); } }
.pager-infinite-sentinel__btn { height: 28px; padding: 0 10px; border: 0; border-radius: 6px; background: none; color: var(--muted, #666e7b); font: inherit; font-size: 12px; font-weight: 500; text-decoration: underline; text-underline-offset: 3px; cursor: pointer; transition: color .15s, background-color .15s; }
.pager-infinite-sentinel__btn:hover { color: var(--fg, #111318); background: var(--bg-2, #f4f5f7); }
.pager-infinite-sentinel__btn:active { opacity: .8; }
.pager-infinite-sentinel__btn:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }
@media (prefers-reduced-motion: reduce) { .pager-infinite-sentinel__spin { animation: none; border-top-color: var(--line, #e5e7eb); border-bottom-color: var(--accent, #2f62e8); } }''',
        note="The row that sits at the end of an infinite list. role=status announces the load; the manual button is the keyboard and screen-reader escape hatch when scrolling cannot trigger it. Reduced motion shows a still two-tone ring.",
    ),
    dict(
        id="table-footer",
        name="Table footer",
        family="Pattern",
        tags=["table", "rows-per-page", "range"],
        wide=True,
        html=nav("table-footer", [
            '<label class="pager-table-footer__rows"><span class="pager-table-footer__text">Rows per page</span><select class="pager-table-footer__select"><option>10</option><option selected>25</option><option>50</option><option>100</option></select><svg class="pager-table-footer__caret" aria-hidden="true" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m6 9 6 6 6-6"/></svg></label>',
            '<span class="pager-table-footer__range">1–25 of 300</span>',
            '<span class="pager-table-footer__arrows">', arrow("table-footer", "first", True), arrow("table-footer", "prev", True), arrow("table-footer", "next"), arrow("table-footer", "last"), "</span>",
        ]),
        css='''.pager-table-footer { box-sizing: border-box; display: flex; align-items: center; justify-content: flex-end; gap: 20px; width: 560px; max-width: 100%; height: 44px; padding: 0 8px 0 16px; border-top: 1px solid var(--line, #e5e7eb); color: var(--muted, #666e7b); font-size: 13px; }
.pager-table-footer__rows { position: relative; display: inline-flex; align-items: center; gap: 8px; }
.pager-table-footer__caret { position: absolute; inset-inline-end: 8px; top: 50%; translate: 0 -50%; color: var(--muted, #666e7b); pointer-events: none; }
.pager-table-footer__select { appearance: none; height: 28px; padding-block: 0; padding-inline: 8px 28px; border: 1px solid var(--line, #e5e7eb); border-radius: 6px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; font-size: 13px; cursor: pointer; transition: border-color .15s; }
.pager-table-footer__select:hover { border-color: var(--muted, #666e7b); }
.pager-table-footer__range { min-width: 84px; text-align: right; color: var(--fg, #111318); font-variant-numeric: tabular-nums; }
.pager-table-footer__arrows { display: inline-flex; gap: 2px; }
.pager-table-footer__btn { display: inline-grid; place-items: center; width: 30px; height: 30px; border: 0; border-radius: 6px; background: none; color: var(--fg, #111318); cursor: pointer; transition: background-color .15s; }
.pager-table-footer__btn:hover:not(:disabled) { background: var(--bg-2, #f4f5f7); }
.pager-table-footer__btn:active:not(:disabled) { transform: translateY(1px); }
.pager-table-footer__btn:disabled { color: var(--muted, #666e7b); opacity: .4; cursor: not-allowed; }
.pager-table-footer__btn:focus-visible, .pager-table-footer__select:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }''',
        note="The data-grid standard: rows-per-page, a range in tabular figures, then first/prev/next/last. The range has a min-width so the arrows stay put when '1–25' becomes '276–300'.",
    ),
    dict(
        id="dense-footer",
        name="Dense footer",
        family="Pattern",
        tags=["table", "30px", "numbers"],
        wide=True,
        html=nav("dense-footer", [
            '<span class="pager-dense-footer__range">Showing 51–75 of 1,240</span>',
            '<span class="pager-dense-footer__cells">', arrow("dense-footer", "prev"), *pages("dense-footer", [1, 2, 3, None, 50], 3), arrow("dense-footer", "next"), "</span>",
        ]),
        css=f'''.pager-dense-footer {{ box-sizing: border-box; display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 12px; width: 560px; max-width: 100%; min-height: 30px; padding: 0 2px 0 10px; border-top: 1px solid var(--line, #e5e7eb); background: var(--bg-2, #f4f5f7); }}
.pager-dense-footer__range {{ color: var(--muted, #666e7b); font-size: 12px; font-variant-numeric: tabular-nums; white-space: nowrap; }}
.pager-dense-footer__cells {{ display: inline-flex; align-items: center; gap: 1px; }}
{_cell("dense-footer", 26, 4, 12)}
.pager-dense-footer__gap {{ display: inline-grid; place-items: center; min-width: 18px; color: var(--muted, #666e7b); font-size: 12px; }}
.pager-dense-footer__btn:hover:not(:disabled) {{ background: color-mix(in srgb, var(--fg, #111318) 8%, var(--bg-2, #f4f5f7)); }}
.pager-dense-footer__btn:active:not(:disabled) {{ background: color-mix(in srgb, var(--fg, #111318) 14%, var(--bg-2, #f4f5f7)); }}
.pager-dense-footer__btn[aria-current="page"] {{ background: var(--bg, #fff); color: var(--fg, #111318); box-shadow: 0 0 0 1px var(--muted, #666e7b); font-weight: 600; }}
.pager-dense-footer__btn:disabled {{ color: var(--muted, #666e7b); opacity: .45; cursor: not-allowed; }}
.pager-dense-footer__btn:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }}''',
        note="A 30px bar for dense admin tables: 26px cells, 12px figures, the current page lifted on a white tile. The bar takes the raised surface colour so it separates from table rows.",
    ),
    dict(
        id="range-arrows",
        name="Range arrows",
        family="Pattern",
        tags=["range", "compact", "inline"],
        html=nav("range-arrows", ['<span class="pager-range-arrows__range"><strong class="pager-range-arrows__n">1–25</strong> of 300</span>', arrow("range-arrows", "prev", True), arrow("range-arrows", "next")]),
        css='''.pager-range-arrows { display: inline-flex; align-items: center; gap: 2px; height: 28px; padding: 0 2px 0 10px; border: 1px solid var(--line, #e5e7eb); border-radius: 6px; background: var(--bg, #fff); }
.pager-range-arrows__range { margin-right: 6px; color: var(--muted, #666e7b); font-size: 12px; font-variant-numeric: tabular-nums; white-space: nowrap; }
.pager-range-arrows__n { color: var(--fg, #111318); font-weight: 600; }
.pager-range-arrows__btn { display: inline-grid; place-items: center; width: 24px; height: 24px; border: 0; border-radius: 4px; background: none; color: var(--fg, #111318); cursor: pointer; transition: background-color .15s; }
.pager-range-arrows__btn:hover:not(:disabled) { background: var(--bg-2, #f4f5f7); }
.pager-range-arrows__btn:active:not(:disabled) { background: color-mix(in srgb, var(--fg, #111318) 10%, var(--bg, #fff)); }
.pager-range-arrows__btn:disabled { color: var(--muted, #666e7b); opacity: .4; cursor: not-allowed; }
.pager-range-arrows__btn:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }''',
        note="The smallest honest pager: range plus two arrows in a 28px chip, for toolbars and card headers where a full pager would not fit. Targets are 24px; keep it for pointer-first screens.",
    ),
    dict(
        id="dark-glass-pills",
        name="Dark glass pills",
        family="Pattern",
        tags=["dark", "glass", "overlay"],
        html=nav("dark-glass-pills", [arrow("dark-glass-pills", "prev"), *pages("dark-glass-pills", [1, 2, 3, 4], 2), arrow("dark-glass-pills", "next")]),
        css='''.pager-dark-glass-pills { display: inline-flex; align-items: center; gap: 2px; padding: 4px; border: 1px solid rgba(255, 255, 255, .14); border-radius: 999px; background: rgba(20, 22, 28, .82); -webkit-backdrop-filter: blur(14px); backdrop-filter: blur(14px); box-shadow: 0 12px 30px -14px rgba(0, 0, 0, .6); }
.pager-dark-glass-pills__btn { display: inline-flex; align-items: center; justify-content: center; min-width: 30px; height: 30px; padding: 0 6px; border: 0; border-radius: 999px; background: none; color: #d7dbe4; font: inherit; font-size: 13px; font-weight: 500; line-height: 1; font-variant-numeric: tabular-nums; cursor: pointer; transition: background-color .15s, color .15s; }
.pager-dark-glass-pills__btn:hover:not(:disabled) { background: rgba(255, 255, 255, .1); color: #fff; }
.pager-dark-glass-pills__btn:active:not(:disabled) { background: rgba(255, 255, 255, .18); }
.pager-dark-glass-pills__btn[aria-current="page"] { background: #fff; color: #111318; }
.pager-dark-glass-pills__btn:disabled { color: #7d8595; cursor: not-allowed; }
.pager-dark-glass-pills__btn:focus-visible { outline: 2px solid #8fb0ff; outline-offset: 1px; }''',
        note="For pagers floating over images or video: a dark translucent track with its own palette, current page in solid white. Reads the same on both canvases.",
    ),
]

STYLES = LOOK_STYLES + PATTERNS


# Creative set: styles/_creative.py and styles/_creative_*.py
import importlib.util as _cu
from pathlib import Path as _CP
_cs = _cu.spec_from_file_location("_creative", _CP(__file__).with_name("_creative.py"))
_creative = _cu.module_from_spec(_cs)
_cs.loader.exec_module(_creative)
if _creative.CREATIVE.get("pagination"):
    STYLES = list(STYLES) + _creative.CREATIVE["pagination"]
    COMPONENT["families"] = list(COMPONENT["families"]) + ["Creative"]

# Curation (styles/_retired.py): styles that are dated, repeat another style's idea or belong to another component
# are taken off the page here. Their definitions stay above, so removing one line from the list brings one back.
import importlib.util as _ru
from pathlib import Path as _RP
_rs = _ru.spec_from_file_location("_retired", _RP(__file__).with_name("_retired.py"))
_retired = _ru.module_from_spec(_rs)
_rs.loader.exec_module(_retired)
STYLES = _retired.keep(COMPONENT["slug"], STYLES, globals().get("MODEL"), COMPONENT)
