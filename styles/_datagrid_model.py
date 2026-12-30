"""Data grids, covered end to end: a table people work in, not only read. One anatomy, six looks, three densities, frozen
columns, every state a cell goes through and the edge cases of typing into a table. Rendered by render() here and, in
the browser, by src/assets/js/render-datagrid.js (a line-for-line port; tools/check.py compares the two).

Anatomy:  <div class="datagrid-{look}[ --s|--l]" data-ug="datagrid" data-pinned="1" [data-sep="."] [dir] [data-busy]>
            <p __title id>Stock</p>
            <div __scroll role="region" aria-labelledby tabindex="0">
              <table __table style="width"><colgroup><col style="width">…</colgroup>
                <thead><tr><th __th scope="col" data-type="text|number|pick|check" [data-options|data-min|data-pre|data-readonly|aria-sort]>
                  <span __label>Item</span><button __pin tabindex="-1" aria-pressed></button><span __grip></span></th>…</tr></thead>
                <tbody><tr __row><th __cell __cell--pin scope="row">Oak desk</th><td __cell [__cell--num|--check|--pick] data-v>…</td>…</tr></tbody>
                [<tfoot><tr>…<td __sum data-sum>…</td></tr></tfoot>]
              </table>
            </div>
            [<div __foot>[<button __add>Add item</button>]<p __status role="status">5 items</p>[<button __undo>Undo</button>]</div>]
          </div>
Without a script it is a plain, readable table in a named region that scrolls. datagrid.js turns it into a grid: one Tab
stop, arrows between cells, typing in place, ranges, copy and paste, Undo, sorting, column widths and freezing.
"""
import importlib.util as _fu
from pathlib import Path as _FP

_fs = _fu.spec_from_file_location("_flat", _FP(__file__).with_name("_flat.py"))
_flat = _fu.module_from_spec(_fs)
_fs.loader.exec_module(_flat)
import html as _h
import re as _re

SVG = '<svg{cls} aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {"tick": '<path d="m3.5 8.5 3 3 6-7"/>', "pin": '<path d="M5.5 2.5h5M6.5 2.5v4L4.5 9h7l-2-2.5v-4M8 9v4.5"/>', "plus": '<path d="M8 3v10M3 8h10"/>'}


def icon(name, size=16, cls=""):
    return SVG.format(cls=f' class="{cls}"' if cls else "", s=size, p=ICONS[name])


# ------------------------------------------------------------------ looks (the skin over the anatomy)
LOOKS = [
    dict(id="sheet", name="Sheet", family="Classic", rules=[
        ".{c} { --_head: var(--bg-2, #f4f5f7); border: 1px solid var(--line, #e5e7eb); border-radius: 16px; box-shadow: 0 1px 2px rgba(16, 24, 40, .04); }"],
     note="Every cell ruled, like a spreadsheet, so people see at once that they can type in it. The default."),
    dict(id="rows", name="Rows", family="Minimal", rules=[
        ".{c} { --_col: transparent; }",
        ".{c}__th { border-block-end-color: color-mix(in srgb, var(--fg, #111318) 60%, transparent); color: var(--_fg); }",
        ".{c}__cell--on { border-radius: 4px; }"],
     note="Only a hairline under each row. It looks like a calm table until a cell is picked. For grids that are read more than edited."),
    dict(id="tiles", name="Tiles", family="Soft", rules=[
        ".{c} { --_col: transparent; --_row: transparent; --_head: var(--bg-2, #f4f5f7); --_gap: 4px; padding: 8px; border-radius: 22px; background: var(--bg-2, #f4f5f7); }",
        ".{c}__title { padding: 10px 12px 6px; }  .{c}__foot { padding-inline: 12px; }",
        ".{c}__cell { border-radius: 10px; background: var(--_surface); }  .{c}__scroll { border-radius: 10px; }",
        ],
     note="Each cell is its own small tile on a tinted tray. Friendly, and easy to hit with a finger. For short grids."),
    dict(id="night", name="Night", family="Dark", rules=[
        ".{c} { --_fg: #f4f4f5; --_muted: #a4a6b0; --_surface: #15161a; --_head: #1d1f25; --_col: rgba(255, 255, 255, .06); --_row: rgba(255, 255, 255, .1); --_on: #8fb4ff; --_bad: #fda29b; --_good: #47cd89; --_tone: #ffffff; border-radius: 18px; background: #15161a; }",
        ".{c}__input { color-scheme: dark; }"],
     note="Always dark, with one bright cell to work in. For operations rooms and long evenings with numbers."),
    dict(id="ledger", name="Ledger", family="Editorial", rules=[
        ".{c} { --_col: transparent; --_row: transparent; --_head: var(--bg, #ffffff); border-block: 2px solid var(--fg, #111318); }",
        ".{c}__title { padding: 18px 12px 10px; font-size: calc(22px * var(--_fk)); letter-spacing: -.025em; line-height: 28px; }",
        ".{c}__th { border-block-end: 1px solid var(--fg, #111318); color: var(--_fg); }",
        # wide bands of three rows, the way ledger paper is printed
        ".{c}__row:nth-child(6n + 1) .{c}__cell, .{c}__row:nth-child(6n + 2) .{c}__cell, .{c}__row:nth-child(6n + 3) .{c}__cell { --_surface: color-mix(in srgb, var(--fg, #111318) 4%, var(--bg, #ffffff)); }",
        ".{c}__foot { border-block-start: 1px solid var(--fg, #111318); }"],
     note="Bands of three rows, as on ledger paper, between two heavy rules. The eye keeps its place across many columns."),
    dict(id="code", name="Code", family="Line", rules=[
        ".{c} { --_fk: .86; --_k: calc(.9 * var(--density, 1)); --_col: transparent; --_line: dashed; border: 1px solid var(--line, #e5e7eb); border-radius: 4px; font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }",
        ".{c}__title::before { content: \"# \" / \"\"; color: var(--_muted); font-weight: 400; }  .{c}__row .{c}__cell:first-child { color: color-mix(in srgb, var(--accent, #2f62e8) 80%, var(--fg, #111318)); }"],
     note="Monospaced and tight, with dashed rows and coloured names, like a config file. For settings and keys with technical people."),
]
FAMILIES = ["Classic", "Minimal", "Soft", "Dark", "Editorial", "Line"]


