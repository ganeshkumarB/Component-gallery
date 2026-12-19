"""The Creative set, fields group: text inputs, selects, sliders, number inputs, tag inputs, uploads, phone and time.

Same family as styles/_creative.py (Water drop, Jelly, Burst), plus a few motifs that suit fields better:
  Status burst    a status select whose dot pops, and sparks only when the ticket is Done.
  Value bubble    a slider's value rides above the thumb and lifts while you drag.
  Limit bounce    a number field bumps against the side it can't go past.
  Head shake      a number field shakes once when its error appears.
  Slide from field  a new tag slides out of where you typed it.
  Example lift    a phone field keeps its example visible by lifting it to the border as you type.
  Glide           a time list whose highlight glides from the old slot to the new one.
  Clock sweep     a time field whose clock hand sweeps a lap once a full time is entered.
Motion plays on the state change only. Each style keeps a :focus-visible indicator and a disabled state, and with
prefers-reduced-motion it changes state at once. Sliders, number inputs and tag inputs use the component's own
data-ug behaviour (slider.js, number.js, tags.js); every other style is CSS only. Loaded by styles/_creative.py."""

EASE = "cubic-bezier(.2, .8, .2, 1)"
SPRING = "cubic-bezier(.34, 1.8, .64, 1)"
SOFT = "cubic-bezier(.34, 1.3, .64, 1)"
FALL = "cubic-bezier(.5, 0, .9, .5)"


def _sparks(r, ry=None, c1="var(--accent, #2f62e8)", c2="#f59e0b"):
    """Eight sparks on an ellipse of radius r (and ry), alternating two colours; at r=0 they sit on the centre."""
    ry = r if ry is None else ry
    pts = [(0, -1), (.71, -.71), (1, 0), (.71, .71), (0, 1), (-.71, .71), (-1, 0), (-.71, -.71)]
    return ", ".join(f"{round(x * r)}px {round(y * ry)}px 0 {'0' if r else '-1px'} {c1 if i % 2 == 0 else c2}" for i, (x, y) in enumerate(pts))


def _svg(cls, paths, s=16, extra=""):
    body = "".join(p if p.startswith("<") else f'<path d="{p}"/>' for p in paths)
    return (f'<svg class="{cls}" aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round"{extra}>{body}</svg>')


CHECK = ["m5 12.5 4.5 4.5L19 7.5"]
CARET = ["m6 9 6 6 6-6"]
X = ["M18 6 6 18M6 6l12 12"]
UPLOAD = ["M12 15V4", "m7 9 5-5 5 5", "M5 15v4h14v-4"]


def _root(b, w=320):
    return (f".{b} {{ display: grid; gap: 6px; box-sizing: border-box; width: min(100%, {w}px); color: var(--fg, #111318); "
            f"font-size: 14px; line-height: 1.4; }}")


def _hide(b):
    return f".{b}__input {{ position: absolute; opacity: 0; width: 1px; height: 1px; margin: 0; pointer-events: none; }}"


def _sr(sel):
    return f"{sel} {{ position: absolute; width: 1px; height: 1px; margin: 0; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }}"


def _drop(b, size=8):
    """A water drop, point up, hidden until its fall plays; the caller positions it."""
    return (f".{b}__drop {{ position: absolute; width: {size}px; height: {size}px; border-radius: 50% 0 50% 50%; "
            f"background: var(--accent, #2f62e8); transform: rotate(-45deg); opacity: 0; pointer-events: none; }}")


def _fall(b, h):
    return (f"@keyframes {b}-fall {{ 0% {{ opacity: 0; translate: 0 -{h}px; }} 25% {{ opacity: 1; }} "
            f"85% {{ opacity: 1; translate: 0 0; scale: 1; }} 100% {{ opacity: 0; translate: 0 2px; scale: 1.8 .45; }} }}")


def _ripple(b, to="1.9"):
    return f"@keyframes {b}-ripple {{ from {{ opacity: .7; scale: .4; }} to {{ opacity: 0; scale: {to}; }} }}"


def _spark_kf(b, r, ry=None, c1="var(--accent, #2f62e8)"):
    return (f"@keyframes {b}-spark {{ 0% {{ opacity: 1; box-shadow: {_sparks(0, c1=c1)}; }} "
            f"100% {{ opacity: 0; box-shadow: {_sparks(r, ry, c1=c1)}; }} }}")


def _spark_dot(sel):
    return (f"{sel}::after {{ content: \"\"; position: absolute; left: 50%; top: 50%; width: 4px; height: 4px; margin: -2px 0 0 -2px; "
            f"border-radius: 50%; opacity: 0; pointer-events: none; }}")


# ------------------------------------------------------------------ text inputs

def _input_water():
    b = "input-water-drop"
    html = (f'<label class="{b}"><span class="{b}__label">Project name</span><span class="{b}__box">'
            f'<input class="{b}__field" type="text" placeholder="Q3 vendor audit" autocomplete="off">'
            f'<span class="{b}__drop" aria-hidden="true"></span></span></label>')
    on = f".{b}__box:has(.{b}__field:focus-visible)"
    css = f'''{_root(b)}
.{b}__label {{ font-weight: 600; }}
.{b}__box {{ position: relative; display: block; border-radius: 8px 8px 0 0; background: var(--bg-2, #f4f5f7); box-shadow: inset 0 -1px 0 var(--muted, #666e7b); transition: background-color .2s; }}
.{b}__box::before {{ content: ""; position: absolute; inset: auto 0 0; height: 2px; background: var(--accent, #2f62e8); scale: 0 1; transition: scale .2s ease-in; }}
.{b}__box::after {{ content: ""; position: absolute; left: 50%; bottom: -4px; width: 24px; height: 8px; margin-left: -12px; box-sizing: border-box; border: 2px solid var(--accent, #2f62e8); border-radius: 50%; opacity: 0; pointer-events: none; }}
.{b}__field {{ box-sizing: border-box; width: 100%; height: 42px; padding: 0 12px; border: 0; background: transparent; color: inherit; font: inherit; outline: none; }}
.{b}__field::placeholder {{ color: var(--muted, #666e7b); opacity: 1; }}
{_drop(b, 7)}
.{b}__drop {{ left: 50%; bottom: 4px; margin-left: -3.5px; }}
.{b}__box:hover {{ box-shadow: inset 0 -1px 0 var(--fg, #111318); }}
{on} {{ background: color-mix(in srgb, var(--accent, #2f62e8) 6%, var(--bg, #fff)); }}
{on}::before {{ scale: 1 1; transition: scale .42s .26s {EASE}; }}
{on}::after {{ animation: {b}-ripple .5s .26s ease-out; }}
{on} .{b}__drop {{ animation: {b}-fall .3s {FALL}; }}
.{b}:has(.{b}__field:disabled) {{ color: var(--muted, #666e7b); }}
.{b}__box:has(.{b}__field:disabled) {{ box-shadow: inset 0 -1px 0 var(--line, #e5e7eb); }}
.{b}__field:disabled {{ cursor: not-allowed; }}
{_fall(b, 30)}
@keyframes {b}-ripple {{ from {{ opacity: .7; scale: .4; }} to {{ opacity: 0; scale: 2.6 1.4; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__drop {{ display: none; }} .{b}__box, .{b}__box::before, {on}::before {{ transition: none; }} {on}::after {{ animation: none; }} }}'''
    return dict(id="water-drop", name="Water drop", family="Creative", tags=["motion", "playful", "underline", "focus"], html=html, css=css,
                note="On focus a drop falls through the field and the accent underline spreads out from where it lands. The 2px underline and the tint are the focus indicator, so keep both if you restyle it.")


def _input_jelly():
    b = "input-jelly-label"
    html = (f'<label class="{b}"><input class="{b}__field" type="text" placeholder=" " autocomplete="name">'
            f'<span class="{b}__text">Billing contact</span></label>')
    up = f".{b}__field:focus + .{b}__text, .{b}__field:not(:placeholder-shown) + .{b}__text"
    css = f'''.{b} {{ position: relative; display: block; box-sizing: border-box; width: min(100%, 320px); padding-top: 8px; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}
.{b}__field {{ box-sizing: border-box; width: 100%; height: 44px; padding: 0 12px; border: 1.5px solid var(--muted, #666e7b); border-radius: 10px; background: var(--bg, #fff); color: inherit; font: inherit; transition: border-color .15s; }}
.{b}__field:hover {{ border-color: var(--fg, #111318); }}
.{b}__field:focus-visible {{ outline: none; border-color: var(--accent, #2f62e8); box-shadow: 0 0 0 1px var(--accent, #2f62e8); }}
.{b}__text {{ position: absolute; left: 8px; top: 20px; padding: 0 4px; background: var(--bg, #fff); color: var(--muted, #666e7b); transform-origin: 0 50%; pointer-events: none; transition: translate .45s {SOFT}, scale .45s {SOFT}, color .15s; }}
{up} {{ translate: 0 -22px; scale: .82; color: var(--fg, #111318); font-weight: 600; animation: {b}-squash .5s .12s; }}
.{b}__field:focus-visible + .{b}__text {{ color: var(--accent, #2f62e8); }}
.{b}__field:disabled {{ border-style: dashed; color: var(--muted, #666e7b); cursor: not-allowed; }}
.{b}__field:disabled + .{b}__text {{ color: var(--muted, #666e7b); }}
@keyframes {b}-squash {{ 0% {{ transform: none; }} 30% {{ transform: scale(1.16, .8); }} 55% {{ transform: scale(.94, 1.08); }} 80% {{ transform: scale(1.03, .98); }} 100% {{ transform: none; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__text {{ transition: none; }} {up} {{ animation: none; }} }}'''
    return dict(id="jelly-label", name="Jelly label", family="Creative", tags=["motion", "playful", "floating", "spring"], html=html, css=css,
                note="The label hops up to the border when you focus or fill the field and lands with a soft squash. It needs placeholder=\" \" for the :placeholder-shown check; the label stays the field's accessible name.")


