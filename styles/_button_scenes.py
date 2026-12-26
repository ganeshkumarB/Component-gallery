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
    html = f'<button class="{b}" type="button"><span class="{b}__sky" aria-hidden="true"></span>Book a stay</button>'
    css = f'''{_base(b, "min-height: 48px; padding-inline: 24px 56px; border-radius: 999px; overflow: hidden; background: #1e5aa8; color: #ffffff;")}
.{b}::before {{ content: ""; position: absolute; z-index: -3; inset: 0; background: radial-gradient(circle at 20px 10px, #ffffff 0 1px, #ffffff00 1.5px), radial-gradient(circle at 52px 7px, #ffffff 0 0.8px, #ffffff00 1.3px), radial-gradient(circle at 88px 9px, #ffffff 0 1px, #ffffff00 1.5px), radial-gradient(circle at calc(100% - 66px) 6px, #ffffff 0 0.8px, #ffffff00 1.3px), radial-gradient(circle at calc(100% - 54px) 15px, #ffffff 0 1px, #ffffff00 1.5px), radial-gradient(circle at calc(100% - 14px) 27px, #ffffff 0 0.8px, #ffffff00 1.3px), #0b1a33; opacity: 0; transition: opacity .5s {EASE}; }}
.{b}__sky {{ position: absolute; z-index: -2; inset-block: 0; inset-inline-end: 18px; width: 24px; }}
.{b}__sky::before {{ content: ""; position: absolute; inset-block-start: 9px; inset-inline-start: 0; width: 24px; height: 24px; border-radius: 50%; background: #ffd166; transition: translate .5s {EASE}; }}
.{b}__sky::after {{ content: ""; position: absolute; inset-block-start: 9px; inset-inline-start: 2px; width: 20px; height: 20px; border-radius: 50%; box-shadow: inset -6px 3px 0 #f4f1de; translate: 0 -34px; transition: translate .5s {EASE}; }}
.{b}::after {{ content: ""; position: absolute; z-index: -1; inset: 0; background: radial-gradient(60px 22px at 82% 112%, #174680 98%, #17468000), radial-gradient(90px 18px at 52% 112%, #174680 98%, #17468000), radial-gradient(70px 20px at 14% 112%, #174680 98%, #17468000); transition: filter .5s {EASE}; }}
.{b}:hover:not(:disabled)::before {{ opacity: 1; }}
.{b}:hover:not(:disabled)::after {{ filter: brightness(.62); }}
.{b}:hover:not(:disabled) .{b}__sky::before {{ translate: 0 40px; }}
.{b}:hover:not(:disabled) .{b}__sky::after {{ translate: 0 0; transition-delay: .12s; }}
.{b}:active:not(:disabled) {{ scale: .98; }}
@media (forced-colors: active) {{ .{b} {{ border: 1px solid ButtonText; }} .{b}::before, .{b}::after, .{b}__sky {{ display: none; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}::before, .{b}::after, .{b}__sky::before, .{b}__sky::after {{ transition: none; }} .{b}:active:not(:disabled) {{ scale: none; }} }}'''
    return _done("nightfall", "Nightfall", ["sky", "night", "travel", "hover"], html, css,
                 "A day in one button: the sun stands over low hills until the pointer arrives, then it sets, the sky turns navy, "
                 "stars come out and a crescent moon drops in. White text holds on both skies. With reduced motion the two "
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


def _peek():
    b = "btn-peek"
    html = (f'<button class="{b}" type="button"><span class="{b}__pal" aria-hidden="true"></span>'
            f'<span class="{b}__face">Say hello</span></button>')
    eye = "#111318 0 2.4px, #11131800 2.9px"
    css = f'''{_base(b, "padding-inline: 0; border-radius: 14px; background: none; color: #ffffff;")}
.{b}__face {{ position: relative; display: inline-flex; align-items: center; min-height: 44px; padding-inline: 28px; border-radius: 14px; background: #17694a; color: #ffffff; transition: background-color .2s; }}
.{b}__face::before {{ content: ""; position: absolute; inset-block-start: -4px; inset-inline-start: calc(50% - 21px); width: 42px; height: 8px; background: radial-gradient(closest-side, #ffcf4a 96%, #ffcf4a00) 0 0 / 10px 8px no-repeat, radial-gradient(closest-side, #ffcf4a 96%, #ffcf4a00) 100% 0 / 10px 8px no-repeat; scale: 1 0; transform-origin: 50% 100%; transition: scale .2s {EASE}; }}
.{b}__pal {{ position: absolute; z-index: -1; inset-block-start: -7px; inset-inline-start: calc(50% - 18px); width: 36px; height: 34px; border-radius: 18px 18px 6px 6px; background: #ffcf4a; transition: translate .35s {SPRING}; }}
.{b}__pal::before {{ content: ""; position: absolute; inset-block-start: 10px; inset-inline-start: 7px; width: 22px; height: 7px; background: radial-gradient(circle at 5px 50%, {eye}), radial-gradient(circle at 17px 50%, {eye}); }}
.{b}__pal::after {{ content: ""; position: absolute; inset-block-start: -5px; inset-inline-start: 16px; width: 4px; height: 8px; border-radius: 4px; background: #17694a; }}
.{b}:hover:not(:disabled) .{b}__pal {{ translate: 0 -16px; }}
.{b}:hover:not(:disabled) .{b}__pal::before {{ animation: {b}-blink .9s .35s 1; }}
.{b}:hover:not(:disabled) .{b}__face::before {{ scale: 1; transition-delay: .12s; }}
.{b}:hover:not(:disabled) .{b}__face {{ background: #125a3f; }}
.{b}:active:not(:disabled) .{b}__pal {{ translate: 0 4px; transition-duration: .12s; }}
.{b}:active:not(:disabled) .{b}__face::before {{ scale: 1 0; transition-delay: 0s; }}
@keyframes {b}-blink {{ 0%, 24%, 40%, 100% {{ scale: 1; }} 32% {{ scale: 1 .1; }} }}
@media (forced-colors: active) {{ .{b}__face {{ border: 1px solid ButtonText; }} .{b}__pal, .{b}__face::before {{ display: none; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__pal, .{b}__face::before {{ transition: none; }} .{b}:hover:not(:disabled) .{b}__pal::before {{ animation: none; }} }}'''
    return _done("peek", "Peek", ["character", "friendly", "playful", "hover"], html, css,
                 "Someone lives behind this button. Only the top of a head shows until the pointer arrives; then it climbs up, holds "
                 "on to the edge and blinks once. Pressing makes it duck. Leave 24px free above the button for it.")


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
