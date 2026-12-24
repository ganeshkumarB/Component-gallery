"""Ticket cards, covered end to end. The anatomy, the six looks, every state and the edge cases live in
styles/_ticket_model.py; tools/build.py renders them into the complete component page. STYLES keeps the default of
each look (for counts and styles.css) plus the one-job patterns below, which are hand-built and copied as they are.
CSS only: a ticket is an <article> with its date in a <time> and its facts in a <dl>. The bars and dots are drawn
decoration that no scanner reads; the reference beside them is always text. Every event, venue, carrier, shop,
person and reference in the samples is invented."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_ticket_model", _P(__file__).with_name("_ticket_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    roomy=True,  # the page shows two styles to a row: a ticket with its stub is wider than a tile
    slug="ticket",
    name="Ticket cards",
    short="Tickets",
    prefix="tkt",
    blurb="A ticket or pass to show at the door: what it is for, when, where, the seat and holder, and a stub with the reference as text.",
    families=MODEL.FAMILIES + ["Pattern"],
)

LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "ticket", "pass", "stub"],
         html=MODEL.render(L, {}, f"tkt-{L['id']}"), css=MODEL.look_css(L), note=L["note"], look=True)
    for L in MODEL.LOOKS
]

_MONO = MODEL._MONO
_HIDE = "position: absolute; width: 1px; height: 1px; margin: -1px; padding: 0; overflow: hidden; clip-path: inset(50%); white-space: nowrap; border: 0;"
_RING = "outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px;"
_TEAR = "color-mix(in srgb, var(--fg, #111318) 34%, transparent)"
_KICKER = "margin: 0; color: var(--muted, #666e7b); font-size: 12px; font-weight: 600; line-height: 16px; letter-spacing: .04em; text-transform: uppercase;"
_LABEL = "font-size: 11px; font-weight: 600; line-height: 14px; letter-spacing: .04em; text-transform: uppercase;"
_CODE = f"font-family: {_MONO}; font-weight: 600; letter-spacing: .04em; font-variant-numeric: tabular-nums; overflow-wrap: anywhere; user-select: all;"
_BTN = ("display: inline-flex; align-items: center; justify-content: center; box-sizing: border-box; min-height: calc(40px * var(--density, 1)); padding: 0 14px; border: 1px solid transparent; "
        "border-radius: 8px; background: var(--accent, #2f62e8); color: var(--on-accent, #ffffff); font: inherit; font-size: 14px; font-weight: 600; line-height: 20px; cursor: pointer; "
        "transition: background-color .15s, border-color .15s;")
_BTN_HOVER = "background: color-mix(in srgb, var(--accent, #2f62e8) 86%, var(--fg, #111318));"


def _buttons(c, quiet=True):
    """The button rules every pattern shares: a filled main button, an outlined second one, hover, press and focus."""
    out = [f".{c}__btn {{ {_BTN} }}"]
    if quiet:
        out.append(f".{c}__btn--quiet {{ border-color: var(--muted, #666e7b); background: transparent; color: var(--fg, #111318); }}")
    out.append(f".{c}__btn:hover {{ {_BTN_HOVER} }}")
    if quiet:
        out.append(f".{c}__btn--quiet:hover {{ border-color: var(--fg, #111318); background: color-mix(in srgb, var(--fg, #111318) 8%, transparent); }}")
    out.append(f".{c}__btn:active {{ {_BTN_HOVER} transform: translateY(1px); }}")
    if quiet:
        out.append(f".{c}__btn--quiet:active {{ background: color-mix(in srgb, var(--fg, #111318) 14%, transparent); }}")
    out.append(f".{c}__btn:focus-visible {{ {_RING} }}")
    return "\n".join(out)


def _tail(c, forced, hide):
    """Touch size, reduced motion, print and forced colours, the same way in every pattern."""
    return (f"@media (pointer: coarse) {{ .{c}__btn {{ min-height: 44px; }} }}\n"
            f"@media (prefers-reduced-motion: reduce) {{ .{c}__btn {{ transition: none; }} .{c}__btn:active {{ transform: none; }} }}\n"
            f"@media print {{ .{c} {{ break-inside: avoid; -webkit-print-color-adjust: exact; print-color-adjust: exact; }} {hide} {{ display: none; }} }}\n"
            f"@media (forced-colors: active) {{ {forced} .{c}__btn {{ border-color: ButtonText; }} .{c}__btn:focus-visible {{ outline-color: Highlight; }} }}")


# ------------------------------------------------------------------ patterns
c = "tkt-event"
PATTERNS = [dict(
    id="event",
    name="Event ticket, date block",
    family="Pattern",
    tags=["event", "festival", "date", "admission"],
    wide=True,
    html=f'''<article class="{c}">
  <p class="{c}__day"><time class="{c}__date" datetime="2027-08-21"><span class="{c}__dow">Sat</span> <span class="{c}__num">21</span> <span class="{c}__mon">Aug 2027</span></time></p>
  <div class="{c}__main">
    <p class="{c}__kicker">Day ticket · General admission</p>
    <h3 class="{c}__title">Low Tide Festival</h3>
    <p class="{c}__meta">Gates open <time datetime="2027-08-21T12:00+01:00">12:00</time>, Port Linden time · Saltmarsh Fields</p>
    <p class="{c}__meta">Holder <b class="{c}__holder">Maya Lindqvist</b></p>
    <div class="{c}__actions"><button class="{c}__btn" type="button">Add to wallet</button><button class="{c}__btn {c}__btn--quiet" type="button">Download</button></div>
  </div>
  <div class="{c}__stub">{MODEL.ART["grid"].replace("{c}", c)}<p class="{c}__ref"><span class="{c}__label">Booking reference</span><bdi class="{c}__code" translate="no">LT27-9F3C</bdi></p></div>
</article>''',
    css=f'''.{c} {{ --_k: var(--density, 1); container-type: inline-size; display: grid; grid-template-columns: auto minmax(0, 1fr) auto; box-sizing: border-box; width: 520px; max-width: 100%; overflow: hidden; border: 1px solid var(--line, #e5e7eb); border-radius: 14px; background-color: var(--bg, #ffffff); color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}
.{c}__day {{ display: grid; place-items: center; margin: 0; padding: calc(14px * var(--_k)); background-color: color-mix(in srgb, var(--accent, #2f62e8) 10%, var(--bg, #ffffff)); color: color-mix(in srgb, var(--accent, #2f62e8) 78%, var(--fg, #111318)); }}
.{c}__date {{ display: grid; justify-items: center; }}
.{c}__dow, .{c}__mon {{ font-size: 12px; font-weight: 600; line-height: 16px; letter-spacing: .04em; text-transform: uppercase; white-space: nowrap; }}
.{c}__num {{ font-size: 32px; font-weight: 700; line-height: 38px; font-variant-numeric: tabular-nums; }}
.{c}__main {{ display: grid; align-content: start; gap: calc(6px * var(--_k)); min-width: 0; padding: calc(18px * var(--_k)); }}
.{c}__kicker {{ {_KICKER} }}
.{c}__title {{ margin: 0; font-size: 20px; font-weight: 600; line-height: 1.25; letter-spacing: -.01em; overflow-wrap: anywhere; }}
.{c}__meta {{ margin: 0; color: var(--muted, #666e7b); font-size: 13px; }}
.{c}__holder {{ color: var(--fg, #111318); font-weight: 600; }}
.{c}__actions {{ display: flex; flex-wrap: wrap; gap: 8px; margin-block-start: calc(8px * var(--_k)); }}
{_buttons(c)}
.{c}__stub {{ grid-column: 1 / -1; display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px 16px; padding: calc(14px * var(--_k)) calc(18px * var(--_k)); border-block-start: 1.5px dashed {_TEAR}; }}
.{c}__art {{ flex: none; display: block; }}
.{c}__ref {{ display: grid; gap: 2px; min-width: 0; margin: 0; }}
.{c}__label {{ color: var(--muted, #666e7b); {_LABEL} }}
.{c}__code {{ font-size: 15px; {_CODE} }}
@container (min-width: 460px) {{ .{c}__stub {{ grid-column: 3; grid-row: 1; flex-direction: column; flex-wrap: nowrap; align-items: flex-start; justify-content: center; border-block-start: 0; border-inline-start: 1.5px dashed {_TEAR}; }} }}
{_tail(c, f".{c}, .{c}__stub {{ border-color: CanvasText; }} .{c}__day {{ border-inline-end: 1px solid CanvasText; }}", f".{c}__actions")}''',
    note="The date leads, in a tinted block at the start: the day in large numerals inside one <time>, so it is read as “Sat 21 Aug 2027”. The stub sits at the end from 460px of container width and under the ticket below that. The dots are drawn decoration; the reference is text.",
)]

c = "tkt-boarding"
_FACTS = [("Passenger", "Maya Lindqvist"), ("Boarding", '<time datetime="2027-07-03T08:10+01:00">08:10</time>'), ("Gate", "B4"), ("Seat", "14C")]
PATTERNS.append(dict(
    id="boarding",
    name="Boarding pass",
    family="Pattern",
    tags=["boarding", "flight", "travel", "gate"],
    wide=True,
    html=f'''<article class="{c}">
  <div class="{c}__main">
    <p class="{c}__kicker">Boarding pass · Fernway Air, flight 204</p>
    <h3 class="{c}__route"><span class="{c}__city">Port Linden</span><span class="{c}__to"><span class="{c}__sr">to</span></span><span class="{c}__city">Sant Aurel</span></h3>
    <p class="{c}__times"><span class="{c}__leg">Departs <time datetime="2027-07-03T08:40+01:00">Sat 3 Jul 2027, 08:40</time>, Port Linden time</span><span class="{c}__leg">Arrives <time datetime="2027-07-03T11:05+02:00">11:05</time>, Sant Aurel time</span></p>
    <dl class="{c}__facts">
''' + "\n".join("      " + "".join(f'<div class="{c}__fact"><dt class="{c}__term">{k}</dt><dd class="{c}__value">{v}</dd></div>' for k, v in _FACTS[i:i + 2]) for i in (0, 2)) + f'''
    </dl>
  </div>
  <div class="{c}__stub">{MODEL.ART["bars"].replace("{c}", c)}<p class="{c}__ref"><span class="{c}__label">Booking reference</span><bdi class="{c}__code" translate="no">FW4-K7QD2M</bdi></p><button class="{c}__btn" type="button">Add to wallet</button></div>
</article>''',
    css=f'''.{c} {{ --_k: var(--density, 1); container-type: inline-size; position: relative; display: grid; grid-template-columns: minmax(0, 1fr) auto; box-sizing: border-box; width: 560px; max-width: 100%; overflow: hidden; border: 1px solid var(--line, #e5e7eb); border-radius: 14px; background-color: var(--bg, #ffffff); color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}
.{c}__main {{ grid-column: 1 / -1; display: grid; align-content: start; gap: calc(12px * var(--_k)); min-width: 0; padding: calc(20px * var(--_k)); }}
.{c}__kicker {{ {_KICKER} }}
.{c}__route {{ display: flex; flex-wrap: wrap; align-items: center; gap: 4px 12px; margin: 0; font-size: 24px; font-weight: 700; line-height: 30px; letter-spacing: -.01em; }}
.{c}__to {{ flex: 1 1 32px; max-width: 96px; border-block-start: 2px dotted {_TEAR}; }}
.{c}__times {{ display: grid; gap: 2px; margin: 0; color: var(--muted, #666e7b); font-size: 13px; }}
.{c}__leg time {{ color: var(--fg, #111318); font-weight: 600; font-variant-numeric: tabular-nums; }}
.{c}__facts {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 76px), 1fr)); gap: calc(10px * var(--_k)) calc(16px * var(--_k)); margin: 0; padding-block-start: calc(12px * var(--_k)); border-block-start: 1px solid var(--line, #e5e7eb); }}
.{c}__fact {{ display: grid; align-content: start; gap: 2px; min-width: 0; }}
.{c}__term {{ color: var(--muted, #666e7b); font-size: 12px; line-height: 16px; }}
.{c}__value {{ margin: 0; font-size: 15px; font-weight: 600; font-variant-numeric: tabular-nums; overflow-wrap: anywhere; }}
.{c}__stub {{ grid-column: 1 / -1; display: flex; flex-wrap: wrap; align-items: center; gap: calc(12px * var(--_k)) 16px; padding: calc(16px * var(--_k)) calc(20px * var(--_k)); border-block-start: 1.5px dashed {_TEAR}; background-color: var(--bg-2, #f4f5f7); }}
.{c}__art {{ flex: none; display: block; inline-size: min(100%, 120px); block-size: 40px; }}
.{c}__ref {{ flex: 1 1 120px; display: grid; gap: 2px; min-width: 0; margin: 0; }}
.{c}__label {{ color: color-mix(in srgb, var(--fg, #111318) 72%, var(--bg-2, #f4f5f7)); {_LABEL} }}
.{c}__code {{ font-size: 15px; {_CODE} }}
{_buttons(c, quiet=False)}
.{c}__sr {{ {_HIDE} }}
@container (min-width: 480px) {{ .{c}__main {{ grid-column: 1; }} .{c}__stub {{ grid-column: 2; flex-direction: column; flex-wrap: nowrap; align-items: stretch; justify-content: center; inline-size: calc(176px * var(--_k)); border-block-start: 0; border-inline-start: 1.5px dashed {_TEAR}; }} .{c}__art {{ inline-size: 100%; }} .{c}__ref {{ flex: none; }} }}
{_tail(c, f".{c}, .{c}__stub, .{c}__facts, .{c}__to {{ border-color: CanvasText; }}", f".{c}__btn")}''',
    note="Two cities in large type with a dotted line between them, read as “Port Linden to Sant Aurel”. Departure and arrival each say whose time they are, and boarding time, gate and seat are a <dl>. The stub holds the drawn bars, the reference as text and one button; it moves under the pass below 480px of container width.",
))

c = "tkt-cinema"
_SEATS = [("F7", "Adult · Maya Lindqvist", "LH52-F7KD"), ("F8", "Adult · Daniel Okoye", "LH52-F8QM"), ("F9", "Child · Noor Okoye", "LH52-F9TX")]
_DOTS = MODEL.ART["grid"].replace("{c}", c).replace('width="56" height="56"', 'width="40" height="40"')
PATTERNS.append(dict(
    id="cinema",
    name="Cinema tickets, group",
    family="Pattern",
    tags=["cinema", "group", "seats", "list"],
    html=f'''<div class="{c}">
  <p class="{c}__kicker">Cinema · 3 tickets</p>
  <h3 class="{c}__title">The Long Harvest</h3>
  <p class="{c}__when"><time datetime="2027-05-14T20:15+01:00">Fri 14 May 2027 · 20:15</time> · Screen 3, Lantern Picturehouse</p>
  <ul class="{c}__list" role="list" aria-label="Tickets">
''' + "\n".join(f'    <li class="{c}__ticket"><h4 class="{c}__seat">Seat {s}</h4><p class="{c}__who">{w}</p>'
                 f'<p class="{c}__ref"><span class="{c}__label">Ticket code</span><bdi class="{c}__code" translate="no">{r}</bdi></p>{_DOTS}</li>' for s, w, r in _SEATS) + f'''
  </ul>
  <button class="{c}__btn" type="button">Download all 3 tickets</button>
</div>''',
    css=f'''.{c} {{ --_k: var(--density, 1); container-type: inline-size; display: grid; justify-items: start; gap: calc(6px * var(--_k)); box-sizing: border-box; width: 440px; max-width: 100%; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}
.{c}__kicker {{ {_KICKER} }}
.{c}__title {{ margin: 0; font-size: 20px; font-weight: 600; line-height: 1.25; letter-spacing: -.01em; overflow-wrap: anywhere; }}
.{c}__when {{ margin: 0; color: var(--muted, #666e7b); font-size: 13px; }}
.{c}__when time {{ color: var(--fg, #111318); font-weight: 600; font-variant-numeric: tabular-nums; }}
.{c}__list {{ justify-self: stretch; display: grid; gap: calc(8px * var(--_k)); margin: calc(8px * var(--_k)) 0; padding: 0; list-style: none; }}
.{c}__ticket {{ display: grid; grid-template-columns: minmax(0, 1fr) auto; align-items: center; gap: 0 calc(14px * var(--_k)); padding: calc(12px * var(--_k)) calc(16px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background-color: var(--bg, #ffffff); }}
.{c}__seat {{ margin: 0; font-size: 17px; font-weight: 700; line-height: 24px; font-variant-numeric: tabular-nums; }}
.{c}__who {{ grid-column: 1; margin: 0; color: var(--muted, #666e7b); font-size: 13px; overflow-wrap: anywhere; }}
.{c}__ref {{ grid-column: 1 / -1; display: flex; flex-wrap: wrap; align-items: baseline; justify-content: space-between; gap: 2px 12px; min-width: 0; margin: calc(10px * var(--_k)) 0 0; padding-block-start: calc(10px * var(--_k)); border-block-start: 1.5px dashed {_TEAR}; }}
.{c}__label {{ color: var(--muted, #666e7b); {_LABEL} }}
.{c}__code {{ font-size: 14px; {_CODE} }}
.{c}__art {{ grid-column: 2; grid-row: 1 / span 2; display: block; }}
{_buttons(c, quiet=False)}
@container (min-width: 400px) {{ .{c}__ticket {{ grid-template-columns: minmax(0, 1fr) auto auto; }} .{c}__ref {{ grid-column: 2; grid-row: 1 / span 2; align-self: stretch; display: grid; align-content: center; margin: 0; padding-block-start: 0; padding-inline-start: calc(14px * var(--_k)); border-block-start: 0; border-inline-start: 1.5px dashed {_TEAR}; }} .{c}__art {{ grid-column: 3; }} }}
{_tail(c, f".{c}__ticket, .{c}__ref {{ border-color: CanvasText; }}", f".{c}__btn")}''',
    note="One booking, three seats: the film, time and screen are said once, then a list with one strip per ticket. Each strip is headed by its seat, so a screen reader moves from “Seat F7” to “Seat F8”, and each has its own code as text beside the drawn dots. One button downloads them all.",
))

c = "tkt-voucher"
PATTERNS.append(dict(
    id="voucher",
    name="Voucher with expiry",
    family="Pattern",
    tags=["voucher", "gift", "expiry", "code"],
    html=f'''<article class="{c}">
  <div class="{c}__main">
    <p class="{c}__kicker">Gift voucher · Juniper Row Books</p>
    <h3 class="{c}__title">€40.00 to spend</h3>
    <p class="{c}__to">For Maya Lindqvist, from Daniel Okoye</p>
    <p class="{c}__valid"><svg class="{c}__ico" aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg><span>Valid until <time datetime="2027-12-31">Fri 31 Dec 2027</time>, in shops and online</span></p>
  </div>
  <div class="{c}__stub">
    <p class="{c}__ref"><span class="{c}__label">Voucher code</span><bdi class="{c}__code" translate="no">GV-8H2K-QM4T</bdi></p>
    <button class="{c}__btn" type="button">Add to wallet</button>
  </div>
</article>''',
    css=f'''.{c} {{ --_k: var(--density, 1); display: grid; box-sizing: border-box; width: 340px; max-width: 100%; border: 1.5px dashed color-mix(in srgb, var(--fg, #111318) 50%, transparent); border-radius: 14px; background-color: var(--bg, #ffffff); color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}
.{c}__main {{ display: grid; gap: calc(6px * var(--_k)); min-width: 0; padding: calc(20px * var(--_k)); }}
.{c}__kicker {{ {_KICKER} }}
.{c}__title {{ margin: 0; font-size: 28px; font-weight: 700; line-height: 34px; letter-spacing: -.02em; font-variant-numeric: tabular-nums; overflow-wrap: anywhere; }}
.{c}__to {{ margin: 0; color: var(--muted, #666e7b); font-size: 13px; overflow-wrap: anywhere; }}
.{c}__valid {{ display: flex; align-items: flex-start; gap: 8px; margin: calc(6px * var(--_k)) 0 0; font-size: 13px; }}
.{c}__ico {{ flex: none; margin-block-start: 2px; color: var(--muted, #666e7b); }}
.{c}__valid time {{ font-weight: 600; font-variant-numeric: tabular-nums; }}
.{c}__stub {{ display: grid; gap: calc(12px * var(--_k)); padding: calc(16px * var(--_k)) calc(20px * var(--_k)) calc(20px * var(--_k)); border-block-start: 1px solid var(--line, #e5e7eb); }}
.{c}__ref {{ display: grid; gap: 6px; min-width: 0; margin: 0; }}
.{c}__label {{ color: var(--muted, #666e7b); {_LABEL} }}
.{c}__code {{ padding: calc(10px * var(--_k)) 12px; border-radius: 8px; background-color: var(--bg-2, #f4f5f7); color: var(--fg, #111318); font-size: 18px; line-height: 24px; text-align: center; {_CODE} }}
{_buttons(c, quiet=False)}
{_tail(c, f".{c} {{ border-color: CanvasText; }} .{c}__stub {{ border-color: CanvasText; }} .{c}__code {{ border: 1px solid CanvasText; }}", f".{c}__btn")}''',
    note="A coupon with a dashed edge: the value in large numerals, who it is for, and the last day it can be used written out in a <time>, with no countdown. There is no drawn code at all: the voucher code is large text on its own well, selected in one click.",
))
del c

STYLES = LOOK_STYLES + PATTERNS