def _input_burst():
    b = "input-burst-check"
    html = (f'<label class="{b}"><span class="{b}__label">Work email</span><span class="{b}__box">'
            f'<input class="{b}__field" type="email" required pattern=".+@.+\\..{{2,}}" placeholder="name@company.com" autocomplete="email">'
            f'<span class="{b}__ok" aria-hidden="true">{_svg(f"{b}__tick", CHECK, 14)}</span></span></label>')
    ok = f".{b}__field:user-valid + .{b}__ok"
    css = f'''{_root(b)}
.{b}__label {{ font-weight: 600; }}
.{b}__box {{ position: relative; display: block; }}
.{b}__field {{ box-sizing: border-box; width: 100%; height: 42px; padding: 0 42px 0 12px; border: 1.5px solid var(--muted, #666e7b); border-radius: 10px; background: var(--bg, #fff); color: inherit; font: inherit; transition: border-color .15s; }}
.{b}__field::placeholder {{ color: var(--muted, #666e7b); opacity: 1; }}
.{b}__field:hover {{ border-color: var(--fg, #111318); }}
.{b}__field:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.{b}__field:user-valid {{ border-color: var(--success, #067647); }}
.{b}__ok {{ position: absolute; right: 10px; top: 50%; display: grid; place-items: center; width: 22px; height: 22px; margin-top: -11px; border-radius: 50%; background: var(--success, #067647); color: var(--bg, #fff); scale: 0; transition: scale .15s ease-in; pointer-events: none; }}
{_spark_dot(f".{b}__ok")}
{ok} {{ scale: 1; transition: scale .45s {SPRING}; }}
{ok}::after {{ animation: {b}-spark .55s .08s ease-out; }}
.{b}__field:disabled {{ border-style: dashed; color: var(--muted, #666e7b); cursor: not-allowed; }}
{_spark_kf(b, 20, c1="var(--success, #067647)")}
@media (prefers-reduced-motion: reduce) {{ .{b}__ok, {ok} {{ transition: none; }} {ok}::after {{ animation: none; }} }}'''
    return dict(id="burst-check", name="Burst check", family="Creative", tags=["motion", "playful", "validation", "sparks"], html=html, css=css,
                note="When a complete address is entered and you leave the field, a tick springs in with a ring of sparks. It reads :user-valid, so it never fires while the first address is half typed; server checks still decide.")


# ------------------------------------------------------------------ selects

def _select_box(b):
    return f'''.{b}__label {{ font-weight: 600; }}
.{b}__box {{ position: relative; display: block; }}
.{b}__field option {{ color: var(--fg, #111318); background: var(--bg, #fff); }}
.{b}__caret {{ position: absolute; z-index: 1; right: 14px; top: 50%; margin-top: -8px; color: var(--muted, #666e7b); pointer-events: none; }}'''


def _select_water():
    b = "select-water-fill"
    opts = "".join(f"<option>{o}</option>" for o in ("EU (Frankfurt)", "US East (Virginia)", "Asia Pacific (Singapore)"))
    html = (f'<label class="{b}"><span class="{b}__label">Data residency</span><span class="{b}__box">'
            f'<select class="{b}__field" required><option value="" disabled selected>Choose a region</option>{opts}</select>'
            f'<span class="{b}__drop" aria-hidden="true"></span>{_svg(f"{b}__caret", CARET)}</span></label>')
    on = f".{b}__box:has(.{b}__field:valid)"
    css = f'''{_root(b)}
{_select_box(b)}
.{b}__box {{ border: 1.5px solid var(--muted, #666e7b); border-radius: 10px; background: var(--bg, #fff); transition: border-color .15s; }}
.{b}__box::before {{ content: ""; position: absolute; inset: 0; border-radius: 8px; background: color-mix(in srgb, var(--accent, #2f62e8) 10%, var(--bg, #fff)); clip-path: circle(0 at calc(100% - 22px) 50%); }}
.{b}__box::after {{ content: ""; position: absolute; right: 10px; top: 50%; width: 24px; height: 24px; margin-top: -12px; box-sizing: border-box; border: 2px solid var(--accent, #2f62e8); border-radius: 50%; opacity: 0; pointer-events: none; }}
.{b}__field {{ position: relative; z-index: 1; box-sizing: border-box; width: 100%; height: 40px; padding: 0 40px 0 12px; border: 0; background: transparent; color: var(--fg, #111318); font: inherit; appearance: none; cursor: pointer; outline: none; }}
.{b}__field:invalid {{ color: var(--muted, #666e7b); }}
{_drop(b)}
.{b}__drop {{ right: 18px; top: 50%; margin-top: -4px; }}
.{b}__box:hover {{ border-color: var(--fg, #111318); }}
.{b}__box:has(.{b}__field:focus-visible) {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
{on} {{ border-color: var(--accent, #2f62e8); }}
{on}::before {{ clip-path: circle(150% at calc(100% - 22px) 50%); transition: clip-path .5s .28s {EASE}; }}
{on}::after {{ animation: {b}-ripple .5s .28s ease-out; }}
{on} .{b}__drop {{ animation: {b}-fall .3s {FALL}; }}
{on} .{b}__caret {{ color: var(--accent, #2f62e8); }}
.{b}__box:has(.{b}__field:disabled) {{ border-style: dashed; opacity: .6; }}
.{b}__field:disabled {{ cursor: not-allowed; }}
{_fall(b, 26)}
{_ripple(b)}
@media (prefers-reduced-motion: reduce) {{ .{b}__drop {{ display: none; }} {on}::before {{ transition: none; }} {on}::after {{ animation: none; }} }}'''
    return dict(id="water-fill", name="Water fill", family="Creative", tags=["motion", "playful", "fill", "required"], html=html, css=css,
                note="A native select. When the first choice is made, a drop falls in at the caret and a soft tint fills the field from there, marking a required field as done. Later changes don't replay it.")


def _select_jelly():
    b = "select-jelly"
    opts = "".join(f'<option{" selected" if i == 0 else ""}>{o}</option>' for i, o in enumerate(
        ("(UTC+05:30) Kolkata", "(UTC+00:00) London", "(UTC−05:00) New York", "(UTC+09:00) Tokyo")))
    html = (f'<label class="{b}"><span class="{b}__label">Time zone</span><span class="{b}__box">'
            f'<select class="{b}__field">{opts}</select>{_svg(f"{b}__caret", CARET)}</span></label>')
    press = f".{b}__box:has(.{b}__field:active:not(:disabled))"
    css = f'''{_root(b)}
{_select_box(b)}
.{b}__box {{ transform-origin: 50% 100%; transition: scale .55s {SPRING}; }}
.{b}__field {{ box-sizing: border-box; width: 100%; height: 42px; padding: 0 40px 0 12px; border: 1.5px solid var(--muted, #666e7b); border-radius: 10px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; appearance: none; cursor: pointer; transition: border-color .15s; }}
.{b}__field:hover {{ border-color: var(--fg, #111318); }}
.{b}__field:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; border-color: var(--accent, #2f62e8); }}
.{b}__caret {{ transition: translate .55s {SPRING}; }}
{press} {{ scale: 1.03 .9; transition: scale .1s ease-out; }}
{press} .{b}__caret {{ translate: 0 3px; transition: translate .1s; }}
.{b}__field:disabled {{ border-style: dashed; color: var(--muted, #666e7b); cursor: not-allowed; }}
@media (prefers-reduced-motion: reduce) {{ .{b}__box, {press}, .{b}__caret, {press} .{b}__caret {{ scale: 1; translate: none; transition: none; }} }}'''
    return dict(id="jelly", name="Jelly", family="Creative", tags=["motion", "playful", "spring", "press"], html=html, css=css,
                note="A native select that squashes under the press and springs back past its shape, with the caret pushed down and bouncing up. Scale only, so the form around it never moves.")


