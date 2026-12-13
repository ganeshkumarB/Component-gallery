"""Toolbars, covered end to end. The anatomy, the seven looks, the three bars (editor, table, canvas), both
orientations, sizes, every state and the edge cases live in styles/_toolbar_model.py; tools/build.py renders them
into the complete component page. STYLES keeps the default of each look (for counts, the home tile and styles.css).
No hand-built patterns: the editor, table and canvas bars are switches on the one anatomy, so every look gets them."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_toolbar_model", _P(__file__).with_name("_toolbar_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    slug="toolbar",
    name="Toolbars",
    short="Toolbars",
    prefix="tb",
    blurb="Toolbars covered end to end: one tab stop, groups, overflow into More, and the edge cases real editors hit.",
    families=MODEL.FAMILIES,
)

STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "toolbar", "editor"], wide=True,
         html=MODEL.render(L, {}, L["id"]), css=MODEL.look_css(L), note=L["note"], look=True)
    for L in MODEL.LOOKS
]