def look_css(L):
    c = f"datagrid-{L['id']}"
    ring = "outline: 2px solid var(--_on); outline-offset: 2px;"
    lines = [
        f".{c} {{ --_k: var(--density, 1); --_fk: 1; --_fg: var(--fg, #111318); --_muted: var(--muted, #666e7b); --_surface: var(--bg, #ffffff); --_head: var(--bg, #ffffff); --_row: var(--line, #e5e7eb); --_col: var(--line, #e5e7eb); --_line: solid; --_gap: 0px; --_on: var(--accent, #2f62e8); --_bad: var(--danger, #b42318); --_good: var(--success, #067647); --_tone: var(--fg, #111318); "
        f"box-sizing: border-box; width: fit-content; max-width: 100%; overflow: clip; background: var(--_surface); color: var(--_fg); font-size: calc(14px * var(--_fk)); line-height: 20px; text-align: start; }}",
        f".{c}__title {{ margin: 0; padding: calc(18px * var(--_k)) 12px calc(14px * var(--_k)); font-size: calc(16px * var(--_fk)); font-weight: 650; line-height: 24px; letter-spacing: -.01em; }}",
        f".{c}__scroll {{ position: relative; overflow: auto; overscroll-behavior-inline: contain; }}  .{c}__scroll:focus-visible {{ {ring} outline-offset: -2px; }}",
        f".{c}__table {{ margin: 0; border-collapse: separate; border-spacing: var(--_gap); table-layout: fixed; font-variant-numeric: tabular-nums; }}",
        f".{c} :where(.{c}__th, .{c}__cell, .{c}__sum) {{ position: relative; box-sizing: border-box; height: calc(44px * var(--_k)); padding: 0 12px; overflow: hidden; border: 0; border-block-end: 1px var(--_line) var(--_row); border-inline-end: 1px var(--_line) var(--_col); font-weight: 400; text-align: start; text-overflow: ellipsis; white-space: nowrap; }}  .{c} :where(.{c}__th, .{c}__cell, .{c}__sum):last-child {{ border-inline-end: 0; }}",
        f".{c}__th {{ position: sticky; inset-block-start: 0; z-index: 3; background: var(--_head); color: var(--_muted); font-size: calc(13px * var(--_fk)); user-select: none; }}  .{c}__th--num {{ text-align: end; }}  .{c}__th[data-type=\"check\"] {{ text-align: center; }}",
        f".{c}__label {{ display: inline-block; max-width: 100%; overflow: hidden; font-weight: 600; text-overflow: ellipsis; vertical-align: middle; }}  .{c}__th[data-sortable] {{ cursor: pointer; }}  .{c}__th[data-sortable]:hover {{ color: var(--_fg); }}  .{c}__th[aria-sort] {{ color: var(--_fg); }}  .{c}__th[aria-sort=\"ascending\"] .{c}__label::after {{ content: \" ↑\" / \"\"; }}  .{c}__th[aria-sort=\"descending\"] .{c}__label::after {{ content: \" ↓\" / \"\"; }}",
        # the pin shows when a header is pointed at, tapped or focused, and stays while it holds
        f".{c}__pin {{ position: absolute; inset-block: 0; inset-inline-end: 4px; display: grid; place-items: center; width: 36px; height: 36px; margin: auto -6px; padding: 6px; border: 0; border-radius: 12px; background: var(--_head) content-box; color: var(--_muted); opacity: 0; cursor: pointer; }}  .{c}__th:is(:hover, :focus-within, :focus) .{c}__pin, .{c}__pin[aria-pressed=\"true\"] {{ opacity: 1; }}  .{c}__pin:hover {{ background-color: color-mix(in srgb, var(--_tone) 10%, var(--_head)); color: var(--_fg); }}  .{c}__pin[aria-pressed=\"true\"] {{ color: var(--_on); }}  .{c}__pin:focus-visible {{ {ring} outline-offset: -8px; }}  .{c}__th:not([data-sortable]) .{c}__pin {{ display: none; }}",
        f".{c}__th--num .{c}__pin {{ inset-inline: 2px auto; }}",
        f".{c}__grip {{ position: absolute; inset-block: 0; inset-inline-end: 0; z-index: 1; width: 10px; cursor: col-resize; touch-action: none; }}  .{c}__grip::after {{ content: \"\"; position: absolute; inset-block: 25%; inset-inline-end: 1px; width: 2px; border-radius: 1px; background: var(--_on); opacity: 0; }}  .{c}__th:hover .{c}__grip::after {{ opacity: .35; }}  .{c}__grip:hover::after, .{c}__grip--on::after {{ inset-block: 0; opacity: 1; }}",
        f".{c}__cell {{ background: var(--_surface); cursor: default; }}  .{c}__row:hover .{c}__cell {{ background: color-mix(in srgb, var(--_tone) 3%, var(--_surface)); }}  .{c}__cell--num {{ text-align: end; }}  .{c}__cell--check {{ text-align: center; }}  .{c}__cell[data-readonly] {{ color: var(--_muted); }}",
        f".{c}__cell--pick::after {{ content: \"\"; position: absolute; inset-block-start: calc(50% - 5px); inset-inline-end: 6px; width: 6px; height: 6px; border: solid var(--_muted); border-width: 0 1.5px 1.5px 0; transform: rotate(45deg); opacity: 0; }}  .{c} :is(.{c}__cell--pick:hover, .{c}__cell--on)::after {{ opacity: 1; }}",
        f".{c}__tick {{ display: inline-grid; place-items: center; box-sizing: border-box; width: 18px; height: 18px; border: 1.5px solid var(--_muted); border-radius: 5px; vertical-align: middle; }}  .{c}__tick svg {{ display: block; }}  .{c}__tick--yes {{ border-color: var(--_on); background: var(--_on); color: var(--_surface); }}",
        # a frozen column stands still and drops a shadow on what slides under it
        f".{c}__cell--pin, .{c}__th--pin {{ position: sticky; inset-inline-start: var(--_at, 0px); z-index: 2; }}  .{c}__th--pin {{ z-index: 4; }}  .{c}__cell--edge, .{c}__th--edge {{ clip-path: inset(0 -12px); transition: box-shadow .15s; }}  .{c}__scroll[data-moved] :is(.{c}__cell--edge, .{c}__th--edge) {{ box-shadow: 1px 0 0 var(--_row), 8px 0 10px -8px rgba(16, 24, 40, .28); }}  .{c}:dir(rtl) .{c}__scroll[data-moved] :is(.{c}__cell--edge, .{c}__th--edge) {{ box-shadow: -1px 0 0 var(--_row), -8px 0 10px -8px rgba(16, 24, 40, .28); }}",
        f".{c} .{c}__cell[aria-selected=\"true\"] {{ background: color-mix(in srgb, var(--_on) 13%, var(--_surface)); }}  .{c} :is(.{c}__cell--on, .{c}__th--on) {{ outline: 2px solid var(--_on); outline-offset: -2px; }}  .{c}:not(:focus-within) .{c}__cell--on:not(.{c}__cell--show) {{ outline-color: color-mix(in srgb, var(--_on) 45%, transparent); }}",
        f".{c} .{c}__cell[aria-invalid=\"true\"] {{ background: color-mix(in srgb, var(--_bad) 9%, var(--_surface)); color: var(--_bad); }}  .{c}__cell[aria-invalid=\"true\"].{c}__cell--on {{ outline-color: var(--_bad); }}",
        f".{c} .{c}__row .{c}__cell--saving, .{c} .{c}__row .{c}__cell--saved {{ background: linear-gradient(var(--_on), var(--_on)) no-repeat 0 100% / 100% 2px, var(--_surface); }}  .{c} .{c}__row .{c}__cell--saving {{ background-size: 40% 2px, auto; animation: {c}-save .9s ease-in-out infinite alternate; }}  .{c}__cell--saved {{ --_on: var(--_good); }}  @keyframes {c}-save {{ to {{ background-position: 100% 100%, 0 0; }} }}",
        f".{c} .{c}__row .{c}__cell--edit {{ padding: 0; overflow: visible; outline: 0; z-index: 3; }}  .{c}__cell--edit::after {{ display: none; }}  .{c}__input {{ position: absolute; inset: 0; box-sizing: border-box; width: 100%; min-width: 0; height: 100%; margin: 0; padding: 0 12px; border: 0; border-radius: 0; background: var(--_surface); color: var(--_fg); font: inherit; text-align: inherit; outline: 2px solid var(--_on); outline-offset: -2px; box-shadow: 0 6px 16px -6px rgba(16, 24, 40, .35); }}",
        f".{c}__sum {{ height: calc(48px * var(--_k)); border-block-end: 0; background: var(--_head); font-weight: 600; }}  .{c}__sum--num {{ text-align: end; }}",
        f".{c}__foot {{ display: flex; align-items: center; gap: 0 14px; min-height: calc(52px * var(--_k)); padding: 6px 12px; font-size: calc(13px * var(--_fk)); }}  .{c}__status {{ flex: 1; min-width: 0; margin: 0; color: var(--_muted); line-height: 17px; text-align: end; font-variant-numeric: tabular-nums; }}  .{c}__status--bad {{ color: var(--_bad); }}  .{c}__status:first-child {{ text-align: start; }}",
        f".{c} :is(.{c}__add, .{c}__undo, .{c}__retry) {{ display: inline-flex; align-items: center; gap: 6px; flex: none; min-height: 36px; margin-inline: -8px; padding: 0 8px; border: 0; border-radius: 8px; background: none; color: var(--_fg); font: inherit; font-weight: 600; cursor: pointer; }}  .{c} :is(.{c}__add, .{c}__undo, .{c}__retry):hover {{ background: color-mix(in srgb, var(--_tone) 7%, transparent); }}  .{c} :is(.{c}__add, .{c}__undo, .{c}__retry):focus-visible {{ {ring} outline-offset: -2px; }}  .{c}__undo[hidden] {{ display: none; }}",
        f".{c}__state {{ height: calc(200px * var(--_k)); padding: 0 24px; color: var(--_muted); }}  .{c}__note {{ position: sticky; inset-inline-start: 24px; width: fit-content; max-width: 250px; }}  .{c}__state b {{ display: block; color: var(--_fg); font-weight: 600; }}  .{c} .{c}__note .{c}__retry {{ margin: 10px 0 0; padding-inline: 14px; border: 1px solid var(--_row); }}",
        f".{c}__bone {{ display: block; width: 60%; height: 10px; border-radius: 5px; background: color-mix(in srgb, var(--_tone) 11%, transparent); animation: {c}-wait 1.2s ease-in-out infinite alternate; }}  .{c}__cell--num .{c}__bone {{ margin-inline-start: auto; }}  @keyframes {c}-wait {{ to {{ opacity: .4; }} }}",
        f".{c}--s {{ --_k: calc(.8 * var(--density, 1)); --_fk: .93; }}  .{c}--l {{ --_k: calc(1.2 * var(--density, 1)); --_fk: 1.07; }}",
    ]
    lines += [x.replace("{c}", c) for x in L["rules"]]
    lines += [
        f"@media (prefers-reduced-motion: reduce) {{ .{c} :is(.{c}__bone, .{c}__cell--saving) {{ animation: none; }} }}",
        f"@media (forced-colors: active) {{ .{c} {{ --_on: Highlight; border: 1px solid CanvasText; }} .{c} .{c}__cell[aria-selected=\"true\"] {{ background: Highlight; color: HighlightText; forced-color-adjust: none; }} .{c}__cell[aria-invalid=\"true\"] {{ border: 2px dashed CanvasText; }} .{c}__tick--yes {{ background: Highlight; color: HighlightText; forced-color-adjust: none; }} .{c}__grip::after {{ background: Highlight; }} .{c}__cell--edge, .{c}__th--edge {{ border-inline-end: 2px solid CanvasText; }} }}",
        f"@media print {{ .{c}__scroll {{ overflow: visible; }} .{c}__pin, .{c}__foot {{ display: none; }} }}",
    ]
    return _flat.flat("\n".join(lines))


