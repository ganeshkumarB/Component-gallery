"""Scenes set, buttons: seven looks that are each a small object or scene, not a surface effect (release 0.48.0).

Ticket, Nightfall, Keycaps, Peek, Sketch, Dither and Peel. Each is a real <button> with a :focus-visible ring, a disabled
state, a forced-colors rule and a prefers-reduced-motion block. Looks with a colour identity pin the fill and its ink
together (rule R1); Sketch and Dither use the page's own colours. Nothing moves at rest, every movement runs once, and no
movement changes the button's size, so the layout around it stays still. All are CSS only."""
import importlib.util as _u
from pathlib import Path as _P

_s = _u.spec_from_file_location("_button_visual", _P(__file__).with_name("_button_visual.py"))
_v = _u.module_from_spec(_s)
_s.loader.exec_module(_v)
_base, _svg, EASE, INK, PAPER, ARROW = _v._base, _v._svg, _v.EASE, _v.INK, _v.PAPER, _v.ARROW

SPRING = "cubic-bezier(.34, 1.56, .64, 1)"


def _done(sid, name, tags, html, css, note):
    return dict(id=sid, name=name, family="Creative", tags=["scene", *tags], html=html, css=css, note=note)


def _ticket():
    b = "btn-ticket"
    html = f'<button class="{b}" type="button"><span class="{b}__main">Get tickets</span><span class="{b}__stub">Fri</span></button>'
    # a bite out of all four corners of each part, so the seam reads as a perforation in either direction
    bite = ", ".join(f"radial-gradient(circle at {x} {y}, #0000 6px, #000 6.5px) {x} {y} / 51% 51% no-repeat"
                     for x in ("0", "100%") for y in ("0", "100%"))
    css = f'''{_base(b, "min-height: 48px; padding-inline: 0; gap: 0; border-radius: 8px; background: none; color: #111318; --_d: 1;")}
.{b}:dir(rtl) {{ --_d: -1; }}
.{b}__main, .{b}__stub {{ display: inline-flex; align-items: center; min-height: 48px; color: #111318; -webkit-mask: {bite}; mask: {bite}; transition: rotate .3s {SPRING}, translate .3s {SPRING}; }}
.{b}__main {{ padding-inline: 24px 20px; background: #ff7a59; }}
.{b}__stub {{ padding-inline: 16px 18px; position: relative; background: #ffd0c2; font-variant-numeric: tabular-nums; transform-origin: 50% 100%; }}
.{b}__stub::before {{ content: ""; position: absolute; inset-block: 9px; inset-inline-start: 0; border-inline-start: 2px dotted #111318; opacity: .55; }}
.{b}:hover:not(:disabled) .{b}__main {{ rotate: calc(-1deg * var(--_d)); }}
.{b}:hover:not(:disabled) .{b}__stub {{ rotate: calc(7deg * var(--_d)); translate: calc(5px * var(--_d)) 1px; }}
.{b}:active:not(:disabled) .{b}__stub {{ rotate: calc(13deg * var(--_d)); translate: calc(9px * var(--_d)) 4px; }}
@media (forced-colors: active) {{ .{b}__main, .{b}__stub {{ -webkit-mask: none; mask: none; border: 1px solid ButtonText; }} .{b}__stub::before {{ display: none; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__main, .{b}__stub {{ transition: none; }} .{b}:hover:not(:disabled) .{b}__main {{ rotate: none; }} .{b}:hover:not(:disabled) .{b}__stub {{ rotate: none; translate: calc(3px * var(--_d)) 0; }} .{b}:active:not(:disabled) .{b}__stub {{ rotate: none; }} }}'''
    return _done("ticket", "Ticket", ["ticket", "event", "tear", "hover"], html, css,
                 "A paper ticket with its stub. Hovering starts the tear along the dotted line, and pressing pulls the stub further "
                 "off. The stub holds one short detail (a day, a seat, a price) and is read as part of the button's name.")


