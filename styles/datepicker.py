"""Date pickers, covered end to end. The anatomy, the looks, the panel controls, every state and the edge cases live in
styles/_datepicker_model.py; tools/build.py renders them into the complete component page. STYLES keeps the default
of each look (for counts and styles.css)."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_datepicker_model", _P(__file__).with_name("_datepicker_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    slug="datepicker",
    name="Date pickers",
    short="Date pickers",
    prefix="date",
    blurb="Date pickers covered end to end: a field you can type in, a calendar with one tab stop and real arrow keys, single dates and ranges, unavailable days, and two week starts.",
    families=MODEL.FAMILIES,
)

LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "datepicker"],
         html=MODEL.render(L, MODEL.compose(None, None, [p["id"] for p in MODEL.PARTS if p.get("on")]), L["id"]),
         show=MODEL.render(L, {**MODEL.compose(None, None, [p["id"] for p in MODEL.PARTS if p.get("on")]), **MODEL.SHOW}, L["id"]),
         css=MODEL.look_css(L), note=L["note"], look=True)
    for L in MODEL.LOOKS
]

PATTERNS = []

STYLES = LOOK_STYLES + PATTERNS


# Creative set: styles/_creative.py and styles/_creative_*.py
import importlib.util as _cu
from pathlib import Path as _CP
_cs = _cu.spec_from_file_location("_creative", _CP(__file__).with_name("_creative.py"))
_creative = _cu.module_from_spec(_cs)
_cs.loader.exec_module(_creative)
if _creative.CREATIVE.get("datepicker"):
    STYLES = list(STYLES) + _creative.CREATIVE["datepicker"]
    COMPONENT["families"] = list(COMPONENT["families"]) + ["Creative"]

# Curation (styles/_retired.py): styles that are dated, repeat another style's idea or belong to another component
# are taken off the page here. Their definitions stay above, so removing one line from the list brings one back.
import importlib.util as _ru
from pathlib import Path as _RP
_rs = _ru.spec_from_file_location("_retired", _RP(__file__).with_name("_retired.py"))
_retired = _ru.module_from_spec(_rs)
_rs.loader.exec_module(_retired)
STYLES = _retired.keep(COMPONENT["slug"], STYLES, globals().get("MODEL"), COMPONENT)
