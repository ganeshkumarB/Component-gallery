"""Permission matrices, covered end to end. The anatomy, the looks, the panel controls, every state and the edge
cases live in styles/_permissions_model.py; tools/build.py renders them into the complete component page. STYLES
keeps the default of each look (for counts, the home tile and styles.css)."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_permissions_model", _P(__file__).with_name("_permissions_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    slug="permissions",
    name="Permission matrices",
    short="Permissions",
    prefix="perm",
    blurb="Roles by permissions, one labelled checkbox per cell: locked and inherited access, dependencies, risk flags, unsaved changes and one role at a time on narrow screens.",
    families=MODEL.FAMILIES,
)

STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "roles", "access"],
         html=MODEL.render(L, {}, L["id"]), css=MODEL.look_css(L), note=L["note"], look=True, wide=True)
    for L in MODEL.LOOKS
]