# ------------------------------------------------------------------ the content model and its renderer
# a column: key, label, type, width, and what the script needs to know about it
COLS = [dict(k="item", t="Item", w=113), dict(k="stock", t="In stock", type="number", w=88, min=0, whole=True), dict(k="price", t="Price", type="number", w=72, pre="£", min=0),
        dict(k="from", t="Supplier", type="pick", w=114, options=["Harbour & Co", "Lumen", "Paperwork"]), dict(k="again", t="Reorder", type="check", w=88)]
BASE = dict(
    title="Stock", cols=COLS,
    rows=[["Oak desk", 24, 320, "Harbour & Co", True], ["Desk lamp", 118, 45, "Lumen", False], ["Office chair", 36, 210, "Harbour & Co", True], ["Monitor arm", 52, 89, "Lumen", True], ["Notebook", 640, 4, "Paperwork", False]],
    pinned=1, sep=",", status="5 items", add="Add item", undo="Undo", yes="Yes", no="No", freeze="Freeze up to {}", total="Total",
    empty_title="No items yet", empty_text="Add one, or paste rows from a spreadsheet.", error_title="Couldn’t load the stock", error_text="Nothing you typed is lost.", retry="Try again", loading="Loading stock",
    title_on=True, add_on=True, status_on=True,
)


