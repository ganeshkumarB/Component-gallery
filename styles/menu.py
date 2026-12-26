"""Dropdown menus, covered end to end. The anatomy (the button and the menu it opens), the seven looks, alignment,
sizes, every state and the edge cases live in styles/_menu_model.py; tools/build.py renders them into the complete
component page. STYLES keeps the default of each look (for counts, the home tile and styles.css) plus the one-job
patterns below, which are hand-built panels copied as they are (tools/behaviour.py adds data-ug="menu").
Command palettes and pickers with a search field are comboboxes, not menus, so they are not here."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_menu_model", _P(__file__).with_name("_menu_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    slug="menu",
    name="Dropdown menus",
    short="Menus",
    prefix="menu",
    blurb="Menus covered end to end: the button and its menu, seven looks, two alignments, three sizes, submenus, and the edge cases real product screens hit.",
    families=MODEL.FAMILIES + ["Pattern"],
)


_SVG = '<svg class="{c}" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{p}</svg>'
_CHEVRON = '<path d="M9 6l6 6-6 6"/>'
_CHECK = '<path d="M5 12l5 5 9-10"/>'
_SEARCH = '<circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/>'
_PENCIL = '<path d="M4 20l4-1L19 8l-3-3L5 16z"/><path d="M14 7l3 3"/>'
_COPY = '<rect x="9" y="9" width="11" height="11" rx="2"/><path d="M5 15V5h10"/>'
_FOLDER = '<path d="M3 7h6l2 2h10v10H3z"/>'
_TRASH = '<path d="M4 7h16"/><path d="M9 7V4h6v3"/><path d="M6 7l1 13h10l1-13"/>'

def ico(sid, paths, part="icon"):
    return _SVG.format(c=f"menu-{sid}__{part}", p=paths)

def item(sid, label, mod="", attrs="", pre="", post="", role="menuitem"):
    """One menu item: a button with role menuitem (or menuitemcheckbox / menuitemradio)."""
    cls = f"menu-{sid}__item" + (f" menu-{sid}__item--{mod}" if mod else "")
    return f'<button class="{cls}" role="{role}" type="button"{attrs}>{pre}{label}{post}</button>'

def menu(sid, rows, label="Actions"):
    return "\n".join([f'<div class="menu-{sid}" role="menu" aria-label="{label}">', *rows, "</div>"])

def sep(sid):
    return f'<div class="menu-{sid}__sep" role="separator"></div>'


LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "menu", "actions"],
         # FG-15: the copied code starts closed (trigger aria-expanded="false", menu hidden); the gallery draws it open
         html=MODEL.render(L, {"closed": True}, L["id"]), show=MODEL.render(L, {}, L["id"]),
         css=MODEL.look_css(L), note=L["note"], look=True)
    for L in MODEL.LOOKS
]

PATTERNS = [
    dict(
        id="account-header",
        name="Account header",
        family="Pattern",
        tags=["account", "avatar", "user"],
        html=menu("account-header", [
            '<div class="menu-account-header__who" aria-hidden="true"><span class="menu-account-header__avatar" aria-hidden="true">AK</span><span class="menu-account-header__id"><span class="menu-account-header__name">Asha Kapoor</span><span class="menu-account-header__mail">asha@northwind.co</span></span></div>',
            sep("account-header"),
            item("account-header", "Your profile"), item("account-header", "Preferences"), item("account-header", "Sign out"),
        ], "Account: Asha Kapoor, asha@northwind.co"),
        css='''.menu-account-header { box-sizing: border-box; display: grid; gap: 1px; width: 240px; padding: 6px; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #fff); box-shadow: 0 10px 30px -12px rgba(0, 0, 0, .25); }
.menu-account-header__who { display: flex; align-items: center; gap: 10px; padding: 2px 6px 4px; }
.menu-account-header__avatar { display: grid; place-items: center; width: 32px; height: 32px; border-radius: 50%; background: var(--accent, #2f62e8); color: var(--on-accent, #fff); font-size: 12px; font-weight: 600; letter-spacing: .02em; }
.menu-account-header__id { display: grid; gap: 2px; min-width: 0; }
.menu-account-header__name { font-size: 13px; font-weight: 600; line-height: 1.1; color: var(--fg, #111318); }
.menu-account-header__mail { font-size: 12px; line-height: 1.1; color: var(--muted, #666e7b); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.menu-account-header__sep { height: 1px; margin: 2px -6px 3px; background: var(--line, #e5e7eb); }
.menu-account-header__item { display: flex; align-items: center; height: 28px; padding: 0 8px; border: 0; border-radius: 6px; background: none; color: var(--fg, #111318); font: inherit; font-size: 13px; line-height: 1; text-align: left; white-space: nowrap; cursor: pointer; transition: background-color .12s; }
.menu-account-header__item:hover { background: var(--bg-2, #f4f5f7); }
.menu-account-header__item:active { opacity: .8; }
.menu-account-header__item:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }''',
        note="The header is not a menuitem: a menu may only hold items, so the identity is hidden from assistive tech and carried in the menu's name instead (Account: Asha Kapoor, asha@northwind.co). The email truncates with an ellipsis rather than widening the panel.",
    ),
    dict(
        id="workspace-check",
        name="Workspace check",
        family="Pattern",
        tags=["switcher", "check", "selected"],
        html=menu("workspace-check", [
            item("workspace-check", "Northwind Design", attrs=' aria-checked="true"', role="menuitemradio", post=ico("workspace-check", _CHECK, "check")),
            item("workspace-check", "Acme Platform", attrs=' aria-checked="false"', role="menuitemradio", post=ico("workspace-check", _CHECK, "check")),
            item("workspace-check", "Personal", attrs=' aria-checked="false"', role="menuitemradio", post=ico("workspace-check", _CHECK, "check")),
            sep("workspace-check"), item("workspace-check", "Create workspace…", "new"),
        ], "Switch workspace"),
        css='''.menu-workspace-check { box-sizing: border-box; display: grid; gap: 1px; width: 230px; padding: 6px; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg, #fff); box-shadow: 0 10px 30px -12px rgba(0, 0, 0, .25); }
.menu-workspace-check__item { display: flex; align-items: center; justify-content: space-between; gap: 12px; height: 30px; padding: 0 8px 0 10px; border: 0; border-radius: 6px; background: none; color: var(--fg, #111318); font: inherit; font-size: 13px; line-height: 1; text-align: left; white-space: nowrap; cursor: pointer; transition: background-color .12s; }
.menu-workspace-check__check { flex: 0 0 auto; color: var(--accent, #2f62e8); opacity: 0; transform: scale(.8); transition: opacity .15s, transform .15s; }
.menu-workspace-check__item[aria-checked="true"] { font-weight: 600; }
.menu-workspace-check__item[aria-checked="true"] .menu-workspace-check__check { opacity: 1; transform: scale(1); }
.menu-workspace-check__sep { height: 1px; margin: 3px -6px; background: var(--line, #e5e7eb); }
.menu-workspace-check__item--new { color: var(--muted, #666e7b); }
.menu-workspace-check__item:hover { background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); }
.menu-workspace-check__item:active { opacity: .8; }
.menu-workspace-check__item:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }
@media (prefers-reduced-motion: reduce) { .menu-workspace-check__check { transition: none; } }''',
        note="One-of-many selection with a trailing check: menuitemradio plus aria-checked. The check is always in the DOM and only fades in, so the layout never shifts when the choice changes.",
    ),
    dict(
        id="count-badges",
        name="Count badges",
        family="Pattern",
        tags=["count", "badge", "notification"],
        html=menu("count-badges", [
            item("count-badges", "Inbox", post='<span class="menu-count-badges__n">12</span>'),
            item("count-badges", "Mentions", post='<span class="menu-count-badges__n menu-count-badges__n--new">3</span>'),
            item("count-badges", "Assigned to me", post='<span class="menu-count-badges__n">7</span>'),
            item("count-badges", "Snoozed"),
        ], "Notifications"),
        css='''.menu-count-badges { box-sizing: border-box; display: grid; gap: 1px; width: 220px; padding: 4px; border: 1px solid var(--line, #e5e7eb); border-radius: 8px; background: var(--bg, #fff); box-shadow: 0 6px 20px -10px rgba(0, 0, 0, .3); }
.menu-count-badges__item { display: flex; align-items: center; justify-content: space-between; gap: 12px; height: 30px; padding: 0 6px 0 10px; border: 0; border-radius: 5px; background: none; color: var(--fg, #111318); font: inherit; font-size: 13px; line-height: 1; text-align: left; white-space: nowrap; cursor: pointer; transition: background-color .1s; }
.menu-count-badges__n { display: inline-grid; place-items: center; min-width: 20px; height: 18px; padding: 0 6px; border-radius: 999px; background: var(--bg-2, #f4f5f7); color: var(--muted, #666e7b); font-size: 11px; font-weight: 600; font-variant-numeric: tabular-nums; }
.menu-count-badges__n--new { background: var(--accent, #2f62e8); color: var(--on-accent, #fff); }
.menu-count-badges__item:hover { background: var(--bg-2, #f4f5f7); }
.menu-count-badges__item:hover .menu-count-badges__n { background: var(--bg, #fff); }
.menu-count-badges__item:hover .menu-count-badges__n--new { background: var(--accent, #2f62e8); }
.menu-count-badges__item:active { opacity: .8; }
.menu-count-badges__item:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }''',
        note="Counts sit in quiet grey pills; only the one that needs attention takes the accent. Rows without a count keep the same height so the list does not jitter when counts appear.",
    ),
    dict(
        id="radio-sort",
        name="Radio sort",
        family="Pattern",
        tags=["radio", "sort", "one-of"],
        html=menu("radio-sort", [
            '<div class="menu-radio-sort__label" role="presentation">Sort by</div>',
            item("radio-sort", "Name", attrs=' aria-checked="false"', role="menuitemradio"),
            item("radio-sort", "Date modified", attrs=' aria-checked="true"', role="menuitemradio"),
            item("radio-sort", "File size", attrs=' aria-checked="false"', role="menuitemradio"),
        ], "Sort"),
        css='''.menu-radio-sort { box-sizing: border-box; display: grid; gap: 1px; width: 210px; padding: 4px; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg, #fff); box-shadow: 0 10px 30px -12px rgba(0, 0, 0, .25); }
.menu-radio-sort__label { padding: 8px 10px 6px; color: var(--muted, #666e7b); font-size: 12px; font-weight: 500; line-height: 1; }
.menu-radio-sort__item { position: relative; display: flex; align-items: center; height: 30px; padding: 0 10px 0 32px; border: 0; border-radius: 6px; background: none; color: var(--fg, #111318); font: inherit; font-size: 13px; line-height: 1; text-align: left; white-space: nowrap; cursor: pointer; transition: background-color .12s; }
.menu-radio-sort__item::before { content: ""; position: absolute; left: 10px; top: 50%; width: 14px; height: 14px; margin-top: -8px; border: 1.5px solid var(--muted, #666e7b); border-radius: 50%; transition: border-color .12s; }
.menu-radio-sort__item::after { content: ""; position: absolute; left: 14px; top: 50%; width: 8px; height: 8px; margin-top: -4px; border-radius: 50%; background: var(--accent, #2f62e8); transform: scale(0); transition: transform .15s; }
.menu-radio-sort__item[aria-checked="true"]::before { border-color: var(--accent, #2f62e8); }
.menu-radio-sort__item[aria-checked="true"]::after { transform: scale(1); }
.menu-radio-sort__item:hover { background: var(--bg-2, #f4f5f7); }
.menu-radio-sort__item:hover::before { border-color: var(--fg, #111318); }
.menu-radio-sort__item:active { opacity: .8; }
.menu-radio-sort__item:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }
@media (prefers-reduced-motion: reduce) { .menu-radio-sort__item::after { transition: none; } }''',
        note="Radio dots instead of a trailing check when the group is small and labelled: the dot column shows at a glance that exactly one option is on.",
    ),
    dict(
        id="sheet-blocks",
        name="Sheet blocks",
        family="Pattern",
        tags=["ios", "sheet", "mobile", "rounded"],
        html=menu("sheet-blocks", [
            '<div class="menu-sheet-blocks__block">', item("sheet-blocks", "Copy link"), item("sheet-blocks", "Share…"), item("sheet-blocks", "Delete", "danger"), "</div>",
            '<div class="menu-sheet-blocks__block">', item("sheet-blocks", "Cancel", "cancel"), "</div>",
        ], "Post actions"),
        css='''.menu-sheet-blocks { display: grid; gap: 8px; width: 240px; }
.menu-sheet-blocks__block { display: grid; overflow: hidden; border-radius: 14px; background: var(--bg-2, #f4f5f7); box-shadow: 0 1px 0 var(--line, #e5e7eb) inset, 0 8px 24px -12px rgba(0, 0, 0, .3); }
.menu-sheet-blocks__item { display: flex; align-items: center; justify-content: center; height: 34px; border: 0; background: none; color: var(--accent, #2f62e8); font: inherit; font-size: 14px; line-height: 1; white-space: nowrap; cursor: pointer; transition: background-color .1s; }
.menu-sheet-blocks__item + .menu-sheet-blocks__item { border-top: 1px solid var(--line, #e5e7eb); }
.menu-sheet-blocks__item--danger { color: var(--danger, #b42318); }
.menu-sheet-blocks__item--cancel { font-weight: 600; }
.menu-sheet-blocks__item:hover { background: color-mix(in srgb, var(--fg, #111318) 6%, var(--bg-2, #f4f5f7)); }
.menu-sheet-blocks__item:active { background: color-mix(in srgb, var(--fg, #111318) 12%, var(--bg-2, #f4f5f7)); }
.menu-sheet-blocks__item:not(.menu-sheet-blocks__item--danger):hover, .menu-sheet-blocks__item:not(.menu-sheet-blocks__item--danger):active { color: color-mix(in srgb, var(--accent, #2f62e8) 72%, var(--fg, #111318)); }
.menu-sheet-blocks__item:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -3px; border-radius: 12px; }''',
        note="Action-sheet pattern: centred labels, hairline dividers inside a 14px block, Cancel in its own block. Heights are 34px here to fit the card; use 44px on touch screens.",
    ),
]

STYLES = LOOK_STYLES + PATTERNS


# Creative set: styles/_creative.py and styles/_creative_*.py
import importlib.util as _cu
from pathlib import Path as _CP
_cs = _cu.spec_from_file_location("_creative", _CP(__file__).with_name("_creative.py"))
_creative = _cu.module_from_spec(_cs)
_cs.loader.exec_module(_creative)
if _creative.CREATIVE.get("menu"):
    STYLES = list(STYLES) + _creative.CREATIVE["menu"]
    COMPONENT["families"] = list(COMPONENT["families"]) + ["Creative"]

# Spotlight set: styles/_spotlight.py
import importlib.util as _su
from pathlib import Path as _SP
_ss = _su.spec_from_file_location("_spotlight", _SP(__file__).with_name("_spotlight.py"))
_spotlight = _su.module_from_spec(_ss)
_ss.loader.exec_module(_spotlight)
if _spotlight.SPOTLIGHT.get("menu"):
    STYLES = list(STYLES) + _spotlight.SPOTLIGHT["menu"]
    COMPONENT["families"] = list(COMPONENT["families"]) + ["Spotlight"]

# Curation (styles/_retired.py): styles that are dated, repeat another style's idea or belong to another component
# are taken off the page here. Their definitions stay above, so removing one line from the list brings one back.
import importlib.util as _ru
from pathlib import Path as _RP
_rs = _ru.spec_from_file_location("_retired", _RP(__file__).with_name("_retired.py"))
_retired = _ru.module_from_spec(_rs)
_rs.loader.exec_module(_retired)
STYLES = _retired.keep(COMPONENT["slug"], STYLES, globals().get("MODEL"), COMPONENT)
