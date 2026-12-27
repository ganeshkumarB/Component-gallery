"""Tables, covered end to end: one anatomy, seven looks, three densities, a sticky header, stacked rows on narrow
containers, every state and the edge cases real data hits. Rendered by render() here and, in the browser, by
src/assets/js/render-table.js (a line-for-line port; tools/check.py compares the two).

Anatomy:  <div class="table-{look}[ --s|--l][ --sticky][ --stack]" role="region" aria-labelledby|aria-label tabindex="0" [dir]>
            [<div __bar><p __count>2 selected</p><button __btn>…</button></div>]
            <table __table>
              [<caption __caption id>]
              <thead><tr><th __th scope="col" [aria-sort]>[<input __check aria-label>] | [<button __sort>Label<svg></button>] | Label</th></tr></thead>
              <tbody><tr __row><td __td [data-label]>…</td>…[<td __td--act><button __act aria-label></td>]</tr></tbody>
              [<tfoot __foot><tr><th __total scope="row" colspan>Total</th><td __td--num>…</td></tr></tfoot>]
            </table>
          </div>
Real table markup, so screen readers announce row and column headers. The wrapper is the scroll container and a
named, focusable region, so keyboard users can scroll a wide table. Sorting itself is the product's job: the
header button and aria-sort show where it happens. No JavaScript.
"""
import html as _h
import re as _re

SVG = '<svg{cls} aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {"dots": '<circle cx="5" cy="12" r="1.5"/><circle cx="12" cy="12" r="1.5"/><circle cx="19" cy="12" r="1.5"/>',
         "updown": '<path d="m8 9 4-4 4 4M8 15l4 4 4-4"/>',
         "down": '<path d="M12 5v14M6 13l6 6 6-6"/>',
         "alert": '<circle cx="12" cy="12" r="9"/><path d="M12 8v5M12 16h.01"/>'}


def icon(name, size=16, cls=""):
    return SVG.format(cls=f' class="{cls}"' if cls else "", s=size, p=ICONS[name])