def esc(s):
    return _h.escape(str(s))


def num(n, col, m):
    s, neg = str(abs(n)), n < 0
    out = ""
    while len(s) > 3:
        out, s = esc(m["sep"]) + s[-3:] + out, s[:-3]
    return ("−" if neg else "") + esc(col.get("pre", "")) + s + out + esc(col.get("post", ""))


def render(look, m, uid="grid"):
    """HTML for one grid in one state. m is BASE updated with the size, state, content and parts."""
    m = {**BASE, **m}
    c = f"datagrid-{look['id']}"
    cols, rows, pinned = m["cols"], m["rows"], m["pinned"]
    if m.get("wide_cols"):
        cols = [{**x, "w": x["w"] + m["wide_cols"].get(x["k"], 0)} for x in cols]
    mods = f" {c}--{m['size']}" if m.get("size") and m["size"] != "m" else ""
    attrs = [f'class="{c}{mods}"', 'data-ug="datagrid"', f'data-pinned="{pinned}"']
    if m["sep"] != ",":
        attrs.append(f'data-sep="{esc(m["sep"])}"')
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    if m.get("loading_on"):
        attrs.append('data-busy="true"')
    busy = ' aria-busy="true"' if m.get("loading_on") else ""
    hide = "" if m["title_on"] else ' style="position: absolute; clip-path: inset(50%)"'
    out = [f'<div {" ".join(attrs)}>', f'  <p class="{c}__title" id="{uid}-title"{hide}>{esc(m["title"])}</p>',
           f'  <div class="{c}__scroll" role="region" aria-labelledby="{uid}-title" tabindex="0"{busy}>',
           f'    <table class="{c}__table" aria-labelledby="{uid}-title" style="width: {sum(x["w"] for x in cols)}px">',
           "      <colgroup>" + "".join(f'<col style="width: {x["w"]}px">' for x in cols) + "</colgroup>"]

    def pin(i, part):
        """The classes and the offset of a frozen cell."""
        if i >= pinned:
            return "", ""
        at = sum(x["w"] for x in cols[:i])
        return f" {c}__{part}--pin" + (f" {c}__{part}--edge" if i == pinned - 1 else ""), f' style="--_at: {at}px"' if at else ""

    head = ""
    for i, x in enumerate(cols):
        kind = x.get("type", "text")
        cls, at = pin(i, "th")
        cls = (f" {c}__th--num" if kind == "number" else "") + cls + (f" {c}__th--on" if m.get("head_at") == i else "")
        a = f' data-key="{esc(x["k"])}"' + (f' data-type="{kind}"' if kind != "text" else "")
        if x.get("options"):
            a += f' data-options="{esc("|".join(x["options"]))}"'
        if x.get("min") is not None:
            a += f' data-min="{x["min"]}"'
        if x.get("max") is not None:
            a += f' data-max="{x["max"]}"'
        for flag in ("whole", "required", "readonly"):
            if x.get(flag):
                a += f" data-{flag}"
        for sign in ("pre", "post"):
            if x.get(sign):
                a += f' data-{sign}="{esc(x[sign])}"'
        if m.get("sort") and m["sort"][0] == x["k"]:
            a += f' aria-sort="{esc(m["sort"][1])}"'
        head += (f'\n        <th class="{c}__th{cls}" scope="col"{a}{at}><span class="{c}__label">{esc(x["t"])}</span>'
                 f'<button class="{c}__pin" type="button" tabindex="-1" aria-pressed="{"true" if i == pinned - 1 else "false"}" aria-label="{esc(m["freeze"].replace("{}", x["t"]))}">{icon("pin", 14)}</button>'
                 f'<span class="{c}__grip{f" {c}__grip--on" if m.get("grip") == i else ""}" aria-hidden="true"></span></th>')
    out.append(f"      <thead><tr>{head}\n      </tr></thead>")
    body = []
    if m.get("empty_on") or m.get("error_on"):
        kind = "error" if m.get("error_on") else "empty"
        role, more = (' role="alert"', f'<br><button class="{c}__retry" type="button">{esc(m["retry"])}</button>') if kind == "error" else ("", "")
        body.append(f'        <tr><td class="{c}__state" colspan="{len(cols)}"{role}><div class="{c}__note"><b>{esc(m[kind + "_title"])}</b>{esc(m[kind + "_text"])}{more}</div></td></tr>')
        rows = []
    at, rng = m.get("at"), m.get("range")
    for r, row in enumerate(rows):
        cells = ""
        for i, x in enumerate(cols):
            kind, v = x.get("type", "text"), row[i]
            cls, st = pin(i, "cell")
            cls = (f" {c}__cell--{'num' if kind == 'number' else kind}" if kind != "text" else "") + cls
            a, here = "", at is not None and at[0] == r and at[1] == i
            if m.get("loading_on"):
                inner = f'<span class="{c}__bone"></span>'
            elif v is None:
                inner = ""
            elif kind == "number":
                a += f' data-v="{esc(v)}"'
                inner = num(v, x, m) if not isinstance(v, str) else esc(v)
            elif kind == "check":
                a += f' data-v="{"true" if v else "false"}"'
                inner = f'<span class="{c}__tick{f" {c}__tick--yes" if v else ""}" role="img" aria-label="{esc(m["yes"] if v else m["no"])}">{icon("tick", 14) if v else ""}</span>'
            else:
                inner = esc(v)
            if x.get("readonly"):
                a += " data-readonly"
            if here:
                cls += f" {c}__cell--on {c}__cell--show"
                if m.get("mark"):
                    cls += f" {c}__cell--{m['mark']}"
                if m.get("edit") is not None:
                    cls += f" {c}__cell--edit"
                    inner = f'<input class="{c}__input" value="{esc(m["edit"])}" aria-label="{esc(x["t"])}, {esc(row[0])}">'
                if m.get("bad"):
                    a += ' aria-invalid="true"'
            if rng and rng[0] <= r <= rng[2] and rng[1] <= i <= rng[3]:
                a += ' aria-selected="true"'
            tag, scope = ("th", ' scope="row"') if i == 0 and not m.get("loading_on") else ("td", "")
            cells += f'<{tag} class="{c}__cell{cls}"{scope}{a}{st}>{inner}</{tag}>'
        body.append(f'        <tr class="{c}__row">{cells}</tr>')
    out += ["      <tbody>"] + body + ["      </tbody>"]
    if m.get("total_on") and rows and not m.get("loading_on"):
        cells = ""
        for i, x in enumerate(cols):
            cls, st = pin(i, "cell")
            if i == 0:
                cells += f'<th class="{c}__sum{cls}" scope="row"{st}>{esc(m["total"])}</th>'
            elif x.get("type") == "number" and x["k"] in m.get("sum_of", ["stock"]):
                cells += f'<td class="{c}__sum {c}__sum--num" data-sum>{num(sum(row[i] for row in rows if isinstance(row[i], int)), x, m)}</td>'
            else:
                cells += f'<td class="{c}__sum"></td>'
        out.append(f"      <tfoot><tr>{cells}</tr></tfoot>")
    out += ["    </table>", "  </div>"]
    if (m["add_on"] or m["status_on"]) and not m.get("error_on"):
        out.append(f'  <div class="{c}__foot">')
        if m["add_on"] and not m.get("loading_on"):
            out.append(f'    <button class="{c}__add" type="button">{icon("plus", 14)}{esc(m["add"])}</button>')
        if m["status_on"]:
            bad = f" {c}__status--bad" if m.get("bad") else ""
            text = m["loading"] if m.get("loading_on") else "" if m.get("empty_on") else m.get("said") or m["status"]
            out.append(f'    <p class="{c}__status{bad}" role="status">{esc(text)}</p>')
            out.append(f'    <button class="{c}__undo" type="button"{"" if m.get("undo_on") else " hidden"}>{esc(m["undo"])}</button>')
        out.append("  </div>")
    out.append("</div>")
    return "\n".join(out)


