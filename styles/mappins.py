"""Map pins, covered end to end. The anatomy, the six looks, every state and the edge cases live in
styles/_mappins_model.py; tools/build.py renders them into the complete component page. STYLES keeps the default of
each look (for counts and styles.css) plus the one-job patterns below. The patterns are the same anatomy with their own
skin, their own places and their own words, so mappins.js drives them without a line of extra script: a store finder
with a search field, places to stay with prices, a delivery round in order and a company's offices.

What is offered is what sits on a map, not a map: the drawing under the pins is invented and stands in for your own.
Without mappins.js every pin is a link to its entry in the list, and the list has everything. The script turns pins into
buttons with one place card. Every shop, stay, street, price and town is invented."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_mappins_model", _P(__file__).with_name("_mappins_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    roomy=True,  # the page shows two styles to a row: a map with its list is wider than a tile
    slug="mappins",
    name="Map pins",
    short="Map pins",
    prefix="pin",
    blurb="Pins, clusters and a place card for the map you already have, with the same places beside it as a list that works on its own.",
    families=MODEL.FAMILIES + ["Pattern"],
)

_ON = [p["id"] for p in MODEL.PARTS if p.get("on")]
LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "map", "pins", "locations", "markers"],
         html=MODEL.render(L, MODEL.compose(None, None, _ON), f"mappins-{L['id']}"),
         css=MODEL.look_css(L), note=L["note"], look=True)
    for L in MODEL.LOOKS
]

PATTERNS = []


def _pattern(pid, face, art, m, root, rules, ol=False):
    """A pattern is the model's anatomy with its own skin: (html, css) for the pseudo-look pid."""
    L = dict(id=pid, face=face, art=art, root=root, rules=rules, ol=ol)
    return MODEL.render(L, {**MODEL.compose(None, None, _ON), **m}, f"mappins-{pid}"), MODEL.look_css(L)


def _places(rows):
    """(key, name, tag, address, status, kind, x, y) → a place."""
    return [dict(zip(("key", "name", "tag", "addr", "status", "kind", "x", "y"), r)) for r in rows]


# ------------------------------------------------------------------ a store finder: a search field over the map, distances in the list, one framed panel
_html, _css = _pattern(
    "finder", "drop", "river",
    dict(title="Find a store", map_label="Map of stores near Mill Lane", list_label="Stores near Mill Lane", base="/stores/", go="View store",
         find=dict(label="Town or postcode", value="Mill Lane", button="Search", action="/stores"),
         places=_places([("arcade", "Station Arcade", "Arcade", "Platform Way, 0.4 km", "Open until 20:00", "open", 46, 54), ("bridge", "Bridge Street", "Bridge", "12 Bridge Street, 0.9 km", "Open until 18:00", "open", 58, 84),
                         ("gate", "North Gate", "North Gate", "2 Gate Road, 1.2 km", "Closed today", "closed", 68, 26), ("dock", "Dock Street", "Dock", "4 Dock Street, 1.6 km", "Open until 18:00", "open", 17, 70)])),
    "--_w: 560px; --_h: 320px; --_mr: 0px; --_rise: 50px; --_fall: 10px; --_pick: var(--fg, #111318); --_pickh: var(--accent, #2f62e8); gap: 0; border: 1px solid var(--line, #e5e7eb); border-radius: 16px; background: var(--_bg); overflow: clip;",
    [".{c}__title { padding: 16px 16px 0; } .{c}__find { display: flex; align-items: flex-end; gap: 8px; padding: 12px 16px 16px; } .{c}__field { flex: 1 1 0; display: grid; gap: 6px; min-width: 0; font-size: 13px; font-weight: 500; line-height: 18px; }",
     ".{c}__input { box-sizing: border-box; width: 100%; min-width: 0; height: 40px; margin: 0; padding: 0 12px; border: 1px solid var(--muted, #666e7b); border-radius: 8px; background: transparent; color: var(--_fg); font: inherit; font-size: 15px; font-weight: 400; } .{c}__input:focus-visible { " + MODEL.FOCUS + " }",
     ".{c}__find .{c}__button { min-height: 40px; border-color: transparent; background: var(--accent, #2f62e8); color: var(--on-accent, #ffffff); } .{c}__find .{c}__button:hover { background: color-mix(in srgb, var(--accent, #2f62e8) 86%, var(--fg, #111318)); }",
     ".{c}__side { padding: 0 16px 6px; } .{c}__list { margin-block-start: -1px; } @container (max-width: 419.98px) { .{c}__card { margin-inline: 12px; } }",
     "@media (pointer: coarse) { .{c}__input, .{c}__find .{c}__button { height: 44px; min-height: 44px; } }",
     "@media (forced-colors: active) { .{c} { border-color: CanvasText; } .{c}__find .{c}__button { border-color: ButtonText; background: Canvas; color: CanvasText; } }"])
