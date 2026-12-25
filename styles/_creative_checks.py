"""Creative set, checkboxes: twelve monochrome checkbox interactions (Motion lab).

Studied from a reference reel of twelve checkbox micro-interactions and rebuilt from scratch on the gallery's tokens:
the box fills with the page's ink (--fg) and the tick takes the page colour (--bg), so the set reads white on black in
dark mode and black on white in light. Every one keeps a real <input type="checkbox">, a :focus-visible ring, a disabled
state, a forced-colors rule and a prefers-reduced-motion block that keeps the end state and drops the motion.
Cascade and Partial count are Select all groups: checkbox.js keeps the parent and its mixed state in sync.
Press effects (ripple, rays, squash) use the :active trick: pressing snaps them in with no transition, letting go
plays them out, so nothing plays when the page loads."""

EASE = "cubic-bezier(.2, .8, .2, 1)"
SPRING = "cubic-bezier(.34, 1.8, .64, 1)"
RING = "outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px;"

TICK = ('<svg class="{b}__tick" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" '
        'stroke-linejoin="round" aria-hidden="true"><path class="{b}__path" d="M5 12.5l4.5 4.5L19 7.5" pathLength="1"/></svg>')


def _vars(b):
    return (f"--_ink: var(--fg, #111318); --_paper: var(--bg, #ffffff); --_well: var(--bg-2, #f4f5f7); "
            f"--_edge: var(--muted, #666e7b);")


def _row(b, gap=10, pill=False):
    """The clickable label row: the root of a one-checkbox style."""
    pill_css = ("box-sizing: border-box; padding-block: 10px; padding-inline: 12px 16px; border: 1px solid var(--line, #e5e7eb); "
                "border-radius: 12px; background: var(--bg, #ffffff); ") if pill else ""
    return (f".{b} {{ {_vars(b)} display: flex; flex-direction: column; align-items: flex-start; gap: {12 if pill else 14}px; color: var(--fg, #111318); font-size: 14px; line-height: 1.4; }}\n"
            f".{b}__item {{ position: relative; display: inline-flex; align-items: center; gap: {gap}px; min-block-size: 24px; {pill_css}cursor: pointer; user-select: none; -webkit-tap-highlight-color: transparent; }}\n"
            f".{b}__item:has(:disabled) {{ color: var(--muted, #666e7b); cursor: not-allowed; }}\n"
            f".{b}__input {{ position: absolute; opacity: 0; width: 1px; height: 1px; margin: 0; pointer-events: none; }}")


def _tick(b, size=14, delay=".12s", box="box"):
    return (f".{b}__tick {{ position: relative; width: {size}px; height: {size}px; }}\n"
            f".{b}__path {{ stroke-dasharray: 1; stroke-dashoffset: 1; transition: stroke-dashoffset .1s; }}\n"
            f".{b}__input:checked + .{b}__{box} .{b}__path {{ stroke-dashoffset: 0; transition: stroke-dashoffset .22s {delay} ease-out; }}")


def _label(b, rows, inner):
    """A ticked row and an unticked one, so the card shows both states."""
    return f'<div class="{b}">' + "".join(
        f'<label class="{b}__item"><input class="{b}__input" type="checkbox"{" checked" if on else ""}>{inner}{text}</label>'
        for text, on in rows) + "</div>"


def _done(sid, name, tags, html, css, note, js=False):
    d = dict(id=sid, name=name, family="Creative", tags=["motion", "monochrome", *tags], html=html, css=css, note=note)
    if js:
        d["js"] = True
    return d


# ------------------------------------------------------------------ 01 basics

