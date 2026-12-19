"""Creative set, data group: tables, lists, trees, kanban boards, calendars, timelines, steppers and stat tiles.

Same family as styles/_creative.py (Water drop, Jelly, Burst), plus motifs that suit data better: rows that arrive,
branches that draw, liquid that fills to a level, digits that roll. Everything is plain HTML and CSS, driven by native
state (a checked box or radio, an open <details>); with prefers-reduced-motion each one changes at once and keeps its
end state. Loaded by styles/_creative.py, which merges CREATIVE into its own dict."""

EASE = "cubic-bezier(.2, .8, .2, 1)"
SPRING = "cubic-bezier(.34, 1.8, .64, 1)"
FOCUS = "outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px;"

TICK = ('<svg class="{b}__tick" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" '
        'stroke-linejoin="round" aria-hidden="true"><path class="{b}__path" d="M5 12.5l4.5 4.5L19 7.5" pathLength="1"/></svg>')


def _svg(paths, size=16, cls=""):
    c = f' class="{cls}"' if cls else ""
    return (f'<svg{c} aria-hidden="true" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{paths}</svg>')


CHEV = '<path d="m9 6 6 6-6 6"/>'
FOLDER = '<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>'
FILE = '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5"/>'


def _sparks(r, ry=None, c1="var(--accent, #2f62e8)", c2="#f59e0b"):
    """Eight sparks on an ellipse of radius r (and ry), alternating two colours; at r=0 they sit on the centre."""
    ry = r if ry is None else ry
    pts = [(0, -1), (.71, -.71), (1, 0), (.71, .71), (0, 1), (-.71, .71), (-1, 0), (-.71, -.71)]
    return ", ".join(f"{round(x * r)}px {round(y * ry)}px 0 {'0' if r else '-1px'} {c1 if i % 2 == 0 else c2}" for i, (x, y) in enumerate(pts))


CUR_STEP = ' aria-current="step"'


def _hide(base):
    return f".{base}__input {{ position: absolute; opacity: 0; width: 1px; height: 1px; margin: 0; pointer-events: none; }}"


def _sr(base):
    return f".{base}__sr {{ position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }}"


def _stagger(sel, n, step, start=0.0, prop="animation-delay", unit=None):
    """nth-child delays for the 2nd..nth match of sel ('{i}' marks where :nth-child goes). An index custom property
    (--_i, multiplied by a time in calc()) is unitless; anything else is in seconds. FG-14: --_i was written as "2s",
    which made calc(var(--_i) * 45ms) invalid and dropped the whole transition."""
    u = ("" if prop == "--_i" else "s") if unit is None else unit
    return "\n".join(f"{sel.format(i=f':nth-child({i})')} {{ {prop}: {round(start + (i - 1) * step, 3)}{u}; }}" for i in range(2, n + 1))


def _box(b, r=5):
    """A plain 18px checkbox box: .{b}__input + .{b}__box with a drawn tick."""
    return f'''{_hide(b)}
.{b}__box {{ position: relative; flex: none; display: grid; place-items: center; box-sizing: border-box; width: 18px; height: 18px; border: 2px solid var(--muted, #666e7b); border-radius: {r}px; background: var(--bg, #fff); color: var(--on-accent, #fff); transition: background-color .15s, border-color .15s; }}
.{b}__tick {{ position: relative; width: 12px; height: 12px; }}
.{b}__path {{ stroke-dasharray: 1; stroke-dashoffset: 1; }}
.{b}__input:checked + .{b}__box {{ border-color: var(--accent, #2f62e8); background: var(--accent, #2f62e8); }}
.{b}__input:checked + .{b}__box .{b}__path {{ stroke-dashoffset: 0; transition: stroke-dashoffset .2s .1s ease-out; }}
.{b}__input:focus-visible + .{b}__box {{ {FOCUS} }}
.{b}__input:disabled + .{b}__box {{ opacity: .45; }}'''


def _drop_box(b):
    """The checkbox from the Water drop checkbox: the accent spreads from where the drop lands, then a ripple and the tick."""
    return f'''{_hide(b)}
.{b}__box {{ position: relative; flex: none; display: grid; place-items: center; box-sizing: border-box; width: 18px; height: 18px; border: 2px solid var(--muted, #666e7b); border-radius: 5px; background: var(--bg, #fff); color: var(--on-accent, #fff); transition: border-color .15s; }}
.{b}__box::before {{ content: ""; position: absolute; inset: -2px; border-radius: inherit; background: var(--accent, #2f62e8); clip-path: circle(0 at 50% 62%); transition: clip-path .16s ease-in; }}
.{b}__box::after {{ content: ""; position: absolute; inset: -2px; border: 2px solid var(--accent, #2f62e8); border-radius: inherit; opacity: 0; pointer-events: none; }}
.{b}__drop {{ position: absolute; left: 50%; top: 50%; width: 7px; height: 7px; margin: -3.5px 0 0 -3.5px; border-radius: 50% 0 50% 50%; background: var(--accent, #2f62e8); transform: rotate(-45deg); opacity: 0; pointer-events: none; }}
.{b}__tick {{ position: relative; width: 12px; height: 12px; }}
.{b}__path {{ stroke-dasharray: 1; stroke-dashoffset: 1; transition: stroke-dashoffset .1s; }}
.{b}__input:checked + .{b}__box {{ border-color: var(--accent, #2f62e8); }}
.{b}__input:checked + .{b}__box::before {{ clip-path: circle(75% at 50% 62%); transition: clip-path .3s .26s {EASE}; }}
.{b}__input:checked + .{b}__box::after {{ animation: {b}-ripple .5s .26s ease-out; }}
.{b}__input:checked + .{b}__box .{b}__drop {{ animation: {b}-fall .3s cubic-bezier(.5, 0, .9, .5); }}
.{b}__input:checked + .{b}__box .{b}__path {{ stroke-dashoffset: 0; transition: stroke-dashoffset .2s .44s ease-out; }}
.{b}__input:focus-visible + .{b}__box {{ {FOCUS} }}
.{b}__input:disabled + .{b}__box {{ opacity: .45; }}
@keyframes {b}-fall {{ 0% {{ opacity: 0; translate: 0 -22px; }} 20% {{ opacity: 1; }} 88% {{ opacity: 1; translate: 0 0; scale: 1; }} 100% {{ opacity: 0; translate: 0 2px; scale: 1.7 .45; }} }}
@keyframes {b}-ripple {{ from {{ opacity: .6; scale: 1; }} to {{ opacity: 0; scale: 1.9; }} }}'''


def _drop_box_calm(b):
    return (f".{b}__drop {{ display: none; }} .{b}__box::before, .{b}__path, .{b}__input:checked + .{b}__box::before, "
            f".{b}__input:checked + .{b}__box .{b}__path {{ transition: none; }} .{b}__input:checked + .{b}__box::after {{ animation: none; }}")


def _drop_html(b, label):
    return (f'<label class="{b}__pick"><input class="{b}__input" type="checkbox" aria-label="{label}"><span class="{b}__box">'
            f'<span class="{b}__drop" aria-hidden="true"></span>{TICK.format(b=b)}</span></label>')


# ------------------------------------------------------------------ tables

INVOICES = [  # id, customer, status, due, amount
    ("INV-2041", "Northwind Traders", "paid", "12 Mar 2026", "$1,240.00"),
    ("INV-2042", "Acme Logistics", "due", "28 Mar 2026", "$312.50"),
    ("INV-2043", "Bluebird Studio", "overdue", "02 Mar 2026", "$4,980.00"),
    ("INV-2044", "Halcyon Health", "paid", "18 Mar 2026", "$860.00"),
    ("INV-2045", "Orbit Freight", "overdue", "27 Feb 2026", "$2,115.00"),
]


def _table_base(b):
    return f'''.{b}__scroll {{ overflow-x: auto; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #fff); }}
.{b}__scroll:focus-visible {{ {FOCUS} }}
.{b}__table {{ width: 100%; border-collapse: collapse; color: var(--fg, #111318); font-size: 13px; line-height: 18px; }}
.{b}__th {{ padding: 10px 14px; border-bottom: 1px solid var(--line, #e5e7eb); color: var(--muted, #666e7b); font-size: 12px; font-weight: 600; text-align: left; white-space: nowrap; }}
.{b}__td {{ padding: 10px 14px; border-bottom: 1px solid var(--line, #e5e7eb); white-space: nowrap; }}
.{b}__row:last-child .{b}__td {{ border-bottom: 0; }}
.{b}__th--num, .{b}__td--num {{ text-align: right; font-variant-numeric: tabular-nums; }}
.{b}__id {{ font-weight: 600; white-space: nowrap; font-variant-numeric: tabular-nums; }}'''


def _status_css(b):
    return f'''.{b}__status {{ display: inline-flex; align-items: center; gap: 6px; font-weight: 500; }}
.{b}__status::before {{ content: ""; width: 6px; height: 6px; border-radius: 50%; background: currentColor; }}
.{b}__status--paid {{ color: var(--success, #067647); }}
.{b}__status--due {{ color: var(--warning, #b54708); }}
.{b}__status--overdue {{ color: var(--danger, #b42318); }}'''


def _th(b, cols):
    return "".join(f'<th class="{b}__th{f" {b}__th--num" if num else ""}" scope="col">{t}</th>' for t, num in cols)


def _table_arriving():
    b = "table-arriving-rows"
    chips = [("all", "All", True), ("overdue", "Overdue", False), ("paid", "Paid", False)]
    rows = "".join(
        f'<tr class="{b}__row {b}__row--{st}"><td class="{b}__td"><span class="{b}__id">{i}</span></td><td class="{b}__td">{c}</td>'
        f'<td class="{b}__td"><span class="{b}__status {b}__status--{st}">{st.capitalize()}</span></td><td class="{b}__td">{d}</td>'
        f'<td class="{b}__td {b}__td--num">{a}</td></tr>\n' for i, c, st, d, a in INVOICES)
    html = (f'<div class="{b}">\n  <fieldset class="{b}__filter"><legend class="{b}__legend">Show</legend>'
            + "".join(f'<label class="{b}__chip"><input class="{b}__input" type="radio" name="{b}" value="{v}"{" checked" if on else ""}>{t}</label>' for v, t, on in chips)
            + f'</fieldset>\n  <div class="{b}__scroll" role="region" aria-label="Invoices" tabindex="0">\n  <table class="{b}__table">\n'
            f'    <thead><tr>{_th(b, [("Invoice", 0), ("Customer", 0), ("Status", 0), ("Due", 0), ("Amount", 1)])}</tr></thead>\n    <tbody>\n{rows}    </tbody>\n  </table>\n  </div>\n</div>')
    css = f'''.{b} {{ display: grid; gap: 12px; width: 100%; max-width: 640px; color: var(--fg, #111318); font-size: 13px; }}
.{b}__filter {{ display: flex; flex-wrap: wrap; gap: 6px; margin: 0; padding: 0; border: 0; }}
.{b}__legend {{ float: left; margin-right: 6px; padding: 0; color: var(--muted, #666e7b); line-height: 30px; }}
.{b}__chip {{ position: relative; display: inline-flex; align-items: center; height: 30px; padding: 0 12px; border: 1px solid var(--line, #e5e7eb); border-radius: 999px; font-weight: 500; cursor: pointer; transition: background-color .15s, color .15s; }}
.{b}__chip:hover {{ background: var(--bg-2, #f4f5f7); }}
.{b}__chip:has(:checked) {{ border-color: var(--fg, #111318); background: var(--fg, #111318); color: var(--bg, #fff); }}
.{b}__chip:has(:focus-visible) {{ {FOCUS} }}
{_hide(b)}
{_table_base(b)}
{_status_css(b)}
.{b}:has(.{b}__input[value="overdue"]:checked) .{b}__row:not(.{b}__row--overdue), .{b}:has(.{b}__input[value="paid"]:checked) .{b}__row:not(.{b}__row--paid) {{ display: none; }}
.{b}__row {{ animation: {b}-in .4s {EASE} both; }}
{_stagger(f".{b}__row{{i}}", 5, .05)}
@keyframes {b}-in {{ from {{ opacity: 0; translate: 0 10px; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__row {{ animation: none; }} .{b}__chip {{ transition: none; }} }}'''
    return dict(id="arriving-rows", name="Arriving rows", family="Creative", tags=["motion", "playful", "filter", "arrive"], wide=True, html=html, css=css,
                note="Rows that come into view rise into place one after another, so a filter change reads as new results arriving. Rows that leave go at once; keep it to short result sets, since a stagger over hundreds of rows only delays them.")