PATTERNS.append(dict(
    id="finder", name="Store finder", family="Pattern", tags=["store finder", "shops", "search", "distance"],
    html=_html, css=_css,
    note="A search field, the map and the nearest stores in one framed panel. The field is a plain GET form, so a search has its own address and works without the script. The list is in order of distance, and the distance is text beside the street.",
))

# ------------------------------------------------------------------ places to stay: the price is the pin
_html, _css = _pattern(
    "stays", "label", "coast",
    dict(title="Stays, 12 to 14 March", map_label="Map of stays", list_label="Stays", base="/stays/", go="View stay", show="Show {name} on the map",
         words=dict(free="available", full="full"), off=["full"],
         places=_places([("loft", "Garden Loft", "£96", "Garden Row, sleeps 2", "£96 a night", "free", 27, 30), ("bakery", "The Old Bakery", "£118", "Market Square, sleeps 4", "£118 a night", "free", 46, 54),
                         ("quay", "Quay Rooms", "£74", "Dock Street, sleeps 2", "£74 a night", "free", 17, 70), ("terrace", "North Terrace", "£142", "Gate Road, sleeps 5", "Full on these dates", "full", 68, 26),
                         ("mill", "Mill Cottage", "£105", "Mill Lane, sleeps 3", "£105 a night", "free", 58, 84), ("cabin", "Station Cabin", "£62", "Platform Way, sleeps 1", "£62 a night", "free", 84, 60)])),
    "--_w: 560px; --_h: 360px; --_mr: 20px; --_rise: 50px; --_fall: 10px; --_rule: transparent;",
    [".{c}__face { padding: 0 12px; font-size: 14px; font-weight: 700; } .{c}__face::before { display: none; }",
     # full: a dashed edge and a struck price; the pin's name and the list say it in words
     ".{c}__pin--off .{c}__face { border-style: dashed; color: var(--_mut); font-weight: 500; text-decoration: line-through; } .{c}__pin--off" + MODEL.ON + " .{c}__face { color: var(--_onsel); }",
     ".{c}__place { padding-block: 2px 8px; } .{c}__line { flex-direction: column-reverse; } .{c}__place .{c}__state { padding: 0; border-radius: 0; background: none; color: var(--_fg); font-size: 13px; font-weight: 600; } .{c}__place .{c}__state--off { color: var(--_mut); font-weight: 400; } .{c}__state::before { display: none; }"])
PATTERNS.append(dict(
    id="stays", name="Stays with prices", family="Pattern", tags=["stays", "prices", "travel", "booking"],
    html=_html, css=_css,
    note="The pin is the price, because that is what people compare first. A stay that is full keeps its place on the map with a dashed edge and a struck price, and says “Full on these dates” in the list. The pin's name holds all three: “Garden Loft, £96, available”.",
))