def _magnetic():
    b = "check-magnetic"
    zones = "".join(f'<span class="{b}__z"></span>' for _ in range(9))
    html = _label(b, [("Remember me", True), ("Email me a sign-in link", False)], f'<span class="{b}__mag" aria-hidden="true"><span class="{b}__box">{TICK.format(b=b)}</span>'
                                    f'<span class="{b}__field">{zones}</span></span>')
    pulls = "\n".join(
        f".{b}__item:has(.{b}__z:nth-child({i + 1}):hover) {{ --_mx: {i % 3 - 1}; --_my: {i // 3 - 1};{' --_s: 1.08;' if i == 4 else ''} }}"
        for i in range(9))
    css = f'''{_row(b, pill=True)}
.{b} {{ --_flip: 1; }}
.{b}__item {{ --_mx: 0; --_my: 0; --_s: 1; }}
.{b}:dir(rtl) {{ --_flip: -1; }}
.{b}__mag {{ position: relative; display: grid; place-items: center; width: 22px; height: 22px; }}
.{b}__field {{ position: absolute; inset: -14px; z-index: 1; display: grid; grid-template: repeat(3, 1fr) / repeat(3, 1fr); }}
{pulls}
.{b}__box {{ position: relative; display: grid; place-items: center; box-sizing: border-box; width: 22px; height: 22px; border: 1.5px solid var(--_edge); border-radius: 7px; background: var(--_well); color: var(--_paper); overflow: hidden; translate: calc(var(--_mx) * var(--_flip) * 3px) calc(var(--_my) * 3px); rotate: calc(var(--_mx) * var(--_flip) * 6deg); scale: var(--_s); transition: translate .18s ease-out, rotate .18s ease-out, scale .18s ease-out, border-color .15s; }}
.{b}__box::before {{ content: ""; position: absolute; inset: 0; background: var(--_ink); clip-path: circle(0 at calc(50% + var(--_mx) * var(--_flip) * 30%) calc(50% + var(--_my) * 30%)); transition: clip-path .2s ease-in; }}
{_tick(b, delay=".16s", box="mag")}
.{b}__item:hover .{b}__box {{ border-color: var(--_ink); }}
.{b}__item:active .{b}__box {{ scale: .88; }}
.{b}__input:checked + .{b}__mag .{b}__box {{ border-color: var(--_ink); }}
.{b}__input:checked + .{b}__mag .{b}__box::before {{ clip-path: circle(80% at calc(50% + var(--_mx) * var(--_flip) * 30%) calc(50% + var(--_my) * 30%)); transition: clip-path .36s {EASE}; }}
.{b}__input:focus-visible + .{b}__mag .{b}__box {{ {RING} }}
.{b}__input:disabled + .{b}__mag {{ opacity: .45; pointer-events: none; }}
.{b}__item:has(:disabled) .{b}__box {{ translate: none; rotate: none; scale: 1; }}
@media (forced-colors: active) {{ .{b}__box {{ border-color: CanvasText; }} .{b}__box::before, .{b}__tick {{ forced-color-adjust: none; }} .{b}__input:checked + .{b}__mag .{b}__box {{ color: HighlightText; }} .{b}__input:checked + .{b}__mag .{b}__box::before {{ background: Highlight; }} .{b}__tick {{ color: HighlightText; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__box {{ translate: none; rotate: none; transition: none; }} .{b}__box::before, .{b}__input:checked + .{b}__mag .{b}__box::before, .{b}__path {{ transition: none; }} }}'''
    return _done("magnetic", "Magnetic", ["pointer", "pull", "fill"], html, css,
                 "The box leans toward the pointer as it comes near, from any side, and the ink floods in from where you click. "
                 "Nine invisible hover zones around the box do the pulling, so it is CSS only; they sit inside the label, so they "
                 "also make the target larger.")


def _liquid():
    b = "check-liquid-fill"
    html = _label(b, [("Sync over Wi-Fi only", True), ("Download in the background", False)], f'<span class="{b}__box"><span class="{b}__wave" aria-hidden="true"></span>{TICK.format(b=b)}</span>')
    css = f'''{_row(b, 12)}
.{b}__box {{ position: relative; display: grid; place-items: center; box-sizing: border-box; width: 28px; height: 28px; border: 1.5px solid var(--_edge); border-radius: 8px; background: var(--_well); color: var(--_paper); overflow: hidden; isolation: isolate; transition: border-color .15s, scale .15s; }}
.{b}__wave {{ position: absolute; inset-inline-start: -50%; top: 135%; width: 200%; aspect-ratio: 1; border-radius: 42%; background: var(--_ink); animation: {b}-spin 2.4s linear infinite; transition: top .6s cubic-bezier(.4, 0, .2, 1); }}
{_tick(b, 16, ".42s")}
.{b}__item:hover .{b}__box {{ border-color: var(--_ink); }}
.{b}__item:active .{b}__box {{ scale: .94; }}
.{b}__input:checked + .{b}__box {{ border-color: var(--_ink); }}
.{b}__input:checked + .{b}__box .{b}__wave {{ top: -75%; }}
.{b}__input:focus-visible + .{b}__box {{ {RING} }}
.{b}__input:disabled + .{b}__box {{ opacity: .45; }}
@keyframes {b}-spin {{ to {{ rotate: 360deg; }} }}
@media (forced-colors: active) {{ .{b}__box {{ border-color: CanvasText; }} .{b}__wave, .{b}__tick {{ forced-color-adjust: none; }} .{b}__input:checked + .{b}__box {{ color: HighlightText; }} .{b}__wave {{ background: Highlight; }} .{b}__tick {{ color: HighlightText; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__wave {{ border-radius: 0; animation: none; transition: none; }} .{b}__box, .{b}__path {{ transition: none; }} }}'''
    return _done("liquid-fill", "Liquid fill", ["liquid", "wave", "fill"], html, css,
                 "Ink rises in the box with a turning wave on its surface, and the tick draws once it is full. Unticking drains it. "
                 "The wave is one rounded square spinning behind the box's edge; with reduced motion it fills flat and at once.")


