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
