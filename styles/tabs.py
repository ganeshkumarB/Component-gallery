"""Tabs & segmented controls, covered end to end. The anatomy, the seven looks, widths, sizes, every state and the
edge cases live in styles/_tabs_model.py; tools/build.py renders them into the complete component page. STYLES
keeps the default of each look (for counts, the home tile and styles.css) plus the one-job patterns below, which
are hand-built and copied as they are: five tab patterns (tools/behaviour.py adds their panels) and three
segmented controls, which are radio groups because they pick a value rather than switch panels."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_tabs_model", _P(__file__).with_name("_tabs_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    slug="tabs",
    name="Tabs & segmented controls",
    prefix="tabs",
    blurb="Tabs covered end to end: seven looks, two widths, three sizes, a loading panel, and the edge cases real product screens hit.",
    families=MODEL.FAMILIES + ["Pattern"],
)


def tabs(sid, labels, selected=1, extra="", attrs=""):
    """Plain tablist markup: one button per label; `selected` is the index of the active tab."""
    rows = [f'<div class="tabs-{sid}" role="tablist" aria-label="{extra or "Sections"}"{attrs}>']
    for i, label in enumerate(labels):
        sel = "true" if i == selected else "false"
        rows.append(f'<button class="tabs-{sid}__tab" role="tab" type="button" aria-selected="{sel}">{label}</button>')
    rows.append("</div>")
    return "\n".join(rows)


def _svg(cls, body, size=14):
    return (f'<svg class="{cls}" aria-hidden="true" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
            f'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{body}</svg>')
_LIST = '<path d="M8 6h13M8 12h13M8 18h13M3 6h.01M3 12h.01M3 18h.01"/>'
_GRID = '<path d="M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z"/>'


def _hide(base):
    return f".{base}__input {{ position: absolute; opacity: 0; width: 1px; height: 1px; margin: 0; pointer-events: none; }}"


LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "tabs", "panels"], wide=True,
         html=MODEL.render(L, {}, L["id"]), css=MODEL.look_css(L), note=L["note"], look=True)
    for L in MODEL.LOOKS
]

PATTERNS = [
    dict(
        id="vertical-rail",
        name="Vertical rail",
        family="Pattern",
        tags=["vertical", "sidebar", "settings"],
        html='''<div class="tabs-vertical-rail" role="tablist" aria-label="Settings" aria-orientation="vertical">
<button class="tabs-vertical-rail__tab" role="tab" type="button" aria-selected="false">Profile</button>
<button class="tabs-vertical-rail__tab" role="tab" type="button" aria-selected="true">Notifications</button>
<button class="tabs-vertical-rail__tab" role="tab" type="button" aria-selected="false">Security</button>
<button class="tabs-vertical-rail__tab" role="tab" type="button" aria-selected="false">Billing</button>
</div>''',
        css='''.tabs-vertical-rail { display: flex; flex-direction: column; gap: 2px; width: 180px; border-left: 1px solid var(--line, #e5e7eb); }
.tabs-vertical-rail__tab { position: relative; height: 34px; margin-left: -1px; padding: 0 14px; border: 0; border-left: 2px solid transparent; background: none; color: var(--muted, #666e7b); font: inherit; font-size: 14px; font-weight: 500; line-height: 1; text-align: left; white-space: nowrap; cursor: pointer; transition: color .15s, border-color .15s, background-color .15s; }
.tabs-vertical-rail__tab:hover { color: var(--fg, #111318); background: var(--bg-2, #f4f5f7); }
.tabs-vertical-rail__tab[aria-selected="true"] { color: var(--fg, #111318); border-left-color: var(--accent, #2f62e8); }
.tabs-vertical-rail__tab:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; border-radius: 4px; }''',
        note="aria-orientation=\"vertical\" tells a script (and screen readers) that Up/Down move between tabs. The 2px indicator overlaps the 1px rail.",
    ),
    dict(
        id="closable-tabs",
        wide=True,
        name="Closable tabs",
        family="Pattern",
        tags=["close", "documents", "editor"],
        html='''<div class="tabs-closable-tabs" role="tablist" aria-label="Open documents">
<div class="tabs-closable-tabs__item"><button class="tabs-closable-tabs__tab" role="tab" type="button" aria-selected="true" aria-keyshortcuts="Delete">Q3 budget.xlsx</button><button class="tabs-closable-tabs__close" type="button" tabindex="-1" aria-hidden="true" title="Close Q3 budget.xlsx">&times;</button></div>
<div class="tabs-closable-tabs__item"><button class="tabs-closable-tabs__tab" role="tab" type="button" aria-selected="false" aria-keyshortcuts="Delete">Roadmap.md</button><button class="tabs-closable-tabs__close" type="button" tabindex="-1" aria-hidden="true" title="Close Roadmap.md">&times;</button></div>
<div class="tabs-closable-tabs__item"><button class="tabs-closable-tabs__tab" role="tab" type="button" aria-selected="false" aria-keyshortcuts="Delete">Notes</button><button class="tabs-closable-tabs__close" type="button" tabindex="-1" aria-hidden="true" title="Close Notes">&times;</button></div>
</div>''',
        css='''.tabs-closable-tabs { display: flex; gap: 4px; max-width: 100%; overflow-x: auto; scrollbar-width: thin; padding: 4px; border-radius: 10px; background: var(--bg-2, #f4f5f7); }
.tabs-closable-tabs__item { position: relative; display: inline-flex; align-items: center; border-radius: 7px; transition: background-color .15s; }
.tabs-closable-tabs__item:hover { background: color-mix(in srgb, var(--fg, #111318) 6%, transparent); }
.tabs-closable-tabs__item:has(.tabs-closable-tabs__tab[aria-selected="true"]) { background: var(--bg, #fff); box-shadow: 0 1px 2px rgba(0, 0, 0, .08), 0 0 0 1px var(--muted, #666e7b); }
.tabs-closable-tabs__tab { height: 32px; padding: 0 6px 0 12px; border: 0; background: none; color: var(--muted, #666e7b); font: inherit; font-size: 13px; font-weight: 500; line-height: 1; white-space: nowrap; cursor: pointer; border-radius: 7px; }
.tabs-closable-tabs__tab[aria-selected="true"] { color: var(--fg, #111318); }
.tabs-closable-tabs__close { display: grid; place-items: center; width: 24px; height: 24px; margin-right: 4px; border: 0; border-radius: 5px; background: none; color: var(--muted, #666e7b); font: inherit; font-size: 16px; line-height: 1; cursor: pointer; transition: background-color .12s, color .12s; }
.tabs-closable-tabs__close:hover { background: var(--line, #e5e7eb); color: var(--fg, #111318); }
.tabs-closable-tabs__tab:focus-visible, .tabs-closable-tabs__close:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }''',
        note="The tablist holds only tabs: the × beside each is a pointer shortcut, out of the Tab order and the accessibility tree, and Delete closes the focused tab (announced through aria-keyshortcuts). tabs.js fires a cancelable ug-tab-close event, then removes the tab and its panel and selects the neighbour.",
    ),
    dict(
        id="icon-only",
        name="Icon only",
        family="Pattern",
        tags=["icons", "compact", "toolbar"],
        html='''<div class="tabs-icon-only" role="tablist" aria-label="View">
<button class="tabs-icon-only__tab" role="tab" type="button" aria-selected="true" aria-label="List view"><svg class="tabs-icon-only__icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 6h16M4 12h16M4 18h16"/></svg></button>
<button class="tabs-icon-only__tab" role="tab" type="button" aria-selected="false" aria-label="Board view"><svg class="tabs-icon-only__icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="5" height="16" rx="1"/><rect x="10" y="4" width="5" height="10" rx="1"/><rect x="17" y="4" width="4" height="13" rx="1"/></svg></button>
<button class="tabs-icon-only__tab" role="tab" type="button" aria-selected="false" aria-label="Calendar view"><svg class="tabs-icon-only__icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18"/><path d="M8 3v4M16 3v4"/></svg></button>
</div>''',
        css='''.tabs-icon-only { display: inline-flex; gap: 2px; padding: 3px; border: 1px solid var(--line, #e5e7eb); border-radius: 8px; background: var(--bg, #fff); }
.tabs-icon-only__tab { display: grid; place-items: center; width: 32px; height: 30px; border: 0; border-radius: 6px; background: transparent; color: var(--muted, #666e7b); cursor: pointer; transition: background-color .15s, color .15s; }
.tabs-icon-only__icon { width: 16px; height: 16px; }
.tabs-icon-only__tab:hover { color: var(--fg, #111318); background: var(--bg-2, #f4f5f7); }
.tabs-icon-only__tab:active { transform: scale(.96); }
.tabs-icon-only__tab[aria-selected="true"] { background: var(--fg, #111318); color: var(--bg, #fff); }
.tabs-icon-only__tab:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }''',
        note="Every tab has an aria-label because there is no visible text; pair it with a tooltip in production. Selected = inverted, not just tinted, so it survives at 16px.",
    ),
    dict(
        id="dot-indicator",
        wide=True,
        name="Dot indicator",
        family="Pattern",
        tags=["dot", "minimal", "quiet"],
        html=tabs("dot-indicator", ["Today", "This week", "This month", "All time"], 1, "Period"),
        css='''.tabs-dot-indicator { display: flex; flex-wrap: wrap; gap: 12px; }
.tabs-dot-indicator__tab { position: relative; padding: 8px 6px 18px; border: 0; background: none; color: var(--muted, #666e7b); font: inherit; font-size: 14px; font-weight: 500; line-height: 1; white-space: nowrap; cursor: pointer; transition: color .15s; }
.tabs-dot-indicator__tab::after { content: ""; position: absolute; left: 50%; bottom: 5px; width: 7px; height: 7px; border-radius: 50%; background: var(--accent, #2f62e8); transform: translate(-50%, 4px); opacity: 0; transition: opacity .15s, transform .15s; }
.tabs-dot-indicator__tab:hover { color: var(--fg, #111318); }
.tabs-dot-indicator__tab[aria-selected="true"] { color: var(--fg, #111318); }
.tabs-dot-indicator__tab[aria-selected="true"]::after { opacity: 1; transform: translate(-50%, 0); }
.tabs-dot-indicator__tab:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 0; border-radius: 6px; }
@media (prefers-reduced-motion: reduce) { .tabs-dot-indicator__tab::after { transition: none; transform: translate(-50%, 0); } }''',
        note="No rule at all: a 5px dot rises under the selected label. Good above charts where a full-width line would compete with axes.",
    ),
    dict(
        id="gradient-underline",
        wide=True,
        name="Gradient underline",
        family="Pattern",
        tags=["gradient", "underline", "brand"],
        html=tabs("gradient-underline", ["Highlights", "Stats", "Media", "Sources"], 0, "Report"),
        css='''.tabs-gradient-underline { display: flex; flex-wrap: wrap; gap: 6px; border-bottom: 1px solid var(--line, #e5e7eb); }
.tabs-gradient-underline__tab { position: relative; padding: 10px 12px 12px; border: 0; background: none; color: var(--muted, #666e7b); font: inherit; font-size: 14px; font-weight: 600; line-height: 1; white-space: nowrap; cursor: pointer; transition: color .15s; }
.tabs-gradient-underline__tab::after { content: ""; position: absolute; left: 12px; right: 12px; bottom: -1px; height: 3px; border-radius: 2px; background: linear-gradient(90deg, #2f62e8, #9b4de3 60%, #e8458b); opacity: 0; transition: opacity .15s; }
.tabs-gradient-underline__tab:hover { color: var(--fg, #111318); }
.tabs-gradient-underline__tab[aria-selected="true"] { color: var(--fg, #111318); }
.tabs-gradient-underline__tab[aria-selected="true"]::after { opacity: 1; }
.tabs-gradient-underline__tab:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; border-radius: 4px; }''',
        note="The only colour on the page is the 3px gradient bar; the labels stay in ink so contrast never depends on the gradient.",
    ),
    dict(
        id="slide-segment",
        name="Sliding segment",
        family="Pattern",
        tags=["segmented", "radio group", "radio", "motion"],
        html='''<div class="tabs-slide-segment" role="radiogroup" aria-label="Billing period">
  <label class="tabs-slide-segment__opt"><input class="tabs-slide-segment__input" type="radio" name="tabs-slide-segment" checked><span class="tabs-slide-segment__text">Monthly</span></label>
  <label class="tabs-slide-segment__opt"><input class="tabs-slide-segment__input" type="radio" name="tabs-slide-segment"><span class="tabs-slide-segment__text">Yearly</span></label>
</div>''',
        css=f'''.tabs-slide-segment {{ position: relative; display: inline-grid; grid-template-columns: 1fr 1fr; padding: 3px; border-radius: 8px; background: var(--bg-2, #f4f5f7); box-shadow: inset 0 0 0 1px var(--line, #e5e7eb); color: var(--fg, #111318); font-size: 13px; font-weight: 500; line-height: 1; user-select: none; }}
.tabs-slide-segment::before {{ content: ""; position: absolute; top: 3px; left: 3px; width: calc(50% - 3px); height: calc(100% - 6px); border-radius: 6px; background: var(--bg, #fff); box-shadow: 0 1px 2px rgba(0, 0, 0, .15), 0 0 0 1px var(--muted, #666e7b); transition: transform .2s ease-out; }}
.tabs-slide-segment:has(.tabs-slide-segment__opt:last-child .tabs-slide-segment__input:checked)::before {{ transform: translateX(100%); }}
.tabs-slide-segment__opt {{ position: relative; display: block; cursor: pointer; }}
{_hide("tabs-slide-segment")}
.tabs-slide-segment__text {{ position: relative; display: block; width: 88px; padding: 9px 0; border-radius: 6px; text-align: center; color: var(--muted, #666e7b); transition: color .15s; }}
.tabs-slide-segment__opt:hover .tabs-slide-segment__text {{ color: var(--fg, #111318); }}
.tabs-slide-segment__input:checked + .tabs-slide-segment__text {{ color: var(--fg, #111318); }}
.tabs-slide-segment__input:focus-visible + .tabs-slide-segment__text {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }}
@media (prefers-reduced-motion: reduce) {{ .tabs-slide-segment::before {{ transition: none; }} }}
.tabs-slide-segment__opt:has(.tabs-slide-segment__input:disabled) {{ cursor: not-allowed; pointer-events: none; }}
.tabs-slide-segment__input:disabled + .tabs-slide-segment__text {{ opacity: .45; }}''',
        note="Two radios, one sliding card. The indicator is a pseudo-element on the group moved with :has(); the radios keep arrow-key switching for free.",
    ),
    dict(
        id="icon-segment",
        name="Icon segment",
        family="Pattern",
        tags=["segmented", "radio group", "icon", "view"],
        html='''<div class="tabs-icon-segment" role="radiogroup" aria-label="View">
  <label class="tabs-icon-segment__opt"><input class="tabs-icon-segment__input" type="radio" name="tabs-icon-segment" aria-label="List view" checked><span class="tabs-icon-segment__btn">''' + _svg("tabs-icon-segment__icon", _LIST, 16) + '''</span></label>
  <label class="tabs-icon-segment__opt"><input class="tabs-icon-segment__input" type="radio" name="tabs-icon-segment" aria-label="Grid view"><span class="tabs-icon-segment__btn">''' + _svg("tabs-icon-segment__icon", _GRID, 16) + '''</span></label>
</div>''',
        css=f'''.tabs-icon-segment {{ display: inline-flex; border: 1px solid var(--line, #e5e7eb); border-radius: 8px; background: var(--bg, #fff); color: var(--fg, #111318); overflow: hidden; }}
.tabs-icon-segment__opt {{ position: relative; display: block; cursor: pointer; }}
.tabs-icon-segment__opt + .tabs-icon-segment__opt {{ border-left: 1px solid var(--line, #e5e7eb); }}
{_hide("tabs-icon-segment")}
.tabs-icon-segment__btn {{ display: grid; place-items: center; width: 40px; height: 36px; color: var(--muted, #666e7b); transition: background-color .15s, color .15s; }}
.tabs-icon-segment__opt:hover .tabs-icon-segment__btn {{ color: var(--fg, #111318); }}
.tabs-icon-segment__opt:active .tabs-icon-segment__btn {{ background: var(--bg-2, #f4f5f7); }}
.tabs-icon-segment__input:checked + .tabs-icon-segment__btn {{ background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); box-shadow: inset 0 -2px 0 var(--accent, #2f62e8); }}
.tabs-icon-segment__input:focus-visible + .tabs-icon-segment__btn {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }}
.tabs-icon-segment__opt:has(.tabs-icon-segment__input:disabled) {{ cursor: not-allowed; pointer-events: none; }}
.tabs-icon-segment__input:disabled + .tabs-icon-segment__btn {{ opacity: .45; }}''',
        note="Icon-only, so each radio carries an aria-label. The selected segment gets a fill and a 2px accent base line, not colour alone.",
    ),
    dict(
        id="pill-pair",
        name="Pill pair",
        family="Pattern",
        tags=["segmented", "radio group", "pill", "accent"],
        html='''<div class="tabs-pill-pair" role="radiogroup" aria-label="Visibility">
  <label class="tabs-pill-pair__opt"><input class="tabs-pill-pair__input" type="radio" name="tabs-pill-pair"><span class="tabs-pill-pair__text">Public</span></label>
  <label class="tabs-pill-pair__opt"><input class="tabs-pill-pair__input" type="radio" name="tabs-pill-pair" checked><span class="tabs-pill-pair__text">Private</span></label>
</div>''',
        css=f'''.tabs-pill-pair {{ display: inline-flex; gap: 2px; padding: 2px; border: 1px solid var(--line, #e5e7eb); border-radius: 999px; background: var(--bg, #fff); color: var(--fg, #111318); font-size: 13px; font-weight: 500; line-height: 1; }}
.tabs-pill-pair__opt {{ position: relative; display: block; cursor: pointer; }}
{_hide("tabs-pill-pair")}
.tabs-pill-pair__text {{ display: block; padding: 9px 16px; border-radius: 999px; color: var(--muted, #666e7b); transition: background-color .15s, color .15s; }}
.tabs-pill-pair__opt:hover .tabs-pill-pair__text {{ color: var(--fg, #111318); background: var(--bg-2, #f4f5f7); }}
.tabs-pill-pair__input:checked + .tabs-pill-pair__text {{ background: var(--accent, #2f62e8); color: var(--on-accent, #fff); }}
.tabs-pill-pair__opt:hover .tabs-pill-pair__input:checked + .tabs-pill-pair__text {{ background: var(--accent, #2f62e8); }}
.tabs-pill-pair__input:focus-visible + .tabs-pill-pair__text {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.tabs-pill-pair__opt:has(.tabs-pill-pair__input:disabled) {{ cursor: not-allowed; pointer-events: none; }}
.tabs-pill-pair__input:disabled + .tabs-pill-pair__text {{ opacity: .45; }}''',
        note="A two-choice switch where both options are named, for decisions that are not on/off (Public / Private, Buyer / Seller).",
    ),
]

STYLES = LOOK_STYLES + PATTERNS


# Creative set: styles/_creative.py and styles/_creative_*.py
import importlib.util as _cu
from pathlib import Path as _CP
_cs = _cu.spec_from_file_location("_creative", _CP(__file__).with_name("_creative.py"))
_creative = _cu.module_from_spec(_cs)
_cs.loader.exec_module(_creative)
if _creative.CREATIVE.get("tabs"):
    STYLES = list(STYLES) + _creative.CREATIVE["tabs"]
    COMPONENT["families"] = list(COMPONENT["families"]) + ["Creative"]

# Spotlight set: styles/_spotlight.py
import importlib.util as _su
from pathlib import Path as _SP
_ss = _su.spec_from_file_location("_spotlight", _SP(__file__).with_name("_spotlight.py"))
_spotlight = _su.module_from_spec(_ss)
_ss.loader.exec_module(_spotlight)
if _spotlight.SPOTLIGHT.get("tabs"):
    STYLES = list(STYLES) + _spotlight.SPOTLIGHT["tabs"]
    COMPONENT["families"] = list(COMPONENT["families"]) + ["Spotlight"]

# Curation (styles/_retired.py): styles that are dated, repeat another style's idea or belong to another component
# are taken off the page here. Their definitions stay above, so removing one line from the list brings one back.
import importlib.util as _ru
from pathlib import Path as _RP
_rs = _ru.spec_from_file_location("_retired", _RP(__file__).with_name("_retired.py"))
_retired = _ru.module_from_spec(_rs)
_rs.loader.exec_module(_retired)
STYLES = _retired.keep(COMPONENT["slug"], STYLES, globals().get("MODEL"), COMPONENT)