def _key():
    b = "check-key-press"
    html = _label(b, [("Mark as reviewed", True), ("Request changes", False)], f'<span class="{b}__key">{TICK.format(b=b)}</span>')
    css = f'''{_row(b, 12)}
.{b} {{ --_base: color-mix(in srgb, var(--fg, #111318) 30%, var(--bg-2, #f4f5f7)); padding-bottom: 4px; }}
.{b}__key {{ position: relative; display: grid; place-items: center; box-sizing: border-box; width: 24px; height: 24px; border: 1.5px solid var(--_edge); border-radius: 7px; background: var(--_well); color: var(--_paper); box-shadow: 0 4px 0 var(--_base); translate: 0 -2px; transition: translate .35s {SPRING}, box-shadow .35s {SPRING}, background-color .18s, border-color .15s; }}
{_tick(b, delay=".08s", box="key")}
.{b}__item:hover .{b}__key {{ border-color: var(--_ink); }}
.{b}__item:active .{b}__key {{ translate: 0 2px; box-shadow: 0 0 0 var(--_base); transition: translate .08s ease-out, box-shadow .08s ease-out; }}
.{b}__input:checked + .{b}__key {{ border-color: var(--_ink); background: var(--_ink); }}
.{b}__input:focus-visible + .{b}__key {{ {RING} }}
.{b}__input:disabled + .{b}__key {{ opacity: .45; translate: 0 2px; box-shadow: none; }}
@media (forced-colors: active) {{ .{b}__key {{ border-color: CanvasText; box-shadow: 0 4px 0 CanvasText; }} .{b}__input:checked + .{b}__key {{ background: Highlight; color: HighlightText; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__key, .{b}__item:active .{b}__key, .{b}__path {{ transition: none; }} }}'''
    return _done("key-press", "Key press", ["press", "depth", "tactile"], html, css,
                 "A key cap on its own base: pressing sinks it flat, letting go springs it back up past its rest, and the tick "
                 "draws as it lands. The base is the ink mixed into the surface, so it reads in light and dark.")


# ------------------------------------------------------------------ 02 motion

def _elastic():
    b = "check-elastic"
    html = _label(b, [("Notify the team", True), ("Post in the channel", False)], f'<span class="{b}__box">{TICK.format(b=b)}</span>')
    css = f'''{_row(b)}
.{b}__box {{ position: relative; display: grid; place-items: center; box-sizing: border-box; width: 22px; height: 22px; border: 1.5px solid var(--_edge); border-radius: 7px; background: var(--_well); color: var(--_paper); transition: scale .55s {SPRING}, rotate .55s {SPRING}, background-color .15s, border-color .15s; }}
.{b}__tick {{ position: relative; width: 14px; height: 14px; scale: 0; transition: scale .2s; }}
.{b}__item:hover .{b}__box {{ border-color: var(--_ink); }}
.{b}__item:active .{b}__box {{ scale: 1.28 .72; rotate: -5deg; transition: scale .12s ease-out, rotate .12s ease-out; }}
.{b}__item:active .{b}__input:checked + .{b}__box {{ scale: .7 1.25; rotate: 7deg; }}
.{b}__input:checked + .{b}__box {{ border-color: var(--_ink); background: var(--_ink); }}
.{b}__input:checked + .{b}__box .{b}__tick {{ scale: 1; transition: scale .45s .06s {SPRING}; }}
.{b}__input:focus-visible + .{b}__box {{ {RING} }}
.{b}__input:disabled + .{b}__box {{ opacity: .45; scale: 1; rotate: none; }}
@media (forced-colors: active) {{ .{b}__box {{ border-color: CanvasText; }} .{b}__input:checked + .{b}__box {{ background: Highlight; color: HighlightText; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__box, .{b}__item:active .{b}__box {{ scale: 1; rotate: none; transition: none; }} .{b}__tick, .{b}__input:checked + .{b}__box .{b}__tick {{ transition: none; }} }}'''
    return _done("elastic", "Elastic", ["spring", "squash", "stretch"], html, css,
                 "Pressing to tick squashes the box wide; pressing to untick stretches it tall. Letting go springs it back past "
                 "square and the tick pops in. Scale and rotate only, so nothing around it moves.")


