"""Tooltips, covered end to end. The anatomy, the looks, the panel controls, every state and the edge cases live in
styles/_tooltip_model.py; tools/build.py renders them into the complete component page. STYLES keeps the default of
each look (for counts, the home tile and styles.css) plus the one-job patterns below, which are hand-built and
copied as they are."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_tooltip_model", _P(__file__).with_name("_tooltip_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    slug="tooltip",
    name='Tooltips',
    short='Tooltips',
    prefix="tip",
    blurb='Tooltips covered end to end: seven looks, four placements that mirror in right-to-left, names for icon buttons and descriptions for text buttons, shortcuts, and disabled triggers that still explain themselves.',
    families=MODEL.FAMILIES + (["Pattern"] if True else []),
)


def _trigger(base, extra=""):
    """Shared trigger button: 36px, hairline, hover fill, visible focus ring."""
    return (
        f".{base}__trigger {{ height: 36px; padding: 0 14px; border: 1px solid var(--line, #e5e7eb); border-radius: 8px; "
        f"background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; font-weight: 500; font-size: 14px; line-height: 1; white-space: nowrap; "
        f"cursor: pointer; transition: background-color .15s; {extra}}}\n"
        f".{base}__trigger:hover {{ background: var(--bg-2, #f4f5f7); }}\n"
        f".{base}__trigger:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}"
    )

def _show(base, part="__bubble", extra=""):
    """Hover, focus-within and the --open preview modifier all reveal the bubble."""
    return (
        f".{base}:hover .{base}{part}, .{base}:focus-within .{base}{part}, .{base}--open .{base}{part} "
        f"{{ opacity: 1; visibility: visible; {extra}}}"
    )

def _note(base):
    return f"Remove {base}--open: the tooltip shows on hover and focus."
HIDDEN = "opacity: 0; visibility: hidden; transition: opacity .15s, visibility .15s;"
# FG-13 (1.4.13): an invisible frame round the bubble covers the gap to the trigger, so the pointer can move onto it
def _bridge(base, pseudo="::before"):
    return f'.{base}__bubble{pseudo} {{ content: ""; position: absolute; inset: -14px; z-index: -1; }}'


LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "tooltip"],
         html=MODEL.render(L, MODEL.compose(None, None, [p["id"] for p in MODEL.PARTS if p.get("on")]), L["id"]), css=MODEL.look_css(L), note=L["note"], look=True)
    for L in MODEL.LOOKS
]

PATTERNS = [
    dict(
        id="dark-compact",
        name="Dark compact",
        family="Pattern",
        tags=["dark", "arrow", "above"],
        html='''<span class="tip-dark-compact tip-dark-compact--open">
  <button class="tip-dark-compact__trigger" type="button">Share</button>
  <span class="tip-dark-compact__bubble" role="tooltip">Copy a link anyone can open</span>
</span>''',
        css=f'''.tip-dark-compact {{ position: relative; display: inline-flex; }}
{_trigger("tip-dark-compact")}
.tip-dark-compact__bubble {{ position: absolute; left: 50%; bottom: calc(100% + 8px); transform: translateX(-50%); padding: 6px 10px; border-radius: 6px; background: var(--fg, #111318); color: var(--bg, #fff); font: inherit; font-weight: 400; font-size: 12px; line-height: 1.4; white-space: nowrap; {HIDDEN} }}
.tip-dark-compact__bubble::after {{ content: ""; position: absolute; top: 100%; left: 50%; margin-left: -5px; border: 5px solid transparent; border-top-color: var(--fg, #111318); }}
{_show("tip-dark-compact")}
{_bridge("tip-dark-compact")}''',
        note=_note("tip-dark-compact"),
    ),
    dict(
        id="glass",
        name="Frosted glass",
        family="Pattern",
        tags=["glass", "blur", "translucent"],
        html='''<span class="tip-glass tip-glass--open">
  <button class="tip-glass__trigger" type="button">Preview</button>
  <span class="tip-glass__bubble" role="tooltip">Opens in a side panel</span>
</span>''',
        css=f'''.tip-glass {{ position: relative; display: inline-flex; }}
{_trigger("tip-glass")}
.tip-glass__bubble {{ position: absolute; left: 50%; bottom: calc(100% + 8px); transform: translateX(-50%); padding: 6px 10px; border: 1px solid color-mix(in srgb, var(--fg, #111318) 14%, transparent); border-radius: 8px; background: color-mix(in srgb, var(--bg, #fff) 72%, transparent); -webkit-backdrop-filter: blur(10px); backdrop-filter: blur(10px); color: var(--fg, #111318); font: inherit; font-weight: 500; font-size: 12px; line-height: 1.4; white-space: nowrap; box-shadow: 0 8px 24px -12px rgba(0, 0, 0, .35), inset 0 1px 0 color-mix(in srgb, var(--bg, #fff) 60%, transparent); {HIDDEN} }}
{_show("tip-glass")}
{_bridge("tip-glass")}''',
        note=_note("tip-glass") + " The blur only shows over content; on a plain canvas it reads as a soft light tooltip.",
    ),
    dict(
        id="scale-in",
        name="Scale from arrow",
        family="Pattern",
        tags=["scale", "origin", "dark"],
        html='''<span class="tip-scale-in tip-scale-in--open">
  <button class="tip-scale-in__trigger" type="button">Pin</button>
  <span class="tip-scale-in__bubble" role="tooltip">Keep this at the top</span>
</span>''',
        css=f'''.tip-scale-in {{ position: relative; display: inline-flex; }}
{_trigger("tip-scale-in")}
.tip-scale-in__bubble {{ position: absolute; left: 50%; bottom: calc(100% + 8px); transform: translateX(-50%) scale(.85); transform-origin: 50% calc(100% + 5px); padding: 6px 10px; border-radius: 6px; background: var(--fg, #111318); color: var(--bg, #fff); font: inherit; font-weight: 400; font-size: 12px; line-height: 1.4; white-space: nowrap; opacity: 0; visibility: hidden; transition: opacity .15s, visibility .15s, transform .15s cubic-bezier(.2, .8, .2, 1); }}
.tip-scale-in__bubble::after {{ content: ""; position: absolute; top: 100%; left: 50%; margin-left: -5px; border: 5px solid transparent; border-top-color: var(--fg, #111318); }}
{_show("tip-scale-in", extra="transform: translateX(-50%) scale(1); ")}
{_bridge("tip-scale-in")}
@media (prefers-reduced-motion: reduce) {{ .tip-scale-in__bubble {{ transform: translateX(-50%); transition: opacity .15s, visibility .15s; }} }}''',
        note=_note("tip-scale-in") + " The origin sits at the arrow tip, so the bubble grows out of the trigger.",
    ),
    dict(
        id="hover-card",
        name="Hover card",
        family="Pattern",
        tags=["avatar", "person", "below"],
        html='''<span class="tip-hover-card tip-hover-card--open">
  <button class="tip-hover-card__trigger" type="button">Priya Natarajan</button>
  <span class="tip-hover-card__bubble" role="tooltip">
    <span class="tip-hover-card__avatar" aria-hidden="true">PN</span>
    <span class="tip-hover-card__meta"><strong class="tip-hover-card__name">Priya Natarajan</strong><span class="tip-hover-card__role">Support lead · Online</span></span>
  </span>
</span>''',
        css=f'''.tip-hover-card {{ position: relative; display: inline-flex; }}
.tip-hover-card__trigger {{ padding: 4px 2px; border: 0; border-radius: 4px; background: none; color: var(--accent, #2f62e8); font: inherit; font-weight: 500; font-size: 14px; line-height: 1.2; text-decoration: underline; text-decoration-color: transparent; text-underline-offset: 3px; white-space: nowrap; cursor: pointer; transition: text-decoration-color .15s; }}
.tip-hover-card__trigger:hover {{ text-decoration-color: currentColor; }}
.tip-hover-card__trigger:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.tip-hover-card__bubble {{ position: absolute; left: 50%; top: calc(100% + 8px); transform: translateX(-50%); display: flex; align-items: center; gap: 10px; width: max-content; padding: 8px 12px 8px 8px; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; font-weight: 400; font-size: 12px; line-height: 1.4; text-align: left; box-shadow: 0 8px 24px -12px rgba(0, 0, 0, .3); {HIDDEN} }}
.tip-hover-card__avatar {{ display: inline-grid; place-items: center; width: 32px; height: 32px; border-radius: 50%; background: var(--accent, #2f62e8); color: var(--on-accent, #fff); font: inherit; font-weight: 600; font-size: 12px; line-height: 1; }}
.tip-hover-card__meta {{ display: flex; flex-direction: column; gap: 1px; }}
.tip-hover-card__name {{ font: inherit; font-weight: 600; font-size: 13px; line-height: 1.3; }}
.tip-hover-card__role {{ color: var(--muted, #666e7b); }}
{_show("tip-hover-card")}
{_bridge("tip-hover-card")}''',
        note=_note("tip-hover-card") + " A name as the trigger, the card below it; in a product the card often holds a Message action too.",
    ),
    dict(
        id="popover",
        name="Popover close",
        family="Pattern",
        tags=["popover", "header", "dismiss"],
        html='''<span class="tip-popover">
  <button class="tip-popover__trigger" type="button" aria-expanded="true">Seats: 8 of 10</button>
  <span class="tip-popover__bubble" role="dialog" aria-label="About seats">
    <span class="tip-popover__head"><strong class="tip-popover__title">Seats</strong><button class="tip-popover__close" type="button" aria-label="Close">×</button></span>
    <span class="tip-popover__text">Two seats are still free.</span>
  </span>
</span>''',
        css=f'''.tip-popover {{ position: relative; display: inline-flex; }}
{_trigger("tip-popover")}
.tip-popover__bubble {{ position: absolute; left: 50%; bottom: calc(100% + 8px); transform: translateX(-50%); display: flex; flex-direction: column; gap: 2px; width: 220px; padding: 6px 6px 8px 12px; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; font-weight: 400; font-size: 12px; line-height: 1.4; text-align: left; box-shadow: 0 10px 30px -12px rgba(0, 0, 0, .3); opacity: 0; visibility: hidden; transition: opacity .15s, visibility .15s; }}
.tip-popover__head {{ display: flex; align-items: center; justify-content: space-between; gap: 8px; }}
.tip-popover__title {{ font: inherit; font-weight: 600; font-size: 13px; line-height: 1.3; }}
.tip-popover__close {{ display: inline-grid; place-items: center; width: 24px; height: 24px; border: 0; border-radius: 6px; background: none; color: var(--muted, #666e7b); font: inherit; font-weight: 400; font-size: 18px; line-height: 1; cursor: pointer; transition: background-color .15s, color .15s; }}
.tip-popover__close:hover {{ background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); }}
.tip-popover__close:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 1px; }}
.tip-popover__text {{ color: var(--muted, #666e7b); padding-right: 4px; }}
.tip-popover:has(> .tip-popover__trigger[aria-expanded="true"]) .tip-popover__bubble, .tip-popover--open .tip-popover__bubble {{ opacity: 1; visibility: visible; }}''',
        note="Opens on click, not hover, because it holds a button: the trigger carries aria-expanded (set it to false to ship it closed). tooltip.js toggles it, and the close button or Esc shuts it and returns focus to the trigger. Uses role=dialog, not tooltip. For a panel with a form, a list of actions or more than a sentence, use Popovers.",
    ),
    dict(
        id="coachmark",
        name="Coachmark",
        family="Pattern",
        tags=["onboarding", "accent", "cta"],
        html='''<span class="tip-coachmark">
  <button class="tip-coachmark__trigger" type="button" aria-expanded="true">Columns</button>
  <span class="tip-coachmark__bubble" role="dialog" aria-label="Tip">
    <span class="tip-coachmark__text">New: drag to reorder columns</span>
    <button class="tip-coachmark__cta" type="button">Got it</button>
  </span>
</span>''',
        css=f'''.tip-coachmark {{ position: relative; display: inline-flex; }}
{_trigger("tip-coachmark")}
.tip-coachmark__bubble {{ position: absolute; left: 50%; top: calc(100% + 10px); transform: translateX(-50%); display: flex; align-items: center; gap: 10px; padding: 8px 8px 8px 12px; border-radius: 8px; background: var(--accent, #2f62e8); color: var(--on-accent, #fff); font: inherit; font-weight: 500; font-size: 12px; line-height: 1.4; white-space: nowrap; box-shadow: 0 8px 20px -10px rgba(47, 98, 232, .6); opacity: 0; visibility: hidden; transition: opacity .15s, visibility .15s; }}
.tip-coachmark__bubble::after {{ content: ""; position: absolute; bottom: 100%; left: 50%; margin-left: -6px; border: 6px solid transparent; border-bottom-color: var(--accent, #2f62e8); }}
.tip-coachmark__cta {{ height: 26px; padding: 0 10px; border: 0; border-radius: 6px; background: var(--on-accent, #fff); color: var(--accent, #2f62e8); font: inherit; font-weight: 600; font-size: 12px; line-height: 1; cursor: pointer; transition: opacity .15s; }}
.tip-coachmark__cta:hover {{ opacity: .9; }}
.tip-coachmark__cta:focus-visible {{ outline: 2px solid var(--on-accent, #fff); outline-offset: 2px; }}
.tip-coachmark:has(> .tip-coachmark__trigger[aria-expanded="true"]) .tip-coachmark__bubble, .tip-coachmark--open .tip-coachmark__bubble {{ opacity: 1; visibility: visible; }}''',
        note="Opens on click, not hover: the trigger carries aria-expanded (ship it false, or set it true once for a new user). tooltip.js toggles it; Got it or Esc closes it and returns focus to the trigger. Show once per user and record the dismissal. For a tip that points at part of a screen, or a tour of several, use Coachmarks.",
    ),
    dict(
        id="step-counter",
        name="Step counter",
        family="Pattern",
        tags=["progress", "steps", "dark"],
        html='''<span class="tip-step-counter tip-step-counter--open">
  <button class="tip-step-counter__trigger" type="button">Next</button>
  <span class="tip-step-counter__bubble" role="tooltip"><span class="tip-step-counter__count">3 of 5</span>Invite your team</span>
</span>''',
        css=f'''.tip-step-counter {{ position: relative; display: inline-flex; }}
{_trigger("tip-step-counter")}
.tip-step-counter__bubble {{ position: absolute; left: 50%; bottom: calc(100% + 8px); transform: translateX(-50%); display: inline-flex; align-items: center; gap: 8px; padding: 5px 10px 5px 5px; border-radius: 6px; background: var(--fg, #111318); color: var(--bg, #fff); font: inherit; font-weight: 400; font-size: 12px; line-height: 1.4; white-space: nowrap; {HIDDEN} }}
.tip-step-counter__bubble::after {{ content: ""; position: absolute; top: 100%; left: 50%; margin-left: -5px; border: 5px solid transparent; border-top-color: var(--fg, #111318); }}
.tip-step-counter__count {{ padding: 3px 6px; border-radius: 4px; background: var(--accent, #2f62e8); color: var(--on-accent, #fff); font: inherit; font-weight: 600; font-size: 11px; line-height: 1; font-variant-numeric: tabular-nums; }}
{_show("tip-step-counter")}
{_bridge("tip-step-counter")}''',
        note=_note("tip-step-counter") + " For guided tours: the count tells people how much is left before they commit.",
    ),
    dict(
        id="definition",
        name="Inline definition",
        family="Pattern",
        tags=["inline", "term", "dotted"],
        html='''<p class="tip-definition">Fees use <span class="tip-definition__term tip-definition--open"><button class="tip-definition__trigger" type="button">proration</button><span class="tip-definition__bubble" role="tooltip">Only the days left in the cycle</span></span> mid-cycle.</p>''',
        css=f'''.tip-definition {{ margin: 0; font: inherit; font-weight: 400; font-size: 14px; line-height: 1.5; color: var(--fg, #111318); }}
.tip-definition__term {{ position: relative; display: inline-block; }}
.tip-definition__trigger {{ padding: 0; border: 0; border-radius: 2px; background: none; color: inherit; font: inherit; text-decoration: underline dotted; text-decoration-color: var(--accent, #2f62e8); text-decoration-thickness: 1.5px; text-underline-offset: 3px; cursor: help; transition: text-decoration-color .15s; }}
.tip-definition__trigger:hover {{ text-decoration-style: solid; }}
.tip-definition__trigger:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.tip-definition__bubble {{ position: absolute; left: 50%; bottom: calc(100% + 8px); transform: translateX(-50%); padding: 6px 10px; border-radius: 6px; background: var(--fg, #111318); color: var(--bg, #fff); font: inherit; font-weight: 400; font-size: 12px; line-height: 1.4; white-space: nowrap; {HIDDEN} }}
.tip-definition__bubble::after {{ content: ""; position: absolute; top: 100%; left: 50%; margin-left: -5px; border: 5px solid transparent; border-top-color: var(--fg, #111318); }}
.tip-definition__term:hover .tip-definition__bubble, .tip-definition__term:focus-within .tip-definition__bubble, .tip-definition--open .tip-definition__bubble {{ opacity: 1; visibility: visible; }}
{_bridge("tip-definition")}''',
        note=_note("tip-definition") + " The term is a button, not an abbr, so keyboard users can reach it.",
    ),
]

STYLES = LOOK_STYLES + PATTERNS


# Creative set: styles/_creative.py and styles/_creative_*.py
import importlib.util as _cu
from pathlib import Path as _CP
_cs = _cu.spec_from_file_location("_creative", _CP(__file__).with_name("_creative.py"))
_creative = _cu.module_from_spec(_cs)
_cs.loader.exec_module(_creative)
if _creative.CREATIVE.get("tooltip"):
    STYLES = list(STYLES) + _creative.CREATIVE["tooltip"]
    COMPONENT["families"] = list(COMPONENT["families"]) + ["Creative"]

# Spotlight set: styles/_spotlight.py
import importlib.util as _su
from pathlib import Path as _SP
_ss = _su.spec_from_file_location("_spotlight", _SP(__file__).with_name("_spotlight.py"))
_spotlight = _su.module_from_spec(_ss)
_ss.loader.exec_module(_spotlight)
if _spotlight.SPOTLIGHT.get("tooltip"):
    STYLES = list(STYLES) + _spotlight.SPOTLIGHT["tooltip"]
    COMPONENT["families"] = list(COMPONENT["families"]) + ["Spotlight"]

# Curation (styles/_retired.py): styles that are dated, repeat another style's idea or belong to another component
# are taken off the page here. Their definitions stay above, so removing one line from the list brings one back.
import importlib.util as _ru
from pathlib import Path as _RP
_rs = _ru.spec_from_file_location("_retired", _RP(__file__).with_name("_retired.py"))
_retired = _ru.module_from_spec(_rs)
_rs.loader.exec_module(_retired)
STYLES = _retired.keep(COMPONENT["slug"], STYLES, globals().get("MODEL"), COMPONENT)
