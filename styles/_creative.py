"""The Creative set: playful, hand-built motion for the moments that deserve it, kept inside each component's page.

Three motifs run across components so the set reads as one family:
  Water drop  a drop falls in and the control fills from where it lands, with a ripple.
  Jelly       the control squashes and springs back, like something soft.
  Burst       a ring of sparks flies out when the control turns on or is pressed.
Every one is plain HTML and CSS (no script), keeps a visible :focus-visible ring and a disabled state, and with
prefers-reduced-motion it changes state at once with no drop, wobble or sparks. Each component file adds
CREATIVE[slug] to its STYLES and "Creative" to its families; tools/complete.py shows them in their own section."""


def _hide(base):
    return f".{base}__input {{ position: absolute; opacity: 0; width: 1px; height: 1px; margin: 0; pointer-events: none; }}"


def _label(base, gap=10):
    """The label row of one choice: .{base}__item, inside the look's root .{base}."""
    return (f".{base}__item {{ position: relative; display: inline-flex; align-items: center; gap: {gap}px; color: var(--fg, #111318); "
            f"font-size: 14px; line-height: 1.4; cursor: pointer; user-select: none; -webkit-tap-highlight-color: transparent; }}\n"
            f".{base}__item:has(:disabled) {{ color: var(--muted, #666e7b); cursor: not-allowed; }}")


TICK = ('<svg class="{b}__tick" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" '
        'stroke-linejoin="round" aria-hidden="true"><path class="{b}__path" d="M5 12.5l4.5 4.5L19 7.5" pathLength="1"/></svg>')

EASE = "cubic-bezier(.2, .8, .2, 1)"
SPRING = "cubic-bezier(.34, 1.8, .64, 1)"


def _sparks(r, ry=None, c1="var(--accent, #2f62e8)", c2="#f59e0b"):
    """Eight sparks on an ellipse of radius r (and ry), alternating two colours; at r=0 they sit on the centre."""
    ry = r if ry is None else ry
    pts = [(0, -1), (.71, -.71), (1, 0), (.71, .71), (0, 1), (-.71, .71), (-1, 0), (-.71, -.71)]
    return ", ".join(f"{round(x * r)}px {round(y * ry)}px 0 {'0' if r else '-1px'} {c1 if i % 2 == 0 else c2}" for i, (x, y) in enumerate(pts))


# ------------------------------------------------------------------ checkboxes and radios