def _flip():
    b = "check-flip"
    html = _label(b, [("Include attachments", True), ("Include comments", False)], f'<span class="{b}__card" aria-hidden="true"><span class="{b}__face {b}__face--off"></span>'
                                            f'<span class="{b}__face {b}__face--on">{TICK.format(b=b)}</span></span>')
    css = f'''{_row(b)}
.{b}__card {{ position: relative; display: grid; width: 22px; height: 22px; border-radius: 7px; transform: perspective(120px) rotateY(0deg); transform-style: preserve-3d; transition: transform .6s cubic-bezier(.3, 1.35, .5, 1), scale .15s; }}
.{b}__face {{ grid-area: 1 / 1; display: grid; place-items: center; box-sizing: border-box; border-radius: 7px; backface-visibility: hidden; }}
.{b}__face--off {{ border: 1.5px solid var(--_edge); background: var(--_well); transition: border-color .15s; }}
.{b}__face--on {{ background: var(--_ink); color: var(--_paper); transform: rotateY(180deg); }}
.{b}__tick {{ width: 14px; height: 14px; }}
.{b}__item:hover .{b}__face--off {{ border-color: var(--_ink); }}
.{b}__item:active .{b}__card {{ scale: .9; }}
.{b}__input:checked + .{b}__card {{ transform: perspective(120px) rotateY(180deg); }}
.{b}__input:focus-visible + .{b}__card {{ {RING} }}
.{b}__input:disabled + .{b}__card {{ opacity: .45; }}
@media (forced-colors: active) {{ .{b}__face--off {{ border-color: CanvasText; }} .{b}__face--on {{ forced-color-adjust: none; background: Highlight; color: HighlightText; }} .{b}__input:checked + .{b}__card {{ color: HighlightText; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__card {{ transition: none; }} }}'''
    return _done("flip", "Flip", ["3d", "flip", "card"], html, css,
                 "The box is a card with two faces: ticking turns it over to the inked side with the tick, unticking turns it back. "
                 "The turn overshoots a little and settles. The faces are aria-hidden; the input carries the state.")


def _shift():
    b = "check-shape-shift"
    html = _label(b, [("Pin to top", True), ("Pin to sidebar", False)], f'<span class="{b}__box"><span class="{b}__shape" aria-hidden="true"></span>{TICK.format(b=b)}</span>')
    css = f'''{_row(b)}
.{b}__box {{ position: relative; display: grid; place-items: center; width: 22px; height: 22px; border-radius: 6px; color: var(--_paper); }}
.{b}__input:checked + .{b}__box {{ border-radius: 50%; }}
.{b}__shape {{ position: absolute; inset: 0; box-sizing: border-box; border: 1.5px solid var(--_edge); border-radius: 6px; background: var(--_well); transition: rotate .55s cubic-bezier(.5, 0, .2, 1), border-radius .55s cubic-bezier(.5, 0, .2, 1), background-color .25s, border-color .2s, scale .15s; }}
{_tick(b, delay=".34s")}
.{b}__item:hover .{b}__shape {{ border-color: var(--_ink); }}
.{b}__item:active .{b}__shape {{ scale: .88; }}
.{b}__input:checked + .{b}__box .{b}__shape {{ rotate: 90deg; border-radius: 50%; border-color: var(--_ink); background: var(--_ink); }}
.{b}__input:focus-visible + .{b}__box {{ {RING} }}
.{b}__input:disabled + .{b}__box {{ opacity: .45; }}
@media (forced-colors: active) {{ .{b}__shape {{ border-color: CanvasText; }} .{b}__shape, .{b}__tick {{ forced-color-adjust: none; }} .{b}__input:checked + .{b}__box .{b}__shape {{ background: Highlight; }} .{b}__tick {{ color: HighlightText; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__shape, .{b}__path {{ transition: none; }} .{b}__input:checked + .{b}__box .{b}__shape {{ rotate: none; }} }}'''
    return _done("shape-shift", "Shape shift", ["morph", "circle", "rotate"], html, css,
                 "Ticking turns the square through a diamond into a filled circle, then the tick draws. Unticking turns it back "
                 "into a square. One rotate and one border-radius transition do the whole morph.")


# ------------------------------------------------------------------ 03 reveal

def _ripple():
    b = "check-ripple"
    html = _label(b, [("Share with workspace", True), ("Share with guests", False)], f'<span class="{b}__box">{TICK.format(b=b)}</span>')
    css = f'''{_row(b)}
.{b}__box {{ position: relative; display: grid; place-items: center; box-sizing: border-box; width: 22px; height: 22px; border: 1.5px solid var(--_edge); border-radius: 7px; background: var(--_well); color: var(--_paper); transition: background-color .2s, border-color .15s, scale .15s; }}
.{b}__box::before, .{b}__box::after {{ content: ""; position: absolute; inset: -2px; border: 1.5px solid var(--_ink); border-radius: 50%; opacity: 0; scale: 2.4; transition: scale .6s ease-out, opacity .6s ease-out; pointer-events: none; }}
.{b}__box::after {{ scale: 3.3; transition-delay: .08s; }}
{_tick(b, delay=".1s")}
.{b}__item:hover .{b}__box {{ border-color: var(--_ink); }}
.{b}__item:active .{b}__box {{ scale: .9; }}
.{b}__item:active .{b}__box::before, .{b}__item:active .{b}__box::after {{ scale: .9; opacity: .6; transition: none; }}
.{b}__input:checked + .{b}__box {{ border-color: var(--_ink); background: var(--_ink); }}
.{b}__input:focus-visible + .{b}__box {{ {RING} }}
.{b}__input:disabled + .{b}__box {{ opacity: .45; }}
.{b}__item:has(:disabled) .{b}__box::before, .{b}__item:has(:disabled) .{b}__box::after {{ display: none; }}
@media (forced-colors: active) {{ .{b}__box {{ border-color: CanvasText; }} .{b}__input:checked + .{b}__box {{ background: Highlight; color: HighlightText; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__box::before, .{b}__box::after {{ display: none; }} .{b}__box, .{b}__path {{ transition: none; }} }}'''
    return _done("ripple", "Ripple", ["ripple", "rings", "press"], html, css,
                 "Two rings spread from the box and fade each time it is clicked, on and off, while it fills with ink. Pressing "
                 "snaps the rings in with no transition and letting go plays them out, so nothing plays on page load.")