def _select_status():
    b = "select-status-burst"
    rows = [("todo", "To do"), ("doing", "In progress"), ("done", "Done")]
    dots = "".join(f'<span class="{b}__dot {b}__dot--{v}" aria-hidden="true"></span>' for v, _ in rows)
    opts = "".join(f'<option value="{v}"{" selected" if v == "doing" else ""}>{t}</option>' for v, t in rows)
    html = (f'<label class="{b}"><span class="{b}__label">Ticket status</span><span class="{b}__box">{dots}'
            f'<select class="{b}__field">{opts}</select>{_svg(f"{b}__caret", CARET)}</span></label>')
    shown = ", ".join(f'.{b}:has(option[value="{v}"]:checked) .{b}__dot--{v}' for v, _ in rows)
    done = f'.{b}:has(option[value="done"]:checked) .{b}__dot--done'
    css = f'''{_root(b, 260)}
{_select_box(b)}
.{b}__field {{ box-sizing: border-box; width: 100%; height: 42px; padding: 0 40px 0 34px; border: 1.5px solid var(--muted, #666e7b); border-radius: 10px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; font-weight: 500; appearance: none; cursor: pointer; transition: border-color .15s; }}
.{b}__field:hover {{ border-color: var(--fg, #111318); }}
.{b}__field:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; border-color: var(--accent, #2f62e8); }}
.{b}__dot {{ position: absolute; z-index: 1; left: 14px; top: 50%; display: none; width: 10px; height: 10px; margin-top: -5px; box-sizing: border-box; border-radius: 50%; pointer-events: none; }}
.{b}__dot--todo {{ border: 2px solid var(--muted, #666e7b); }}
.{b}__dot--doing {{ border: 2px solid var(--warning, #b54708); background: linear-gradient(90deg, var(--warning, #b54708) 50%, transparent 0); }}
.{b}__dot--done {{ background: var(--success, #067647); }}
{_spark_dot(f".{b}__dot")}
{shown} {{ display: block; animation: {b}-pop .45s {SPRING}; }}
{done}::after {{ animation: {b}-spark .6s .1s ease-out; }}
.{b}__field:disabled {{ border-style: dashed; color: var(--muted, #666e7b); cursor: not-allowed; }}
@keyframes {b}-pop {{ from {{ scale: 0; }} to {{ scale: 1; }} }}
{_spark_kf(b, 16, c1="var(--success, #067647)")}
@media (prefers-reduced-motion: reduce) {{ {shown}, {done}::after {{ animation: none; }} }}'''
    return dict(id="status-burst", name="Status burst", family="Creative", tags=["motion", "playful", "status", "sparks"], html=html, css=css,
                note="A native status select whose dot changes and pops on every change, and throws sparks only when the ticket moves to Done. The dot is decoration: the status is always in the text.")


# ------------------------------------------------------------------ sliders (slider.js keeps --_b and the visible value in step)

def _thumb(b, state, body):
    return "\n".join(f".{b}__input{state}::{pe} {{ {body} }}" for pe in ("-webkit-slider-thumb", "-moz-range-thumb"))


def _slider_base(b, k=20, h=28):
    at = "calc(var(--_k) / 2 + (100% - var(--_k)) * var(--_b) / 100)"
    return at, f'''.{b} {{ --_k: {k}px; --_h: {h}px; --_b: 0; --_to: to right; --_fill: var(--accent, #2f62e8); --_rail: color-mix(in srgb, var(--muted, #666e7b) 30%, var(--bg, #fff)); display: grid; box-sizing: border-box; width: min(100%, 340px); color: var(--fg, #111318); font-size: 14px; line-height: 1.4; }}
.{b}:dir(rtl) {{ --_to: to left; }}
.{b}__label {{ display: grid; gap: 8px; }}
.{b}__head {{ display: flex; align-items: baseline; justify-content: space-between; gap: 12px; }}
.{b}__name {{ font-weight: 600; }}
.{b}__control {{ position: relative; display: block; height: var(--_h); }}
.{b}__control::before {{ content: ""; position: absolute; inset-inline: 0; top: 50%; height: 6px; margin-top: -3px; border-radius: 999px; background: linear-gradient(var(--_to), var(--_fill) {at}, var(--_rail) 0); box-shadow: inset 0 0 0 1px color-mix(in srgb, var(--muted, #666e7b) 75%, var(--bg, #fff)); }}
.{b}__input {{ -webkit-appearance: none; appearance: none; position: absolute; inset: 0; width: 100%; height: 100%; margin: 0; background: transparent; cursor: pointer; }}
.{b}__input::-webkit-slider-runnable-track {{ height: 100%; background: transparent; }}
.{b}__input::-moz-range-track {{ height: 100%; background: transparent; }}
.{b}__input::-webkit-slider-thumb {{ -webkit-appearance: none; appearance: none; margin-top: calc((var(--_h) - var(--_k)) / 2); }}
{_thumb(b, "", "box-sizing: border-box; width: var(--_k); height: var(--_k); border: 2px solid var(--_fill); border-radius: 50%; background: var(--bg, #fff); box-shadow: 0 1px 2px rgb(0 0 0 / .2)")}
.{b}__input:focus-visible {{ outline: none; }}
{_thumb(b, ":focus-visible", "box-shadow: 0 0 0 2px var(--bg, #fff), 0 0 0 4px var(--accent, #2f62e8)")}
.{b}__input:disabled {{ cursor: not-allowed; }}
.{b}:has(.{b}__input:disabled) {{ opacity: .5; }}
.{b}__scale {{ display: flex; justify-content: space-between; margin-top: 2px; color: var(--muted, #666e7b); font-size: 12px; font-variant-numeric: tabular-nums; }}'''


def _slider_html(b, name, fmt, lo, hi, step, v, pct, ends, sep="", bubble=False):
    shown = fmt.replace("{v}", f"{v:,}" if sep else str(v))
    value = f'<span class="{b}__value" aria-hidden="true">{shown}</span>'
    return (f'<div class="{b}" data-ug="slider" data-format="{fmt}" data-sep="{sep}" style="--_b: {pct}"><label class="{b}__label">'
            f'<span class="{b}__head"><span class="{b}__name">{name}</span>{"" if bubble else value}</span>'
            f'<span class="{b}__control">{value if bubble else ""}<input class="{b}__input" type="range" min="{lo}" max="{hi}" step="{step}" value="{v}" aria-valuetext="{shown}"></span></label>'
            f'<div class="{b}__scale" aria-hidden="true"><span>{ends[0]}</span><span>{ends[1]}</span></div></div>')


def _slider_water():
    b = "slider-water-drop"
    at, base = _slider_base(b)
    html = _slider_html(b, "Storage alert at", "{v}%", 0, 100, 5, 70, 70, ("0%", "100%"))
    press = f".{b}__control:has(.{b}__input:active)"
    css = f'''{base}
.{b}__value {{ font-weight: 600; font-variant-numeric: tabular-nums; }}
{_thumb(b, "", f"transition: border-radius .25s {EASE}, transform .3s {EASE}, background-color .2s")}
{_thumb(b, ":active", "border-radius: 50% 50% 50% 0; background: var(--_fill); transform: translateY(-13px) rotate(-45deg) scale(1.15); cursor: grabbing")}
.{b}__control::after {{ content: ""; position: absolute; inset-inline-start: {at}; top: 50%; width: 24px; height: 24px; margin-block-start: -12px; margin-inline-start: -12px; box-sizing: border-box; border: 2px solid var(--_fill); border-radius: 50%; scale: 2.2 .9; opacity: 0; transition: scale .6s {EASE}, opacity .6s ease-out; pointer-events: none; }}
{press}::after {{ scale: .3; opacity: .8; transition: none; }}
@media (prefers-reduced-motion: reduce) {{ .{b}__control::after {{ display: none; }} {_thumb(b, "", "transition: none")} {_thumb(b, ":active", "transform: none; border-radius: 50%")} }}
@media (forced-colors: active) {{ /* + forced.py */ .{b} {{ --_fill: Highlight; --_rail: Canvas; }} .{b}__control::before {{ forced-color-adjust: none; outline: 1px solid CanvasText; }} .{b}__control::after {{ display: none; }} }}'''
    return dict(id="water-drop", name="Water drop", family="Creative", tags=["motion", "playful", "ripple", "drag"], html=html, css=css,
                note="Grab the thumb and it lifts into a drop pointing at the value; let go and it falls back with a ripple on the track. Uses slider.js for the fill and the value.")


def _slider_jelly():
    b = "slider-jelly"
    at, base = _slider_base(b, 22)
    html = _slider_html(b, "Session timeout", "{v} min", 5, 120, 5, 30, 21, ("5 min", "2 hours"))
    press = f".{b}__control:has(.{b}__input:active)"
    css = f'''{base}
.{b}__value {{ font-weight: 600; font-variant-numeric: tabular-nums; }}
.{b}__control::before {{ transition: scale .5s {SPRING}; }}
{_thumb(b, "", f"background: var(--_fill); border-color: var(--bg, #fff); box-shadow: 0 0 0 1.5px var(--_fill), 0 1px 3px rgb(0 0 0 / .25); transition: transform .55s {SPRING}")}
{_thumb(b, ":hover", "transform: scale(1.1)")}
{_thumb(b, ":active", "transform: scale(1.35, .74); transition: transform .12s ease-out; cursor: grabbing")}
{_thumb(b, ":focus-visible", "box-shadow: 0 0 0 1.5px var(--_fill), 0 0 0 3.5px var(--bg, #fff), 0 0 0 5.5px var(--accent, #2f62e8)")}
{press}::before {{ scale: 1 1.6; transition: scale .12s ease-out; }}
@media (prefers-reduced-motion: reduce) {{ .{b}__control::before, {press}::before {{ scale: none; transition: none; }} {_thumb(b, "", "transition: none")} {_thumb(b, ":active", "transform: none")} }}
@media (forced-colors: active) {{ /* + forced.py */ .{b} {{ --_fill: Highlight; --_rail: Canvas; }} .{b}__control::before {{ forced-color-adjust: none; outline: 1px solid CanvasText; }} .{b}__control::after {{ display: none; }} }}'''
    return dict(id="jelly", name="Jelly", family="Creative", tags=["motion", "playful", "spring", "drag"], html=html, css=css,
                note="The thumb squashes flat under your finger and the bar swells; let go and both spring back past their shape. Uses slider.js for the fill and the value.")


