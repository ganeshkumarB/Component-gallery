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
    html = f'<button class="{b}" type="button">{_svg("<path d=" + chr(34) + "M12 3l2.200 6.800L21 12l-6.800 2.200L12 21l-2.200-6.800L3 12l6.800-2.200z" + chr(34) + "/>", b + "__icon", 18, "currentColor")}Generate</button>'
    css = f'''{_base(b, "min-height: 50px; padding-inline: 24px 28px; border-radius: 999px; background: #0a4a8f; color: #ffffff; font-size: 15px;")}
.{b}::before {{ content: ""; position: absolute; z-index: -2; inset: 8px 10px -5px; border-radius: inherit; background: linear-gradient(90deg, #1657c9, #0b87a6 55%, #0b8f74); filter: blur(12px); opacity: .5; transition: opacity .3s, inset .3s {EASE}; }}
.{b}::after {{ content: ""; position: absolute; z-index: -1; inset: 0; border-radius: inherit; background: radial-gradient(60% 90% at 50% -30%, #ffffff40, #ffffff00) no-repeat, linear-gradient(100deg, #1746b5, #0a5f9e 25%, #08706f 50%, #0a5f9e 75%, #1746b5) 0 0 / 200% 100%; box-shadow: inset 0 0 0 1px #ffffff2e, inset 0 1px 0 #ffffff66, inset 0 -8px 14px -8px #7ef0d680; transition: background-position 1.1s {EASE}; }}
.{b}__icon {{ color: #d5fbff; transition: rotate .6s {EASE}, scale .6s {EASE}; }}
.{b}:hover:not(:disabled)::before {{ opacity: .8; inset: 6px 4px -10px; }}
.{b}:hover:not(:disabled)::after {{ background-position: 0 0, 100% 0; }}
.{b}:hover:not(:disabled) .{b}__icon {{ rotate: 90deg; scale: 1.15; }}
.{b}:active:not(:disabled) {{ scale: .98; }}
.{b}:active:not(:disabled)::before {{ opacity: .35; inset: 10px 14px -2px; }}
@media (forced-colors: active) {{ .{b} {{ border: 1px solid ButtonText; }} .{b}::before, .{b}::after {{ display: none; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}::before, .{b}::after, .{b}__icon {{ transition: none; }} .{b}:hover:not(:disabled) .{b}__icon {{ rotate: none; scale: none; }} .{b}:active:not(:disabled) {{ scale: none; }} }}'''
    return _done("aurora", "Aurora glow", ["glow", "ai", "blue", "hover"], html, css,
                 "Northern lights in one clean surface: deep blue runs into teal, with a line of light along the top and a soft glow "
                 "underneath. Hovering lets the colours drift across, widens the glow and turns the spark; pressing pulls the glow back "
                 "in. Every colour is deep enough for white text.")


def _neon():
    b = "btn-neon"
    html = f'<button class="{b}" type="button">Join the beta</button>'
    css = f'''{_base(b, "min-height: 54px; padding-inline: 32px; border-radius: 16px; background: #0b0d14 radial-gradient(75% 100% at 50% 50%, #123040, #0b0d14); color: #e9fdff; font-size: 15px; letter-spacing: .02em; text-shadow: 0 0 6px #22d3ee, 0 0 16px #0ea5c6; box-shadow: inset 0 1px 0 #ffffff1f, 0 0 0 1px #05060a, 0 10px 22px -12px #0b0d14; transition: text-shadow .25s, box-shadow .25s, scale .15s;")}
.{b}::before {{ content: ""; position: absolute; z-index: -1; inset: 6px; box-sizing: border-box; border: 2px solid #ffc9cf; border-radius: 10px; box-shadow: 0 0 3px #ff4d67, 0 0 9px #ff2f4fb3, inset 0 0 3px #ff4d67, inset 0 0 9px #ff2f4fb3; opacity: .8; transition: opacity .25s, box-shadow .25s; }}
.{b}:hover:not(:disabled) {{ text-shadow: 0 0 5px #67e8f9, 0 0 14px #22d3ee, 0 0 26px #22d3ee; box-shadow: inset 0 1px 0 #ffffff1f, 0 0 0 1px #05060a, 0 10px 30px -8px #ff2f4f99; }}
.{b}:hover:not(:disabled)::before {{ opacity: 1; box-shadow: 0 0 4px #ff4d67, 0 0 16px #ff2f4f, inset 0 0 4px #ff4d67, inset 0 0 16px #ff2f4fcc; animation: {b}-on .4s steps(1, end) 1; }}
.{b}:active:not(:disabled) {{ scale: .98; text-shadow: 0 0 4px #0ea5c6; }}
.{b}:active:not(:disabled)::before {{ opacity: .55; }}
@keyframes {b}-on {{ 0% {{ opacity: .4; }} 25% {{ opacity: 1; }} 45% {{ opacity: .6; }} 65% {{ opacity: 1; }} }}
@media (forced-colors: active) {{ .{b} {{ border: 1px solid ButtonText; text-shadow: none; }} .{b}::before {{ display: none; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}, .{b}::before {{ transition: none; }} .{b}:hover:not(:disabled)::before {{ animation: none; }} .{b}:active:not(:disabled) {{ scale: none; }} }}'''
    return _done("neon", "Neon", ["neon", "dark", "sign", "hover"], html, css,
                 "A small neon sign: a dark plate, a red tube bent around it and letters lit from inside in cyan. The tube has a pale, hot "
                 "core and its glow falls on the plate. Hovering switches it to full: one short flicker of the tube, then steady. The "
                 "letters are almost white, so they stay readable with the glow removed.")