def _nightfall():
    b = "btn-nightfall"
    stars = "".join(f'<circle cx="{x}" cy="{y}" r="{r}"/>' for x, y, r in ((322, 11, .9), (341, 7, .7), (362, 13, .8), (377, 6, 1), (398, 9, .7), (437, 11, .9), (455, 19, .8), (290, 8, .8), (250, 12, .7)))
    scene = (f'<svg class="{b}__scene" viewBox="0 0 480 52" aria-hidden="true"><g class="{b}__stars" fill="#ffffff">{stars}</g>'
             f'<g class="{b}__sun"><circle cx="406" cy="20" r="15" fill="#ffd98a" opacity=".28"/><circle cx="406" cy="20" r="9" fill="#ffd166"/></g>'
             f'<path class="{b}__moon" d="M409 11a9 9 0 1 0 8 13a7.500 7.500 0 0 1-8-13z" fill="#fff3cf"/>'
             f'<path class="{b}__far" d="M0 40C60 30 110 42 170 38S270 32 320 38S392 25 424 31S462 37 480 33V52H0z"/>'
             f'<path class="{b}__near" d="M0 47C70 41 130 49 210 46S330 47 372 44S430 38 480 43V52H0z"/>'
             f'<path class="{b}__pine" d="M419 43l4.500-13l4.500 13zM456 43l4-11l4 11z"/>'
             f'<path class="{b}__wall" d="M431 34h20v10h-20z"/><path class="{b}__roof" d="M428 35l13-10l13 10z"/>'
             f'<path class="{b}__window" d="M434 37h5v4h-5z"/><path d="M443 37h4.500v7h-4.500z" fill="#7a3b22"/></svg>')
    html = f'<button class="{b}" type="button">{scene}Book a stay</button>'
    css = f'''{_base(b, "min-height: 52px; padding-inline: 26px 98px; border-radius: 999px; overflow: hidden; background: #1f5fa8 linear-gradient(#17509c, #2a72b8); color: #ffffff; font-size: 15px; box-shadow: 0 10px 20px -12px #17509c;")}
.{b}::before {{ content: ""; position: absolute; z-index: -2; inset: 0; background: linear-gradient(#081430, #1d2f63); opacity: 0; transition: opacity .6s {EASE}; }}
.{b}__scene {{ position: absolute; z-index: -1; inset-block-end: 0; inset-inline-end: 0; width: 480px; max-width: none; height: 52px; }}
.{b}__scene:dir(rtl) {{ scale: -1 1; }}
.{b}__far {{ fill: #20608f; transition: fill .6s {EASE}; }}
.{b}__near {{ fill: #14466e; transition: fill .6s {EASE}; }}
.{b}__pine {{ fill: #0f3a58; transition: fill .6s {EASE}; }}
.{b}__wall {{ fill: #f6e6cb; transition: fill .6s {EASE}; }}
.{b}__roof {{ fill: #c4532f; transition: fill .6s {EASE}; }}
.{b}__window {{ fill: #14466e; transition: fill .3s; }}
.{b}__sun, .{b}__moon {{ transition: translate .6s {EASE}; }}
.{b}__moon {{ translate: 0 -34px; }}
.{b}__stars {{ opacity: 0; transition: opacity .5s; }}
.{b}:hover:not(:disabled)::before, .{b}:hover:not(:disabled) .{b}__stars {{ opacity: 1; }}
.{b}:hover:not(:disabled) .{b}__sun {{ translate: 0 40px; }}
.{b}:hover:not(:disabled) .{b}__moon {{ translate: 0 0; transition-delay: .12s; }}
.{b}:hover:not(:disabled) .{b}__far {{ fill: #152650; }}
.{b}:hover:not(:disabled) .{b}__near {{ fill: #0c1838; }}
.{b}:hover:not(:disabled) .{b}__pine {{ fill: #08112a; }}
.{b}:hover:not(:disabled) .{b}__window {{ fill: #ffd166; transition-delay: .35s; }}
.{b}:hover:not(:disabled) .{b}__wall {{ fill: #56618c; }}
.{b}:hover:not(:disabled) .{b}__roof {{ fill: #8a3d2b; }}
.{b}:active:not(:disabled) {{ scale: .98; }}
@media (forced-colors: active) {{ .{b} {{ border: 1px solid ButtonText; }} .{b}::before, .{b}__scene {{ display: none; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}::before, .{b}__scene * {{ transition: none; }} .{b}:active:not(:disabled) {{ scale: none; }} }}'''
    return _done("nightfall", "Nightfall", ["sky", "night", "travel", "hover"], html, css,
                 "A cabin in the hills, by day until the pointer arrives. Then the sun sets, the moon drops in, stars come out and "
                 "someone switches on the light in the window. White text holds on both skies. With reduced motion the two "
                 "skies swap at once.")


