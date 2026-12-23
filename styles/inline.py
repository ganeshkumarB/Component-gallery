"""Inline edit, covered end to end. The anatomy (a view and an editor in one root), the six looks, the size, every
state and the edge cases live in styles/_inline_model.py; tools/build.py renders them into the complete component
page. STYLES keeps the default of each look (for counts, the home tile and styles.css). No hand-built patterns: the
text, select and multi-line editors are content on the one anatomy, so every look gets them."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_inline_model", _P(__file__).with_name("_inline_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    slug="inline",
    name="Inline edit",
    short="Inline edit",
    prefix="ie",
    blurb="Inline edit covered end to end: six looks, saving and saved, errors with Retry, conflicts and a read-only view.",
    families=MODEL.FAMILIES,
)

_DEFAULT = MODEL.compose(None, None, [p["id"] for p in MODEL.PARTS if p.get("on")])

STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "inline-edit", "record"],
         html=MODEL.render(L, _DEFAULT, f"customer-name-{L['id']}"), css=MODEL.look_css(L), note=L["note"], look=True)
    for L in MODEL.LOOKS
]


# Creative set: styles/_creative.py and styles/_creative_*.py
import importlib.util as _cu
from pathlib import Path as _CP
_cs = _cu.spec_from_file_location("_creative", _CP(__file__).with_name("_creative.py"))
_creative = _cu.module_from_spec(_cs)
_cs.loader.exec_module(_creative)
if _creative.CREATIVE.get("inline"):
    STYLES = list(STYLES) + _creative.CREATIVE["inline"]
    COMPONENT["families"] = list(COMPONENT["families"]) + ["Creative"]

# Curation (styles/_retired.py): styles that are dated, repeat another style's idea or belong to another component
# are taken off the page here. Their definitions stay above, so removing one line from the list brings one back.
import importlib.util as _ru
from pathlib import Path as _RP
_rs = _ru.spec_from_file_location("_retired", _RP(__file__).with_name("_retired.py"))
_retired = _ru.module_from_spec(_rs)
_rs.loader.exec_module(_retired)
STYLES = _retired.keep(COMPONENT["slug"], STYLES, globals().get("MODEL"), COMPONENT)
