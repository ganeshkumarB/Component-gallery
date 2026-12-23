"""Loaders & progress, covered end to end. The anatomy, the looks, the panel controls, every state and the edge cases live in
styles/_loader_model.py; tools/build.py renders them into the complete component page. STYLES keeps the default of
each look (for counts, the home tile and styles.css) plus the one-job patterns below, which are hand-built and
copied as they are."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_loader_model", _P(__file__).with_name("_loader_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    slug="loader",
    name='Loaders & progress',
    short='Loaders',
    prefix="loader",
    blurb='Loaders covered end to end: one anatomy for bars and spinners in seven looks, determinate or not, a label that names the progress bar, and slow, done and failed announced once.',
    families=MODEL.FAMILIES + (["Pattern"] if True else []),
)

SR = (
    "position: absolute; width: 1px; height: 1px; margin: -1px; padding: 0; overflow: hidden; "
    "clip: rect(0 0 0 0); clip-path: inset(50%); white-space: nowrap; border: 0;"
)


LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "loader"],
         html=MODEL.pair(L), css=MODEL.look_css(L), note=L["note"], look=True)
    for L in MODEL.LOOKS
]

PATTERNS = [
    dict(
        id="ring",
        name="Ring spinner",
        family="Pattern",
        tags=["spinner", "classic", "minimal"],
        html='<span class="loader-ring" role="status"><span class="loader-ring__sr">Loading</span></span>',
        css=f'''.loader-ring {{ position: relative; display: inline-block; width: 36px; height: 36px; box-sizing: border-box; border: 3px solid var(--line, #e5e7eb); border-top-color: var(--accent, #2f62e8); border-radius: 50%; animation: loader-ring-spin .9s linear infinite; }}
.loader-ring__sr {{ {SR} }}
@keyframes loader-ring-spin {{ to {{ transform: rotate(360deg); }} }}
@media (prefers-reduced-motion: reduce) {{ .loader-ring {{ animation: none; }} }}''',
        note="The default spinner. The still fallback is a partial ring, which still reads as loading.",
    ),
    dict(
        id="dual-ring",
        name="Dual ring",
        family="Pattern",
        tags=["spinner", "counter-rotating", "layered"],
        html='<span class="loader-dual-ring" role="status" aria-label="Loading"></span>',
        css='''.loader-dual-ring { position: relative; display: inline-block; width: 40px; height: 40px; }
.loader-dual-ring::before, .loader-dual-ring::after { content: ""; position: absolute; inset: 0; box-sizing: border-box; border: 3px solid transparent; border-radius: 50%; }
.loader-dual-ring::before { border-top-color: var(--accent, #2f62e8); border-bottom-color: var(--accent, #2f62e8); animation: loader-dual-ring-spin 1.2s linear infinite; }
.loader-dual-ring::after { inset: 7px; border-left-color: var(--muted, #666e7b); border-right-color: var(--muted, #666e7b); animation: loader-dual-ring-spin .9s linear infinite reverse; }
@keyframes loader-dual-ring-spin { to { transform: rotate(360deg); } }
@media (prefers-reduced-motion: reduce) { .loader-dual-ring::before, .loader-dual-ring::after { animation: none; } }''',
    ),
    dict(
        id="orbit",
        name="Orbit",
        family="Pattern",
        tags=["spinner", "dot", "track"],
        html='<span class="loader-orbit" role="status" aria-label="Loading"><span class="loader-orbit__dot"></span></span>',
        css='''.loader-orbit { position: relative; display: inline-block; width: 40px; height: 40px; box-sizing: border-box; border: 2px solid var(--line, #e5e7eb); border-radius: 50%; }
.loader-orbit__dot { position: absolute; inset: -5px; animation: loader-orbit-turn 1.2s linear infinite; }
.loader-orbit__dot::before { content: ""; position: absolute; top: 0; left: 50%; width: 10px; height: 10px; margin-left: -5px; border-radius: 50%; background: var(--accent, #2f62e8); }
@keyframes loader-orbit-turn { to { transform: rotate(360deg); } }
@media (prefers-reduced-motion: reduce) { .loader-orbit__dot { animation: none; } }''',
    ),
    dict(
        id="bounce-dots",
        name="Bouncing dots",
        family="Pattern",
        tags=["dots", "bounce", "playful"],
        html='''<span class="loader-bounce-dots" role="status" aria-label="Loading">
  <span class="loader-bounce-dots__dot"></span><span class="loader-bounce-dots__dot"></span><span class="loader-bounce-dots__dot"></span>
</span>''',
        css='''.loader-bounce-dots { display: inline-flex; align-items: flex-end; gap: 6px; height: 24px; }
.loader-bounce-dots__dot { width: 8px; height: 8px; border-radius: 50%; background: var(--accent, #2f62e8); animation: loader-bounce-dots-hop .9s ease-in-out infinite; }
.loader-bounce-dots__dot:nth-child(2) { animation-delay: .15s; }
.loader-bounce-dots__dot:nth-child(3) { animation-delay: .3s; }
@keyframes loader-bounce-dots-hop { 0%, 100% { transform: translateY(0); } 40% { transform: translateY(-12px); } }
@media (prefers-reduced-motion: reduce) { .loader-bounce-dots__dot { animation: none; } }''',
    ),
    dict(
        id="typing-bubble",
        name="Typing dots",
        family="Pattern",
        tags=["dots", "chat", "bubble"],
        html='''<span class="loader-typing-bubble" role="status">
  <span class="loader-typing-bubble__dot"></span><span class="loader-typing-bubble__dot"></span><span class="loader-typing-bubble__dot"></span>
  <span class="loader-typing-bubble__sr">Someone is typing</span>
</span>''',
        css=f'''.loader-typing-bubble {{ position: relative; display: inline-flex; align-items: center; gap: 4px; padding: 10px 12px; border: 1px solid var(--line, #e5e7eb); border-radius: 16px 16px 16px 4px; background: var(--bg-2, #f4f5f7); }}
.loader-typing-bubble__dot {{ width: 6px; height: 6px; border-radius: 50%; background: var(--muted, #666e7b); animation: loader-typing-bubble-type 1.2s ease-in-out infinite; }}
.loader-typing-bubble__dot:nth-child(2) {{ animation-delay: .15s; }}
.loader-typing-bubble__dot:nth-child(3) {{ animation-delay: .3s; }}
.loader-typing-bubble__sr {{ {SR} }}
@keyframes loader-typing-bubble-type {{ 0%, 60%, 100% {{ transform: translateY(0); opacity: .5; }} 30% {{ transform: translateY(-4px); opacity: 1; }} }}
@media (prefers-reduced-motion: reduce) {{ .loader-typing-bubble__dot {{ animation: none; opacity: .7; }} }}''',
        note="Tail bottom-left for an incoming message; mirror the radius for outgoing.",
    ),
    dict(
        id="bar-striped",
        name="Striped progress",
        family="Pattern",
        tags=["bar", "stripes", "active"],
        html='''<span class="loader-bar-striped" role="progressbar" aria-valuenow="45" aria-valuemin="0" aria-valuemax="100" aria-label="Import progress">
  <span class="loader-bar-striped__fill"></span>
</span>''',
        css='''.loader-bar-striped { display: block; width: 200px; height: 10px; overflow: hidden; border-radius: 5px; background: var(--line, #e5e7eb); }
.loader-bar-striped__fill { display: block; width: 45%; height: 100%; border-radius: inherit; background: repeating-linear-gradient(-45deg, var(--accent, #2f62e8) 0 8px, color-mix(in srgb, var(--accent, #2f62e8) 72%, #fff) 8px 16px); background-size: 22.6px 100%; animation: loader-bar-striped-move .8s linear infinite; }
@keyframes loader-bar-striped-move { to { background-position: 22.6px 0; } }
@media (prefers-reduced-motion: reduce) { .loader-bar-striped__fill { animation: none; } }''',
        note="Moving stripes say “still working” on a long step whose percentage pauses.",
    ),
    dict(
        id="segmented-bar",
        name="Segmented bar",
        family="Pattern",
        tags=["bar", "blocks", "sequence"],
        html='''<span class="loader-segmented-bar" role="status" aria-label="Loading">
  <span class="loader-segmented-bar__seg"></span><span class="loader-segmented-bar__seg"></span><span class="loader-segmented-bar__seg"></span><span class="loader-segmented-bar__seg"></span><span class="loader-segmented-bar__seg"></span>
</span>''',
        css='''.loader-segmented-bar { display: inline-flex; gap: 4px; }
.loader-segmented-bar__seg { width: 24px; height: 8px; border-radius: 2px; background: var(--line, #e5e7eb); animation: loader-segmented-bar-light 1.5s ease-in-out infinite; }
.loader-segmented-bar__seg:nth-child(2) { animation-delay: .15s; }
.loader-segmented-bar__seg:nth-child(3) { animation-delay: .3s; }
.loader-segmented-bar__seg:nth-child(4) { animation-delay: .45s; }
.loader-segmented-bar__seg:nth-child(5) { animation-delay: .6s; }
@keyframes loader-segmented-bar-light { 0%, 70%, 100% { background: var(--line, #e5e7eb); } 15%, 45% { background: var(--accent, #2f62e8); } }
@media (prefers-reduced-motion: reduce) { .loader-segmented-bar__seg { animation: none; } .loader-segmented-bar__seg:nth-child(-n+3) { background: var(--accent, #2f62e8); } }''',
    ),
    dict(
        id="skeleton-lines",
        name="Skeleton lines",
        family="Pattern",
        tags=["skeleton", "shimmer", "text"],
        html='''<span class="loader-skeleton-lines" role="status" aria-busy="true" aria-label="Loading content">
  <span class="loader-skeleton-lines__line"></span><span class="loader-skeleton-lines__line"></span><span class="loader-skeleton-lines__line"></span>
</span>''',
        css='''.loader-skeleton-lines { display: flex; flex-direction: column; gap: 10px; width: 200px; }
.loader-skeleton-lines__line { height: 12px; border-radius: 6px; background: linear-gradient(90deg, var(--line, #e5e7eb) 25%, var(--bg-2, #f4f5f7) 50%, var(--line, #e5e7eb) 75%); background-size: 200% 100%; animation: loader-skeleton-lines-shimmer 1.4s ease-in-out infinite; }
.loader-skeleton-lines__line:nth-child(2) { width: 85%; }
.loader-skeleton-lines__line:nth-child(3) { width: 60%; }
@keyframes loader-skeleton-lines-shimmer { from { background-position: 200% 0; } to { background-position: -200% 0; } }
@media (prefers-reduced-motion: reduce) { .loader-skeleton-lines__line { animation: none; background: var(--line, #e5e7eb); } }''',
        note="Match line count and widths to the real content so the layout does not jump on load.",
    ),
    dict(
        id="skeleton-card",
        name="Skeleton card",
        family="Pattern",
        tags=["skeleton", "avatar", "list-item"],
        html='''<span class="loader-skeleton-card" role="status" aria-busy="true" aria-label="Loading content">
  <span class="loader-skeleton-card__avatar"></span>
  <span class="loader-skeleton-card__body"><span class="loader-skeleton-card__line"></span><span class="loader-skeleton-card__line"></span></span>
</span>''',
        css='''.loader-skeleton-card { display: flex; align-items: center; gap: 12px; width: 200px; }
.loader-skeleton-card__avatar, .loader-skeleton-card__line { background: linear-gradient(90deg, var(--line, #e5e7eb) 25%, var(--bg-2, #f4f5f7) 50%, var(--line, #e5e7eb) 75%); background-size: 200% 100%; animation: loader-skeleton-card-shimmer 1.4s ease-in-out infinite; }
.loader-skeleton-card__avatar { flex: none; width: 36px; height: 36px; border-radius: 50%; }
.loader-skeleton-card__body { flex: 1; display: flex; flex-direction: column; gap: 8px; }
.loader-skeleton-card__line { height: 10px; border-radius: 5px; }
.loader-skeleton-card__line:nth-child(2) { width: 55%; }
@keyframes loader-skeleton-card-shimmer { from { background-position: 200% 0; } to { background-position: -200% 0; } }
@media (prefers-reduced-motion: reduce) { .loader-skeleton-card__avatar, .loader-skeleton-card__line { animation: none; background: var(--line, #e5e7eb); } }''',
    ),
    dict(
        id="saving-button",
        name="Saving button",
        family="Pattern",
        tags=["button", "inline", "pending"],
        html='''<span class="loader-saving-button" role="status">
  <button class="loader-saving-button__btn" type="button" disabled aria-busy="true"><span class="loader-saving-button__spin" aria-hidden="true"></span>Saving…</button>
</span>''',
        css='''.loader-saving-button { display: inline-flex; }
.loader-saving-button__btn { display: inline-flex; align-items: center; gap: 8px; height: 36px; padding: 0 14px; border: 1px solid var(--line, #e5e7eb); border-radius: 8px; background: var(--bg, #fff); color: var(--muted, #666e7b); font: inherit; font-weight: 500; font-size: 14px; line-height: 1; white-space: nowrap; cursor: progress; }
.loader-saving-button__spin { width: 14px; height: 14px; box-sizing: border-box; border: 2px solid var(--line, #e5e7eb); border-top-color: var(--accent, #2f62e8); border-radius: 50%; animation: loader-saving-button-spin .8s linear infinite; }
@keyframes loader-saving-button-spin { to { transform: rotate(360deg); } }
@media (prefers-reduced-motion: reduce) { .loader-saving-button__spin { animation: none; } }''',
        note="Keep the button width fixed when swapping “Save” for “Saving…” so the layout does not shift.",
    ),
    dict(
        id="ellipsis-text",
        name="Loading ellipsis",
        family="Pattern",
        tags=["text", "ellipsis", "steps"],
        html='<p class="loader-ellipsis-text" role="status">Loading<span class="loader-ellipsis-text__dots" aria-hidden="true"></span></p>',
        css='''.loader-ellipsis-text { margin: 0; font: inherit; font-weight: 500; font-size: 14px; line-height: 1.4; color: var(--muted, #666e7b); }
.loader-ellipsis-text__dots { display: inline-block; width: 1.1em; text-align: left; }
.loader-ellipsis-text__dots::after { content: "..."; animation: loader-ellipsis-text-step 1.6s steps(1, end) infinite; }
@keyframes loader-ellipsis-text-step { 0% { content: ""; } 25% { content: "."; } 50% { content: ".."; } 75%, 100% { content: "..."; } }
@media (prefers-reduced-motion: reduce) { .loader-ellipsis-text__dots::after { animation: none; } }''',
        note="The dots span has a fixed width so the word does not shift as dots appear.",
    ),
]

STYLES = LOOK_STYLES + PATTERNS


# Creative set: styles/_creative.py and styles/_creative_*.py
import importlib.util as _cu
from pathlib import Path as _CP
_cs = _cu.spec_from_file_location("_creative", _CP(__file__).with_name("_creative.py"))
_creative = _cu.module_from_spec(_cs)
_cs.loader.exec_module(_creative)
if _creative.CREATIVE.get("loader"):
    STYLES = list(STYLES) + _creative.CREATIVE["loader"]
    COMPONENT["families"] = list(COMPONENT["families"]) + ["Creative"]

# Curation (styles/_retired.py): styles that are dated, repeat another style's idea or belong to another component
# are taken off the page here. Their definitions stay above, so removing one line from the list brings one back.
import importlib.util as _ru
from pathlib import Path as _RP
_rs = _ru.spec_from_file_location("_retired", _RP(__file__).with_name("_retired.py"))
_retired = _ru.module_from_spec(_rs)
_rs.loader.exec_module(_retired)
STYLES = _retired.keep(COMPONENT["slug"], STYLES, globals().get("MODEL"), COMPONENT)