def _trace():
    b = "check-border-trace"
    frame = (f'<svg class="{b}__frame" viewBox="0 0 24 24" aria-hidden="true"><path class="{b}__edge" pathLength="1" '
             f'd="M12 1H18A5 5 0 0 1 23 6V18A5 5 0 0 1 18 23H6A5 5 0 0 1 1 18V6A5 5 0 0 1 6 1Z"/></svg>')
    html = _label(b, [("Require approval", True), ("Require two approvers", False)], f'<span class="{b}__box">{frame}{TICK.format(b=b)}</span>')
    css = f'''{_row(b)}
.{b}__box {{ position: relative; display: grid; place-items: center; box-sizing: border-box; width: 22px; height: 22px; border: 1px solid var(--_edge); border-radius: 6px; background: var(--_well); color: var(--_ink); transition: border-color .15s, scale .15s; }}
.{b}__frame {{ position: absolute; inset: -2px; width: calc(100% + 4px); height: calc(100% + 4px); overflow: visible; fill: none; stroke: var(--_ink); stroke-width: 2; stroke-linecap: round; filter: drop-shadow(0 0 2px color-mix(in srgb, var(--fg, #111318) 50%, transparent)); }}
.{b}__edge {{ stroke-dasharray: .06 .94; stroke-dashoffset: .03; transition: stroke-dasharray .45s cubic-bezier(.6, 0, .4, 1), stroke-dashoffset .45s cubic-bezier(.6, 0, .4, 1); }}
{_tick(b, delay=".38s")}
.{b}__item:hover .{b}__box {{ border-color: var(--_ink); }}
.{b}__item:active .{b}__box {{ scale: .9; }}
.{b}__input:checked + .{b}__box {{ border-color: transparent; }}
.{b}__input:checked + .{b}__box .{b}__edge {{ stroke-dasharray: 1 0; stroke-dashoffset: 0; transition-duration: .6s; }}
.{b}__input:focus-visible + .{b}__box {{ {RING} }}
.{b}__input:disabled + .{b}__box {{ opacity: .45; }}
@media (forced-colors: active) {{ .{b}__box {{ border-color: CanvasText; }} .{b}__frame {{ stroke: Highlight; filter: none; }} .{b}__tick {{ color: CanvasText; }} .{b}__input:checked + .{b}__box {{ forced-color-adjust: none; background: Highlight; }} .{b}__input:checked + .{b}__box .{b}__tick {{ color: HighlightText; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__box, .{b}__edge, .{b}__path {{ transition: none; }} }}'''
    return _done("border-trace", "Border trace", ["stroke", "glow", "outline"], html, css,
                 "A lit mark rests at the top of the box; ticking runs it all the way round the edge and the tick draws in ink. "
                 "Unticking pulls it back to the top. The box keeps its surface, so the tick is ink on the well, not paper on ink.")


def _strike():
    b = "check-strike-through"
    html = f'<div class="{b}">' + "".join(
        f'<label class="{b}__item"><input class="{b}__input" type="checkbox"{" checked" if on else ""}><span class="{b}__box">{TICK.format(b=b)}</span>'
        f'<span class="{b}__text">{t}</span></label>' for t, on in [("Send invoice", True), ("Chase the overdue payment", False)]) + "</div>"
    css = f'''{_row(b, pill=True)}
.{b}__box {{ position: relative; flex: none; display: grid; place-items: center; box-sizing: border-box; width: 20px; height: 20px; border: 1.5px solid var(--_edge); border-radius: 6px; background: var(--_well); color: var(--_paper); transition: background-color .18s, border-color .15s, scale .15s; }}
{_tick(b, 13, ".06s")}
.{b}__text {{ position: relative; transition: color .3s; }}
.{b}__text::after {{ content: ""; position: absolute; inset-inline: -2px; top: 50%; height: 1.5px; margin-top: -.75px; border-radius: 1px; background: currentColor; scale: 0 1; transform-origin: 0 50%; transition: scale .3s cubic-bezier(.6, 0, .3, 1); }}
.{b}:dir(rtl) .{b}__text::after {{ transform-origin: 100% 50%; }}
.{b}__item:hover .{b}__box {{ border-color: var(--_ink); }}
.{b}__item:active .{b}__box {{ scale: .9; }}
.{b}__input:checked + .{b}__box {{ border-color: var(--_ink); background: var(--_ink); }}
.{b}__input:checked ~ .{b}__text {{ color: var(--_edge); }}
.{b}__input:checked ~ .{b}__text::after {{ scale: 1 1; transition: scale .4s .12s cubic-bezier(.6, 0, .3, 1); }}
.{b}__input:focus-visible + .{b}__box {{ {RING} }}
.{b}__input:disabled + .{b}__box {{ opacity: .45; }}
@media (forced-colors: active) {{ .{b}__box {{ border-color: CanvasText; }} .{b}__input:checked + .{b}__box {{ background: Highlight; color: HighlightText; }} .{b}__input:checked ~ .{b}__text {{ color: GrayText; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__box, .{b}__path, .{b}__text, .{b}__text::after, .{b}__input:checked ~ .{b}__text::after {{ transition: none; }} }}'''
    return _done("strike-through", "Strike through", ["tasks", "strike", "todo"], html, css,
                 "Ticking fills the box, then a line draws through the task from its start and the text dims to the muted "
                 "colour (still 4.5:1). Unticking pulls the line back. The strike is decoration; the checkbox says it's done.")


