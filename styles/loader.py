COMPONENT = dict(
    slug="loader",
    name="Loaders & progress",
    prefix="loader",
    blurb="Spinners, dots, bars and skeletons that say “working on it” without JavaScript.",
    families=["Spinner", "Dots", "Bar", "Skeleton", "Shape", "Text"],
)

SR = (
    "position: absolute; width: 1px; height: 1px; margin: -1px; padding: 0; overflow: hidden; "
    "clip: rect(0 0 0 0); clip-path: inset(50%); white-space: nowrap; border: 0;"
)

STYLES = [
    # ---------------------------------------------------------------- Spinner
    dict(
        id="ring",
        name="Ring spinner",
        family="Spinner",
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
        family="Spinner",
        tags=["spinner", "counter-rotating", "layered"],
        html='<span class="loader-dual-ring" role="status" aria-label="Loading"></span>',
        css='''.loader-dual-ring { position: relative; display: inline-block; width: 40px; height: 40px; }
.loader-dual-ring::before, .loader-dual-ring::after { content: ""; position: absolute; inset: 0; box-sizing: border-box; border: 3px solid transparent; border-radius: 50%; }
.loader-dual-ring::before { border-top-color: var(--accent, #2f62e8); border-bottom-color: var(--accent, #2f62e8); animation: loader-dual-ring-spin 1.2s linear infinite; }
.loader-dual-ring::after { inset: 7px; border-left-color: var(--muted, #6b7280); border-right-color: var(--muted, #6b7280); animation: loader-dual-ring-spin .9s linear infinite reverse; }
@keyframes loader-dual-ring-spin { to { transform: rotate(360deg); } }
@media (prefers-reduced-motion: reduce) { .loader-dual-ring::before, .loader-dual-ring::after { animation: none; } }''',
    ),
    dict(
        id="dashed-ring",
        name="Dashed ring",
        family="Spinner",
        tags=["spinner", "dashed", "slow"],
        html='<span class="loader-dashed-ring" role="status" aria-label="Loading"></span>',
        css='''.loader-dashed-ring { display: inline-block; width: 36px; height: 36px; box-sizing: border-box; border: 3px dashed var(--accent, #2f62e8); border-radius: 50%; animation: loader-dashed-ring-spin 1.6s linear infinite; }
@keyframes loader-dashed-ring-spin { to { transform: rotate(360deg); } }
@media (prefers-reduced-motion: reduce) { .loader-dashed-ring { animation: none; } }''',
        note="Slower than a solid ring on purpose: dashes read as motion at lower speed.",
    ),
    dict(
        id="conic-arc",
        name="Gradient arc",
        family="Spinner",
        tags=["spinner", "gradient", "tail"],
        html='<span class="loader-conic-arc" role="status" aria-label="Loading"></span>',
        css='''.loader-conic-arc { display: inline-block; width: 40px; height: 40px; border-radius: 50%; background: conic-gradient(from 0deg, transparent 0 20%, var(--accent, #2f62e8) 100%); -webkit-mask: radial-gradient(farthest-side, transparent calc(100% - 4px), #000 calc(100% - 3.5px)); mask: radial-gradient(farthest-side, transparent calc(100% - 4px), #000 calc(100% - 3.5px)); animation: loader-conic-arc-spin 1s linear infinite; }
@keyframes loader-conic-arc-spin { to { transform: rotate(360deg); } }
@media (prefers-reduced-motion: reduce) { .loader-conic-arc { animation: none; } }''',
        note="A conic gradient masked to a ring gives the fading tail with no SVG.",
    ),
    dict(
        id="orbit",
        name="Orbit",
        family="Spinner",
        tags=["spinner", "dot", "track"],
        html='<span class="loader-orbit" role="status" aria-label="Loading"><span class="loader-orbit__dot"></span></span>',
        css='''.loader-orbit { position: relative; display: inline-block; width: 40px; height: 40px; box-sizing: border-box; border: 2px solid var(--line, #e5e7eb); border-radius: 50%; }
.loader-orbit__dot { position: absolute; inset: -5px; animation: loader-orbit-turn 1.2s linear infinite; }
.loader-orbit__dot::before { content: ""; position: absolute; top: 0; left: 50%; width: 10px; height: 10px; margin-left: -5px; border-radius: 50%; background: var(--accent, #2f62e8); }
@keyframes loader-orbit-turn { to { transform: rotate(360deg); } }
@media (prefers-reduced-motion: reduce) { .loader-orbit__dot { animation: none; } }''',
    ),
    # ------------------------------------------------------------------- Dots
    dict(
        id="bounce-dots",
        name="Bouncing dots",
        family="Dots",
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
        id="pulse-dots",
        name="Pulsing dots",
        family="Dots",
        tags=["dots", "fade", "calm"],
        html='''<span class="loader-pulse-dots" role="status" aria-label="Loading">
  <span class="loader-pulse-dots__dot"></span><span class="loader-pulse-dots__dot"></span><span class="loader-pulse-dots__dot"></span>
</span>''',
        css='''.loader-pulse-dots { display: inline-flex; align-items: center; gap: 8px; height: 24px; }
.loader-pulse-dots__dot { width: 10px; height: 10px; border-radius: 50%; background: var(--accent, #2f62e8); opacity: .3; animation: loader-pulse-dots-fade 1.2s ease-in-out infinite; }
.loader-pulse-dots__dot:nth-child(2) { animation-delay: .2s; }
.loader-pulse-dots__dot:nth-child(3) { animation-delay: .4s; }
@keyframes loader-pulse-dots-fade { 0%, 100% { opacity: .3; } 50% { opacity: 1; } }
@media (prefers-reduced-motion: reduce) { .loader-pulse-dots__dot { animation: none; opacity: .6; } }''',
        note="Quieter than a bounce; suits inline waits next to text.",
    ),
    dict(
        id="typing-bubble",
        name="Typing dots",
        family="Dots",
        tags=["dots", "chat", "bubble"],
        html='''<span class="loader-typing-bubble" role="status">
  <span class="loader-typing-bubble__dot"></span><span class="loader-typing-bubble__dot"></span><span class="loader-typing-bubble__dot"></span>
  <span class="loader-typing-bubble__sr">Someone is typing</span>
</span>''',
        css=f'''.loader-typing-bubble {{ position: relative; display: inline-flex; align-items: center; gap: 4px; padding: 10px 12px; border: 1px solid var(--line, #e5e7eb); border-radius: 16px 16px 16px 4px; background: var(--bg-2, #f4f5f7); }}
.loader-typing-bubble__dot {{ width: 6px; height: 6px; border-radius: 50%; background: var(--muted, #6b7280); animation: loader-typing-bubble-type 1.2s ease-in-out infinite; }}
.loader-typing-bubble__dot:nth-child(2) {{ animation-delay: .15s; }}
.loader-typing-bubble__dot:nth-child(3) {{ animation-delay: .3s; }}
.loader-typing-bubble__sr {{ {SR} }}
@keyframes loader-typing-bubble-type {{ 0%, 60%, 100% {{ transform: translateY(0); opacity: .5; }} 30% {{ transform: translateY(-4px); opacity: 1; }} }}
@media (prefers-reduced-motion: reduce) {{ .loader-typing-bubble__dot {{ animation: none; opacity: .7; }} }}''',
        note="Tail bottom-left for an incoming message; mirror the radius for outgoing.",
    ),
    # -------------------------------------------------------------------- Bar
    dict(
        id="bar-indeterminate",
        name="Indeterminate bar",
        family="Bar",
        tags=["bar", "indeterminate", "slide"],
        html='<span class="loader-bar-indeterminate" role="status" aria-label="Loading"></span>',
        css='''.loader-bar-indeterminate { position: relative; display: block; width: 200px; height: 6px; overflow: hidden; border-radius: 3px; background: var(--line, #e5e7eb); }
.loader-bar-indeterminate::after { content: ""; position: absolute; top: 0; left: 0; width: 40%; height: 100%; border-radius: inherit; background: var(--accent, #2f62e8); transform: translateX(-100%); animation: loader-bar-indeterminate-slide 1.4s ease-in-out infinite; }
@keyframes loader-bar-indeterminate-slide { to { transform: translateX(250%); } }
@media (prefers-reduced-motion: reduce) { .loader-bar-indeterminate::after { animation: none; transform: translateX(75%); } }''',
        note="Use when the total is unknown; switch to the determinate bar as soon as it is.",
    ),
    dict(
        id="bar-determinate",
        name="Progress bar",
        family="Bar",
        tags=["bar", "determinate", "percent"],
        html='''<span class="loader-bar-determinate" role="progressbar" aria-valuenow="64" aria-valuemin="0" aria-valuemax="100" aria-label="Upload progress">
  <span class="loader-bar-determinate__track"><span class="loader-bar-determinate__fill"></span></span>
  <span class="loader-bar-determinate__value" aria-hidden="true">64%</span>
</span>''',
        css='''.loader-bar-determinate { display: inline-flex; align-items: center; gap: 10px; width: 220px; }
.loader-bar-determinate__track { flex: 1; height: 6px; overflow: hidden; border-radius: 3px; background: var(--line, #e5e7eb); }
.loader-bar-determinate__fill { display: block; width: 64%; height: 100%; border-radius: inherit; background: var(--accent, #2f62e8); transition: width .3s ease-out; }
.loader-bar-determinate__value { min-width: 3ch; font: 500 12px/1 inherit; font-variant-numeric: tabular-nums; color: var(--muted, #6b7280); text-align: right; }''',
        note="Set the fill width and aria-valuenow together; tabular numerals keep the label from jittering.",
    ),
    dict(
        id="bar-striped",
        name="Striped progress",
        family="Bar",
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
        family="Bar",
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
        id="wave-bars",
        name="Wave bars",
        family="Bar",
        tags=["equaliser", "audio", "bars"],
        html='''<span class="loader-wave-bars" role="status" aria-label="Loading">
  <span class="loader-wave-bars__bar"></span><span class="loader-wave-bars__bar"></span><span class="loader-wave-bars__bar"></span><span class="loader-wave-bars__bar"></span><span class="loader-wave-bars__bar"></span>
</span>''',
        css='''.loader-wave-bars { display: inline-flex; align-items: center; gap: 4px; height: 32px; }
.loader-wave-bars__bar { width: 4px; height: 100%; border-radius: 2px; background: var(--accent, #2f62e8); transform: scaleY(.4); animation: loader-wave-bars-rise 1s ease-in-out infinite; }
.loader-wave-bars__bar:nth-child(2) { animation-delay: .1s; }
.loader-wave-bars__bar:nth-child(3) { animation-delay: .2s; }
.loader-wave-bars__bar:nth-child(4) { animation-delay: .3s; }
.loader-wave-bars__bar:nth-child(5) { animation-delay: .4s; }
@keyframes loader-wave-bars-rise { 0%, 100% { transform: scaleY(.4); } 50% { transform: scaleY(1); } }
@media (prefers-reduced-motion: reduce) { .loader-wave-bars__bar { animation: none; } .loader-wave-bars__bar:nth-child(2), .loader-wave-bars__bar:nth-child(4) { transform: scaleY(.7); } .loader-wave-bars__bar:nth-child(3) { transform: scaleY(1); } }''',
        note="Reads as audio or processing; pair with a label when the task is not sound-related.",
    ),
    dict(
        id="ring-progress",
        name="Ring progress",
        family="Bar",
        tags=["ring", "determinate", "svg"],
        html='''<span class="loader-ring-progress" role="progressbar" aria-valuenow="72" aria-valuemin="0" aria-valuemax="100" aria-label="Sync progress">
  <svg class="loader-ring-progress__svg" viewBox="0 0 40 40" aria-hidden="true" fill="none" stroke-width="4">
    <circle class="loader-ring-progress__track" cx="20" cy="20" r="16"/>
    <circle class="loader-ring-progress__fill" cx="20" cy="20" r="16"/>
  </svg>
  <span class="loader-ring-progress__value" aria-hidden="true">72%</span>
</span>''',
        css='''.loader-ring-progress { display: inline-grid; place-items: center; width: 56px; height: 56px; }
.loader-ring-progress__svg { grid-area: 1 / 1; width: 56px; height: 56px; transform: rotate(-90deg); }
.loader-ring-progress__track { stroke: var(--line, #e5e7eb); }
.loader-ring-progress__fill { stroke: var(--accent, #2f62e8); stroke-linecap: round; stroke-dasharray: 100.5; stroke-dashoffset: 28.1; transition: stroke-dashoffset .4s ease-out; }
.loader-ring-progress__value { grid-area: 1 / 1; font: 600 12px/1 inherit; font-variant-numeric: tabular-nums; color: var(--fg, #111318); }''',
        note="r=16 gives a circumference of 100.5, so dashoffset = 100.5 × (1 − value).",
    ),
    # --------------------------------------------------------------- Skeleton
    dict(
        id="skeleton-lines",
        name="Skeleton lines",
        family="Skeleton",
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
        family="Skeleton",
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
    # ------------------------------------------------------------------ Shape
    dict(
        id="flip-square",
        name="Flip square",
        family="Shape",
        tags=["square", "3d", "flip"],
        html='<span class="loader-flip-square" role="status" aria-label="Loading"></span>',
        css='''.loader-flip-square { display: inline-block; width: 28px; height: 28px; border-radius: 4px; background: var(--accent, #2f62e8); animation: loader-flip-square-turn 1.2s ease-in-out infinite; }
@keyframes loader-flip-square-turn { 0% { transform: perspective(120px) rotateX(0) rotateY(0); } 50% { transform: perspective(120px) rotateX(-180deg) rotateY(0); } 100% { transform: perspective(120px) rotateX(-180deg) rotateY(-180deg); } }
@media (prefers-reduced-motion: reduce) { .loader-flip-square { animation: none; opacity: .7; } }''',
    ),
    dict(
        id="heartbeat",
        name="Heartbeat pulse",
        family="Shape",
        tags=["pulse", "ripple", "live"],
        html='<span class="loader-heartbeat" role="status" aria-label="Loading"></span>',
        css='''.loader-heartbeat { position: relative; display: inline-block; width: 16px; height: 16px; margin: 14px; border-radius: 50%; background: var(--accent, #2f62e8); }
.loader-heartbeat::before, .loader-heartbeat::after { content: ""; position: absolute; inset: 0; border-radius: 50%; background: var(--accent, #2f62e8); opacity: .4; animation: loader-heartbeat-ripple 1.6s ease-out infinite; }
.loader-heartbeat::after { animation-delay: .8s; }
@keyframes loader-heartbeat-ripple { to { transform: scale(2.8); opacity: 0; } }
@media (prefers-reduced-motion: reduce) { .loader-heartbeat::before { animation: none; transform: scale(1.8); opacity: .2; } .loader-heartbeat::after { display: none; } }''',
        note="Also works as a “live” indicator next to a status label.",
    ),
    # ------------------------------------------------------------------- Text
    dict(
        id="saving-button",
        name="Saving button",
        family="Text",
        tags=["button", "inline", "pending"],
        html='''<span class="loader-saving-button" role="status">
  <button class="loader-saving-button__btn" type="button" disabled aria-busy="true"><span class="loader-saving-button__spin" aria-hidden="true"></span>Saving…</button>
</span>''',
        css='''.loader-saving-button { display: inline-flex; }
.loader-saving-button__btn { display: inline-flex; align-items: center; gap: 8px; height: 36px; padding: 0 14px; border: 1px solid var(--line, #e5e7eb); border-radius: 8px; background: var(--bg, #fff); color: var(--muted, #6b7280); font: 500 14px/1 inherit; white-space: nowrap; cursor: progress; }
.loader-saving-button__spin { width: 14px; height: 14px; box-sizing: border-box; border: 2px solid var(--line, #e5e7eb); border-top-color: var(--accent, #2f62e8); border-radius: 50%; animation: loader-saving-button-spin .8s linear infinite; }
@keyframes loader-saving-button-spin { to { transform: rotate(360deg); } }
@media (prefers-reduced-motion: reduce) { .loader-saving-button__spin { animation: none; } }''',
        note="Keep the button width fixed when swapping “Save” for “Saving…” so the layout does not shift.",
    ),
    dict(
        id="ellipsis-text",
        name="Loading ellipsis",
        family="Text",
        tags=["text", "ellipsis", "steps"],
        html='<p class="loader-ellipsis-text" role="status">Loading<span class="loader-ellipsis-text__dots" aria-hidden="true"></span></p>',
        css='''.loader-ellipsis-text { margin: 0; font: 500 14px/1.4 inherit; color: var(--muted, #6b7280); }
.loader-ellipsis-text__dots { display: inline-block; width: 1.1em; text-align: left; }
.loader-ellipsis-text__dots::after { content: "..."; animation: loader-ellipsis-text-step 1.6s steps(1, end) infinite; }
@keyframes loader-ellipsis-text-step { 0% { content: ""; } 25% { content: "."; } 50% { content: ".."; } 75%, 100% { content: "..."; } }
@media (prefers-reduced-motion: reduce) { .loader-ellipsis-text__dots::after { animation: none; } }''',
        note="The dots span has a fixed width so the word does not shift as dots appear.",
    ),
]