# ------------------------------------------------------------------ looks (the skin over the anatomy)
LOOKS = [
    dict(id="hairline", name="Hairline", family="Classic", rules=[],
         note="The reference table: one hairline per row, small muted headers, numbers aligned to the end. The default for product lists."),
    dict(id="grid", name="Grid", family="Classic", rules=[
        ".{c} { border: 1px solid var(--line, #e5e7eb); }",
        ".{c}__th { background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); }",
        ".{c}__caption { padding: 12px var(--_px); border-bottom: 1px solid var(--line, #e5e7eb); }",
        ".{c} :is(.{c}__th, .{c}__td, .{c}__total):not(:last-child) { border-inline-end: 1px solid var(--line, #e5e7eb); }",
        ".{c}__table > :last-child > tr:last-child > * { border-bottom: 0; }"],
     note="Every cell ruled, for figures compared across both axes: pricing, permissions, matrices. Too heavy for long lists."),
    dict(id="zebra", name="Zebra", family="Striped", rules=[
        ".{c}__td { border-bottom: 0; }",
        ".{c}__th { border-bottom: 1.5px solid var(--fg, #111318); color: var(--fg, #111318); }",
        ".{c}__row:nth-child(even) .{c}__td { background: var(--bg-2, #f4f5f7); }",
        ".{c}__row:hover .{c}__td { background: color-mix(in srgb, var(--fg, #111318) 8%, var(--bg, #fff)); }"],
     note="Stripes instead of rules help the eye track across wide rows. Selection and hover still win over the stripe."),
    dict(id="boxed", name="Boxed", family="Contained", rules=[
        ".{c} { --_head: var(--bg-2, #f4f5f7); border: 1px solid var(--line, #e5e7eb); border-radius: 14px; box-shadow: 0 1px 2px rgba(16, 24, 40, .04); }",
        ".{c}__th { background: var(--_head); }",
        ".{c}__caption { padding: 16px var(--_px); }",
        ".{c}__bar { margin: 8px; }",
        ".{c}__table > :last-child > tr:last-child > * { border-bottom: 0; }"],
     note="A bordered box with a tinted header row: the usual SaaS table, at home on a page with other content around it."),
    dict(id="editorial", name="Editorial", family="Minimal", rules=[
        ".{c}__caption { font-family: ui-serif, Georgia, serif; font-size: 18px; letter-spacing: -.01em; }",
        ".{c}__th { border-bottom: 2px solid var(--fg, #111318); color: var(--fg, #111318); font-size: 11px; font-weight: 600; letter-spacing: .06em; text-transform: uppercase; }",
        ".{c}__td { border-bottom-style: dotted; }",
        ".{c}__foot :is(.{c}__total, .{c}__td) { border-top: 2px solid var(--fg, #111318); }"],
     note="A serif caption, a heavy rule under uppercase headers and dotted rows: reports, statements and printed exports."),
    dict(id="dark", name="Dark", family="Contained", rules=[
        ".{c} { --_fg: #e6e8ee; --_muted: #9aa1ad; --_line: rgba(255, 255, 255, .09); --_head: #1b1e26; background: #14161c; color: var(--_fg); border-radius: 14px; box-shadow: 0 0 0 1px rgba(255, 255, 255, .07); }",
        ".{c} :is(.{c}__th, .{c}__td, .{c}__total) { border-color: var(--_line); }",
        ".{c} :is(.{c}__caption, .{c}__total, .{c}__sort:hover, .{c}__act:hover, .{c}__state-title) { color: var(--_fg); }",
        ".{c} :is(.{c}__th, .{c}__act, .{c}__state-text) { color: var(--_muted); }",
        ".{c}__th { background: var(--_head); }",
        ".{c}__caption { padding: 12px var(--_px); }",
        ".{c}__check { accent-color: #8fb0ff; }",
        ".{c}__status { --_st: #c4cad4; --_sb: rgba(255, 255, 255, .08); }",
        ".{c}__status--paid { --_st: #6ce9a6; --_sb: rgba(108, 233, 166, .12); }",
        ".{c}__status--due { --_st: #fec84b; --_sb: rgba(254, 200, 75, .12); }",
        ".{c}__status--overdue { --_st: #fda29b; --_sb: rgba(253, 162, 155, .12); }",
        ".{c}__row:hover .{c}__td { background: rgba(255, 255, 255, .05); }",
        ".{c}__row:has(.{c}__check:checked) .{c}__td { background: rgba(143, 176, 255, .14); }",
        ".{c} :is(.{c}__sort, .{c}__act):hover { background: rgba(255, 255, 255, .08); }",
        ".{c}__bar { margin: 8px; background: rgba(143, 176, 255, .14); }",
        ".{c}__btn { border-color: rgba(255, 255, 255, .16); background: transparent; color: var(--_fg); }",
        ".{c}__btn:hover { background: rgba(255, 255, 255, .08); }",
        ".{c}__btn--primary { border-color: #8fb0ff; background: #8fb0ff; color: #0b1020; }",
        ".{c}__btn--primary:hover { background: #a9c1ff; }",
        ".{c}__skel { background-color: rgba(255, 255, 255, .08); background-image: linear-gradient(90deg, transparent, rgba(255, 255, 255, .08), transparent); }",
        ".{c}__table > :last-child > tr:last-child > * { border-bottom: 0; }"],
     note="Its own dark panel and palette, so it reads the same on light and dark pages: monitoring, analytics, consoles."),
    dict(id="brutalist", name="Brutalist", family="Playful", rules=[
        '.{c} { --_head: var(--fg, #111318); border: 2px solid var(--fg, #111318); background: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); color: var(--fg, #111318); box-shadow: 5px 5px 0 var(--fg, #111318); font-family: ui-monospace, "SF Mono", Menlo, monospace; }',
        ".{c}__th { background: #111111; color: #fffdf5; border-bottom: 0; }",
        ".{c}__th .{c}__sort:hover { background: rgba(255, 255, 255, .14); color: #fffdf5; }",
        ".{c}__td { border-bottom: 2px solid var(--fg, #111318); }",
        ".{c} :is(.{c}__caption, .{c}__total, .{c}__act, .{c}__state-title) { color: var(--fg, #111318); }",
        ".{c}__state-text { color: color-mix(in srgb, var(--fg, #111318) 66%, #757167); }",
        ".{c}__caption { padding: 12px var(--_px); border-bottom: 2px solid var(--fg, #111318); }",
        ".{c}__row:hover .{c}__td { background: color-mix(in srgb, var(--bg, #ffffff) 76%, #ffcd09); }",
        ".{c}__row:has(.{c}__check:checked) .{c}__td { background: #ffd23f; color: #111111; }",
        ".{c}__check { accent-color: var(--fg, #111318); }",
        ".{c}__status { --_st: #111111; --_sb: #ebe5d2; border: 1.5px solid var(--fg, #111318); border-radius: 0; }",
        ".{c}__status--paid { --_sb: #b9f2c8; }",
        ".{c}__status--due { --_sb: #ffe58f; }",
        ".{c}__status--overdue { --_sb: #ffc6ba; }",
        ".{c}__bar { border-radius: 0; border-bottom: 2px solid var(--fg, #111318); background: #ffd23f; color: #111111; }",
        ".{c}__btn { border: 2px solid var(--fg, #111318); border-radius: 0; background: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); color: var(--fg, #111318); }",
        ".{c}__btn--primary { background: var(--fg, #111318); color: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); }",
        ".{c}__table > :last-child > tr:last-child > * { border-bottom: 0; }"],
     note="Its own cream panel, 2px frame and hard shadow, with an inverted header and a yellow selection."),
]
FAMILIES = ["Classic", "Striped", "Contained", "Minimal", "Playful"]


