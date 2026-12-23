"""Chat bubbles, covered end to end. The anatomy, the six looks, the panel controls, every state and the edge cases live
in styles/_chat_model.py; tools/build.py renders them into the complete component page. STYLES keeps the default of
each look (for counts, the home tile and styles.css) plus the four one-job patterns below, which are hand-built and
copied as they are. CSS only: the actions show on hover and focus, Show more is a native <details>."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_chat_model", _P(__file__).with_name("_chat_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    slug="chat",
    name="Chat bubbles",
    short="Chat",
    prefix="chat",
    blurb="Messages in a conversation, yours and theirs, with status, replies and reactions.",
    families=MODEL.FAMILIES + ["Pattern"],
)

LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "chat", "messages"],
         html=MODEL.render(L, {}, L["id"]), css=MODEL.look_css(L), note=L["note"], look=True)
    for L in MODEL.LOOKS
]

SR = "position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap;"
RING = "outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px;"
_PLAY = '<svg class="chat-voice__icon" aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="currentColor" stroke="currentColor" stroke-width="2" stroke-linejoin="round"><path d="M7 4.5v15l12-7.5z"/></svg>'
_DOWN = '<svg aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 5v14M6 13l6 6 6-6"/></svg>'
_WAVE = [30, 55, 80, 45, 65, 95, 70, 40, 60, 85, 50, 35, 70, 90, 60, 45, 75, 55, 30, 50, 65, 40, 25, 35]
_PLAYED = 7

PATTERNS = [
    dict(
        id="typing",
        name="Typing indicator",
        family="Pattern",
        tags=["typing", "presence", "group", "status"],
        html='''<div class="chat-typing">
  <p class="chat-typing__who"><span class="chat-typing__faces" aria-hidden="true"><span class="chat-typing__face">MC</span><span class="chat-typing__face">TP</span></span><span class="chat-typing__dots" aria-hidden="true"><span class="chat-typing__dot"></span><span class="chat-typing__dot"></span><span class="chat-typing__dot"></span></span><span>Maya and Theo are typing</span></p>
  <button class="chat-typing__jump" type="button">''' + _DOWN + '''<span>2 new messages</span></button>
</div>''',
        css=f'''.chat-typing {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px 12px; box-sizing: border-box; width: 420px; max-width: 100%; color: var(--muted, #666e7b); font-size: 13px; line-height: 18px; }}
.chat-typing__who {{ display: flex; align-items: center; gap: 8px; min-width: 0; margin: 0; }}
.chat-typing__faces {{ display: flex; flex: none; }}
.chat-typing__face {{ display: grid; place-items: center; width: 24px; height: 24px; border-radius: 50%; background: var(--bg-2, #f4f5f7); box-shadow: 0 0 0 2px var(--bg, #ffffff); color: var(--fg, #111318); font-size: 10px; font-weight: 600; }}
.chat-typing__face + .chat-typing__face {{ margin-inline-start: -6px; }}
.chat-typing__dots {{ display: inline-flex; flex: none; gap: 3px; }}
.chat-typing__dot {{ width: 5px; height: 5px; border-radius: 50%; background: currentColor; animation: chat-typing-dot 1.2s ease-in-out infinite; }}
.chat-typing__dot:nth-child(2) {{ animation-delay: .15s; }}
.chat-typing__dot:nth-child(3) {{ animation-delay: .3s; }}
@keyframes chat-typing-dot {{ 0%, 60%, 100% {{ opacity: .45; transform: none; }} 30% {{ opacity: 1; transform: translateY(-2px); }} }}
.chat-typing__jump {{ display: inline-flex; align-items: center; gap: 6px; box-sizing: border-box; min-height: 32px; padding-inline: 10px 12px; border: 0; border-radius: 999px; background: var(--accent, #2f62e8); color: var(--on-accent, #ffffff); font: inherit; font-weight: 600; white-space: nowrap; cursor: pointer; transition: background-color .15s; }}
.chat-typing__jump:hover {{ background: color-mix(in srgb, var(--accent, #2f62e8) 86%, var(--fg, #111318)); }}
.chat-typing__jump:active {{ transform: translateY(1px); }}
.chat-typing__jump:focus-visible {{ {RING} }}
.chat-typing__jump:disabled {{ opacity: .5; cursor: not-allowed; }}
@media (prefers-reduced-motion: reduce) {{ .chat-typing__dot {{ animation: none; }} .chat-typing__dot:nth-child(2) {{ opacity: .7; }} .chat-typing__jump {{ transition: none; }} .chat-typing__jump:active {{ transform: none; }} }}
@media (forced-colors: active) {{ .chat-typing__dot {{ forced-color-adjust: none; background: CanvasText; }} .chat-typing__jump {{ border: 1px solid ButtonText; }} }}''',
        note="The strip under a group conversation: who is typing, in words, with their initials and three dots; and a Jump button when new messages arrive while you've scrolled up. Typing isn't announced: it starts and stops every few seconds.",
    ),
    dict(
        id="divider",
        name="Day divider + unread line",
        family="Pattern",
        tags=["divider", "unread", "date", "history"],
        html='''<ol class="chat-divider">
  <li class="chat-divider__day"><h3 class="chat-divider__label"><time datetime="2026-12-19">Yesterday</time></h3></li>
  <li class="chat-divider__msg"><b>Maya Chen</b> Can you send the Q2 numbers in the morning?</li>
  <li class="chat-divider__day"><h3 class="chat-divider__label"><time datetime="2026-12-20">Today</time></h3></li>
  <li class="chat-divider__new"><span class="chat-divider__count">2 new messages</span><button class="chat-divider__mark" type="button">Mark as read</button></li>
  <li class="chat-divider__msg"><b>Maya Chen</b> Morning! Is the forecast ready for 11:00?</li>
</ol>''',
        css=f'''.chat-divider {{ display: grid; gap: 8px; box-sizing: border-box; width: 420px; max-width: 100%; margin: 0; padding: 0; color: var(--fg, #111318); font-size: 14px; line-height: 20px; list-style: none; }}
.chat-divider__day, .chat-divider__new {{ display: flex; align-items: center; gap: 12px; margin-block-start: 8px; }}
.chat-divider__day::before, .chat-divider__day::after, .chat-divider__new::after {{ content: ""; flex: 1 1 0; border-block-start: 1px solid var(--line, #e5e7eb); }}
.chat-divider__label {{ margin: 0; padding: 2px 10px; border: 1px solid var(--line, #e5e7eb); border-radius: 999px; color: var(--muted, #666e7b); font-size: 12px; font-weight: 600; line-height: 16px; }}
.chat-divider__new {{ color: var(--accent, #2f62e8); font-size: 12px; font-weight: 700; }}
.chat-divider__new::after {{ order: 1; border-block-start: 1px solid var(--accent, #2f62e8); }}
.chat-divider__mark {{ order: 2; display: inline-flex; align-items: center; min-height: 24px; padding-inline: 6px; border: 0; border-radius: 4px; background: none; color: var(--accent, #2f62e8); font: inherit; text-decoration: underline; text-underline-offset: 2px; white-space: nowrap; cursor: pointer; }}
.chat-divider__mark:hover {{ text-decoration-thickness: 2px; }}
.chat-divider__mark:active {{ background: color-mix(in srgb, var(--accent, #2f62e8) 10%, transparent); }}
.chat-divider__mark:focus-visible {{ {RING} }}
.chat-divider__mark:disabled {{ opacity: .5; cursor: not-allowed; }}
.chat-divider__msg b {{ margin-inline-end: 6px; }}
@media (forced-colors: active) {{ .chat-divider__day::before, .chat-divider__day::after, .chat-divider__new::after {{ border-color: CanvasText; }} .chat-divider__label {{ border-color: CanvasText; }} }}''',
        note="Days start with a heading (Yesterday, Today, then the date), so screen-reader users jump between days with the heading key. The unread line says how many in words, in the accent, with Mark as read at its end.",
    ),
    dict(
        id="voice",
        name="Voice note",
        family="Pattern",
        tags=["audio", "voice", "media", "mobile"],
        html='''<div class="chat-voice">
  <button class="chat-voice__play" type="button" aria-label="Play voice message from Maya Chen, 42 seconds">''' + _PLAY + '''</button>
  <span class="chat-voice__wave" aria-hidden="true">''' + "".join(f'<span class="chat-voice__bar{" chat-voice__bar--played" if i < _PLAYED else ""}" style="--_h: {h}%"></span>' for i, h in enumerate(_WAVE)) + '''</span>
  <span class="chat-voice__time"><time datetime="PT42S">0:42</time></span>
</div>''',
        css=f'''.chat-voice {{ display: inline-flex; align-items: center; gap: 10px; box-sizing: border-box; width: 300px; max-width: 100%; padding-block: 6px; padding-inline: 6px 14px; border-radius: 26px; background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); font-size: 13px; line-height: 18px; }}
.chat-voice__play {{ display: grid; flex: none; place-items: center; width: 44px; height: 44px; padding: 0; border: 0; border-radius: 50%; background: var(--accent, #2f62e8); color: var(--on-accent, #ffffff); cursor: pointer; transition: background-color .15s; }}
.chat-voice__play:hover {{ background: color-mix(in srgb, var(--accent, #2f62e8) 86%, var(--fg, #111318)); }}
.chat-voice__play:active {{ transform: scale(.94); }}
.chat-voice__play:focus-visible {{ {RING} }}
.chat-voice__play:disabled {{ opacity: .5; cursor: not-allowed; }}
.chat-voice__icon {{ translate: 1px 0; }}
.chat-voice__wave {{ display: flex; flex: 1 1 auto; align-items: center; gap: 2px; min-width: 0; height: 28px; overflow: hidden; direction: ltr; }}
.chat-voice__bar {{ flex: 1 0 2px; max-width: 3px; height: var(--_h); border-radius: 2px; background: var(--muted, #666e7b); }}
.chat-voice__bar--played {{ background: var(--accent, #2f62e8); }}
.chat-voice__time {{ flex: none; color: var(--muted, #666e7b); font-variant-numeric: tabular-nums; }}
@media (prefers-reduced-motion: reduce) {{ .chat-voice__play {{ transition: none; }} .chat-voice__play:active {{ transform: none; }} }}
@media (forced-colors: active) {{ .chat-voice {{ border: 1px solid CanvasText; }} .chat-voice__bar {{ forced-color-adjust: none; background: GrayText; }} .chat-voice__bar--played {{ background: Highlight; }} .chat-voice__play {{ border: 1px solid ButtonText; }} }}''',
        note="A round 44px Play, a waveform drawn from CSS bars (the played part in the accent) and the length. The button's name says whose message and how long, so the picture can stay hidden from screen readers.",
    ),
    dict(
        id="system",
        name="System message",
        family="Pattern",
        tags=["event", "members", "centred", "log"],
        html='''<p class="chat-system"><span class="chat-system__text"><a class="chat-system__who" href="#people/maya-chen">Maya Chen</a> added <a class="chat-system__who" href="#people/theo-park">Theo Park</a> to the conversation</span> <time class="chat-system__time" datetime="2026-12-20T10:02">10:02</time></p>''',
        css=f'''.chat-system {{ display: flex; flex-wrap: wrap; justify-content: center; align-items: baseline; gap: 2px 8px; box-sizing: border-box; width: 420px; max-width: 100%; margin: 0; padding: 4px 12px; color: var(--muted, #666e7b); font-size: 12px; line-height: 18px; text-align: center; }}
.chat-system__who {{ border-radius: 3px; color: var(--fg, #111318); font-weight: 600; text-decoration: none; }}
.chat-system__who:hover {{ text-decoration: underline; text-underline-offset: 2px; }}
.chat-system__who:active {{ color: var(--fg-hover, #2a2d36); }}
.chat-system__who:focus-visible {{ {RING} }}
.chat-system__time {{ font-variant-numeric: tabular-nums; white-space: nowrap; }}
@media (forced-colors: active) {{ .chat-system__who {{ text-decoration: underline; }} }}''',
        note="Changes to the conversation itself (who joined, a new name, a pinned message), centred in small muted text with no bubble, so they never read as something a person said. Names are links to the person.",
    ),
]

STYLES = LOOK_STYLES + PATTERNS


# Creative set: styles/_creative.py and styles/_creative_*.py
import importlib.util as _cu
from pathlib import Path as _CP
_cs = _cu.spec_from_file_location("_creative", _CP(__file__).with_name("_creative.py"))
_creative = _cu.module_from_spec(_cs)
_cs.loader.exec_module(_creative)
if _creative.CREATIVE.get("chat"):
    STYLES = list(STYLES) + _creative.CREATIVE["chat"]
    COMPONENT["families"] = list(COMPONENT["families"]) + ["Creative"]

# Curation (styles/_retired.py): styles that are dated, repeat another style's idea or belong to another component
# are taken off the page here. Their definitions stay above, so removing one line from the list brings one back.
import importlib.util as _ru
from pathlib import Path as _RP
_rs = _ru.spec_from_file_location("_retired", _RP(__file__).with_name("_retired.py"))
_retired = _ru.module_from_spec(_rs)
_rs.loader.exec_module(_retired)
STYLES = _retired.keep(COMPONENT["slug"], STYLES, globals().get("MODEL"), COMPONENT)
