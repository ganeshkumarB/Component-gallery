"""Visual set, buttons: nine looks with their own surface or motion (release 0.39.0).

Gradient, Aurora glow, Neon, Holographic, Chrome, Liquid chrome, Prism, Cyberpunk and Arrow glide. Each is a real <button>
with a :focus-visible ring, a disabled state, a forced-colors rule and a prefers-reduced-motion block that keeps the end
state. Looks with a colour identity pin both the fill and its ink (rule R1), and keep a solid background-color under any
gradient so the text always has a known surface. Motion sits on hover or press and stops by itself: nothing loops while
the button is at rest. All are CSS only."""

EASE = "cubic-bezier(.2, .8, .2, 1)"
RING = "outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px;"
INK = "var(--fg, #111318)"
PAPER = "var(--bg, #ffffff)"
ARROW = '<path d="M5 12h14M13 6l6 6-6 6"/>'
SPARK = '<path d="M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8z"/>'


def _svg(d, cls="", size=16, fill="none"):
    c = f' class="{cls}"' if cls else ""
    return (f'<svg{c} width="{size}" height="{size}" viewBox="0 0 24 24" fill="{fill}" stroke="currentColor" stroke-width="2" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{d}</svg>')


def _base(b, extra=""):
    return (f".{b} {{ position: relative; display: inline-flex; align-items: center; justify-content: center; gap: 8px; box-sizing: border-box; "
            f"min-height: 44px; margin: 0; padding-block: 0; padding-inline: 22px; border: 0; font-family: inherit; font-size: 14px; font-weight: 600; "
            f"line-height: 1.2; white-space: nowrap; cursor: pointer; -webkit-tap-highlight-color: transparent; isolation: isolate; {extra} }}\n"
            f".{b}:focus-visible {{ {RING} }}\n"
            f".{b}:disabled {{ opacity: .45; cursor: not-allowed; }}")


def _done(sid, name, tags, html, css, note):
    return dict(id=sid, name=name, family="Creative", tags=["visual", *tags], html=html, css=css, note=note)


def _gradient():
    b = "btn-gradient"
    html = f'<button class="{b}" type="button">Get started</button>'
    css = f'''{_base(b, "border-radius: 12px; overflow: hidden; background: #4f46e5; color: #ffffff; box-shadow: 0 6px 16px -6px #4f46e5; transition: box-shadow .2s, translate .2s;")}
.{b}::before {{ content: ""; position: absolute; z-index: -1; inset: 0; background: linear-gradient(120deg, #4f46e5, #7c3aed 35%, #be185d 65%, #4f46e5) 0 0 / 300% 100%; transition: background-position .6s {EASE}; }}
.{b}:hover:not(:disabled) {{ box-shadow: 0 10px 22px -8px #be185d; translate: 0 -1px; }}
.{b}:hover:not(:disabled)::before {{ background-position: 100% 0; }}
.{b}:active:not(:disabled) {{ translate: 0 1px; box-shadow: 0 2px 6px -2px #4f46e5; }}
@media (forced-colors: active) {{ .{b} {{ border: 1px solid ButtonText; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}, .{b}::before {{ transition: none; }} .{b}:hover:not(:disabled) {{ translate: none; }} }}'''
    return _done("gradient", "Gradient", ["gradient", "primary", "hover"], html, css,
                 "A three-colour gradient three times as wide as the button; hovering slides it across, so the colour travels through "
                 "the label. Every stop is dark enough for white text, and a solid colour sits under the gradient.")