def _slider_bubble():
    b = "slider-value-bubble"
    at, base = _slider_base(b)
    html = _slider_html(b, "Monthly budget", "${v}", 0, 10000, 250, 4000, 40, ("$0", "$10,000"), sep=",", bubble=True)
    lift = f".{b}__control:has(.{b}__input:active) .{b}__value, .{b}__control:has(.{b}__input:focus-visible) .{b}__value"
    css = f'''{base}
.{b} {{ --_dx: -50%; }}
.{b}:dir(rtl) {{ --_dx: 50%; }}
.{b}__control {{ margin-top: 34px; }}
.{b}__value {{ position: absolute; z-index: 1; bottom: calc(100% + 2px); inset-inline-start: {at}; padding: 3px 8px; border-radius: 6px; background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); font-size: 13px; font-weight: 600; font-variant-numeric: tabular-nums; white-space: nowrap; translate: var(--_dx) 0; transform-origin: 50% 100%; pointer-events: none; transition: translate .4s {SPRING}, scale .4s {SPRING}, background-color .15s, color .15s; }}
.{b}__value::after {{ content: ""; position: absolute; left: 50%; top: 100%; width: 8px; height: 8px; margin: -5px 0 0 -4px; background: inherit; rotate: 45deg; }}
{lift} {{ translate: var(--_dx) -6px; scale: 1.12; background: var(--fg, #111318); color: var(--bg, #fff); }}
{_thumb(b, ":active", "transform: scale(1.12); cursor: grabbing")}
@media (prefers-reduced-motion: reduce) {{ .{b}__value {{ transition: none; }} {lift} {{ translate: var(--_dx) 0; scale: none; }} }}'''
    return dict(id="value-bubble", name="Value bubble", family="Creative", tags=["motion", "playful", "value", "drag"], html=html, css=css,
                note="The value rides above the thumb as a quiet label and lifts into a dark bubble while you drag or use the keys. It stays visible at rest, so nobody has to drag to read it. Uses slider.js to keep it in step.")


# ------------------------------------------------------------------ number inputs (number.js steps, checks and disables the buttons)

MINUS, PLUS = ["M5 12h14"], ["M12 5v14M5 12h14"]


def _num_html(b, name, v, lo, hi, affix, hint, noun):
    field = (f'<input class="{b}__field" type="text" inputmode="numeric" role="spinbutton" aria-describedby="{b}-hint" value="{v}" aria-valuenow="{v}" '
             f'aria-valuemin="{lo}" aria-valuemax="{hi}" aria-valuetext="{v} {affix}" autocomplete="off" spellcheck="false" data-step="1">')
    return (f'<div class="{b}" data-ug="number"><label class="{b}__label"><span class="{b}__name">{name}</span>'
            f'<span class="{b}__box">{field}<span class="{b}__affix">{affix}</span></span></label>'
            f'<button class="{b}__step {b}__step--down" type="button" tabindex="-1" aria-label="Decrease {noun}">{_svg(f"{b}__si", MINUS)}</button>'
            f'<button class="{b}__step {b}__step--up" type="button" tabindex="-1" aria-label="Increase {noun}">{_svg(f"{b}__si", PLUS)}</button>'
            f'<p class="{b}__hint" id="{b}-hint">{hint}</p></div>')


def _num_base(b, cols="40px 1fr 40px", w=240):
    return f'''.{b} {{ display: grid; grid-template-columns: {cols}; grid-template-rows: auto 44px; row-gap: 6px; box-sizing: border-box; width: min(100%, {w}px); color: var(--fg, #111318); font-size: 14px; line-height: 1.4; }}
.{b}__label {{ grid-column: 1 / -1; grid-row: 1 / 3; display: grid; grid-template-columns: subgrid; grid-template-rows: subgrid; }}
.{b}__name {{ grid-column: 1 / -1; font-weight: 600; }}
.{b}__box {{ grid-column: 1 / -1; grid-row: 2; display: flex; align-items: center; justify-content: center; gap: 4px; box-sizing: border-box; border: 1.5px solid var(--muted, #666e7b); border-radius: 10px; background: var(--bg, #fff); cursor: text; }}
.{b}__box:has(.{b}__field:focus-visible) {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.{b}__field {{ box-sizing: content-box; width: 3ch; padding: 0; border: 0; background: transparent; color: inherit; font: inherit; font-weight: 600; font-variant-numeric: tabular-nums; text-align: end; outline: none; }}
.{b}__affix {{ color: var(--muted, #666e7b); }}
.{b}__step {{ grid-row: 2; z-index: 1; display: grid; place-items: center; align-self: center; justify-self: center; width: 34px; height: 34px; padding: 0; border: 0; border-radius: 8px; background: transparent; color: var(--fg, #111318); cursor: pointer; }}
.{b}__step--down {{ grid-column: 1; }}
.{b}__step--up {{ grid-column: 3; }}
.{b}__step:hover {{ background: var(--bg-2, #f4f5f7); }}
.{b}__step:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.{b}__step:disabled {{ background: transparent; color: var(--muted, #666e7b); opacity: .5; cursor: not-allowed; }}
.{b}__hint, .{b}__msg {{ grid-column: 1 / -1; margin: 0; color: var(--muted, #666e7b); font-size: 13px; }}
.{b}__msg[hidden] {{ display: none; }}
.{b}__msg svg {{ flex: none; width: 16px; height: 16px; margin-top: 1px; }}
.{b}:has(.{b}__field:disabled) {{ color: var(--muted, #666e7b); }}
.{b}__box:has(.{b}__field:disabled) {{ border-style: dashed; cursor: not-allowed; }}'''


def _num_bounce():
    b = "num-limit-bounce"
    html = _num_html(b, "Seats", 8, 1, 10, "seats", "Your plan includes up to 10 seats.", "seats")
    top, bottom = f".{b}:has(.{b}__step--up:disabled)", f".{b}:has(.{b}__step--down:disabled)"
    css = f'''{_num_base(b)}
{top} .{b}__box {{ transform-origin: 100% 50%; animation: {b}-bump .5s {EASE}; }}
{bottom} .{b}__box {{ transform-origin: 0 50%; animation: {b}-bump .5s {EASE} reverse; }}
{top} .{b}__hint {{ color: var(--fg, #111318); font-weight: 500; }}
@keyframes {b}-bump {{ 0% {{ translate: 0; scale: 1; }} 25% {{ translate: 4px 0; scale: .96 1.04; }} 55% {{ translate: -1px 0; scale: 1.01 .99; }} 100% {{ translate: 0; scale: 1; }} }}
@media (prefers-reduced-motion: reduce) {{ {top} .{b}__box, {bottom} .{b}__box {{ animation: none; }} }}'''
    return dict(id="limit-bounce", name="Limit bounce", family="Creative", tags=["motion", "playful", "limit", "jelly"], html=html, css=css,
                note="At the top or bottom of the range the field bumps softly against that side and the hint that explains the limit darkens. Uses number.js, which disables the button that would leave the range.")


def _num_shake():
    b = "num-head-shake"
    html = _num_html(b, "Discount", 10, 0, 50, "%", "Up to 50% without approval.", "discount")
    bad = f".{b}:has(.{b}__field[aria-invalid=\"true\"])"
    css = f'''{_num_base(b)}
{bad} .{b}__box {{ border-color: var(--danger, #b42318); animation: {b}-shake .4s ease-in-out; }}
{bad} .{b}__hint {{ display: none; }}
.{b}__msg {{ display: flex; align-items: flex-start; gap: 6px; color: var(--danger, #b42318); font-weight: 500; animation: {b}-in .25s ease-out; }}
@keyframes {b}-shake {{ 0%, 100% {{ translate: 0; }} 20% {{ translate: -5px 0; }} 40% {{ translate: 5px 0; }} 60% {{ translate: -3px 0; }} 80% {{ translate: 2px 0; }} }}
@keyframes {b}-in {{ from {{ opacity: 0; translate: 0 -4px; }} }}
@media (prefers-reduced-motion: reduce) {{ {bad} .{b}__box, .{b}__msg {{ animation: none; }} }}'''
    return dict(id="head-shake", name="Head shake", family="Creative", tags=["motion", "playful", "error", "validation"], html=html, css=css,
                note="When the value is out of range on leaving the field, the box shakes once like a head saying no and the message drops in under it. It shakes when the error first appears, not on every keystroke. Uses number.js for the check and the message.")


def _num_jelly():
    b = "num-jelly-stepper"
    html = _num_html(b, "Approvers needed", 2, 1, 5, "people", "Each request waits for this many sign-offs.", "approvers")
    up, down = f".{b}:has(.{b}__step--up:active:not(:disabled))", f".{b}:has(.{b}__step--down:active:not(:disabled))"
    css = f'''{_num_base(b, "44px 1fr 44px", 260)}
.{b} {{ column-gap: 8px; }}
.{b}__box {{ grid-column: 2; }}
.{b}__step {{ width: 44px; height: 44px; border: 1.5px solid var(--muted, #666e7b); border-radius: 50%; transition: scale .5s {SPRING}, border-color .15s; }}
.{b}__step:hover {{ border-color: var(--accent, #2f62e8); background: var(--bg, #fff); }}
.{b}__step:active:not(:disabled) {{ scale: 1.14 .84; transition: scale .1s ease-out; }}
.{b}__field {{ transition: translate .45s {SPRING}; }}
{up} .{b}__field {{ translate: 0 -4px; transition: translate .1s; }}
{down} .{b}__field {{ translate: 0 4px; transition: translate .1s; }}
@media (prefers-reduced-motion: reduce) {{ .{b}__step, .{b}__field {{ transition: border-color .15s; }} .{b}__step:active:not(:disabled), {up} .{b}__field, {down} .{b}__field {{ scale: none; translate: none; }} }}'''
    return dict(id="jelly-stepper", name="Jelly stepper", family="Creative", tags=["motion", "playful", "spring", "stepper"], html=html, css=css,
                note="The round − and + squash when pressed and the number nudges the way it's going, then both spring back. The arrow keys step without the nudge. Uses number.js.")