def _check_water():
    b = "check-water-drop"
    rows = [("Email me a weekly summary", True), ("Include archived projects", False)]
    html = f'<div class="{b}">' + "".join(
        f'<label class="{b}__item"><input class="{b}__input" type="checkbox"{" checked" if on else ""}><span class="{b}__box">'
        f'<span class="{b}__drop" aria-hidden="true"></span>{TICK.format(b=b)}</span>{t}</label>' for t, on in rows) + "</div>"
    css = f'''.{b} {{ display: flex; flex-direction: column; gap: 14px; }}
{_label(b)}
{_hide(b)}
.{b}__box {{ position: relative; flex: none; display: grid; place-items: center; box-sizing: border-box; width: 22px; height: 22px; border: 2px solid var(--muted, #666e7b); border-radius: 7px; background: var(--bg, #fff); color: var(--on-accent, #fff); transition: border-color .15s; }}
.{b}__box::before {{ content: ""; position: absolute; inset: -2px; border-radius: inherit; background: var(--accent, #2f62e8); clip-path: circle(0 at 50% 62%); transition: clip-path .18s ease-in; }}
.{b}__box::after {{ content: ""; position: absolute; inset: -2px; border: 2px solid var(--accent, #2f62e8); border-radius: inherit; opacity: 0; pointer-events: none; }}
.{b}__drop {{ position: absolute; left: 50%; top: 50%; width: 8px; height: 8px; margin: -4px 0 0 -4px; border-radius: 50% 0 50% 50%; background: var(--accent, #2f62e8); transform: rotate(-45deg); opacity: 0; pointer-events: none; }}
.{b}__tick {{ position: relative; width: 14px; height: 14px; }}
.{b}__path {{ stroke-dasharray: 1; stroke-dashoffset: 1; transition: stroke-dashoffset .1s; }}
.{b}__item:hover .{b}__box {{ border-color: var(--accent, #2f62e8); }}
.{b}__input:checked + .{b}__box {{ border-color: var(--accent, #2f62e8); }}
.{b}__input:checked + .{b}__box::before {{ clip-path: circle(75% at 50% 62%); transition: clip-path .34s .3s {EASE}; }}
.{b}__input:checked + .{b}__box::after {{ animation: {b}-ripple .5s .3s ease-out; }}
.{b}__input:checked + .{b}__box .{b}__drop {{ animation: {b}-fall .34s cubic-bezier(.5, 0, .9, .5); }}
.{b}__input:checked + .{b}__box .{b}__path {{ stroke-dashoffset: 0; transition: stroke-dashoffset .22s .48s ease-out; }}
.{b}__input:focus-visible + .{b}__box {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.{b}__input:disabled + .{b}__box {{ opacity: .45; }}
@keyframes {b}-fall {{ 0% {{ opacity: 0; translate: 0 -24px; }} 20% {{ opacity: 1; }} 88% {{ opacity: 1; translate: 0 0; scale: 1; }} 100% {{ opacity: 0; translate: 0 2px; scale: 1.7 .45; }} }}
@keyframes {b}-ripple {{ from {{ opacity: .6; scale: 1; }} to {{ opacity: 0; scale: 1.8; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__drop {{ display: none; }} .{b}__box, .{b}__box::before, .{b}__path, .{b}__input:checked + .{b}__box::before, .{b}__input:checked + .{b}__box .{b}__path {{ transition: none; }} .{b}__input:checked + .{b}__box::after {{ animation: none; }} }}'''
    return dict(id="water-drop", name="Water drop", family="Creative", tags=["motion", "playful", "fill", "ripple"], html=html, css=css,
                note="A drop falls into the box and the colour spreads from where it lands, then a ripple and the tick. 0.7s in all; unticking drains it at once. The drop is aria-hidden and the input stays a real checkbox.")


