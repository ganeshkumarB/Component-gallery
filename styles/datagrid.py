"""Data grids, covered end to end. The anatomy, the six looks, every state and the edge cases live in
styles/_datagrid_model.py; tools/build.py renders them into the complete component page. STYLES keeps one grid per look
(for counts and styles.css) plus the patterns below: the same grid at work, each with its own columns and skin."""
import importlib.util as _u
import re as _re
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_datagrid_model", _P(__file__).with_name("_datagrid_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    roomy=True,
    slug="datagrid",
    name="Data grids",
    short="Data grid",
    prefix="datagrid",
    blurb="A table to work in: type in a cell, select a range, paste from a spreadsheet, freeze a column.",
    families=MODEL.FAMILIES + ["Pattern"],
)

LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "spreadsheet", "excel", "editable", "cells", "table"],
         html=MODEL.render(L, MODEL.compose(None, None, [p["id"] for p in MODEL.PARTS if p.get("on")]), L["id"]),
         css=MODEL.look_css(L), note=L["note"], look=True, wide=True)
    for L in MODEL.LOOKS
]

# ------------------------------------------------------------------ patterns
def _pattern(id, name, m, rules, note, tags, edit=None):
    look = dict(id=id, rules=rules)
    c = f"datagrid-{id}"
    html = MODEL.render(look, m, c)
    if edit:
        html = edit(html, c)
    drop = tuple(f".{c}{p}" for p in ("__state", "__bone") + (() if m.get("total_on") else ("__sum",)))   # parts this one doesn't have
    css = "\n".join(x for x in MODEL.look_css(look).split("\n") if not x.startswith(drop))
    return dict(id=id, name=name, family="Pattern", wide=True, tags=["pattern"] + tags, html=html, css=css, note=note)


def _chips(html, c, keys):
    """Show the values of these columns as chips; datagrid.js keeps the chip and changes its words."""
    for k in keys:
        html = _re.sub(rf'(<th class="[^"]*__th[^"]*" scope="col" data-key="{k}")', r"\1 data-chip", html)
    return _re.sub(rf'(<td class="{c}__cell {c}__cell--pick[^>]*>)([^<]+)(</td>)', rf'\1<span class="{c}__chip" data-is="\2">\2</span>\3', html)


_BOX = "border: 1px solid var(--line, #e5e7eb); border-radius: 16px;"
_CHIP = ".{c}__chip { --_hue: var(--muted, #666e7b); display: inline-block; max-width: 100%; box-sizing: border-box; overflow: hidden; padding: 2px 9px; border-radius: 999px; background: color-mix(in srgb, var(--_hue) 14%, var(--bg, #ffffff)); color: color-mix(in srgb, var(--_hue) 55%, var(--fg, #111318)); font-size: 12.5px; font-weight: 600; text-overflow: ellipsis; vertical-align: middle; }"
_FC = "@media (forced-colors: active) { .{c}__chip { border: 1px solid CanvasText; } }"

# 1. A budget: every row and every month adds up as it is typed
_MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun"]
_BUD = [("Salaries", [42000, 42000, 43500, 43500, 43500, 45000]), ("Rent", [6200] * 6), ("Software", [1850, 1850, 2100, 2100, 2240, 2240]),
        ("Travel", [900, 1400, 3200, 650, 1100, 2800]), ("Training", [0, 1200, 0, 1200, 0, 1200]), ("Tax refund", [0, 0, -4800, 0, 0, 0])]


def _budget(html, c):
    return _re.sub(rf'(<td class="{c}__cell {c}__cell--num" data-v="-?\d+") data-readonly>', r"\1 data-readonly data-sum>", html).replace('data-v="-4800"', 'data-v="-4800" data-minus')


# 2. A rota: a choice in every cell, so its colour shows the gaps
_DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
_SH = ["Early", "Late", "Night", "Off"]
_ROTA = [("Aiko Tanaka", "Early Early Early Late Late Off Off"), ("Mateo Ruiz", "Late Late Off Off Early Early Early"), ("Priya Nair", "Night Night Off Off Late Late Night"),
         ("Jonas Weber", "Off Off Night Night Night Off Late"), ("Amara Okafor", "Early Off Late Early Off Night Off")]

# 3. Translations: one language is behind, and the blanks say where
_TR = [("nav.home", "Home", "Startseite", "Accueil"), ("cart.empty", "Your cart is empty", "Ihr Warenkorb ist leer", ""), ("cart.pay", "Pay now", "Jetzt bezahlen", "Payer"),
       ("form.saved", "Changes saved", "Änderungen gespeichert", "Modifications enregistrées"), ("form.retry", "Try again", "", "Réessayer"), ("sign.out", "Sign out", "Abmelden", "")]

# 4. A short list of tasks, with a tick at the end of each
_TASKS = [("Send the July invoice", "Priya", "Doing", 2, False), ("Book the Harbour visit", "Mateo", "To do", 1, False), ("Fix the sign-up email", "Aiko", "Review", 3, False), ("New price list", "Jonas", "Done", 5, True), ("Renew the domain", "Amara", "To do", 1, False)]