def named(html):
    """The region and its table are named by the title, every column has a header and every pin button has a name."""
    return (_re.search(r'__scroll" role="region" aria-labelledby="', html) is not None and _re.search(r'__title" id="[^"]+"[^>]*>[^<]+', html) is not None
            and '__pin" type="button" tabindex="-1" aria-pressed="false" aria-label=""' not in html)


REQUIRED_CSS = ("__title", "__scroll:focus-visible", "__th", "__label", "aria-sort", "__pin", "__grip", "__cell--pin", "__cell--edge", "__cell--on", 'aria-selected="true"', 'aria-invalid="true"',
                "__cell--saving", "__cell--saved", "__cell--edit", "__input", "__sum", "__status", "__undo", "__state", "__bone", ":hover", "--s ", "--l ", "prefers-reduced-motion", "forced-colors", "@media print")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Pointed at", m={}, force="hover"),
    dict(id="focus", name="Cell in focus", m=dict(at=[1, 2])),
    dict(id="editing", name="Typing", m=dict(at=[1, 2], edit="48")),
    dict(id="range", name="Range", m=dict(at=[3, 2], range=[1, 1, 3, 2], said="6 cells · Sum 550")),
    dict(id="saving", name="Saving", m=dict(at=[1, 2], mark="saving", rows=[BASE["rows"][0], ["Desk lamp", 118, 48, "Lumen", False]] + BASE["rows"][2:], said="Saving…")),
    dict(id="saved", name="Saved", m=dict(at=[1, 2], mark="saved", rows=[BASE["rows"][0], ["Desk lamp", 118, 48, "Lumen", False]] + BASE["rows"][2:], said="Price of Desk lamp saved", undo_on=True)),
    dict(id="invalid", name="Not valid", m=dict(at=[1, 1], bad=True, rows=[BASE["rows"][0], ["Desk lamp", -4, 45, "Lumen", False]] + BASE["rows"][2:], said="In stock can’t be below 0", undo_on=True)),
    dict(id="sorted", name="Sorted", m=dict(sort=["stock", "descending"], rows=[BASE["rows"][i] for i in (4, 1, 3, 2, 0)])),
    dict(id="loading", name="Loading", m=dict(loading_on=True)),
    dict(id="empty", name="Nothing yet", m=dict(empty_on=True)),
    dict(id="error", name="Didn’t load", m=dict(error_on=True)),
]
PARITY_STATES = ("default", "invalid")