# ------------------------------------------------------------------ tag inputs (tags.js adds, removes, refuses duplicates and announces)

def _tags_html(b, label, tags, placeholder, hint, kind=None, max_=8, noun="labels"):
    data = (f'data-ug="tags" data-max="{max_}" data-remove="Remove {{name}}" data-added="Added {{name}}." data-added-n="Added {{n}} {noun}." '
            f'data-removed="Removed {{name}}." data-dup="{{name}} is already in the list." data-full="You can add up to {{max}} {noun}."')
    if kind:
        data += (f' data-kind="{kind}" data-invalid=" (not a valid email address)" '
                 f'data-bad="“{{name}}” isn’t a complete email address. Fix it or remove it."')
    items = "".join(f'<li class="{b}__tag {b}__tag--saved"><span class="{b}__text" dir="auto">{t}</span>'
                    f'<button class="{b}__x" type="button" aria-label="Remove {t}">{_svg(f"{b}__xi", X, 12)}</button></li>' for t in tags)
    return (f'<div class="{b}" {data}><span class="{b}__label" aria-hidden="true">{label}</span><div class="{b}__control">'
            f'<ul class="{b}__list" role="list" aria-label="{label}">{items}</ul>'
            f'<input class="{b}__field" type="text" aria-label="{label}" aria-describedby="{b}-msg" placeholder="{placeholder}" autocomplete="off" spellcheck="false"></div>'
            f'<p class="{b}__msg" id="{b}-msg">{hint}</p><p class="{b}__live" role="status"></p></div>')


def _tags_base(b):
    return f'''{_root(b, 380)}
.{b}__label {{ font-weight: 600; }}
.{b}__control {{ display: flex; flex-wrap: wrap; align-items: center; gap: 6px; box-sizing: border-box; min-height: 44px; padding: 6px; border: 1.5px solid var(--muted, #666e7b); border-radius: 10px; background: var(--bg, #fff); cursor: text; transition: border-color .15s; }}
.{b}__control:hover {{ border-color: var(--fg, #111318); }}
.{b}__control:has(.{b}__field:focus-visible) {{ border-color: var(--accent, #2f62e8); outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.{b}__list {{ display: flex; flex-wrap: wrap; gap: 6px; min-width: 0; max-width: 100%; margin: 0; padding: 0; list-style: none; }}
.{b}__list[hidden], .{b}__msg[hidden] {{ display: none; }}
.{b}__tag {{ position: relative; display: inline-flex; align-items: center; gap: 2px; box-sizing: border-box; max-width: 100%; height: 28px; padding-inline: 10px 2px; border: 1px solid var(--line, #e5e7eb); border-radius: 999px; background: var(--bg-2, #f4f5f7); font-size: 13px; }}
.{b}__text {{ min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }}
.{b}__x {{ flex: none; display: grid; place-items: center; width: 24px; height: 24px; padding: 0; border: 0; border-radius: 50%; background: transparent; color: var(--muted, #666e7b); cursor: pointer; }}
.{b}__x:hover {{ background: color-mix(in srgb, var(--fg, #111318) 10%, transparent); color: var(--fg, #111318); }}
.{b}__x:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 1px; }}
.{b}__tag--dup {{ outline: 2px solid var(--warning, #b54708); outline-offset: 1px; }}
.{b}__field {{ flex: 1 1 10ch; min-width: 10ch; height: 28px; margin: 0; padding: 0 6px; border: 0; background: transparent; color: inherit; font: inherit; outline: none; }}
.{b}__field::placeholder {{ color: var(--muted, #666e7b); opacity: 1; }}
.{b}__msg {{ display: flex; align-items: flex-start; gap: 6px; margin: 0; color: var(--muted, #666e7b); font-size: 13px; }}
.{b}__msg--notice {{ color: var(--fg, #111318); }}
.{b}__msg svg {{ flex: none; margin-top: 2px; color: var(--warning, #b54708); }}
{_sr(f".{b}__sr, .{b}__live")}
.{b}:has(.{b}__field:disabled) .{b}__control {{ border-style: dashed; color: var(--muted, #666e7b); cursor: not-allowed; }}'''


def _tags_drop():
    b = "tags-drop-in"
    html = _tags_html(b, "Labels", ["billing", "renewal"], "Add a label", "Press Enter or a comma after each label.")
    new = f".{b}__tag:not(.{b}__tag--saved)"
    css = f'''{_tags_base(b)}
{new} {{ transform-origin: 50% 100%; animation: {b}-land .5s {FALL}; }}
{new}::after {{ content: ""; position: absolute; inset: auto 10% -3px; height: 6px; box-sizing: border-box; border: 2px solid var(--accent, #2f62e8); border-radius: 50%; opacity: 0; pointer-events: none; animation: {b}-ripple .45s .3s ease-out; }}
@keyframes {b}-land {{ 0% {{ opacity: 0; translate: 0 -16px; }} 50% {{ opacity: 1; translate: 0 0; scale: 1; }} 65% {{ scale: 1.08 .86; }} 82% {{ scale: .97 1.04; }} 100% {{ scale: 1; }} }}
@keyframes {b}-ripple {{ from {{ opacity: .7; scale: .5 1; }} to {{ opacity: 0; scale: 1.25 1.6; }} }}
@media (prefers-reduced-motion: reduce) {{ {new}, {new}::after {{ animation: none; }} }}'''
    return dict(id="drop-in", name="Drop in", family="Creative", tags=["motion", "playful", "arrive", "ripple"], html=html, css=css,
                note="Each new label drops into the row and lands with a squash and a ripple. Tags already saved carry __tag--saved so they don't replay on page load. Uses tags.js.")


def _tags_jelly():
    b = "tags-jelly"
    html = _tags_html(b, "Keywords", ["invoice", "overdue", "Q3"], "Add a keyword", "Duplicates point you to the one you already have.", noun="keywords")
    new = f".{b}__tag:not(.{b}__tag--saved)"
    css = f'''{_tags_base(b)}
{new} {{ animation: {b}-in .55s {SPRING}; }}
.{b}__tag--dup {{ background: color-mix(in srgb, var(--warning, #b54708) 12%, var(--bg, #fff)); animation: {b}-wobble .6s; }}
@keyframes {b}-in {{ from {{ opacity: 0; scale: .4; }} 40% {{ opacity: 1; }} to {{ scale: 1; }} }}
@keyframes {b}-wobble {{ 0% {{ scale: 1; }} 20% {{ scale: 1.22 .8; }} 38% {{ scale: .86 1.14; }} 56% {{ scale: 1.08 .94; }} 74% {{ scale: .97 1.03; }} 100% {{ scale: 1; }} }}
@media (prefers-reduced-motion: reduce) {{ {new}, .{b}__tag--dup {{ animation: none; }} }}'''
    return dict(id="jelly", name="Jelly", family="Creative", tags=["motion", "playful", "spring", "duplicate"], html=html, css=css,
                note="New keywords spring in. Type one that's already there and that tag wobbles and turns amber, so you see the duplicate instead of only reading about it. Uses tags.js, which marks it __tag--dup.")


def _tags_slide():
    b = "tags-slide-from-field"
    html = _tags_html(b, "Recipients", ["priya.nair@northwind.com"], "Add an email", "Press Enter or paste a list.", kind="email", max_=10, noun="recipients")
    new = f".{b}__tag:not(.{b}__tag--saved)"
    css = f'''{_tags_base(b)}
.{b} {{ --_from: 24px; }}
.{b}:dir(rtl) {{ --_from: -24px; }}
{new} {{ animation: {b}-slide .35s {EASE}; }}
.{b}__tag--invalid {{ gap: 4px; padding-inline-start: 6px; border: 1px dashed var(--danger, #b42318); background: color-mix(in srgb, var(--danger, #b42318) 8%, var(--bg, #fff)); }}
.{b}__icon {{ flex: none; color: var(--danger, #b42318); }}
.{b}:has(.{b}__field[aria-invalid="true"]) .{b}__msg {{ color: var(--danger, #b42318); font-weight: 500; }}
.{b}:has(.{b}__field[aria-invalid="true"]) .{b}__msg svg {{ color: currentColor; }}
@keyframes {b}-slide {{ from {{ opacity: 0; translate: var(--_from) 0; scale: .9; }} }}
@media (prefers-reduced-motion: reduce) {{ {new} {{ animation: none; }} }}'''
    return dict(id="slide-from-field", name="Slide from field", family="Creative", tags=["motion", "playful", "arrive", "email"], html=html, css=css,
                note="A new recipient slides out of the spot where you typed it, so the text visibly becomes a tag. Bad addresses arrive dashed in red and the message names them. Uses tags.js with data-kind=\"email\".")