def look_css(L):
    c = f"table-{L['id']}"
    A = f"var(--accent, #2f62e8)"
    lines = [
        f".{c} {{ --_py: 12px; --_px: 16px; --_fs: 14px; position: relative; box-sizing: border-box; width: 100%; overflow-x: auto; color: var(--fg, #111318); font-size: var(--_fs); line-height: 20px; }}",
        f".{c}__table {{ width: 100%; min-width: 480px; border-collapse: separate; border-spacing: 0; }}",
        f".{c}__caption {{ padding: 0 var(--_px) 12px; color: var(--fg, #111318); font-size: 16px; font-weight: 650; letter-spacing: -.01em; text-align: start; }}",
        f".{c}__th {{ padding: 10px var(--_px); border-bottom: 1px solid var(--line, #e5e7eb); color: var(--muted, #666e7b); font-size: 12px; font-weight: 600; line-height: 16px; text-align: start; white-space: nowrap; vertical-align: bottom; }}",
        f".{c}__td {{ padding: var(--_py) var(--_px); border-bottom: 1px solid var(--line, #e5e7eb); vertical-align: middle; overflow-wrap: break-word; transition: background-color .12s; }}",
        f".{c} :is(.{c}__th--num, .{c}__td--num) {{ text-align: end; font-variant-numeric: tabular-nums; white-space: nowrap; }}",
        f".{c} :is(.{c}__th--check, .{c}__td--check, .{c}__th--act, .{c}__td--act) {{ width: 1%; }}",
        f".{c} :is(.{c}__th--check, .{c}__td--check) {{ padding-inline-end: 0; }}",
        f".{c}__td--act {{ padding-block: 0; text-align: end; }}",
        f".{c}__id {{ font-variant-numeric: tabular-nums; font-weight: 500; white-space: nowrap; }}",
        f".{c}__row:hover .{c}__td {{ background: var(--bg-2, #f4f5f7); }}",
        f".{c}__row:has(.{c}__check:checked) .{c}__td {{ background: color-mix(in srgb, {A} 9%, var(--bg, #fff)); }}",
        f".{c}__check {{ width: 16px; height: 16px; margin: 0; accent-color: {A}; vertical-align: middle; cursor: pointer; }}",
        f".{c}__check:disabled {{ opacity: .5; cursor: not-allowed; }}",
        f".{c}__sort {{ display: inline-flex; align-items: center; gap: 4px; margin: -4px -6px; padding: 4px 6px; border: 0; border-radius: 6px; background: none; color: inherit; font: inherit; letter-spacing: inherit; text-transform: inherit; cursor: pointer; }}",
        f".{c}__th--num .{c}__sort {{ flex-direction: row-reverse; }}",
        f".{c}__sort svg {{ flex: none; opacity: .4; }}",
        f".{c}__th[aria-sort] .{c}__sort {{ color: var(--fg, #111318); }}",
        f".{c}__th[aria-sort] .{c}__sort svg {{ opacity: 1; }}",
        f".{c}__sort:hover {{ background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); }}",
        f".{c}__sort:active {{ background: color-mix(in srgb, var(--fg, #111318) 10%, transparent); }}",
        f".{c}__sort:focus-visible {{ outline: 2px solid {A}; outline-offset: 0; }}",
        f".{c}__status {{ --_st: #475467; --_sb: #f2f4f7; display: inline-flex; align-items: center; gap: 6px; padding: 2px 10px 2px 8px; border-radius: 999px; background: var(--_sb); color: var(--_st); font-size: 12.5px; font-weight: 600; line-height: 18px; white-space: nowrap; }}",
        f".{c}__dot {{ flex: none; width: 6px; height: 6px; border-radius: 50%; background: currentColor; }}",
        f".{c}__status--paid {{ --_st: #067647; --_sb: #ecfdf3; }}",
        f".{c}__status--due {{ --_st: #b54708; --_sb: #fffaeb; }}",
        f".{c}__status--overdue {{ --_st: #b42318; --_sb: #fef3f2; }}",
        f".{c}__row:has(.{c}__check:checked) .{c}__status {{ box-shadow: inset 0 0 0 1px color-mix(in srgb, var(--_st) 30%, transparent); }}",
        f".{c}__act {{ display: inline-grid; place-items: center; width: 28px; height: 28px; margin-block: -4px; border: 0; border-radius: 6px; background: none; color: var(--muted, #666e7b); vertical-align: middle; cursor: pointer; }}",
        f".{c}__act:hover {{ background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); }}",
        f".{c}__act:active {{ background: color-mix(in srgb, var(--fg, #111318) 10%, transparent); }}",
        f".{c}__act:focus-visible {{ outline: 2px solid {A}; outline-offset: 0; }}",
        f".{c}__total {{ padding: var(--_py) var(--_px); color: var(--fg, #111318); font-weight: 600; text-align: start; }}",
        f".{c}__foot :is(.{c}__total, .{c}__td) {{ border-top: 1px solid color-mix(in srgb, var(--fg, #111318) 40%, transparent); border-bottom: 0; font-weight: 600; }}",
        f".{c}__bar {{ position: sticky; inset-inline-start: 0; display: flex; flex-wrap: wrap; align-items: center; gap: 8px; margin-bottom: 8px; padding: 6px 8px 6px var(--_px); border-radius: 8px; background: color-mix(in srgb, {A} 9%, var(--bg, #fff)); }}",
        f".{c}__count {{ margin: 0; margin-inline-end: auto; font-size: 13px; font-weight: 600; }}",
        f".{c}__btn {{ box-sizing: border-box; height: 28px; padding: 0 10px; border: 1px solid var(--line, #e5e7eb); border-radius: 6px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; font-size: 13px; font-weight: 500; cursor: pointer; }}",
        f".{c}__btn:hover {{ background: var(--bg-2, #f4f5f7); }}",
        f".{c}__btn:active {{ transform: translateY(1px); }}",
        f".{c}:focus-visible, .{c}__check:focus-visible, .{c}__btn:focus-visible {{ outline: 2px solid {A}; outline-offset: 2px; }}",
        f".{c}__btn--primary {{ border-color: {A}; background: {A}; color: var(--on-accent, #fff); }}",
        f".{c}__btn--primary:hover {{ background: color-mix(in srgb, {A} 88%, #000); }}",
        f".{c}__state {{ padding: 36px 16px; text-align: center; }}",
        f".{c}__state svg {{ display: block; margin: 0 auto 8px; color: var(--danger, #b42318); }}",
        f".{c}__state-title {{ margin: 0 0 4px; color: var(--fg, #111318); font-weight: 600; }}",
        f".{c}__state-text {{ margin: 0 0 12px; color: var(--muted, #666e7b); font-size: 13px; }}",
        f".{c}__skel {{ display: block; width: 70%; height: 10px; margin-block: 5px; border-radius: 4px; background: var(--bg-2, #f4f5f7) linear-gradient(90deg, transparent, color-mix(in srgb, var(--fg, #111318) 6%, transparent), transparent) 0 0 / 50% 100% no-repeat; animation: {c}-shimmer 1.4s ease-in-out infinite; }}",
        f".{c}__td--num .{c}__skel {{ width: 50%; margin-inline-start: auto; }}",
        f".{c}--loading .{c}__row:hover .{c}__td {{ background: none; }}",
        f"@keyframes {c}-shimmer {{ from {{ background-position: -100% 0; }} to {{ background-position: 200% 0; }} }}",
        f".{c}__sr {{ position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }}",
        # densities
        f".{c}--s {{ --_py: 6px; --_px: 10px; --_fs: 13px; }}",
        f".{c}--l {{ --_py: 14px; --_px: 16px; }}",
        f".{c}--l .{c}__act {{ width: 44px; height: 44px; margin-block: -12px; }}",
        f".{c}--l .{c}__check {{ width: 20px; height: 20px; }}",
        f".{c}--l :is(.{c}__btn, .{c}__sort) {{ min-height: 44px; }}",
        # sticky header: the wrapper scrolls both ways, the header row stays
        f".{c}--sticky {{ max-height: 232px; overflow: auto; overscroll-behavior: contain; }}",
        f".{c}--sticky .{c}__th {{ position: sticky; top: 0; z-index: 1; background: var(--_head, var(--bg, #fff)); }}",
        # stacked rows when the container is narrow: each row becomes a block, each cell a label and a value
        f".{c}--stack {{ container-type: inline-size; }}",
        f"@container (max-width: 520px) {{ .{c}--stack .{c}__table {{ min-width: 0; }} .{c}--stack thead {{ position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); }} .{c}--stack .{c}__table, .{c}--stack tbody, .{c}--stack tfoot, .{c}--stack tr {{ display: block; }} .{c}--stack .{c}__row {{ display: flex; flex-wrap: wrap; align-items: center; padding-block: 8px; border-bottom: 1px solid var(--line, #e5e7eb); }} .{c}--stack .{c}__td {{ display: grid; grid-template-columns: 7em minmax(0, 1fr); gap: 12px; padding-block: 3px; border: 0; text-align: start; background: none; }} .{c}--stack .{c}__td::before {{ content: attr(data-label); color: var(--muted, #666e7b); font-size: 12px; }} .{c}--stack .{c}__td {{ flex: 1 0 100%; box-sizing: border-box; }} .{c}--stack :is(.{c}__td--check, .{c}__td--act) {{ display: block; flex: none; width: auto; }} .{c}--stack .{c}__td--check {{ order: -3; padding-inline-end: 0; }} .{c}--stack :is(.{c}__td--check + .{c}__td, .{c}__row > .{c}__td[data-label]:first-child) {{ order: -2; display: block; flex: 1 1 0; min-width: 0; font-weight: 600; }} .{c}--stack :is(.{c}__td--check + .{c}__td, .{c}__row > .{c}__td[data-label]:first-child)::before {{ content: none; }} .{c}--stack .{c}__td--act {{ order: -1; }} .{c}--stack .{c}__foot tr {{ display: flex; justify-content: space-between; }} }}",
    ]
    lines += [x.replace("{c}", c) for x in L["rules"]]
    lines += [
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__td {{ transition: none; }} .{c}__skel {{ animation: none; }} .{c}__btn:active {{ transform: none; }} }}",
        f"@media (forced-colors: active) {{ .{c} :is(.{c}__th, .{c}__td) {{ border-color: CanvasText; }} .{c}:focus-visible, .{c} :is(.{c}__sort, .{c}__act, .{c}__btn, .{c}__check):focus-visible {{ outline-color: Highlight; }} .{c}__bar {{ border: 1px solid CanvasText; }} .{c}__status {{ border: 1px solid CanvasText; }} .{c}__dot {{ forced-color-adjust: none; }} }}",
    ]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