def _names(*names):
    return [{**x, "t": n} for x, n in zip(COLS, names)]


_DE = dict(title="Lagerbestand", sep=".", status="5 Artikel", add="Artikel hinzufügen", undo="Rückgängig", yes="Ja", no="Nein", freeze="Bis {} fixieren", total="Summe",
           cols=[{**x, "w": x["w"] + e} for x, e in zip(_names("Bezeichnung", "Auf Lager", "Einzelpreis", "Lieferant", "Nachbestellen"), (40, 12, 38, 12, 44))],
           rows=[["Eichenschreibtisch", 24, 320, "Harbour & Co", True], ["Schreibtischlampe", 118, 45, "Lumen", False], ["Bürostuhl", 36, 210, "Harbour & Co", True], ["Monitorhalterung", 52, 89, "Lumen", True], ["Notizbuch", 1640, 4, "Paperwork", False]],
           empty_title="Noch keine Artikel", empty_text="Fügen Sie einen hinzu oder Zeilen aus einer Tabelle ein.", error_title="Lagerbestand konnte nicht geladen werden", error_text="Ihre Eingaben sind nicht verloren.", retry="Erneut versuchen", loading="Lagerbestand wird geladen")
_AR = dict(dir="rtl", title="المخزون", status="5 أصناف", add="إضافة صنف", undo="تراجع", yes="نعم", no="لا", freeze="تثبيت حتى {}", total="المجموع",
           cols=_names("الصنف", "المتوفر", "السعر", "المورد", "إعادة الطلب"),
           rows=[["مكتب بلوط", 24, 320, "Harbour & Co", True], ["مصباح مكتب", 118, 45, "Lumen", False], ["كرسي مكتب", 36, 210, "Harbour & Co", True], ["ذراع شاشة", 52, 89, "Lumen", True], ["دفتر", 640, 4, "Paperwork", False]],
           empty_title="لا توجد أصناف بعد", empty_text="أضف صنفًا أو الصق صفوفًا من جدول.", error_title="تعذر تحميل المخزون", error_text="لم يُفقد أي شيء كتبته.", retry="إعادة المحاولة", loading="جارٍ تحميل المخزون")
CONTENT = [
    dict(id="long", name="Long values", m=dict(title="Stock in the Harbour Street warehouse, counted on the first Monday of the month", status="5 items, last counted by Aiko Tanaka-Reyes",
         rows=[["Height-adjustable oak desk, 160 × 80 cm, black frame", 24, 320, "Harbour & Co", True], ["Clamp-on desk lamp with a dimmer", 118, 45, "Lumen", False], ["Office chair with headrest and lumbar support", 36, 210, "Harbour & Co", True], ["Dual monitor arm", 52, 89, "Lumen", True], ["Notebook, dotted, A5", 640, 4, "Paperwork", False]])),
    dict(id="translated", name="Translated (+30%)", m=_DE),
    dict(id="rtl", name="Right to left", m=_AR),
]