# ------------------------------------------------------------------ uploads (CSS only: a required file input turns :valid once a file is chosen)

def _upload_base(b, w=380):
    return f'''{_root(b, w)}
.{b}__label {{ font-weight: 600; }}
.{b}__zone {{ position: relative; display: block; border-radius: 12px; }}
.{b}__input {{ position: relative; box-sizing: border-box; width: 100%; border: 1.5px dashed var(--muted, #666e7b); border-radius: 12px; background: transparent; color: var(--muted, #666e7b); font: inherit; font-size: 13px; cursor: pointer; transition: border-color .15s; }}
.{b}__input::file-selector-button {{ margin-inline-end: 10px; padding: 7px 14px; border: 0; border-radius: 8px; background: var(--accent, #2f62e8); color: var(--on-accent, #fff); font: inherit; font-weight: 600; cursor: pointer; }}
.{b}__input:hover {{ border-color: var(--accent, #2f62e8); }}
.{b}__input:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.{b}__input:valid {{ border-style: solid; border-color: var(--accent, #2f62e8); color: var(--fg, #111318); }}
.{b}__input:disabled {{ opacity: .55; cursor: not-allowed; }}
.{b}__hint {{ color: var(--muted, #666e7b); font-size: 13px; font-weight: 400; }}'''


def _upload_water():
    b = "upload-water-drop"
    html = (f'<label class="{b}"><span class="{b}__label" id="{b}-label">Signed contract</span><span class="{b}__zone">'
            f'<input class="{b}__input" type="file" aria-labelledby="{b}-label" aria-describedby="{b}-hint" accept=".pdf,application/pdf" required><span class="{b}__drop" aria-hidden="true"></span>'
            f'{_svg(f"{b}__icon", UPLOAD, 20)}{_svg(f"{b}__done", CHECK, 20)}</span>'
            f'<span class="{b}__hint" id="{b}-hint">One PDF, up to 20 MB. It uploads when you save.</span></label>')
    on = f".{b}__zone:has(.{b}__input:valid)"
    css = f'''{_upload_base(b)}
.{b}__zone::before {{ content: ""; position: absolute; inset: 0; border-radius: inherit; background: color-mix(in srgb, var(--accent, #2f62e8) 9%, var(--bg, #fff)); clip-path: circle(0 at 28px 32px); pointer-events: none; }}
.{b}__zone::after {{ content: ""; position: absolute; left: 12px; top: 16px; width: 32px; height: 32px; box-sizing: border-box; border: 2px solid var(--accent, #2f62e8); border-radius: 50%; opacity: 0; pointer-events: none; }}
.{b}__input {{ padding: 60px 16px 18px; }}
.{b}__icon, .{b}__done {{ position: absolute; left: 18px; top: 22px; width: 20px; height: 20px; pointer-events: none; }}
.{b}__icon {{ color: var(--muted, #666e7b); transition: opacity .15s, scale .15s; }}
.{b}__done {{ color: var(--accent, #2f62e8); opacity: 0; scale: .4; }}
{_drop(b)}
.{b}__drop {{ left: 24px; top: 28px; }}
.{b}__input:valid ~ .{b}__icon {{ opacity: 0; scale: .4; }}
.{b}__input:valid ~ .{b}__done {{ opacity: 1; scale: 1; transition: opacity .2s .5s, scale .45s .5s {SPRING}; }}
.{b}__input:valid ~ .{b}__drop {{ animation: {b}-fall .32s {FALL}; }}
{on}::before {{ clip-path: circle(150% at 28px 32px); transition: clip-path .6s .3s {EASE}; }}
{on}::after {{ animation: {b}-ripple .55s .3s ease-out; }}
{_fall(b, 26)}
{_ripple(b, "2.2")}
@media (prefers-reduced-motion: reduce) {{ .{b}__drop {{ display: none; }} .{b}__icon, .{b}__input:valid ~ .{b}__done, {on}::before {{ transition: none; }} {on}::after {{ animation: none; }} }}'''
    return dict(id="water-drop", name="Water drop", family="Creative", tags=["motion", "playful", "fill", "drop-zone"], html=html, css=css,
                note="The native file input is the whole drop zone, so dropping works without script. When a file is chosen a drop falls in, the zone fills from there and the arrow becomes a tick; the browser shows the file name. Needs required for :valid.")


def _upload_jelly():
    b = "upload-jelly-tray"
    tray = _svg(f"{b}__tray", [f'<path class="{b}__doc" d="M8 3h5.5L16 5.5V12H8z"/>',
                               f'<path class="{b}__base" d="M3 12h5l1.5 2.5h5L16 12h5v7a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1z"/>'], 30)
    html = (f'<label class="{b}"><span class="{b}__label" id="{b}-label">Expense receipts</span><span class="{b}__zone">'
            f'<input class="{b}__input" type="file" aria-labelledby="{b}-label" aria-describedby="{b}-hint" accept="image/*,.pdf" multiple required>{tray}</span>'
            f'<span class="{b}__hint" id="{b}-hint">Photos or PDFs. Drop them on the tray or choose them.</span></label>')
    on = f".{b}__zone:has(.{b}__input:valid)"
    css = f'''{_upload_base(b)}
.{b}__zone {{ transform-origin: 50% 100%; }}
.{b}__input {{ min-height: 64px; padding: 14px 14px 14px 64px; border-style: solid; background: var(--bg-2, #f4f5f7); }}
.{b}__input::file-selector-button {{ border: 1.5px solid var(--muted, #666e7b); background: var(--bg, #fff); color: var(--fg, #111318); }}
.{b}__tray {{ position: absolute; left: 18px; top: 50%; width: 30px; height: 30px; margin-top: -15px; color: var(--muted, #666e7b); overflow: visible; pointer-events: none; transition: color .2s; }}
.{b}__base {{ fill: var(--bg-2, #f4f5f7); }}
.{b}__doc {{ transition: translate .25s {EASE}; }}
.{b}__zone:hover .{b}__doc {{ translate: 0 -3px; }}
{on} .{b}__tray {{ color: var(--accent, #2f62e8); }}
{on} .{b}__doc {{ translate: 0 5px; transition: translate .3s {FALL}; }}
{on} {{ animation: {b}-jelly .6s .25s; }}
@keyframes {b}-jelly {{ 0% {{ scale: 1; }} 25% {{ scale: 1.03 .92; }} 45% {{ scale: .98 1.04; }} 65% {{ scale: 1.01 .99; }} 100% {{ scale: 1; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__doc, {on} .{b}__doc {{ transition: none; }} {on} {{ animation: none; }} }}'''
    return dict(id="jelly-tray", name="Jelly tray", family="Creative", tags=["motion", "playful", "jelly", "drop-zone"], html=html, css=css,
                note="Hover and the sheet lifts out of the tray; choose files and it drops in while the whole field wobbles like it swallowed them. CSS only; the native input shows how many files were picked.")


def _upload_burst():
    b = "upload-burst"
    html = (f'<label class="{b}"><span class="{b}__label" id="{b}-label">Company logo</span><span class="{b}__zone">'
            f'<input class="{b}__input" type="file" aria-labelledby="{b}-label" aria-describedby="{b}-hint" accept="image/png,image/svg+xml" required>'
            f'<span class="{b}__badge" aria-hidden="true">{_svg(f"{b}__tick", CHECK, 14)}</span></span>'
            f'<span class="{b}__hint" id="{b}-hint">PNG or SVG, square, at least 256 px.</span><span class="{b}__hint {b}__hint--ready">Ready. It uploads when you save.</span></label>')
    ok = f".{b}__input:valid + .{b}__badge"
    css = f'''{_upload_base(b, 360)}
.{b}__input {{ padding: 5px 44px 5px 5px; border-style: solid; border-radius: 999px; }}
.{b}__input::file-selector-button {{ border-radius: 999px; }}
.{b}__badge {{ position: absolute; right: 8px; top: 50%; display: grid; place-items: center; width: 26px; height: 26px; margin-top: -13px; border-radius: 50%; background: var(--accent, #2f62e8); color: var(--on-accent, #fff); scale: 0; transition: scale .15s ease-in; pointer-events: none; }}
{_spark_dot(f".{b}__badge")}
{ok} {{ scale: 1; transition: scale .45s {SPRING}; }}
{ok}::after {{ animation: {b}-spark .55s .1s ease-out; }}
.{b}__hint--ready, .{b}:has(.{b}__input:valid) .{b}__hint {{ display: none; }}
.{b}:has(.{b}__input:valid) .{b}__hint--ready {{ display: block; color: var(--fg, #111318); }}
{_spark_kf(b, 22)}
@media (prefers-reduced-motion: reduce) {{ .{b}__badge, {ok} {{ transition: none; }} {ok}::after {{ animation: none; }} }}'''
    return dict(id="burst", name="Burst", family="Creative", tags=["motion", "playful", "sparks", "single"], html=html, css=css,
                note="A one-line file picker: choosing a file pops a tick with a ring of sparks and the hint says it uploads on save, so the tick never claims more than it knows. CSS only.")


# ------------------------------------------------------------------ phone (CSS only: a native country select beside a tel field)

