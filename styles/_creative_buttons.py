"""Creative set, buttons: twelve monochrome button interactions (Motion lab).

Studied from a reference reel of twelve button micro-interactions and rebuilt from scratch on the gallery's tokens: a
pill on the page's second surface with a soft top light, ink text, and fills in the page's ink (--fg) with the page
colour (--bg) for text, so the set reads white on black in dark mode and black on white in light. Every one is a real
<button> with a :focus-visible ring, a disabled state, a forced-colors rule and a prefers-reduced-motion block that keeps
the end state. Pointer-following looks (Magnetic, Ripple, Cursor glow) use invisible hover zones inside the button, so they
are CSS only. Progress morph and Success transition show states the app sets (data-state="busy" with --_p, data-state="done");
on this site demos.js plays them when clicked. Slow springs sit on child parts, never on the hovered button itself."""

EASE = "cubic-bezier(.2, .8, .2, 1)"
SPRING = "cubic-bezier(.34, 1.8, .64, 1)"
RING = "outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px;"
INK = "var(--fg, #111318)"
PAPER = "var(--bg, #ffffff)"
WELL = "var(--bg-2, #f4f5f7)"


def _svg(d, size=16, cls="", fill="none", width=2):
    c = f' class="{cls}"' if cls else ""
    return (f'<svg{c} width="{size}" height="{size}" viewBox="0 0 24 24" fill="{fill}" stroke="currentColor" stroke-width="{width}" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{d}</svg>')


ARROW_UP = '<path d="M7 17 17 7M8 7h9v9"/>'
ARROW = '<path d="M5 12h14M13 6l6 6-6 6"/>'
HEART = '<path d="M12 20s-7-4.4-9-8.8C1.6 8 3.6 4.5 7 4.5c2 0 3.4 1.1 5 2.9 1.6-1.8 3-2.9 5-2.9 3.4 0 5.4 3.5 4 6.7C19 15.6 12 20 12 20z"/>'


def _pill(b, sel=None):
    """The pill surface: on the root, or on an inner part when the root must stay still."""
    s = sel or f".{b}"
    return (f"{s} {{ display: inline-flex; align-items: center; justify-content: center; gap: 8px; box-sizing: border-box; min-height: 44px; "
            f"padding-block: 0; padding-inline: 22px; border: 1px solid color-mix(in srgb, {INK} 16%, transparent); border-radius: 999px; "
            f"background: linear-gradient(color-mix(in srgb, {INK} 7%, {WELL}), {WELL}); color: {INK}; }}")


def _root(b, pill=True):
    base = (f".{b} {{ position: relative; display: inline-flex; align-items: center; justify-content: center; box-sizing: border-box; "
            f"margin: 0; padding: 0; border: 0; border-radius: 999px; background: none; color: {INK}; font-family: inherit; font-size: 14px; "
            f"font-weight: 600; line-height: 1.2; white-space: nowrap; cursor: pointer; -webkit-tap-highlight-color: transparent; "
            f"isolation: isolate; transition: border-color .15s; }}\n"
            f".{b}:focus-visible {{ {RING} }}\n"
            f".{b}:disabled {{ opacity: .45; cursor: not-allowed; }}")
    return (base + "\n" + _pill(b) + f"\n.{b}:hover:not(:disabled) {{ border-color: color-mix(in srgb, {INK} 45%, transparent); }}") if pill else base


def _zones(b, n, rows=1):
    return f'<span class="{b}__field" aria-hidden="true">' + "".join(f'<span class="{b}__z"></span>' for _ in range(n * rows)) + "</span>"


def _done(sid, name, tags, html, css, note):
    return dict(id=sid, name=name, family="Creative", tags=["motion", "monochrome", *tags], html=html, css=css, note=note)


# ------------------------------------------------------------------ 01 hover

