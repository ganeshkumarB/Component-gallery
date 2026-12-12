"""Calendars, covered end to end. The anatomy, the looks, the panel controls, every state and the edge cases live in
styles/_calendar_model.py; tools/build.py renders them into the complete component page. STYLES keeps the default
of each look (for counts and styles.css)."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_calendar_model", _P(__file__).with_name("_calendar_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    slug="calendar",
    name="Calendars",
    short="Calendars",
    prefix="cal",
    blurb="Calendars covered end to end: a month grid and a week of time slots, busy days, overlaps, multi-day events, an agenda on narrow screens and real arrow keys.",
    families=MODEL.FAMILIES,
)

LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "calendar"],
         html=MODEL.render(L, MODEL.compose(None, None, [p["id"] for p in MODEL.PARTS if p.get("on")]), L["id"]),
         css=MODEL.look_css(L), note=L["note"], look=True, wide=True)
    for L in MODEL.LOOKS
]

PATTERNS = []

STYLES = LOOK_STYLES + PATTERNS
