"""Seat pickers, covered end to end. The anatomy, the six looks, every state and the edge cases live in
styles/_seats_model.py; tools/build.py renders them into the complete component page. STYLES keeps the default of each
look (for counts and styles.css) plus the one-job patterns below. The patterns are the same anatomy with their own
skin, their own room and their own words, so seats.js drives them without a line of extra script: a cinema with two
price tiers, a flight cabin with extra-legroom rows, a workshop room with tables of four and one block of a stadium
with a Best available button.

Without seats.js every one of them is a working form: each free seat is a native checkbox named in full, a taken seat
is a disabled checkbox, and Continue posts the ticked values. The script adds the limit, the live summary, arrow keys
with one Tab stop and the ug:seats event. Every venue, event, route and price is invented."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_seats_model", _P(__file__).with_name("_seats_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    roomy=True,  # the page shows two styles to a row: a seat map is wider than a tile
    slug="seats",
    name="Seat pickers",
    short="Seats",
    prefix="seat",
    blurb="Seat maps that are real forms: every seat a named checkbox, status drawn as a shape as well as a colour, a limit that says so, and a live total beside Continue.",
    families=MODEL.FAMILIES + ["Pattern"],
)

_ON = [p["id"] for p in MODEL.PARTS if p.get("on")]
LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "seats", "seat map", "booking", "checkbox"],
         html=MODEL.render(L, MODEL.compose(None, None, _ON), f"seats-{L['id']}"),
         css=MODEL.look_css(L), note=L["note"], look=True)
    for L in MODEL.LOOKS
]

PATTERNS = []


def _pattern(pid, m, root, rules, fit=True):
    """A pattern is the model's anatomy with its own skin: (html, css) for the pseudo-look pid."""
    L = dict(id=pid, root=root, rules=rules, fit=fit)
    return MODEL.render(L, {**MODEL.compose(None, None, _ON), **m}, f"seats-{pid}"), MODEL.look_css(L)


def _rows(spec):
    """[("ABCDE", "ss_ssssss_ss"), ("FG", "pp_pppppp_pp")] → one row per letter (or per number in a list)."""
    return [dict(row=r, cells=cells) for rows, cells in spec for r in rows]


# ------------------------------------------------------------------ a cinema screen with two prices: the back rows cost more and are tinted as well as marked
c = "seat-cinema"
_html, _css = _pattern(
    "cinema", dict(sub="Screen 3 · Sat 20 Mar, 20:15", max=6,
                   rows=_rows([("ABCDE", "ss_ssssss_ss"), ("FG", "pp_pppppp_pp")]),
                   tiers=[dict(key="s", name="standard", label="Standard", price=1200), dict(key="p", name="premium", label="Premium", price=1600)],
                   taken=["B5", "B6", "C3", "C4", "D7", "D8", "D9", "E1", "E2", "F3", "F4", "G9", "G10"], access=["A1", "A10"], picked=["F5", "F6"]),
    "--_w: 460px; --_r: 7px; " + MODEL.ACCENT_BTN + "padding: calc(18px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 16px; background: var(--_bg);",
    [".{c}__seat--t2 .{c}__mark, .{c}__key .{c}__mark--t2 { background: color-mix(in srgb, var(--accent, #2f62e8) 12%, var(--_bg)); }",
     "@media (forced-colors: active) { .{c} { border-color: CanvasText; } }"])
PATTERNS.append(dict(
    id="cinema", name="Cinema, two prices", family="Pattern", tags=["cinema", "price tiers", "premium", "seat map"],
    html=_html, css=_css,
    note="A screen with two prices. Premium rows have a heavier base and a light tint, the key lists both tiers with their prices, and each seat's name says its tier and price, so the total in the summary is never a surprise. The limit here is six.",
))

# ------------------------------------------------------------------ a flight cabin: numbered rows, lettered seats, and legroom drawn as room before the row
c = "seat-flight"
_html, _css = _pattern(
    "flight", dict(sub="Port Linden to Castellane · 2 passengers", front="Front", map_label="Cabin map", max=2, labels="ABCDEF",
                   hint="Choose {max} seats, one for each passenger.",
                   rows=_rows([(["10", "11"], "sss_sss"), (["12", "13"], "eee_eee"), (["14", "15", "16"], "sss_sss")]),
                   tiers=[dict(key="s", name="standard", label="Standard", price=800), dict(key="e", name="extra legroom", label="Extra legroom", price=2200)],
                   taken=["10A", "10B", "11D", "12F", "13A", "13B", "13C", "14C", "14D", "15A", "16E", "16F"], access=[], picked=["12A"]),
    "--_w: 340px; --_rg: 6px; " + MODEL.ACCENT_BTN,
    MODEL.HULL + [".{c}__row:has(.{c}__seat--t2) { margin-block-start: calc(10px * var(--_k)); }"])
PATTERNS.append(dict(
    id="flight", name="Flight cabin", family="Pattern", tags=["flight", "aircraft", "extra legroom", "cabin"],
    html=_html, css=_css,
    note="An aircraft cabin: rows are numbered and seats lettered (labels=\"ABCDEF\" in the model), so a seat is 12A and is named “Row 12, seat A, extra legroom, £22.00”. Extra-legroom rows are a tier with a heavier base and real room in front of them. The limit is the number of passengers.",
))