def _magnetic():
    b = "btn-magnetic"
    html = (f'<button class="{b}" type="button"><span class="{b}__face">Explore{_svg(ARROW_UP, 16, b + "__icon")}</span>'
            f'{_zones(b, 3, 3)}</button>')
    pulls = "\n".join(f"  .{b}:has(.{b}__z:nth-child({i + 1}):hover) {{ --_mx: {i % 3 - 1}; --_my: {i // 3 - 1}; }}" for i in range(9))
    css = f'''{_root(b, pill=False)}
{_pill(b, f".{b}__face")}
.{b} {{ --_mx: 0; --_my: 0; --_flip: 1; }}
.{b}:dir(rtl) {{ --_flip: -1; }}
.{b}__face {{ position: relative; z-index: 0; translate: calc(var(--_mx) * var(--_flip) * 6px) calc(var(--_my) * 4px); transition: translate .2s ease-out, border-color .15s, box-shadow .2s; }}
.{b}__icon {{ translate: calc(var(--_mx) * var(--_flip) * 2px) calc(var(--_my) * 2px); transition: translate .2s ease-out; }}
.{b}__field {{ position: absolute; inset: -14px -18px; z-index: 1; display: grid; grid-template: repeat(3, 1fr) / repeat(3, 1fr); }}
@media (hover: hover) {{
{pulls}
}}
.{b}:hover:not(:disabled) .{b}__face {{ border-color: color-mix(in srgb, {INK} 45%, transparent); box-shadow: 0 1px 0 color-mix(in srgb, {INK} 35%, transparent); }}
.{b}:active:not(:disabled) .{b}__face {{ scale: .97; }}
.{b}:disabled .{b}__face, .{b}:disabled .{b}__icon {{ translate: none; }}
@media (forced-colors: active) {{ .{b}__face {{ border-color: ButtonText; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__face, .{b}__icon {{ translate: none; transition: none; }} }}'''
    return _done("magnetic", "Magnetic", ["pointer", "pull", "hover"], html, css,
                 "The pill leans toward the pointer from any side, the arrow a little further, and an edge lights under it. Nine "
                 "invisible hover zones around the label do the pulling, so it is CSS only; they sit inside the button, so they also "
                 "widen its target. Touch screens skip the pull.")


def _liquid():
    b = "btn-liquid-fill"
    html = f'<button class="{b}" type="button"><span class="{b}__wave" aria-hidden="true"></span>Get started</button>'
    css = f'''{_root(b)}
.{b} {{ overflow: hidden; transition: border-color .15s, color .2s; }}
.{b}__wave {{ position: absolute; inset-inline-start: -50%; top: 110%; z-index: -1; width: 200%; aspect-ratio: 1; border-radius: 42%; background: {INK}; animation: {b}-turn 3s linear infinite paused; transition: top .25s ease-out; pointer-events: none; }}
.{b}:hover:not(:disabled) {{ color: {PAPER}; border-color: {INK}; }}
.{b}:hover:not(:disabled) .{b}__wave {{ top: -60%; animation-play-state: running; }}
.{b}:active:not(:disabled) {{ scale: .97; }}
@keyframes {b}-turn {{ to {{ rotate: 360deg; }} }}
@media (forced-colors: active) {{ .{b} {{ border: 1px solid ButtonText; }} .{b}__wave {{ display: none; }} .{b}:hover:not(:disabled) {{ color: ButtonText; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__wave {{ border-radius: 0; animation: none; transition: none; }} }}'''
    return _done("liquid-fill", "Liquid fill", ["liquid", "wave", "hover"], html, css,
                 "Ink rises through the button with a turning wave on its surface and the label turns to the page colour; moving "
                 "away drains it. The wave is one rounded square that only spins while the pointer is over the button.")


def _press():
    b = "btn-press-3d"
    html = f'<button class="{b}" type="button"><span class="{b}__face">Continue</span></button>'
    css = f'''{_root(b, pill=False)}
.{b} {{ min-height: 48px; padding-block-start: 0; padding-block-end: 4px; }}
.{b}::before {{ content: ""; position: absolute; inset: 4px 0 0; z-index: -1; border-radius: 999px; background: color-mix(in srgb, {WELL} 40%, #000); }}
.{b}__face {{ display: inline-flex; align-items: center; min-height: 44px; box-sizing: border-box; padding-inline: 26px; border: 1px solid color-mix(in srgb, {INK} 30%, transparent); border-radius: 999px; background: linear-gradient(color-mix(in srgb, {INK} 30%, {WELL}), color-mix(in srgb, {INK} 14%, {WELL})); transition: translate .35s {SPRING}, border-color .15s; }}
.{b}:hover:not(:disabled) .{b}__face {{ border-color: color-mix(in srgb, {INK} 55%, transparent); }}
.{b}:active:not(:disabled) .{b}__face {{ translate: 0 4px; transition: translate .06s ease-out; }}
.{b}:disabled .{b}__face {{ translate: 0 4px; }}
@media (forced-colors: active) {{ .{b}__face {{ border-color: ButtonText; }} .{b}::before {{ background: ButtonText; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__face, .{b}:active:not(:disabled) .{b}__face {{ transition: none; }} }}'''
    return _done("press-3d", "3D press", ["press", "depth", "tactile"], html, css,
                 "A raised cap on its own base: pressing sinks it flat and letting go springs it back up past its rest. The base is "
                 "the ink mixed into the page colour, so the depth reads in light and dark.")


