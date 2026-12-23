"""Form sections, covered end to end. The anatomy, the six looks, the layout, every state and the edge cases live in
styles/_form_model.py; tools/build.py renders them into the complete component page. STYLES keeps the default of
each look (for counts, the home tile and styles.css) plus the one-job pattern below, which is hand-built and copied
as it is."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_form_model", _P(__file__).with_name("_form_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    slug="form",
    name="Form sections",
    short="Forms",
    prefix="form",
    blurb="Form sections covered end to end: six looks, one or two columns, an error summary, unsaved, saving and saved states, and a read-only view.",
    families=MODEL.FAMILIES + ["Pattern"],
)

LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "form", "settings"], wide=True,
         html=MODEL.render(L, MODEL.compose(None, None, [p["id"] for p in MODEL.PARTS if p.get("on")])), css=MODEL.look_css(L), note=L["note"], look=True)
    for L in MODEL.LOOKS
]

PATTERNS = [
    dict(
        id="danger-zone",
        name="Danger zone",
        family="Pattern",
        tags=["destructive", "settings", "delete"],
        wide=True,
        html='''<section class="form-danger-zone">
  <h2 class="form-danger-zone__title">Danger zone</h2>
  <div class="form-danger-zone__row">
    <div class="form-danger-zone__text"><p class="form-danger-zone__name">Transfer ownership</p><p class="form-danger-zone__desc">Make Marcus Lee the owner of Field Operations. You stay an admin.</p></div>
    <button class="form-danger-zone__btn" type="button">Transfer ownership…</button>
  </div>
  <div class="form-danger-zone__row">
    <div class="form-danger-zone__text"><p class="form-danger-zone__name">Delete workspace</p><p class="form-danger-zone__desc">Deletes Field Operations, its 214 invoices and every customer record, including Northwind Traders. This can't be undone.</p></div>
    <button class="form-danger-zone__btn form-danger-zone__btn--danger" type="button">Delete workspace…</button>
  </div>
</section>''',
        css='''.form-danger-zone { --_k: var(--density, 1); box-sizing: border-box; max-width: 720px; border: 1px solid color-mix(in srgb, var(--danger, #b42318) 45%, var(--bg, #ffffff)); border-radius: 12px; color: var(--fg, #111318); font-size: 14px; line-height: 20px; overflow-wrap: anywhere; }
.form-danger-zone__title { margin: 0; padding: calc(14px * var(--_k)) calc(20px * var(--_k)); border-bottom: 1px solid color-mix(in srgb, var(--danger, #b42318) 45%, var(--bg, #ffffff)); color: var(--danger, #b42318); font-size: 16px; font-weight: 600; line-height: 24px; }
.form-danger-zone__row { display: flex; flex-wrap: wrap; align-items: center; gap: 12px 24px; padding: calc(16px * var(--_k)) calc(20px * var(--_k)); }
.form-danger-zone__row + .form-danger-zone__row { border-top: 1px solid var(--line, #e5e7eb); }
.form-danger-zone__text { flex: 999 1 280px; min-width: 0; }
.form-danger-zone__name { margin: 0; font-weight: 600; }
.form-danger-zone__desc { margin: 2px 0 0; color: var(--muted, #666e7b); }
.form-danger-zone__btn { flex: none; min-height: calc(36px * var(--_k)); padding: 0 calc(14px * var(--_k)); border: 1px solid color-mix(in srgb, var(--muted, #666e7b) 85%, var(--bg, #ffffff)); border-radius: 8px; background: var(--bg, #ffffff); color: var(--fg, #111318); font: inherit; font-weight: 500; white-space: nowrap; cursor: pointer; transition: background-color .15s, color .15s; }
.form-danger-zone__btn:hover { background: var(--bg-2, #f4f5f7); }
.form-danger-zone__btn--danger { border-color: var(--danger, #b42318); color: var(--danger, #b42318); }
.form-danger-zone__btn--danger:hover { background: var(--danger, #b42318); color: var(--on-danger, #ffffff); }
.form-danger-zone__btn:active { transform: translateY(1px); }
.form-danger-zone__btn:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }
.form-danger-zone__btn:disabled { opacity: .55; cursor: not-allowed; }
@media (pointer: coarse) { .form-danger-zone__btn { min-height: 44px; } }
@media (prefers-reduced-motion: reduce) { .form-danger-zone__btn { transition: none; } .form-danger-zone__btn:active { transform: none; } }
@media (forced-colors: active) { .form-danger-zone__btn { border: 1px solid ButtonText; } .form-danger-zone__btn:focus-visible { outline-color: Highlight; } }''',
        note="Irreversible actions sit last on the settings page, apart from Save, each saying what it destroys. The button only opens a confirmation that names the workspace; it never acts on one click.",
    ),
]

STYLES = LOOK_STYLES + PATTERNS


# Creative set: styles/_creative.py and styles/_creative_*.py
import importlib.util as _cu
from pathlib import Path as _CP
_cs = _cu.spec_from_file_location("_creative", _CP(__file__).with_name("_creative.py"))
_creative = _cu.module_from_spec(_cs)
_cs.loader.exec_module(_creative)
if _creative.CREATIVE.get("form"):
    STYLES = list(STYLES) + _creative.CREATIVE["form"]
    COMPONENT["families"] = list(COMPONENT["families"]) + ["Creative"]

# Curation (styles/_retired.py): styles that are dated, repeat another style's idea or belong to another component
# are taken off the page here. Their definitions stay above, so removing one line from the list brings one back.
import importlib.util as _ru
from pathlib import Path as _RP
_rs = _ru.spec_from_file_location("_retired", _RP(__file__).with_name("_retired.py"))
_retired = _ru.module_from_spec(_rs)
_rs.loader.exec_module(_retired)
STYLES = _retired.keep(COMPONENT["slug"], STYLES, globals().get("MODEL"), COMPONENT)