# ------------------------------------------------------------------ a workshop room: tables of four, free places, no prices anywhere
c = "seat-workshop"
_html, _css = _pattern(
    "workshop", dict(title="Pick your places", sub="Prototyping workshop · Thu 8 Apr, 10:00", front="Whiteboard", map_label="Room plan", max=3, book="Reserve",
                     hint="Choose up to {max} places.", limit="You can choose up to {max} places. Unselect one to choose another.",
                     rows=_rows([("ABCD", "ss_ss_ss")]), tiers=[dict(key="s", name="", label="Place", price=0)],
                     seat_name="Row {row}, seat {n}", k_free="Free",
                     s_none="No places chosen", s_count=[["one", "{n} place"], ["other", "{n} places"]], empty="Choose at least one place.",
                     taken=["A5", "A6", "B5", "B6", "C1", "C2", "D3"], access=["A1"], picked=["C5", "D5"]),
    "--_w: 360px; --_r: 50%; --_rg: 0px; --_gap: 8px;",
    [".{c}__front { width: 56%; padding: 5px 0; border: 1.5px solid var(--_edge); border-radius: 6px; } .{c}__gap { min-width: 16px; }",
     ".{c}__seat--access .{c}__mark, .{c}__key .{c}__mark--access { border-radius: 8px; }",
     # two rows share a line of tables: each table is drawn under a pair of seats in the first row of the two
     ".{c}__row:nth-of-type(odd) { margin-block-end: 16px; } .{c}__row:nth-of-type(even) { margin-block-end: calc(18px * var(--_k)); }",
     '.{c}__row:nth-of-type(odd) .{c}__seat:nth-of-type(odd)::after { content: ""; position: absolute; inset-block-start: calc(100% + 2px); inset-inline-start: calc(var(--_gap) / 2); width: calc(200% - var(--_gap)); height: 12px; '
     "border: 1px solid transparent; border-radius: 4px; background: color-mix(in srgb, var(--_fg) 16%, var(--_bg)); pointer-events: none; }",
     "@media (forced-colors: active) { .{c}__row:nth-of-type(odd) .{c}__seat:nth-of-type(odd)::after { border-color: CanvasText; } }"])
PATTERNS.append(dict(
    id="workshop", name="Workshop tables", family="Pattern", tags=["workshop", "classroom", "tables", "free"],
    html=_html, css=_css,
    note="A room of tables for four: two rows of round places face each other across each table, which is drawn with CSS under every pair. The places are free, so there are no prices in the names, the key or the summary (“2 places”), and the button says Reserve.",
))

# ------------------------------------------------------------------ one block of a stadium: short rows at the front, small seats, and Best available
c = "seat-stadium"
_html, _css = _pattern(
    "stadium", dict(title="Choose seats in block 114", sub="North stand · Sat 10 Apr, 15:00", front="Pitch", map_label="Seat map, block 114", max=6, best="Best available",
                    rows=_rows([("AB", "ssssssss"), ("CDEF", "ssssssssss")]), tiers=[dict(key="s", name="standard", label="Standard", price=3400)],
                    taken=["A1", "A2", "A5", "A6", "B3", "B4", "B5", "C1", "C2", "C7", "C8", "C9", "D4", "D5", "D6", "D10", "E1", "E2", "E3", "E8", "F5", "F6", "F7"],
                    access=[], picked=[]),
    "--_w: 440px; --_s: 32px; --_h: 36px; --_r: 5px; --_rg: 2px; padding: calc(18px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 16px; background: var(--_bg);",
    [".{c}__front { width: 100%; padding: 5px 0; border: 1px solid transparent; border-radius: 6px; background: color-mix(in srgb, var(--_fg) 8%, var(--_bg)); color: var(--_fg); }",
     ".{c}__mark { font-size: 10px; }",
     "@media (forced-colors: active) { .{c}, .{c}__front { border-color: CanvasText; } }"], fit=False)
PATTERNS.append(dict(
    id="stadium", name="Stadium block", family="Pattern", tags=["stadium", "arena", "best available", "scroll region"],
    html=_html, css=_css,
    note="One block of a stand: short rows at the front, small seats that still have a 36px target, and the map in a named region that scrolls sideways on a phone. Best available is hidden until seats.js runs and only fires ug:seats-best: your code picks the seats, ticks them and calls UGSeats.sync(form).",
))

STYLES = LOOK_STYLES + PATTERNS

# Curation (styles/_retired.py): styles that are dated, repeat another style's idea or belong to another component
# are taken off the page here. Their definitions stay above, so removing one line from the list brings one back.
import importlib.util as _ru
from pathlib import Path as _RP
_rs = _ru.spec_from_file_location("_retired", _RP(__file__).with_name("_retired.py"))
_retired = _ru.module_from_spec(_rs)
_rs.loader.exec_module(_retired)
STYLES = _retired.keep(COMPONENT["slug"], STYLES, globals().get("MODEL"), COMPONENT)