# ------------------------------------------------------------------ 02 motion

def _morph():
    b = "btn-morph-arrow"
    html = (f'<button class="{b}" type="button"><span class="{b}__pill">Subscribe</span>'
            f'<span class="{b}__dot">{_svg(ARROW, 16)}</span></button>')
    css = f'''{_root(b, pill=False)}
{_pill(b, f".{b}__pill")}
.{b}__pill {{ padding-inline: 22px 40px; transition: border-color .15s, padding .25s {EASE}; }}
.{b}__dot {{ display: grid; place-items: center; width: 32px; height: 32px; margin-inline-start: -38px; border-radius: 50%; background: color-mix(in srgb, {INK} 22%, {WELL}); color: {INK}; transition: translate .25s {EASE}, background-color .2s, color .2s; }}
.{b}:hover:not(:disabled) .{b}__pill {{ padding-inline-end: 24px; border-color: color-mix(in srgb, {INK} 45%, transparent); }}
.{b}:hover:not(:disabled) .{b}__dot {{ translate: calc(var(--_flip, 1) * 22px) 0; background: {INK}; color: {PAPER}; }}
.{b}:dir(rtl) {{ --_flip: -1; }}
.{b}:dir(rtl) .{b}__dot svg {{ scale: -1 1; }}
.{b}:active:not(:disabled) .{b}__dot {{ scale: .9; }}
@media (forced-colors: active) {{ .{b}__pill, .{b}__dot {{ border: 1px solid ButtonText; }} .{b}:hover:not(:disabled) .{b}__dot {{ background: Highlight; color: HighlightText; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__pill, .{b}__dot {{ transition: none; }} }}'''
    return _done("morph-arrow", "Morphing", ["morph", "arrow", "hover"], html, css,
                 "The arrow sits tucked inside the pill; on hover the pill draws in and the arrow slides out into its own inked "
                 "circle beside it. The button's width never changes, so nothing around it moves.")


def _elastic():
    b = "btn-elastic"
    html = f'<button class="{b}" type="button">Like{_svg(HEART, 16, b + "__icon")}</button>'
    css = f'''{_root(b)}
.{b}:hover:not(:disabled) {{ animation: {b}-wobble .6s {EASE}; }}
.{b}:hover:not(:disabled) .{b}__icon {{ animation: {b}-beat .6s ease-out; }}
.{b}:active:not(:disabled) {{ scale: 1.1 .9; }}
@keyframes {b}-wobble {{ 30% {{ scale: 1.12 .88; }} 50% {{ scale: .94 1.06; }} 70% {{ scale: 1.04 .97; }} 85% {{ scale: .99 1.01; }} }}
@keyframes {b}-beat {{ 25% {{ scale: 1.3; }} 45% {{ scale: .9; }} 65% {{ scale: 1.1; }} }}
@media (forced-colors: active) {{ .{b} {{ border: 1px solid ButtonText; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}:hover:not(:disabled), .{b}:hover:not(:disabled) .{b}__icon {{ animation: none; }} .{b}:active:not(:disabled) {{ scale: 1; }} }}'''
    return _done("elastic", "Elastic", ["spring", "stretch", "hover"], html, css,
                 "On hover the pill stretches wide, overshoots and settles like rubber while the heart beats; pressing squashes it. "
                 "Keyframes on scale only, so the layout around it never moves.")