def _aurora():
    b = "btn-aurora"
    html = f'<button class="{b}" type="button">{_svg(SPARK, b + "__icon", 16, "currentColor")}Generate</button>'
    css = f'''{_base(b, "min-height: 50px; padding-inline: 27px; border-radius: 999px; background: #05070d; color: #ffffff;")}
.{b}::before {{ content: ""; position: absolute; z-index: -2; inset: -3px; border-radius: inherit; background: linear-gradient(90deg, #0fb5c9, #1c6fe0, #ff7a59, #0fb5c9) 0 0 / 300% 100%; filter: blur(12px); opacity: .4; transition: opacity .3s, inset .3s, background-position 1.6s {EASE}; }}
.{b}::after {{ content: ""; position: absolute; z-index: -1; inset: 0; box-sizing: border-box; border: 5px solid #05070d; border-radius: inherit; background: radial-gradient(40% 90% at 50% 110%, #1fc7b6cc, #1fc7b600) 20% 0 / 200% 100%, radial-gradient(34% 110% at 50% 0, #2f7bff, #2f7bff00) 80% 0 / 220% 100%, #0b2f66; background-clip: padding-box; box-shadow: inset 0 0 0 5px #05070d, inset 0 0 9px 5px #bfeaff99; transition: background-position 1.6s {EASE}; }}
.{b}__icon {{ color: #c9f7ff; transition: rotate .6s {EASE}; }}
.{b}:hover:not(:disabled)::before {{ opacity: .85; inset: -6px; background-position: 100% 0; }}
.{b}:hover:not(:disabled)::after {{ background-position: 90% 0, 10% 0, 0 0; }}
.{b}:hover:not(:disabled) .{b}__icon {{ rotate: 90deg; }}
.{b}:active:not(:disabled) {{ scale: .98; }}
.{b}:active:not(:disabled)::before {{ opacity: .3; inset: -2px; }}
@media (forced-colors: active) {{ .{b} {{ border: 1px solid ButtonText; }} .{b}::before, .{b}::after {{ display: none; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}::before, .{b}::after, .{b}__icon {{ transition: none; }} .{b}:hover:not(:disabled) .{b}__icon {{ rotate: none; }} }}'''
    return _done("aurora", "Aurora glow", ["glow", "dark", "ai", "hover"], html, css,
                 "Northern lights inside a black ring: teal and blue drift across a deep blue face, with a thin rim of light where the "
                 "colour meets the ring and a soft glow outside. Hovering slides the colours along and widens the glow; pressing pulls "
                 "it back in. The face stays deep enough for white text all the way across.")


def _neon():
    b = "btn-neon"
    html = f'<button class="{b}" type="button">Join the beta</button>'
    css = f'''{_base(b, "border-radius: 8px; background: #0a0a12; color: #67e8f9; box-shadow: inset 0 0 0 1.5px #22d3ee, 0 0 0 0 #22d3ee; text-shadow: 0 0 8px #0e7490; letter-spacing: .02em; transition: box-shadow .25s, background-color .25s, color .25s;")}
.{b}:hover:not(:disabled) {{ background: #083344; color: #ecfeff; box-shadow: inset 0 0 0 1.5px #67e8f9, 0 0 18px -2px #22d3ee, 0 0 42px -8px #22d3ee; animation: {b}-on .35s steps(1, end) 1; }}
.{b}:active:not(:disabled) {{ background: #0a0a12; box-shadow: inset 0 0 0 1.5px #22d3ee, 0 0 8px -2px #22d3ee; scale: .98; }}
@keyframes {b}-on {{ 0% {{ opacity: .55; }} 20% {{ opacity: 1; }} 40% {{ opacity: .7; }} 60% {{ opacity: 1; }} }}
@media (forced-colors: active) {{ .{b} {{ border: 1px solid ButtonText; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b} {{ transition: none; }} .{b}:hover:not(:disabled) {{ animation: none; }} }}'''
    return _done("neon", "Neon", ["neon", "dark", "glow", "hover"], html, css,
                 "A dark button with a cyan tube for an edge. Hovering switches the sign on: one short flicker, then a steady glow. "
                 "The glow is decoration only; the cyan label on the dark face carries the contrast in both themes.")