# ------------------------------------------------------------------ 04 feedback

def _dash(b):
    return (f".{b}__box::after {{ content: \"\"; position: absolute; width: 10px; height: 2px; border-radius: 1px; background: var(--_paper); scale: 0 1; transition: scale .15s; }}\n"
            f".{b}__input:indeterminate + .{b}__box, .{b}__input[data-mixed] + .{b}__box {{ border-color: var(--_ink); background: var(--_ink); }}\n"
            f".{b}__input:indeterminate + .{b}__box::after, .{b}__input[data-mixed] + .{b}__box::after {{ scale: 1 1; transition: scale .25s .05s {SPRING}; }}")


def _cascade():
    b = "check-cascade"
    kids = [("Design files", 1), ("Assets", 2), ("Handoff notes", 3)]
    item = lambda cls, text, attrs="checked": (f'<label class="{b}__item{cls}"><input class="{b}__input" type="checkbox" {attrs}>'
                                               f'<span class="{b}__box">{TICK.format(b=b)}</span>{text}</label>')
    html = (f'<fieldset class="{b}"><legend class="{b}__sr">Files to export</legend>'
            + item(f" {b}__item--all", "Select all", 'data-ug="all" checked')
            + f'<div class="{b}__kids">' + "".join(item("", t) for t, _ in kids) + "</div></fieldset>")
    css = f'''.{b} {{ {_vars(b)} display: grid; gap: 8px; box-sizing: border-box; min-inline-size: 0; width: 220px; max-width: 100%; margin: 0; padding: 12px 14px; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #ffffff); color: var(--fg, #111318); font-size: 14px; line-height: 1.4; }}
.{b}__sr {{ position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }}
.{b}__kids {{ display: grid; gap: 8px; padding-inline-start: 4px; }}
.{b}__item {{ --_d: 0s; position: relative; display: flex; align-items: center; gap: 10px; min-block-size: 24px; cursor: pointer; user-select: none; -webkit-tap-highlight-color: transparent; }}
.{b}__item--all {{ padding-bottom: 8px; border-bottom: 1px solid var(--line, #e5e7eb); font-weight: 600; }}
.{b}__kids .{b}__item:nth-child(1) {{ --_d: .07s; }}
.{b}__kids .{b}__item:nth-child(2) {{ --_d: .14s; }}
.{b}__kids .{b}__item:nth-child(3) {{ --_d: .21s; }}
.{b}__item:has(:disabled) {{ color: var(--muted, #666e7b); cursor: not-allowed; }}
.{b}__input {{ position: absolute; opacity: 0; width: 1px; height: 1px; margin: 0; pointer-events: none; }}
.{b}__box {{ position: relative; flex: none; display: grid; place-items: center; box-sizing: border-box; width: 18px; height: 18px; border: 1.5px solid var(--_edge); border-radius: 5px; background: var(--_well); color: var(--_paper); transition: background-color .18s var(--_d), border-color .18s var(--_d), scale .4s {SPRING} var(--_d); }}
.{b}__tick {{ position: relative; width: 12px; height: 12px; }}
.{b}__path {{ stroke-dasharray: 1; stroke-dashoffset: 1; transition: stroke-dashoffset .1s var(--_d); }}
{_dash(b)}
.{b}__item:hover .{b}__box {{ border-color: var(--_ink); }}
.{b}__item:active .{b}__box {{ scale: .88; }}
.{b}__input:checked + .{b}__box {{ border-color: var(--_ink); background: var(--_ink); }}
.{b}__input:checked + .{b}__box .{b}__path {{ stroke-dashoffset: 0; transition: stroke-dashoffset .2s calc(var(--_d) + .06s) ease-out; }}
.{b}__input:focus-visible + .{b}__box {{ {RING} }}
.{b}__input:disabled + .{b}__box {{ opacity: .45; }}
@media (forced-colors: active) {{ .{b}__box {{ border-color: CanvasText; }} .{b}__input:checked + .{b}__box, .{b}__input:indeterminate + .{b}__box, .{b}__input[data-mixed] + .{b}__box {{ background: Highlight; color: HighlightText; }} .{b}__box::after {{ background: HighlightText; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__box, .{b}__box::after, .{b}__path, .{b}__input:checked + .{b}__box .{b}__path {{ transition: none; }} }}'''
    return _done("cascade", "Cascade", ["select-all", "group", "stagger"], html, css,
                 "Select all ticks or clears its group one row after another, 70ms apart, and shows a dash when only some are "
                 "ticked. checkbox.js does the selecting and the mixed state (data-ug=\"all\" inside a fieldset); the cascade is "
                 "a transition delay per row.", js=True)