def _table_water():
    b = "table-water-select"
    rows = "".join(
        f'<tr class="{b}__row"><td class="{b}__td {b}__td--pick">{_drop_html(b, f"Select {i}")}</td><td class="{b}__td"><span class="{b}__id">{i}</span></td>'
        f'<td class="{b}__td">{c}</td><td class="{b}__td">{d}</td><td class="{b}__td {b}__td--num">{a}</td></tr>\n' for i, c, st, d, a in INVOICES[:4])
    html = (f'<div class="{b}" role="region" aria-label="Invoices" tabindex="0">\n  <table class="{b}__table">\n'
            f'    <thead><tr><th class="{b}__th {b}__th--pick" scope="col"><span class="{b}__sr">Select</span></th>{_th(b, [("Invoice", 0), ("Customer", 0), ("Due", 0), ("Amount", 1)])}</tr></thead>\n'
            f'    <tbody>\n{rows}    </tbody>\n  </table>\n</div>')
    css = f'''.{b} {{ --_tint: color-mix(in srgb, var(--accent, #2f62e8) 11%, transparent); width: 100%; max-width: 640px; overflow-x: auto; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #fff); }}
.{b}:focus-visible {{ {FOCUS} }}
.{b}__table {{ width: 100%; border-collapse: collapse; color: var(--fg, #111318); font-size: 13px; line-height: 18px; }}
.{b}__th {{ padding: 10px 14px; border-bottom: 1px solid var(--line, #e5e7eb); color: var(--muted, #666e7b); font-size: 12px; font-weight: 600; text-align: left; white-space: nowrap; }}
.{b}__td {{ padding: 10px 14px; border-bottom: 1px solid var(--line, #e5e7eb); white-space: nowrap; background: linear-gradient(var(--_tint), var(--_tint)) no-repeat 0 0 / 0 100%; transition: background-size .12s; }}
.{b}__row:last-child .{b}__td {{ border-bottom: 0; }}
.{b}__th--pick, .{b}__td--pick {{ width: 18px; padding-right: 4px; }}
.{b}__th--num, .{b}__td--num {{ text-align: right; font-variant-numeric: tabular-nums; }}
.{b}__id {{ font-weight: 600; white-space: nowrap; font-variant-numeric: tabular-nums; }}
.{b}__pick {{ position: relative; display: flex; cursor: pointer; }}
.{b}__pick:hover .{b}__box {{ border-color: var(--accent, #2f62e8); }}
{_sr(b)}
{_drop_box(b)}
.{b}__row:has(.{b}__input:checked) .{b}__td {{ background-size: 100% 100%; transition: background-size .24s calc(.24s + var(--_i, 0) * 45ms) ease-out; }}
{_stagger(f".{b}__td{{i}}", 5, 1, 1, "--_i")}
@media (prefers-reduced-motion: reduce) {{ {_drop_box_calm(b)} .{b}__td, .{b}__row:has(.{b}__input:checked) .{b}__td {{ transition: none; }} }}'''
    return dict(id="water-select", name="Water drop select", family="Creative", tags=["motion", "playful", "selection", "ripple"], wide=True, html=html, css=css,
                note="Ticking a row drops into its box, then the tint washes across the row cell by cell. Clearing it drains at once. The checkbox stays a real input named with the invoice.")


def _table_paid():
    b = "table-paid-burst"
    data = [(i, c, a, st == "paid") for i, c, st, d, a in INVOICES[:4]]
    rows = "".join(
        f'<tr class="{b}__row"><td class="{b}__td"><span class="{b}__id">{i}</span></td><td class="{b}__td">{c}</td><td class="{b}__td {b}__td--num">{a}</td>'
        f'<td class="{b}__td"><label class="{b}__mark"><input class="{b}__input" type="checkbox" aria-label="Mark paid, {i}"{" checked" if on else ""}>'
        f'{TICK.format(b=b)}<span class="{b}__off" aria-hidden="true">Mark paid</span><span class="{b}__on" aria-hidden="true">Paid</span></label></td></tr>\n'
        for i, c, a, on in data)
    html = (f'<div class="{b}" role="region" aria-label="Invoices" tabindex="0">\n  <table class="{b}__table">\n'
            f'    <thead><tr>{_th(b, [("Invoice", 0), ("Customer", 0), ("Amount", 1), ("Status", 0)])}</tr></thead>\n    <tbody>\n{rows}    </tbody>\n  </table>\n</div>')
    css = f'''.{b} {{ width: 100%; max-width: 640px; overflow-x: auto; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #fff); }}
.{b}:focus-visible {{ {FOCUS} }}
.{b}__table {{ width: 100%; border-collapse: collapse; color: var(--fg, #111318); font-size: 13px; line-height: 18px; }}
.{b}__th {{ padding: 10px 14px; border-bottom: 1px solid var(--line, #e5e7eb); color: var(--muted, #666e7b); font-size: 12px; font-weight: 600; text-align: left; white-space: nowrap; }}
.{b}__td {{ padding: 8px 14px; border-bottom: 1px solid var(--line, #e5e7eb); white-space: nowrap; }}
.{b}__row:last-child .{b}__td {{ border-bottom: 0; }}
.{b}__th--num, .{b}__td--num {{ text-align: right; font-variant-numeric: tabular-nums; }}
.{b}__id {{ font-weight: 600; white-space: nowrap; font-variant-numeric: tabular-nums; }}
{_hide(b)}
.{b}__mark {{ position: relative; display: inline-flex; align-items: center; justify-content: center; gap: 4px; box-sizing: border-box; min-width: 96px; height: 28px; padding: 0 10px; border: 1px solid var(--muted, #666e7b); border-radius: 999px; color: var(--fg, #111318); font-weight: 500; cursor: pointer; transition: background-color .15s, border-color .15s, color .15s; }}
.{b}__mark:hover {{ background: var(--bg-2, #f4f5f7); }}
.{b}__mark:has(:focus-visible) {{ {FOCUS} }}
.{b}__mark:has(:disabled) {{ opacity: .45; cursor: not-allowed; }}
.{b}__mark::after {{ content: ""; position: absolute; left: 17px; top: 50%; width: 4px; height: 4px; margin: -2px 0 0 -2px; border-radius: 50%; opacity: 0; pointer-events: none; }}
.{b}__tick {{ display: none; width: 14px; height: 14px; }}
.{b}__path {{ stroke-dasharray: 1; stroke-dashoffset: 1; }}
.{b}__on {{ display: none; }}
.{b}__mark:has(:checked) {{ border-color: var(--success, #067647); background: color-mix(in srgb, var(--success, #067647) 12%, var(--bg, #fff)); color: var(--success, #067647); animation: {b}-pop .4s {EASE}; }}
.{b}__mark:has(:checked)::after {{ animation: {b}-spark .55s .05s ease-out; }}
.{b}__mark:has(:checked) .{b}__tick {{ display: block; }}
.{b}__mark:has(:checked) .{b}__path {{ stroke-dashoffset: 0; transition: stroke-dashoffset .22s .08s ease-out; }}
.{b}__mark:has(:checked) .{b}__off {{ display: none; }}
.{b}__mark:has(:checked) .{b}__on {{ display: inline; }}
@keyframes {b}-pop {{ 0% {{ scale: .86; }} 55% {{ scale: 1.08; }} 100% {{ scale: 1; }} }}
@keyframes {b}-spark {{ 0% {{ opacity: 1; box-shadow: {_sparks(0, c1="var(--success, #067647)")}; }} 100% {{ opacity: 0; box-shadow: {_sparks(20, c1="var(--success, #067647)")}; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__mark {{ transition: none; }} .{b}__mark:has(:checked), .{b}__mark:has(:checked)::after {{ animation: none; }} .{b}__mark:has(:checked) .{b}__path {{ transition: none; }} }}'''
    return dict(id="paid-burst", name="Paid burst", family="Creative", tags=["motion", "playful", "sparks", "status"], wide=True, html=html, css=css,
                note="Mark paid is a checkbox dressed as a status chip: ticking it turns the chip green, draws the tick and throws a small ring of sparks. Use it where marking an item done is the row's one job; don't put two of these in one row.")


# ------------------------------------------------------------------ lists

def _list_base(b, max_w=480):
    return f'''.{b} {{ box-sizing: border-box; width: 100%; max-width: {max_w}px; margin: 0; padding: 0; list-style: none; overflow: hidden; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #fff); color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}
.{b}__row {{ position: relative; display: flex; align-items: center; gap: 12px; padding: 12px 14px; }}
.{b}__row + .{b}__row {{ border-top: 1px solid var(--line, #e5e7eb); }}
.{b}__main {{ flex: 1; min-width: 0; }}
.{b}__name {{ margin: 0; font-weight: 600; }}
.{b}__text {{ margin: 0; overflow: hidden; color: var(--muted, #666e7b); font-size: 13px; line-height: 18px; text-overflow: ellipsis; white-space: nowrap; }}
.{b}__time {{ flex: none; color: var(--muted, #666e7b); font-size: 12px; font-variant-numeric: tabular-nums; }}'''


def _list_water():
    b = "list-water-select"
    rows = [("Priya Nair", "Travel to Northwind Traders, $1,240.00", "9:42"),
            ("Marcus Lee", "Dock fees for Acme Logistics, $312.50", "8:15"),
            ("Field Ops", "Fleet fuel cards, December, $2,115.00", "Mon")]
    html = (f'<ul class="{b}" role="list" aria-label="Expense approvals">\n' + "".join(
        f'  <li class="{b}__row">{_drop_html(b, f"Select {n}")}<div class="{b}__main"><p class="{b}__name">{n}</p><p class="{b}__text">{t}</p></div>'
        f'<time class="{b}__time">{w}</time></li>\n' for n, t, w in rows) + "</ul>")
    css = f'''{_list_base(b)}
.{b}__row {{ isolation: isolate; }}
.{b}__row::before {{ content: ""; position: absolute; inset: 0; z-index: -1; background: color-mix(in srgb, var(--accent, #2f62e8) 11%, transparent); clip-path: circle(0 at 23px 50%); transition: clip-path .15s ease-in; }}
.{b}__row:has(.{b}__input:checked)::before {{ clip-path: circle(140% at 23px 50%); transition: clip-path .4s .26s {EASE}; }}
.{b}__pick {{ position: relative; display: flex; padding: 4px; margin: -4px; cursor: pointer; }}
.{b}__pick:hover .{b}__box {{ border-color: var(--accent, #2f62e8); }}
{_drop_box(b)}
@media (prefers-reduced-motion: reduce) {{ {_drop_box_calm(b)} .{b}__row::before, .{b}__row:has(.{b}__input:checked)::before {{ transition: none; }} }}'''
    return dict(id="water-select", name="Water drop select", family="Creative", tags=["motion", "playful", "selection", "ripple"], html=html, css=css,
                note="A drop falls into the row's checkbox and the tint spreads out from it across the row. Made for picking a few rows to act on; the checkbox is a real input named with its row.")


def _list_finish():
    b = "list-finish-line"
    rows = [("Send renewal quote to Northwind Traders", "Due today · Sales ops", True),
            ("Confirm dock slots with Acme Logistics", "Due tomorrow · Field Ops", False),
            ("Review fleet insurance for Orbit Freight", "Due Fri 18 Dec · Finance", False)]
    html = (f'<ul class="{b}" role="list" aria-label="My tasks">\n' + "".join(
        f'  <li class="{b}__row"><label class="{b}__task"><input class="{b}__input" type="checkbox"{" checked" if on else ""}><span class="{b}__box">{TICK.format(b=b)}</span>'
        f'<span class="{b}__main"><span class="{b}__title">{t}</span><span class="{b}__text">{s}</span></span></label></li>\n' for t, s, on in rows) + "</ul>")
    css = f'''{_list_base(b)}
.{b}__row {{ padding: 0; }}
.{b}__task {{ display: flex; flex: 1; align-items: flex-start; gap: 12px; padding: 12px 14px; cursor: pointer; }}
.{b}__task:hover {{ background: var(--bg-2, #f4f5f7); }}
.{b}__task:hover .{b}__box {{ border-color: var(--accent, #2f62e8); }}
.{b}__box {{ margin-top: 1px; }}
.{b}__main {{ display: grid; gap: 2px; }}
.{b}__title {{ justify-self: start; font-weight: 500; background: linear-gradient(currentColor, currentColor) no-repeat 0 55% / 0 1.5px; transition: background-size .15s, color .15s; }}
{_box(b)}
.{b}__input:checked + .{b}__box {{ animation: {b}-wobble .55s; }}
.{b}__input:checked ~ .{b}__main .{b}__title {{ color: var(--muted, #666e7b); background-size: 100% 1.5px; transition: background-size .34s .12s ease-out, color .2s .3s; }}
.{b}__task:has(:disabled) {{ cursor: not-allowed; }}
@keyframes {b}-wobble {{ 0% {{ scale: 1; }} 22% {{ scale: 1.28 .74; }} 40% {{ scale: .82 1.18; }} 58% {{ scale: 1.1 .92; }} 76% {{ scale: .96 1.04; }} 100% {{ scale: 1; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__input:checked + .{b}__box {{ animation: none; }} .{b}__title, .{b}__box, .{b}__path, .{b}__input:checked + .{b}__box .{b}__path, .{b}__input:checked ~ .{b}__main .{b}__title {{ transition: none; }} }}'''
    return dict(id="finish-line", name="Finish line", family="Creative", tags=["motion", "playful", "tasks", "squash"], html=html, css=css,
                note="Ticking a task squashes the box like jelly, then a line is drawn through the title and it fades to grey. The line follows the text across wrapped lines, so long titles strike through cleanly.")


