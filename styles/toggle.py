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
    families=MODEL.FAMILIES + ["Pattern", "Creative"],
)


def _svg(cls, body, size=14):
    return (f'<svg class="{cls}" aria-hidden="true" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
            f'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{body}</svg>')
_CHECK = '<path d="m5 12 4 4L19 7"/>'
_CROSS = '<path d="M18 6 6 18M6 6l12 12"/>'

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
.toggle-on-off-text__track {{ position: relative; flex: none; width: 60px; height: 28px; border-radius: 14px; background: var(--muted, #666e7b); color: var(--bg, #fff); font-size: 11px; font-weight: 600; letter-spacing: .04em; transition: background-color .2s; }}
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
.toggle-track-icons__track {{ position: relative; flex: none; width: 50px; height: 28px; border-radius: 14px; background: var(--muted, #666e7b); color: var(--bg, #fff); transition: background-color .2s; }}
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
.toggle-sun-moon__track {{ position: relative; flex: none; box-sizing: border-box; width: 64px; height: 34px; overflow: hidden; border: 1px solid #6f86ad; border-radius: 17px; background: #dfe9f8; box-shadow: inset 0 2px 4px #8fa6cc99; transition: background-color .25s, box-shadow .25s; }}
.toggle-sun-moon__track::before {{ content: ""; position: absolute; top: 10px; left: 41px; box-sizing: border-box; width: 12px; height: 12px; border-radius: 50%; box-shadow: inset -4px 2px 0 0 #7086ab; transition: transform .25s, background-color .25s, box-shadow .25s; }}
.toggle-sun-moon__track::after {{ content: ""; position: absolute; top: 3px; left: 3px; width: 30px; height: 26px; border-radius: 13px; background: radial-gradient(circle at 50% 50%, #ffffff 0 5px, #ffffff00 5.6px), radial-gradient(circle at 50% 50%, #ffffff80 0 8px, #ffffff00 8.6px), linear-gradient(#f59a23, #ffc65c); box-shadow: 0 0 9px 1px #f7a93799; transition: transform .3s cubic-bezier(.3, 1.3, .5, 1), box-shadow .25s; }}
.toggle-sun-moon:hover .toggle-sun-moon__track::after {{ box-shadow: 0 0 13px 3px #f7a937b3; }}
.toggle-sun-moon__input:checked + .toggle-sun-moon__track {{ background: #131829; box-shadow: inset 0 2px 5px #000000; }}
.toggle-sun-moon__input:checked + .toggle-sun-moon__track::before {{ transform: translateX(-31px); background: #6b7ba6; box-shadow: none; }}
.toggle-sun-moon__input:checked + .toggle-sun-moon__track::after {{ transform: translateX(26px); background: radial-gradient(circle at 18px 11px, #2f62e8 0 5px, #2f62e800 5.6px), radial-gradient(circle at 15px 13px, #ffffff 0 6px, #ffffff00 6.6px), linear-gradient(#2350dc 40%, #6db2ff); box-shadow: 0 0 11px 1px #4d8dffb3; }}
.toggle-sun-moon:hover .toggle-sun-moon__input:checked + .toggle-sun-moon__track::after {{ box-shadow: 0 0 15px 3px #4d8dffcc; }}
.toggle-sun-moon__input:focus-visible + .toggle-sun-moon__track {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.toggle-sun-moon__input:disabled + .toggle-sun-moon__track {{ opacity: .5; cursor: not-allowed; }}
@media (prefers-reduced-motion: reduce) {{ .toggle-sun-moon__track, .toggle-sun-moon__track::before, .toggle-sun-moon__track::after {{ transition: none; }} }}''',
        note="A lamp in a groove: warm with a sun by day, blue with a crescent by night, with the other one waiting dimly at the far end. Its colours are its own and the edge is drawn, so it reads on a light and a dark page. For theme switches only.",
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
.toggle-stretch-thumb__track {{ position: relative; flex: none; width: 48px; height: 28px; border-radius: 14px; background: var(--muted, #666e7b); transition: background-color .2s; }}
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
.toggle-neon-glow__input:focus-visible + .toggle-neon-glow__track {{ outline: 2px solid color-mix(in srgb, #22d3ee 60%, var(--fg, #111318)); outline-offset: 2px; }}
.toggle-neon-glow__input:disabled + .toggle-neon-glow__track {{ opacity: .5; cursor: not-allowed; }}''',
        note="Always-dark track with a cyan glow when on; its own palette, so it works on either canvas but belongs in dark, media or developer UIs.",
    ),
]

_cspec = _u.spec_from_file_location("_creative", _P(__file__).with_name("_creative.py"))
_creative = _u.module_from_spec(_cspec)
_cspec.loader.exec_module(_creative)

STYLES = LOOK_STYLES + PATTERNS + _creative.CREATIVE["toggle"]

# Spotlight set: styles/_spotlight.py
import importlib.util as _su
from pathlib import Path as _SP
_ss = _su.spec_from_file_location("_spotlight", _SP(__file__).with_name("_spotlight.py"))
_spotlight = _su.module_from_spec(_ss)
_ss.loader.exec_module(_spotlight)
if _spotlight.SPOTLIGHT.get("toggle"):
    STYLES = list(STYLES) + _spotlight.SPOTLIGHT["toggle"]
    COMPONENT["families"] = list(COMPONENT["families"]) + ["Spotlight"]

# Curation (styles/_retired.py): styles that are dated, repeat another style's idea or belong to another component
# are taken off the page here. Their definitions stay above, so removing one line from the list brings one back.
import importlib.util as _ru
from pathlib import Path as _RP
_rs = _ru.spec_from_file_location("_retired", _RP(__file__).with_name("_retired.py"))
_retired = _ru.module_from_spec(_rs)
_rs.loader.exec_module(_retired)
STYLES = _retired.keep(COMPONENT["slug"], STYLES, globals().get("MODEL"), COMPONENT)