BASE = dict(caption="Invoices", cols=["Invoice", "Customer", "Status", "Due", "Amount"],
            rows=[["INV-2041", "Northwind Traders", "paid", "12 Mar 2026", "$1,240.00"],
                  ["INV-2042", "Acme Logistics", "due", "28 Mar 2026", "$312.50"],
                  ["INV-2043", "Bluebird Studio", "overdue", "02 Mar 2026", "$4,980.00"],
                  ["INV-2044", "Halcyon Health", "paid", "18 Mar 2026", "$860.00"]],
            status=dict(paid="Paid", due="Due", overdue="Overdue"), total_label="Total", total="$7,392.50",
            select_all="Select all invoices", select_row="Select {id}", actions_label="Actions for {id}", actions_col="Actions",
            selected_text="{n} selected", bulk=["Export", "Archive"],
            loading_text="Loading invoices…", empty_title="No invoices yet", empty_text="Invoices you send will appear here.",
            empty_action="New invoice", error_title="Couldn't load invoices", error_text="Check your connection and try again.", retry="Try again")
SORTABLE = (1, 3, 4)   # Customer, Due and Amount can sort
SORTED = 4             # sorted by amount, highest first
NUM = 4                # the amount column is numeric


def fill(tpl, **kw):
    for k, v in kw.items():
        tpl = tpl.replace("{" + k + "}", v)
    return tpl


