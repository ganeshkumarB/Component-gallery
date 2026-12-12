"""Breadcrumbs, covered end to end. The anatomy, the looks, the panel controls, every state and the edge cases live in
styles/_breadcrumb_model.py; tools/build.py renders them into the complete component page. STYLES keeps the default of
each look (for counts and styles.css)."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_breadcrumb_model", _P(__file__).with_name("_breadcrumb_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    slug="breadcrumb",
    name="Breadcrumbs",
    short="Breadcrumbs",
    prefix="crumb",
    blurb="Breadcrumbs covered end to end: real links in an ordered list, separators screen readers skip, the current page as text, a folded middle for deep paths and a back link for small screens.",
    families=MODEL.FAMILIES,
)

_ON = [p["id"] for p in MODEL.PARTS if p.get("on")]

LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "breadcrumb"],
         html=MODEL.render(L, MODEL.compose(None, None, _ON), L["id"]), css=MODEL.look_css(L), note=L["note"], look=True)
    for L in MODEL.LOOKS
]

PATTERNS = []

STYLES = LOOK_STYLES + PATTERNS