def _chase():
    b = "btn-border-chase"
    html = f'<button class="{b}" type="button"><span class="{b}__ring" aria-hidden="true"></span>Learn more</button>'
    css = f'''{_root(b)}
.{b}__ring {{ position: absolute; inset: -1px; z-index: -1; box-sizing: border-box; padding: 1.5px; border-radius: inherit; overflow: hidden; -webkit-mask: linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0); -webkit-mask-composite: xor; mask: linear-gradient(#000 0 0) content-box exclude, linear-gradient(#000 0 0); pointer-events: none; }}
.{b}__ring::before {{ content: ""; position: absolute; inset-inline-start: 50%; top: 50%; width: 200%; aspect-ratio: 1; translate: -50% -50%; background: conic-gradient(from 333deg, transparent 0 78%, {INK} 95%, transparent); animation: {b}-spin 2.2s linear infinite paused; }}
.{b}:dir(rtl) .{b}__ring::before {{ translate: 50% -50%; }}
.{b}:hover:not(:disabled) .{b}__ring::before, .{b}:focus-visible .{b}__ring::before {{ animation-play-state: running; }}
.{b}:active:not(:disabled) {{ scale: .97; }}
@keyframes {b}-spin {{ to {{ rotate: 360deg; }} }}
@media (forced-colors: active) {{ .{b} {{ border: 1px solid ButtonText; }} .{b}__ring {{ display: none; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__ring::before {{ animation: none; }} .{b}:hover:not(:disabled) .{b}__ring::before {{ background: {INK}; }} }}'''
    return _done("border-chase", "Border chase", ["stroke", "loop", "hover"], html, css,
                 "A short lit arc rests on the edge; on hover or keyboard focus it runs round the pill until you move away. One "
                 "conic gradient, masked to a 1.5px ring and paused at rest, so nothing loops while nobody is looking.")


# ------------------------------------------------------------------ 03 reveal

def _roll():
    b = "btn-text-roll"
    html = (f'<button class="{b}" type="button"><span class="{b}__roll"><span class="{b}__a">Read more</span>'
            f'<span class="{b}__b" aria-hidden="true">Read more</span></span></button>')
    css = f'''{_root(b)}
.{b}__roll {{ display: grid; overflow: hidden; line-height: 1.4; }}
.{b}__a, .{b}__b {{ grid-area: 1 / 1; transition: translate .25s {EASE}, opacity .25s; }}
.{b}__b {{ translate: 0 100%; opacity: 0; }}
.{b}:hover:not(:disabled) .{b}__a {{ translate: 0 -100%; opacity: 0; }}
.{b}:hover:not(:disabled) .{b}__b {{ translate: 0 0; opacity: 1; }}
.{b}:active:not(:disabled) {{ scale: .97; }}
@media (forced-colors: active) {{ .{b} {{ border: 1px solid ButtonText; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__a, .{b}__b {{ transition: none; }} .{b}:hover:not(:disabled) .{b}__a {{ translate: none; opacity: 1; }} .{b}:hover:not(:disabled) .{b}__b {{ opacity: 0; }} }}'''
    return _done("text-roll", "Text roll", ["text", "roll", "hover"], html, css,
                 "The label rolls up out of the pill and the same words roll in from below. The second copy is aria-hidden, and the "
                 "words stay the same on purpose: a label that changes on hover no longer matches the button's name.")


def _ripple():
    b = "btn-ripple"
    html = f'<button class="{b}" type="button">Reply{_zones(b, 5)}</button>'
    spots = "\n".join(f".{b}:has(.{b}__z:nth-child({i + 1}):hover) {{ --_rx: {i * 20 + 10}%; }}" for i in range(5))
    css = f'''{_root(b)}
.{b} {{ --_rx: 50%; overflow: hidden; }}
.{b}__field {{ position: absolute; inset: 0; z-index: 1; display: grid; grid-template-columns: repeat(5, 1fr); }}
{spots}
.{b}::before, .{b}::after {{ content: ""; position: absolute; inset-inline-start: var(--_rx); top: 50%; z-index: -1; width: 24px; height: 24px; margin: -12px; border: 1.5px solid {INK}; border-radius: 50%; opacity: 0; scale: 9; transition: scale .7s {EASE}, opacity .7s ease-out; pointer-events: none; }}
.{b}::after {{ transition-delay: .09s; }}
.{b}:active:not(:disabled)::before, .{b}:active:not(:disabled)::after {{ scale: .3; opacity: .7; transition: none; }}
@media (forced-colors: active) {{ .{b} {{ border: 1px solid ButtonText; }} .{b}::before, .{b}::after {{ display: none; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}::before, .{b}::after {{ display: none; }} }}'''
    return _done("ripple", "Ripple", ["ripple", "rings", "press"], html, css,
                 "Two rings spread from where you press and fade inside the pill. Five invisible zones across the button tell the "
                 "CSS where the pointer is; pressing snaps the rings in with no transition and letting go plays them out.")