def render(look, m, uid="invoices"):
    """HTML for one look in one state. m is BASE updated with the density, header, stacking, state, content and parts."""
    m = {**BASE, **m}
    c = f"table-{look['id']}"
    busy, empty, err = bool(m.get("loading")), bool(m.get("empty")), bool(m.get("error"))
    rows = [] if (empty or err) else m["rows"]
    sel = set(m.get("selected", [])) if m.get("select") and not busy else set()
    mods = ""
    if m.get("size") and m["size"] != "m":
        mods += f" {c}--{m['size']}"
    if m.get("sticky"):
        mods += f" {c}--sticky"
    if m.get("stack"):
        mods += f" {c}--stack"
    if busy:
        mods += f" {c}--loading"
    attrs = [f'class="{c}{mods}"', 'role="region"']
    attrs.append(f'aria-labelledby="{uid}-caption"' if m.get("caption_on") else f'aria-label="{_h.escape(m["caption"])}"')
    attrs.append('tabindex="0"')
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    out = [f'<div {" ".join(attrs)}>']
    if busy:
        out.append(f'  <p class="{c}__sr" role="status">{_h.escape(m["loading_text"])}</p>')
    if sel:
        btns = "".join(f'<button class="{c}__btn" type="button">{_h.escape(b)}</button>' for b in m["bulk"])
        out.append(f'  <div class="{c}__bar"><p class="{c}__count" aria-live="polite">{_h.escape(fill(m["selected_text"], n=str(len(sel))))}</p>{btns}</div>')
    out.append(f'  <table class="{c}__table"' + (' aria-busy="true"' if busy else "") + '>')
    if m.get("caption_on"):
        out.append(f'    <caption class="{c}__caption" id="{uid}-caption">{_h.escape(m["caption"])}</caption>')
    head = []
    if m.get("select"):
        dis = " disabled" if (busy or not rows) else ""
        head.append(f'<th class="{c}__th {c}__th--check" scope="col"><input class="{c}__check" type="checkbox" aria-label="{_h.escape(m["select_all"])}"{dis}></th>')
    for i, col in enumerate(m["cols"]):
        num = f" {c}__th--num" if i == NUM else ""
        if m.get("sort") and i in SORTABLE:
            on = i == SORTED
            sort = ' aria-sort="descending"' if on else ""
            head.append(f'<th class="{c}__th{num}" scope="col"{sort}><button class="{c}__sort" type="button">{_h.escape(col)}{icon("down" if on else "updown", 14)}</button></th>')
        else:
            head.append(f'<th class="{c}__th{num}" scope="col">{_h.escape(col)}</th>')
    if m.get("actions"):
        head.append(f'<th class="{c}__th {c}__th--act" scope="col"><span class="{c}__sr">{_h.escape(m["actions_col"])}</span></th>')
    out.append(f'    <thead><tr>{"".join(head)}</tr></thead>')
    span = len(m["cols"]) + (1 if m.get("select") else 0) + (1 if m.get("actions") else 0)
    out.append("    <tbody>")
    if busy:
        for _ in range(4):
            cells = f'<td class="{c}__td {c}__td--check"><span class="{c}__skel" aria-hidden="true"></span></td>' if m.get("select") else ""
            for i in range(len(m["cols"])):
                cells += f'<td class="{c}__td{" " + c + "__td--num" if i == NUM else ""}"><span class="{c}__skel" aria-hidden="true"></span></td>'
            if m.get("actions"):
                cells += f'<td class="{c}__td {c}__td--act"></td>'
            out.append(f'      <tr class="{c}__row">{cells}</tr>')
    elif empty or err:
        if err:
            body = (f'{icon("alert", 20)}<p class="{c}__state-title">{_h.escape(m["error_title"])}</p><p class="{c}__state-text">{_h.escape(m["error_text"])}</p>'
                    f'<button class="{c}__btn" type="button">{_h.escape(m["retry"])}</button>')
        else:
            body = (f'<p class="{c}__state-title">{_h.escape(m["empty_title"])}</p><p class="{c}__state-text">{_h.escape(m["empty_text"])}</p>'
                    f'<button class="{c}__btn {c}__btn--primary" type="button">{_h.escape(m["empty_action"])}</button>')
        out.append(f'      <tr><td class="{c}__state" colspan="{span}">{body}</td></tr>')
    else:
        stack = bool(m.get("stack"))
        for r, row in enumerate(rows):
            cells = ""
            if m.get("select"):
                cells += (f'<td class="{c}__td {c}__td--check"><input class="{c}__check" type="checkbox" aria-label="{_h.escape(fill(m["select_row"], id=row[0]))}"'
                          f'{" checked" if r in sel else ""}></td>')
            for i, val in enumerate(row):
                lab = f' data-label="{_h.escape(m["cols"][i])}"' if stack else ""
                if i == 0:
                    inner = f'<span class="{c}__id">{_h.escape(val)}</span>'
                elif i == 2:
                    inner = f'<span class="{c}__status {c}__status--{val}"><span class="{c}__dot" aria-hidden="true"></span>{_h.escape(m["status"][val])}</span>'
                else:
                    inner = _h.escape(val)
                cells += f'<td class="{c}__td{" " + c + "__td--num" if i == NUM else ""}"{lab}>{inner}</td>'
            if m.get("actions"):
                cells += (f'<td class="{c}__td {c}__td--act"><button class="{c}__act" type="button" aria-label="{_h.escape(fill(m["actions_label"], id=row[0]))}">'
                          f'{icon("dots", 16)}</button></td>')
            out.append(f'      <tr class="{c}__row">{cells}</tr>')
    out.append("    </tbody>")
    if m.get("total_on") and rows and not busy:
        lead = span - (len(m["cols"]) - NUM) - (1 if m.get("actions") else 0)
        tail = f'<td class="{c}__td {c}__td--act"></td>' if m.get("actions") else ""
        out.append(f'    <tfoot class="{c}__foot"><tr><th class="{c}__total" scope="row" colspan="{lead}">{_h.escape(m["total_label"])}</th>'
                   f'<td class="{c}__td {c}__td--num">{_h.escape(m["total"])}</td>{tail}</tr></tfoot>')
    out.append("  </table>")
    out.append("</div>")
    return "\n".join(out)