def _partial():
    b = "check-partial-count"
    kids = [("Design", True), ("Copy", True), ("QA", False), ("Launch", False)]
    words = (f'<span class="{b}__words" aria-hidden="true"><span class="{b}__t {b}__t--all">Selected</span>'
             f'<span class="{b}__t {b}__t--part">Partial</span><span class="{b}__t {b}__t--none">None</span></span>')
    html = (f'<fieldset class="{b}"><legend class="{b}__sr">Launch checklist</legend>'
            f'<label class="{b}__chip"><input class="{b}__input" type="checkbox" data-ug="all" data-mixed>'
            f'<span class="{b}__box">{TICK.format(b=b)}</span>{words}<span class="{b}__sr">Select all</span></label>'
            f'<div class="{b}__kids">' + "".join(
                f'<label class="{b}__kid"><input class="{b}__input" type="checkbox"{" checked" if on else ""}>'
                f'<span class="{b}__mini">{TICK.format(b=b)}</span>{t}</label>' for t, on in kids)
            + f'</div><span class="{b}__count" aria-hidden="true"></span></fieldset>')
    css = f'''.{b} {{ {_vars(b)} position: relative; display: grid; justify-items: start; gap: 12px; min-inline-size: 0; margin: 0; padding: 0; border: 0; color: var(--fg, #111318); font-size: 14px; line-height: 1.3; counter-reset: {b}-n; }}
.{b}__sr {{ position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }}
.{b}__input {{ position: absolute; opacity: 0; width: 1px; height: 1px; margin: 0; pointer-events: none; }}
.{b}__chip {{ position: relative; display: inline-flex; align-items: center; gap: 10px; box-sizing: border-box; min-width: 150px; height: 52px; padding-block: 0; padding-inline: 12px 16px; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #ffffff); font-weight: 600; cursor: pointer; user-select: none; -webkit-tap-highlight-color: transparent; transition: border-color .15s; }}
.{b}__words {{ align-self: start; padding-top: 9px; }}
.{b}__t {{ display: none; }}
.{b}__input:checked ~ .{b}__words .{b}__t--all, .{b}__input:indeterminate ~ .{b}__words .{b}__t--part, .{b}__input[data-mixed] ~ .{b}__words .{b}__t--part, .{b}__input:not(:checked):not(:indeterminate):not([data-mixed]) ~ .{b}__words .{b}__t--none {{ display: inline; animation: {b}-in .25s ease-out; }}
.{b}__count {{ position: absolute; top: 29px; inset-inline-start: 45px; color: var(--muted, #666e7b); font-size: 12px; pointer-events: none; }}
.{b}__count::before {{ content: counter({b}-n) " of 4"; }}
.{b}__kids {{ display: flex; flex-wrap: wrap; gap: 6px; }}
.{b}__kid {{ position: relative; display: inline-flex; align-items: center; gap: 6px; padding-block: 4px; padding-inline: 6px 10px; border: 1px solid var(--line, #e5e7eb); border-radius: 999px; font-size: 13px; cursor: pointer; user-select: none; }}
.{b}__kid:has(:checked) {{ counter-increment: {b}-n; }}
.{b}__box, .{b}__mini {{ position: relative; flex: none; display: grid; place-items: center; box-sizing: border-box; width: 22px; height: 22px; border: 1.5px solid var(--_edge); border-radius: 7px; background: var(--_well); color: var(--_paper); transition: background-color .18s, border-color .15s, scale .15s; }}
.{b}__mini {{ width: 16px; height: 16px; border-radius: 50%; }}
.{b}__tick {{ position: relative; width: 14px; height: 14px; }}
.{b}__mini .{b}__tick {{ width: 10px; height: 10px; }}
.{b}__path {{ stroke-dasharray: 1; stroke-dashoffset: 1; transition: stroke-dashoffset .1s; }}
{_dash(b)}
.{b}__chip:hover, .{b}__kid:hover {{ border-color: var(--_edge); }}
.{b}__chip:active .{b}__box, .{b}__kid:active .{b}__mini {{ scale: .88; }}
.{b}__input:checked + .{b}__box, .{b}__input:checked + .{b}__mini {{ border-color: var(--_ink); background: var(--_ink); }}
.{b}__input:checked + .{b}__box .{b}__path, .{b}__input:checked + .{b}__mini .{b}__path {{ stroke-dashoffset: 0; transition: stroke-dashoffset .22s .1s ease-out; }}
.{b}__input:focus-visible + .{b}__box, .{b}__input:focus-visible + .{b}__mini {{ {RING} }}
.{b}__input:disabled + .{b}__box, .{b}__input:disabled + .{b}__mini {{ opacity: .45; }}
.{b}__chip:has(:disabled), .{b}__kid:has(:disabled) {{ color: var(--muted, #666e7b); cursor: not-allowed; }}
@keyframes {b}-in {{ from {{ opacity: 0; translate: 0 4px; }} }}
@media (forced-colors: active) {{ .{b}__box, .{b}__mini {{ border-color: CanvasText; }} .{b}__input:checked + .{b}__box, .{b}__input:checked + .{b}__mini, .{b}__input:indeterminate + .{b}__box, .{b}__input[data-mixed] + .{b}__box {{ background: Highlight; color: HighlightText; }} .{b}__box::after {{ background: HighlightText; }} .{b}__chip:has(:focus-visible), .{b}__kid:has(:focus-visible) {{ outline: 2px solid Highlight; outline-offset: 2px; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__t {{ animation: none !important; }} .{b}__box, .{b}__mini, .{b}__box::after, .{b}__path {{ transition: none; }} }}'''
    return _done("partial-count", "Partial count", ["select-all", "mixed", "count"], html, css,
                 "A summary chip over its group: Selected, Partial or None, and how many of four are ticked, counted in CSS. "
                 "The dash gives way to the tick when the last one is chosen. checkbox.js keeps the chip in sync; its "
                 "accessible name is Select all and the mixed state is announced.", js=True)