def _split():
    b = "btn-split-reveal"
    words = f'<span class="{b}__w">View</span><span class="{b}__w">details</span>'
    html = (f'<button class="{b}" type="button"><span class="{b}__row">{words}</span>'
            f'<span class="{b}__over" aria-hidden="true">{words}</span></button>')
    css = f'''{_root(b)}
.{b}__row, .{b}__over {{ display: flex; gap: 6px; }}
.{b}__over {{ position: absolute; inset: -1px; align-items: center; justify-content: center; border-radius: inherit; background: {INK}; color: {PAPER}; clip-path: inset(0 100% 0 0 round 999px); transition: clip-path .25s {EASE}; }}
.{b}:dir(rtl) .{b}__over {{ clip-path: inset(0 0 0 100% round 999px); }}
.{b}__w {{ transition: translate .25s {EASE}; }}
.{b}:hover:not(:disabled) .{b}__over {{ clip-path: inset(0 0 0 0 round 999px); }}
.{b}:hover:not(:disabled) .{b}__w:first-child {{ translate: calc(var(--_flip, 1) * -4px) 0; }}
.{b}:hover:not(:disabled) .{b}__w:last-child {{ translate: calc(var(--_flip, 1) * 4px) 0; }}
.{b}:dir(rtl) {{ --_flip: -1; }}
.{b}:active:not(:disabled) {{ scale: .97; }}
@media (forced-colors: active) {{ .{b} {{ border: 1px solid ButtonText; }} .{b}__over {{ display: none; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__over, .{b}__w {{ transition: none; }} .{b}:hover:not(:disabled) .{b}__w {{ translate: none; }} }}'''
    return _done("split-reveal", "Split reveal", ["wipe", "invert", "hover"], html, css,
                 "Ink wipes across from the start and the words invert exactly at its edge while they ease apart. The inked copy is "
                 "an aria-hidden layer clipped with clip-path, so the button is read once.")


# ------------------------------------------------------------------ 04 feedback

def _glow():
    b = "btn-cursor-glow"
    html = f'<button class="{b}" type="button">Try it free{_svg(ARROW_UP, 16)}{_zones(b, 7)}</button>'
    spots = "\n".join(f".{b}:has(.{b}__z:nth-child({i + 1}):hover) {{ --_gx: {round(i * 100 / 7 + 100 / 14)}%; }}" for i in range(7))
    css = f'''{_root(b)}
.{b} {{ --_gx: 50%; overflow: hidden; }}
.{b}__field {{ position: absolute; inset: 0; z-index: 1; display: grid; grid-template-columns: repeat(7, 1fr); }}
{spots}
.{b}::before {{ content: ""; position: absolute; inset-inline-start: var(--_gx); top: 50%; z-index: -1; width: 96px; aspect-ratio: 1; margin: -48px; border-radius: 50%; background: radial-gradient(closest-side, color-mix(in srgb, {INK} 28%, transparent), transparent); opacity: 0; transition: inset-inline-start .2s ease-out, opacity .2s; pointer-events: none; }}
.{b}:hover:not(:disabled)::before {{ opacity: 1; }}
.{b}:active:not(:disabled) {{ scale: .97; }}
@media (forced-colors: active) {{ .{b} {{ border: 1px solid ButtonText; }} .{b}::before {{ display: none; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}::before {{ transition: opacity .2s; }} }}'''
    return _done("cursor-glow", "Cursor glow", ["pointer", "glow", "hover"], html, css,
                 "A soft light follows the pointer along the pill. Seven invisible zones set where it sits, so it is CSS only; with "
                 "reduced motion it fades in where you are instead of gliding.")


