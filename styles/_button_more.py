"""Eight more button patterns (0.29.0): social sign-in, hold to confirm, floating action, toggle, like, copy,
glass and neumorphic. Hand-built and copied as they are; button.py adds MORE to its PATTERNS.
States your code sets are attributes: aria-pressed for the toggle and like buttons, data-state="holding" and
"done" for hold to confirm, data-state="done" for copy. On this site demos.js plays them."""

def _svg(cls, body, size=16, sw=2, fill="none"):
    return (f'<svg class="{cls}" aria-hidden="true" width="{size}" height="{size}" viewBox="0 0 24 24" fill="{fill}" stroke="currentColor" '
            f'stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round">{body}</svg>')

_GOOGLE = ('<svg class="btn-social__logo" aria-hidden="true" width="18" height="18" viewBox="0 0 48 48">'
           '<path fill="#EA4335" d="M24 9.5c3.54 0 6.71 1.22 9.21 3.6l6.85-6.85C35.9 2.38 30.47 0 24 0 14.62 0 6.51 5.38 2.56 13.22l7.98 6.19C12.43 13.72 17.74 9.5 24 9.5z"/>'
           '<path fill="#4285F4" d="M46.98 24.55c0-1.57-.15-3.09-.38-4.55H24v9.02h12.94c-.58 2.96-2.26 5.48-4.78 7.18l7.73 6c4.51-4.18 7.09-10.36 7.09-17.65z"/>'
           '<path fill="#FBBC05" d="M10.53 28.59c-.48-1.45-.76-2.99-.76-4.59s.27-3.14.76-4.59l-7.98-6.19C.92 16.46 0 20.12 0 24c0 3.88.92 7.54 2.56 10.78l7.97-6.19z"/>'
           '<path fill="#34A853" d="M24 48c6.48 0 11.93-2.13 15.89-5.81l-7.73-6c-2.15 1.45-4.92 2.3-8.16 2.3-6.26 0-11.57-4.22-13.47-9.91l-7.98 6.19C6.51 42.62 14.62 48 24 48z"/></svg>')
_APPLE = ('<svg class="btn-social__logo" aria-hidden="true" width="18" height="18" viewBox="0 0 24 24"><path fill="currentColor" d="M12.152 6.896c-.948 0-2.415-1.078-3.96-1.04-2.04.027-3.91 1.183-4.961 3.014-2.117 3.675-.546 9.103 1.519 12.09 1.013 1.454 2.208 3.09 3.792 3.039 1.52-.065 2.09-.987 3.935-.987 1.831 0 2.35.987 3.96.948 1.637-.026 2.676-1.48 3.676-2.948 1.156-1.688 1.636-3.325 1.662-3.415-.039-.013-3.182-1.221-3.22-4.857-.026-3.04 2.48-4.494 2.597-4.559-1.429-2.09-3.623-2.324-4.39-2.376-2-.156-3.675 1.09-4.61 1.09zM15.53 3.83c.843-1.012 1.4-2.427 1.245-3.83-1.207.052-2.662.805-3.532 1.818-.78.896-1.454 2.338-1.273 3.714 1.338.104 2.715-.688 3.559-1.701"/></svg>')
_MS = ('<svg class="btn-social__logo" aria-hidden="true" width="18" height="18" viewBox="0 0 24 24">'
       '<path fill="#F25022" d="M1 1h10.5v10.5H1z"/><path fill="#7FBA00" d="M12.5 1H23v10.5H12.5z"/><path fill="#00A4EF" d="M1 12.5h10.5V23H1z"/><path fill="#FFB900" d="M12.5 12.5H23V23H12.5z"/></svg>')
_BTN = "display: inline-flex; align-items: center; justify-content: center; gap: 8px; font: inherit; line-height: 1; white-space: nowrap; cursor: pointer; user-select: none;"
_BIN = ('<svg class="btn-hold-confirm__icon" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
        '<path class="btn-hold-confirm__lid" d="M4 7h16M9.5 7V4.500h5V7"/><path d="M6 10.500l.8 8.700a2 2 0 0 0 2 1.800h6.400a2 2 0 0 0 2-1.800l.8-8.700M10 13v4M14 13v4"/></svg>')
_FOCUS = "outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px;"