def _radio_water():
    b = "check-water-radio"
    rows = [("Standard delivery", True), ("Express, next day", False), ("Pick up in store", False)]
    html = f'<div class="{b}" role="radiogroup" aria-label="Delivery">' + "".join(
        f'<label class="{b}__item"><input class="{b}__input" type="radio" name="{b}"{" checked" if on else ""}><span class="{b}__ring">'
        f'<span class="{b}__drop" aria-hidden="true"></span></span>{t}</label>' for t, on in rows) + "</div>"
    css = f'''.{b} {{ display: flex; flex-direction: column; gap: 14px; }}
.{b}__item {{ position: relative; display: inline-flex; align-items: center; gap: 10px; color: var(--fg, #111318); font-size: 14px; line-height: 1.4; cursor: pointer; user-select: none; -webkit-tap-highlight-color: transparent; }}
.{b}__item:has(:disabled) {{ color: var(--muted, #666e7b); cursor: not-allowed; }}
{_hide(b)}
.{b}__ring {{ position: relative; flex: none; display: grid; place-items: center; box-sizing: border-box; width: 22px; height: 22px; border: 2px solid var(--muted, #666e7b); border-radius: 50%; background: var(--bg, #fff); transition: border-color .15s; }}
.{b}__ring::before {{ content: ""; width: 10px; height: 10px; border-radius: 50%; background: var(--accent, #2f62e8); scale: 0; transition: scale .15s ease-in; }}
.{b}__ring::after {{ content: ""; position: absolute; inset: -2px; border: 2px solid var(--accent, #2f62e8); border-radius: 50%; opacity: 0; pointer-events: none; }}
.{b}__drop {{ position: absolute; left: 50%; top: 50%; width: 8px; height: 8px; margin: -4px 0 0 -4px; border-radius: 50% 0 50% 50%; background: var(--accent, #2f62e8); transform: rotate(-45deg); opacity: 0; pointer-events: none; }}
.{b}__item:hover .{b}__ring {{ border-color: var(--accent, #2f62e8); }}
.{b}__input:checked + .{b}__ring {{ border-color: var(--accent, #2f62e8); }}
.{b}__input:checked + .{b}__ring::before {{ scale: 1; transition: scale .42s .3s {SPRING}; }}
.{b}__input:checked + .{b}__ring::after {{ animation: {b}-ripple .55s .3s ease-out; }}
.{b}__input:checked + .{b}__ring .{b}__drop {{ animation: {b}-fall .34s cubic-bezier(.5, 0, .9, .5); }}
.{b}__input:focus-visible + .{b}__ring {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.{b}__input:disabled + .{b}__ring {{ opacity: .45; }}
@keyframes {b}-fall {{ 0% {{ opacity: 0; translate: 0 -24px; }} 20% {{ opacity: 1; }} 88% {{ opacity: 1; translate: 0 0; scale: 1; }} 100% {{ opacity: 0; translate: 0 2px; scale: 1.7 .45; }} }}
@keyframes {b}-ripple {{ from {{ opacity: .6; scale: 1; }} to {{ opacity: 0; scale: 1.9; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__drop {{ display: none; }} .{b}__ring, .{b}__ring::before, .{b}__input:checked + .{b}__ring::before {{ transition: none; }} .{b}__input:checked + .{b}__ring::after {{ animation: none; }} }}
@media (forced-colors: active) {{ /* + forced.py */ .{b}__ring::before {{ forced-color-adjust: none; background: Highlight; }} .{b}__ring::after, .{b}__drop {{ display: none; }} }}'''
    return dict(id="water-radio", name="Water drop radio", family="Creative", tags=["motion", "playful", "radio", "ripple"], html=html, css=css,
                note="The chosen option catches a drop: the dot springs up from it and a ripple rings out. Arrow keys still move the choice, as with any native radio group.")


def _check_jelly():
    b = "check-jelly"
    rows = [("Pin to sidebar", True), ("Show in search", False)]
    html = f'<div class="{b}">' + "".join(
        f'<label class="{b}__item"><input class="{b}__input" type="checkbox"{" checked" if on else ""}><span class="{b}__box">{TICK.format(b=b)}</span>{t}</label>'
        for t, on in rows) + "</div>"
    css = f'''.{b} {{ display: flex; flex-direction: column; gap: 14px; }}
{_label(b)}
{_hide(b)}
.{b}__box {{ flex: none; display: grid; place-items: center; box-sizing: border-box; width: 22px; height: 22px; border: 2px solid var(--muted, #666e7b); border-radius: 7px; background: var(--bg, #fff); color: var(--on-accent, #fff); transition: background-color .15s, border-color .15s; }}
.{b}__tick {{ width: 14px; height: 14px; scale: 0; transition: scale .12s ease-in; }}
.{b}__item:hover .{b}__box {{ border-color: var(--accent, #2f62e8); }}
.{b}__input:checked + .{b}__box {{ border-color: var(--accent, #2f62e8); background: var(--accent, #2f62e8); animation: {b}-wobble .6s; }}
.{b}__input:checked + .{b}__box .{b}__tick {{ scale: 1; transition: scale .4s .12s {SPRING}; }}
.{b}__input:focus-visible + .{b}__box {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.{b}__input:disabled + .{b}__box {{ opacity: .45; }}
@keyframes {b}-wobble {{ 0% {{ scale: 1; }} 22% {{ scale: 1.28 .74; }} 38% {{ scale: .8 1.2; }} 54% {{ scale: 1.12 .9; }} 70% {{ scale: .95 1.05; }} 85% {{ scale: 1.03 .98; }} 100% {{ scale: 1; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__input:checked + .{b}__box {{ animation: none; }} .{b}__tick, .{b}__input:checked + .{b}__box .{b}__tick {{ transition: none; }} }}'''
    return dict(id="jelly", name="Jelly", family="Creative", tags=["motion", "playful", "spring", "squash"], html=html, css=css,
                note="Ticking squashes the box flat, then it wobbles back to square and the tick springs in. The wobble is scale only, so nothing around it moves.")