def _holo():
    b = "btn-holo"
    html = f'<button class="{b}" type="button">Claim your pass</button>'
    css = f'''{_base(b, "border-radius: 12px; overflow: hidden; background: #c4b5fd; color: #111318; box-shadow: inset 0 0 0 1px #7c6fd6, inset 0 1px 0 1px #ffffff;")}
.{b}::before {{ content: ""; position: absolute; z-index: -1; inset: 1px; border-radius: 11px; background: linear-gradient(115deg, #a5f3fc, #c4b5fd 25%, #fbcfe8 50%, #fde68a 75%, #a5f3fc) 0 0 / 300% 100%; transition: background-position .9s {EASE}; }}
.{b}::after {{ content: ""; position: absolute; inset-block: 0; inset-inline-start: 0; width: 40%; background: linear-gradient(100deg, #fff0, #ffffffb3, #fff0); translate: -160% 0; transition: translate .7s {EASE}; pointer-events: none; }}
.{b}:hover:not(:disabled)::before {{ background-position: 100% 0; }}
.{b}:hover:not(:disabled)::after {{ translate: 320% 0; }}
.{b}:active:not(:disabled) {{ scale: .98; }}
@media (forced-colors: active) {{ .{b} {{ border: 1px solid ButtonText; }} .{b}::after {{ display: none; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}::before, .{b}::after {{ transition: none; }} .{b}:hover:not(:disabled)::after {{ translate: -160% 0; }} }}'''
    return _done("holo", "Holographic", ["holographic", "iridescent", "foil", "hover"], html, css,
                 "Pastel foil: the colours shift as the pointer arrives and a band of light crosses the face once, the way a "
                 "holographic sticker changes when it is tilted. Dark text on every stop of the foil.")


def _chrome():
    b = "btn-chrome"
    html = f'<button class="{b}" type="button">Download</button>'
    css = f'''{_base(b, "border-radius: 999px; background: #c9ced6 linear-gradient(#fdfdfe, #d6dae0 44%, #b4bac5 58%, #a2a9b5 66%, #dfe2e7 74%, #f4f5f7) 0 0 / 100% 100%; color: #111318; box-shadow: inset 0 0 0 1px #6b7280, inset 0 1px 0 1px #ffffff, 0 2px 4px #11131833; text-shadow: 0 1px 0 #ffffff99; transition: background-size .25s " + EASE + ", box-shadow .2s, translate .2s;")}
.{b}:hover:not(:disabled) {{ background-size: 100% 140%; box-shadow: inset 0 0 0 1px #4b5563, inset 0 1px 0 1px #ffffff, 0 6px 12px -4px #11131855; translate: 0 -1px; }}
.{b}:active:not(:disabled) {{ background-size: 100% 80%; box-shadow: inset 0 0 0 1px #4b5563, inset 0 2px 4px #11131840; translate: 0 1px; }}
@media (forced-colors: active) {{ .{b} {{ border: 1px solid ButtonText; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b} {{ transition: none; }} .{b}:hover:not(:disabled) {{ translate: none; }} .{b}:active:not(:disabled) {{ translate: none; }} }}'''
    return _done("chrome", "Chrome", ["metal", "chrome", "tactile", "press"], html, css,
                 "Polished metal: a bright top, a darker band low on the face, under the label, and a lit bottom edge. Hovering stretches the "
                 "reflection as if the button tilted up; pressing squeezes it and pushes the button in.")


def _liquid_chrome():
    b = "btn-liquid-chrome"
    html = f'<button class="{b}" type="button">Launch studio</button>'
    css = f'''{_base(b, "border-radius: 14px; overflow: hidden; background: #1b1d22; color: #ffffff; box-shadow: inset 0 0 0 1px #5b6270, inset 0 1px 0 1px #9aa2ae;")}
.{b}::before {{ content: ""; position: absolute; z-index: -1; inset: -60% -20%; background: radial-gradient(closest-side, #8f97a6, #8f97a600) 20% 30% / 55% 70% no-repeat, radial-gradient(closest-side, #59606c, #59606c00) 80% 70% / 60% 80% no-repeat, radial-gradient(closest-side, #3a3f49, #3a3f4900) 55% 20% / 50% 60% no-repeat; filter: blur(6px); opacity: .7; transition: rotate 1.2s {EASE}, scale 1.2s {EASE}, opacity .3s; }}
.{b}:hover:not(:disabled)::before {{ rotate: 160deg; scale: 1.25; opacity: .95; }}
.{b}:active:not(:disabled) {{ scale: .98; }}
.{b}:active:not(:disabled)::before {{ scale: .9; opacity: .6; }}
@media (forced-colors: active) {{ .{b} {{ border: 1px solid ButtonText; }} .{b}::before {{ display: none; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}::before {{ transition: none; }} .{b}:hover:not(:disabled)::before {{ rotate: none; scale: none; }} }}'''
    return _done("liquid-chrome", "Liquid chrome", ["metal", "liquid", "dark", "hover"], html, css,
                 "Dark molten metal. Three soft pools of grey light sit under the label; hovering swirls them half a turn and lets them "
                 "swell, so the surface seems to flow. The pools stay mid-grey at their brightest, so white text holds on all of it.")