def _phone_html(b, field, after="", hint="We text sign-in codes to this number."):
    cc = "".join(f'<option value="+{v}"{" selected" if v == 44 else ""}>{"".join(chr(0x1F1E6 + ord(ch) - 65) for ch in iso)} +{v}</option>' for iso, v in (("GB", 44), ("US", 1), ("IN", 91), ("SG", 65)))
    return (f'<div class="{b}"><select class="{b}__cc" aria-label="Country code" autocomplete="tel-country-code">{cc}</select>'
            f'{_svg(f"{b}__caret", CARET, 14)}<label class="{b}__label"><span class="{b}__name">Mobile number</span>'
            f'<span class="{b}__box">{field}{after}</span></label><p class="{b}__hint" id="{b}-hint">{hint}</p></div>')


def _phone_base(b, cc=92):
    return f'''.{b} {{ display: grid; grid-template-columns: {cc}px 1fr; grid-template-rows: auto 44px; row-gap: 6px; box-sizing: border-box; width: min(100%, 340px); color: var(--fg, #111318); font-size: 14px; line-height: 1.4; }}
.{b}__cc {{ grid-column: 1; grid-row: 2; z-index: 1; box-sizing: border-box; height: 44px; margin: 0; padding: 0 26px 0 14px; border: 0; border-radius: 10px 0 0 10px; background: transparent; color: inherit; font: inherit; font-variant-numeric: tabular-nums; appearance: none; cursor: pointer; }}
.{b}__cc option {{ color: var(--fg, #111318); background: var(--bg, #fff); }}
.{b}__cc:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: -6px; border-radius: 12px; }}
.{b}__caret {{ grid-column: 1; grid-row: 2; z-index: 1; align-self: center; justify-self: end; margin-right: 10px; color: var(--muted, #666e7b); pointer-events: none; }}
.{b}__label {{ grid-column: 1 / -1; grid-row: 1 / 3; display: grid; grid-template-columns: subgrid; grid-template-rows: subgrid; }}
.{b}__name {{ grid-column: 1 / -1; font-weight: 600; }}
.{b}__box {{ grid-column: 1 / -1; position: relative; display: block; border: 1.5px solid var(--muted, #666e7b); border-radius: 10px; background: var(--bg, #fff); transition: border-color .15s; }}
.{b}:has(.{b}__cc:hover) .{b}__box, .{b}__box:hover {{ border-color: var(--fg, #111318); }}
.{b}__field {{ box-sizing: border-box; width: 100%; height: 100%; padding: 0 12px 0 {cc + 12}px; border: 0; border-radius: inherit; background: linear-gradient(var(--line, #e5e7eb), var(--line, #e5e7eb)) {cc - 2}px 50% / 1px 22px no-repeat; color: inherit; font: inherit; font-variant-numeric: tabular-nums; outline: none; }}
.{b}__field::placeholder {{ color: var(--muted, #666e7b); opacity: 1; }}
.{b}__hint {{ grid-column: 1 / -1; margin: 0; color: var(--muted, #666e7b); font-size: 13px; }}
.{b}:has(.{b}__field:disabled) {{ color: var(--muted, #666e7b); }}
.{b}:has(.{b}__field:disabled) .{b}__box {{ border-style: dashed; }}
.{b}__field:disabled, .{b}__cc:disabled {{ cursor: not-allowed; }}'''


def _phone_seam():
    b = "phone-water-seam"
    html = _phone_html(b, f'<input class="{b}__field" type="tel" aria-describedby="{b}-hint" autocomplete="tel-national" placeholder="20 7946 0958">'
                          f'<span class="{b}__drop" aria-hidden="true"></span>')
    on = f".{b}:focus-within .{b}__box"
    css = f'''{_phone_base(b)}
.{b}__box::before {{ content: ""; position: absolute; inset: -1.5px; border: 2px solid var(--accent, #2f62e8); border-radius: 10px; clip-path: inset(0 calc(100% - 90px) 0 90px); transition: clip-path .2s ease-in; pointer-events: none; }}
.{b}__box::after {{ content: ""; position: absolute; left: 80px; top: -5px; width: 20px; height: 8px; box-sizing: border-box; border: 2px solid var(--accent, #2f62e8); border-radius: 50%; opacity: 0; pointer-events: none; }}
{_drop(b, 7)}
.{b}__drop {{ left: 86.5px; top: -3px; }}
{on}::before {{ clip-path: inset(0); transition: clip-path .45s .24s {EASE}; }}
{on}::after {{ animation: {b}-ripple .45s .24s ease-out; }}
{on} .{b}__drop {{ animation: {b}-fall .28s {FALL}; }}
{_fall(b, 20)}
@keyframes {b}-ripple {{ from {{ opacity: .7; scale: .4; }} to {{ opacity: 0; scale: 2.2 1.3; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__drop {{ display: none; }} .{b}__box::before, {on}::before {{ transition: none; }} {on}::after {{ animation: none; }} }}'''
    return dict(id="water-seam", name="Water seam", family="Creative", tags=["motion", "playful", "focus", "ripple"], html=html, css=css,
                note="Focus either part and a drop lands on the seam between country code and number, and the accent ring flows out from there around both, so they read as one field. The code is a native select.")


def _phone_lift():
    b = "phone-example-lift"
    html = _phone_html(b, f'<input class="{b}__field" type="tel" aria-describedby="{b}-hint" autocomplete="tel-national" placeholder="20 7946 0958">'
                          f'<span class="{b}__ex" aria-hidden="true">e.g. 20 7946 0958</span>', hint="Mobile or landline. We never call it.")
    up = f".{b}__field:not(:placeholder-shown) + .{b}__ex"
    css = f'''{_phone_base(b)}
.{b}__field::placeholder {{ color: transparent; }}
.{b}:has(.{b}__field:focus-visible) .{b}__box {{ border-color: var(--accent, #2f62e8); box-shadow: 0 0 0 1px var(--accent, #2f62e8); }}
.{b}__ex {{ position: absolute; left: 100px; top: 50%; margin-top: -10px; padding: 0 4px; background: var(--bg, #fff); color: var(--muted, #666e7b); line-height: 20px; white-space: nowrap; transform-origin: 0 50%; pointer-events: none; transition: translate .4s {SOFT}, scale .4s {SOFT}; }}
{up} {{ translate: 0 -22px; scale: .8; }}
@media (prefers-reduced-motion: reduce) {{ .{b}__ex {{ transition: none; }} }}'''
    return dict(id="example-lift", name="Example lift", family="Creative", tags=["motion", "playful", "format", "hint"], html=html, css=css,
                note="The example number sits in the field like a placeholder; when you start typing it lifts onto the border instead of vanishing, so the format stays in view. The real placeholder is kept for screen readers.")


def _phone_burst():
    b = "phone-complete-burst"
    html = _phone_html(b, f'<input class="{b}__field" type="tel" aria-describedby="{b}-hint" autocomplete="tel-national" placeholder="20 7946 0958" required pattern="[0-9]{{2}} ?[0-9]{{4}} ?[0-9]{{4}}">',
                       f'<span class="{b}__ok" aria-hidden="true">{_svg(f"{b}__tick", CHECK, 14)}</span>', hint="10 digits after +44, like 20 7946 0958.")
    ok = f".{b}__field:valid + .{b}__ok"
    css = f'''{_phone_base(b)}
.{b}__field {{ padding-right: 42px; }}
.{b}:has(.{b}__field:focus-visible) .{b}__box {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.{b}:has(.{b}__field:valid) .{b}__box {{ border-color: var(--success, #067647); }}
.{b}__ok {{ position: absolute; right: 10px; top: 50%; display: grid; place-items: center; width: 22px; height: 22px; margin-top: -11px; border-radius: 50%; background: var(--success, #067647); color: var(--bg, #fff); scale: 0; transition: scale .15s ease-in; pointer-events: none; }}
{_spark_dot(f".{b}__ok")}
{ok} {{ scale: 1; transition: scale .45s {SPRING}; }}
{ok}::after {{ animation: {b}-spark .55s .08s ease-out; }}
{_spark_kf(b, 20, c1="var(--success, #067647)")}
@media (prefers-reduced-motion: reduce) {{ .{b}__ok, {ok} {{ transition: none; }} {ok}::after {{ animation: none; }} }}'''
    return dict(id="complete-burst", name="Complete burst", family="Creative", tags=["motion", "playful", "validation", "sparks"], html=html, css=css,
                note="The moment the last digit makes the number complete, a tick springs in with sparks. The pattern is for UK numbers; swap it with the country (that needs a line of script), or drop the tick for free-form entry.")


# ------------------------------------------------------------------ time