def _list_arrivals():
    b = "list-new-arrivals"
    new = [("Halcyon Health", "Signed the renewal for 40 seats", "9:58"), ("Bluebird Studio", "Asked to move the kickoff to Tuesday", "9:51")]
    old = [("Priya Nair", "Northwind Traders: delivery window moved to Thursday", "9:42"), ("Marcus Lee", "Acme Logistics invoice INV-2042 approved", "8:15")]

    def row(n, t, w, unread):
        dot = f'<span class="{b}__dot" aria-hidden="true"></span>' if unread else ""
        sr = f'<span class="{b}__sr">, unread</span>' if unread else ""
        return (f'<li class="{b}__row{f" {b}__row--new" if unread else ""}">{dot}<div class="{b}__main"><p class="{b}__name">{n}{sr}</p><p class="{b}__text">{t}</p></div>'
                f'<time class="{b}__time">{w}</time></li>')
    arrow = _svg('<path d="M12 19V5M6 11l6-6 6 6"/>', 14, f"{b}__icon")
    html = (f'<div class="{b}">\n  <details class="{b}__more"><summary class="{b}__pill">{arrow}2 new messages</summary>\n'
            f'    <ul class="{b}__list" role="list" aria-label="New messages">' + "".join(row(*r, True) for r in new) + '</ul>\n  </details>\n'
            f'  <ul class="{b}__list" role="list" aria-label="Inbox">' + "".join(row(*r, False) for r in old) + "</ul>\n</div>")
    css = f'''.{b} {{ box-sizing: border-box; width: 100%; max-width: 480px; overflow: hidden; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #fff); color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}
.{b}__list {{ margin: 0; padding: 0; list-style: none; }}
.{b}__row {{ position: relative; display: flex; align-items: center; gap: 12px; padding: 12px 14px 12px 30px; border-bottom: 1px solid var(--line, #e5e7eb); }}
.{b} > .{b}__list > .{b}__row:last-child {{ border-bottom: 0; }}
.{b}__main {{ flex: 1; min-width: 0; }}
.{b}__name {{ margin: 0; font-weight: 600; }}
.{b}__text {{ margin: 0; overflow: hidden; color: var(--muted, #666e7b); font-size: 13px; line-height: 18px; text-overflow: ellipsis; white-space: nowrap; }}
.{b}__time {{ flex: none; color: var(--muted, #666e7b); font-size: 12px; font-variant-numeric: tabular-nums; }}
.{b}__dot {{ position: absolute; left: 12px; top: 50%; width: 8px; height: 8px; margin-top: -4px; border-radius: 50%; background: var(--accent, #2f62e8); }}
{_sr(b)}
.{b}__more {{ border-bottom: 1px solid var(--line, #e5e7eb); }}
.{b}__pill {{ display: flex; align-items: center; justify-content: center; gap: 6px; width: fit-content; height: 28px; margin: 8px auto; padding: 0 12px; border-radius: 999px; background: var(--accent, #2f62e8); color: var(--on-accent, #fff); font-size: 13px; font-weight: 600; list-style: none; cursor: pointer; transition: background-color .15s; }}
.{b}__pill::-webkit-details-marker {{ display: none; }}
.{b}__pill:hover {{ background: color-mix(in srgb, var(--accent, #2f62e8) 88%, #000); }}
.{b}__pill:focus-visible {{ {FOCUS} }}
.{b}__icon {{ transition: rotate .3s {EASE}; }}
.{b}__more[open] .{b}__pill {{ background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); }}
.{b}__more[open] .{b}__icon {{ rotate: 180deg; }}
.{b}__more[open] .{b}__row {{ animation: {b}-in .42s {EASE} both; }}
.{b}__more[open] .{b}__row:nth-child(2) {{ animation-delay: .07s; }}
.{b}__more[open] .{b}__row::after {{ content: ""; position: absolute; inset: 0; background: var(--accent, #2f62e8); opacity: 0; pointer-events: none; animation: {b}-wash .7s ease-out; }}
.{b}__more[open] .{b}__dot {{ animation: {b}-pop .4s .28s {SPRING} both; }}
@keyframes {b}-in {{ from {{ opacity: 0; translate: 0 -12px; }} }}
@keyframes {b}-wash {{ from {{ opacity: .12; }} to {{ opacity: 0; }} }}
@keyframes {b}-pop {{ from {{ scale: 0; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__pill, .{b}__icon {{ transition: none; }} .{b}__more[open] .{b}__row, .{b}__more[open] .{b}__row::after, .{b}__more[open] .{b}__dot {{ animation: none; }} }}'''
    return dict(id="new-arrivals", name="New arrivals", family="Creative", tags=["motion", "playful", "arrive", "unread"], html=html, css=css,
                note="New messages wait behind a pill instead of pushing the list down while someone reads it. Opening it drops them in from the top with a brief wash, and their unread dots pop on last.")


# ------------------------------------------------------------------ trees

def _tree_css(b):
    return f'''.{b} {{ box-sizing: border-box; width: 100%; max-width: 320px; margin: 0; padding: 6px; list-style: none; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #fff); color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}
.{b}__group {{ margin: 0; padding: 0 0 0 18px; list-style: none; }}
.{b}__row {{ position: relative; display: flex; align-items: center; gap: 6px; min-height: 32px; padding: 0 8px; border-radius: 8px; color: inherit; text-decoration: none; list-style: none; cursor: pointer; }}
.{b}__row::-webkit-details-marker {{ display: none; }}
.{b}__row:hover {{ background: var(--bg-2, #f4f5f7); }}
.{b}__row:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }}
.{b}__chev {{ flex: none; color: var(--muted, #666e7b); transition: rotate .4s {SPRING}; }}
.{b}__folder[open] > .{b}__row .{b}__chev {{ rotate: 90deg; }}
.{b}__icon {{ flex: none; color: var(--muted, #666e7b); }}
.{b}__space {{ flex: none; width: 14px; }}
.{b}__n {{ margin-left: auto; color: var(--muted, #666e7b); font-size: 12px; }}'''


TREE = [("Finance", True, [("Invoices", True, ["INV-2041.pdf", "INV-2042.pdf", "INV-2043.pdf"]), ("Contracts", False, ["Northwind MSA.pdf", "Acme renewal.pdf"]), "Q4 forecast.xlsx"]),
        ("Operations", False, ["Site visits.csv", "Fleet schedule.xlsx"])]


def _tree_html(b, leaf, label="Project files", pad=""):
    def node(x, d):
        ind = "  " * (d + 1)
        if isinstance(x, str):
            return f"{ind}<li class=\"{b}__node\">{leaf(x)}</li>\n"
        name, open_, kids = x
        return (f'{ind}<li class="{b}__node"><details class="{b}__folder"{" open" if open_ else ""}><summary class="{b}__row">{_svg(CHEV, 14, f"{b}__chev")}'
                f'{_svg(FOLDER, 16, f"{b}__icon")}<span class="{b}__name">{name}</span><span class="{b}__n">{len(kids)}</span></summary>\n'
                f'{ind}  <ul class="{b}__group" role="list">\n' + "".join(node(k, d + 2) for k in kids) + f"{ind}  </ul></details></li>\n")
    return f'<ul class="{b}" role="list" aria-label="{label}">\n' + "".join(node(x, 0) for x in TREE) + "</ul>"


def _slug(name):
    return name.lower().replace(" ", "-").replace(".", "-")


def _tree_unfold():
    b = "tree-unfold"
    html = _tree_html(b, lambda f: f'<a class="{b}__row" href="#files/{_slug(f)}"><span class="{b}__space"></span>{_svg(FILE, 16, f"{b}__icon")}<span class="{b}__name">{f}</span></a>')
    css = f'''{_tree_css(b)}
.{b}__folder[open] > .{b}__row .{b}__icon {{ color: var(--accent, #2f62e8); animation: {b}-squash .45s {EASE}; }}
.{b}__folder[open] > .{b}__group > .{b}__node {{ animation: {b}-in .3s {EASE} both; }}
{_stagger(f".{b}__folder[open] > .{b}__group > .{b}__node{{i}}", 4, .045)}
@keyframes {b}-in {{ from {{ opacity: 0; translate: -8px -4px; }} }}
@keyframes {b}-squash {{ 0% {{ scale: 1; }} 30% {{ scale: 1.22 .8; }} 60% {{ scale: .92 1.08; }} 100% {{ scale: 1; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__chev {{ transition: none; }} .{b}__folder[open] > .{b}__row .{b}__icon, .{b}__folder[open] > .{b}__group > .{b}__node {{ animation: none; }} }}'''
    return dict(id="unfold", name="Unfold", family="Creative", tags=["motion", "playful", "folders", "cascade"], html=html, css=css,
                note="Opening a folder springs its chevron round, gives the folder a soft squash and deals its contents in one after another. Built on nested <details>, so it's a disclosure tree: Tab and Enter, not the arrow keys of role=\"tree\".")


def _tree_water():
    b = "tree-water-select"
    first = [True]

    def leaf(f):
        on = " checked" if f == "INV-2042.pdf" else ""
        return (f'<label class="{b}__row {b}__file"><input class="{b}__input" type="radio" name="{b}"{on}><span class="{b}__space"></span>'
                f'<span class="{b}__drop" aria-hidden="true"></span>{_svg(FILE, 16, f"{b}__icon")}<span class="{b}__name">{f}</span></label>')
    html = _tree_html(b, leaf, "Choose a file to attach")
    css = f'''{_tree_css(b)}
{_hide(b)}
.{b}__file {{ isolation: isolate; }}
.{b}__file::before {{ content: ""; position: absolute; inset: 0; z-index: -1; border-radius: inherit; background: color-mix(in srgb, var(--accent, #2f62e8) 13%, transparent); clip-path: circle(0 at 36px 50%); transition: clip-path .15s ease-in; }}
.{b}__file::after {{ content: ""; position: absolute; left: 26px; top: 50%; width: 20px; height: 20px; margin-top: -10px; border: 2px solid var(--accent, #2f62e8); border-radius: 50%; opacity: 0; pointer-events: none; }}
.{b}__drop {{ position: absolute; left: 32px; top: 50%; width: 8px; height: 8px; margin-top: -4px; border-radius: 50% 0 50% 50%; background: var(--accent, #2f62e8); transform: rotate(-45deg); opacity: 0; pointer-events: none; }}
.{b}__file:has(:checked) {{ font-weight: 600; }}
.{b}__file:has(:checked) .{b}__icon {{ color: var(--accent, #2f62e8); transition: color .2s .26s; }}
.{b}__file:has(:checked)::before {{ clip-path: circle(150% at 36px 50%); transition: clip-path .42s .26s {EASE}; }}
.{b}__file:has(:checked)::after {{ animation: {b}-ripple .5s .26s ease-out; }}
.{b}__file:has(:checked) .{b}__drop {{ animation: {b}-fall .3s cubic-bezier(.5, 0, .9, .5); }}
.{b}__file:has(:focus-visible) {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }}
.{b}__file:has(:disabled) {{ opacity: .45; cursor: not-allowed; }}
@keyframes {b}-fall {{ 0% {{ opacity: 0; translate: 0 -20px; }} 20% {{ opacity: 1; }} 88% {{ opacity: 1; translate: 0 0; scale: 1; }} 100% {{ opacity: 0; translate: 0 2px; scale: 1.7 .45; }} }}
@keyframes {b}-ripple {{ from {{ opacity: .5; scale: .6; }} to {{ opacity: 0; scale: 1.6; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__chev, .{b}__file::before, .{b}__file:has(:checked)::before, .{b}__file:has(:checked) .{b}__icon {{ transition: none; }} .{b}__drop {{ display: none; }} .{b}__file:has(:checked)::after {{ animation: none; }} }}'''
    return dict(id="water-select", name="Water drop select", family="Creative", tags=["motion", "playful", "selection", "ripple"], html=html, css=css,
                note="Choosing a file drops onto its icon and the highlight spreads out from there, with a ripple. Files are native radios sharing one name, so the arrow keys move the choice; folders are <details>.")


def _tree_branch():
    b = "tree-branch-lines"
    html = _tree_html(b, lambda f: f'<a class="{b}__row" href="#files/{_slug(f)}">{_svg(FILE, 16, f"{b}__icon")}<span class="{b}__name">{f}</span></a>')
    css = f'''{_tree_css(b)}
.{b}__group {{ position: relative; margin-left: 14px; padding-left: 16px; }}
.{b}__group::before {{ content: ""; position: absolute; left: 0; top: 0; bottom: 16px; width: 1.5px; background: color-mix(in srgb, var(--muted, #666e7b) 55%, transparent); transform-origin: top; }}
.{b}__group > .{b}__node {{ position: relative; }}
.{b}__group > .{b}__node::before {{ content: ""; position: absolute; left: -16px; top: 15px; width: 12px; height: 1.5px; background: color-mix(in srgb, var(--muted, #666e7b) 55%, transparent); transform-origin: left; }}
.{b}__folder[open] > .{b}__group::before {{ animation: {b}-down .32s {EASE} both; }}
.{b}__folder[open] > .{b}__group > .{b}__node::before {{ animation: {b}-across .18s .2s ease-out both; }}
.{b}__folder[open] > .{b}__group > .{b}__node > * {{ animation: {b}-fade .24s .3s ease-out both; }}
{_stagger(f".{b}__folder[open] > .{b}__group > .{b}__node{{i}}::before", 4, .06, .2)}
{_stagger(f".{b}__folder[open] > .{b}__group > .{b}__node{{i}} > *", 4, .06, .3)}
@keyframes {b}-down {{ from {{ scale: 1 0; }} }}
@keyframes {b}-across {{ from {{ scale: 0 1; }} }}
@keyframes {b}-fade {{ from {{ opacity: 0; translate: -4px 0; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__chev {{ transition: none; }} .{b}__folder[open] > .{b}__group::before, .{b}__folder[open] > .{b}__group > .{b}__node::before, .{b}__folder[open] > .{b}__group > .{b}__node > * {{ animation: none; }} }}'''
    return dict(id="branch-lines", name="Branch lines", family="Creative", tags=["motion", "playful", "guides", "draw"], html=html, css=css,
                note="Opening a folder draws its guide line down, then a short branch out to each child before its name fades in. The guides help most in deep trees, where it's easy to lose which folder a file belongs to.")


# ------------------------------------------------------------------ kanban