def _check_burst():
    b = "check-burst"
    rows = [("Add to favourites", True), ("Follow this thread", False)]
    html = f'<div class="{b}">' + "".join(
        f'<label class="{b}__item"><input class="{b}__input" type="checkbox"{" checked" if on else ""}><span class="{b}__box">{TICK.format(b=b)}</span>{t}</label>'
        for t, on in rows) + "</div>"
    css = f'''.{b} {{ display: flex; flex-direction: column; gap: 14px; }}
{_label(b)}
{_hide(b)}
.{b}__box {{ position: relative; flex: none; display: grid; place-items: center; box-sizing: border-box; width: 22px; height: 22px; border: 2px solid var(--muted, #666e7b); border-radius: 7px; background: var(--bg, #fff); color: var(--on-accent, #fff); transition: background-color .15s, border-color .15s; }}
.{b}__box::after {{ content: ""; position: absolute; left: 50%; top: 50%; width: 4px; height: 4px; margin: -2px 0 0 -2px; border-radius: 50%; opacity: 0; pointer-events: none; }}
.{b}__tick {{ width: 14px; height: 14px; }}
.{b}__path {{ stroke-dasharray: 1; stroke-dashoffset: 1; }}
.{b}__item:hover .{b}__box {{ border-color: var(--accent, #2f62e8); }}
.{b}__input:checked + .{b}__box {{ border-color: var(--accent, #2f62e8); background: var(--accent, #2f62e8); animation: {b}-pop .36s {EASE}; }}
.{b}__input:checked + .{b}__box::after {{ animation: {b}-spark .55s ease-out; }}
.{b}__input:checked + .{b}__box .{b}__path {{ stroke-dashoffset: 0; transition: stroke-dashoffset .2s .1s ease-out; }}
.{b}__input:focus-visible + .{b}__box {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.{b}__input:disabled + .{b}__box {{ opacity: .45; }}
@keyframes {b}-pop {{ 0% {{ scale: .78; }} 55% {{ scale: 1.14; }} 100% {{ scale: 1; }} }}
@keyframes {b}-spark {{ 0% {{ opacity: 1; box-shadow: {_sparks(0)}; }} 100% {{ opacity: 0; box-shadow: {_sparks(20)}; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__input:checked + .{b}__box, .{b}__input:checked + .{b}__box::after {{ animation: none; }} .{b}__input:checked + .{b}__box .{b}__path {{ transition: none; }} }}'''
    return dict(id="burst", name="Burst", family="Creative", tags=["motion", "playful", "sparks", "celebrate"], html=html, css=css,
                note="Eight sparks fly out of the box as it ticks, in the accent and amber. Keep it for small wins (a favourite, a follow); on every checkbox in a form it becomes noise.")


# ------------------------------------------------------------------ toggles

def _toggle_base(b, w=52):
    return f'''{_label(b)}
{_hide(b)}
.{b}__track {{ position: relative; flex: none; width: {w}px; height: 28px; border-radius: 14px; box-sizing: border-box; background: var(--bg, #fff); box-shadow: inset 0 0 0 2px var(--muted, #666e7b); transition: box-shadow .2s; }}
.{b}__thumb {{ position: absolute; top: 4px; left: 4px; width: 20px; height: 20px; border-radius: 50%; background: var(--muted, #666e7b); transition: translate .2s, background-color .2s; }}
.{b}__input:focus-visible + .{b}__track {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.{b}__input:disabled + .{b}__track {{ opacity: .45; }}'''