_BELL = '<path d="M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9"/><path d="M10.3 21a1.94 1.94 0 0 0 3.4 0"/>'
_HEART = '<path d="M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4.05 3 5.5l7 7Z"/>'
_COPY = '<rect x="9" y="9" width="12" height="12" rx="2"/><path d="M5 15H4a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1h10a1 1 0 0 1 1 1v1"/>'
_CHECK = '<path d="m5 12 5 5L20 7"/>'
_TRASH = '<path d="M3 6h18M8 6V4h8v2M19 6l-1 14H6L5 6"/>'
_PEN = '<path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4Z"/>'
_ARROW = '<path d="M5 12h14M13 6l6 6-6 6"/>'
_PLAY = '<path d="M7 4v16l13-8Z"/>'

MORE = [
    dict(
        id="social",
        name="Social sign-in",
        family="Pattern",
        tags=["auth", "sign-in", "google", "apple", "brand"],
        html='''<div class="btn-social" role="group" aria-label="Sign in with another account">
  <button class="btn-social__btn btn-social__btn--google" type="button">''' + _GOOGLE + '''Continue with Google</button>
  <button class="btn-social__btn btn-social__btn--apple" type="button">''' + _APPLE + '''Continue with Apple</button>
  <button class="btn-social__btn btn-social__btn--microsoft" type="button">''' + _MS + '''Continue with Microsoft</button>
</div>''',
        css=f'''.btn-social {{ display: grid; gap: 10px; width: 300px; max-width: 100%; }}
.btn-social__btn {{ {_BTN} gap: 10px; box-sizing: border-box; width: 100%; min-height: 44px; padding: 0 16px; border: 1px solid; border-radius: 8px; font-size: 14px; font-weight: 500; transition: background-color .15s, box-shadow .15s; }}
.btn-social__logo {{ flex: none; }}
.btn-social__btn--google {{ border-color: light-dark(#747775, #8e918f); background: light-dark(#ffffff, #131314); color: light-dark(#1f1f1f, #e3e3e3); }}
.btn-social__btn--apple {{ border-color: light-dark(#000000, #ffffff); background: light-dark(#000000, #ffffff); color: light-dark(#ffffff, #000000); }}
.btn-social__btn--microsoft {{ border-color: light-dark(#8c8c8c, #8c8c8c); background: light-dark(#ffffff, #2f2f2f); color: light-dark(#5e5e5e, #ffffff); }}
.btn-social__btn:hover {{ box-shadow: 0 1px 3px rgba(0, 0, 0, .25); }}
.btn-social__btn--google:hover {{ background: light-dark(#f2f2f2, #1f1f20); }}
.btn-social__btn--apple:hover {{ background: light-dark(#262626, #e6e6e6); }}
.btn-social__btn--microsoft:hover {{ background: light-dark(#f2f2f2, #3a3a3a); }}
.btn-social__btn:active {{ box-shadow: none; }}
.btn-social__btn:focus-visible {{ {_FOCUS} }}
@media (prefers-reduced-motion: reduce) {{ .btn-social__btn {{ transition: none; }} }}
@media (forced-colors: active) {{ .btn-social__btn {{ border-color: ButtonText; }} }}''',
        note="Each provider in the colours its own brand guide asks for (light on a light page, dark on a dark one), all the same height and width, with “Continue with” so the same buttons work for sign-in and sign-up. Check each provider's current guidelines before shipping.",
    ),
    dict(
        id="hold-confirm",
        name="Hold to confirm",
        js=True,
        family="Pattern",
        tags=["destructive", "confirm", "press-and-hold"],
        html='''<button class="btn-hold-confirm" type="button" data-hold="1200"><span class="btn-hold-confirm__text">''' + _BIN + '''Hold to delete</span><span class="btn-hold-confirm__fill" aria-hidden="true">''' + _BIN + '''Hold to delete</span><span class="btn-hold-confirm__ok">''' + _svg("btn-hold-confirm__icon", _CHECK) + '''Deleted</span></button>''',
        css=f'''.btn-hold-confirm {{ {_BTN} --_red: var(--danger, #b42318); position: relative; display: inline-grid; grid-template-areas: "a"; place-items: center; height: 48px; padding: 0 24px 0 20px; border: 0; border-radius: 14px; background: color-mix(in srgb, var(--_red) 10%, var(--bg, #ffffff)); color: color-mix(in srgb, var(--_red) 80%, var(--fg, #111318)); font-size: 15px; font-weight: 600; box-shadow: inset 0 0 0 1px color-mix(in srgb, var(--_red) 32%, transparent), inset 0 -3px 0 -1px color-mix(in srgb, var(--_red) 22%, transparent); overflow: hidden; isolation: isolate; touch-action: none; transition: background-color .15s, scale .25s cubic-bezier(.2, .8, .2, 1); }}
.btn-hold-confirm:dir(rtl) {{ padding: 0 20px 0 24px; }}
.btn-hold-confirm > * {{ grid-area: a; }}
.btn-hold-confirm__text, .btn-hold-confirm__fill, .btn-hold-confirm__ok {{ display: inline-flex; align-items: center; gap: 10px; }}
.btn-hold-confirm__icon {{ flex: none; overflow: visible; }}
.btn-hold-confirm__lid {{ transform-origin: 19px 7px; transition: rotate .25s cubic-bezier(.34, 1.56, .64, 1); }}
.btn-hold-confirm__fill, .btn-hold-confirm__ok {{ grid-area: auto; position: absolute; inset: 0; justify-content: center; padding: inherit; background: var(--_red); color: var(--on-danger, #fff); }}
.btn-hold-confirm__fill {{ clip-path: inset(0 100% 0 0); transition: clip-path .25s ease-out; }}
.btn-hold-confirm:dir(rtl) .btn-hold-confirm__fill {{ clip-path: inset(0 0 0 100%); }}
.btn-hold-confirm__ok {{ visibility: hidden; }}
.btn-hold-confirm:hover {{ background: color-mix(in srgb, var(--_red) 15%, var(--bg, #ffffff)); }}
.btn-hold-confirm:hover .btn-hold-confirm__lid {{ rotate: 12deg; }}
.btn-hold-confirm:active, .btn-hold-confirm[data-state="holding"] {{ scale: .97; }}
.btn-hold-confirm[data-state="holding"] .btn-hold-confirm__lid {{ rotate: 28deg; }}
.btn-hold-confirm[data-state="holding"] .btn-hold-confirm__icon {{ animation: btn-hold-confirm-shake .16s .7s linear 3; }}
.btn-hold-confirm[data-state="holding"] .btn-hold-confirm__fill {{ clip-path: inset(0); transition: clip-path 1.2s linear; }}
.btn-hold-confirm[data-state="done"] .btn-hold-confirm__ok {{ visibility: visible; }}
.btn-hold-confirm[data-state="done"] .btn-hold-confirm__text {{ visibility: hidden; }}
.btn-hold-confirm:focus-visible {{ outline: 2px solid var(--_red); outline-offset: 3px; }}
@keyframes btn-hold-confirm-shake {{ 25% {{ rotate: -7deg; }} 75% {{ rotate: 7deg; }} }}
@media (forced-colors: active) {{ .btn-hold-confirm {{ border: 1px solid ButtonText; }} .btn-hold-confirm__fill, .btn-hold-confirm__ok {{ forced-color-adjust: none; background: Highlight; color: HighlightText; }} }}
@media (prefers-reduced-motion: reduce) {{ .btn-hold-confirm, .btn-hold-confirm__lid {{ transition: none; }} .btn-hold-confirm:active, .btn-hold-confirm[data-state="holding"] {{ scale: none; }} .btn-hold-confirm .btn-hold-confirm__lid {{ rotate: none !important; }} .btn-hold-confirm[data-state="holding"] .btn-hold-confirm__icon {{ animation: none; }} }}  /* the fill stays: it shows how long to hold */''',
        note="Press and hold for 1.2 seconds to delete; letting go early cancels. The lid opens as the red fills the button, and the bin shakes just before the end. Your script sets data-state=\"holding\" on pointerdown or Space and Enter, \"done\" when the time is up, and clears it on release; the fill is a clipped copy of the label, so the text stays readable as it fills. Keep an Undo: holding is a speed bump, not a safety net.",
    ),
    dict(
        id="fab",
        name="Floating action",
        family="Pattern",
        tags=["fab", "mobile", "primary", "elevated"],
        html='<button class="btn-fab" type="button">' + _svg("btn-fab__icon", _PEN, 20) + 'Compose</button>',
        css=f'''.btn-fab {{ {_BTN} gap: 10px; height: 56px; padding: 0 20px 0 16px; border: 0; border-radius: 16px; background: var(--accent, #2f62e8); color: var(--on-accent, #fff); font-size: 15px; font-weight: 600; box-shadow: 0 2px 4px rgba(0, 0, 0, .2), 0 8px 20px -6px color-mix(in srgb, var(--accent, #2f62e8) 60%, transparent); transition: box-shadow .15s, translate .15s; }}
.btn-fab:dir(rtl) {{ padding: 0 16px 0 20px; }}
.btn-fab__icon {{ flex: none; }}
.btn-fab:hover {{ translate: 0 -2px; box-shadow: 0 4px 8px rgba(0, 0, 0, .2), 0 14px 28px -8px color-mix(in srgb, var(--accent, #2f62e8) 70%, transparent); }}
.btn-fab:active {{ translate: 0; box-shadow: 0 1px 2px rgba(0, 0, 0, .25); }}
.btn-fab:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 3px; }}
@media (prefers-reduced-motion: reduce) {{ .btn-fab {{ transition: none; }} .btn-fab:hover {{ translate: none; }} }}
@media (forced-colors: active) {{ .btn-fab {{ border: 1px solid ButtonText; }} }}''',
        note="The one main action of a screen, floating above the content: give it position: fixed with inset-block-end: max(16px, env(safe-area-inset-bottom)) and inset-inline-end: 16px. It keeps its word, because an icon alone is a guess; one per screen.",
    ),
    dict(
        id="toggle-press",
        name="Toggle button",
        family="Pattern",
        tags=["toggle", "aria-pressed", "on-off"],
        html='<button class="btn-toggle-press" type="button" aria-pressed="false">' + _svg("btn-toggle-press__off", _BELL) + _svg("btn-toggle-press__on", _BELL, fill="currentColor") + 'Notifications</button>',
        css=f'''.btn-toggle-press {{ {_BTN} box-sizing: border-box; height: 40px; padding: 0 16px 0 12px; border: 1px solid var(--muted, #666e7b); border-radius: 8px; background: transparent; color: var(--fg, #111318); font-size: 14px; font-weight: 500; transition: background-color .15s, color .15s, border-color .15s; }}
.btn-toggle-press:dir(rtl) {{ padding: 0 12px 0 16px; }}
.btn-toggle-press svg {{ flex: none; }}
.btn-toggle-press__on {{ display: none; }}
.btn-toggle-press:hover {{ background: var(--bg-2, #f4f5f7); }}
.btn-toggle-press[aria-pressed="true"] {{ border-color: var(--fg, #111318); background: var(--fg, #111318); color: var(--bg, #fff); }}
.btn-toggle-press[aria-pressed="true"]:hover {{ background: var(--fg-hover, #2a2d36); }}
.btn-toggle-press[aria-pressed="true"] .btn-toggle-press__on {{ display: block; }}
.btn-toggle-press[aria-pressed="true"] .btn-toggle-press__off {{ display: none; }}
.btn-toggle-press:active {{ scale: .97; }}
.btn-toggle-press:focus-visible {{ {_FOCUS} }}
@media (prefers-reduced-motion: reduce) {{ .btn-toggle-press {{ transition: none; }} .btn-toggle-press:active {{ scale: none; }} }}
@media (forced-colors: active) {{ .btn-toggle-press[aria-pressed="true"] {{ forced-color-adjust: none; border-color: Highlight; background: Highlight; color: HighlightText; }} }}''',
        note="One button that stays on or off: aria-pressed says which, so screen readers hear “Notifications, toggle button, pressed”. The label never changes with the state; the fill and the filled bell do. For a setting that saves at once, a switch reads better.",
    ),
    dict(
        id="like",
        name="Like",
        family="Pattern",
        tags=["like", "heart", "motion", "aria-pressed", "social"],
        html='<button class="btn-like" type="button" aria-pressed="false"><span class="btn-like__heart">' + _svg("btn-like__icon", _HEART, 18) + '</span><span class="btn-like__text">Like</span><span class="btn-like__count">128</span></button>',
        css=f'''.btn-like {{ {_BTN} gap: 6px; box-sizing: border-box; height: 36px; padding: 0 12px 0 10px; border: 1px solid var(--line, #e5e7eb); border-radius: 999px; background: transparent; color: var(--fg, #111318); font-size: 14px; font-weight: 600; font-variant-numeric: tabular-nums; transition: background-color .15s, border-color .15s; }}
.btn-like:dir(rtl) {{ padding: 0 10px 0 12px; }}
.btn-like__heart {{ position: relative; display: grid; place-items: center; color: var(--muted, #666e7b); }}
.btn-like__heart::before {{ content: ""; position: absolute; width: 4px; height: 4px; border-radius: 50%; color: #e11d48; opacity: 0; box-shadow: 0 -14px, 12px -7px, 12px 7px, 0 14px, -12px 7px, -12px -7px; }}
.btn-like__text {{ position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }}
.btn-like:hover {{ background: var(--bg-2, #f4f5f7); }}
.btn-like:hover .btn-like__heart {{ color: #e11d48; }}
.btn-like[aria-pressed="true"] {{ border-color: color-mix(in srgb, #e11d48 45%, var(--line, #e5e7eb)); }}
.btn-like[aria-pressed="true"] .btn-like__heart {{ color: #e11d48; animation: btn-like-pop .45s cubic-bezier(.3, 1.6, .5, 1); }}
.btn-like[aria-pressed="true"] .btn-like__icon {{ fill: currentColor; }}
.btn-like[aria-pressed="true"] .btn-like__heart::before {{ animation: btn-like-burst .5s ease-out; }}
@keyframes btn-like-pop {{ 0% {{ scale: .6; }} 60% {{ scale: 1.3; }} 100% {{ scale: 1; }} }}
@keyframes btn-like-burst {{ 0% {{ opacity: 1; scale: .3; }} 100% {{ opacity: 0; scale: 1.3; }} }}
.btn-like:focus-visible {{ {_FOCUS} }}
@media (prefers-reduced-motion: reduce) {{ .btn-like {{ transition: none; }} .btn-like[aria-pressed="true"] .btn-like__heart, .btn-like[aria-pressed="true"] .btn-like__heart::before {{ animation: none; }} }}
@media (forced-colors: active) {{ .btn-like__heart, .btn-like:hover .btn-like__heart {{ color: ButtonText; }} .btn-like[aria-pressed="true"] {{ border-color: Highlight; }} .btn-like[aria-pressed="true"] .btn-like__heart {{ color: Highlight; }} }}''',
        note="The heart pops and throws six dots when liked; aria-pressed holds the state, and the hidden word Like with the count names it (“Like 128, toggle button, not pressed”). Your code flips aria-pressed and the count; under reduced motion it just fills.",
    ),
    dict(
        id="copy-tick",
        name="Copy with tick",
        family="Pattern",
        tags=["copy", "clipboard", "feedback", "success"],
        html='<button class="btn-copy-tick" type="button"><span class="btn-copy-tick__idle">' + _svg("btn-copy-tick__icon", _COPY) + 'Copy link</span><span class="btn-copy-tick__done">' + _svg("btn-copy-tick__tick", _CHECK, 16, 2.5) + 'Copied</span></button>',
        css=f'''.btn-copy-tick {{ {_BTN} display: inline-grid; grid-template-areas: "a"; box-sizing: border-box; height: 36px; padding: 0 12px; border: 1px solid var(--muted, #666e7b); border-radius: 8px; background: transparent; color: var(--fg, #111318); font-size: 14px; font-weight: 500; transition: background-color .15s, border-color .15s; }}
.btn-copy-tick__idle, .btn-copy-tick__done {{ grid-area: a; display: inline-flex; align-items: center; justify-content: center; gap: 6px; }}
.btn-copy-tick svg {{ flex: none; }}
.btn-copy-tick__done {{ visibility: hidden; }}
.btn-copy-tick__tick {{ color: var(--success, #067647); }}
.btn-copy-tick:hover {{ background: var(--bg-2, #f4f5f7); }}
.btn-copy-tick[data-state="done"] {{ border-color: var(--success, #067647); }}
.btn-copy-tick[data-state="done"] .btn-copy-tick__idle {{ visibility: hidden; }}
.btn-copy-tick[data-state="done"] .btn-copy-tick__done {{ visibility: visible; }}
.btn-copy-tick[data-state="done"] .btn-copy-tick__tick {{ animation: btn-copy-tick-in .3s cubic-bezier(.3, 1.6, .5, 1); }}
@keyframes btn-copy-tick-in {{ from {{ scale: .4; opacity: 0; }} }}
.btn-copy-tick:active {{ scale: .97; }}
.btn-copy-tick:focus-visible {{ {_FOCUS} }}
@media (prefers-reduced-motion: reduce) {{ .btn-copy-tick {{ transition: none; }} .btn-copy-tick:active {{ scale: none; }} .btn-copy-tick[data-state="done"] .btn-copy-tick__tick {{ animation: none; }} }}
@media (forced-colors: active) {{ .btn-copy-tick[data-state="done"] {{ border-color: Highlight; }} .btn-copy-tick__tick {{ color: Highlight; }} }}''',
        note="Copy link turns into a tick and Copied for two seconds, in the same width so nothing jumps. Your code writes to navigator.clipboard, sets data-state=\"done\" and announces Copied in a role=\"status\"; the hidden layer is visibility: hidden, so only the current word is read.",
    ),
    dict(
        id="glass",
        name="Liquid glass",
        family="Pattern",
        tags=["glass", "blur", "refraction", "translucent"],
        html='<div class="btn-glass"><button class="btn-glass__btn" type="button">Get started' + _svg("btn-glass__icon", _ARROW) + '</button></div>',
        css=f'''.btn-glass {{ position: relative; display: inline-grid; border-radius: 999px; box-shadow: 0 1px 2px #10182833, 0 18px 30px -16px #10182866; transition: scale .35s cubic-bezier(.34, 1.56, .64, 1), box-shadow .25s; }}
.btn-glass__btn {{ {_BTN} position: relative; overflow: hidden; gap: 12px; height: 56px; padding: 0 24px 0 30px; border: 0; border-radius: 999px; background: color-mix(in srgb, var(--bg, #ffffff) 44%, transparent); color: var(--fg, #111318); font-size: 16px; font-weight: 600; -webkit-backdrop-filter: blur(6px) saturate(1.25); backdrop-filter: blur(6px) saturate(1.25); transition: background-color .2s; }}
.btn-glass__btn:dir(rtl) {{ padding: 0 30px 0 24px; }}
.btn-glass__btn::before {{ content: ""; position: absolute; z-index: -1; inset: 0; border-radius: inherit; background: linear-gradient(#ffffff80, #ffffff00 42%, #ffffff00 70%, #ffffff40); opacity: .55; pointer-events: none; transition: opacity .25s; }}
.btn-glass::before, .btn-glass::after {{ content: ""; position: absolute; z-index: 1; inset: 0; border-radius: inherit; pointer-events: none; -webkit-mask: linear-gradient(#000 0 0) content-box exclude, linear-gradient(#000 0 0); mask: linear-gradient(#000 0 0) content-box exclude, linear-gradient(#000 0 0); }}
.btn-glass::before {{ padding: 6px; -webkit-backdrop-filter: saturate(1.9) brightness(.98); backdrop-filter: saturate(1.9) brightness(.98); }}
.btn-glass::after {{ padding: 1.5px; background: linear-gradient(115deg, #ffffff, #ffffff4d 28%, #ffffff33 62%, #fffffff2) 0 0 / 220% 100%; transition: background-position .7s cubic-bezier(.2, .8, .2, 1); }}
.btn-glass__icon {{ flex: none; transition: translate .3s cubic-bezier(.34, 1.56, .64, 1); }}
.btn-glass__icon:dir(rtl) {{ scale: -1 1; }}
.btn-glass:not(:has(:disabled)):hover {{ scale: 1.03; box-shadow: 0 2px 4px #10182833, 0 24px 36px -18px #10182880; }}
.btn-glass:not(:has(:disabled)):hover::after {{ background-position: 100% 0; }}
.btn-glass__btn:hover:not(:disabled)::before {{ opacity: .95; }}
.btn-glass__btn:hover:not(:disabled) .btn-glass__icon {{ translate: 3px 0; }}
.btn-glass__btn:hover:not(:disabled) .btn-glass__icon:dir(rtl) {{ translate: -3px 0; }}
.btn-glass:not(:has(:disabled)):active {{ scale: 1.02 .94; box-shadow: 0 1px 2px #10182840, 0 8px 14px -10px #10182880; transition-duration: .1s; }}
.btn-glass__btn:active:not(:disabled) {{ background: color-mix(in srgb, var(--bg, #ffffff) 56%, transparent); }}
.btn-glass__btn:focus-visible {{ outline: none; }}
.btn-glass:has(:focus-visible) {{ outline: 2px solid var(--fg, #111318); outline-offset: 3px; }}
.btn-glass:has(:disabled) {{ opacity: .5; }}
.btn-glass__btn:disabled {{ cursor: not-allowed; }}
@media (prefers-reduced-motion: reduce) {{ .btn-glass, .btn-glass::after, .btn-glass__btn, .btn-glass__btn::before, .btn-glass__icon {{ transition: none; }} .btn-glass:not(:has(:disabled)):hover, .btn-glass:not(:has(:disabled)):active {{ scale: none; }} .btn-glass:not(:has(:disabled)):hover::after {{ background-position: 0 0; }} .btn-glass__btn:hover:not(:disabled) .btn-glass__icon, .btn-glass__btn:hover:not(:disabled) .btn-glass__icon:dir(rtl) {{ translate: none; }} }}
@media (forced-colors: active) {{ .btn-glass__btn {{ border: 1px solid ButtonText; }} .btn-glass::before, .btn-glass::after, .btn-glass__btn::before {{ display: none; }} }}''',
        note="A thick, clear pill of glass. The middle blurs what is behind it, the outer edge stays sharper and brighter like a lens, and light runs around the rim on hover; pressing squashes it. Glass needs something to look through, so the gallery shows it on a coloured ground: put it on your own photo or gradient. The label follows the page's text colour, so use a light picture with dark text and a dark one with light text.",
    ),
    dict(
        id="neumorphic",
        name="Neumorphic",
        family="Pattern",
        tags=["soft-ui", "neumorphism", "shadow", "tactile"],
        html='<div class="btn-neumorphic"><button class="btn-neumorphic__btn" type="button">' + _svg("btn-neumorphic__icon", _PLAY, 16, 2, "currentColor") + 'Play</button></div>',
        css=f'''.btn-neumorphic {{ --_s: var(--bg-2, #f4f5f7); display: grid; place-items: center; padding: 28px 40px; border-radius: 16px; background: var(--_s); }}
.btn-neumorphic__btn {{ {_BTN} --_dk: color-mix(in srgb, var(--_s) 75%, #000); --_lt: color-mix(in srgb, var(--_s) 86%, #fff); height: 48px; padding: 0 24px 0 20px; border: 1px solid color-mix(in srgb, var(--muted, #666e7b) 30%, transparent); border-radius: 14px; background: var(--_s); color: var(--fg, #111318); font-size: 15px; font-weight: 600; box-shadow: 6px 6px 14px var(--_dk), -6px -6px 14px var(--_lt); transition: box-shadow .15s; }}
.btn-neumorphic__btn:dir(rtl) {{ padding: 0 20px 0 24px; }}
.btn-neumorphic__icon {{ flex: none; color: var(--accent, #2f62e8); }}
.btn-neumorphic__btn:hover {{ box-shadow: 8px 8px 18px var(--_dk), -8px -8px 18px var(--_lt); }}
.btn-neumorphic__btn:active {{ box-shadow: inset 4px 4px 10px var(--_dk), inset -4px -4px 10px var(--_lt); }}
.btn-neumorphic__btn:focus-visible {{ {_FOCUS} }}
@media (prefers-reduced-motion: reduce) {{ .btn-neumorphic__btn {{ transition: none; }} }}
@media (forced-colors: active) {{ .btn-neumorphic__btn {{ border-color: ButtonText; box-shadow: none; }} }}''',
        note="Soft UI that works on both themes: the button is the colour of its surface, and both shadows are mixed from that colour (darker below, lighter above), so in dark mode it sinks into the page instead of glowing. Soft shadows alone fail 3:1, so it keeps a faint edge, a real word and a solid focus ring.",
    ),
]