def _kb_base(b, cols=2):
    return f'''.{b} {{ display: grid; grid-template-columns: repeat({cols}, minmax(220px, 1fr)); gap: 12px; width: 100%; max-width: {300 * cols}px; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}
@media (max-width: {220 * cols + 12 * cols + 40}px) {{ .{b} {{ grid-template-columns: minmax(0, 1fr); }} }}  /* FG-17: columns stack when they can't sit side by side */
.{b}__col {{ min-width: 0; padding: 10px; border-radius: 12px; background: var(--bg-2, #f4f5f7); }}
.{b}__head {{ display: flex; align-items: baseline; justify-content: space-between; gap: 8px; margin: 2px 4px 10px; font-size: 13px; font-weight: 600; }}
.{b}__tally {{ color: var(--muted, #666e7b); font-weight: 500; font-variant-numeric: tabular-nums; }}
.{b}__list {{ display: grid; gap: 8px; margin: 0; padding: 0; list-style: none; }}
.{b}__card {{ position: relative; box-sizing: border-box; padding: 10px 12px; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg, #fff); box-shadow: var(--shadow-sm, 0 1px 2px rgba(16, 24, 40, 0.06)); }}
.{b}__top {{ display: flex; align-items: center; gap: 8px; min-height: 22px; }}
.{b}__id {{ color: var(--muted, #666e7b); font-size: 12px; font-weight: 500; font-variant-numeric: tabular-nums; }}
.{b}__title {{ margin: 4px 0 0; font-size: 14px; font-weight: 500; }}
.{b}__meta {{ margin: 6px 0 0; color: var(--muted, #666e7b); font-size: 12px; }}'''


CARDS = [("INV-2052", "Set up quarterly billing for Northwind Traders", "Priya Nair · Fri 18 Dec"),
         ("OPS-318", "Confirm dock slots with Acme Logistics", "Marcus Lee · Mon 21 Dec"),
         ("OPS-322", "Renew fleet insurance for Orbit Freight", "Field Ops · 4 Jan"),
         ("INV-2049", "Chase overdue payment from Bluebird Studio", "Priya Nair · Today")]


def _kb_done():
    b = "kb-done-burst"

    def card(i, t, m, on):
        return (f'<li><article class="{b}__card"><div class="{b}__top"><label class="{b}__done"><input class="{b}__input" type="checkbox" aria-label="Mark {i} done"{" checked" if on else ""}>'
                f'<span class="{b}__check">{TICK.format(b=b)}</span></label><span class="{b}__id">{i}</span></div><h4 class="{b}__title">{t}</h4><p class="{b}__meta">{m}</p></article></li>')
    cols = [("In review", [CARDS[0] + (False,), CARDS[3] + (False,)]), ("Done this week", [CARDS[1] + (True,)])]
    html = f'<div class="{b}">\n' + "".join(
        f'  <section class="{b}__col" aria-label="{n}"><h3 class="{b}__head">{n}<span class="{b}__tally">{len(cs)}</span></h3>\n    <ol class="{b}__list">'
        + "".join(card(*c) for c in cs) + "</ol>\n  </section>\n" for n, cs in cols) + "</div>"
    css = f'''{_kb_base(b)}
{_hide(b)}
.{b}__done {{ position: relative; display: grid; place-items: center; margin: -4px; padding: 4px; border-radius: 50%; cursor: pointer; }}
.{b}__check {{ position: relative; display: grid; place-items: center; box-sizing: border-box; width: 20px; height: 20px; border: 2px solid var(--muted, #666e7b); border-radius: 50%; color: var(--bg, #fff); transition: background-color .15s, border-color .15s; }}
.{b}__check::after {{ content: ""; position: absolute; left: 50%; top: 50%; width: 4px; height: 4px; margin: -2px 0 0 -2px; border-radius: 50%; opacity: 0; pointer-events: none; }}
.{b}__tick {{ width: 12px; height: 12px; }}
.{b}__path {{ stroke-dasharray: 1; stroke-dashoffset: 1; }}
.{b}__done:hover .{b}__check {{ border-color: var(--success, #067647); }}
.{b}__input:focus-visible + .{b}__check {{ {FOCUS} }}
.{b}__input:disabled + .{b}__check {{ opacity: .45; }}
.{b}__input:checked + .{b}__check {{ border-color: var(--success, #067647); background: var(--success, #067647); animation: {b}-pop .4s {EASE}; }}
.{b}__input:checked + .{b}__check::after {{ animation: {b}-spark .55s ease-out; }}
.{b}__input:checked + .{b}__check .{b}__path {{ stroke-dashoffset: 0; transition: stroke-dashoffset .2s .1s ease-out; }}
.{b}__card {{ transition: border-color .2s; }}
.{b}__card:has(.{b}__input:checked) {{ border-color: color-mix(in srgb, var(--success, #067647) 45%, var(--line, #e5e7eb)); }}
.{b}__card:has(.{b}__input:checked) .{b}__title {{ color: var(--muted, #666e7b); transition: color .2s .2s; }}
@keyframes {b}-pop {{ 0% {{ scale: .75; }} 55% {{ scale: 1.18; }} 100% {{ scale: 1; }} }}
@keyframes {b}-spark {{ 0% {{ opacity: 1; box-shadow: {_sparks(0, c1="var(--success, #067647)")}; }} 100% {{ opacity: 0; box-shadow: {_sparks(20, c1="var(--success, #067647)")}; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__input:checked + .{b}__check, .{b}__input:checked + .{b}__check::after {{ animation: none; }} .{b}__check, .{b}__card, .{b}__input:checked + .{b}__check .{b}__path, .{b}__card:has(.{b}__input:checked) .{b}__title {{ transition: none; }} }}'''
    return dict(id="done-burst", name="Done burst", family="Creative", tags=["motion", "playful", "sparks", "complete"], wide=True, html=html, css=css,
                note="Ticking a card's round check pops it green with a ring of sparks, and the title greys out. Your board script then moves the card to Done; the check is a real checkbox named with the card.")


def _kb_lift():
    b = "kb-jelly-lift"
    grip = _svg('<path d="M9 6h.01M15 6h.01M9 12h.01M15 12h.01M9 18h.01M15 18h.01"/>', 16)
    cards = CARDS[:3]
    html = (f'<section class="{b}" aria-label="To do">\n  <h3 class="{b}__head">To do<span class="{b}__tally">{len(cards)}</span></h3>\n  <ol class="{b}__list">' + "".join(
        f'<li><article class="{b}__card"><div class="{b}__top"><span class="{b}__id">{i}</span><label class="{b}__grip"><input class="{b}__input" type="checkbox" aria-label="Lift {i}">{grip}</label></div>'
        f'<h4 class="{b}__title">{t}</h4><p class="{b}__meta">{m}</p></article></li>' for i, t, m in cards)
        + f'</ol>\n  <p class="{b}__hint">Space on a handle lifts the card; Space again sets it down.</p>\n</section>')
    css = f'''.{b} {{ box-sizing: border-box; width: 100%; max-width: 300px; padding: 10px; border-radius: 12px; background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}
.{b}__head {{ display: flex; align-items: baseline; justify-content: space-between; margin: 2px 4px 10px; font-size: 13px; font-weight: 600; }}
.{b}__tally {{ color: var(--muted, #666e7b); font-weight: 500; }}
.{b}__list {{ display: grid; gap: 8px; margin: 0; padding: 0; list-style: none; }}
.{b}__card {{ position: relative; padding: 10px 12px; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg, #fff); box-shadow: var(--shadow-sm, 0 1px 2px rgba(16, 24, 40, 0.06)); transition: translate .5s {SPRING}, rotate .5s {SPRING}, box-shadow .2s, border-color .2s; }}
.{b}__top {{ display: flex; align-items: center; justify-content: space-between; gap: 8px; }}
.{b}__id {{ color: var(--muted, #666e7b); font-size: 12px; font-weight: 500; font-variant-numeric: tabular-nums; }}
.{b}__title {{ margin: 4px 0 0; font-size: 14px; font-weight: 500; }}
.{b}__meta {{ margin: 6px 0 0; color: var(--muted, #666e7b); font-size: 12px; }}
.{b}__hint {{ margin: 10px 4px 2px; color: var(--muted, #666e7b); font-size: 12px; line-height: 16px; }}
{_hide(b)}
.{b}__grip {{ position: relative; display: grid; place-items: center; width: 28px; height: 28px; margin: -4px -6px -4px 0; border-radius: 6px; color: var(--muted, #666e7b); cursor: grab; }}
.{b}__grip:hover {{ background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); }}
.{b}__grip:has(:focus-visible) {{ {FOCUS} }}
.{b}__grip:has(:checked) {{ background: var(--accent, #2f62e8); color: var(--on-accent, #fff); cursor: grabbing; }}
.{b}__grip:has(:disabled) {{ opacity: .45; cursor: not-allowed; }}
.{b}__card:has(.{b}__input:checked) {{ z-index: 1; border-color: var(--accent, #2f62e8); translate: 0 -4px; rotate: -1.5deg; box-shadow: var(--shadow-md, 0 4px 12px rgba(16, 24, 40, 0.10)); animation: {b}-pick .5s; transition: translate .25s {EASE}, rotate .25s {EASE}, box-shadow .2s, border-color .2s; }}
@keyframes {b}-pick {{ 0% {{ scale: 1; }} 25% {{ scale: 1.05 .92; }} 50% {{ scale: .98 1.04; }} 75% {{ scale: 1.01 .99; }} 100% {{ scale: 1; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__card, .{b}__card:has(.{b}__input:checked) {{ transition: none; animation: none; rotate: none; }} }}'''
    return dict(id="jelly-lift", name="Jelly lift", family="Creative", tags=["motion", "playful", "spring", "pick-up"], html=html, css=css,
                note="Visual demo, no behaviour: lifting a card squashes it like jelly as it tilts off the column, and setting it down springs it back flat. The handle is a checkbox that toggles the lifted look only; it moves nothing, so it is named Lift, not Pick up. For a board that really moves cards with the keyboard, use the kanban.js looks.")


def _kb_limit():
    b = "kb-liquid-limit"
    cards = CARDS[1:4]
    plus = _svg('<path d="M12 5v14M5 12h14"/>', 14)
    html = (f'<section class="{b}" aria-label="In progress">\n  <div class="{b}__head"><h3 class="{b}__name">In progress</h3>'
            f'<p class="{b}__wip"><span class="{b}__now">3 of 4</span><span class="{b}__next">4 of 4, at limit</span></p></div>\n'
            f'  <span class="{b}__gauge" aria-hidden="true"><span class="{b}__liquid"></span></span>\n  <ol class="{b}__list">' + "".join(
                f'<li class="{b}__card"><span class="{b}__id">{i}</span><p class="{b}__title">{t}</p></li>' for i, t, m in cards)
            + f'</ol>\n  <details class="{b}__add"><summary class="{b}__btn">{plus}Add card</summary>\n'
            f'    <label class="{b}__draft"><span class="{b}__label">Card title</span><input class="{b}__field" type="text" value="Quote a second truck for Northwind"></label>\n  </details>\n</section>')
    css = f'''.{b} {{ box-sizing: border-box; width: 100%; max-width: 300px; padding: 10px; border-radius: 12px; background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}
.{b}__head {{ display: flex; align-items: baseline; justify-content: space-between; gap: 8px; margin: 2px 4px 8px; }}
.{b}__name {{ margin: 0; font-size: 13px; font-weight: 600; }}
.{b}__wip {{ margin: 0; color: var(--muted, #666e7b); font-size: 12px; font-weight: 500; font-variant-numeric: tabular-nums; }}
.{b}__next {{ display: none; color: var(--warning, #b54708); }}
.{b}__gauge {{ display: block; height: 8px; margin: 0 4px 10px; overflow: hidden; border-radius: 999px; background: var(--line, #e5e7eb); }}
.{b}__liquid {{ display: block; height: 100%; border-radius: inherit; background: var(--accent, #2f62e8); transform-origin: left; scale: .75 1; transition: scale .6s cubic-bezier(.3, 1.35, .5, 1), background-color .3s; animation: {b}-fill .6s {EASE} backwards; }}
.{b}__list {{ display: grid; gap: 8px; margin: 0; padding: 0; list-style: none; }}
.{b}__card {{ padding: 10px 12px; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg, #fff); }}
.{b}__id {{ color: var(--muted, #666e7b); font-size: 12px; font-weight: 500; }}
.{b}__title {{ margin: 2px 0 0; font-weight: 500; }}
.{b}__add {{ margin-top: 8px; }}
.{b}__btn {{ display: flex; align-items: center; gap: 6px; height: 32px; padding: 0 8px; border-radius: 8px; color: var(--muted, #666e7b); font-size: 13px; font-weight: 500; list-style: none; cursor: pointer; }}
.{b}__btn::-webkit-details-marker {{ display: none; }}
.{b}__btn:hover {{ background: var(--bg, #fff); color: var(--fg, #111318); }}
.{b}__btn:focus-visible {{ {FOCUS} }}
.{b}__draft {{ display: grid; gap: 4px; margin-top: 6px; padding: 10px 12px; border: 1px dashed var(--accent, #2f62e8); border-radius: 10px; background: var(--bg, #fff); }}
.{b}__label {{ color: var(--muted, #666e7b); font-size: 12px; }}
.{b}__field {{ box-sizing: border-box; width: 100%; height: 32px; padding: 0 8px; border: 1px solid var(--muted, #666e7b); border-radius: 6px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; font-size: 13px; }}
.{b}__field:focus-visible {{ {FOCUS} }}
.{b}:has(.{b}__add[open]) .{b}__now {{ display: none; }}
.{b}:has(.{b}__add[open]) .{b}__next {{ display: inline; }}
.{b}:has(.{b}__add[open]) .{b}__liquid {{ scale: 1 1; background: var(--warning, #b54708); }}
.{b}__add[open] .{b}__draft {{ animation: {b}-land .45s {EASE} both; }}
@keyframes {b}-fill {{ from {{ scale: 0 1; }} }}
@keyframes {b}-land {{ 0% {{ opacity: 0; translate: 0 -10px; }} 60% {{ opacity: 1; translate: 0 0; scale: 1.02 .96; }} 100% {{ scale: 1; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__liquid {{ transition: none; animation: none; }} .{b}__add[open] .{b}__draft {{ animation: none; }} }}'''
    return dict(id="liquid-limit", name="Liquid limit", family="Creative", tags=["motion", "playful", "wip-limit", "fill"], html=html, css=css,
                note="The column's work-in-progress gauge fills like liquid, and opening Add card shows what the new card would do: the level sloshes up to the brim, turns amber and the count reads at limit. Warn before the card is added, not after.")