def _toggle_html(b, rows):
    return f'<div class="{b}">' + "".join(
        f'<label class="{b}__item"><input class="{b}__input" type="checkbox" role="switch"{" checked" if on else ""}><span class="{b}__track">'
        f'<span class="{b}__thumb"></span></span>{t}</label>' for t, on in rows) + "</div>"


def _toggle_water():
    b = "toggle-water-drop"
    html = _toggle_html(b, [("Auto-save drafts", True), ("Sync over mobile data", False)])
    css = f'''.{b} {{ display: flex; flex-direction: column; gap: 14px; }}
{_toggle_base(b)}
.{b}__track::before {{ content: ""; position: absolute; inset: 0; border-radius: inherit; background: var(--accent, #2f62e8); clip-path: inset(0 100% 0 0 round 14px); transition: clip-path .42s cubic-bezier(.6, 0, .2, 1); }}
.{b}__thumb {{ transition: translate .42s cubic-bezier(.6, 0, .2, 1), background-color .2s .1s; animation: {b}-back .42s; }}
.{b}__item:hover .{b}__track {{ box-shadow: inset 0 0 0 2px var(--accent, #2f62e8); }}
.{b}__input:checked + .{b}__track {{ box-shadow: inset 0 0 0 2px var(--accent, #2f62e8); }}
.{b}__input:checked + .{b}__track::before {{ clip-path: inset(0 0 0 0 round 14px); }}
.{b}__input:checked + .{b}__track .{b}__thumb {{ translate: 24px 0; background: #fff; animation: {b}-blob .42s; }}
@keyframes {b}-blob {{ 0% {{ scale: 1; }} 40% {{ scale: 1.5 .74; }} 72% {{ scale: .9 1.1; }} 100% {{ scale: 1; }} }}
@keyframes {b}-back {{ 0% {{ scale: 1; }} 40% {{ scale: 1.5 .74; }} 72% {{ scale: .9 1.1; }} 100% {{ scale: 1; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__thumb, .{b}__input:checked + .{b}__track .{b}__thumb {{ animation: none; transition: none; }} .{b}__track::before {{ transition: none; }} }}'''
    return dict(id="water-drop", name="Water drop", family="Creative", tags=["motion", "playful", "liquid", "fill"], html=html, css=css,
                note="The thumb stretches like a drop as it runs, and the colour pours in behind it. Off is a ring with a grey thumb (3:1 against the page), on is the accent with a white thumb.")


def _toggle_jelly():
    b = "toggle-jelly"
    html = _toggle_html(b, [("Do not disturb", True), ("Show previews", False)])
    css = f'''.{b} {{ display: flex; flex-direction: column; gap: 14px; }}
{_toggle_base(b)}
.{b}__thumb {{ transition: translate .55s {SPRING}, background-color .15s; }}
.{b}__item:hover .{b}__track {{ box-shadow: inset 0 0 0 2px var(--accent, #2f62e8); }}
.{b}__item:active .{b}__thumb {{ scale: 1.25 .8; transition: scale .1s, translate .55s {SPRING}; }}
.{b}__thumb {{ scale: 1; }}
.{b}__input:checked + .{b}__track {{ background: var(--accent, #2f62e8); box-shadow: inset 0 0 0 2px var(--accent, #2f62e8); animation: {b}-wobble .55s; }}
.{b}__input:checked + .{b}__track .{b}__thumb {{ translate: 24px 0; background: #fff; }}
@keyframes {b}-wobble {{ 0% {{ scale: 1; }} 30% {{ scale: 1.08 .9; }} 55% {{ scale: .97 1.04; }} 78% {{ scale: 1.02 .99; }} 100% {{ scale: 1; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__thumb, .{b}__item:active .{b}__thumb {{ transition: none; scale: 1; }} .{b}__input:checked + .{b}__track {{ animation: none; }} }}'''
    return dict(id="jelly", name="Jelly", family="Creative", tags=["motion", "playful", "spring", "squash"], html=html, css=css,
                note="Press and the thumb squashes; let go and it overshoots into place while the track wobbles. The spring is one cubic-bezier, so it costs nothing to run.")


