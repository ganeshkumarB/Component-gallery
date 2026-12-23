"""Search bars, covered end to end. The anatomy, the six looks, widths, sizes, every state and the edge cases live in
styles/_searchbar_model.py; tools/build.py renders them into the complete component page. STYLES keeps the default
of each look (for counts, the home tile and styles.css) plus the one-job patterns below, which are hand-built and
copied as they are. searchbar.js (optional) clears the field and runs the suggestions."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_searchbar_model", _P(__file__).with_name("_searchbar_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    slug="searchbar",
    name="Search bar",
    prefix="search",
    blurb="Search bars covered end to end: six looks, scope, shortcut, Search button, suggestions, result counts, every state, and what to do with no results.",
    families=MODEL.FAMILIES + ["Pattern"],
)

_DEMO = {"hero": dict(button_on=True), "brutalist": dict(button_on=True), "filled": dict(scope_on=True)}
LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "search", "find", "field"],
         html=MODEL.render(L, _DEMO.get(L["id"], dict(shortcut_on=True)), f"search-{L['id']}"), css=MODEL.look_css(L), note=L["note"], look=True)
    for L in MODEL.LOOKS
]

_I = '<svg class="{c}__icon" aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
_MAG = '<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>'
_CLOCK = '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>'
_X = '<svg aria-hidden="true" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M18 6 6 18M6 6l12 12"/></svg>'
_HIDE = "position: absolute; width: 1px; height: 1px; margin: -1px; padding: 0; overflow: hidden; clip-path: inset(50%); white-space: nowrap;"
_FOCUS = "outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px;"


def _ico(c, p):
    return _I.replace("{c}", c).replace("{p}", p)


def _field(c, label, value="", h=40):
    """A bordered search box: icon and a search input named by aria-label."""
    v = f' value="{value}"' if value else ""
    html = (f'<div class="{c}__box">{_ico(c, _MAG)}<input class="{c}__input" type="search" name="q" aria-label="{label}" '
            f'placeholder="{label}" autocomplete="off"{v}></div>')
    css = (f".{c}__box {{ display: flex; align-items: center; gap: 8px; box-sizing: border-box; height: {h}px; padding-inline: 12px; border: 1px solid var(--muted, #666e7b); border-radius: 8px; background: var(--bg, #fff); transition: border-color .15s, box-shadow .15s; }}\n"
           f".{c}__box:hover {{ border-color: var(--fg, #111318); }}\n"
           f".{c}__box:has(.{c}__input:focus-visible) {{ border-color: var(--accent, #2f62e8); box-shadow: 0 0 0 1px var(--accent, #2f62e8); }}\n"
           f".{c}__icon {{ flex: none; color: var(--muted, #666e7b); }}\n"
           f".{c}__input {{ flex: 1 1 auto; min-width: 0; height: 100%; margin: 0; padding: 0; border: 0; background: transparent; color: inherit; font: inherit; outline: none; appearance: none; }}\n"
           f".{c}__input::placeholder {{ color: var(--muted, #666e7b); opacity: 1; }}\n"
           f".{c}__input::-webkit-search-cancel-button {{ appearance: none; }}")
    return html, css


_scoped_box, _scoped_css = _field("search-scoped", "Search everything", "design")
_recent_box, _recent_css = _field("search-recent", "Search")
_table_box, _table_css = _field("search-table-filter", "Filter rows", "ac", 32)
_RECENT = ["Q3 roadmap", "Invoice 2041", "Priya Nair"]

PATTERNS = [
    dict(
        id="trigger",
        name="Search trigger",
        family="Pattern",
        tags=["command", "shortcut", "palette", "header"],
        html='<button class="search-trigger" type="button" aria-keyshortcuts="Meta+K">' + _ico("search-trigger", _MAG)
             + '<span class="search-trigger__text">Search…</span><kbd class="search-trigger__kbd" aria-hidden="true">⌘K</kbd></button>',
        css=f'''.search-trigger {{ display: inline-flex; align-items: center; gap: 8px; box-sizing: border-box; width: 240px; max-width: 100%; height: 36px; padding-inline: 10px 6px; border: 1px solid var(--muted, #666e7b); border-radius: 8px; background: var(--bg-2, #f4f5f7); color: var(--muted, #666e7b); font: inherit; font-size: 14px; line-height: 20px; text-align: start; cursor: pointer; transition: background-color .15s, color .15s; }}
.search-trigger__icon {{ flex: none; }}
.search-trigger__text {{ flex: 1 1 auto; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }}
.search-trigger__kbd {{ flex: none; padding: 0 5px; border: 1px solid var(--line, #e5e7eb); border-radius: 4px; background: var(--bg, #fff); font: 500 12px/18px ui-monospace, SFMono-Regular, Menlo, monospace; }}
.search-trigger:hover {{ background: var(--bg, #fff); color: var(--fg, #111318); }}
.search-trigger:active {{ scale: .99; }}
.search-trigger:focus-visible {{ {_FOCUS} }}
@media (prefers-reduced-motion: reduce) {{ .search-trigger {{ transition: none; }} .search-trigger:active {{ scale: none; }} }}
@media (forced-colors: active) {{ .search-trigger {{ border-color: ButtonText; }} }}''',
        note="A button dressed as a field, for an app header: it opens your command palette (⌘K or Ctrl K), so it stays small and never takes typing itself. Its name is the visible “Search…”; aria-keyshortcuts declares the key.",
    ),
    dict(
        id="scoped",
        name="Scoped results",
        family="Pattern",
        tags=["scope", "counts", "results", "tabs"],
        html='''<form class="search-scoped" role="search">
  ''' + _scoped_box + '''
  <fieldset class="search-scoped__scopes">
    <legend class="search-scoped__legend">Show results from</legend>
''' + "\n".join(f'    <label class="search-scoped__scope"><input class="search-scoped__radio" type="radio" name="search-scoped" value="{v}"{" checked" if v == "all" else ""}><span>{l} <span class="search-scoped__n">{n}</span></span></label>'
                for v, l, n in [("all", "All", 24), ("projects", "Projects", 8), ("people", "People", 3), ("files", "Files", 13)]) + '''
  </fieldset>
</form>''',
        css=f'''.search-scoped {{ width: 360px; max-width: 100%; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}
{_scoped_css}
.search-scoped__scopes {{ display: flex; flex-wrap: wrap; gap: 6px; min-width: 0; margin: 10px 0 0; padding: 0; border: 0; }}
.search-scoped__legend {{ {_HIDE} }}
.search-scoped__scope {{ position: relative; display: inline-flex; align-items: center; min-height: 32px; padding: 0 12px; box-sizing: border-box; border: 1px solid var(--muted, #666e7b); border-radius: 999px; color: var(--fg, #111318); font-size: 13px; font-weight: 500; cursor: pointer; transition: background-color .15s, color .15s; }}
.search-scoped__radio {{ position: absolute; opacity: 0; width: 1px; height: 1px; margin: 0; pointer-events: none; }}
.search-scoped__n {{ margin-inline-start: 4px; color: var(--muted, #666e7b); font-variant-numeric: tabular-nums; }}
.search-scoped__scope:hover {{ background: var(--bg-2, #f4f5f7); }}
.search-scoped__scope:has(.search-scoped__radio:checked) {{ border-color: var(--fg, #111318); background: var(--fg, #111318); color: var(--bg, #fff); }}
.search-scoped__scope:has(.search-scoped__radio:checked) .search-scoped__n {{ color: inherit; }}
.search-scoped__scope:has(.search-scoped__radio:focus-visible) {{ {_FOCUS} }}
@media (prefers-reduced-motion: reduce) {{ .search-scoped__box, .search-scoped__scope {{ transition: none; }} }}
@media (forced-colors: active) {{ .search-scoped__box {{ border-color: CanvasText; }} .search-scoped__scope:has(.search-scoped__radio:checked) {{ forced-color-adjust: none; background: Highlight; color: HighlightText; }} }}''',
        note="Results split by type, with a count on each: one radio group under the field (one tab stop, arrow keys), so the scope is part of the search and the counts tell people where to look before they switch.",
    ),
    dict(
        id="recent",
        name="Recent searches",
        family="Pattern",
        tags=["history", "recent", "empty-state", "suggestions"],
        html='''<div class="search-recent">
  ''' + _recent_box + '''
  <div class="search-recent__panel">
    <div class="search-recent__head"><span class="search-recent__title">Recent</span><button class="search-recent__clearall" type="button">Clear history</button></div>
    <ul class="search-recent__list">
''' + "\n".join(f'      <li class="search-recent__item"><button class="search-recent__run" type="button">{_ico("search-recent", _CLOCK)}<span>{r}</span></button><button class="search-recent__remove" type="button" aria-label="Remove {r}">{_X}</button></li>' for r in _RECENT) + '''
    </ul>
  </div>
</div>''',
        css=f'''.search-recent {{ width: 320px; max-width: 100%; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}
{_recent_css}
.search-recent__panel {{ margin-top: 6px; padding: 6px; border: 1px solid var(--line, #e5e7eb); border-radius: 8px; background: var(--bg, #fff); box-shadow: 0 8px 24px -10px rgba(0, 0, 0, .3); }}
.search-recent__head {{ display: flex; align-items: center; justify-content: space-between; gap: 8px; padding: 2px 4px 4px 8px; }}
.search-recent__title {{ color: var(--muted, #666e7b); font-size: 12px; font-weight: 600; }}
.search-recent__clearall {{ min-height: 28px; padding: 0 8px; border: 0; border-radius: 6px; background: transparent; color: var(--accent, #2f62e8); font: inherit; font-size: 12px; font-weight: 600; cursor: pointer; }}
.search-recent__clearall:hover {{ background: var(--bg-2, #f4f5f7); }}
.search-recent__list {{ margin: 0; padding: 0; list-style: none; }}
.search-recent__item {{ display: flex; align-items: center; gap: 2px; border-radius: 6px; }}
.search-recent__item:hover {{ background: var(--bg-2, #f4f5f7); }}
.search-recent__run {{ display: flex; flex: 1 1 auto; align-items: center; gap: 8px; min-width: 0; min-height: 36px; padding: 0 8px; border: 0; border-radius: 6px; background: transparent; color: inherit; font: inherit; text-align: start; cursor: pointer; }}
.search-recent__run span {{ overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }}
.search-recent__remove {{ display: grid; place-items: center; flex: none; width: 28px; height: 28px; margin-inline-end: 4px; border: 0; border-radius: 6px; background: transparent; color: var(--muted, #666e7b); cursor: pointer; }}
.search-recent__remove:hover {{ background: var(--bg, #fff); color: var(--fg, #111318); }}
.search-recent__clearall:focus-visible, .search-recent__run:focus-visible, .search-recent__remove:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }}
@media (prefers-reduced-motion: reduce) {{ .search-recent__box {{ transition: none; }} }}
@media (forced-colors: active) {{ .search-recent__box, .search-recent__panel {{ border-color: CanvasText; }} }}''',
        note="What the empty field shows on focus: the last few searches as buttons that run them again, each with its own named Remove, and Clear history for all. Buttons, not a listbox, so Tab reaches every one.",
    ),
    dict(
        id="table-filter",
        name="Table filter",
        family="Pattern",
        tags=["table", "filter", "compact", "count"],
        html='''<div class="search-table-filter">
  ''' + _table_box + '''
  <p class="search-table-filter__status" role="status">12 of 48 rows</p>
</div>''',
        css=f'''.search-table-filter {{ display: flex; flex-wrap: wrap; align-items: center; gap: 8px 12px; color: var(--fg, #111318); font-size: 13px; line-height: 18px; }}
{_table_css}
.search-table-filter__box {{ width: 200px; max-width: 100%; border-radius: 6px; }}
.search-table-filter__status {{ margin: 0; color: var(--muted, #666e7b); font-variant-numeric: tabular-nums; }}
@media (prefers-reduced-motion: reduce) {{ .search-table-filter__box {{ transition: none; }} }}
@media (forced-colors: active) {{ .search-table-filter__box {{ border-color: CanvasText; }} }}''',
        note="A compact filter for a table toolbar: 32px tall, filtering as you type, with “12 of 48 rows” in a role=\"status\" line so the change is announced and nobody wonders where the rows went.",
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