# ------------------------------------------------------------------ calendars

def _cal_water():
    import datetime as dt
    b = "cal-water-day"
    busy = {2: 2, 7: 1, 9: 3, 15: 1, 16: 2, 21: 1, 28: 2}
    days = []
    for d in range(1, 32):
        day = dt.date(2024, 5, d)
        name = f"{day.strftime('%A')} {d} May"
        if d == 14:
            name += ", today"
        if d in busy:
            name += f", {busy[d]} event{'s' if busy[d] > 1 else ''}"
        mods = (f" {b}__day--today" if d == 14 else "") + (f" {b}__day--busy" if d in busy else "") + (f" {b}__day--weekend" if day.weekday() > 4 else "")
        days.append(f'<label class="{b}__day{mods}"><input class="{b}__input" type="radio" name="{b}" aria-label="{name}"{" checked" if d == 17 else ""}>'
                    f'<span class="{b}__drop" aria-hidden="true"></span><span class="{b}__d" aria-hidden="true">{d}</span></label>')
    wds = "".join(f'<span class="{b}__wd">{w}</span>' for w in ["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"])
    html = (f'<div class="{b}">\n  <p class="{b}__title">May 2024</p>\n  <div class="{b}__wds" aria-hidden="true">{wds}</div>\n'
            f'  <div class="{b}__grid" role="radiogroup" aria-label="May 2024">' + "".join(days) + "</div>\n</div>")
    css = f'''.{b} {{ box-sizing: border-box; width: 100%; max-width: 300px; padding: 14px; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #fff); color: var(--fg, #111318); font-size: 13px; }}
.{b}__title {{ margin: 0 0 10px; font-size: 14px; font-weight: 600; }}
.{b}__wds, .{b}__grid {{ display: grid; grid-template-columns: repeat(7, 1fr); gap: 2px; }}
.{b}__wd {{ padding-bottom: 4px; color: var(--muted, #666e7b); font-size: 12px; text-align: center; }}
.{b}__day {{ position: relative; display: grid; place-items: center; aspect-ratio: 1; border-radius: 50%; font-variant-numeric: tabular-nums; cursor: pointer; isolation: isolate; }}
.{b}__day:first-child {{ grid-column-start: 3; }}
.{b}__day--weekend {{ color: var(--muted, #666e7b); }}
.{b}__day:hover {{ background: var(--bg-2, #f4f5f7); }}
.{b}__day--today {{ box-shadow: inset 0 0 0 1.5px var(--fg, #111318); font-weight: 600; }}
.{b}__day--busy::after {{ content: ""; position: absolute; bottom: 4px; left: 50%; width: 4px; height: 4px; margin-left: -2px; border-radius: 50%; background: var(--muted, #666e7b); }}
.{b}__day::before {{ content: ""; position: absolute; inset: 2px; z-index: -1; border-radius: 50%; background: var(--accent, #2f62e8); scale: 0; transition: scale .12s ease-in; }}
.{b}__drop {{ position: absolute; left: 50%; top: 50%; width: 8px; height: 8px; margin: -4px 0 0 -4px; border-radius: 50% 0 50% 50%; background: var(--accent, #2f62e8); transform: rotate(-45deg); opacity: 0; pointer-events: none; }}
.{b}__d {{ transition: color .1s; }}
{_hide(b)}
.{b}__day:has(:checked)::before {{ scale: 1; transition: scale .42s .26s {SPRING}; }}
.{b}__day:has(:checked) {{ animation: {b}-ripple .5s .26s ease-out; }}
.{b}__day:has(:checked) .{b}__drop {{ animation: {b}-fall .3s cubic-bezier(.5, 0, .9, .5); }}
.{b}__day:has(:checked) .{b}__d {{ color: var(--on-accent, #fff); font-weight: 600; transition: color .1s .3s; }}
.{b}__day--busy:has(:checked)::after {{ background: var(--on-accent, #fff); }}
.{b}__day:has(:focus-visible) {{ {FOCUS} }}
.{b}__day:has(:disabled) {{ opacity: .45; cursor: not-allowed; }}
@keyframes {b}-fall {{ 0% {{ opacity: 0; translate: 0 -22px; }} 20% {{ opacity: 1; }} 88% {{ opacity: 1; translate: 0 0; scale: 1; }} 100% {{ opacity: 0; translate: 0 2px; scale: 1.7 .45; }} }}
@keyframes {b}-ripple {{ from {{ box-shadow: 0 0 0 0 color-mix(in srgb, var(--accent, #2f62e8) 45%, transparent); }} to {{ box-shadow: 0 0 0 10px transparent; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__drop {{ display: none; }} .{b}__day::before, .{b}__d, .{b}__day:has(:checked)::before, .{b}__day:has(:checked) .{b}__d {{ transition: none; }} .{b}__day:has(:checked) {{ animation: none; }} }}'''
    return dict(id="water-day", name="Water drop day", family="Creative", tags=["motion", "playful", "date", "ripple"], html=html, css=css,
                note="Picking a day drops onto it and the circle springs up from the drop, with a ripple. Each day is a native radio named with its full date, events and today; native radios step day by day with the arrow keys rather than by week.")


def _cal_booking():
    b = "cal-jelly-booking"
    rows = [("9:00", ("slot", "9:00", "9:30")), ("9:30", ("busy", "Pipeline review", "9:30–10:30", 2)), ("10:00", None),
            ("10:30", ("slot", "10:30", "11:00")), ("11:00", ("slot", "11:00", "11:30")), ("11:30", ("busy", "Northwind Traders call", "11:30–12:00", 1))]
    cells = []
    for t, s in rows:
        cells.append(f'<span class="{b}__time">{t}</span>')
        if not s:
            continue
        if s[0] == "busy":
            cells.append(f'<p class="{b}__busy{f" {b}__busy--long" if s[3] > 1 else ""}"><span class="{b}__what">{s[1]}</span><span class="{b}__when">{s[2]}</span></p>')
        else:
            cells.append(f'<label class="{b}__slot"><input class="{b}__input" type="radio" name="{b}" aria-label="Book {s[1]} to {s[2]}">'
                         f'<span class="{b}__hint" aria-hidden="true">Free</span><span class="{b}__plus" aria-hidden="true">+ Book {s[1]}</span><span class="{b}__new" aria-hidden="true">New meeting · {s[1]}–{s[2]}</span></label>')
    html = (f'<div class="{b}">\n  <p class="{b}__title">Tuesday 14 May · pick a 30 min slot</p>\n  <div class="{b}__grid" role="radiogroup" aria-label="Free slots, Tuesday 14 May">'
            + "".join(cells) + "</div>\n</div>")
    css = f'''.{b} {{ box-sizing: border-box; width: 100%; max-width: 340px; padding: 14px; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #fff); color: var(--fg, #111318); font-size: 13px; line-height: 18px; }}
.{b}__title {{ margin: 0 0 10px; font-size: 14px; font-weight: 600; }}
.{b}__grid {{ display: grid; grid-template-columns: 44px 1fr; grid-auto-rows: 40px; grid-auto-flow: dense; }}
.{b}__time {{ grid-column: 1; margin-top: -9px; color: var(--muted, #666e7b); font-size: 12px; font-variant-numeric: tabular-nums; }}
.{b}__slot, .{b}__busy {{ grid-column: 2; position: relative; box-sizing: border-box; margin: 0; border-top: 1px solid var(--line, #e5e7eb); }}
.{b}__busy {{ display: flex; flex-direction: column; justify-content: center; padding: 0 10px; border-left: 3px solid var(--muted, #666e7b); background: var(--bg-2, #f4f5f7); }}
.{b}__busy--long {{ grid-row: span 2; }}
.{b}__what {{ font-weight: 600; }}
.{b}__when {{ color: var(--muted, #666e7b); font-size: 12px; }}
.{b}__slot {{ display: flex; align-items: center; padding: 0 10px; cursor: pointer; }}
{_hide(b)}
.{b}__hint {{ color: var(--muted, #666e7b); }}
.{b}__plus {{ display: none; color: var(--accent, #2f62e8); font-weight: 600; }}
.{b}__slot:hover {{ background: var(--bg-2, #f4f5f7); }}
.{b}__slot:hover .{b}__hint, .{b}__slot:has(:focus-visible) .{b}__hint {{ display: none; }}
.{b}__slot:hover .{b}__plus, .{b}__slot:has(:focus-visible) .{b}__plus {{ display: inline; }}
.{b}__slot:has(:focus-visible) {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }}
.{b}__slot:has(:disabled) {{ cursor: not-allowed; }}
.{b}__new {{ position: absolute; inset: 3px 0 2px; display: flex; align-items: center; padding: 0 10px; border-radius: 6px; background: var(--accent, #2f62e8); color: var(--on-accent, #fff); font-weight: 600; opacity: 0; scale: .9; transform-origin: 50% 100%; pointer-events: none; }}
.{b}__slot:has(:checked) .{b}__hint, .{b}__slot:has(:checked) .{b}__plus {{ visibility: hidden; }}
.{b}__slot:has(:checked) .{b}__new {{ opacity: 1; scale: 1; animation: {b}-land .55s both; }}
@keyframes {b}-land {{ 0% {{ opacity: 0; translate: 0 -16px; scale: .94 1.08; animation-timing-function: cubic-bezier(.5, 0, .9, .5); }} 45% {{ opacity: 1; translate: 0 0; scale: 1.06 .86; }} 65% {{ scale: .97 1.04; }} 82% {{ scale: 1.01 .99; }} 100% {{ opacity: 1; translate: 0 0; scale: 1; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__slot:has(:checked) .{b}__new {{ animation: none; }} }}'''
    return dict(id="jelly-booking", name="Jelly booking", family="Creative", tags=["motion", "playful", "booking", "squash"], html=html, css=css,
                note="Choosing a free slot drops a new meeting into it, which squashes on landing and wobbles still. Busy time is plain text, not a control, so only free slots are Tab stops; each slot is a radio named with its time.")


def _cal_load():
    b = "cal-liquid-load"
    days = [("Mon 13", 6, 8), ("Tue 14", 7.5, 8), ("Wed 15", 3, 8), ("Thu 16", 9, 8), ("Fri 17", 5, 8)]

    def h(x):
        return f"{x:g}".replace(".5", "½")
    items = "".join(
        f'<li class="{b}__cell{f" {b}__cell--over" if u > c else ""}"><span class="{b}__liquid" aria-hidden="true" style="--_f: {min(u / c, 1):.2f}"></span>'
        f'<span class="{b}__day">{d}</span><span class="{b}__hrs">{h(u)} of {c} h</span>{f"<span class={chr(34)}{b}__over{chr(34)}>Over by {h(u - c)} h</span>" if u > c else ""}</li>'
        for d, u, c in days)
    html = f'<div class="{b}">\n  <p class="{b}__title">Field team · booked hours, week of 13 May</p>\n  <ul class="{b}__week" role="list">{items}</ul>\n</div>'
    css = f'''.{b} {{ box-sizing: border-box; width: 100%; max-width: 520px; color: var(--fg, #111318); font-size: 13px; line-height: 18px; }}
.{b}__title {{ margin: 0 0 10px; font-size: 14px; font-weight: 600; }}
.{b}__week {{ display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 8px; margin: 0; padding: 0; list-style: none; }}
.{b}__cell {{ position: relative; display: flex; flex-direction: column; justify-content: flex-start; gap: 2px; box-sizing: border-box; height: 124px; padding: 10px; overflow: hidden; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg, #fff); isolation: isolate; }}
.{b}__liquid {{ position: absolute; inset: 52px 0 0; z-index: -1; background: color-mix(in srgb, var(--accent, #2f62e8) 16%, transparent); box-shadow: inset 0 2px 0 var(--accent, #2f62e8); transform-origin: bottom; scale: 1 var(--_f, 0); animation: {b}-rise .65s cubic-bezier(.3, 1.3, .5, 1) backwards; }}
.{b}__cell--over {{ border-color: var(--warning, #b54708); }}
.{b}__cell--over .{b}__liquid {{ background: color-mix(in srgb, var(--warning, #b54708) 18%, transparent); box-shadow: inset 0 2px 0 var(--warning, #b54708); }}
.{b}__day {{ font-weight: 600; }}
.{b}__hrs {{ color: var(--fg, #111318); font-variant-numeric: tabular-nums; }}
.{b}__over {{ margin-top: auto; color: var(--warning, #b54708); font-size: 12px; font-weight: 600; }}
{_stagger(f".{b}__cell{{i}} .{b}__liquid", 5, .06)}
@keyframes {b}-rise {{ from {{ scale: 1 0; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__liquid {{ animation: none; }} }}'''
    return dict(id="liquid-load", name="Liquid load", family="Creative", tags=["motion", "playful", "capacity", "fill"], html=html, css=css,
                note="Each day fills to its booked hours like a glass of water, rising in turn when the week loads, so the heavy days stand out before anyone reads a number. The hours are written in every cell, and an overbooked day says so in words, not only in amber.")