def _toggle_burst():
    b = "toggle-burst"
    html = _toggle_html(b, [("Celebrate milestones", True), ("Weekly digest", False)])
    css = f'''.{b} {{ display: flex; flex-direction: column; gap: 14px; }}
{_toggle_base(b)}
.{b}__thumb {{ transition: translate .28s {EASE}, background-color .15s; }}
.{b}__thumb::after {{ content: ""; position: absolute; left: 50%; top: 50%; width: 4px; height: 4px; margin: -2px 0 0 -2px; border-radius: 50%; opacity: 0; pointer-events: none; }}
.{b}__item:hover .{b}__track {{ box-shadow: inset 0 0 0 2px var(--accent, #2f62e8); }}
.{b}__input:checked + .{b}__track {{ background: var(--accent, #2f62e8); box-shadow: inset 0 0 0 2px var(--accent, #2f62e8); }}
.{b}__input:checked + .{b}__track .{b}__thumb {{ translate: 24px 0; background: #fff; animation: {b}-pop .4s .2s {EASE} both; }}
.{b}__input:checked + .{b}__track .{b}__thumb::after {{ animation: {b}-spark .55s .22s ease-out; }}
@keyframes {b}-pop {{ 0% {{ scale: 1; }} 45% {{ scale: 1.25; }} 100% {{ scale: 1; }} }}
@keyframes {b}-spark {{ 0% {{ opacity: 1; box-shadow: {_sparks(0)}; }} 100% {{ opacity: 0; box-shadow: {_sparks(22)}; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__thumb {{ transition: none; }} .{b}__input:checked + .{b}__track .{b}__thumb, .{b}__input:checked + .{b}__track .{b}__thumb::after {{ animation: none; }} }}'''
    return dict(id="burst", name="Burst", family="Creative", tags=["motion", "playful", "sparks", "celebrate"], html=html, css=css,
                note="Sparks fly from the thumb the moment it lands on. Turning it off is quiet, so the celebration only marks the thing being switched on.")


# ------------------------------------------------------------------ buttons

def _btn_base(b):
    return (f".{b} {{ position: relative; display: inline-flex; align-items: center; justify-content: center; gap: 8px; box-sizing: border-box; "
            f"height: 40px; padding: 0 20px; border: 0; border-radius: 10px; background: var(--accent, #2f62e8); color: var(--on-accent, #fff); "
            f"font: inherit; font-size: 14px; font-weight: 600; cursor: pointer; -webkit-tap-highlight-color: transparent; }}\n"
            f".{b}:hover {{ background: color-mix(in srgb, var(--accent, #2f62e8) 88%, #000); }}\n"
            f".{b}:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}\n"
            f".{b}:disabled {{ opacity: .45; cursor: not-allowed; }}")


def _btn_water():
    b = "btn-water-drop"
    html = f'<button class="{b}" type="button">Refresh data</button>'
    css = f'''{_btn_base(b)}
.{b} {{ overflow: hidden; isolation: isolate; }}
.{b}::before, .{b}::after {{ content: ""; position: absolute; left: 50%; top: 50%; z-index: -1; width: 24px; height: 24px; margin: -12px 0 0 -12px; border: 2px solid color-mix(in srgb, var(--on-accent, #fff) 75%, transparent); border-radius: 50%; scale: 7; opacity: 0; transition: scale .7s {EASE}, opacity .8s ease-out; pointer-events: none; }}
.{b}::after {{ transition-delay: .1s; }}
.{b}:active:not(:disabled)::before, .{b}:active:not(:disabled)::after {{ scale: .2; opacity: 1; transition: none; }}
@media (prefers-reduced-motion: reduce) {{ .{b}::before, .{b}::after {{ display: none; }} }}'''
    return dict(id="water-drop", name="Water drop", family="Creative", tags=["motion", "playful", "ripple", "press"], html=html, css=css,
                note="Let go and two rings spread from the middle like a drop on still water. Pure CSS: :active snaps the rings to the centre with no transition, so releasing plays them outwards.")


