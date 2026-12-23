"""Checkboxes and radios, covered end to end. The anatomy, the seven looks, type, sizes, every state and the edge cases
live in styles/_checkbox_model.py; tools/build.py renders them into the complete component page. STYLES keeps
the default of each look (for counts, the home tile and styles.css) plus the one-job patterns below,
which are hand-built and copied as they are."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_checkbox_model", _P(__file__).with_name("_checkbox_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    slug="checkbox",
    name="Checkboxes & radios",
    prefix="check",
    blurb="Checkboxes and radios covered end to end: seven looks, three sizes, every state, and the edge cases real forms hit.",
    families=MODEL.FAMILIES + ["Pattern", "Creative"],
)

TICK = (
    '<svg class="check-{id}__tick" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" '
    'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>'
)
def tick(sid):
    return TICK.format(id=sid)

LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "choice", "form"],
         html=MODEL.render(L, {}), css=MODEL.look_css(L), note=L["note"], look=True)
    for L in MODEL.LOOKS
]

PATTERNS = [
    dict(
        id="draw-in-tick",
        name="Draw-in tick",
        family="Pattern",
        tags=["motion", "stroke", "accent"],
        html='''<label class="check-draw-in-tick"><input class="check-draw-in-tick__input" type="checkbox" checked><span class="check-draw-in-tick__box"><svg class="check-draw-in-tick__tick" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path class="check-draw-in-tick__path" d="M5 12.5l4.5 4.5L19 7.5" pathLength="1"/></svg></span>Notify me when it ships</label>''',
        css='''.check-draw-in-tick { position: relative; display: inline-flex; align-items: center; gap: 10px; color: var(--fg, #111318); font-size: 14px; line-height: 1.4; cursor: pointer; user-select: none; }
.check-draw-in-tick__input { position: absolute; opacity: 0; width: 1px; height: 1px; margin: 0; pointer-events: none; }
.check-draw-in-tick__box { flex: 0 0 auto; display: grid; place-items: center; width: 20px; height: 20px; border: 2px solid var(--muted, #666e7b); border-radius: 6px; background: var(--bg, #fff); color: var(--on-accent, #fff); transition: background-color .15s, border-color .15s; }
.check-draw-in-tick__tick { width: 14px; height: 14px; }
.check-draw-in-tick__path { stroke-dasharray: 1; stroke-dashoffset: 1; transition: stroke-dashoffset .18s ease-out; }
.check-draw-in-tick:hover .check-draw-in-tick__box { border-color: var(--accent, #2f62e8); }
.check-draw-in-tick__input:checked + .check-draw-in-tick__box { background: var(--accent, #2f62e8); border-color: var(--accent, #2f62e8); }
.check-draw-in-tick__input:checked + .check-draw-in-tick__box .check-draw-in-tick__path { stroke-dashoffset: 0; transition-delay: .06s; }
.check-draw-in-tick__input:focus-visible + .check-draw-in-tick__box { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }
@media (prefers-reduced-motion: reduce) { .check-draw-in-tick__path { transition: none; } }''',
        note="pathLength=\"1\" normalises the stroke so dasharray/dashoffset are 0–1 regardless of path geometry. 180ms plus a 60ms delay so the fill lands first.",
    ),
    dict(
        id="task-list",
        name="Task list",
        family="Pattern",
        tags=["tasks", "strike", "todo"],
        html=f'''<div class="check-task-list">
<label class="check-task-list__item"><input class="check-task-list__input" type="checkbox" checked><span class="check-task-list__box">{tick("task-list")}</span><span class="check-task-list__text">Write release notes</span></label>
<label class="check-task-list__item"><input class="check-task-list__input" type="checkbox"><span class="check-task-list__box">{tick("task-list")}</span><span class="check-task-list__text">Update changelog</span></label>
<label class="check-task-list__item"><input class="check-task-list__input" type="checkbox"><span class="check-task-list__box">{tick("task-list")}</span><span class="check-task-list__text">Tag v2.4.0</span></label>
</div>''',
        css='''.check-task-list { display: flex; flex-direction: column; gap: 8px; min-width: 220px; color: var(--fg, #111318); font-size: 14px; line-height: 1.4; }
.check-task-list__item { position: relative; display: flex; align-items: center; gap: 10px; cursor: pointer; user-select: none; }
.check-task-list__input { position: absolute; opacity: 0; width: 1px; height: 1px; margin: 0; pointer-events: none; }
.check-task-list__box { flex: 0 0 auto; display: grid; place-items: center; width: 18px; height: 18px; border: 1.5px solid var(--muted, #666e7b); border-radius: 50%; background: var(--bg, #fff); color: var(--on-accent, #fff); transition: background-color .15s, border-color .15s; }
.check-task-list__tick { width: 11px; height: 11px; opacity: 0; }
.check-task-list__text { position: relative; transition: color .15s; }
.check-task-list__text::after { content: ""; position: absolute; left: 0; top: 50%; width: 0; height: 1px; background: var(--muted, #666e7b); transition: width .2s ease-out; }
.check-task-list__item:hover .check-task-list__box { border-color: var(--fg, #111318); }
.check-task-list__input:checked + .check-task-list__box { background: var(--fg, #111318); border-color: var(--fg, #111318); color: var(--bg, #fff); }
.check-task-list__input:checked + .check-task-list__box .check-task-list__tick { opacity: 1; }
.check-task-list__input:checked ~ .check-task-list__text { color: var(--muted, #666e7b); }
.check-task-list__input:checked ~ .check-task-list__text::after { width: 100%; }
.check-task-list__input:focus-visible + .check-task-list__box { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }
@media (prefers-reduced-motion: reduce) { .check-task-list__text::after { transition: none; } }''',
        note="The strike grows from the left over 200ms; done items drop to muted ink but stay legible (4.5:1).",
    ),
    dict(
        id="toggle-chips",
        name="Toggle chips",
        family="Pattern",
        tags=["chips", "filter", "multi-select"],
        html='''<div class="check-toggle-chips">
<label class="check-toggle-chips__chip"><input class="check-toggle-chips__input" type="checkbox" checked><span class="check-toggle-chips__text">Design</span></label>
<label class="check-toggle-chips__chip"><input class="check-toggle-chips__input" type="checkbox"><span class="check-toggle-chips__text">Engineering</span></label>
<label class="check-toggle-chips__chip"><input class="check-toggle-chips__input" type="checkbox" checked><span class="check-toggle-chips__text">Product</span></label>
<label class="check-toggle-chips__chip"><input class="check-toggle-chips__input" type="checkbox"><span class="check-toggle-chips__text">Sales</span></label>
</div>''',
        css='''.check-toggle-chips { display: flex; flex-wrap: wrap; gap: 8px; max-width: 260px; font-size: 13px; line-height: 1; }
.check-toggle-chips__chip { position: relative; display: inline-flex; cursor: pointer; user-select: none; }
.check-toggle-chips__input { position: absolute; opacity: 0; width: 1px; height: 1px; margin: 0; pointer-events: none; }
.check-toggle-chips__text { display: inline-flex; align-items: center; gap: 6px; height: 32px; padding: 0 12px; border: 1px solid var(--line, #e5e7eb); border-radius: 999px; background: var(--bg, #fff); color: var(--fg, #111318); font-weight: 500; white-space: nowrap; transition: background-color .15s, border-color .15s, color .15s; }
.check-toggle-chips__text::before { content: ""; width: 0; height: 6px; border-radius: 50%; background: var(--on-accent, #fff); opacity: 0; transition: width .15s, opacity .15s; }
.check-toggle-chips__chip:hover .check-toggle-chips__text { border-color: var(--muted, #666e7b); }
.check-toggle-chips__chip:active .check-toggle-chips__text { transform: translateY(1px); }
.check-toggle-chips__input:checked + .check-toggle-chips__text { background: var(--accent, #2f62e8); border-color: var(--accent, #2f62e8); color: var(--on-accent, #fff); }
.check-toggle-chips__input:checked + .check-toggle-chips__text::before { width: 6px; opacity: 1; }
.check-toggle-chips__input:focus-visible + .check-toggle-chips__text { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }''',
        note="A small dot slides in on the selected chip so state does not rely on colour alone. Multi-select by nature; use radios for a one-of-many choice.",
    ),
    dict(
        id="segmented-pills",
        name="Segmented pills",
        family="Pattern",
        tags=["radio", "pills", "choice"],
        wide=True,
        html='''<div class="check-segmented-pills" role="radiogroup" aria-label="Team size">
<label class="check-segmented-pills__pill"><input class="check-segmented-pills__input" type="radio" name="check-segmented-pills"><span class="check-segmented-pills__text">Just me</span></label>
<label class="check-segmented-pills__pill"><input class="check-segmented-pills__input" type="radio" name="check-segmented-pills" checked><span class="check-segmented-pills__text">2–10</span></label>
<label class="check-segmented-pills__pill"><input class="check-segmented-pills__input" type="radio" name="check-segmented-pills"><span class="check-segmented-pills__text">11–50</span></label>
<label class="check-segmented-pills__pill"><input class="check-segmented-pills__input" type="radio" name="check-segmented-pills"><span class="check-segmented-pills__text">51+</span></label>
</div>''',
        css='''.check-segmented-pills { display: inline-flex; gap: 4px; padding: 4px; border-radius: 999px; background: var(--bg-2, #f4f5f7); font-size: 14px; line-height: 1; }
.check-segmented-pills__pill { position: relative; display: inline-flex; cursor: pointer; user-select: none; }
.check-segmented-pills__input { position: absolute; opacity: 0; width: 1px; height: 1px; margin: 0; pointer-events: none; }
.check-segmented-pills__text { display: inline-flex; align-items: center; height: 32px; padding: 0 14px; border-radius: 999px; color: var(--muted, #666e7b); font-weight: 500; white-space: nowrap; transition: background-color .15s, color .15s; }
.check-segmented-pills__pill:hover .check-segmented-pills__text { color: var(--fg, #111318); }
.check-segmented-pills__input:checked + .check-segmented-pills__text { background: var(--fg, #111318); color: var(--bg, #fff); }
.check-segmented-pills__input:focus-visible + .check-segmented-pills__text { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }''',
        note="A radio group dressed as a segmented control. Arrow keys move between options for free because the inputs are real radios.",
    ),
    dict(
        id="swatch-radios",
        name="Swatch radios",
        family="Pattern",
        tags=["radio", "colour", "swatch"],
        html='''<div class="check-swatch-radios" role="radiogroup" aria-label="Label colour">
<label class="check-swatch-radios__item"><input class="check-swatch-radios__input" type="radio" name="check-swatch-radios" aria-label="Blue" checked><span class="check-swatch-radios__swatch check-swatch-radios__swatch--blue"></span></label>
<label class="check-swatch-radios__item"><input class="check-swatch-radios__input" type="radio" name="check-swatch-radios" aria-label="Green"><span class="check-swatch-radios__swatch check-swatch-radios__swatch--green"></span></label>
<label class="check-swatch-radios__item"><input class="check-swatch-radios__input" type="radio" name="check-swatch-radios" aria-label="Amber"><span class="check-swatch-radios__swatch check-swatch-radios__swatch--amber"></span></label>
<label class="check-swatch-radios__item"><input class="check-swatch-radios__input" type="radio" name="check-swatch-radios" aria-label="Rose"><span class="check-swatch-radios__swatch check-swatch-radios__swatch--rose"></span></label>
</div>''',
        css='''.check-swatch-radios { display: inline-flex; gap: 10px; }
.check-swatch-radios__item { position: relative; display: inline-flex; padding: 4px; cursor: pointer; }
.check-swatch-radios__input { position: absolute; opacity: 0; width: 1px; height: 1px; margin: 0; pointer-events: none; }
.check-swatch-radios__swatch { display: grid; place-items: center; width: 24px; height: 24px; border-radius: 50%; box-shadow: inset 0 0 0 1px rgba(0, 0, 0, .12); transition: transform .15s, box-shadow .15s; }
.check-swatch-radios__swatch--blue { background: #2f62e8; }
.check-swatch-radios__swatch--green { background: #1f9d55; }
.check-swatch-radios__swatch--amber { background: #d98a08; }
.check-swatch-radios__swatch--rose { background: #d63d6b; }
.check-swatch-radios__swatch::after { content: ""; width: 8px; height: 8px; border-radius: 50%; background: #fff; transform: scale(0); transition: transform .15s; }
.check-swatch-radios__item:hover .check-swatch-radios__swatch { transform: scale(1.08); }
.check-swatch-radios__input:checked + .check-swatch-radios__swatch { box-shadow: 0 0 0 2px var(--bg, #fff), 0 0 0 4px var(--fg, #111318); }
.check-swatch-radios__input:checked + .check-swatch-radios__swatch::after { transform: scale(1); }
.check-swatch-radios__input:focus-visible + .check-swatch-radios__swatch { outline: 2px solid var(--accent, #2f62e8); outline-offset: 5px; }
@media (prefers-reduced-motion: reduce) { .check-swatch-radios__swatch, .check-swatch-radios__swatch::after { transition: none; } .check-swatch-radios__item:hover .check-swatch-radios__swatch { transform: none; } }
@media (forced-colors: active) { /* + forced.py */ .check-swatch-radios__swatch { forced-color-adjust: none; box-shadow: inset 0 0 0 1px CanvasText; } }''',
        note="Each input carries an aria-label because the visible label is only a colour. The selected ring uses --fg so it works on both canvases; the white dot adds a second cue.",
    ),
]

_cspec = _u.spec_from_file_location("_creative", _P(__file__).with_name("_creative.py"))
_creative = _u.module_from_spec(_cspec)
_cspec.loader.exec_module(_creative)

STYLES = LOOK_STYLES + PATTERNS + _creative.CREATIVE["checkbox"]

# Curation (styles/_retired.py): styles that are dated, repeat another style's idea or belong to another component
# are taken off the page here. Their definitions stay above, so removing one line from the list brings one back.
import importlib.util as _ru
from pathlib import Path as _RP
_rs = _ru.spec_from_file_location("_retired", _RP(__file__).with_name("_retired.py"))
_retired = _ru.module_from_spec(_rs)
_rs.loader.exec_module(_retired)
STYLES = _retired.keep(COMPONENT["slug"], STYLES, globals().get("MODEL"), COMPONENT)