def _prism():
    b = "btn-prism"
    html = f'<button class="{b}" type="button"><span class="{b}__face">Explore themes{_svg(ARROW, b + "__icon", 16)}</span></button>'
    css = f'''{_base(b, "min-height: 48px; padding: 2px; border-radius: 999px; overflow: hidden; background: color-mix(in srgb, " + INK + " 20%, " + PAPER + "); color: " + INK + ";")}
.{b}::before {{ content: ""; position: absolute; z-index: -1; inset-inline: 0; top: 50%; aspect-ratio: 1; translate: 0 -50%; background: conic-gradient(from 45deg, #ff3d7f00, #ff3d7f 5%, #ff9a3d 10%, #ffd93d 16%, #35d07f 24%, #3dc8ff 34%, #3d7bff 42%, #3d7bff00 52%); transition: rotate 1.4s {EASE}; }}
.{b}__face {{ display: inline-flex; align-items: center; justify-content: center; gap: 10px; min-height: 44px; padding-inline: 22px 20px; border-radius: 999px; background: {PAPER}; color: {INK}; transition: background-color .15s; }}
.{b}__icon {{ transition: translate .3s {EASE}; }}
.{b}__icon:dir(rtl) {{ scale: -1 1; }}
.{b}:hover:not(:disabled)::before {{ rotate: 360deg; }}
.{b}:hover:not(:disabled) .{b}__icon {{ translate: 3px 0; }}
.{b}:dir(rtl):hover:not(:disabled) .{b}__icon {{ translate: -3px 0; }}
.{b}:active:not(:disabled) .{b}__face {{ background: color-mix(in srgb, {INK} 6%, {PAPER}); }}
@media (forced-colors: active) {{ .{b} {{ border: 1px solid ButtonText; }} .{b}::before {{ display: none; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}::before, .{b}__icon {{ transition: none; }} .{b}:hover:not(:disabled)::before {{ rotate: none; }} .{b}:hover:not(:disabled) .{b}__icon {{ translate: none; }} }}'''
    return _done("prism", "Prism", ["prism", "spectrum", "border", "hover"], html, css,
                 "A plain face in the page's own colours with a hairline edge that catches the light on one side: grey for half the way "
                 "round, a full spectrum on the rest. Hovering runs the light once around the whole edge and nudges the arrow.")