def named(html):
    """The region is named, every checkbox and button has a name."""
    region = _re.search(r'<div [^>]*role="region"[^>]*>', html)
    if not region or not ('aria-label="' in region.group(0) or 'aria-labelledby="' in region.group(0)):
        return False
    if "aria-labelledby=" in region.group(0) and "<caption" not in html:
        return False
    checks = _re.findall(r'<input [^>]*type="checkbox"[^>]*>', html)
    buttons = _re.findall(r"<button [^>]*>.*?</button>", html)
    return (all('aria-label="' in x for x in checks)
            and all('aria-label="' in b.split(">")[0] or _re.sub(r"<[^>]+>", "", b).strip() for b in buttons))


REQUIRED_CSS = ("__row:hover", ":checked", "__sort", "aria-sort", "__act", "__total", "__bar", "__state", "__skel", "--num",
                "focus-visible", ":active", "--s ", "--l ", "--sticky", "--stack", "@container", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Row hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m=dict(select=True), force="focus"),
    dict(id="selected", name="Selected", m=dict(select=True, selected=[0, 2])),
    dict(id="loading", name="Loading", m=dict(loading=True)),
    dict(id="empty", name="Empty", m=dict(empty=True)),
    dict(id="error", name="Error", m=dict(error=True)),
]
PARITY_STATES = ("default", "selected", "loading", "empty")

CONTENT = [
    dict(id="long", name="Long text", m=dict(caption="Invoices for the platform, growth and enterprise accounts this quarter",
         rows=[["INV-2041", "Northwind Traders International Holdings (EMEA)", "paid", "12 Mar 2026", "$1,240.00"],
               ["INV-2042", "Acme Logistics and Freight Forwarding Services", "due", "28 Mar 2026", "$312.50"],
               ["INV-2043", "Bluebird Studio", "overdue", "02 Mar 2026", "$1,284,980.00"],
               ["INV-2044", "Halcyon Health Partners, Southern Region", "paid", "18 Mar 2026", "$860.00"]],
         total="$1,287,392.50")),
    dict(id="translated", name="Translated (+30%)", m=dict(caption="Rechnungen", cols=["Rechnung", "Kunde", "Status", "Fälligkeit", "Betrag"],
         rows=[["INV-2041", "Northwind Traders", "paid", "12.03.2026", "1.240,00 €"], ["INV-2042", "Acme Logistik", "due", "28.03.2026", "312,50 €"],
               ["INV-2043", "Bluebird Studio", "overdue", "02.03.2026", "4.980,00 €"], ["INV-2044", "Halcyon Gesundheit", "paid", "18.03.2026", "860,00 €"]],
         status=dict(paid="Bezahlt", due="Offen", overdue="Überfällig"), total_label="Gesamtbetrag", total="7.392,50 €",
         select_all="Alle Rechnungen auswählen", select_row="{id} auswählen", actions_label="Aktionen für {id}", actions_col="Aktionen",
         selected_text="{n} ausgewählt", bulk=["Exportieren", "Archivieren"], loading_text="Rechnungen werden geladen…",
         empty_title="Noch keine Rechnungen", empty_text="Rechnungen, die Sie senden, erscheinen hier.", empty_action="Neue Rechnung",
         error_title="Rechnungen konnten nicht geladen werden", error_text="Prüfen Sie Ihre Verbindung und versuchen Sie es erneut.", retry="Erneut versuchen")),
    dict(id="rtl", name="Right to left", m=dict(dir="rtl", caption="الفواتير", cols=["الفاتورة", "العميل", "الحالة", "الاستحقاق", "المبلغ"],
         rows=[["INV-2041", "نورثويند للتجارة", "paid", "12 مارس 2026", "1,240.00 $"], ["INV-2042", "أكمي للخدمات اللوجستية", "due", "28 مارس 2026", "312.50 $"],
               ["INV-2043", "استوديو بلوبيرد", "overdue", "2 مارس 2026", "4,980.00 $"], ["INV-2044", "هالسيون للرعاية الصحية", "paid", "18 مارس 2026", "860.00 $"]],
         status=dict(paid="مدفوعة", due="مستحقة", overdue="متأخرة"), total_label="الإجمالي", total="7,392.50 $",
         select_all="تحديد كل الفواتير", select_row="تحديد {id}", actions_label="إجراءات لـ {id}", actions_col="الإجراءات",
         selected_text="تم تحديد {n}", bulk=["تصدير", "أرشفة"], loading_text="جارٍ تحميل الفواتير…",
         empty_title="لا توجد فواتير بعد", empty_text="ستظهر هنا الفواتير التي ترسلها.", empty_action="فاتورة جديدة",
         error_title="تعذر تحميل الفواتير", error_text="تحقق من اتصالك وحاول مرة أخرى.", retry="حاول مرة أخرى")),
]