def _keycaps():
    b = "btn-keycaps"
    enter = _svg('<path d="M19 6v5a3 3 0 0 1-3 3H5M9 10l-4 4 4 4"/>')
    keys = "".join(f'<span class="{b}__key">{c}</span>' for c in "Ship") + f'<span class="{b}__key {b}__key--go">{enter}</span>'
    html = f'<button class="{b}" type="button"><span class="{b}__say">Ship</span><span class="{b}__keys" aria-hidden="true">{keys}</span></button>'
    delays = "\n".join(f".{b}__key:nth-child({i}) {{ animation-delay: {(i - 1) * 80}ms; }}" for i in range(2, 6))
    css = f'''{_base(b, "min-height: 48px; padding: 5px; border-radius: 13px; background: #23262d; color: #ffffff; box-shadow: inset 0 0 0 1px #4b505b;")}
.{b}__say {{ position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }}
.{b}__keys {{ display: inline-flex; gap: 4px; }}
.{b}__key {{ display: inline-grid; place-items: center; box-sizing: border-box; min-width: 34px; height: 38px; padding: 0 0 4px; border-radius: 8px; background: #f4f1e8; color: #111318; box-shadow: inset 0 -4px 0 #cfc9b8, inset 0 0 0 1px #ffffff; transition: translate .12s, box-shadow .12s; }}
.{b}__key--go {{ min-width: 48px; background: #ffb52e; box-shadow: inset 0 -4px 0 #cf8300, inset 0 0 0 1px #ffd98f; }}
.{b}:hover:not(:disabled) .{b}__key {{ animation-name: {b}-type; animation-duration: .26s; animation-timing-function: ease-out; }}
{delays}
.{b}:active:not(:disabled) .{b}__key {{ animation: none; translate: 0 2px; box-shadow: inset 0 -1px 0 #cfc9b8, inset 0 0 0 1px #ffffff; }}
@keyframes {b}-type {{ 45% {{ translate: 0 3px; box-shadow: inset 0 -1px 0 #cfc9b8, inset 0 0 0 1px #ffffff; }} }}
@media (forced-colors: active) {{ .{b} {{ border: 1px solid ButtonText; }} .{b}__key {{ border: 1px solid ButtonText; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__key {{ transition: none; }} .{b}:hover:not(:disabled) .{b}__key {{ animation: none; }} }}'''
    return _done("keycaps", "Keycaps", ["keyboard", "type", "tactile", "hover"], html, css,
                 "The label is typed on real keys. Hovering presses them one after another, ending on Enter; pressing the button "
                 "pushes the whole row down. Screen readers get the word once, from a hidden label. Keep it to one short word.")


# The 3D Sunny, waving: a small picture kept inside the CSS, so the copied button needs no other file.
SUNNY = "data:image/webp;base64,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"


def _peek():
    b = "btn-peek"
    html = (f'<button class="{b}" type="button"><span class="{b}__pal" aria-hidden="true"></span>'
            f'<span class="{b}__face">Say hello</span></button>')
    css = f'''{_base(b, "padding-inline: 0; border-radius: 16px; background: none; color: #ffffff;")}
.{b}__face {{ position: relative; display: inline-flex; align-items: center; min-height: 48px; padding-inline: 32px; border-radius: 16px; background: #186a4c linear-gradient(#1d7654, #155f44); color: #ffffff; font-size: 15px; box-shadow: inset 0 1px 0 #ffffff40, inset 0 0 0 1px #0f4a3533, 0 10px 18px -12px #0f4a35; }}
.{b}__pal {{ position: absolute; z-index: -1; inset-block-end: calc(100% - 20px); left: calc(50% - 38px); width: 78px; height: 70px; background: url("{SUNNY}") 0 0 / 100% 100% no-repeat; transform-origin: 50% 90%; transition: translate .4s {SPRING}; }}
.{b}:hover:not(:disabled) .{b}__pal {{ translate: 0 -11px; animation: {b}-wave .9s .3s ease-in-out 1; }}
.{b}:active:not(:disabled) .{b}__pal {{ translate: 0 12px; animation: none; transition-duration: .12s; }}
@keyframes {b}-wave {{ 25%, 75% {{ rotate: 6deg; }} 50% {{ rotate: -5deg; }} }}
@media (forced-colors: active) {{ .{b}__face {{ border: 1px solid ButtonText; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__pal {{ transition: none; }} .{b}:hover:not(:disabled) .{b}__pal {{ animation: none; }} }}'''
    return _done("peek", "Peek", ["character", "3d", "friendly", "hover"], html, css,
                 "Sunny, the gallery's 3D mascot, looks over the top of this button. When the pointer arrives it climbs up with a "
                 "smile and waves; pressing makes it duck. The picture is 5 KB and sits inside the CSS: put your own character in its "
                 "place. Leave 60px free above the button for it.")