def _success():
    b = "check-success-morph"
    rays = (f'<svg class="{b}__rays" viewBox="0 0 40 40" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true">'
            f'<path d="M20 2v5M20 33v5M2 20h5M33 20h5M7.3 7.3l3.5 3.5M29.2 29.2l3.5 3.5M7.3 32.7l3.5-3.5M29.2 10.8l3.5-3.5"/></svg>')
    html = _label(b, [("Payment received", True), ("Receipt sent", False)], f'<span class="{b}__box">{rays}<span class="{b}__shape" aria-hidden="true"></span>{TICK.format(b=b)}</span>')
    css = f'''{_row(b, 12)}
.{b}__box {{ position: relative; display: grid; place-items: center; width: 24px; height: 24px; border-radius: 7px; color: var(--_paper); }}
.{b}__input:checked + .{b}__box {{ border-radius: 50%; }}
.{b}__rays {{ position: absolute; inset: -12px; width: 48px; height: 48px; color: var(--_ink); opacity: 0; scale: 1.3; transition: scale .5s ease-out, opacity .5s ease-out; pointer-events: none; }}
.{b}__shape {{ position: absolute; inset: 0; box-sizing: border-box; border: 1.5px solid var(--_edge); border-radius: 7px; background: var(--_well); transition: border-radius .4s {EASE}, background-color .2s, border-color .15s, scale .45s {SPRING}; }}
{_tick(b, 15, ".18s")}
.{b}__item:hover .{b}__shape {{ border-color: var(--_ink); }}
.{b}__item:active .{b}__shape {{ scale: .82; transition: scale .1s ease-out; }}
.{b}__item:active .{b}__rays {{ opacity: 1; scale: .7; transition: none; }}
.{b}__input:checked + .{b}__box .{b}__shape {{ border-radius: 50%; border-color: var(--_ink); background: var(--_ink); }}
.{b}__input:focus-visible + .{b}__box {{ {RING} }}
.{b}__input:disabled + .{b}__box {{ opacity: .45; }}
.{b}__item:has(:disabled) .{b}__rays {{ display: none; }}
@media (forced-colors: active) {{ .{b}__shape {{ border-color: CanvasText; }} .{b}__shape, .{b}__tick {{ forced-color-adjust: none; }} .{b}__input:checked + .{b}__box {{ color: HighlightText; }} .{b}__input:checked + .{b}__box .{b}__shape {{ background: Highlight; }} .{b}__tick {{ color: HighlightText; }} .{b}__rays {{ color: CanvasText; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__rays {{ display: none; }} .{b}__shape, .{b}__item:active .{b}__shape, .{b}__path {{ scale: 1; transition: none; }} }}'''
    return _done("success-morph", "Success morph", ["morph", "rays", "celebrate"], html, css,
                 "Ticking rounds the box into an inked circle as a ring of rays bursts out; unticking squares it again. Keep it "
                 "for one moment worth marking (paid, shipped, done), not for every box in a form.")


CREATIVE = {
    "checkbox": [_magnetic(), _liquid(), _key(), _elastic(), _flip(), _shift(),
                 _ripple(), _trace(), _strike(), _cascade(), _partial(), _success()],
}