# ------------------------------------------------------------------ timelines

def _tl_base(b):
    return f'''.{b}__list {{ position: relative; margin: 0; padding: 0; list-style: none; }}
.{b}__list::before {{ content: ""; position: absolute; left: 13px; top: 8px; bottom: 26px; width: 2px; border-radius: 1px; background: var(--line, #e5e7eb); transform-origin: top; }}
.{b}__entry {{ position: relative; display: grid; grid-template-columns: 28px 1fr auto; gap: 0 10px; padding-bottom: 16px; }}
.{b}__dot {{ position: relative; box-sizing: border-box; width: 12px; height: 12px; margin: 4px 0 0 8px; border: 2px solid var(--muted, #666e7b); border-radius: 50%; background: var(--bg, #fff); }}
.{b}__line {{ margin: 0; }}
.{b}__actor {{ font-weight: 600; }}
.{b}__when {{ color: var(--muted, #666e7b); font-size: 12px; white-space: nowrap; font-variant-numeric: tabular-nums; }}
.{b}__quote {{ grid-column: 2 / -1; margin: 6px 0 0; padding: 8px 10px; border-radius: 8px; background: var(--bg-2, #f4f5f7); font-size: 13px; line-height: 18px; }}'''


EVENTS = [  # kind, actor, action, when, quote
    ("comment", "Priya Nair", "commented", "12 min ago", "Northwind confirmed Thursday. They want the pallets split across two docks."),
    ("change", "Marcus Lee", "changed status from Open to Waiting on customer", "1 h ago", None),
    ("file", "Marcus Lee", "attached delivery-note.pdf", "2 h ago", None),
    ("change", "Field Ops", "created this case", "Yesterday", None),
]


def _tl_entry(b, kind, actor, action, when, quote, extra=""):
    q = f'<p class="{b}__quote">{quote}</p>' if quote else ""
    return (f'<li class="{b}__entry {b}__entry--{kind}{extra}"><span class="{b}__dot" aria-hidden="true"></span><p class="{b}__line"><span class="{b}__actor">{actor}</span> {action}</p>'
            f'<span class="{b}__when">{when}</span>{q}</li>')


def _tl_water():
    b = "tl-water-drop"
    chips = [("all", "All", True), ("comment", "Comments", False), ("change", "Changes", False)]
    html = (f'<section class="{b}" aria-label="Case activity">\n  <fieldset class="{b}__filter"><legend class="{b}__legend">Show</legend>'
            + "".join(f'<label class="{b}__chip"><input class="{b}__input" type="radio" name="{b}" value="{v}"{" checked" if on else ""}>{t}</label>' for v, t, on in chips)
            + f'</fieldset>\n  <ol class="{b}__list">' + "".join(_tl_entry(b, *e) for e in EVENTS) + "</ol>\n</section>")
    css = f'''.{b} {{ box-sizing: border-box; width: 100%; max-width: 520px; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}
.{b}__filter {{ display: flex; flex-wrap: wrap; gap: 6px; margin: 0 0 14px; padding: 0; border: 0; }}
.{b}__legend {{ float: left; margin-right: 6px; padding: 0; color: var(--muted, #666e7b); font-size: 13px; line-height: 30px; }}
.{b}__chip {{ position: relative; display: inline-flex; align-items: center; height: 30px; padding: 0 12px; border: 1px solid var(--line, #e5e7eb); border-radius: 999px; font-size: 13px; font-weight: 500; cursor: pointer; transition: background-color .15s, color .15s; }}
.{b}__chip:hover {{ background: var(--bg-2, #f4f5f7); }}
.{b}__chip:has(:checked) {{ border-color: var(--fg, #111318); background: var(--fg, #111318); color: var(--bg, #fff); }}
.{b}__chip:has(:focus-visible) {{ {FOCUS} }}
{_hide(b)}
{_tl_base(b)}
.{b}__entry--comment .{b}__dot {{ border-color: var(--accent, #2f62e8); background: var(--accent, #2f62e8); }}
.{b}:has(.{b}__input[value="comment"]:checked) .{b}__entry:not(.{b}__entry--comment), .{b}:has(.{b}__input[value="change"]:checked) .{b}__entry:not(.{b}__entry--change) {{ display: none; }}
.{b}__dot {{ animation: {b}-fall .3s cubic-bezier(.5, 0, .9, .5) both; animation-delay: var(--_t, 0s); }}
.{b}__dot::after {{ content: ""; position: absolute; inset: -2px; border: 2px solid var(--accent, #2f62e8); border-radius: 50%; opacity: 0; animation: {b}-ripple .5s ease-out; animation-delay: calc(var(--_t, 0s) + .28s); }}
.{b}__line, .{b}__when, .{b}__quote {{ animation: {b}-in .35s {EASE} both; animation-delay: calc(var(--_t, 0s) + .2s); }}
{_stagger(f".{b}__entry{{i}}", 4, .08, prop="--_t")}
@keyframes {b}-fall {{ 0% {{ opacity: 0; translate: 0 -18px; }} 30% {{ opacity: 1; }} 85% {{ translate: 0 0; scale: 1; }} 92% {{ scale: 1.25 .8; }} 100% {{ scale: 1; }} }}
@keyframes {b}-ripple {{ from {{ opacity: .6; scale: 1; }} to {{ opacity: 0; scale: 2.4; }} }}
@keyframes {b}-in {{ from {{ opacity: 0; translate: 6px 0; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__chip {{ transition: none; }} .{b}__dot, .{b}__dot::after, .{b}__line, .{b}__when, .{b}__quote {{ animation: none; }} }}'''
    return dict(id="water-drop", name="Water drop", family="Creative", tags=["motion", "playful", "filter", "ripple"], html=html, css=css,
                note="Each event's dot drops onto the rail with a ripple and its text slides in after it, in order, when the feed loads or a filter brings entries back. Comments are filled dots, other events rings, so the kinds differ by shape as well as colour.")


def _tl_rail():
    b = "tl-rail-draw"
    earlier = [("change", "Priya Nair", "set priority to High", "Mon 7 Dec", None),
               ("file", "Field Ops", "attached site-survey.jpg", "Fri 4 Dec", None),
               ("change", "System", "created this case from an email", "Thu 3 Dec", None)]
    html = (f'<section class="{b}" aria-label="Case activity">\n  <ol class="{b}__list">' + "".join(_tl_entry(b, *e) for e in EVENTS[:3]) + "</ol>\n"
            f'  <details class="{b}__earlier"><summary class="{b}__more"><span class="{b}__show">Show 3 earlier events</span><span class="{b}__hide">Hide earlier events</span></summary>\n'
            f'    <ol class="{b}__list {b}__list--old">' + "".join(_tl_entry(b, *e) for e in earlier) + "</ol>\n  </details>\n</section>")
    css = f'''.{b} {{ box-sizing: border-box; width: 100%; max-width: 520px; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}
{_tl_base(b)}
.{b} > .{b}__list::before {{ bottom: -4px; }}
.{b}__more {{ display: inline-flex; align-items: center; height: 32px; margin: -4px 0 12px 30px; padding: 0 10px; border-radius: 8px; color: var(--accent, #2f62e8); font-size: 13px; font-weight: 600; list-style: none; cursor: pointer; }}
.{b}__more::-webkit-details-marker {{ display: none; }}
.{b}__more:hover {{ background: var(--bg-2, #f4f5f7); }}
.{b}__more:focus-visible {{ {FOCUS} }}
.{b}__hide, .{b}__earlier[open] .{b}__show {{ display: none; }}
.{b}__earlier[open] .{b}__hide {{ display: inline; }}
.{b}__earlier[open] .{b}__list--old::before {{ top: -20px; animation: {b}-draw .5s {EASE} both; }}
.{b}__earlier[open] .{b}__list--old .{b}__dot {{ animation: {b}-pop .4s {SPRING} both; animation-delay: var(--_t, .1s); }}
.{b}__earlier[open] .{b}__list--old .{b}__line, .{b}__earlier[open] .{b}__list--old .{b}__when {{ animation: {b}-in .3s {EASE} both; animation-delay: calc(var(--_t, .1s) + .06s); }}
{_stagger(f".{b}__list--old .{b}__entry{{i}}", 3, .14, .1, "--_t")}
@keyframes {b}-draw {{ from {{ scale: 1 0; }} }}
@keyframes {b}-pop {{ from {{ scale: 0; }} }}
@keyframes {b}-in {{ from {{ opacity: 0; translate: 0 -4px; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__earlier[open] .{b}__list--old::before, .{b}__earlier[open] .{b}__list--old .{b}__dot, .{b}__earlier[open] .{b}__list--old .{b}__line, .{b}__earlier[open] .{b}__list--old .{b}__when {{ animation: none; }} }}'''
    return dict(id="rail-draw", name="Rail draw", family="Creative", tags=["motion", "playful", "load-earlier", "draw"], html=html, css=css,
                note="Older events wait behind Show 3 earlier events. Opening it draws the rail on down the page and the dots pop on in order as the line reaches them, so it's clear where the extra history joins.")


def _tl_resolve():
    b = "tl-resolve-burst"
    events = list(reversed(EVENTS[:3]))
    done = (f'<li class="{b}__entry {b}__entry--done"><span class="{b}__dot" aria-hidden="true">{TICK.format(b=b)}</span>'
            f'<p class="{b}__line"><span class="{b}__actor">You</span> resolved this case</p><span class="{b}__when">Just now</span></li>')
    html = (f'<section class="{b}" aria-label="Case CASE-4821 activity">\n  <ol class="{b}__list">' + "".join(_tl_entry(b, *e) for e in events) + done + "</ol>\n"
            f'  <label class="{b}__resolve"><input class="{b}__input" type="checkbox"><span class="{b}__box">{TICK.format(b=b)}</span>Resolved</label>\n</section>')
    css = f'''.{b} {{ box-sizing: border-box; width: 100%; max-width: 520px; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}
{_tl_base(b)}
.{b}__entry--done {{ display: none; }}
.{b}__entry--done .{b}__dot {{ display: grid; place-items: center; width: 20px; height: 20px; margin: 0 0 0 4px; border-color: var(--success, #067647); background: var(--success, #067647); color: var(--bg, #fff); }}
.{b}__entry--done .{b}__dot::after {{ content: ""; position: absolute; left: 50%; top: 50%; width: 4px; height: 4px; margin: -2px 0 0 -2px; border-radius: 50%; opacity: 0; pointer-events: none; }}
.{b}__entry--done .{b}__tick {{ width: 12px; height: 12px; }}
.{b}__entry--done .{b}__line {{ color: var(--success, #067647); }}
.{b}:has(.{b}__input:checked) .{b}__entry--done {{ display: grid; animation: {b}-in .35s {EASE} both; }}
.{b}:has(.{b}__input:checked) .{b}__entry--done .{b}__dot {{ animation: {b}-pop .45s .1s {EASE} both; }}
.{b}:has(.{b}__input:checked) .{b}__entry--done .{b}__dot::after {{ animation: {b}-spark .6s .2s ease-out; }}
.{b}__resolve {{ position: relative; display: inline-flex; align-items: center; gap: 8px; height: 36px; margin-left: 30px; padding: 0 14px 0 10px; border: 1px solid var(--muted, #666e7b); border-radius: 8px; font-size: 14px; font-weight: 600; cursor: pointer; transition: border-color .15s, color .15s; }}
.{b}__resolve:hover {{ background: var(--bg-2, #f4f5f7); }}
.{b}__resolve:has(:checked) {{ border-color: var(--success, #067647); color: var(--success, #067647); }}
.{b}__resolve:has(:focus-visible) {{ {FOCUS} }}
.{b}__resolve:has(:disabled) {{ opacity: .45; cursor: not-allowed; }}
{_hide(b)}
.{b}__box {{ display: grid; place-items: center; box-sizing: border-box; width: 18px; height: 18px; border: 2px solid var(--muted, #666e7b); border-radius: 5px; color: var(--bg, #fff); }}
.{b}__box .{b}__tick {{ width: 12px; height: 12px; opacity: 0; }}
.{b}__input:checked + .{b}__box {{ border-color: var(--success, #067647); background: var(--success, #067647); }}
.{b}__input:checked + .{b}__box .{b}__tick {{ opacity: 1; }}
@keyframes {b}-in {{ from {{ opacity: 0; translate: 0 -8px; }} }}
@keyframes {b}-pop {{ 0% {{ scale: 0; }} 60% {{ scale: 1.2; }} 100% {{ scale: 1; }} }}
@keyframes {b}-spark {{ 0% {{ opacity: 1; box-shadow: {_sparks(0, c1="var(--success, #067647)")}; }} 100% {{ opacity: 0; box-shadow: {_sparks(22, c1="var(--success, #067647)")}; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__resolve {{ transition: none; }} .{b}:has(.{b}__input:checked) .{b}__entry--done, .{b}:has(.{b}__input:checked) .{b}__entry--done .{b}__dot, .{b}:has(.{b}__input:checked) .{b}__entry--done .{b}__dot::after {{ animation: none; }} }}'''
    return dict(id="resolve-burst", name="Resolve burst", family="Creative", tags=["motion", "playful", "sparks", "resolve"], html=html, css=css,
                note="Ticking Resolved adds the closing event to the end of the history, where its green node pops and throws sparks. Clearing the box takes it away again. The celebration marks the one event that ends the case; other events stay quiet.")


