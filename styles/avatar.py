"""Avatars, covered end to end. The anatomy, the looks, the panel controls, every state and the edge cases live in
styles/_avatar_model.py; tools/build.py renders them into the complete component page. STYLES keeps the default of
each look (for counts, the home tile and styles.css) plus the one-job patterns below, which are hand-built and
copied as they are."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_avatar_model", _P(__file__).with_name("_avatar_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    slug="avatar",
    name='Avatars',
    short='Avatars',
    prefix="avatar",
    blurb='Avatars covered end to end: seven looks, one colour pair per person, four sizes, people and teams, presence that never rests on colour, counts, and unnamed, deactivated and loading people.',
    families=MODEL.FAMILIES + (["Pattern"] if True else []),
)




LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "avatar"],
         html=MODEL.people_row(L), css=MODEL.look_css(L), note=L["note"], look=True)
    for L in MODEL.LOOKS
]

PATTERNS = [
    dict(
        id="presence-set",
        name="Presence set",
        family="Pattern",
        tags=["status", "away", "busy", "offline"],
        html='''<div class="avatar-presence-set">
  <span class="avatar-presence-set__item"><span class="avatar-presence-set__face" role="img" aria-label="Priya Nair">PN</span><span class="avatar-presence-set__dot avatar-presence-set__dot--online" role="img" aria-label="Online"></span></span>
  <span class="avatar-presence-set__item"><span class="avatar-presence-set__face" role="img" aria-label="Jonas Weber">JW</span><span class="avatar-presence-set__dot avatar-presence-set__dot--away" role="img" aria-label="Away"></span></span>
  <span class="avatar-presence-set__item"><span class="avatar-presence-set__face" role="img" aria-label="Amara Okafor">AO</span><span class="avatar-presence-set__dot avatar-presence-set__dot--busy" role="img" aria-label="Busy"></span></span>
  <span class="avatar-presence-set__item"><span class="avatar-presence-set__face" role="img" aria-label="Luca Moretti">LM</span><span class="avatar-presence-set__dot avatar-presence-set__dot--offline" role="img" aria-label="Offline"></span></span>
</div>''',
        css='''.avatar-presence-set { display: inline-flex; gap: 16px; }
.avatar-presence-set__item { position: relative; display: inline-block; width: 40px; height: 40px; }
.avatar-presence-set__face { display: grid; place-items: center; width: 100%; height: 100%; border-radius: 50%; background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); font-size: 14px; font-weight: 600; line-height: 1; letter-spacing: .02em; box-shadow: inset 0 0 0 1px var(--line, #e5e7eb); }
.avatar-presence-set__dot { position: absolute; right: 0; bottom: 0; box-sizing: border-box; width: 11px; height: 11px; border-radius: 50%; box-shadow: 0 0 0 2px var(--bg, #fff); }
.avatar-presence-set__dot--online { background: #16a34a; }
.avatar-presence-set__dot--away { background: #f59e0b; }
.avatar-presence-set__dot--busy { background: #dc2626; }
.avatar-presence-set__dot--busy::after { content: ""; position: absolute; left: 2px; right: 2px; top: 4.5px; height: 2px; border-radius: 1px; background: #fff; }
.avatar-presence-set__dot--offline { background: var(--bg, #fff); border: 2px solid var(--muted, #666e7b); }''',
        note="Busy carries a bar and offline is hollow, so the four states are not colour-only. Each dot has its own accessible name.",
    ),
    dict(
        id="hexagon-clip",
        name="Hexagon clip",
        family="Pattern",
        tags=["hexagon", "clip-path", "initials"],
        html='<span class="avatar-hexagon-clip" role="img" aria-label="Sofia Alvarez">SA</span>',
        css='''.avatar-hexagon-clip { display: inline-grid; place-items: center; width: 44px; height: 44px; background: #ccfbf1; color: #115e59; font-size: 14px; font-weight: 600; line-height: 1; letter-spacing: .02em; clip-path: polygon(50% 0, 95% 25%, 95% 75%, 50% 100%, 5% 75%, 5% 25%); }''',
        note="clip-path removes the box, so outline-based focus rings vanish; if this becomes interactive, put the ring on a wrapper.",
    ),
    dict(
        id="selected-check",
        name="Selected check",
        family="Pattern",
        tags=["selected", "check", "overlay"],
        html='''<span class="avatar-selected-check" role="img" aria-label="Mei Tanaka, selected">
  <span class="avatar-selected-check__face" aria-hidden="true">MT</span>
  <span class="avatar-selected-check__overlay"><svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M20 6 9 17l-5-5"/></svg></span>
</span>''',
        css='''.avatar-selected-check { position: relative; display: inline-block; width: 40px; height: 40px; border-radius: 50%; outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }
.avatar-selected-check__face { display: grid; place-items: center; width: 100%; height: 100%; border-radius: 50%; background: #fce7f3; color: #9d174d; font-size: 14px; font-weight: 600; line-height: 1; letter-spacing: .02em; }
.avatar-selected-check__overlay { position: absolute; inset: 0; display: grid; place-items: center; border-radius: 50%; background: rgba(47, 98, 232, .78); color: #fff; }''',
        note="Ring plus a tinted overlay with a check: the selection survives at a glance and the check is readable over any underlying tint.",
    ),
    dict(
        id="stack-overflow",
        name="Stack overflow",
        family="Pattern",
        tags=["group", "stack", "counter"],
        html='''<div class="avatar-stack-overflow" role="group" aria-label="Assigned to 6 people">
  <span class="avatar-stack-overflow__item" role="img" aria-label="Priya Nair">PN</span>
  <span class="avatar-stack-overflow__item avatar-stack-overflow__item--b" role="img" aria-label="Jonas Weber">JW</span>
  <span class="avatar-stack-overflow__item avatar-stack-overflow__item--c" role="img" aria-label="Amara Okafor">AO</span>
  <span class="avatar-stack-overflow__item avatar-stack-overflow__item--more" aria-label="3 more people">+3</span>
</div>''',
        css='''.avatar-stack-overflow { display: inline-flex; padding-left: 8px; }
.avatar-stack-overflow__item { display: inline-grid; place-items: center; box-sizing: border-box; width: 36px; height: 36px; margin-left: -8px; border: 2px solid var(--bg, #fff); border-radius: 50%; background: #e0e7ff; color: #3730a3; font-size: 12px; font-weight: 600; line-height: 1; letter-spacing: .02em; }
.avatar-stack-overflow__item--b { background: #fce7f3; color: #9d174d; }
.avatar-stack-overflow__item--c { background: #ccfbf1; color: #115e59; }
.avatar-stack-overflow__item--more { background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); font-size: 12px; }''',
        note="Overlap is a quarter of the size and the 2px border is the canvas colour, so the stack reads as separate coins. Show at most three before the counter.",
    ),
    dict(
        id="name-row",
        name="Name row",
        family="Pattern",
        tags=["list", "name", "role"],
        html='''<div class="avatar-name-row">
  <span class="avatar-name-row__face" aria-hidden="true">LM</span>
  <span class="avatar-name-row__text">
    <span class="avatar-name-row__name">Luca Moretti</span>
    <span class="avatar-name-row__role">Head of Operations</span>
  </span>
</div>''',
        css='''.avatar-name-row { display: inline-flex; align-items: center; gap: 10px; color: var(--fg, #111318); }
.avatar-name-row__face { display: inline-grid; flex: none; place-items: center; width: 36px; height: 36px; border-radius: 50%; background: #ffedd5; color: #9a3412; font-size: 13px; font-weight: 600; line-height: 1; letter-spacing: .02em; }
.avatar-name-row__text { display: flex; flex-direction: column; min-width: 0; }
.avatar-name-row__name { font-size: 14px; font-weight: 600; line-height: 18px; }
.avatar-name-row__role { font-size: 12px; line-height: 16px; color: var(--muted, #666e7b); }''',
        note="The initials are aria-hidden here because the visible name already carries the accessible label.",
    ),
    dict(
        id="bot-mark",
        name="Bot mark",
        family="Pattern",
        tags=["bot", "system", "geometric"],
        html='''<span class="avatar-bot-mark" role="img" aria-label="Assistant bot">
  <svg aria-hidden="true" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="8" width="16" height="12" rx="3"/><path d="M12 4v4M9 14h.01M15 14h.01"/></svg>
</span>''',
        css='''.avatar-bot-mark { display: inline-grid; place-items: center; width: 40px; height: 40px; border-radius: 10px; background: var(--fg, #111318); color: var(--bg, #fff); }''',
        note="Square plus a line-drawn mark says 'system' next to round human avatars. Give automations a consistent mark across the product.",
    ),
    dict(
        id="pixel-face",
        name="Pixel face",
        family="Pattern",
        tags=["pixel", "retro", "fun"],
        html='''<span class="avatar-pixel-face" role="img" aria-label="Pixel avatar">
  <span class="avatar-pixel-face__px" aria-hidden="true"></span>
</span>''',
        css='''.avatar-pixel-face { position: relative; display: inline-block; width: 40px; height: 40px; padding: 4px; box-sizing: border-box; background: #fcd9b6; image-rendering: pixelated; overflow: hidden; }
.avatar-pixel-face__px { position: absolute; left: 4px; top: 4px; width: 4px; height: 4px; background: #3b2a1e; box-shadow: 4px 0 0 #3b2a1e, 8px 0 0 #3b2a1e, 12px 0 0 #3b2a1e, 16px 0 0 #3b2a1e, 20px 0 0 #3b2a1e, 24px 0 0 #3b2a1e, 28px 0 0 #3b2a1e, 0 4px 0 #3b2a1e, 28px 4px 0 #3b2a1e, 8px 12px 0 #1f2937, 20px 12px 0 #1f2937, 12px 20px 0 #b4463e, 16px 20px 0 #b4463e, 0 24px 0 #2563eb, 4px 24px 0 #2563eb, 24px 24px 0 #2563eb, 28px 24px 0 #2563eb, 0 28px 0 #2563eb, 4px 28px 0 #2563eb, 8px 28px 0 #2563eb, 20px 28px 0 #2563eb, 24px 28px 0 #2563eb, 28px 28px 0 #2563eb; }''',
        note="An 8x8 grid of 4px squares drawn with one element and a box-shadow list: hair, eyes, mouth and shirt. Change the shirt colour per user for cheap variety.",
    ),
    dict(
        id="story-ring",
        name="Story ring",
        family="Pattern",
        tags=["ring", "gradient", "unread"],
        html='''<span class="avatar-story-ring">
  <span class="avatar-story-ring__face" role="img" aria-label="Sofia Alvarez, new update">SA</span>
</span>''',
        css='''.avatar-story-ring { display: inline-grid; place-items: center; width: 44px; height: 44px; padding: 2px; box-sizing: border-box; border-radius: 50%; background: conic-gradient(from 210deg, #f59e0b, #db2777, #7c3aed, #f59e0b); }
.avatar-story-ring__face { display: grid; place-items: center; width: 100%; height: 100%; border: 2px solid var(--bg, #fff); border-radius: 50%; background: #ccfbf1; color: #115e59; font-size: 14px; font-weight: 600; line-height: 1; letter-spacing: .02em; box-sizing: border-box; }''',
        note="The gap between ring and face is a 2px border in the canvas colour, so it works on dark without a second variable.",
    ),
    dict(
        id="verified-tick",
        name="Verified tick",
        family="Pattern",
        tags=["verified", "badge", "check"],
        html='''<span class="avatar-verified-tick">
  <span class="avatar-verified-tick__face" role="img" aria-label="Jonas Weber">JW</span>
  <span class="avatar-verified-tick__badge" role="img" aria-label="Verified"><svg aria-hidden="true" width="9" height="9" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"><path d="M20 6 9 17l-5-5"/></svg></span>
</span>''',
        css='''.avatar-verified-tick { position: relative; display: inline-block; width: 40px; height: 40px; }
.avatar-verified-tick__face { display: grid; place-items: center; width: 100%; height: 100%; border-radius: 50%; background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); font-size: 14px; font-weight: 600; line-height: 1; letter-spacing: .02em; box-shadow: inset 0 0 0 1px var(--line, #e5e7eb); }
.avatar-verified-tick__badge { position: absolute; right: -2px; bottom: -2px; display: grid; place-items: center; width: 16px; height: 16px; border-radius: 50%; background: var(--accent, #2f62e8); color: var(--on-accent, #fff); box-shadow: 0 0 0 2px var(--bg, #fff); }''',
    ),
    dict(
        id="pressable",
        name="Pressable",
        family="Pattern",
        tags=["button", "interactive", "hover"],
        html='<button class="avatar-pressable" type="button" aria-label="PN, open Priya Nair’s profile">PN</button>',
        css='''.avatar-pressable { display: inline-grid; place-items: center; width: 40px; height: 40px; padding: 0; border: 0; border-radius: 50%; background: #e0e7ff; color: #3730a3; font-size: 14px; font-weight: 600; line-height: 1; letter-spacing: .02em; cursor: pointer; transition: transform .15s ease, box-shadow .15s ease; }
.avatar-pressable:hover { transform: translateY(-2px); box-shadow: 0 6px 14px -6px rgba(16, 24, 40, .35); }
.avatar-pressable:active { transform: translateY(0); box-shadow: none; }
.avatar-pressable:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }
@media (prefers-reduced-motion: reduce) { .avatar-pressable { transition: none; } .avatar-pressable:hover { transform: none; } }''',
        note="A real button, so it gets keyboard focus and a ring. Say what pressing it does in the label, not just the name.",
    ),
]

STYLES = LOOK_STYLES + PATTERNS


# Creative set: styles/_creative.py and styles/_creative_*.py
import importlib.util as _cu
from pathlib import Path as _CP
_cs = _cu.spec_from_file_location("_creative", _CP(__file__).with_name("_creative.py"))
_creative = _cu.module_from_spec(_cs)
_cs.loader.exec_module(_creative)
if _creative.CREATIVE.get("avatar"):
    STYLES = list(STYLES) + _creative.CREATIVE["avatar"]
    COMPONENT["families"] = list(COMPONENT["families"]) + ["Creative"]

# Curation (styles/_retired.py): styles that are dated, repeat another style's idea or belong to another component
# are taken off the page here. Their definitions stay above, so removing one line from the list brings one back.
import importlib.util as _ru
from pathlib import Path as _RP
_rs = _ru.spec_from_file_location("_retired", _RP(__file__).with_name("_retired.py"))
_retired = _ru.module_from_spec(_rs)
_rs.loader.exec_module(_retired)
STYLES = _retired.keep(COMPONENT["slug"], STYLES, globals().get("MODEL"), COMPONENT)