def _sketch():
    b = "btn-sketch"
    one = "M5 6C44 2 112 4 155 5C158 15 156 30 155 39C108 42 50 40 5 40C3 28 3 16 5 6Z"
    two = "M7 4C52 6 108 2 153 6C155 17 158 28 154 41C104 38 46 42 6 38C6 27 2 17 7 4Z"
    fill = "M10 36L20 9L30 36L42 8L52 37L64 8L74 37L86 8L96 37L108 8L118 37L130 8L140 37L151 9"
    html = (f'<button class="{b}" type="button"><svg class="{b}__art" viewBox="0 0 160 44" preserveAspectRatio="none" fill="none" stroke-linecap="round" '
            f'stroke-linejoin="round" aria-hidden="true"><path class="{b}__fill" d="{fill}"/><path class="{b}__one" d="{one}"/><path class="{b}__two" d="{two}"/></svg>Start a draft</button>')
    css = f'''{_base(b, "min-height: 46px; padding-inline: 28px; border-radius: 8px; background: " + PAPER + "; color: " + INK + ";")}
.{b}__art {{ position: absolute; z-index: -1; inset: 0; width: 100%; height: 100%; }}
.{b}__fill {{ stroke: color-mix(in srgb, var(--accent, #2f62e8) 26%, {PAPER}); stroke-width: 8; clip-path: inset(0 100% 0 0); transition: clip-path .5s linear; }}
.{b}__one, .{b}__two {{ stroke: {INK}; stroke-width: 1.8; }}
.{b}__two {{ opacity: 0; }}
.{b}:hover:not(:disabled) .{b}__fill {{ clip-path: inset(0 0 0 0); }}
.{b}:hover:not(:disabled) .{b}__one {{ animation: {b}-boil .32s steps(1, end) 3; }}
.{b}:hover:not(:disabled) .{b}__two {{ animation: {b}-boil .32s steps(1, end) 3 reverse; }}
.{b}:active:not(:disabled) {{ translate: 0 1px; }}
.{b}:active:not(:disabled) .{b}__two {{ opacity: 1; }}
@keyframes {b}-boil {{ 0% {{ opacity: 1; }} 50% {{ opacity: 0; }} 100% {{ opacity: 0; }} }}
@media (forced-colors: active) {{ .{b} {{ border: 1px solid ButtonText; }} .{b}__art {{ display: none; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__fill {{ transition: none; }} .{b}:hover:not(:disabled) .{b}__one, .{b}:hover:not(:disabled) .{b}__two {{ animation: none; }} }}'''
    return _done("sketch", "Sketch", ["hand-drawn", "pencil", "outline", "hover"], html, css,
                 "Drawn by hand, in the page's own ink. Hovering colours it in with one marker scribble while the outline wobbles "
                 "between two drawings, the way hand-drawn animation does; pressing leaves both lines showing. The marker is a "
                 "light tint of the accent, so the label keeps its contrast in both themes.")