def _time_burst():
    b = "time-slot-burst"
    slots = [("9:00 AM", ""), ("9:30 AM", " checked"), ("10:00 AM", " disabled"), ("10:30 AM", ""), ("11:00 AM", ""), ("11:30 AM", "")]
    items = "".join(f'<label class="{b}__slot"><input class="{b}__input" type="radio" name="{b}"{a}><span class="{b}__chip">{t}'
                    f'{f"<span class={chr(34)}{b}__sr{chr(34)}>, booked</span>" if "disabled" in a else ""}</span></label>' for t, a in slots)
    html = (f'<fieldset class="{b}"><legend class="{b}__legend">Start time, Tue 14 Jan</legend><div class="{b}__grid">{items}</div>'
            f'<p class="{b}__hint">30 minutes, in your time zone (UTC+5:30).</p></fieldset>')
    on = f".{b}__input:checked + .{b}__chip"
    css = f'''.{b} {{ box-sizing: border-box; width: min(100%, 340px); min-width: 0; margin: 0; padding: 0; border: 0; color: var(--fg, #111318); font-size: 14px; line-height: 1.4; }}
.{b}__legend {{ margin-bottom: 8px; padding: 0; font-weight: 600; }}
.{b}__grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; }}
.{b}__slot {{ position: relative; display: block; cursor: pointer; -webkit-tap-highlight-color: transparent; }}
{_hide(b)}
.{b}__chip {{ position: relative; display: grid; place-items: center; height: 40px; box-sizing: border-box; border: 1.5px solid var(--muted, #666e7b); border-radius: 10px; background: var(--bg, #fff); font-weight: 500; font-variant-numeric: tabular-nums; white-space: nowrap; transition: background-color .15s, border-color .15s, color .15s; }}
{_spark_dot(f".{b}__chip")}
.{b}__slot:hover .{b}__input:not(:disabled) + .{b}__chip {{ border-color: var(--accent, #2f62e8); }}
{on} {{ z-index: 1; border-color: var(--accent, #2f62e8); background: var(--accent, #2f62e8); color: var(--on-accent, #fff); animation: {b}-pop .4s {EASE}; }}
{on}::after {{ animation: {b}-spark .55s ease-out; }}
.{b}__input:focus-visible + .{b}__chip {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.{b}__slot:has(:disabled) {{ cursor: not-allowed; }}
.{b}__input:disabled + .{b}__chip {{ border-style: dashed; color: var(--muted, #666e7b); text-decoration: line-through; }}
{_sr(f".{b}__sr")}
.{b}__hint {{ margin: 8px 0 0; color: var(--muted, #666e7b); font-size: 13px; }}
@keyframes {b}-pop {{ 0% {{ scale: .9; }} 55% {{ scale: 1.08; }} 100% {{ scale: 1; }} }}
{_spark_kf(b, 62, 30)}
@media (prefers-reduced-motion: reduce) {{ .{b}__chip {{ transition: none; }} {on}, {on}::after {{ animation: none; }} }}'''
    return dict(id="slot-burst", name="Slot burst", family="Creative", tags=["motion", "playful", "slots", "sparks"], html=html, css=css,
                note="Time slots as a native radio group: the one you pick fills and pops with sparks, booked ones are struck through and skipped by the arrow keys. Good for booking a meeting, too much for a settings form.")


def _time_glide():
    b = "time-glide"
    rows = [("9:00 AM", "All 6 free", ""), ("9:30 AM", "5 of 6 free", " checked"), ("10:00 AM", "Booked", " disabled"),
            ("10:30 AM", "4 of 6 free", ""), ("11:00 AM", "All 6 free", "")]
    items = "".join(f'<label class="{b}__slot"><input class="{b}__input" type="radio" name="{b}"{a}><span class="{b}__time">{t}</span>'
                    f'<span class="{b}__meta">{m}</span>{_svg(f"{b}__check", CHECK)}</label>' for t, m, a in rows)
    html = (f'<fieldset class="{b}"><legend class="{b}__legend">Daily stand-up</legend><div class="{b}__list">'
            f'<span class="{b}__glide" aria-hidden="true"></span>{items}</div></fieldset>')
    idx = "\n".join(f".{b}__list:has(.{b}__slot:nth-of-type({i + 1}) .{b}__input:checked) {{ --_i: {i}; }}" for i in range(1, len(rows)))
    css = f'''.{b} {{ box-sizing: border-box; width: min(100%, 300px); min-width: 0; margin: 0; padding: 0; border: 0; color: var(--fg, #111318); font-size: 14px; line-height: 1.4; }}
.{b}__legend {{ margin-bottom: 8px; padding: 0; font-weight: 600; }}
.{b}__list {{ --_i: 0; position: relative; display: grid; padding: 4px; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #fff); }}
{idx}
.{b}__glide {{ position: absolute; inset: 4px 4px auto; height: 40px; border-radius: 8px; background: color-mix(in srgb, var(--accent, #2f62e8) 12%, var(--bg, #fff)); box-shadow: inset 3px 0 0 var(--accent, #2f62e8); opacity: 0; translate: 0 calc(var(--_i) * 40px); transition: translate .4s {SOFT}, opacity .15s; pointer-events: none; }}
.{b}__list:has(.{b}__input:checked) .{b}__glide {{ opacity: 1; }}
.{b}__slot {{ position: relative; display: grid; grid-template-columns: 1fr auto 16px; align-items: center; gap: 10px; height: 40px; padding: 0 12px 0 14px; border-radius: 8px; cursor: pointer; -webkit-tap-highlight-color: transparent; }}
.{b}__slot:not(:has(:checked)):not(:has(:disabled)):hover {{ background: var(--bg-2, #f4f5f7); }}
{_hide(b)}
.{b}__time {{ font-weight: 600; font-variant-numeric: tabular-nums; }}
.{b}__meta {{ color: var(--muted, #666e7b); font-size: 13px; }}
.{b}__input:checked ~ .{b}__meta {{ color: var(--fg, #111318); }}
.{b}__check {{ color: var(--accent, #2f62e8); opacity: 0; scale: .4; transition: opacity .1s, scale .1s; }}
.{b}__input:checked ~ .{b}__check {{ opacity: 1; scale: 1; transition: opacity .15s .2s, scale .4s .2s {SPRING}; }}
.{b}__slot:has(.{b}__input:focus-visible) {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }}
.{b}__slot:has(:disabled) {{ color: var(--muted, #666e7b); cursor: not-allowed; }}
.{b}__slot:has(:disabled) .{b}__time {{ text-decoration: line-through; }}
@media (prefers-reduced-motion: reduce) {{ .{b}__glide, .{b}__check, .{b}__input:checked ~ .{b}__check {{ transition: none; }} }}'''
    return dict(id="glide", name="Glide", family="Creative", tags=["motion", "playful", "list", "radio"], html=html, css=css,
                note="A native radio list of times with who's free: the highlight glides from the old slot to the new one, so you see the move, then the tick springs in. Rows are a fixed 40px; add a --_i rule for each extra row.")


def _time_clock():
    b = "time-clock-sweep"
    clock = _svg(f"{b}__clock", ['<circle cx="12" cy="12" r="9"/>', f'<path class="{b}__hour" d="M12 12h3.5"/>', f'<path class="{b}__min" d="M12 12V6.5"/>'], 18)
    html = (f'<label class="{b}"><span class="{b}__label" id="{b}-label">Send the report at</span><span class="{b}__box">{clock}'
            f'<input class="{b}__field" type="time" required aria-labelledby="{b}-label" aria-describedby="{b}-hint"></span><span class="{b}__hint" id="{b}-hint">Every weekday, in your time zone (UTC+5:30).</span></label>')
    on = f".{b}__box:has(.{b}__field:valid)"
    css = f'''{_root(b, 260)}
.{b}__label {{ font-weight: 600; }}
.{b}__box {{ position: relative; display: block; }}
.{b}__clock {{ position: absolute; z-index: 1; left: 12px; top: 50%; width: 18px; height: 18px; margin-top: -9px; color: var(--muted, #666e7b); pointer-events: none; transition: color .2s; }}
.{b}__hour, .{b}__min {{ transform-box: view-box; transform-origin: 50% 50%; }}
.{b}__hour {{ transition: rotate .6s {EASE}; }}
.{b}__field {{ box-sizing: border-box; width: 100%; height: 42px; padding: 0 12px 0 40px; border: 1.5px solid var(--muted, #666e7b); border-radius: 10px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; font-variant-numeric: tabular-nums; transition: border-color .15s; }}
.{b}__field:invalid {{ color: var(--muted, #666e7b); }}
.{b}__field:hover {{ border-color: var(--fg, #111318); }}
.{b}__field:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.{b}__field::-webkit-calendar-picker-indicator {{ cursor: pointer; }}
{on} .{b}__clock {{ color: var(--accent, #2f62e8); }}
{on} .{b}__hour {{ rotate: 30deg; }}
{on} .{b}__min {{ animation: {b}-sweep .7s {EASE}; }}
.{b}__field:disabled {{ border-style: dashed; cursor: not-allowed; }}
.{b}__hint {{ color: var(--muted, #666e7b); font-size: 13px; }}
@keyframes {b}-sweep {{ from {{ rotate: 0deg; }} to {{ rotate: 360deg; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__clock, .{b}__hour {{ transition: none; }} {on} .{b}__min {{ animation: none; }} }}'''
    return dict(id="clock-sweep", name="Clock sweep", family="Creative", tags=["motion", "playful", "clock", "complete"], html=html, css=css,
                note="A native time input. Once every part of the time is filled in, the clock turns accent and its minute hand sweeps one lap, a quiet sign the time is set. The browser's own picker and typing both work.")


CREATIVE = {
    "input": [_input_water(), _input_jelly(), _input_burst()],
    "select": [_select_water(), _select_jelly(), _select_status()],
    "slider": [_slider_water(), _slider_jelly(), _slider_bubble()],
    "number": [_num_bounce(), _num_shake(), _num_jelly()],
    "tags": [_tags_drop(), _tags_jelly(), _tags_slide()],
    "upload": [_upload_water(), _upload_jelly(), _upload_burst()],
    "phone": [_phone_seam(), _phone_lift(), _phone_burst()],
    "time": [_time_burst(), _time_glide(), _time_clock()],
}