# ------------------------------------------------------------------ a delivery round: numbered stops, the line between them, and the next stop open
_html, _css = _pattern(
    "route", "number", "streets",
    dict(title="Round 7, six stops", map_label="Map of round 7", list_label="Stops in order", base="/rounds/7/", go="Open stop", route=True, open="market",
         words=dict(done="delivered", next="next", later="planned"), off=["done"], many="{n} stops", near="{n} stops near {near}",
         places=_places([("dock", "Harbour Kiosk", "1", "4 Dock Street", "Delivered 09:12", "done", 17, 70), ("row", "Garden Row", "2", "21 Garden Row", "Delivered 09:40", "done", 27, 30),
                         ("market", "Old Market", "3", "Market Square", "Next, about 10:05", "next", 46, 54), ("mill", "Mill Lane", "4", "8 Mill Lane", "Planned 10:30", "later", 58, 84),
                         ("arcade", "Station Arcade", "5", "Platform Way", "Planned 10:55", "later", 84, 60), ("gate", "North Gate", "6", "2 Gate Road", "Planned 11:20", "later", 68, 26)])),
    "--_w: 600px; --_h: 300px; --_rise: 22px; --_fall: 22px; --_pick: var(--fg, #111318); --_pickh: var(--fg-hover, #2a2d36); --_pin-on: var(--accent, #2f62e8); --_rule: transparent;",
    [".{c}__pin" + MODEL.ON + ', .{c}__place[aria-current="true"] { --_pick: var(--_pin-on); } .{c}__face, .{c}__key { border-radius: 50%; } .{c}__route { stroke: var(--_fg); stroke-width: 2.5px; stroke-dasharray: 7 5; }',
     # the same line runs down the list, from each number to the next
     ".{c}__place { align-items: flex-start; gap: 10px; padding-block: 2px 12px; } .{c}__key { flex: none; margin-block-start: 5px; border-color: var(--_pick); } .{c}__line { flex-direction: column; }",
     '.{c}__place:not(:last-child)::after { content: ""; position: absolute; inset-block: 37px -1px; inset-inline-start: 24px; border-inline-start: 2px dashed var(--_edge); }',
     "@container (min-width: 460px) { .{c}__body { grid-template-columns: minmax(0, 1.15fr) minmax(0, 1fr); align-items: start; gap: 20px; } .{c}__ground { height: 460px; } } @container (min-width: 420px) { .{c}__list { grid-template-columns: minmax(0, 1fr); } }"],
    ol=True)
PATTERNS.append(dict(
    id="route", name="Delivery stops", family="Pattern", tags=["delivery", "route", "stops", "order"],
    html=_html, css=_css,
    note="A round in order: numbers on the map, the same numbers down the list, and one dashed line through both. Delivered stops are hollow and say when; the next stop is open from the start. The line joins the stops, it is not a route by road: draw that with your own map.",
))

# ------------------------------------------------------------------ a company's offices: names on an outline of the region, addresses under it
_html, _css = _pattern(
    "offices", "label", "isles",
    dict(title="Our offices", map_label="Map of our offices", list_label="Our offices", base="/offices/", go="Plan a visit", words=dict(open="reception open", closed="reception closed"),
         places=_places([("ellerwick", "Ellerwick", "Ellerwick", "12 Foundry Lane, third floor", "Reception open until 18:00", "open", 35, 24), ("tarn", "Tarn Hollow", "Tarn Hollow", "The Boathouse, Lake Road", "Reception opens on Monday", "closed", 61, 38),
                         ("linden", "Port Linden", "Port Linden", "40 Customs Quay", "Reception open until 17:30", "open", 38, 70), ("marrow", "Marrowgate", "Marrowgate", "7 Chapel Street", "Reception open until 17:00", "open", 87, 74)])),
    "--_w: 560px; --_h: 320px; --_rise: 50px; --_fall: 10px; --_dot: var(--bg-2, #f4f5f7); --_sheet: var(--fg, #111318); --_edge: var(--fg, #111318); --_land: color-mix(in srgb, var(--fg, #111318) 16%, var(--bg-2, #f4f5f7)); --_water: var(--bg-2, #f4f5f7);",
    [".{c}__face { color: var(--bg-2, #f4f5f7); } .{c}__card { background: linear-gradient(var(--bg, #ffffff), var(--bg, #ffffff)) var(--bg-2, #f4f5f7); }",
     # an open label turns to the accent: the others are already the page's ink
     ".{c}__plan { --_sel: var(--accent, #2f62e8); --_onsel: var(--on-accent, #ffffff); } .{c}__pin" + MODEL.ON + " .{c}__face { box-shadow: 0 0 0 2px var(--bg-2, #f4f5f7), 0 0 0 4px var(--accent, #2f62e8); }",
     ".{c}__line { flex-direction: column; }",
     "@media (forced-colors: active) { .{c} { --_dot: CanvasText; } .{c}__plan { --_sel: Highlight; --_onsel: HighlightText; } .{c}__face { color: CanvasText; } .{c}__card { background: Canvas; } .{c}__land { stroke: CanvasText; stroke-width: 1px; } }"])
PATTERNS.append(dict(
    id="offices", name="Office locations", family="Pattern", tags=["offices", "contact", "addresses", "region"],
    html=_html, css=_css,
    note="A few offices on the outline of a region, each named on the map in an ink label, with full addresses and reception hours underneath. The outline is drawn for the example: swap in the shape of your own country or region.",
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
