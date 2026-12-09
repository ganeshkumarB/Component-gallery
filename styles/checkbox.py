"""Checkboxes & radios: CSS-only styles over real inputs. The native input stays in the DOM
(visually hidden, still focusable); the drawn box reacts to :checked / :focus-visible / :disabled."""

COMPONENT = dict(
    slug="checkbox",
    name="Checkboxes & radios",
    prefix="check",
    blurb="Real inputs, drawn boxes: checked, mixed, disabled and focus states without a line of JS.",
    families=["Classic", "Filled", "Card", "Radio", "Playful", "List"],
)

TICK = (
    '<svg class="check-{id}__tick" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" '
    'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>'
)


def tick(sid):
    return TICK.format(id=sid)


STYLES = [
    # ---------------------------------------------------------------- Classic
    dict(
        id="classic-square",
        name="Classic square",
        family="Classic",
        tags=["default", "accent", "minimal"],
        html=f'''<label class="check-classic-square"><input class="check-classic-square__input" type="checkbox" checked><span class="check-classic-square__box">{tick("classic-square")}</span>Email me updates</label>''',
        css='''.check-classic-square { position: relative; display: inline-flex; align-items: center; gap: 10px; color: var(--fg, #111318); font-size: 14px; line-height: 1.4; cursor: pointer; user-select: none; }
.check-classic-square__input { position: absolute; opacity: 0; width: 1px; height: 1px; margin: 0; pointer-events: none; }
.check-classic-square__box { flex: 0 0 auto; display: grid; place-items: center; width: 18px; height: 18px; border: 1.5px solid var(--muted, #6b7280); border-radius: 4px; background: var(--bg, #fff); color: var(--on-accent, #fff); transition: background-color .15s, border-color .15s; }
.check-classic-square__tick { width: 12px; height: 12px; opacity: 0; transition: opacity .12s; }
.check-classic-square:hover .check-classic-square__box { border-color: var(--fg, #111318); }
.check-classic-square:active .check-classic-square__box { transform: scale(.94); }
.check-classic-square__input:checked + .check-classic-square__box { background: var(--accent, #2f62e8); border-color: var(--accent, #2f62e8); }
.check-classic-square__input:checked + .check-classic-square__box .check-classic-square__tick { opacity: 1; }
.check-classic-square__input:focus-visible + .check-classic-square__box { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }''',
        note="The baseline: 18px box, 1.5px border, 10px gap. Everything else on this page is a variation of it.",
    ),
    dict(
        id="rounded-outline",
        name="Rounded outline",
        family="Classic",
        tags=["outline", "accent", "rounded"],
        html=f'''<label class="check-rounded-outline"><input class="check-rounded-outline__input" type="checkbox" checked><span class="check-rounded-outline__box">{tick("rounded-outline")}</span>Remember this device</label>''',
        css='''.check-rounded-outline { position: relative; display: inline-flex; align-items: center; gap: 10px; color: var(--fg, #111318); font-size: 14px; line-height: 1.4; cursor: pointer; user-select: none; }
.check-rounded-outline__input { position: absolute; opacity: 0; width: 1px; height: 1px; margin: 0; pointer-events: none; }
.check-rounded-outline__box { flex: 0 0 auto; display: grid; place-items: center; width: 20px; height: 20px; border: 2px solid var(--line, #e5e7eb); border-radius: 6px; background: var(--bg, #fff); color: var(--accent, #2f62e8); transition: border-color .15s, box-shadow .15s; }
.check-rounded-outline__tick { width: 14px; height: 14px; opacity: 0; transform: scale(.6); transition: opacity .12s, transform .15s; }
.check-rounded-outline:hover .check-rounded-outline__box { border-color: var(--muted, #6b7280); }
.check-rounded-outline__input:checked + .check-rounded-outline__box { border-color: var(--accent, #2f62e8); }
.check-rounded-outline__input:checked + .check-rounded-outline__box .check-rounded-outline__tick { opacity: 1; transform: scale(1); }
.check-rounded-outline__input:focus-visible + .check-rounded-outline__box { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }
@media (prefers-reduced-motion: reduce) { .check-rounded-outline__tick { transition: none; } }''',
        note="Stays outlined when checked; the accent tick does the work. Quieter in dense forms with many checked rows.",
    ),
    dict(
        id="helper-text",
        name="Helper text",
        family="Classic",
        tags=["description", "form", "settings"],
        html=f'''<label class="check-helper-text"><input class="check-helper-text__input" type="checkbox" checked><span class="check-helper-text__box">{tick("helper-text")}</span><span class="check-helper-text__body"><span class="check-helper-text__title">Weekly digest</span><span class="check-helper-text__hint">A summary of activity every Monday at 9:00.</span></span></label>''',
        css='''.check-helper-text { position: relative; display: inline-flex; align-items: flex-start; gap: 12px; max-width: 260px; color: var(--fg, #111318); font-size: 14px; line-height: 1.4; cursor: pointer; user-select: none; }
.check-helper-text__input { position: absolute; opacity: 0; width: 1px; height: 1px; margin: 0; pointer-events: none; }
.check-helper-text__box { flex: 0 0 auto; display: grid; place-items: center; width: 18px; height: 18px; margin-top: 1px; border: 1.5px solid var(--muted, #6b7280); border-radius: 4px; background: var(--bg, #fff); color: var(--on-accent, #fff); transition: background-color .15s, border-color .15s; }
.check-helper-text__tick { width: 12px; height: 12px; opacity: 0; }
.check-helper-text__body { display: flex; flex-direction: column; gap: 2px; }
.check-helper-text__title { font-weight: 500; }
.check-helper-text__hint { color: var(--muted, #6b7280); font-size: 13px; }
.check-helper-text:hover .check-helper-text__box { border-color: var(--fg, #111318); }
.check-helper-text__input:checked + .check-helper-text__box { background: var(--accent, #2f62e8); border-color: var(--accent, #2f62e8); }
.check-helper-text__input:checked + .check-helper-text__box .check-helper-text__tick { opacity: 1; }
.check-helper-text__input:focus-visible + .check-helper-text__box { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }''',
        note="Box aligns with the first line of the title, not the centre of the block, so multi-line hints keep it anchored.",
    ),
    dict(
        id="mixed-state",
        name="Mixed state",
        family="Classic",
        tags=["indeterminate", "parent", "tree"],
        html=f'''<div class="check-mixed-state">
<label class="check-mixed-state__item check-mixed-state--mixed"><input class="check-mixed-state__input" type="checkbox"><span class="check-mixed-state__box">{tick("mixed-state")}</span>All members</label>
<label class="check-mixed-state__item check-mixed-state__item--child"><input class="check-mixed-state__input" type="checkbox" checked><span class="check-mixed-state__box">{tick("mixed-state")}</span>Admins</label>
<label class="check-mixed-state__item check-mixed-state__item--child"><input class="check-mixed-state__input" type="checkbox"><span class="check-mixed-state__box">{tick("mixed-state")}</span>Editors</label>
</div>''',
        css='''.check-mixed-state { display: flex; flex-direction: column; gap: 10px; color: var(--fg, #111318); font-size: 14px; line-height: 1.4; }
.check-mixed-state__item { position: relative; display: inline-flex; align-items: center; gap: 10px; cursor: pointer; user-select: none; }
.check-mixed-state__item--child { margin-left: 28px; }
.check-mixed-state__input { position: absolute; opacity: 0; width: 1px; height: 1px; margin: 0; pointer-events: none; }
.check-mixed-state__box { position: relative; flex: 0 0 auto; display: grid; place-items: center; width: 18px; height: 18px; border: 1.5px solid var(--muted, #6b7280); border-radius: 4px; background: var(--bg, #fff); color: var(--on-accent, #fff); transition: background-color .15s, border-color .15s; }
.check-mixed-state__tick { width: 12px; height: 12px; opacity: 0; }
.check-mixed-state__item:hover .check-mixed-state__box { border-color: var(--fg, #111318); }
.check-mixed-state__input:checked + .check-mixed-state__box { background: var(--accent, #2f62e8); border-color: var(--accent, #2f62e8); }
.check-mixed-state__input:checked + .check-mixed-state__box .check-mixed-state__tick { opacity: 1; }
.check-mixed-state--mixed .check-mixed-state__box { background: var(--accent, #2f62e8); border-color: var(--accent, #2f62e8); }
.check-mixed-state--mixed .check-mixed-state__box::after { content: ""; width: 10px; height: 2px; border-radius: 1px; background: var(--on-accent, #fff); }
.check-mixed-state--mixed .check-mixed-state__tick { display: none; }
.check-mixed-state__input:focus-visible + .check-mixed-state__box { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }''',
        note="The --mixed modifier is the static look; in production set input.indeterminate = true and style :indeterminate the same way.",
    ),
    dict(
        id="disabled-states",
        name="Disabled states",
        family="Classic",
        tags=["disabled", "readonly", "states"],
        html=f'''<div class="check-disabled-states">
<label class="check-disabled-states__item"><input class="check-disabled-states__input" type="checkbox" checked><span class="check-disabled-states__box">{tick("disabled-states")}</span>Two-factor authentication</label>
<label class="check-disabled-states__item"><input class="check-disabled-states__input" type="checkbox" checked disabled><span class="check-disabled-states__box">{tick("disabled-states")}</span>Required by your organisation</label>
<label class="check-disabled-states__item"><input class="check-disabled-states__input" type="checkbox" disabled><span class="check-disabled-states__box">{tick("disabled-states")}</span>SMS fallback (not available)</label>
</div>''',
        css='''.check-disabled-states { display: flex; flex-direction: column; gap: 10px; color: var(--fg, #111318); font-size: 14px; line-height: 1.4; }
.check-disabled-states__item { position: relative; display: inline-flex; align-items: center; gap: 10px; cursor: pointer; user-select: none; }
.check-disabled-states__input { position: absolute; opacity: 0; width: 1px; height: 1px; margin: 0; pointer-events: none; }
.check-disabled-states__box { flex: 0 0 auto; display: grid; place-items: center; width: 18px; height: 18px; border: 1.5px solid var(--muted, #6b7280); border-radius: 4px; background: var(--bg, #fff); color: var(--on-accent, #fff); transition: background-color .15s, border-color .15s; }
.check-disabled-states__tick { width: 12px; height: 12px; opacity: 0; }
.check-disabled-states__item:hover .check-disabled-states__input:not(:disabled) + .check-disabled-states__box { border-color: var(--fg, #111318); }
.check-disabled-states__input:checked + .check-disabled-states__box { background: var(--accent, #2f62e8); border-color: var(--accent, #2f62e8); }
.check-disabled-states__input:checked + .check-disabled-states__box .check-disabled-states__tick { opacity: 1; }
.check-disabled-states__input:focus-visible + .check-disabled-states__box { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }
.check-disabled-states__item:has(.check-disabled-states__input:disabled) { color: var(--muted, #6b7280); cursor: not-allowed; }
.check-disabled-states__input:disabled + .check-disabled-states__box { border-color: var(--line, #e5e7eb); background: var(--bg-2, #f4f5f7); color: var(--muted, #6b7280); }
.check-disabled-states__input:disabled:checked + .check-disabled-states__box { background: var(--bg-2, #f4f5f7); border-color: var(--line, #e5e7eb); }''',
        note="Disabled-checked keeps the tick visible in muted ink: the value still matters, only the control is locked.",
    ),
    dict(
        id="large-touch",
        name="Large touch",
        family="Classic",
        tags=["mobile", "24px", "touch"],
        html=f'''<label class="check-large-touch"><input class="check-large-touch__input" type="checkbox" checked><span class="check-large-touch__box">{tick("large-touch")}</span>I agree to the terms of service</label>''',
        css='''.check-large-touch { position: relative; display: inline-flex; align-items: center; gap: 12px; min-height: 44px; padding: 0 4px; color: var(--fg, #111318); font-size: 15px; line-height: 1.4; cursor: pointer; user-select: none; }
.check-large-touch__input { position: absolute; opacity: 0; width: 1px; height: 1px; margin: 0; pointer-events: none; }
.check-large-touch__box { flex: 0 0 auto; display: grid; place-items: center; width: 24px; height: 24px; border: 2px solid var(--muted, #6b7280); border-radius: 6px; background: var(--bg, #fff); color: var(--on-accent, #fff); transition: background-color .15s, border-color .15s, transform .1s; }
.check-large-touch__tick { width: 16px; height: 16px; opacity: 0; }
.check-large-touch:hover .check-large-touch__box { border-color: var(--fg, #111318); }
.check-large-touch:active .check-large-touch__box { transform: scale(.92); }
.check-large-touch__input:checked + .check-large-touch__box { background: var(--accent, #2f62e8); border-color: var(--accent, #2f62e8); }
.check-large-touch__input:checked + .check-large-touch__box .check-large-touch__tick { opacity: 1; }
.check-large-touch__input:focus-visible + .check-large-touch__box { outline: 2px solid var(--accent, #2f62e8); outline-offset: 3px; }''',
        note="24px box inside a 44px row: the whole label is the hit area, so the box can stay a sensible size.",
    ),
    # ----------------------------------------------------------------- Filled
    dict(
        id="ink-fill",
        name="Ink fill",
        family="Filled",
        tags=["mono", "dark", "minimal"],
        html=f'''<label class="check-ink-fill"><input class="check-ink-fill__input" type="checkbox" checked><span class="check-ink-fill__box">{tick("ink-fill")}</span>Mark as reviewed</label>''',
        css='''.check-ink-fill { position: relative; display: inline-flex; align-items: center; gap: 10px; color: var(--fg, #111318); font-size: 14px; line-height: 1.4; cursor: pointer; user-select: none; }
.check-ink-fill__input { position: absolute; opacity: 0; width: 1px; height: 1px; margin: 0; pointer-events: none; }
.check-ink-fill__box { flex: 0 0 auto; display: grid; place-items: center; width: 18px; height: 18px; border: 1.5px solid var(--fg, #111318); border-radius: 3px; background: transparent; color: var(--bg, #fff); transition: background-color .12s; }
.check-ink-fill__tick { width: 12px; height: 12px; opacity: 0; }
.check-ink-fill:hover .check-ink-fill__box { background: var(--bg-2, #f4f5f7); }
.check-ink-fill__input:checked + .check-ink-fill__box { background: var(--fg, #111318); }
.check-ink-fill:hover .check-ink-fill__input:checked + .check-ink-fill__box { background: var(--fg-hover, #2a2d36); }
.check-ink-fill__input:checked + .check-ink-fill__box .check-ink-fill__tick { opacity: 1; }
.check-ink-fill__input:focus-visible + .check-ink-fill__box { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }''',
        note="No accent at all: for interfaces where the brand colour is reserved for primary actions.",
    ),
    dict(
        id="soft-tint",
        name="Soft tint",
        family="Filled",
        tags=["soft", "row", "tinted"],
        html=f'''<label class="check-soft-tint"><input class="check-soft-tint__input" type="checkbox" checked><span class="check-soft-tint__box">{tick("soft-tint")}</span>Include archived projects</label>''',
        css='''.check-soft-tint { position: relative; display: inline-flex; align-items: center; gap: 10px; padding: 8px 12px 8px 10px; border-radius: 8px; background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); font-size: 14px; line-height: 1.4; cursor: pointer; user-select: none; transition: background-color .15s, box-shadow .15s; }
.check-soft-tint__input { position: absolute; opacity: 0; width: 1px; height: 1px; margin: 0; pointer-events: none; }
.check-soft-tint__box { flex: 0 0 auto; display: grid; place-items: center; width: 18px; height: 18px; border: 1.5px solid var(--muted, #6b7280); border-radius: 5px; background: var(--bg, #fff); color: var(--on-accent, #fff); transition: background-color .15s, border-color .15s; }
.check-soft-tint__tick { width: 12px; height: 12px; opacity: 0; }
.check-soft-tint:hover { box-shadow: inset 0 0 0 1px var(--line, #e5e7eb); }
.check-soft-tint:has(.check-soft-tint__input:checked) { box-shadow: inset 0 0 0 1px color-mix(in srgb, var(--accent, #2f62e8) 40%, transparent); background: color-mix(in srgb, var(--accent, #2f62e8) 8%, var(--bg, #fff)); }
.check-soft-tint__input:checked + .check-soft-tint__box { background: var(--accent, #2f62e8); border-color: var(--accent, #2f62e8); }
.check-soft-tint__input:checked + .check-soft-tint__box .check-soft-tint__tick { opacity: 1; }
.check-soft-tint__input:focus-visible + .check-soft-tint__box { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }''',
        note="The whole row tints when checked, so a scan down a long filter list reads state without looking at the boxes.",
    ),
    dict(
        id="circle-check",
        name="Circle check",
        family="Filled",
        tags=["circle", "accent", "complete"],
        html=f'''<label class="check-circle-check"><input class="check-circle-check__input" type="checkbox" checked><span class="check-circle-check__box">{tick("circle-check")}</span>Set up billing</label>''',
        css='''.check-circle-check { position: relative; display: inline-flex; align-items: center; gap: 10px; color: var(--fg, #111318); font-size: 14px; line-height: 1.4; cursor: pointer; user-select: none; }
.check-circle-check__input { position: absolute; opacity: 0; width: 1px; height: 1px; margin: 0; pointer-events: none; }
.check-circle-check__box { flex: 0 0 auto; display: grid; place-items: center; width: 20px; height: 20px; border: 1.5px solid var(--muted, #6b7280); border-radius: 50%; background: var(--bg, #fff); color: var(--on-accent, #fff); transition: background-color .15s, border-color .15s; }
.check-circle-check__tick { width: 12px; height: 12px; opacity: 0; }
.check-circle-check:hover .check-circle-check__box { border-color: var(--accent, #2f62e8); }
.check-circle-check__input:checked + .check-circle-check__box { background: var(--accent, #2f62e8); border-color: var(--accent, #2f62e8); }
.check-circle-check__input:checked + .check-circle-check__box .check-circle-check__tick { opacity: 1; }
.check-circle-check__input:focus-visible + .check-circle-check__box { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }''',
        note="Reads as 'done' rather than 'selected'; use it for onboarding steps and task completion, not for option sets (that is what radios look like).",
    ),
    # ---------------------------------------------------------------- Playful
    dict(
        id="draw-in-tick",
        name="Draw-in tick",
        family="Playful",
        tags=["motion", "stroke", "accent"],
        html='''<label class="check-draw-in-tick"><input class="check-draw-in-tick__input" type="checkbox" checked><span class="check-draw-in-tick__box"><svg class="check-draw-in-tick__tick" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path class="check-draw-in-tick__path" d="M5 12.5l4.5 4.5L19 7.5" pathLength="1"/></svg></span>Notify me when it ships</label>''',
        css='''.check-draw-in-tick { position: relative; display: inline-flex; align-items: center; gap: 10px; color: var(--fg, #111318); font-size: 14px; line-height: 1.4; cursor: pointer; user-select: none; }
.check-draw-in-tick__input { position: absolute; opacity: 0; width: 1px; height: 1px; margin: 0; pointer-events: none; }
.check-draw-in-tick__box { flex: 0 0 auto; display: grid; place-items: center; width: 20px; height: 20px; border: 2px solid var(--muted, #6b7280); border-radius: 6px; background: var(--bg, #fff); color: var(--on-accent, #fff); transition: background-color .15s, border-color .15s; }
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
        id="brutalist-box",
        name="Brutalist box",
        family="Playful",
        tags=["brutalist", "thick", "mono"],
        html=f'''<label class="check-brutalist-box"><input class="check-brutalist-box__input" type="checkbox" checked><span class="check-brutalist-box__box">{tick("brutalist-box")}</span>Ship it anyway</label>''',
        css='''.check-brutalist-box { position: relative; display: inline-flex; align-items: center; gap: 12px; color: var(--fg, #111318); font-size: 14px; font-weight: 700; line-height: 1.4; letter-spacing: .01em; text-transform: uppercase; cursor: pointer; user-select: none; }
.check-brutalist-box__input { position: absolute; opacity: 0; width: 1px; height: 1px; margin: 0; pointer-events: none; }
.check-brutalist-box__box { flex: 0 0 auto; display: grid; place-items: center; width: 22px; height: 22px; border: 3px solid var(--fg, #111318); border-radius: 0; background: var(--bg, #fff); color: var(--fg, #111318); box-shadow: 3px 3px 0 var(--fg, #111318); transition: transform .1s, box-shadow .1s; }
.check-brutalist-box__tick { width: 16px; height: 16px; opacity: 0; }
.check-brutalist-box:hover .check-brutalist-box__box { transform: translate(-1px, -1px); box-shadow: 4px 4px 0 var(--fg, #111318); }
.check-brutalist-box:active .check-brutalist-box__box { transform: translate(2px, 2px); box-shadow: 1px 1px 0 var(--fg, #111318); }
.check-brutalist-box__input:checked + .check-brutalist-box__box .check-brutalist-box__tick { opacity: 1; }
.check-brutalist-box__input:focus-visible + .check-brutalist-box__box { outline: 3px solid var(--accent, #2f62e8); outline-offset: 3px; }''',
        note="Hard shadow and zero radius. The tick stays ink-on-paper rather than filling the box, so checked and unchecked share one weight.",
    ),
    # ------------------------------------------------------------------- List
    dict(
        id="task-list",
        name="Task list",
        family="List",
        tags=["tasks", "strike", "todo"],
        html=f'''<div class="check-task-list">
<label class="check-task-list__item"><input class="check-task-list__input" type="checkbox" checked><span class="check-task-list__box">{tick("task-list")}</span><span class="check-task-list__text">Write release notes</span></label>
<label class="check-task-list__item"><input class="check-task-list__input" type="checkbox"><span class="check-task-list__box">{tick("task-list")}</span><span class="check-task-list__text">Update changelog</span></label>
<label class="check-task-list__item"><input class="check-task-list__input" type="checkbox"><span class="check-task-list__box">{tick("task-list")}</span><span class="check-task-list__text">Tag v2.4.0</span></label>
</div>''',
        css='''.check-task-list { display: flex; flex-direction: column; gap: 8px; min-width: 220px; color: var(--fg, #111318); font-size: 14px; line-height: 1.4; }
.check-task-list__item { position: relative; display: flex; align-items: center; gap: 10px; cursor: pointer; user-select: none; }
.check-task-list__input { position: absolute; opacity: 0; width: 1px; height: 1px; margin: 0; pointer-events: none; }
.check-task-list__box { flex: 0 0 auto; display: grid; place-items: center; width: 18px; height: 18px; border: 1.5px solid var(--muted, #6b7280); border-radius: 50%; background: var(--bg, #fff); color: var(--on-accent, #fff); transition: background-color .15s, border-color .15s; }
.check-task-list__tick { width: 11px; height: 11px; opacity: 0; }
.check-task-list__text { position: relative; transition: color .15s; }
.check-task-list__text::after { content: ""; position: absolute; left: 0; top: 50%; width: 0; height: 1px; background: var(--muted, #6b7280); transition: width .2s ease-out; }
.check-task-list__item:hover .check-task-list__box { border-color: var(--fg, #111318); }
.check-task-list__input:checked + .check-task-list__box { background: var(--fg, #111318); border-color: var(--fg, #111318); color: var(--bg, #fff); }
.check-task-list__input:checked + .check-task-list__box .check-task-list__tick { opacity: 1; }
.check-task-list__input:checked ~ .check-task-list__text { color: var(--muted, #6b7280); }
.check-task-list__input:checked ~ .check-task-list__text::after { width: 100%; }
.check-task-list__input:focus-visible + .check-task-list__box { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }
@media (prefers-reduced-motion: reduce) { .check-task-list__text::after { transition: none; } }''',
        note="The strike grows from the left over 200ms; done items drop to muted ink but stay legible (4.5:1).",
    ),
    dict(
        id="trailing-box",
        name="Trailing box",
        family="List",
        tags=["row", "settings", "right"],
        html=f'''<div class="check-trailing-box">
<label class="check-trailing-box__item"><input class="check-trailing-box__input" type="checkbox" checked><span class="check-trailing-box__text">Desktop notifications</span><span class="check-trailing-box__box">{tick("trailing-box")}</span></label>
<label class="check-trailing-box__item"><input class="check-trailing-box__input" type="checkbox"><span class="check-trailing-box__text">Sound</span><span class="check-trailing-box__box">{tick("trailing-box")}</span></label>
<label class="check-trailing-box__item"><input class="check-trailing-box__input" type="checkbox" checked><span class="check-trailing-box__text">Badge on app icon</span><span class="check-trailing-box__box">{tick("trailing-box")}</span></label>
</div>''',
        css='''.check-trailing-box { display: flex; flex-direction: column; width: 250px; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg, #fff); color: var(--fg, #111318); font-size: 14px; line-height: 1.4; overflow: hidden; }
.check-trailing-box__item { position: relative; display: flex; align-items: center; justify-content: space-between; gap: 12px; min-height: 42px; padding: 0 12px 0 14px; cursor: pointer; user-select: none; transition: background-color .12s; }
.check-trailing-box__item + .check-trailing-box__item { border-top: 1px solid var(--line, #e5e7eb); }
.check-trailing-box__item:hover { background: var(--bg-2, #f4f5f7); }
.check-trailing-box__input { position: absolute; opacity: 0; width: 1px; height: 1px; margin: 0; pointer-events: none; }
.check-trailing-box__box { flex: 0 0 auto; display: grid; place-items: center; width: 20px; height: 20px; border: 1.5px solid var(--muted, #6b7280); border-radius: 6px; background: var(--bg, #fff); color: var(--on-accent, #fff); transition: background-color .15s, border-color .15s; }
.check-trailing-box__tick { width: 13px; height: 13px; opacity: 0; }
.check-trailing-box__input:checked ~ .check-trailing-box__box { background: var(--accent, #2f62e8); border-color: var(--accent, #2f62e8); }
.check-trailing-box__input:checked ~ .check-trailing-box__box .check-trailing-box__tick { opacity: 1; }
.check-trailing-box__input:focus-visible ~ .check-trailing-box__box { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }''',
        note="Settings-sheet layout: label left, control right, whole row clickable. The input comes first in the DOM so the box can be styled with ~.",
    ),
    # ------------------------------------------------------------------- Card
    dict(
        id="option-cards",
        name="Option cards",
        family="Card",
        tags=["cards", "multi-select", "plan"],
        wide=True,
        html=f'''<div class="check-option-cards">
<label class="check-option-cards__card"><input class="check-option-cards__input" type="checkbox" checked><span class="check-option-cards__box">{tick("option-cards")}</span><span class="check-option-cards__title">Analytics</span><span class="check-option-cards__desc">Dashboards and exports</span></label>
<label class="check-option-cards__card"><input class="check-option-cards__input" type="checkbox"><span class="check-option-cards__box">{tick("option-cards")}</span><span class="check-option-cards__title">Audit log</span><span class="check-option-cards__desc">90 days of history</span></label>
<label class="check-option-cards__card"><input class="check-option-cards__input" type="checkbox"><span class="check-option-cards__box">{tick("option-cards")}</span><span class="check-option-cards__title">SSO</span><span class="check-option-cards__desc">SAML and OIDC</span></label>
</div>''',
        css='''.check-option-cards { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 10px; width: 100%; max-width: 520px; color: var(--fg, #111318); font-size: 14px; line-height: 1.4; }
.check-option-cards__card { position: relative; display: grid; grid-template-columns: 1fr auto; gap: 2px 8px; padding: 12px 12px 12px 14px; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg, #fff); cursor: pointer; user-select: none; transition: border-color .15s, box-shadow .15s, background-color .15s; }
.check-option-cards__card:hover { border-color: var(--muted, #6b7280); }
.check-option-cards__card:has(.check-option-cards__input:checked) { border-color: var(--accent, #2f62e8); box-shadow: inset 0 0 0 1px var(--accent, #2f62e8); background: color-mix(in srgb, var(--accent, #2f62e8) 6%, var(--bg, #fff)); }
.check-option-cards__input { position: absolute; opacity: 0; width: 1px; height: 1px; margin: 0; pointer-events: none; }
.check-option-cards__box { grid-column: 2; grid-row: 1; display: grid; place-items: center; width: 18px; height: 18px; border: 1.5px solid var(--muted, #6b7280); border-radius: 50%; background: var(--bg, #fff); color: var(--on-accent, #fff); transition: background-color .15s, border-color .15s; }
.check-option-cards__tick { width: 11px; height: 11px; opacity: 0; }
.check-option-cards__title { grid-column: 1; font-weight: 500; }
.check-option-cards__desc { grid-column: 1 / -1; color: var(--muted, #6b7280); font-size: 13px; }
.check-option-cards__input:checked + .check-option-cards__box { background: var(--accent, #2f62e8); border-color: var(--accent, #2f62e8); }
.check-option-cards__input:checked + .check-option-cards__box .check-option-cards__tick { opacity: 1; }
.check-option-cards__card:has(.check-option-cards__input:focus-visible) { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }''',
        note="Multi-select cards with the check in the corner. The ring is a 1px border plus 1px inset shadow so the card does not jump in size when selected.",
    ),
    dict(
        id="toggle-chips",
        name="Toggle chips",
        family="Card",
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
.check-toggle-chips__chip:hover .check-toggle-chips__text { border-color: var(--muted, #6b7280); }
.check-toggle-chips__chip:active .check-toggle-chips__text { transform: translateY(1px); }
.check-toggle-chips__input:checked + .check-toggle-chips__text { background: var(--accent, #2f62e8); border-color: var(--accent, #2f62e8); color: var(--on-accent, #fff); }
.check-toggle-chips__input:checked + .check-toggle-chips__text::before { width: 6px; opacity: 1; }
.check-toggle-chips__input:focus-visible + .check-toggle-chips__text { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }''',
        note="A small dot slides in on the selected chip so state does not rely on colour alone. Multi-select by nature; use radios for a one-of-many choice.",
    ),
    dict(
        id="radio-cards",
        name="Radio cards",
        family="Card",
        tags=["radio", "cards", "plan"],
        wide=True,
        html='''<div class="check-radio-cards" role="radiogroup" aria-label="Billing period">
<label class="check-radio-cards__card"><input class="check-radio-cards__input" type="radio" name="check-radio-cards" checked><span class="check-radio-cards__dot"></span><span class="check-radio-cards__title">Monthly</span><span class="check-radio-cards__price">$12 / seat</span></label>
<label class="check-radio-cards__card"><input class="check-radio-cards__input" type="radio" name="check-radio-cards"><span class="check-radio-cards__dot"></span><span class="check-radio-cards__title">Yearly</span><span class="check-radio-cards__price">$10 / seat</span></label>
<label class="check-radio-cards__card"><input class="check-radio-cards__input" type="radio" name="check-radio-cards"><span class="check-radio-cards__dot"></span><span class="check-radio-cards__title">Invoice</span><span class="check-radio-cards__price">Custom</span></label>
</div>''',
        css='''.check-radio-cards { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 10px; width: 100%; max-width: 520px; color: var(--fg, #111318); font-size: 14px; line-height: 1.4; }
.check-radio-cards__card { position: relative; display: grid; grid-template-columns: auto 1fr; gap: 0 10px; align-items: center; padding: 12px 14px; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg, #fff); cursor: pointer; user-select: none; transition: border-color .15s, box-shadow .15s; }
.check-radio-cards__card:hover { border-color: var(--muted, #6b7280); }
.check-radio-cards__card:has(.check-radio-cards__input:checked) { border-color: var(--accent, #2f62e8); box-shadow: inset 0 0 0 1px var(--accent, #2f62e8); }
.check-radio-cards__card:has(.check-radio-cards__input:focus-visible) { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }
.check-radio-cards__input { position: absolute; opacity: 0; width: 1px; height: 1px; margin: 0; pointer-events: none; }
.check-radio-cards__dot { grid-row: 1 / 3; display: grid; place-items: center; width: 18px; height: 18px; border: 1.5px solid var(--muted, #6b7280); border-radius: 50%; background: var(--bg, #fff); transition: border-color .15s; }
.check-radio-cards__dot::after { content: ""; width: 8px; height: 8px; border-radius: 50%; background: var(--accent, #2f62e8); transform: scale(0); transition: transform .15s; }
.check-radio-cards__title { font-weight: 500; }
.check-radio-cards__price { color: var(--muted, #6b7280); font-size: 13px; }
.check-radio-cards__input:checked + .check-radio-cards__dot { border-color: var(--accent, #2f62e8); }
.check-radio-cards__input:checked + .check-radio-cards__dot::after { transform: scale(1); }
@media (prefers-reduced-motion: reduce) { .check-radio-cards__dot::after { transition: none; } }''',
        note="Same card shell as Option cards but with a radio: the dot tells the user this is one-of-many before they click.",
    ),
    # ------------------------------------------------------------------ Radio
    dict(
        id="radio-classic",
        name="Radio classic",
        family="Radio",
        tags=["radio", "default", "accent"],
        html='''<div class="check-radio-classic" role="radiogroup" aria-label="Visibility">
<label class="check-radio-classic__item"><input class="check-radio-classic__input" type="radio" name="check-radio-classic" checked><span class="check-radio-classic__dot"></span>Public</label>
<label class="check-radio-classic__item"><input class="check-radio-classic__input" type="radio" name="check-radio-classic"><span class="check-radio-classic__dot"></span>Team only</label>
<label class="check-radio-classic__item"><input class="check-radio-classic__input" type="radio" name="check-radio-classic"><span class="check-radio-classic__dot"></span>Private</label>
</div>''',
        css='''.check-radio-classic { display: flex; flex-direction: column; gap: 10px; color: var(--fg, #111318); font-size: 14px; line-height: 1.4; }
.check-radio-classic__item { position: relative; display: inline-flex; align-items: center; gap: 10px; cursor: pointer; user-select: none; }
.check-radio-classic__input { position: absolute; opacity: 0; width: 1px; height: 1px; margin: 0; pointer-events: none; }
.check-radio-classic__dot { flex: 0 0 auto; display: grid; place-items: center; width: 18px; height: 18px; border: 1.5px solid var(--muted, #6b7280); border-radius: 50%; background: var(--bg, #fff); transition: border-color .15s; }
.check-radio-classic__dot::after { content: ""; width: 8px; height: 8px; border-radius: 50%; background: var(--accent, #2f62e8); transform: scale(0); transition: transform .15s; }
.check-radio-classic__item:hover .check-radio-classic__dot { border-color: var(--fg, #111318); }
.check-radio-classic__input:checked + .check-radio-classic__dot { border-color: var(--accent, #2f62e8); }
.check-radio-classic__input:checked + .check-radio-classic__dot::after { transform: scale(1); }
.check-radio-classic__input:focus-visible + .check-radio-classic__dot { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }
@media (prefers-reduced-motion: reduce) { .check-radio-classic__dot::after { transition: none; } }''',
        note="Group the labels in a role=radiogroup with an aria-label so the set has a name; the inputs share one name attribute.",
    ),
    dict(
        id="radio-filled",
        name="Radio filled",
        family="Radio",
        tags=["radio", "filled", "bold"],
        html='''<div class="check-radio-filled" role="radiogroup" aria-label="Delivery speed">
<label class="check-radio-filled__item"><input class="check-radio-filled__input" type="radio" name="check-radio-filled"><span class="check-radio-filled__dot"></span>Standard, 3–5 days</label>
<label class="check-radio-filled__item"><input class="check-radio-filled__input" type="radio" name="check-radio-filled" checked><span class="check-radio-filled__dot"></span>Express, next day</label>
<label class="check-radio-filled__item"><input class="check-radio-filled__input" type="radio" name="check-radio-filled"><span class="check-radio-filled__dot"></span>Pick up in store</label>
</div>''',
        css='''.check-radio-filled { display: flex; flex-direction: column; gap: 10px; color: var(--fg, #111318); font-size: 14px; line-height: 1.4; }
.check-radio-filled__item { position: relative; display: inline-flex; align-items: center; gap: 10px; cursor: pointer; user-select: none; }
.check-radio-filled__input { position: absolute; opacity: 0; width: 1px; height: 1px; margin: 0; pointer-events: none; }
.check-radio-filled__dot { flex: 0 0 auto; display: grid; place-items: center; width: 20px; height: 20px; border: 2px solid var(--muted, #6b7280); border-radius: 50%; background: var(--bg, #fff); transition: background-color .15s, border-color .15s; }
.check-radio-filled__dot::after { content: ""; width: 7px; height: 7px; border-radius: 50%; background: var(--on-accent, #fff); opacity: 0; transition: opacity .12s; }
.check-radio-filled__item:hover .check-radio-filled__dot { border-color: var(--accent, #2f62e8); }
.check-radio-filled__item:active .check-radio-filled__dot { transform: scale(.94); }
.check-radio-filled__input:checked + .check-radio-filled__dot { background: var(--accent, #2f62e8); border-color: var(--accent, #2f62e8); }
.check-radio-filled__input:checked + .check-radio-filled__dot::after { opacity: 1; }
.check-radio-filled__input:focus-visible + .check-radio-filled__dot { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }''',
        note="The whole circle fills and the dot is knocked out in the on-accent colour: heavier than the classic ring, easier to spot in a long list.",
    ),
    dict(
        id="segmented-pills",
        name="Segmented pills",
        family="Radio",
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
.check-segmented-pills__text { display: inline-flex; align-items: center; height: 32px; padding: 0 14px; border-radius: 999px; color: var(--muted, #6b7280); font-weight: 500; white-space: nowrap; transition: background-color .15s, color .15s; }
.check-segmented-pills__pill:hover .check-segmented-pills__text { color: var(--fg, #111318); }
.check-segmented-pills__input:checked + .check-segmented-pills__text { background: var(--fg, #111318); color: var(--bg, #fff); }
.check-segmented-pills__input:focus-visible + .check-segmented-pills__text { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }''',
        note="A radio group dressed as a segmented control. Arrow keys move between options for free because the inputs are real radios.",
    ),
    dict(
        id="swatch-radios",
        name="Swatch radios",
        family="Radio",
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
@media (prefers-reduced-motion: reduce) { .check-swatch-radios__swatch, .check-swatch-radios__swatch::after { transition: none; } .check-swatch-radios__item:hover .check-swatch-radios__swatch { transform: none; } }''',
        note="Each input carries an aria-label because the visible label is only a colour. The selected ring uses --fg so it works on both canvases; the white dot adds a second cue.",
    ),
]