def _holo():
    b = "btn-holo"
    html = f'<button class="{b}" type="button"><span class="{b}__seal" aria-hidden="true"></span>Claim your pass</button>'
    css = f'''{_base(b, "min-height: 50px; padding-inline: 14px 24px; gap: 12px; border-radius: 14px; background: #e6ecef; color: #111318; font-size: 15px; box-shadow: 0 0 0 1px #6d7f88, 0 1px 2px #11131833, 0 12px 22px -14px #0d6b78; transition: box-shadow .25s, translate .25s " + EASE + ";")}
.{b}::before {{ content: ""; position: absolute; z-index: -1; inset: 0; border-radius: inherit; background: repeating-linear-gradient(115deg, #ffffff00 0 5px, #ffffff80 5px 6px), linear-gradient(115deg, #f3f6f7 8%, #a9ecdf 20%, #f7f3a6 29%, #ffc9ae 37%, #f3f6f7 48%, #a5dcfb 60%, #a9ecdf 69%, #f7f3a6 77%, #f3f6f7 90%) 0 0 / 220% 100%; box-shadow: inset 0 0 0 1px #ffffffcc, inset 0 1px 0 1px #ffffff; transition: background-position 1s {EASE}; }}
.{b}__seal {{ flex: none; width: 26px; height: 26px; border-radius: 50%; background: radial-gradient(circle, #ffffff 0 3px, #ffffff00 3.5px 7px, #ffffffb3 7.5px 8px, #ffffff00 8.500px), conic-gradient(#12b5a5, #f2d43c, #ff8a5c, #38a9f0, #12b5a5, #f2d43c, #ff8a5c, #38a9f0, #12b5a5); box-shadow: 0 0 0 1px #11131866, inset 0 0 0 2px #ffffff99; transition: rotate 1s {EASE}; }}
.{b}:hover:not(:disabled) {{ translate: 0 -1px; box-shadow: 0 0 0 1px #5a6b74, 0 2px 4px #11131826, 0 16px 26px -12px #0d6b78; }}
.{b}:hover:not(:disabled)::before {{ background-position: 0 0, 100% 0; }}
.{b}:hover:not(:disabled) .{b}__seal {{ rotate: 180deg; }}
.{b}:active:not(:disabled) {{ translate: 0 1px; box-shadow: 0 0 0 1px #5a6b74, 0 1px 2px #11131833; }}
@media (forced-colors: active) {{ .{b} {{ border: 1px solid ButtonText; }} .{b}::before {{ display: none; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}, .{b}::before, .{b}__seal {{ transition: none; }} .{b}:hover:not(:disabled), .{b}:active:not(:disabled) {{ translate: none; }} .{b}:hover:not(:disabled) .{b}__seal {{ rotate: none; }} }}'''
    return _done("holo", "Holographic", ["holographic", "iridescent", "foil", "hover"], html, css,
                 "Silver foil with a security seal, like a printed event pass. Bands of mint, yellow, peach and sky run across fine "
                 "engraved lines; hovering slides them along and turns the seal, the way a hologram changes when it is tilted. Dark "
                 "text passes on every band.")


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