def _btn_jelly():
    b = "btn-jelly"
    html = f'<button class="{b}" type="button">Add to cart</button>'
    css = f'''{_btn_base(b)}
.{b} {{ transition: scale .55s {SPRING}, background-color .15s; }}
.{b}:active:not(:disabled) {{ scale: .9 1.07; transition: scale .1s ease-out, background-color .15s; }}
@media (prefers-reduced-motion: reduce) {{ .{b}, .{b}:active:not(:disabled) {{ scale: 1; transition: background-color .15s; }} }}'''
    return dict(id="jelly", name="Jelly", family="Creative", tags=["motion", "playful", "spring", "press"], html=html, css=css,
                note="Pressing squashes it wide and short; letting go springs it back past square and settles. Scale only, so the layout around it never moves.")


def _btn_burst():
    b = "btn-burst"
    heart = (f'<svg class="{b}__icon" width="16" height="16" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">'
             '<path d="M12 21s-7.5-4.6-9.6-9.2C.9 8.4 3 4.5 6.8 4.5c2.1 0 3.6 1.2 5.2 3 1.6-1.8 3.1-3 5.2-3 3.8 0 5.9 3.9 4.4 7.3C19.5 16.4 12 21 12 21z"/></svg>')
    html = f'<button class="{b}" type="button">{heart}Send kudos</button>'
    css = f'''{_btn_base(b)}
.{b}::after {{ content: ""; position: absolute; left: 50%; top: 50%; width: 5px; height: 5px; margin: -2.5px 0 0 -2.5px; border-radius: 50%; box-shadow: {_sparks(82, 34)}; opacity: 0; transition: box-shadow .5s ease-out, opacity .5s ease-in; pointer-events: none; }}
.{b}__icon {{ transition: scale .45s {SPRING}; }}
.{b}:active:not(:disabled)::after {{ box-shadow: {_sparks(0)}; opacity: 1; transition: none; }}
.{b}:active:not(:disabled) .{b}__icon {{ scale: .6; transition: scale .1s; }}
@media (prefers-reduced-motion: reduce) {{ .{b}::after {{ display: none; }} .{b}__icon, .{b}:active:not(:disabled) .{b}__icon {{ scale: 1; transition: none; }} }}'''
    return dict(id="burst", name="Burst", family="Creative", tags=["motion", "playful", "sparks", "celebrate"], html=html, css=css,
                note="The heart shrinks while pressed, then springs back as sparks fly past the edges of the button. Made for reactions and kudos, not for Save.")


CREATIVE = {
    "checkbox": [_check_water(), _radio_water(), _check_jelly(), _check_burst()],
    "toggle": [_toggle_water(), _toggle_jelly(), _toggle_burst()],
    "button": [_btn_water(), _btn_jelly(), _btn_burst()],
}


# more of the set lives in styles/_creative_*.py, one file per group of components, each with its own CREATIVE dict
def _more():
    import importlib.util
    from pathlib import Path
    for p in sorted(Path(__file__).parent.glob("_creative_*.py")):
        spec = importlib.util.spec_from_file_location(p.stem, p)
        mod = importlib.util.module_from_spec(spec)
        try:
            spec.loader.exec_module(mod)
        except Exception as e:  # one broken group must not hide the rest; the build log says which
            import sys
            print(f"styles/{p.name}: failed to load: {e!r}", file=sys.stderr)
            continue
        for slug, items in getattr(mod, "CREATIVE", {}).items():
            CREATIVE.setdefault(slug, []).extend(items)


_more()
