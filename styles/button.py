"""Buttons, covered end to end. The anatomy, the eight looks, tones, sizes, every state and the edge cases
live in styles/_button_model.py; tools/build.py renders them into the complete component page. STYLES keeps
the default of each look (for counts, the home tile and styles.css) plus the one-job patterns below,
which are hand-built and copied as they are."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_button_model", _P(__file__).with_name("_button_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    slug="button",
    name="Buttons",
    prefix="btn",
    blurb="Buttons covered end to end: eight looks in three tones and sizes, every state, and the edge cases real products hit.",
    families=MODEL.FAMILIES + ["Pattern", "Creative"],
)

_PLUS = '<svg class="{c}" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M12 5v14"/><path d="M5 12h14"/></svg>'
_CHEVRON = '<svg class="{c}" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg>'

LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "action", "button"],
         html=MODEL.render(L, {}), css=MODEL.look_css(L), note=L["note"], look=True)
    for L in MODEL.LOOKS
]

PATTERNS = [
    dict(
        id="split-action",
        name="Split action",
        family="Pattern",
        tags=["split", "dropdown", "group", "primary"],
        html='''<div class="btn-split-action" role="group" aria-label="Save">
  <button class="btn-split-action__main" type="button">Save</button>
  <button class="btn-split-action__more" type="button" aria-label="More save options">''' + _CHEVRON.format(c="btn-split-action__icon") + '''</button>
</div>''',
        css='''.btn-split-action { display: inline-flex; border-radius: 8px; isolation: isolate; }
.btn-split-action__main, .btn-split-action__more { display: inline-flex; align-items: center; justify-content: center; height: 40px; border: 0; background: var(--fg, #111318); color: var(--bg, #fff); font: inherit; font-size: 14px; font-weight: 500; line-height: 1; white-space: nowrap; cursor: pointer; transition: background-color .15s; }
.btn-split-action__main { padding: 0 16px; border-radius: 8px 0 0 8px; }
.btn-split-action__more { width: 36px; padding: 0; border-left: 1px solid color-mix(in srgb, var(--bg, #fff) 25%, transparent); border-radius: 0 8px 8px 0; }
.btn-split-action__icon { flex: none; }
.btn-split-action__main:hover, .btn-split-action__more:hover { background: var(--fg-hover, #2a2d36); }
.btn-split-action__main:active, .btn-split-action__more:active { background: var(--fg, #111318); }
.btn-split-action__main:focus-visible, .btn-split-action__more:focus-visible { position: relative; z-index: 1; outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }''',
        note="Two real buttons in a group: the main action and a labelled trigger for the rest. The caret opens your menu of save options: the copy ships the trigger only, so add aria-haspopup=\"menu\", aria-expanded and aria-controls when you attach one (menu.js wires it). The divider is the page colour at 25%, so it works on both themes.",
    ),
    dict(
        id="dashed-add",
        name="Dashed add",
        family="Pattern",
        tags=["add", "placeholder", "dashed", "icon"],
        html='<button class="btn-dashed-add" type="button">' + _PLUS.format(c="btn-dashed-add__icon") + 'Add step</button>',
        css='''.btn-dashed-add { box-sizing: border-box; display: inline-flex; align-items: center; gap: 6px; height: 40px; padding: 0 16px 0 12px; border: 1px dashed var(--muted, #666e7b); border-radius: 8px; background: transparent; color: var(--muted, #666e7b); font: inherit; font-size: 14px; font-weight: 500; line-height: 1; white-space: nowrap; cursor: pointer; transition: color .15s, border-color .15s, background-color .15s; }
.btn-dashed-add__icon { flex: none; }
.btn-dashed-add:hover { color: var(--fg, #111318); border-color: var(--fg, #111318); background: var(--bg-2, #f4f5f7); }
.btn-dashed-add:active { color: var(--fg, #111318); background: var(--line, #e5e7eb); }
.btn-dashed-add:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }''',
        note="Dashed means 'nothing here yet': use it where the new item will appear, at the end of a list or a pipeline.",
    ),
    dict(
        id="shine-sweep",
        name="Shine sweep",
        family="Pattern",
        tags=["upgrade", "premium", "motion", "violet"],
        html='<button class="btn-shine-sweep" type="button">Upgrade plan</button>',
        css='''.btn-shine-sweep { position: relative; display: inline-flex; align-items: center; justify-content: center; height: 40px; padding: 0 18px; border: 0; border-radius: 8px; background: linear-gradient(120deg, #4f46e5, #7c3aed); color: #fff; font: inherit; font-size: 14px; font-weight: 600; line-height: 1; white-space: nowrap; overflow: hidden; isolation: isolate; cursor: pointer; box-shadow: 0 1px 2px rgba(17, 19, 24, .2); transition: box-shadow .15s, transform .15s; }
.btn-shine-sweep::after { content: ""; position: absolute; inset: 0; background: linear-gradient(105deg, transparent 35%, rgba(255, 255, 255, .35) 50%, transparent 65%); transform: translateX(-100%); transition: transform .25s ease-out; }
.btn-shine-sweep:hover::after { transform: translateX(100%); }
.btn-shine-sweep:hover { box-shadow: 0 4px 12px -4px rgba(79, 70, 229, .6); }
.btn-shine-sweep:active { transform: translateY(1px); box-shadow: none; }
.btn-shine-sweep:focus-visible { outline: 2px solid #7c3aed; outline-offset: 2px; }
@media (prefers-reduced-motion: reduce) { .btn-shine-sweep::after { display: none; } }''',
        note="White text clears 5.7:1 on the lighter end of the gradient; the sweep runs once per hover, not on a loop.",
    ),
    dict(
        id="slide-fill",
        name="Slide fill",
        family="Pattern",
        tags=["outline", "fill", "accent", "hover"],
        html='<button class="btn-slide-fill" type="button">Connect account</button>',
        css='''.btn-slide-fill { box-sizing: border-box; position: relative; display: inline-flex; align-items: center; justify-content: center; height: 40px; padding: 0 18px; border: 1.5px solid var(--accent, #2f62e8); border-radius: 8px; background: transparent; color: var(--accent, #2f62e8); font: inherit; font-size: 14px; font-weight: 500; line-height: 1; white-space: nowrap; overflow: hidden; isolation: isolate; cursor: pointer; transition: color .2s; }
.btn-slide-fill::before { content: ""; position: absolute; inset: 0; z-index: -1; background: var(--accent, #2f62e8); transform: translateX(-101%); transition: transform .2s ease-out; }
.btn-slide-fill:hover { color: var(--on-accent, #fff); }
.btn-slide-fill:hover::before { transform: translateX(0); }
.btn-slide-fill:active::before { filter: brightness(.9); }
.btn-slide-fill:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }
@media (prefers-reduced-motion: reduce) { .btn-slide-fill::before { transition: none; } }''',
        note="The fill slides in behind the label in 200ms; with reduced motion it simply appears.",
    ),
    dict(
        id="underline-grow",
        name="Underline grow",
        family="Pattern",
        tags=["link", "text", "inline", "tertiary"],
        html='<button class="btn-underline-grow" type="button">View all projects</button>',
        css='''.btn-underline-grow { position: relative; display: inline-flex; align-items: center; height: 36px; padding: 0 2px; border: 0; border-radius: 4px; background: transparent; color: var(--accent, #2f62e8); font: inherit; font-size: 14px; font-weight: 500; line-height: 1; white-space: nowrap; cursor: pointer; transition: color .15s; }
.btn-underline-grow::after { content: ""; position: absolute; left: 2px; right: 2px; bottom: 8px; height: 1.5px; background: currentColor; transform: scaleX(0); transform-origin: left; transition: transform .2s ease-out; }
.btn-underline-grow:hover::after { transform: scaleX(1); }
.btn-underline-grow:active { color: color-mix(in srgb, var(--accent, #2f62e8) 80%, var(--fg, #111318)); }
.btn-underline-grow:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }
@media (prefers-reduced-motion: reduce) { .btn-underline-grow::after { transition: none; } }''',
        note="A button that looks like a link for in-page actions; use a real <a> when it navigates.",
    ),
    dict(
        id="gradient-border",
        name="Gradient border",
        family="Pattern",
        tags=["ai", "outline", "ring"],
        html='<button class="btn-gradient-border" type="button">Try AI assist</button>',
        css='''.btn-gradient-border { box-sizing: border-box; display: inline-flex; align-items: center; justify-content: center; height: 40px; padding: 0 16px; border: 1.5px solid transparent; border-radius: 8px; background: linear-gradient(var(--bg, #fff), var(--bg, #fff)) padding-box, linear-gradient(135deg, #4f46e5, #db2777) border-box; color: var(--fg, #111318); font: inherit; font-size: 14px; font-weight: 500; line-height: 1; white-space: nowrap; cursor: pointer; transition: background .15s, box-shadow .15s; }
.btn-gradient-border:hover { background: linear-gradient(var(--bg-2, #f4f5f7), var(--bg-2, #f4f5f7)) padding-box, linear-gradient(135deg, #4f46e5, #db2777) border-box; box-shadow: 0 0 0 4px color-mix(in srgb, #7c3aed 12%, transparent); }
.btn-gradient-border:active { box-shadow: none; }
.btn-gradient-border:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }''',
        note="Two backgrounds, one clipped to the padding box and one to the border box, give a gradient ring without an extra element.",
    ),
]

_cspec = _u.spec_from_file_location("_creative", _P(__file__).with_name("_creative.py"))
_creative = _u.module_from_spec(_cspec)
_cspec.loader.exec_module(_creative)

_mspec = _u.spec_from_file_location("_button_more", _P(__file__).with_name("_button_more.py"))
_more = _u.module_from_spec(_mspec)
_mspec.loader.exec_module(_more)
PATTERNS = PATTERNS + _more.MORE

_vspec = _u.spec_from_file_location("_button_visual", _P(__file__).with_name("_button_visual.py"))
_visual = _u.module_from_spec(_vspec)
_vspec.loader.exec_module(_visual)

_nspec = _u.spec_from_file_location("_button_scenes", _P(__file__).with_name("_button_scenes.py"))
_scenes = _u.module_from_spec(_nspec)
_nspec.loader.exec_module(_scenes)
_tspec = _u.spec_from_file_location("_button_tactile", _P(__file__).with_name("_button_tactile.py"))
_tactile = _u.module_from_spec(_tspec)
_tspec.loader.exec_module(_tactile)

STYLES = LOOK_STYLES + PATTERNS + _creative.CREATIVE["button"] + _scenes.SCENES + _tactile.TACTILE + _visual.VISUAL

# Spotlight set: styles/_spotlight.py
import importlib.util as _su
from pathlib import Path as _SP
_ss = _su.spec_from_file_location("_spotlight", _SP(__file__).with_name("_spotlight.py"))
_spotlight = _su.module_from_spec(_ss)
_ss.loader.exec_module(_spotlight)
if _spotlight.SPOTLIGHT.get("button"):
    STYLES = list(STYLES) + _spotlight.SPOTLIGHT["button"]
    COMPONENT["families"] = list(COMPONENT["families"]) + ["Spotlight"]

# Curation (styles/_retired.py): styles that are dated, repeat another style's idea or belong to another component
# are taken off the page here. Their definitions stay above, so removing one line from the list brings one back.
import importlib.util as _ru
from pathlib import Path as _RP
_rs = _ru.spec_from_file_location("_retired", _RP(__file__).with_name("_retired.py"))
_retired = _ru.module_from_spec(_rs)
_rs.loader.exec_module(_retired)
STYLES = _retired.keep(COMPONENT["slug"], STYLES, globals().get("MODEL"), COMPONENT)
