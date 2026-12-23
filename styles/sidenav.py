"""Side navigation, covered end to end. The anatomy, the looks, the panel controls, every state and the edge cases live in
styles/_sidenav_model.py; tools/build.py renders them into the complete component page. STYLES keeps the default of
each look (for counts and styles.css)."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_sidenav_model", _P(__file__).with_name("_sidenav_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    slug="sidenav",
    name="Side navigation",
    short="Side nav",
    prefix="sidenav",
    blurb="Side navigation covered end to end: real links, labelled groups, counts that cap at 99+, a section that opens on its current page, and a collapsed rail that keeps every name.",
    families=MODEL.FAMILIES,
)

_ON = [p["id"] for p in MODEL.PARTS if p.get("on")]

LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "sidenav"],
         html=MODEL.render(L, MODEL.compose(None, None, _ON), L["id"]), css=MODEL.look_css(L), note=L["note"], look=True)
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
if _creative.CREATIVE.get("sidenav"):
    STYLES = list(STYLES) + _creative.CREATIVE["sidenav"]
    COMPONENT["families"] = list(COMPONENT["families"]) + ["Creative"]

# Spotlight set: styles/_spotlight.py
import importlib.util as _su
from pathlib import Path as _SP
_ss = _su.spec_from_file_location("_spotlight", _SP(__file__).with_name("_spotlight.py"))
_spotlight = _su.module_from_spec(_ss)
_ss.loader.exec_module(_spotlight)
if _spotlight.SPOTLIGHT.get("sidenav"):
    STYLES = list(STYLES) + _spotlight.SPOTLIGHT["sidenav"]
    COMPONENT["families"] = list(COMPONENT["families"]) + ["Spotlight"]

# Curation (styles/_retired.py): styles that are dated, repeat another style's idea or belong to another component
# are taken off the page here. Their definitions stay above, so removing one line from the list brings one back.
import importlib.util as _ru
from pathlib import Path as _RP
_rs = _ru.spec_from_file_location("_retired", _RP(__file__).with_name("_retired.py"))
_retired = _ru.module_from_spec(_rs)
_rs.loader.exec_module(_retired)
STYLES = _retired.keep(COMPONENT["slug"], STYLES, globals().get("MODEL"), COMPONENT)