CONTROLS = [
    dict(id="size", name="Density", default="m", options=[
        dict(id="s", name="S", m=dict(size="s")),
        dict(id="m", name="M", m={}),
        dict(id="l", name="L", m=dict(size="l"))]),
    dict(id="pinned", name="Frozen", default="1", options=[
        dict(id="0", name="None", m=dict(pinned=0)),
        dict(id="1", name="First column", m={}),
        dict(id="2", name="First two", m=dict(pinned=2))]),
]

PARTS = [
    dict(id="title", name="Title", m=dict(title_on=True), off=dict(title_on=False), on=True),
    dict(id="total", name="Total row", m=dict(total_on=True)),
    dict(id="add", name="Add a row", m=dict(add_on=True), off=dict(add_on=False), on=True),
    dict(id="status", name="Status", m=dict(status_on=True), off=dict(status_on=False), on=True),
]

# Page settings read by tools/complete.py and tools/build.py
JS = dict(file="datagrid.js", parts=["*"], required=True,
          note="Without the script it is a table to read, with its columns frozen and its header in place. Typing, ranges, copy and paste, Undo, sorting and column widths need",
          facts="moves between cells with the arrow keys, edits in place, checks what was typed, copies and pastes ranges to and from a spreadsheet, undoes, sorts, and changes the width of a column")
LOCKED = ("Header and cells", "a grid is its columns and what is in them")
WIDTH_LABEL = "Container width"
ANATOMY_DEMO = dict(at=[1, 2])
ANATOMY_BOX = ""
ANATOMY_SIDES = {"__title": "top", "__th": "top", "__pin": "top", "__cell": "right", "__status": "bottom", "__add": "bottom"}
ANATOMY_PICK = {"__th": 3, "__pin": 0, "__cell": 14}
FORCE_FIRST = ("__row", "__row", "")


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-datagrid.js composes the same way; tools/check.py compares the two."""
    m = {}
    for x in (content or {}, controls or {}, state or {}):
        m.update(x)
    for p in PARTS:
        if p["id"] in parts:
            m.update(p.get("m", {}))
        elif "off" in p:
            m.update(p["off"])
    return m


def render_data():
    """What render-datagrid.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS], looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
_S = {x["id"]: x["m"] for x in STATES}
_RO = [{**x, "readonly": True} if x["k"] == "price" else x for x in COLS]
EDGES = [
    dict(id="type-or-edit", title="Replace it or correct it", why="Typing over 118 to fix one digit throws the rest away; opening an editor for every new number is slow.",
         rule="Typing replaces the value. Enter, F2 or a double click opens it to correct.",
         ms=[dict(_S["editing"])], wide=True),
    dict(id="escape", title="Changed their mind", why="Half a number is typed when the phone rings. Leaving the cell would save it.",
         rule="Esc puts the old value back and keeps the cell in focus.",
         ms=[dict(_S["focus"])], wide=True),
    dict(id="invalid", title="A value that can’t be right", why="Throwing “-4” away loses what was typed; a dialog stops a person filling in forty cells.",
         rule="Keep it, mark the cell, say why under the grid. The rest can go on; nothing marked is saved.",
         ms=[dict(_S["invalid"])], wide=True),
    dict(id="saving", title="Each cell saves on its own", why="With one Save for the whole grid, one lost connection loses an hour.",
         rule="Save as people leave a cell, and show it on that cell only. The rest stays usable.",
         ms=[dict(_S["saving"])], wide=True),
    dict(id="failed", title="The save failed", why="The number on screen is not the one in the system, and nothing says so.",
         rule="Keep the new value, mark it and say it isn’t saved. Pressing Enter on it tries again.",
         ms=[dict(at=[1, 2], bad=True, rows=_S["saving"]["rows"], said="Not saved: no connection", undo_on=True)], wide=True),
    dict(id="undo", title="The wrong cell", why="In a grid it takes one key to overwrite a price, and nobody remembers the old one.",
         rule="Undo is under the grid after every change. Ctrl+Z goes back step by step, a pasted block in one.",
         ms=[dict(_S["saved"])], wide=True),
    dict(id="range", title="Several cells at once", why="People select a column to see its sum, or to copy it.",
         rule="Drag, or hold Shift with the arrows. The count and the sum stand under the grid.",
         ms=[dict(_S["range"])], wide=True),
    dict(id="paste", title="Pasting from a spreadsheet", why="Forty prices arrive as one block of text and land in one cell.",
         rule="Paste spreads over rows and columns from the active cell. Read-only cells are skipped, bad values marked.",
         ms=[dict(at=[0, 1], range=[0, 1, 3, 2], said="8 cells pasted", undo_on=True)], wide=True),
    dict(id="freeze", title="Which row is this?", why="Scrolled to the last column, a row of figures has lost its name.",
         rule="Freeze the first column by default. The pin in a header freezes up to that column.",
         ms=[dict(width="narrow")]),
    dict(id="width", title="A column that’s too narrow", why="“Height-adjustable oak…” could be three different desks.",
         rule="Drag the edge of its header, or double-click it to fit. Shift with ← → does it from the keyboard.",
         ms=[dict(CONTENT[0]["m"], grip=0), dict(CONTENT[0]["m"], wide_cols=dict(item=210), grip=0)], wide=True),
    dict(id="read-only", title="Cells that can’t be changed", why="Someone types into a locked price, nothing happens, and they think the page is broken.",
         rule="Draw them quieter, let focus reach them, and say so when a key is pressed.",
         ms=[dict(cols=_RO, at=[1, 2], said="Price can’t be changed here")], wide=True),
    dict(id="blank", title="A blank is not a zero", why="“0 in stock” and “not counted yet” lead to different orders.",
         rule="Leave it blank. Sums skip it.",
         ms=[dict(total_on=True, rows=[BASE["rows"][0], ["Desk lamp", None, 45, "Lumen", False], ["Office chair", 0, 210, "Harbour & Co", True]] + BASE["rows"][3:], pinned=1)], wide=True),
    dict(id="keyboard", title="Getting in and out", why="If Tab goes through every cell, five rows are twenty-five presses.",
         rule="The grid is one Tab stop. Arrows move inside, Tab leaves. While typing, Tab saves and goes to the next cell.",
         ms=[dict(at=[2, 3])], wide=True),
    dict(id="many-rows", title="Thousands of rows", why="Ten thousand rows of live cells make every key press slow.",
         rule="Not built in. Draw the rows near the screen, or page them; keep aria-rowcount at the full number.",
         ms=[dict(status="Rows 1 to 5 of 12,480")], wide=True),
    dict(id="touch", title="Touch", why="A finger has no double click and hides the cell it presses.",
         rule="Tap to pick a cell, tap it again to type. Pins are always visible.",
         ms=[dict(size="l", at=[1, 1])], wide=True),
    dict(id="empty", title="Nothing yet", why="A header over nothing looks as if loading failed.",
         rule="Say what goes here and offer both ways in: add one, or paste.",
         ms=[dict(empty_on=True)], wide=True),
    dict(id="loading", title="Loading", why="A grid that appears late moves the page under people’s hands.",
         rule="Show the header and pale rows at once, at the final height.",
         ms=[dict(loading_on=True)], wide=True),
    dict(id="translation", title="Other languages", why="1.640 in German is one thousand six hundred and forty.",
         rule="Set data-sep. The grid reads and writes numbers the way the page does.",
         ms=[dict(_DE)], wide=True),
    dict(id="rtl", title="Right to left", why="In Arabic and Hebrew the first column is on the right.",
         rule="Set dir. The frozen column, the arrows and the column edges all change sides.",
         ms=[dict(_AR)], wide=True),
    dict(id="forced-colors", title="High contrast", why="Forced colours remove every tint, so a selected range would vanish.",
         rule="Selected cells take the system’s highlight, marked ones a dashed border.",
         ms=[dict(_S["range"])], wide=True),
]