PATTERNS = [
    _pattern("budget", "Budget by month", dict(title="Budget, first half", pinned=1, total_on=True, add="Add a line", status="6 lines", sum_of=["m0", "m1", "m2", "m3", "m4", "m5", "sum"],
             cols=[dict(k="line", t="Line", w=108)] + [dict(k=f"m{i}", t=n, type="number", w=74) for i, n in enumerate(_MON)] + [dict(k="sum", t="Total", type="number", w=88, readonly=True)],
             rows=[[n] + v + [sum(v)] for n, v in _BUD]), [
        ".{c} { --_col: transparent; --_head: var(--bg-2, #f4f5f7); " + _BOX + " }",
        ".{c}__title { font-size: 17px; }  .{c} .{c}__cell[data-readonly] { color: var(--_fg); font-weight: 600; }  .{c}__sum { border-block-start: 1px solid color-mix(in srgb, var(--fg, #111318) 45%, transparent); }",
        # money out is a minus and red, so it is told by more than its colour
        ".{c} .{c}__row [data-minus] { color: var(--_bad); }"],
        "Type in any month: its row, its column and the grand total follow. The first column stays while the months scroll.", ["budget", "finance", "totals", "months"], _budget),
    _pattern("rota", "Weekly rota", dict(title="Rota, 8 to 14 June", pinned=1, add_on=False, status="5 people",
             cols=[dict(k="who", t="Person", w=118)] + [dict(k=d.lower(), t=d, type="pick", w=51, options=_SH) for d in _DAYS], rows=[[n] + s.split() for n, s in _ROTA]), [
        ".{c} { --_col: transparent; --_row: transparent; " + _BOX + " padding-block-end: 4px; }  .{c}__title { font-size: 17px; }",
        ".{c}__table { border-spacing: 0; }  .{c} .{c}__cell--pick { padding: 3px; }  .{c}__cell--pick::after { display: none; }  .{c}__th:not(:first-child) { padding-inline: 4px; text-align: center; }  .{c}__th:not(:first-child) .{c}__pin { display: none; }",
        _CHIP.replace("display: inline-block", "display: block").replace("padding: 2px 9px; border-radius: 999px", "padding: 7px 2px; border-radius: 8px; text-align: center").replace("font-size: 13px", "font-size: 12.5px"),
        ".{c}__chip[data-is=\"Early\"] { --_hue: #e09600; }  .{c}__chip[data-is=\"Late\"] { --_hue: var(--accent, #2f62e8); }  .{c}__chip[data-is=\"Night\"] { background: light-dark(#2b3040, #dfe3ee); color: light-dark(#ffffff, #15161a); }  .{c}__chip[data-is=\"Off\"] { background: none; color: var(--muted, #666e7b); font-weight: 400; }", _FC],
        "One choice in each cell. Press E, L, N or O to set a shift, or copy one across the week.", ["rota", "schedule", "shifts", "calendar"], lambda h, c: _chips(h, c, [d.lower() for d in _DAYS])),
    _pattern("words", "Translations", dict(title="Translations", pinned=1, add="Add a key", status="3 missing",
             cols=[dict(k="key", t="Key", w=104, readonly=True), dict(k="en", t="English", w=150), dict(k="de", t="German", w=184), dict(k="fr", t="French", w=172)], rows=[list(x) for x in _TR]), [
        ".{c} { --_head: var(--bg-2, #f4f5f7); " + _BOX + " }  .{c}__title { font-size: 17px; }",
        ".{c}__row .{c}__cell:first-child { font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 12.5px; }",
        # an empty cell says so itself: the word comes from the look, so it is never copied or saved
        ".{c}__cell:empty { background: color-mix(in srgb, var(--warning, #b54708) 8%, var(--bg, #ffffff)); }  .{c}__cell:empty::before { content: \"Missing\"; color: var(--warning, #b54708); font-size: 13px; }",
        "@media (forced-colors: active) { .{c}__cell:empty { border: 1px dashed CanvasText; } }"],
        "Text cells with the gaps marked. Paste a whole language from a spreadsheet in one go.", ["translation", "language", "text", "content"]),
    _pattern("tasks", "Task list", dict(title="This week", pinned=1, add="Add a task", status="5 tasks",
             cols=[dict(k="task", t="Task", w=170), dict(k="who", t="Owner", type="pick", w=78, options=["Aiko", "Amara", "Jonas", "Mateo", "Priya"]), dict(k="state", t="Status", type="pick", w=88, options=["To do", "Doing", "Review", "Done"]), dict(k="pts", t="Points", type="number", w=70, min=0, max=13, whole=True), dict(k="done", t="Done", type="check", w=70)],
             rows=[list(x) for x in _TASKS]), [
        ".{c} { --_col: transparent; --_k: calc(1.1 * var(--density, 1)); " + _BOX + " }  .{c}__title { font-size: 17px; }",
        _CHIP,
        ".{c}__chip:is([data-is=\"Aiko\"], [data-is=\"Amara\"], [data-is=\"Jonas\"], [data-is=\"Mateo\"], [data-is=\"Priya\"]) { padding-inline: 0; background: none; color: inherit; font-weight: 400; }",
        ".{c}__chip[data-is=\"Doing\"] { --_hue: var(--accent, #2f62e8); }  .{c}__chip[data-is=\"Review\"] { --_hue: #e09600; }  .{c}__chip[data-is=\"Done\"] { --_hue: var(--success, #067647); }",
        ".{c}__row:has(.{c}__tick--yes) .{c}__cell:first-child { color: var(--muted, #666e7b); text-decoration: line-through; }", _FC],
        "Text, a person, a status, a number and a tick side by side. Space ticks a task off.", ["tasks", "todo", "project", "status"], lambda h, c: _chips(h, c, ["who", "state"])),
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