def _cyber():
    b = "btn-cyber"
    html = f'<button class="{b}" type="button"><span class="{b}__label">Initialize</span><span class="{b}__tag" aria-hidden="true">R-25</span></button>'
    css = f'''{_base(b, "padding-inline: 26px; background: none; color: #111318; font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 13px; text-transform: uppercase; letter-spacing: .08em;")}
.{b}::before {{ content: ""; position: absolute; z-index: -2; inset: 0; background: #fcee0a; clip-path: polygon(0 0, 100% 0, 100% calc(100% - 12px), calc(100% - 12px) 100%, 0 100%); }}
.{b}::after {{ content: ""; position: absolute; z-index: -1; inset: 0; background: linear-gradient(#00e5ff, #00e5ff) 0 30% / 100% 18% no-repeat, linear-gradient(#ff2a6d, #ff2a6d) 0 72% / 100% 12% no-repeat; clip-path: polygon(0 0, 100% 0, 100% calc(100% - 12px), calc(100% - 12px) 100%, 0 100%); opacity: 0; }}
.{b}__label {{ background: #fcee0a; }}
.{b}__tag {{ position: absolute; inset-block-end: 2px; inset-inline-end: 16px; background: #fcee0a; font-size: 8px; letter-spacing: .04em; color: #111318; }}
.{b}:hover:not(:disabled)::after {{ animation: {b}-glitch .45s steps(2, end) 1; }}
.{b}:hover:not(:disabled) .{b}__label {{ animation: {b}-shake .45s steps(2, end) 1; }}
.{b}:active:not(:disabled) {{ translate: 2px 2px; }}
@keyframes {b}-glitch {{ 0% {{ opacity: .9; translate: -6px 0; }} 30% {{ opacity: .9; translate: 5px 0; }} 60% {{ opacity: .9; translate: -3px 0; }} 100% {{ opacity: 0; translate: 0 0; }} }}
@keyframes {b}-shake {{ 0% {{ translate: 2px 0; }} 30% {{ translate: -2px 0; }} 60% {{ translate: 1px 0; }} 100% {{ translate: 0 0; }} }}
@media (forced-colors: active) {{ .{b} {{ border: 1px solid ButtonText; }} .{b}::before, .{b}::after {{ display: none; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}:hover:not(:disabled)::after, .{b}:hover:not(:disabled) .{b}__label {{ animation: none; }} }}'''
    return _done("cyber", "Cyberpunk", ["cyberpunk", "glitch", "mono", "hover"], html, css,
                 "A warning-yellow plate with one corner cut off and a part number in the corner. Hovering glitches it once: two "
                 "bands of cyan and pink jump across and the label twitches, then everything settles. The cut corner is drawn on "
                 "a layer behind the button, so the focus ring keeps its full shape; the label carries the same yellow, so it stays "
                 "readable while the bands pass.")


def _glide():
    b = "btn-arrow-glide"
    arrow = _svg(ARROW)
    html = (f'<button class="{b}" type="button"><span class="{b}__label">Continue</span>'
            f'<span class="{b}__track" aria-hidden="true"><span class="{b}__a">{arrow}</span><span class="{b}__b">{arrow}</span></span></button>')
    css = f'''{_base(b, "padding-inline: 20px 8px; border-radius: 999px; background: " + INK + "; color: " + PAPER + ";")}
.{b}__label {{ transition: translate .3s {EASE}; }}
.{b}__track {{ position: relative; display: inline-grid; place-items: center; width: 30px; height: 30px; overflow: hidden; border-radius: 999px; background: {PAPER}; color: {INK}; }}
.{b}__a, .{b}__b {{ grid-area: 1 / 1; display: inline-flex; transition: translate .35s {EASE}; }}
.{b}__b {{ translate: -150% 0; }}
.{b}:hover:not(:disabled) .{b}__a {{ translate: 150% 0; }}
.{b}:hover:not(:disabled) .{b}__b {{ translate: 0 0; }}
.{b}:hover:not(:disabled) .{b}__label {{ translate: 2px 0; }}
.{b}:active:not(:disabled) {{ scale: .97; }}
.{b}:dir(rtl) .{b}__track {{ scale: -1 1; }}
@media (forced-colors: active) {{ .{b} {{ border: 1px solid ButtonText; }} .{b}__track {{ border: 1px solid ButtonText; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__a, .{b}__b, .{b}__label {{ transition: none; }} .{b}:hover:not(:disabled) .{b}__a {{ translate: none; }} .{b}:hover:not(:disabled) .{b}__b {{ translate: -150% 0; }} .{b}:hover:not(:disabled) .{b}__label {{ translate: none; }} }}'''
    return _done("arrow-glide", "Arrow glide", ["arrow", "next", "motion", "hover"], html, css,
                 "A filled pill with its arrow in a small round window. Hovering sends the arrow out of the window to the right "
                 "while the same arrow glides in from the left, so the button seems to move forward without going anywhere. "
                 "Mirrored in right-to-left.")


VISUAL = [_gradient(), _aurora(), _neon(), _holo(), _chrome(), _liquid_chrome(), _prism(), _cyber(), _glide()]