SPEC = dict(
    use=["Changing many values in one sitting: prices, stock, budgets, rotas.",
         "Work people would otherwise export to a spreadsheet and bring back.",
         "People who live on the keyboard."],
    avoid=[("Reading and comparing", "a table"),
           ("Changing one value now and then", "inline edit"),
           ("Records with long texts or many kinds of field", "a form"),
           ("Picking rows to act on", "a table with a bulk action bar")],
    anatomy=[("Title", "__title", "Required", "Names the grid. It can be hidden from view, not left out."),
             ("Header", "__th", "Required", "The column’s name. A click sorts; its edge changes the width."),
             ("Pin", "__pin", "Optional", "Freezes the columns up to this one."),
             ("Cell", "__cell", "Required", "Text, a number, a choice or a tick. The one in focus has a ring."),
             ("Status", "__status", "Required", "The count, the sum of a range, or what is wrong. Read out as it changes."),
             ("Add", "__add", "Optional", "A new row at the end, ready to type in.")],
    keys=[("Tab", "Into the grid, to the last cell used, and out again."),
          ("← → ↑ ↓", "Move one cell. With Ctrl or ⌘, to the edge. With Shift, select."),
          ("Home / End", "Start or end of the row; with Ctrl or ⌘, of the grid."),
          ("Enter / F2", "Open the cell. Enter again saves and goes down."),
          ("Esc", "Put the old value back."),
          ("Delete", "Clear the selected cells."),
          ("Ctrl+C / Ctrl+V", "Copy and paste, to and from a spreadsheet."),
          ("Ctrl+Z / Ctrl+Shift+Z", "Undo and redo."),
          ("On a header", "Enter sorts, Shift with ← → changes the width, P freezes.")],
    sr=[("Moving to a cell", "“Price, £45, Desk lamp, column 3, row 3.”"),
        ("A read-only cell", "Adds “read only”."),
        ("A bad value", "“In stock can’t be below 0”, and the cell is announced as invalid."),
        ("A range", "“6 cells · Sum 550.”")],
    responsive=[("Width", "As wide as its columns. In less space it scrolls sideways under the frozen column."),
                ("Phone", "Freeze one column at most, and no wider than half the screen."),
                ("Touch", "Tap picks, a second tap types."),
                ("Height", "Rows are 32, 40 or 48px. Give the scroller a max-height and the header stays on top."),
                ("Print", "The whole table prints; pins and buttons don’t.")],
    dos=[(dict(cols=[{**x, "t": n} for x, n in zip(COLS, ("Name", "Qty.", "Unit pr.", "Supp.", "R/O"))]), "Don’t shorten headers to save space.",
          {}, "Do write them out; the column can be widened."),
         (dict(at=[1, 1], bad=True, rows=_S["invalid"]["rows"], said="Invalid value"), "Don’t only say that it’s wrong.",
          dict(_S["invalid"]), "Do say what would be right."),
         (dict(_S["saving"], mark="", said="5 items"), "Don’t keep quiet when a save fails.",
          dict(at=[1, 2], bad=True, rows=_S["saving"]["rows"], said="Not saved: no connection", undo_on=True), "Do mark the cell and say why.")],
)