def _dither():
    b = "btn-dither"
    html = f'<button class="{b}" type="button"><span class="{b}__px" aria-hidden="true"></span><span class="{b}__label">Start building</span></button>'
    # 4px pixels in 4px columns, thinning out: solid, every other pixel (offset, so they checker), then one in four
    columns = [(0, 0, 4), (4, 0, 8), (8, 4, 8), (12, 0, 8), (16, 4, 8), (24, 0, 16)]
    mask = ", ".join(f"linear-gradient(#000 4px, #0000 4px) {x}px {y}px / 4px {step}px repeat-y" for x, y, step in columns)
    css = f'''{_base(b, "min-height: 48px; padding-inline: 24px 76px; border-radius: 0; background: none; color: " + PAPER + ";")}
.{b}__label {{ background: {INK}; color: {PAPER}; }}  /* its own ground, so the label never depends on the layer behind it */
.{b}__px {{ position: absolute; z-index: -1; inset: 0; direction: ltr; }}
.{b}:dir(rtl) .{b}__px {{ scale: -1 1; }}
.{b}__px::before {{ content: ""; position: absolute; inset: 0 52px 0 0; background: {INK}; transition: right .28s steps(6, end); }}
.{b}__px::after {{ content: ""; position: absolute; inset-block: 0; right: 24px; width: 32px; background: {INK}; -webkit-mask: {mask}; mask: {mask}; transition: right .28s steps(6, end); }}
.{b}:hover:not(:disabled) .{b}__px::before {{ right: 28px; }}
.{b}:hover:not(:disabled) .{b}__px::after {{ right: 0; }}
.{b}:active:not(:disabled) .{b}__px::before {{ right: 60px; }}
.{b}:active:not(:disabled) .{b}__px::after {{ right: 32px; }}
@media (forced-colors: active) {{ .{b} {{ border: 1px solid ButtonText; color: ButtonText; }} .{b}__label {{ background: none; color: ButtonText; }} .{b}__px {{ display: none; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__px::before, .{b}__px::after {{ transition: none; }} }}'''
    return _done("dither", "Dither", ["pixel", "dither", "monochrome", "hover"], html, css,
                 "A solid block that breaks into 4px pixels at its end. Hovering pushes the pixels forward in six hard steps and the "
                 "block fills in behind them; pressing pulls them back. It uses the page's ink, so it turns to paper on a dark page.")


def _peel():
    b = "btn-peel"
    html = (f'<button class="{b}" type="button"><span class="{b}__sheet" aria-hidden="true">{_svg(ARROW, b + "__icon", 14)}</span>'
            f'<span class="{b}__label">See what’s new</span></button>')
    cut = lambda f: f"polygon(0 0, 100% 0, 100% calc(100% - {f}), calc(100% - {f}) 100%, 0 100%)"
    css = f'''{_base(b, "min-height: 48px; padding-inline: 24px 48px; border-radius: 12px; background: none; color: #111318;")}
.{b}__label {{ background: #ffb3d1; }}
.{b}__sheet {{ position: absolute; z-index: -1; inset: 0; direction: ltr; border-radius: 12px; overflow: hidden; background: #5b1236; }}
.{b}:dir(rtl) .{b}__sheet {{ scale: -1 1; }}
.{b}__sheet::before {{ content: ""; position: absolute; inset: 0; background: #ffb3d1; clip-path: {cut("16px")}; transition: clip-path .35s {EASE}; }}
.{b}__sheet::after {{ content: ""; position: absolute; right: 0; bottom: 0; width: 16px; height: 16px; border-radius: 5px 0 0 0; background: linear-gradient(135deg, #ffe9f2, #ee7fae 50%, #ee7fae00 50%); transition: width .35s {EASE}, height .35s {EASE}; }}
.{b}__icon {{ position: absolute; right: 4px; bottom: 4px; color: #ffb3d1; opacity: 0; transition: opacity .2s; }}
.{b}:hover:not(:disabled) .{b}__sheet::before {{ clip-path: {cut("38px")}; }}
.{b}:hover:not(:disabled) .{b}__sheet::after {{ width: 38px; height: 38px; }}
.{b}:hover:not(:disabled) .{b}__icon {{ opacity: 1; transition-delay: .12s; }}
.{b}:active:not(:disabled) .{b}__sheet::before {{ clip-path: {cut("28px")}; }}
.{b}:active:not(:disabled) .{b}__sheet::after {{ width: 28px; height: 28px; }}
@media (forced-colors: active) {{ .{b} {{ border: 1px solid ButtonText; }} .{b}__sheet {{ display: none; }} .{b}__label {{ background: none; color: ButtonText; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__sheet::before, .{b}__sheet::after, .{b}__icon {{ transition: none; }} }}'''
    return _done("peel", "Peel", ["sticker", "corner", "reveal", "hover"], html, css,
                 "A pink sticker with one corner already lifting. Hovering peels it back and shows an arrow on the dark layer "
                 "under it; pressing smooths it down again. The label has its own room, so the fold never covers a letter.")


SCENES = [_ticket(), _nightfall(), _keycaps(), _peek(), _sketch(), _dither(), _peel()]