# ------------------------------------------------------------------ steppers

STEPS = [("Account", "Your name and work email"), ("Workspace", "Name it and pick a region"), ("Invite team", "Add the people you work with"), ("Go live", "Connect your calendar and start")]


def _step_states(b):
    """FG-15 (D3): a progress list, not radios. A step is done when a later step is the current one
    (aria-current="step"), current when it is."""
    return f'.{b}__step:has(~ .{b}__step[aria-current="step"])', f'.{b}__step[aria-current="step"]'


def _step_water():
    b = "step-water-fill"
    done, cur = _step_states(b)
    html = (f'<ol class="{b}" aria-label="Workspace setup">' + "".join(
        f'<li class="{b}__step"{CUR_STEP if i == 1 else ""}><span class="{b}__marker" aria-hidden="true">'
        f'<span class="{b}__n">{i + 1}</span>{TICK.format(b=b)}</span><span class="{b}__label">{t}<span class="{b}__sr">, done</span></span></li>'
        for i, (t, _) in enumerate(STEPS)) + "</ol>")
    css = f'''.{b} {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); width: 100%; max-width: 520px; margin: 0; padding: 0; list-style: none; color: var(--fg, #111318); font-size: 13px; line-height: 18px; }}
.{b}__step {{ position: relative; display: flex; flex-direction: column; align-items: center; gap: 8px; padding: 4px; text-align: center; }}
.{b}__step + .{b}__step::before, .{b}__step + .{b}__step::after {{ content: ""; position: absolute; top: 17px; left: calc(-50% + 22px); right: calc(50% + 22px); height: 4px; border-radius: 2px; background: var(--line, #e5e7eb); }}
.{b}__step + .{b}__step::after {{ background: var(--accent, #2f62e8); transform-origin: left; scale: 0 1; transition: scale .12s; }}
.{b}__marker {{ position: relative; display: grid; place-items: center; box-sizing: border-box; width: 30px; height: 30px; border: 2px solid var(--muted, #666e7b); border-radius: 50%; background: var(--bg, #fff); color: var(--muted, #666e7b); font-weight: 600; transition: background-color .2s, border-color .2s, color .2s; }}
.{b}__marker::after {{ content: ""; position: absolute; inset: -2px; border: 2px solid var(--accent, #2f62e8); border-radius: 50%; opacity: 0; pointer-events: none; }}
.{b}__tick {{ display: none; width: 14px; height: 14px; }}
.{b}__label {{ color: var(--muted, #666e7b); }}
{_sr(b)}
.{b}__sr {{ display: none; }}
{_hide(b)}
{done}::after, {cur}::after {{ scale: 1 1; transition: scale .2s calc(var(--_i, 0) * .14s) ease-in-out; }}
@starting-style {{ {done}::after, {cur}::after {{ scale: 0 1; }} }}
{_stagger(f".{b}__step{{i}}", 4, 1, 0, "--_i")}
{done} .{b}__marker {{ border-color: var(--accent, #2f62e8); background: var(--accent, #2f62e8); color: var(--on-accent, #fff); }}
{done} .{b}__n {{ display: none; }}
{done} .{b}__tick {{ display: block; }}
{done} .{b}__sr {{ display: inline; }}
{done} .{b}__label, {cur} .{b}__label {{ color: var(--fg, #111318); }}
{cur} .{b}__label {{ font-weight: 600; }}
{cur} .{b}__marker {{ border-color: var(--accent, #2f62e8); color: var(--accent, #2f62e8); transition-delay: .3s; }}
{cur} .{b}__marker::after {{ animation: {b}-ripple .55s .34s ease-out; }}
@keyframes {b}-ripple {{ from {{ opacity: .6; scale: 1; }} to {{ opacity: 0; scale: 1.8; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__step + .{b}__step::after, {done}::after, {cur}::after, .{b}__marker, {cur} .{b}__marker {{ transition: none; }} {cur} .{b}__marker::after {{ animation: none; }} }}'''
    return dict(id="water-fill", name="Water fill", family="Creative", tags=["motion", "playful", "progress", "ripple"], html=html, css=css,
                note="When it appears, each connector fills in turn up to the current step, like water running along a pipe, and that step ripples. A progress list: aria-current=\"step\" marks where the person is and finished steps read \"done\". Move aria-current on and the next connector fills; move it back and it drains at once.")


def _step_jelly():
    b = "step-jelly"
    done, cur = _step_states(b)
    html = (f'<ol class="{b}" aria-label="Workspace setup">' + "".join(
        f'<li class="{b}__step"{CUR_STEP if i == 2 else ""}><div class="{b}__row"><span class="{b}__marker" aria-hidden="true">'
        f'<span class="{b}__n">{i + 1}</span>{TICK.format(b=b)}</span><span class="{b}__text"><span class="{b}__label">{t}<span class="{b}__sr">, done</span></span>'
        f'<span class="{b}__desc">{d}</span></span></div></li>' for i, (t, d) in enumerate(STEPS)) + "</ol>")
    css = f'''.{b} {{ width: 100%; max-width: 340px; margin: 0; padding: 0; list-style: none; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}
.{b}__step {{ position: relative; padding-bottom: 18px; }}
.{b}__step:not(:last-child)::before {{ content: ""; position: absolute; left: 14px; top: 34px; bottom: 2px; width: 2px; border-radius: 1px; background: var(--line, #e5e7eb); transition: background-color .3s; }}
.{b}__row {{ display: flex; gap: 12px; }}
.{b}__marker {{ position: relative; flex: none; display: grid; place-items: center; box-sizing: border-box; width: 30px; height: 30px; border: 2px solid var(--muted, #666e7b); border-radius: 50%; background: var(--bg, #fff); color: var(--muted, #666e7b); font-size: 13px; font-weight: 600; transition: background-color .2s, border-color .2s, color .2s; }}
.{b}__tick {{ display: none; width: 14px; height: 14px; }}
.{b}__path {{ stroke-dasharray: 1; stroke-dashoffset: 1; }}
.{b}__text {{ display: grid; padding-top: 4px; }}
.{b}__label {{ font-weight: 500; }}
.{b}__desc {{ color: var(--muted, #666e7b); font-size: 13px; line-height: 18px; }}
{_sr(b)}
.{b}__sr {{ display: none; }}
{_hide(b)}
{done}::before {{ background: var(--accent, #2f62e8); }}
@starting-style {{ {done}::before {{ background: var(--line, #e5e7eb); }} {done} .{b}__path {{ stroke-dashoffset: 1; }} }}
{done} .{b}__marker {{ border-color: var(--accent, #2f62e8); background: var(--accent, #2f62e8); color: var(--on-accent, #fff); }}
{done} .{b}__n {{ display: none; }}
{done} .{b}__tick {{ display: block; }}
{done} .{b}__path {{ stroke-dashoffset: 0; transition: stroke-dashoffset .25s .1s ease-out; }}
{done} .{b}__sr {{ display: inline; }}
{cur} .{b}__marker {{ border-color: var(--accent, #2f62e8); background: color-mix(in srgb, var(--accent, #2f62e8) 12%, var(--bg, #fff)); color: var(--accent, #2f62e8); animation: {b}-jelly .6s; }}
{cur} .{b}__label {{ font-weight: 600; }}
@keyframes {b}-jelly {{ 0% {{ scale: 1; }} 20% {{ scale: 1.3 .72; }} 38% {{ scale: .82 1.2; }} 56% {{ scale: 1.1 .92; }} 74% {{ scale: .96 1.04; }} 100% {{ scale: 1; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__step::before, .{b}__marker, {done} .{b}__path {{ transition: none; }} {cur} .{b}__marker {{ animation: none; }} }}'''
    return dict(id="jelly", name="Jelly", family="Creative", tags=["motion", "playful", "vertical", "squash"], html=html, css=css,
                note="The current step (aria-current=\"step\") squashes and wobbles back like jelly when it appears, while finished steps fill and draw their ticks; it is a progress list, so nothing in it is clickable. Vertical, with a line of help under each step, for setups where people need to know what each step asks of them.")


def _step_burst():
    b = "step-burst-finish"
    done, cur = _step_states(b)
    steps = ["Details", "Shipping", "Payment", "Confirm"]
    html = (f'<div class="{b}">\n  <p class="{b}__title">Purchase order PO-7731<span class="{b}__ready">Ready to submit</span></p>\n'
            f'  <ol class="{b}__steps" aria-label="Purchase order steps">' + "".join(
                f'<li class="{b}__step"{CUR_STEP if i == 2 else ""}><span class="{b}__bar" aria-hidden="true"></span>'
                f'<span class="{b}__label">{t}<span class="{b}__sr">, done</span></span></li>' for i, t in enumerate(steps)) + "</ol>\n</div>")
    last = f'.{b}__step:last-child[aria-current="step"]'
    css = f'''.{b} {{ width: 100%; max-width: 480px; color: var(--fg, #111318); font-size: 13px; line-height: 18px; }}
.{b}__title {{ display: flex; align-items: center; gap: 10px; min-height: 22px; margin: 0 0 12px; font-size: 14px; font-weight: 600; }}
.{b}__ready {{ display: none; height: 22px; padding: 0 8px; border-radius: 999px; background: color-mix(in srgb, var(--success, #067647) 12%, var(--bg, #fff)); color: var(--success, #067647); font-size: 12px; line-height: 22px; }}
.{b}__steps {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 6px; margin: 0; padding: 0; list-style: none; }}
.{b}__step {{ position: relative; display: grid; gap: 8px; padding-top: 2px; }}
.{b}__bar {{ position: relative; height: 6px; border-radius: 3px; background: var(--line, #e5e7eb); }}
.{b}__bar::before {{ content: ""; position: absolute; inset: 0; border-radius: inherit; background: var(--accent, #2f62e8); transform-origin: left; scale: 0 1; transition: scale .12s; }}
.{b}__bar::after {{ content: ""; position: absolute; right: 0; top: 50%; width: 4px; height: 4px; margin-top: -2px; border-radius: 50%; opacity: 0; pointer-events: none; }}
.{b}__label {{ color: var(--muted, #666e7b); font-weight: 500; }}
{_sr(b)}
.{b}__sr {{ display: none; }}
{_hide(b)}
{done} .{b}__bar::before, {cur} .{b}__bar::before {{ scale: 1 1; transition: scale .18s calc(var(--_i, 0) * .12s) ease-in-out; }}
@starting-style {{ {done} .{b}__bar::before, {cur} .{b}__bar::before {{ scale: 0 1; }} }}
{_stagger(f".{b}__step{{i}}", 4, 1, 1, "--_i")}
{done} .{b}__label, {cur} .{b}__label {{ color: var(--fg, #111318); }}
{done} .{b}__sr {{ display: inline; }}
{cur} .{b}__label {{ font-weight: 600; }}
{last} .{b}__bar::before {{ background: var(--success, #067647); }}
{last} .{b}__bar::after {{ animation: {b}-spark .6s .5s ease-out; }}
.{b}:has({last}) .{b}__ready {{ display: inline-block; animation: {b}-pop .4s .5s {EASE} both; }}
@keyframes {b}-spark {{ 0% {{ opacity: 1; box-shadow: {_sparks(0, c1="var(--success, #067647)")}; }} 100% {{ opacity: 0; box-shadow: {_sparks(24, c1="var(--success, #067647)")}; }} }}
@keyframes {b}-pop {{ 0% {{ scale: .6; opacity: 0; }} 60% {{ scale: 1.1; opacity: 1; }} 100% {{ scale: 1; opacity: 1; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__bar::before, {done} .{b}__bar::before, {cur} .{b}__bar::before {{ transition: none; }} {last} .{b}__bar::after, .{b}:has({last}) .{b}__ready {{ animation: none; }} }}'''
    return dict(id="burst-finish", name="Burst finish", family="Creative", tags=["motion", "playful", "sparks", "complete"], html=html, css=css,
                note="Segments fill one after another as you move forward; reaching the last step turns the bar green, sparks fly off its end and Ready to submit pops in. A progress list: aria-current=\"step\" marks the current step and finished ones read \"done\"; the fill plays when it appears and runs on as aria-current moves.")


# ------------------------------------------------------------------ stat tiles