CONTROLS = [
    dict(id="size", name="Density", default="m", options=[
        dict(id="s", name="S", m=dict(size="s")),
        dict(id="m", name="M", m={}),
        dict(id="l", name="L", m=dict(size="l"))]),
    dict(id="header", name="Header", default="static", options=[
        dict(id="static", name="Static", m={}),
        dict(id="sticky", name="Sticky", m=dict(sticky=True))]),
    dict(id="narrow", name="When narrow", default="scroll", options=[
        dict(id="scroll", name="Scroll", m={}),
        dict(id="stack", name="Stack", m=dict(stack=True))]),
]

PARTS = [
    dict(id="caption", name="Caption", m=dict(caption_on=True)),
    dict(id="select", name="Select rows", m=dict(select=True)),
    dict(id="sort", name="Sortable headers", m=dict(sort=True)),
    dict(id="actions", name="Row actions", m=dict(actions=True)),
    dict(id="total", name="Total row", m=dict(total_on=True)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Headers", "th with scope")
WIDTH_LABEL = "Container width"
ANATOMY_DEMO = dict(caption_on=True, select=True, sort=True, actions=True, total_on=True, selected=[1])
ANATOMY_BOX = ""
ANATOMY_SIDES = {"__bar": "top", "__caption": "top", "__th": "top", "__sort": "top", "__check": "left", "__status": "bottom", "__act": "right", "__total": "bottom"}
ANATOMY_PICK = {"__th": 1, "__check": 1, "__sort": 2}
FORCE_FIRST = ("__row", "__check", ":nth-child(2)")


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-table.js composes the same way; tools/check.py compares the two."""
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
    """What render-table.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG, sortable=list(SORTABLE), sorted=SORTED, num=NUM,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
EDGES = [
    dict(id="long-text", title="Long names and big numbers", why="Customer names run to sixty characters and totals to seven figures; columns sized for the mock-up break.",
         rule="Let text columns wrap and keep numbers, dates and ids on one line, so the long names take the room.",
         ms=[dict(CONTENT[0]["m"], caption_on=True, total_on=True)], wide=True),
    dict(id="translation", title="30% longer when translated", why="German headers and bulk actions run 30–40% longer, and headers that wrap push the table taller.",
         rule="Keep headers on one line and let the wrapper scroll; let the bulk bar wrap its buttons.",
         ms=[dict(CONTENT[1]["m"], select=True, selected=[0], sort=True)], wide=True),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the column order, the number alignment and the row actions all move.",
         rule="Align with start and end, never left and right, so numbers sit at the end in both directions.",
         ms=[dict(CONTENT[2]["m"], caption_on=True, actions=True, total_on=True)], wide=True),
    dict(id="numbers", title="Numbers line up", why="Proportional digits make 1,111 look narrower than 8,888, and the eye can't compare a column.",
         rule="Align numbers to the end with tabular figures, and put the currency in the same place on every row.",
         ms=[dict(total_on=True)]),
    dict(id="headers", title="Real headers", why="A grid of divs reads as a flat list of words: screen readers can't say which column a value belongs to.",
         rule="Use table, th with scope=\"col\" and a caption or a named region; a total row's label is a th with scope=\"row\".",
         ms=[dict(caption_on=True, total_on=True)]),
    dict(id="wide", title="Too wide for the screen", why="A table squeezed to fit wraps every cell into a column of single words.",
         rule="Give the table a minimum width and let its wrapper scroll. Make the wrapper a named region with tabindex=\"0\" so keyboards can scroll it.",
         ms=[dict(select=True, actions=True, width="narrow")]),
    dict(id="stack", title="Stacked rows on phones", why="Some tables are read one record at a time on a phone, and scrolling sideways hides the record.",
         rule="Below about 520px of container, show each row as a block of label and value pairs; keep the real table underneath.",
         ms=[dict(stack=True, select=True, actions=True, width="narrow")]),
    dict(id="sticky", title="Long tables", why="Fifty rows down, nobody remembers which column is “Due” and which is “Amount”.",
         rule="Make the header sticky inside a scrolling wrapper, with an opaque background so rows don't show through.",
         ms=[dict(sticky=True, caption_on=True)]),
    dict(id="sorting", title="Sorting", why="A sort arrow drawn on every column says nothing about which one is sorted, and a click target on the th alone can't be focused.",
         rule="Put a button inside each sortable th, set aria-sort on the sorted one only, and show its direction.",
         ms=[dict(sort=True)]),
    dict(id="selection", title="Selecting rows", why="A selected row shown only by colour is missed, and bulk actions placed far away are never found.",
         rule="Label each checkbox with the row (“Select INV-2041”), tint the whole row, and show the count and bulk actions right above the table.",
         ms=[dict(select=True, selected=[0, 2])]),
    dict(id="row-actions", title="Row actions", why="Actions that appear only on hover can't be reached by keyboard or touch, and five icon buttons per row crowd the data.",
         rule="One always-visible ⋯ button per row, named after the row, that opens a menu.",
         ms=[dict(actions=True)]),
    dict(id="empty", title="No rows yet", why="An empty table with headers and nothing else looks broken and gives no next step.",
         rule="Keep the headers, span one cell across the table, say why it's empty and offer the one action that fills it.",
         ms=[dict(empty=True, select=True)]),
    dict(id="loading", title="Loading", why="Rows that pop in shift everything below the table and announce nothing.",
         rule="Show skeleton rows at the final row height, set aria-busy on the table, keep the status line outside it and announce loading once.",
         ms=[dict(loading=True, select=True)]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove the selection tint and the status colours.",
         rule="Keep every cell rule in CanvasText and the focus ring in Highlight. Status words carry the meaning, not the dot.",
         ms=[dict(select=True, selected=[1])]),
    dict(id="reduced-motion", title="Reduced motion", why="Shimmering skeletons across forty rows are a lot of motion.",
         rule="Under prefers-reduced-motion skeletons hold still and rows change colour without a transition.",
         ms=[dict(loading=True)]),
]

SPEC = dict(
    use=["Records people compare across the same fields: invoices, users, orders, deployments.",
         "Lists people sort, select in bulk, or scan for one value.",
         "Figures that need to line up: money, counts, dates."],
    avoid=[("A few items with rich content each", "cards"),
           ("One record's details", "a description list"),
           ("Layout", "CSS grid: tables are for data"),
           ("Editing many cells inline", "a data grid with role=\"grid\" and its own keyboard model")],
    anatomy=[("Bulk bar", "__bar", "Optional", "Appears when rows are selected: the count, then actions for them."),
             ("Caption", "__caption", "Optional", "Names the table. Without it, the region carries an aria-label."),
             ("Header", "__th", "Required", "A th with scope=\"col\"; numeric ones align to the end."),
             ("Sort button", "__sort", "Optional", "A button inside a sortable header; aria-sort sits on the sorted th."),
             ("Row checkbox", "__check", "Optional", "Labelled with the row it selects."),
             ("Status", "__status", "Optional", "A coloured dot and a word; the word carries the meaning."),
             ("Row actions", "__act", "Optional", "One ⋯ button per row, named after the row."),
             ("Total row", "__total", "Optional", "A tfoot row; its label is a th with scope=\"row\".")],
    keys=[("Tab", "Moves to the table region (to scroll it), then to each sort button, checkbox and row action in order."),
          ("← → ↑ ↓", "Scroll the region when it has focus."),
          ("Space", "Toggles a row checkbox."),
          ("Enter", "Sorts by a column, or opens a row's actions.")],
    sr=[("Entering", "“Invoices, region. Table, 5 columns, 5 rows.”"),
        ("A cell", "“Amount, $1,240.00”: the column header is read with it."),
        ("Sorted header", "“Amount, button, sorted descending.”"),
        ("Row checkbox", "“Select INV-2041, checkbox, not checked.”"),
        ("Loading", "“Loading invoices…”, once.")],
    responsive=[("Wide tables", "The wrapper scrolls sideways; the bulk bar stays in view."),
                ("Phones", "Switch to stacked rows below about 520px of container, or keep scrolling for comparison tables."),
                ("Touch", "Density L gives 44px row actions and 20px checkboxes."),
                ("Zoom 200%", "Text cells wrap; numbers, ids and dates stay on one line."),
                ("High contrast", "Cell rules stay in CanvasText; status words carry the meaning.")],
    dos=[(dict(size="s", select=True, actions=True), "Don't use the small density where people tap.",
          dict(size="l", select=True, actions=True), "Do use L on touch screens: 44px targets."),
         (dict(sort=True, actions=True, select=True, size="s", total_on=True, caption_on=True), "Don't switch on every part.",
          dict(select=True), "Do add only what the task needs."),
         (dict(empty=True, empty_title="No data", empty_text="", empty_action="OK"), "Don't show “No data”.",
          dict(empty=True), "Do say why it's empty and how to fill it."),
         (dict(rows=[["INV-2041", "Northwind Traders", "paid", "12 Mar 2026", "$1,240.00"], ["INV-2042", "Acme Logistics", "due", "28 Mar 2026", "$312.5"]]),
          "Don't print numbers with different precision.", dict(total_on=True), "Do format every number the same way.")],
)