def _progress():
    b = "btn-progress-morph"
    html = (f'<button class="{b}" type="button"><span class="{b}__label">{_svg(ARROW.replace("M5 12h14M13 6l6 6-6 6", "M12 4v12M6 11l6 6 6-6M5 20h14"), 16)}Download</span>'
            f'<span class="{b}__busy">Downloading <span class="{b}__pct"></span></span><span class="{b}__bar" aria-hidden="true"></span></button>')
    css = f'''{_root(b)}
.{b} {{ min-width: 172px; overflow: hidden; }}
.{b}__label {{ display: inline-flex; align-items: center; gap: 8px; transition: translate .25s {EASE}, opacity .2s, visibility 0s; }}
.{b}__busy, .{b}__bar {{ position: absolute; inset-inline: 18px; visibility: hidden; opacity: 0; transition: opacity .2s, translate .25s {EASE}, visibility 0s .25s; }}
.{b}__busy {{ top: 8px; display: flex; justify-content: space-between; font-size: 12px; translate: 0 8px; }}
.{b}__pct {{ counter-reset: {b} var(--_p, 0); }}
.{b}__pct::after {{ content: counter({b}) "%"; font-variant-numeric: tabular-nums; }}
.{b}__bar {{ bottom: 10px; height: 3px; border-radius: 2px; background: color-mix(in srgb, {INK} 18%, transparent); }}
.{b}__bar::before {{ content: ""; display: block; width: calc(var(--_p, 0) * 1%); height: 100%; border-radius: inherit; background: {INK}; transition: width .08s linear; }}
.{b}[data-state="busy"] {{ cursor: progress; }}
.{b}[data-state="busy"] .{b}__label {{ translate: 0 -10px; opacity: 0; visibility: hidden; transition: translate .25s {EASE}, opacity .2s, visibility 0s .25s; }}
.{b}[data-state="busy"] .{b}__busy, .{b}[data-state="busy"] .{b}__bar {{ translate: 0 0; opacity: 1; visibility: visible; transition: opacity .2s .1s, translate .25s .1s {EASE}, visibility 0s; }}
.{b}:active:not(:disabled) {{ scale: .97; }}
@media (forced-colors: active) {{ .{b} {{ border: 1px solid ButtonText; }} .{b}__bar {{ background: GrayText; }} .{b}__bar::before {{ background: ButtonText; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__label, .{b}__busy, .{b}__bar, .{b}__bar::before {{ translate: none; transition: none; }} }}'''
    return _done("progress-morph", "Progress morph", ["progress", "download", "state"], html, css,
                 "Pressed, the label slides away and the button becomes its own progress bar with a live percentage. Your code sets "
                 "data-state=\"busy\" and --_p (0 to 100) on the button, then removes them when it's done; the percentage is a CSS "
                 "counter. Hidden layers use visibility, so a screen reader hears only the one that shows.")


def _success():
    b = "btn-success-swap"
    check = (f'<span class="{b}__mark"><svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3.5" '
             f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path class="{b}__path" d="M5 12.5l4.5 4.5L19 7.5" pathLength="1"/></svg></span>')
    html = (f'<button class="{b}" type="button"><span class="{b}__label">Confirm</span>'
            f'<span class="{b}__done">{check}Confirmed</span></button>')
    css = f'''{_root(b)}
.{b} {{ min-width: 148px; overflow: hidden; }}
.{b}__label, .{b}__done {{ display: inline-flex; align-items: center; gap: 8px; transition: translate .3s {EASE}, opacity .2s, visibility 0s; }}
.{b}__done {{ position: absolute; inset: 0; justify-content: center; translate: 0 100%; opacity: 0; visibility: hidden; transition: translate .3s {EASE}, opacity .2s, visibility 0s .3s; }}
.{b}__mark {{ display: grid; place-items: center; width: 18px; height: 18px; border-radius: 50%; background: {INK}; color: {PAPER}; scale: 0; transition: scale .1s; }}
.{b}__path {{ stroke-dasharray: 1; stroke-dashoffset: 1; transition: stroke-dashoffset .1s; }}
.{b}[data-state="done"] .{b}__label {{ translate: 0 -100%; opacity: 0; visibility: hidden; transition: translate .3s {EASE}, opacity .2s, visibility 0s .3s; }}
.{b}[data-state="done"] .{b}__done {{ translate: 0 0; opacity: 1; visibility: visible; transition: translate .3s {EASE}, opacity .2s, visibility 0s; }}
.{b}[data-state="done"] .{b}__mark {{ scale: 1; transition: scale .45s .15s {SPRING}; }}
.{b}[data-state="done"] .{b}__path {{ stroke-dashoffset: 0; transition: stroke-dashoffset .25s .35s ease-out; }}
.{b}:active:not(:disabled) {{ scale: .97; }}
@media (forced-colors: active) {{ .{b} {{ border: 1px solid ButtonText; }} .{b}__mark {{ background: ButtonText; color: ButtonFace; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__label, .{b}__done, .{b}__mark, .{b}__path {{ translate: none; transition: none; }} }}'''
    return _done("success-swap", "Success transition", ["success", "confirm", "state"], html, css,
                 "When the action succeeds the label rises out, Confirmed rises in and a check pops and draws. Your code sets "
                 "data-state=\"done\" on the button, and removes it to go back; announce the result in a live region too.")


CREATIVE = {
    "button": [_magnetic(), _liquid(), _press(), _morph(), _elastic(), _chase(),
               _roll(), _ripple(), _split(), _glow(), _progress(), _success()],
}