def _stat_odometer():
    b = "stat-odometer"
    vals = {"7d": "1284", "30d": "5402", "90d": "9716"}
    text = {"7d": ("1,284", "Up 8%", "good"), "30d": ("5,402", "Up 3%", "good"), "90d": ("9,716", "Down 2%", "bad")}
    digits = []
    for i in range(4):
        style = f"--_a: {vals['7d'][i]}; --_b: {vals['30d'][i]}; --_c: {vals['90d'][i]}"
        digits.append(f'<span class="{b}__digit" style="{style}"><span class="{b}__strip">0123456789</span></span>')
        if i == 0:
            digits.append(f'<span class="{b}__sep">,</span>')
    opts = "".join(f'<label class="{b}__opt"><input class="{b}__input" type="radio" name="{b}" value="{k}"{" checked" if k == "7d" else ""}>{k.replace("d", " days")}</label>' for k in vals)
    say = "".join(f'<span class="{b}__p {b}__p--{k}"><span class="{b}__sr">{v} tickets. </span><span class="{b}__delta {b}__delta--{tone}">{d}</span> vs previous {k.replace("d", " days")}</span>'
                  for k, (v, d, tone) in text.items())
    html = (f'<article class="{b}">\n  <div class="{b}__head"><h3 class="{b}__label">Tickets resolved</h3>\n  <div class="{b}__period" role="radiogroup" aria-label="Period">{opts}</div></div>\n'
            f'  <p class="{b}__value" aria-hidden="true">{"".join(digits)}</p>\n  <p class="{b}__foot">{say}</p>\n</article>')
    css = f'''.{b} {{ box-sizing: border-box; width: 100%; max-width: 340px; padding: 16px; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #fff); color: var(--fg, #111318); font-size: 13px; line-height: 18px; }}
.{b}__head {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px; }}
.{b}__label {{ margin: 0; color: var(--muted, #666e7b); font-size: 13px; font-weight: 500; }}
.{b}__period {{ display: inline-flex; padding: 2px; border-radius: 8px; background: var(--bg-2, #f4f5f7); }}
.{b}__opt {{ position: relative; padding: 2px 8px; border-radius: 6px; color: var(--muted, #666e7b); font-size: 12px; font-weight: 500; cursor: pointer; }}
.{b}__opt:hover {{ color: var(--fg, #111318); }}
.{b}__opt:has(:checked) {{ background: var(--bg, #fff); color: var(--fg, #111318); box-shadow: var(--shadow-sm, 0 1px 2px rgba(16, 24, 40, 0.06)), 0 0 0 1px var(--muted, #666e7b); }}
.{b}__opt:has(:focus-visible) {{ {FOCUS} }}
{_hide(b)}
.{b}__value {{ display: flex; margin: 10px 0 4px; font-size: 34px; font-weight: 700; line-height: 1; font-variant-numeric: tabular-nums; letter-spacing: -.01em; }}
.{b}__digit {{ --_v: var(--_a); display: inline-block; height: 1em; overflow: hidden; }}
.{b}__strip {{ display: block; width: 1ch; line-height: 1; word-break: break-all; translate: 0 calc(var(--_v) * -1em); transition: translate .6s cubic-bezier(.3, 1.3, .5, 1); animation: {b}-roll .7s {EASE} backwards; }}
.{b}__digit:nth-child(3) .{b}__strip {{ transition-delay: .04s; }}
.{b}__digit:nth-child(4) .{b}__strip {{ transition-delay: .08s; }}
.{b}__digit:nth-child(5) .{b}__strip {{ transition-delay: .12s; }}
.{b}:has(.{b}__input[value="30d"]:checked) .{b}__digit {{ --_v: var(--_b); }}
.{b}:has(.{b}__input[value="90d"]:checked) .{b}__digit {{ --_v: var(--_c); }}
.{b}__foot {{ margin: 0; color: var(--muted, #666e7b); }}
.{b}__p--30d, .{b}__p--90d, .{b}:has(.{b}__input[value="30d"]:checked) .{b}__p--7d, .{b}:has(.{b}__input[value="90d"]:checked) .{b}__p--7d {{ display: none; }}
.{b}:has(.{b}__input[value="30d"]:checked) .{b}__p--30d, .{b}:has(.{b}__input[value="90d"]:checked) .{b}__p--90d {{ display: inline; }}
.{b}__delta {{ font-weight: 600; }}
.{b}__delta--good {{ color: var(--success, #067647); }}
.{b}__delta--bad {{ color: var(--danger, #b42318); }}
{_sr(b)}
@keyframes {b}-roll {{ from {{ translate: 0 0; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__strip {{ transition: none; animation: none; }} }}'''
    return dict(id="odometer", name="Odometer", family="Creative", tags=["motion", "playful", "numbers", "roll"], html=html, css=css,
                note="Switching the period rolls each digit to its new value, left to right, like a mechanical counter; it also rolls up once when the tile first draws. The rolling digits are hidden from screen readers, which read the plain figure and change instead.")


def _stat_liquid():
    b = "stat-liquid-goal"
    q = {"q4": ("Q4 to date", ".72", "72%", "$1.08M of $1.5M"), "q3": ("Q3", ".94", "94%", "$1.41M of $1.5M")}
    opts = "".join(f'<label class="{b}__opt"><input class="{b}__input" type="radio" name="{b}" value="{k}"{" checked" if k == "q4" else ""}>{v[0]}</label>' for k, v in q.items())
    say = "".join(f'<span class="{b}__p {b}__p--{k}"><span class="{b}__pct">{v[2]}</span><span class="{b}__of">{v[3]} target</span></span>' for k, v in q.items())
    html = (f'<article class="{b}">\n  <h3 class="{b}__label">Renewals closed</h3>\n  <div class="{b}__period" role="radiogroup" aria-label="Quarter">{opts}</div>\n'
            f'  <div class="{b}__body"><span class="{b}__flask" aria-hidden="true"><span class="{b}__liquid"></span></span><p class="{b}__value">{say}</p></div>\n</article>')
    css = f'''.{b} {{ box-sizing: border-box; width: 100%; max-width: 320px; padding: 16px; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #fff); color: var(--fg, #111318); font-size: 13px; line-height: 18px; }}
.{b}__label {{ margin: 0 0 8px; color: var(--muted, #666e7b); font-size: 13px; font-weight: 500; }}
.{b}__period {{ display: inline-flex; padding: 2px; border-radius: 8px; background: var(--bg-2, #f4f5f7); }}
.{b}__opt {{ position: relative; padding: 2px 8px; border-radius: 6px; color: var(--muted, #666e7b); font-size: 12px; font-weight: 500; cursor: pointer; }}
.{b}__opt:hover {{ color: var(--fg, #111318); }}
.{b}__opt:has(:checked) {{ background: var(--bg, #fff); color: var(--fg, #111318); box-shadow: var(--shadow-sm, 0 1px 2px rgba(16, 24, 40, 0.06)), 0 0 0 1px var(--muted, #666e7b); }}
.{b}__opt:has(:focus-visible) {{ {FOCUS} }}
{_hide(b)}
.{b}__body {{ display: flex; align-items: center; gap: 16px; margin-top: 14px; }}
.{b}__flask {{ --_f: .72; position: relative; flex: none; box-sizing: border-box; width: 76px; height: 76px; overflow: hidden; border: 2px solid var(--accent, #2f62e8); border-radius: 50%; background: var(--bg, #fff); }}
.{b}:has(.{b}__input[value="q3"]:checked) .{b}__flask {{ --_f: .94; }}
.{b}__liquid {{ position: absolute; left: -25%; right: -25%; top: 0; height: 100%; border-radius: 40% 40% 0 0 / 8px 8px 0 0; background: var(--accent, #2f62e8); translate: 0 calc((1 - var(--_f)) * 100%); transition: translate .7s cubic-bezier(.3, 1.2, .5, 1); animation: {b}-rise .7s {EASE} backwards, {b}-slosh-a .7s .1s ease-out; }}
.{b}:has(.{b}__input[value="q3"]:checked) .{b}__liquid {{ animation: {b}-slosh-b .7s .1s ease-out; }}
.{b}__value {{ display: grid; margin: 0; }}
.{b}__pct {{ display: block; font-size: 30px; font-weight: 700; line-height: 1.1; font-variant-numeric: tabular-nums; }}
.{b}__of {{ color: var(--muted, #666e7b); }}
.{b}__p--q3, .{b}:has(.{b}__input[value="q3"]:checked) .{b}__p--q4 {{ display: none; }}
.{b}:has(.{b}__input[value="q3"]:checked) .{b}__p--q3 {{ display: block; }}
@keyframes {b}-rise {{ from {{ translate: 0 100%; }} }}
@keyframes {b}-slosh-a {{ 0% {{ rotate: 0deg; }} 30% {{ rotate: -7deg; }} 60% {{ rotate: 4deg; }} 85% {{ rotate: -1.5deg; }} 100% {{ rotate: 0deg; }} }}
@keyframes {b}-slosh-b {{ 0% {{ rotate: 0deg; }} 30% {{ rotate: -7deg; }} 60% {{ rotate: 4deg; }} 85% {{ rotate: -1.5deg; }} 100% {{ rotate: 0deg; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__liquid, .{b}:has(.{b}__input[value="q3"]:checked) .{b}__liquid {{ transition: none; animation: none; }} }}'''
    return dict(id="liquid-goal", name="Liquid goal", family="Creative", tags=["motion", "playful", "goal", "fill"], html=html, css=css,
                note="Progress to target sits in a round flask that fills like liquid; switching quarter raises or lowers the level, and the surface sloshes and settles. The percentage and amounts are written beside it, so the flask is never the only way to read it.")


def _stat_burst():
    b = "stat-goal-burst"
    html = (f'<article class="{b}">\n  <div class="{b}__head"><h3 class="{b}__label">New ARR, December</h3><span class="{b}__badge">Target hit</span></div>\n'
            f'  <p class="{b}__value"><span class="{b}__p {b}__p--off">$184k <span class="{b}__of">of $200k target, 92%</span></span>'
            f'<span class="{b}__p {b}__p--on">$212k <span class="{b}__of">of $200k target, 106%</span></span></p>\n'
            f'  <span class="{b}__track" aria-hidden="true"><span class="{b}__bar"></span></span>\n'
            f'  <label class="{b}__opt"><input class="{b}__input" type="checkbox"><span class="{b}__box">{TICK.format(b=b)}</span>Include expansion revenue</label>\n</article>')
    css = f'''.{b} {{ box-sizing: border-box; width: 100%; max-width: 320px; padding: 16px; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #fff); color: var(--fg, #111318); font-size: 13px; line-height: 18px; }}
.{b}__head {{ display: flex; align-items: center; justify-content: space-between; gap: 8px; min-height: 22px; }}
.{b}__label {{ margin: 0; color: var(--muted, #666e7b); font-size: 13px; font-weight: 500; }}
.{b}__badge {{ position: relative; display: none; height: 22px; padding: 0 8px; border-radius: 999px; background: color-mix(in srgb, var(--success, #067647) 12%, var(--bg, #fff)); color: var(--success, #067647); font-size: 12px; font-weight: 600; line-height: 22px; }}
.{b}__badge::after {{ content: ""; position: absolute; left: 50%; top: 50%; width: 4px; height: 4px; margin: -2px 0 0 -2px; border-radius: 50%; opacity: 0; pointer-events: none; }}
.{b}__value {{ margin: 8px 0 10px; font-size: 30px; font-weight: 700; line-height: 1.1; font-variant-numeric: tabular-nums; transform-origin: left; }}
.{b}__of {{ display: block; margin-top: 2px; color: var(--muted, #666e7b); font-size: 13px; font-weight: 400; }}
.{b}__p--on {{ display: none; }}
.{b}__track {{ display: block; height: 8px; overflow: hidden; border-radius: 999px; background: var(--line, #e5e7eb); }}
.{b}__bar {{ display: block; height: 100%; border-radius: inherit; background: var(--accent, #2f62e8); transform-origin: left; scale: .92 1; transition: scale .45s {EASE}, background-color .2s; }}
.{b}__opt {{ position: relative; display: inline-flex; align-items: center; gap: 8px; margin-top: 14px; cursor: pointer; }}
.{b}__opt:hover .{b}__box {{ border-color: var(--accent, #2f62e8); }}
.{b}__opt:has(:disabled) {{ color: var(--muted, #666e7b); cursor: not-allowed; }}
{_box(b)}
.{b}:has(.{b}__input:checked) .{b}__p--off {{ display: none; }}
.{b}:has(.{b}__input:checked) .{b}__p--on {{ display: inline; }}
.{b}:has(.{b}__input:checked) .{b}__value {{ animation: {b}-pop .45s .3s {EASE}; }}
.{b}:has(.{b}__input:checked) .{b}__bar {{ scale: 1 1; background: var(--success, #067647); }}
.{b}:has(.{b}__input:checked) .{b}__badge {{ display: inline-block; animation: {b}-pop .4s .4s {EASE} both; }}
.{b}:has(.{b}__input:checked) .{b}__badge::after {{ animation: {b}-spark .6s .45s ease-out; }}
@keyframes {b}-pop {{ 0% {{ scale: .8; }} 55% {{ scale: 1.08; }} 100% {{ scale: 1; }} }}
@keyframes {b}-spark {{ 0% {{ opacity: 1; box-shadow: {_sparks(0, c1="var(--success, #067647)")}; }} 100% {{ opacity: 0; box-shadow: {_sparks(46, 22, c1="var(--success, #067647)")}; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__bar, .{b}__box, .{b}__path, .{b}__input:checked + .{b}__box .{b}__path {{ transition: none; }} .{b}:has(.{b}__input:checked) .{b}__value, .{b}:has(.{b}__input:checked) .{b}__badge, .{b}:has(.{b}__input:checked) .{b}__badge::after {{ animation: none; }} }}'''
    return dict(id="goal-burst", name="Goal burst", family="Creative", tags=["motion", "playful", "sparks", "goal"], html=html, css=css,
                note="Sparks only fly when the figure crosses its target: here, ticking Include expansion revenue takes December past $200k, the bar fills green, the number pops and Target hit bursts in. Below target it stays quiet.")


CREATIVE = {
    "table": [_table_arriving(), _table_water(), _table_paid()],
    "list": [_list_water(), _list_finish(), _list_arrivals()],
    "tree": [_tree_unfold(), _tree_water(), _tree_branch()],
    "kanban": [_kb_done(), _kb_lift(), _kb_limit()],
    "calendar": [_cal_water(), _cal_booking(), _cal_load()],
    "timeline": [_tl_water(), _tl_rail(), _tl_resolve()],
    "stepper": [_step_water(), _step_jelly(), _step_burst()],
    "stat": [_stat_odometer(), _stat_liquid(), _stat_burst()],
}
