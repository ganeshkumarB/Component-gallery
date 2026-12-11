"""Toggles and switches, covered end to end. The anatomy, the seven looks, layouts, sizes, every state and the
edge cases live in styles/_toggle_model.py; tools/build.py renders them into the complete component page. STYLES
keeps the default of each look (for counts, the home tile and styles.css) plus the one-job patterns below,
which are hand-built and copied as they are. Every switch here carries role="switch"."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_toggle_model", _P(__file__).with_name("_toggle_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    slug="toggle",
    name="Toggles & switches",
    prefix="toggle",
    blurb="Switches covered end to end: seven looks, two layouts, three sizes, saving and failed states, and the edge cases real settings pages hit.",
    families=MODEL.FAMILIES + ["Pattern"],
)


def _svg(cls, body, size=14):
    return (f'<svg class="{cls}" aria-hidden="true" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
            f'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{body}</svg>')
_CHECK = '<path d="m5 12 4 4L19 7"/>'
_CROSS = '<path d="M18 6 6 18M6 6l12 12"/>'
_LIST = '<path d="M8 6h13M8 12h13M8 18h13M3 6h.01M3 12h.01M3 18h.01"/>'
_GRID = '<path d="M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z"/>'

def _hide(base):
    return f".{base}__input {{ position: absolute; opacity: 0; width: 1px; height: 1px; margin: 0; pointer-events: none; }}"


LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "switch", "settings"],
         html=MODEL.render(L, {}), css=MODEL.look_css(L), note=L["note"], look=True)
    for L in MODEL.LOOKS
]

PATTERNS = [
    dict(
        id="on-off-text",
        name="ON / OFF text",
        family="Pattern",
        tags=["text", "explicit", "state"],
        html='''<label class="toggle-on-off-text">
  <input class="toggle-on-off-text__input" type="checkbox" role="switch" checked>
  <span class="toggle-on-off-text__track"><span class="toggle-on-off-text__thumb"></span></span>
  <span class="toggle-on-off-text__text">Maintenance mode</span>
</label>''',
        css=f'''.toggle-on-off-text {{ position: relative; display: inline-flex; align-items: center; gap: 10px; color: var(--fg, #111318); font-size: 14px; font-weight: 500; line-height: 1.2; cursor: pointer; user-select: none; }}
{_hide("toggle-on-off-text")}
.toggle-on-off-text__track {{ position: relative; flex: none; width: 60px; height: 28px; border-radius: 14px; background: var(--muted, #6b7280); color: var(--bg, #fff); font-size: 11px; font-weight: 600; letter-spacing: .04em; transition: background-color .2s; }}
.toggle-on-off-text__track::before, .toggle-on-off-text__track::after {{ position: absolute; top: 0; line-height: 28px; }}
.toggle-on-off-text__track::before {{ content: "ON"; left: 10px; opacity: 0; transition: opacity .15s; }}
.toggle-on-off-text__track::after {{ content: "OFF"; right: 8px; transition: opacity .15s; }}
.toggle-on-off-text__thumb {{ position: absolute; top: 3px; left: 3px; width: 22px; height: 22px; border-radius: 50%; background: #fff; box-shadow: 0 1px 2px rgba(0, 0, 0, .3); transition: transform .2s; }}
.toggle-on-off-text:hover .toggle-on-off-text__thumb {{ box-shadow: 0 2px 5px rgba(0, 0, 0, .35); }}
.toggle-on-off-text__input:checked + .toggle-on-off-text__track {{ background: var(--accent, #2f62e8); color: var(--on-accent, #fff); }}
.toggle-on-off-text__input:checked + .toggle-on-off-text__track::before {{ opacity: 1; }}
.toggle-on-off-text__input:checked + .toggle-on-off-text__track::after {{ opacity: 0; }}
.toggle-on-off-text__input:checked + .toggle-on-off-text__track .toggle-on-off-text__thumb {{ transform: translateX(32px); }}
.toggle-on-off-text__input:focus-visible + .toggle-on-off-text__track {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.toggle-on-off-text__input:disabled + .toggle-on-off-text__track {{ opacity: .5; cursor: not-allowed; }}''',
        note="State in words for settings where a colour alone is too subtle (maintenance, billing, kill switches). Off text is --bg on --muted so it reads on both canvases.",
    ),
    dict(
        id="track-icons",
        name="Icons in track",
        family="Pattern",
        tags=["icon", "track", "explicit"],
        html='''<label class="toggle-track-icons">
  <input class="toggle-track-icons__input" type="checkbox" role="switch" checked>
  <span class="toggle-track-icons__track">''' + _svg("toggle-track-icons__on", _CHECK, 12) + _svg("toggle-track-icons__off", _CROSS, 12) + '''</span>
  <span class="toggle-track-icons__text">Require approval</span>
</label>''',
        css=f'''.toggle-track-icons {{ position: relative; display: inline-flex; align-items: center; gap: 10px; color: var(--fg, #111318); font-size: 14px; font-weight: 500; line-height: 1.2; cursor: pointer; user-select: none; }}
{_hide("toggle-track-icons")}
.toggle-track-icons__track {{ position: relative; flex: none; width: 50px; height: 28px; border-radius: 14px; background: var(--muted, #6b7280); color: var(--bg, #fff); transition: background-color .2s; }}
.toggle-track-icons__track svg {{ position: absolute; top: 8px; stroke-width: 3; }}
.toggle-track-icons__on {{ left: 8px; }}
.toggle-track-icons__off {{ right: 8px; }}
.toggle-track-icons__track::after {{ content: ""; position: absolute; top: 3px; left: 3px; width: 22px; height: 22px; border-radius: 50%; background: #fff; box-shadow: 0 1px 2px rgba(0, 0, 0, .3); transition: transform .2s; }}
.toggle-track-icons:hover .toggle-track-icons__track::after {{ box-shadow: 0 2px 5px rgba(0, 0, 0, .35); }}
.toggle-track-icons__input:checked + .toggle-track-icons__track {{ background: var(--accent, #2f62e8); color: var(--on-accent, #fff); }}
.toggle-track-icons__input:checked + .toggle-track-icons__track::after {{ transform: translateX(22px); }}
.toggle-track-icons__input:focus-visible + .toggle-track-icons__track {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.toggle-track-icons__input:disabled + .toggle-track-icons__track {{ opacity: .5; cursor: not-allowed; }}''',
        note="Check at the on end, cross at the off end; the thumb always covers the icon for the state you are not in.",
    ),
    dict(
        id="sun-moon",
        name="Sun and moon",
        family="Pattern",
        tags=["theme", "dark-mode", "illustrative"],
        html='''<label class="toggle-sun-moon">
  <input class="toggle-sun-moon__input" type="checkbox" role="switch">
  <span class="toggle-sun-moon__track"></span>
  <span class="toggle-sun-moon__text">Dark mode</span>
</label>''',
        css=f'''.toggle-sun-moon {{ position: relative; display: inline-flex; align-items: center; gap: 12px; color: var(--fg, #111318); font-size: 14px; font-weight: 500; line-height: 1.2; cursor: pointer; user-select: none; }}
{_hide("toggle-sun-moon")}
.toggle-sun-moon__track {{ position: relative; flex: none; box-sizing: border-box; width: 56px; height: 30px; overflow: hidden; border: 1px solid #7fa6d9; border-radius: 15px; background: #cfe3fb; transition: background-color .2s, border-color .2s; }}
.toggle-sun-moon__track::before {{ content: ""; position: absolute; top: 7px; left: 34px; width: 2px; height: 2px; border-radius: 50%; background: #fff; box-shadow: 8px 6px 0 0 #fff, 4px 14px 0 -0.5px #fff, 12px 1px 0 -0.5px #fff; opacity: 0; transition: opacity .2s; }}
.toggle-sun-moon__track::after {{ content: ""; position: absolute; top: 3px; left: 3px; width: 22px; height: 22px; border-radius: 50%; background: #f6b73c; box-shadow: 0 0 0 4px rgba(246, 183, 60, .35); transition: transform .2s, background-color .2s, box-shadow .2s; }}
.toggle-sun-moon:hover .toggle-sun-moon__track::after {{ box-shadow: 0 0 0 6px rgba(246, 183, 60, .35); }}
.toggle-sun-moon__input:checked + .toggle-sun-moon__track {{ background: #1b2440; border-color: #3a4870; }}
.toggle-sun-moon__input:checked + .toggle-sun-moon__track::before {{ opacity: 1; }}
.toggle-sun-moon__input:checked + .toggle-sun-moon__track::after {{ transform: translateX(26px); background: #eef2fb; box-shadow: inset -6px 3px 0 0 #b9c4e0; }}
.toggle-sun-moon:hover .toggle-sun-moon__input:checked + .toggle-sun-moon__track::after {{ box-shadow: inset -6px 3px 0 0 #b9c4e0, 0 0 0 4px rgba(238, 242, 251, .2); }}
.toggle-sun-moon__input:focus-visible + .toggle-sun-moon__track {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.toggle-sun-moon__input:disabled + .toggle-sun-moon__track {{ opacity: .5; cursor: not-allowed; }}
@media (prefers-reduced-motion: reduce) {{ .toggle-sun-moon__track, .toggle-sun-moon__track::before, .toggle-sun-moon__track::after {{ transition: none; }} }}''',
        note="Day sky with a sun, night sky with stars and a crescent (an inset shadow on the thumb). Own palette, bordered so it reads on both canvases; for theme switches only.",
    ),
    dict(
        id="stretch-thumb",
        name="Stretch thumb",
        family="Pattern",
        tags=["motion", "press", "tactile"],
        html='''<label class="toggle-stretch-thumb">
  <input class="toggle-stretch-thumb__input" type="checkbox" role="switch" checked>
  <span class="toggle-stretch-thumb__track"></span>
  <span class="toggle-stretch-thumb__text">Sound effects</span>
</label>''',
        css=f'''.toggle-stretch-thumb {{ position: relative; display: inline-flex; align-items: center; gap: 10px; color: var(--fg, #111318); font-size: 14px; font-weight: 500; line-height: 1.2; cursor: pointer; user-select: none; }}
{_hide("toggle-stretch-thumb")}
.toggle-stretch-thumb__track {{ position: relative; flex: none; width: 48px; height: 28px; border-radius: 14px; background: var(--muted, #6b7280); transition: background-color .2s; }}
.toggle-stretch-thumb__track::after {{ content: ""; position: absolute; top: 3px; left: 3px; width: 22px; height: 22px; border-radius: 11px; background: #fff; box-shadow: 0 1px 2px rgba(0, 0, 0, .3); transition: transform .2s, width .15s; }}
.toggle-stretch-thumb:hover .toggle-stretch-thumb__track::after {{ box-shadow: 0 2px 5px rgba(0, 0, 0, .35); }}
.toggle-stretch-thumb:active .toggle-stretch-thumb__track::after {{ width: 30px; }}
.toggle-stretch-thumb__input:checked + .toggle-stretch-thumb__track {{ background: var(--accent, #2f62e8); }}
.toggle-stretch-thumb__input:checked + .toggle-stretch-thumb__track::after {{ transform: translateX(20px); }}
.toggle-stretch-thumb:active .toggle-stretch-thumb__input:checked + .toggle-stretch-thumb__track::after {{ transform: translateX(12px); }}
.toggle-stretch-thumb__input:focus-visible + .toggle-stretch-thumb__track {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.toggle-stretch-thumb__input:disabled + .toggle-stretch-thumb__track {{ opacity: .5; cursor: not-allowed; }}
@media (prefers-reduced-motion: reduce) {{ .toggle-stretch-thumb__track::after {{ transition: none; }} }}''',
        note="The thumb widens while pressed, like iOS, then snaps to the other side on release. Pure CSS: :active on the label.",
    ),
    dict(
        id="neon-glow",
        name="Neon glow",
        family="Pattern",
        tags=["glow", "dark", "brand"],
        html='''<label class="toggle-neon-glow">
  <input class="toggle-neon-glow__input" type="checkbox" role="switch" checked>
  <span class="toggle-neon-glow__track"></span>
  <span class="toggle-neon-glow__text">Live preview</span>
</label>''',
        css=f'''.toggle-neon-glow {{ position: relative; display: inline-flex; align-items: center; gap: 12px; color: var(--fg, #111318); font-size: 14px; font-weight: 500; line-height: 1.2; cursor: pointer; user-select: none; }}
{_hide("toggle-neon-glow")}
.toggle-neon-glow__track {{ position: relative; flex: none; box-sizing: border-box; width: 50px; height: 28px; border: 1px solid #3b4566; border-radius: 14px; background: #0b1020; transition: border-color .2s, box-shadow .2s; }}
.toggle-neon-glow__track::after {{ content: ""; position: absolute; top: 3px; left: 3px; width: 20px; height: 20px; border-radius: 50%; background: #8b93a7; transition: transform .2s, background-color .2s, box-shadow .2s; }}
.toggle-neon-glow:hover .toggle-neon-glow__track {{ border-color: #5a6690; }}
.toggle-neon-glow__input:checked + .toggle-neon-glow__track {{ border-color: #22d3ee; box-shadow: 0 0 10px rgba(34, 211, 238, .45), inset 0 0 8px rgba(34, 211, 238, .25); }}
.toggle-neon-glow__input:checked + .toggle-neon-glow__track::after {{ transform: translateX(22px); background: #67e8f9; box-shadow: 0 0 8px 2px rgba(34, 211, 238, .7); }}
.toggle-neon-glow:hover .toggle-neon-glow__input:checked + .toggle-neon-glow__track {{ box-shadow: 0 0 14px rgba(34, 211, 238, .6), inset 0 0 8px rgba(34, 211, 238, .25); }}
.toggle-neon-glow__input:focus-visible + .toggle-neon-glow__track {{ outline: 2px solid #22d3ee; outline-offset: 2px; }}
.toggle-neon-glow__input:disabled + .toggle-neon-glow__track {{ opacity: .5; cursor: not-allowed; }}''',
        note="Always-dark track with a cyan glow when on; its own palette, so it works on either canvas but belongs in dark, media or developer UIs.",
    ),
    dict(
        id="slide-segment",
        name="Sliding segment",
        family="Pattern",
        tags=["segmented", "radio", "motion"],
        html='''<div class="toggle-slide-segment" role="radiogroup" aria-label="Billing period">
  <label class="toggle-slide-segment__opt"><input class="toggle-slide-segment__input" type="radio" name="toggle-slide-segment" checked><span class="toggle-slide-segment__text">Monthly</span></label>
  <label class="toggle-slide-segment__opt"><input class="toggle-slide-segment__input" type="radio" name="toggle-slide-segment"><span class="toggle-slide-segment__text">Yearly</span></label>
</div>''',
        css=f'''.toggle-slide-segment {{ position: relative; display: inline-grid; grid-template-columns: 1fr 1fr; padding: 3px; border-radius: 8px; background: var(--bg-2, #f4f5f7); box-shadow: inset 0 0 0 1px var(--line, #e5e7eb); color: var(--fg, #111318); font-size: 13px; font-weight: 500; line-height: 1; user-select: none; }}
.toggle-slide-segment::before {{ content: ""; position: absolute; top: 3px; left: 3px; width: calc(50% - 3px); height: calc(100% - 6px); border-radius: 6px; background: var(--bg, #fff); box-shadow: 0 1px 2px rgba(0, 0, 0, .15), 0 0 0 1px var(--line, #e5e7eb); transition: transform .2s ease-out; }}
.toggle-slide-segment:has(.toggle-slide-segment__opt:last-child .toggle-slide-segment__input:checked)::before {{ transform: translateX(100%); }}
.toggle-slide-segment__opt {{ position: relative; display: block; cursor: pointer; }}
{_hide("toggle-slide-segment")}
.toggle-slide-segment__text {{ position: relative; display: block; width: 88px; padding: 9px 0; border-radius: 6px; text-align: center; color: var(--muted, #6b7280); transition: color .15s; }}
.toggle-slide-segment__opt:hover .toggle-slide-segment__text {{ color: var(--fg, #111318); }}
.toggle-slide-segment__input:checked + .toggle-slide-segment__text {{ color: var(--fg, #111318); }}
.toggle-slide-segment__input:focus-visible + .toggle-slide-segment__text {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }}
@media (prefers-reduced-motion: reduce) {{ .toggle-slide-segment::before {{ transition: none; }} }}''',
        note="Two radios, one sliding card. The indicator is a pseudo-element on the group moved with :has(); the radios keep arrow-key switching for free.",
    ),
    dict(
        id="icon-segment",
        name="Icon segment",
        family="Pattern",
        tags=["segmented", "icon", "view"],
        html='''<div class="toggle-icon-segment" role="radiogroup" aria-label="View">
  <label class="toggle-icon-segment__opt"><input class="toggle-icon-segment__input" type="radio" name="toggle-icon-segment" aria-label="List view" checked><span class="toggle-icon-segment__btn">''' + _svg("toggle-icon-segment__icon", _LIST, 16) + '''</span></label>
  <label class="toggle-icon-segment__opt"><input class="toggle-icon-segment__input" type="radio" name="toggle-icon-segment" aria-label="Grid view"><span class="toggle-icon-segment__btn">''' + _svg("toggle-icon-segment__icon", _GRID, 16) + '''</span></label>
</div>''',
        css=f'''.toggle-icon-segment {{ display: inline-flex; border: 1px solid var(--line, #e5e7eb); border-radius: 8px; background: var(--bg, #fff); color: var(--fg, #111318); overflow: hidden; }}
.toggle-icon-segment__opt {{ position: relative; display: block; cursor: pointer; }}
.toggle-icon-segment__opt + .toggle-icon-segment__opt {{ border-left: 1px solid var(--line, #e5e7eb); }}
{_hide("toggle-icon-segment")}
.toggle-icon-segment__btn {{ display: grid; place-items: center; width: 40px; height: 36px; color: var(--muted, #6b7280); transition: background-color .15s, color .15s; }}
.toggle-icon-segment__opt:hover .toggle-icon-segment__btn {{ color: var(--fg, #111318); }}
.toggle-icon-segment__opt:active .toggle-icon-segment__btn {{ background: var(--bg-2, #f4f5f7); }}
.toggle-icon-segment__input:checked + .toggle-icon-segment__btn {{ background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); box-shadow: inset 0 -2px 0 var(--accent, #2f62e8); }}
.toggle-icon-segment__input:focus-visible + .toggle-icon-segment__btn {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }}''',
        note="Icon-only, so each radio carries an aria-label. The selected segment gets a fill and a 2px accent base line, not colour alone.",
    ),
    dict(
        id="pill-pair",
        name="Pill pair",
        family="Pattern",
        tags=["segmented", "pill", "accent"],
        html='''<div class="toggle-pill-pair" role="radiogroup" aria-label="Visibility">
  <label class="toggle-pill-pair__opt"><input class="toggle-pill-pair__input" type="radio" name="toggle-pill-pair"><span class="toggle-pill-pair__text">Public</span></label>
  <label class="toggle-pill-pair__opt"><input class="toggle-pill-pair__input" type="radio" name="toggle-pill-pair" checked><span class="toggle-pill-pair__text">Private</span></label>
</div>''',
        css=f'''.toggle-pill-pair {{ display: inline-flex; gap: 2px; padding: 2px; border: 1px solid var(--line, #e5e7eb); border-radius: 999px; background: var(--bg, #fff); color: var(--fg, #111318); font-size: 13px; font-weight: 500; line-height: 1; }}
.toggle-pill-pair__opt {{ position: relative; display: block; cursor: pointer; }}
{_hide("toggle-pill-pair")}
.toggle-pill-pair__text {{ display: block; padding: 9px 16px; border-radius: 999px; color: var(--muted, #6b7280); transition: background-color .15s, color .15s; }}
.toggle-pill-pair__opt:hover .toggle-pill-pair__text {{ color: var(--fg, #111318); background: var(--bg-2, #f4f5f7); }}
.toggle-pill-pair__input:checked + .toggle-pill-pair__text {{ background: var(--accent, #2f62e8); color: var(--on-accent, #fff); }}
.toggle-pill-pair__opt:hover .toggle-pill-pair__input:checked + .toggle-pill-pair__text {{ background: var(--accent, #2f62e8); }}
.toggle-pill-pair__input:focus-visible + .toggle-pill-pair__text {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}''',
        note="A two-choice switch where both options are named, for decisions that are not on/off (Public / Private, Buyer / Seller).",
    ),
]

STYLES = LOOK_STYLES + PATTERNS
