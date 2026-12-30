"""The Liquid set: controls that look poured. One material runs through all of them, so they read as a family:
  the well     fixed white porcelain with an inner shadow, the same on a light or a dark page
  the liquid   one colour, --_liq, lit from above; every highlight and shade is mixed from it, so one value recolours it
Motion follows the state (a level rises, a drop lets go) and stops; only a loader keeps moving. With
prefers-reduced-motion nothing sloshes. No script, except the two sliders, which use slider.js like every slider."""
import importlib.util as _u
from pathlib import Path as _P

_s = _u.spec_from_file_location("_creative_fresh_kit", _P(__file__).with_name("_creative_fresh.py"))
_kit = _u.module_from_spec(_s)
_s.loader.exec_module(_kit)
_svg, _style, _thumb, TRACK = _kit._svg, _kit._style, _kit._thumb, _kit.TRACK

LIQUID = [
    ("$well", "background: #eef0f3; box-shadow: inset 0 3px 7px rgb(16 24 40 / .24), inset 0 -2px 3px #fff, 0 0 0 1px rgb(16 24 40 / .08)"),
    ("$shade", "radial-gradient(90% 60% at 50% 112%, color-mix(in srgb, var(--_liq) 74%, #fff), transparent), var(--_liq)"),
    ("$body", "inset 0 1px 8px 1px color-mix(in srgb, var(--_liq) 42%, #fff)"),
    ("$cast", "0 8px 14px -6px rgb(16 24 40 / .42)"),
    ("$glint", "rgb(255 255 255 / .98) 30%, rgb(255 255 255 / .5) 62%, transparent"),
    ("$bright", "#ef4a2a"), ("$coral", "#d8391b"), ("$sea", "#1268dc"), ("$leaf", "#0b7d55"),
]


def _t(text, b):
    for k, v in LIQUID:
        text = text.replace(k, v)
    return _kit._t(text, b)


def _wave(s, m=1.6):
    """A mask whose top edge is a row of arcs, period 4s: repeats sideways, so sliding it by 4s loops without a seam."""
    r = round(s * (1 + m * m) ** .5, 2)
    h = round(r - m * s, 2)
    return (f"radial-gradient({r}px at 50% {r}px, #000 calc(100% - .7px), #0000) 0 0 / {4 * s}px {h + .5}px repeat-x, "
            f"radial-gradient({r}px at 50% {round(-m * s, 2)}px, #0000 calc(100% - .7px), #000) {2 * s}px {h}px / {4 * s}px 100% repeat-x")


# ------------------------------------------------------------------ meters

def _battery():
    b = "meter-liquid-battery"
    html = f'''<div class="{b}">
  <div class="{b}__cell" role="meter" aria-label="Speaker battery" aria-valuemin="0" aria-valuemax="100" aria-valuenow="72" aria-valuetext="72%, charging" style="--_v: 72"><span class="{b}__liquid"></span></div>
  <p class="{b}__row" aria-hidden="true"><span class="{b}__name">Speaker<span class="{b}__state">Charging</span></span><span class="{b}__pct">72%</span></p>
</div>'''
    css = _t(f'''
.~ {{ --_liq: $bright; display: grid; gap: 14px; box-sizing: border-box; width: 300px; max-width: 100%; color: $fg; font-size: 14px; line-height: 20px; }}
.~__cell {{ position: relative; height: 116px; margin-inline-end: 14px; border: 8px solid #fff; border-radius: 30px; $well, 0 10px 20px -10px rgb(16 24 40 / .35); }}
.~__cell::before {{ content: ""; position: absolute; inset-inline-end: -20px; top: 50%; width: 10px; height: 38px; margin-top: -19px; border-radius: 4px; background: #fff; box-shadow: inset 0 -3px 4px rgb(16 24 40 / .16), 0 0 0 1px rgb(16 24 40 / .08); }}
.~__liquid {{ position: absolute; inset: 0; overflow: hidden; border-radius: 22px; filter: drop-shadow(0 -3px 0 color-mix(in srgb, var(--_liq) 58%, #fff)); }}
.~__liquid::before {{ content: ""; position: absolute; inset: calc((100 - var(--_v)) * 1%) -96px -8px; background: radial-gradient(60% 50% at 50% 104%, color-mix(in srgb, var(--_liq) 72%, #fff), transparent), var(--_liq); -webkit-mask: {_wave(24, 2.6)}; mask: {_wave(24, 2.6)}; animation: ~-slosh 3.2s cubic-bezier(.2, .6, .3, 1), ~-pour .9s $ease backwards; }}
.~__cell::after {{ content: ""; position: absolute; inset: 0; border-radius: 22px; background: radial-gradient(13px 5px at 26px 78%, rgb(255 255 255 / .75), transparent); box-shadow: inset 0 3px 7px rgb(16 24 40 / .24), inset 0 -2px 8px rgb(255 255 255 / .55), inset 6px 0 8px -5px rgb(255 255 255 / .7), inset -6px 0 8px -5px rgb(255 255 255 / .7); }}
.~:hover .~__liquid::before {{ animation: ~-again 3.2s cubic-bezier(.2, .6, .3, 1); }}
.~__row {{ display: flex; align-items: flex-start; justify-content: space-between; gap: 16px; margin: 0; }}
.~__name {{ display: grid; font-weight: 600; }}
.~__state {{ color: $muted; font-weight: 400; }}
.~__pct {{ font-size: 32px; font-weight: 600; line-height: 36px; letter-spacing: -.03em; font-variant-numeric: tabular-nums; }}
@keyframes ~-slosh {{ from {{ translate: -96px 0; }} }}
@keyframes ~-again {{ from {{ translate: -96px 0; }} }}
@keyframes ~-pour {{ from {{ top: 100%; }} }}
@media (prefers-reduced-motion: reduce) {{ .~__liquid::before, .~:hover .~__liquid::before {{ animation: none; }} }}
@media (forced-colors: active) {{ .~__cell {{ border: 2px solid CanvasText; }} .~__liquid::before {{ forced-color-adjust: none; background: Highlight; }} }}''', b)
    return _style("liquid-battery", "Liquid battery", ["liquid", "battery", "gauge", "glossy"], html, css,
                  "The level pours in, rolls once and settles; it rolls again when you point at it. Set --_v, aria-valuenow and the figure together. --_liq is the only colour: turn it red below 10% and change the word too.")


# ------------------------------------------------------------------ sliders

def _slider():
    b = "slider-liquid"
    at = "calc(var(--_k) / 2 + (100% - var(--_k)) * var(--_b) / 100)"
    html = (f'<div class="{b}" data-ug="slider" data-format="{{v}}%" data-sep="" style="--_b: 64"><label class="{b}__label"><span class="{b}__name">Volume</span>'
            f'<span class="{b}__control"><span class="{b}__value" aria-hidden="true">64%</span><span class="{b}__fill" aria-hidden="true"></span>'
            f'<input class="{b}__input" type="range" min="0" max="100" value="64" aria-valuetext="64%"></span></label></div>')
    css = _t(f'''
.~ {{ --_liq: $sea; --_k: 48px; --_b: 0; box-sizing: border-box; width: 320px; max-width: 100%; color: $fg; font-size: 14px; line-height: 20px; }}
.~__label {{ display: grid; gap: 58px; }}
.~__name {{ font-weight: 600; }}
.~__control {{ position: relative; display: block; height: var(--_k); border-radius: 999px; $well; }}
.~__fill {{ position: absolute; inset-block: 9px; inset-inline-start: 9px; width: calc({at} - 9px); border-start-start-radius: 999px; border-end-start-radius: 999px; background: radial-gradient(11px 3px at 22px 6px, $glint) no-repeat, linear-gradient(color-mix(in srgb, var(--_liq) 62%, #fff), var(--_liq) 24% 78%, color-mix(in srgb, var(--_liq) 62%, #fff)); }}
.~__fill::before {{ content: ""; position: absolute; inset-inline-end: 9px; inset-block: -5px; width: min(30px, 100% - 9px); background: linear-gradient(90deg, transparent, var(--_liq) 50%); -webkit-mask: radial-gradient(28px 9px at 0 0, #0000 97%, #000) 0 0 / 100% 50% no-repeat, radial-gradient(28px 9px at 0 100%, #0000 97%, #000) 0 100% / 100% 50% no-repeat; mask: radial-gradient(28px 9px at 0 0, #0000 97%, #000) 0 0 / 100% 50% no-repeat, radial-gradient(28px 9px at 0 100%, #0000 97%, #000) 0 100% / 100% 50% no-repeat; }}
.~:dir(rtl) .~__fill::before {{ transform: scaleX(-1); }}
.~__fill::after {{ content: ""; position: absolute; inset-inline-end: calc(var(--_k) / -2); top: calc(50% - var(--_k) / 2); width: var(--_k); height: var(--_k); border-radius: 50%; background: radial-gradient(8px 5px at 34% 24%, $glint), radial-gradient(circle at 58% 58%, var(--_liq) 42%, color-mix(in srgb, var(--_liq) 66%, #fff) 72%); box-shadow: $cast; transition: scale .5s $spring; }}
.~__value {{ position: absolute; z-index: 1; inset-inline-start: {at}; bottom: calc(100% + 8px); display: grid; place-items: center; width: 46px; height: 46px; margin-inline-start: -23px; border-radius: 50%; background: $shade; box-shadow: $body, $cast; color: #fff; font-size: 13px; font-weight: 700; font-variant-numeric: tabular-nums; transform-origin: 50% 130%; transition: scale .5s $spring, translate .5s $spring; }}
.~__value::after {{ content: ""; position: absolute; top: calc(100% + 1px); left: 50%; width: 7px; height: 7px; margin-inline-start: -3.5px; border-radius: 50%; background: var(--_liq); transition: scale .25s; }}
.~__input {{ -webkit-appearance: none; appearance: none; position: absolute; inset: 0; width: 100%; height: 100%; margin: 0; border-radius: inherit; background: transparent; cursor: grab; }}
.{TRACK}
{_thumb(".~__input", "-webkit-appearance: none; appearance: none; width: var(--_k); height: var(--_k); border: 0; border-radius: 50%; background: transparent; box-shadow: none")}
.~__input:active {{ cursor: grabbing; }}
.~__input:focus-visible {{ $ring }}
.~__control:has(.~__input:hover) .~__fill::after {{ scale: 1.05; }}
.~__control:has(.~__input:active) .~__fill::after {{ scale: 1.16 .92; }}
.~__control:has(.~__input:active) .~__value {{ scale: .94 1.1; translate: 0 -4px; }}
.~__control:has(.~__input:active) .~__value::after {{ scale: .4; }}
.~:has(:disabled) {{ opacity: .5; }}
.~__input:disabled {{ cursor: not-allowed; }}
@media (prefers-reduced-motion: reduce) {{ .~__value, .~__value::after, .~__fill::after {{ transition: none; }} .~__control:has(.~__input:active) :is(.~__value, .~__fill::after) {{ scale: none; translate: none; }} }}
@media (forced-colors: active) {{ .~__control {{ outline: 1px solid CanvasText; }} .~__fill, .~__fill::after {{ forced-color-adjust: none; background: Highlight; }} .~__value {{ border: 1px solid CanvasText; }} .~__input:focus-visible {{ outline: 3px solid Highlight; }} }}''', b)
    return _style("liquid", "Liquid", ["liquid", "glossy", "touch", "value"], html, css,
                  "The thumb is a swell in the liquid, 48px across, and the value rides above it as a drop that stretches while you drag. A native range input underneath, so the arrow keys and a screen reader work as usual. Uses slider.js for the fill and the value.", js=None)


def _dial():
    b = "slider-liquid-dial"
    html = (f'<div class="{b}" data-ug="slider" data-format="{{v}}°" data-sep="" style="--_b: 60"><label class="{b}__label"><span class="{b}__control">'
            f'<span class="{b}__arc" aria-hidden="true"></span><span class="{b}__knob" aria-hidden="true"></span>'
            f'<input class="{b}__input" type="range" min="10" max="30" value="22" aria-valuetext="22°"></span>'
            f'<span class="{b}__read"><span class="{b}__value" aria-hidden="true">22°</span><span class="{b}__name">Bedroom</span></span></label>'
            f'<div class="{b}__scale" aria-hidden="true"><span>10°</span><span>30°</span></div></div>')
    css = _t(f'''
.~ {{ --_liq: $bright; --_well: #d5d9df calc(100% - var(--_w)), #eef0f3 calc(100% - var(--_w) * .8), #f8f9fa calc(100% - var(--_w) * .2), #cdd2d9; --_pour: color-mix(in srgb, var(--_liq) 62%, #fff) calc(100% - var(--_w)), var(--_liq) calc(100% - var(--_w) * .72) calc(100% - var(--_w) * .3), color-mix(in srgb, var(--_liq) 58%, #fff); --_d: 240px; --_w: 40px; --_b: 0; --_a: acos(1 - var(--_b) / 50); position: relative; width: var(--_d); max-width: 100%; color: $fg; font-size: 14px; line-height: 20px; }}
.~__label {{ display: block; position: relative; }}
.~__control {{ position: relative; display: block; height: calc((var(--_d) + var(--_w)) / 2); }}
.~__arc, .~__control::before {{ content: ""; position: absolute; inset: 0; border-radius: 999px 999px 0 0; }}
.~__control::before {{ height: var(--_d); border-radius: 50%; background: radial-gradient(closest-side, transparent calc(100% - var(--_w)), var(--_well)); clip-path: inset(0 0 50% 0); }}
.~__control::after {{ content: ""; position: absolute; inset: auto 0 0; height: calc(var(--_w) / 2 + .5px); background: linear-gradient(270deg, var(--_pour)) 0 0 / var(--_w) 100% no-repeat, linear-gradient(90deg, var(--_well)) 100% 0 / var(--_w) 100% no-repeat; -webkit-mask: radial-gradient(calc(var(--_w) / 2) at calc(var(--_w) / 2) 0, #000 98%, #0000), radial-gradient(calc(var(--_w) / 2) at calc(100% - var(--_w) / 2) 0, #000 98%, #0000); mask: radial-gradient(calc(var(--_w) / 2) at calc(var(--_w) / 2) 0, #000 98%, #0000), radial-gradient(calc(var(--_w) / 2) at calc(100% - var(--_w) / 2) 0, #000 98%, #0000); }}
.~__arc {{ height: var(--_d); border-radius: 50%; background: radial-gradient(closest-side, transparent calc(100% - var(--_w)), var(--_pour)); -webkit-mask: conic-gradient(from -90deg, #000 var(--_a), #0000 0); mask: conic-gradient(from -90deg, #000 var(--_a), #0000 0); }}
.~__knob {{ position: absolute; z-index: 1; left: calc(var(--_w) / 2 + (100% - var(--_w)) * var(--_b) / 100); top: calc(var(--_d) / 2 - (var(--_d) - var(--_w)) / 2 * sin(var(--_a))); width: 52px; height: 52px; margin: -26px 0 0 -26px; border-radius: 50%; background: radial-gradient(10px 7px at 34% 24%, $glint), $shade; box-shadow: $body, $cast; transition: scale .5s $spring; pointer-events: none; }}
.~__input {{ -webkit-appearance: none; appearance: none; position: absolute; z-index: 2; inset: 0; width: 100%; height: 100%; margin: 0; background: transparent; cursor: grab; direction: ltr; }}
.{TRACK}
{_thumb(".~__input", "-webkit-appearance: none; appearance: none; width: var(--_w); height: 100%; border: 0; background: transparent; box-shadow: none")}
.~__input:active {{ cursor: grabbing; }}
.~__input:focus-visible {{ outline: none; }}
.~__control:has(.~__input:hover) .~__knob {{ scale: 1.05; }}
.~__control:has(.~__input:active) .~__knob {{ scale: 1.14; }}
.~__control:has(.~__input:focus-visible) .~__knob {{ $ring }}
.~__read {{ position: absolute; inset-inline: 0; top: calc(var(--_d) / 2 - 44px); display: grid; justify-items: center; pointer-events: none; }}
.~__value {{ font-size: 44px; font-weight: 600; line-height: 48px; letter-spacing: -.04em; font-variant-numeric: tabular-nums; }}
.~__name, .~__scale {{ color: $muted; }}
.~__scale {{ display: flex; justify-content: space-between; margin-top: 8px; padding-inline: 6px; direction: ltr; font-size: 13px; font-variant-numeric: tabular-nums; }}
.~:has(:disabled) {{ opacity: .5; }}
@media (prefers-reduced-motion: reduce) {{ .~__knob {{ transition: none; }} }}
@media (forced-colors: active) {{ .~__arc, .~__knob, .~__control::before {{ forced-color-adjust: none; }} .~ {{ --_liq: Highlight; }} .~__knob {{ background: Highlight; border: 2px solid CanvasText; }} }}''', b)
    return _style("liquid-dial", "Liquid dial", ["liquid", "thermostat", "arc", "temperature"], html, css,
                  "A half dial that is still a native range input: the drop sits exactly under the pointer all the way round, because its place on the arc is worked out from the straight track (acos). Arrow keys move it a degree. Uses slider.js for the value.", js=None)


# ------------------------------------------------------------------ toggle

def _toggle():
    b = "toggle-liquid"
    rows = [("Porch light", True), ("Garden light", False)]
    html = f'<div class="{b}">' + "".join(
        f'<label class="{b}__item"><input class="{b}__input" type="checkbox" role="switch"{" checked" if on else ""}>'
        f'<span class="{b}__track" aria-hidden="true"><span class="{b}__drop"></span></span>{t}</label>' for t, on in rows) + "</div>"
    css = _t(f'''
.~ {{ --_liq: $leaf; display: grid; gap: 20px; color: $fg; font-size: 15px; font-weight: 500; line-height: 20px; }}
.~__item {{ position: relative; display: inline-flex; align-items: center; gap: 14px; cursor: pointer; -webkit-tap-highlight-color: transparent; }}
.~__input {{ $hide }}
.~__track {{ position: relative; flex: none; width: 84px; height: 46px; border-radius: 999px; overflow: hidden; $well; }}
.~__track::before {{ content: ""; position: absolute; inset: 0; border-radius: inherit; background: $shade; box-shadow: $body; clip-path: circle(0 at 23px 50%); transition: clip-path .3s ease-in; }}
.~__drop {{ position: absolute; inset-block: 6px; inset-inline-start: 6px; width: 34px; border-radius: 999px; background: radial-gradient(9px 6px at 13px 9px, rgb(255 255 255 / .9), rgb(255 255 255 / .35) 60%, transparent), linear-gradient(#7b8391, #59616e); box-shadow: inset 0 -4px 7px rgb(16 24 40 / .4), 0 4px 8px -3px rgb(16 24 40 / .5); transition: inset-inline-start .5s $soft, background-color .2s; }}
.~__input:checked + .~__track::before {{ clip-path: circle(110% at 23px 50%); transition: clip-path .5s $ease; }}
.~__input:checked + .~__track .~__drop {{ inset-inline-start: 44px; background: radial-gradient(9px 6px at 13px 9px, #fff, rgb(255 255 255 / .6) 60%, transparent), linear-gradient(#fff, #dfe3e8); animation: ~-run .5s ease-out; }}
.~__input:not(:checked) + .~__track .~__drop {{ animation: ~-back .5s ease-out; }}
.~__item:hover .~__drop {{ filter: brightness(1.06); }}
.~__item:active .~__drop {{ width: 40px; }}
.~__item:active .~__input:checked + .~__track .~__drop {{ inset-inline-start: 38px; }}
.~__input:focus-visible + .~__track {{ $ring }}
.~__item:has(:disabled) {{ color: $muted; cursor: not-allowed; }}
.~__input:disabled + .~__track {{ opacity: .45; }}
@keyframes ~-run {{ 35% {{ scale: 1.45 .74; }} 70% {{ scale: .92 1.06; }} }}
@keyframes ~-back {{ 35% {{ scale: 1.45 .74; }} 70% {{ scale: .92 1.06; }} }}
@media (prefers-reduced-motion: reduce) {{ .~__track::before, .~__input:checked + .~__track::before, .~__drop {{ transition: none; }} .~__input + .~__track .~__drop {{ animation: none !important; }} }}
@media (forced-colors: active) {{ .~__track {{ outline: 1px solid CanvasText; }} .~__track, .~__drop {{ forced-color-adjust: none; }} .~__track {{ background: Canvas; }} .~__track::before {{ display: none; }} .~__drop {{ background: CanvasText; box-shadow: none; }}
  .~__input:checked + .~__track {{ background: Highlight; }} .~__input:checked + .~__track .~__drop {{ background: Canvas; }} .~__input:focus-visible + .~__track {{ outline: 3px solid Highlight; }} }}''', b)
    return _style("liquid", "Liquid", ["liquid", "glossy", "large", "switch"], html, css,
                  "The colour floods out from the drop as it runs across, and the drop stretches on the way. Large on purpose (84 by 46): it suits a device or a settings screen with a few switches, not a dense table.")


# ------------------------------------------------------------------ button

def _splash():
    b = "btn-splash"
    drops = [(-74, -34, 9), (-44, -58, 13), (-12, -70, 8), (22, -62, 12), (52, -50, 9), (80, -30, 7)]
    html = f'<button class="{b}" type="button"><span class="{b}__drops" aria-hidden="true">' + "".join(
        f'<i class="{b}__drop" style="--_x: {x}px; --_y: {y}px; --_z: {z}px"></i>' for x, y, z in drops) + f'</span><span class="{b}__face">Make a splash</span></button>'
    css = _t(f'''
.~ {{ --_liq: $coral; position: relative; isolation: isolate; padding: 0; border: 0; border-radius: 999px; background: none; color: #fff; font: inherit; font-size: 16px; font-weight: 650; line-height: 24px; white-space: nowrap; cursor: pointer; -webkit-tap-highlight-color: transparent; }}
.~__face {{ position: relative; display: block; padding: 18px 34px; border-radius: 999px; background: $shade; box-shadow: $body, 0 14px 20px -10px rgb(16 24 40 / .5); transform-origin: 50% 100%; transition: scale .6s $spring, border-radius .4s; }}
.~__face::before {{ content: ""; position: absolute; left: 20px; top: 6px; width: 34px; height: 9px; border-radius: 50%; background: radial-gradient(closest-side, $glint); rotate: -8deg; }}
.~__face::after {{ content: ""; position: absolute; right: 26px; top: 8px; width: 7px; height: 5px; border-radius: 50%; background: radial-gradient(closest-side, $glint); }}
.~__drops {{ position: absolute; z-index: -1; left: 50%; top: 40%; }}
.~__drop {{ position: absolute; width: var(--_z); height: var(--_z); margin: calc(var(--_z) / -2); border-radius: 50%; background: radial-gradient(circle at 34% 26%, #fff 8%, transparent 32%), var(--_liq); opacity: 0; translate: var(--_x) calc(var(--_y) + 46px); scale: .3; transition: translate .7s cubic-bezier(.1, .9, .4, 1), scale .7s ease-in, opacity .25s .45s; }}
.~:hover .~__face {{ scale: 1.03 .99; }}
.~:active:not(:disabled) .~__face {{ scale: 1.08 .74; border-radius: 40px / 30px; transition: scale .1s ease-out; }}
.~:active:not(:disabled) .~__drop {{ opacity: 1; translate: 0 0; scale: 1; transition: none; }}
.~:not(:active) .~__drop {{ translate: var(--_x) var(--_y); }}
.~:focus-visible {{ outline: 2px solid $acc; outline-offset: 4px; }}
@media (prefers-reduced-motion: reduce) {{ .~__drops {{ display: none; }} .~ .~__face, .~:active:not(:disabled) .~__face {{ scale: none; transition: none; }} .~:active:not(:disabled) .~__face {{ filter: brightness(.9); }} }}
@media (forced-colors: active) {{ .~__face {{ border: 1px solid ButtonText; }} .~__drops {{ display: none; }} }}''', b)
    return _style("splash", "Splash", ["liquid", "glossy", "press", "celebrate"], html, css,
                  "Press and it flattens like a puddle; let go and it springs back while six drops fly out. Pure CSS: :active gathers the drops with no transition, so the release throws them. One a page, for the action worth celebrating.")


# ------------------------------------------------------------------ segmented control

def _segmented():
    b = "seg-liquid"
    opts = ["Day", "Week", "Month"]
    html = f'<fieldset class="{b}">\n  <legend class="{b}__legend">Sales by</legend>\n  <div class="{b}__track">\n' + "".join(
        f'    <label class="{b}__option"><input class="{b}__input" type="radio" name="{b}" value="{o.lower()}"{" checked" if i == 1 else ""}><span class="{b}__label">{o}</span></label>\n'
        for i, o in enumerate(opts)) + f'    <span class="{b}__pool" aria-hidden="true"></span>\n  </div>\n</fieldset>'
    css = _t(f'''
.~ {{ --_liq: $sea; min-width: 0; width: 320px; max-width: 100%; margin: 0; padding: 0; border: 0; font-size: 15px; line-height: 20px; }}
.~__legend {{ float: inline-start; width: 100%; margin: 0 0 8px; padding: 0; color: $fg; font-size: 14px; font-weight: 600; }}
.~__track {{ --_i: 0; clear: both; position: relative; isolation: isolate; display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); padding: 5px; border-radius: 999px; $well; }}
.~__track:has(.~__option:nth-child(2) :checked) {{ --_i: 1; }}
.~__track:has(.~__option:nth-child(3) :checked) {{ --_i: 2; }}
.~__input {{ $hide }}
.~__option {{ position: relative; display: grid; place-items: center; min-height: 44px; border-radius: 999px; color: #3f4754; font-weight: 600; cursor: pointer; transition: color .2s; -webkit-tap-highlight-color: transparent; }}
.~__option:hover {{ color: #111318; }}
.~__option:has(:checked) {{ color: #fff; }}
.~__option:has(:focus-visible) {{ $ring }}
.~__option:has(:disabled) {{ opacity: .5; cursor: not-allowed; }}
.~__pool {{ position: absolute; z-index: -1; inset-block: 5px; inset-inline-start: calc(5px + (100% - 10px) / 3 * var(--_i)); width: calc((100% - 10px) / 3); border-radius: 999px; background: radial-gradient(14px 5px at 26px 9px, $glint), $shade; box-shadow: $body, $cast; transition: inset-inline-start .55s $soft; }}
.~__track:has(.~__option:nth-child(1) :checked) .~__pool {{ animation: ~-a .55s ease-out; }}
.~__track:has(.~__option:nth-child(2) :checked) .~__pool {{ animation: ~-b .55s ease-out; }}
.~__track:has(.~__option:nth-child(3) :checked) .~__pool {{ animation: ~-c .55s ease-out; }}
@keyframes ~-a {{ 30% {{ scale: 1.22 .76; }} 65% {{ scale: .95 1.05; }} }}
@keyframes ~-b {{ 30% {{ scale: 1.22 .76; }} 65% {{ scale: .95 1.05; }} }}
@keyframes ~-c {{ 30% {{ scale: 1.22 .76; }} 65% {{ scale: .95 1.05; }} }}
@media (prefers-reduced-motion: reduce) {{ .~__pool {{ transition: none; animation: none !important; }} }}
@media (forced-colors: active) {{ .~__track {{ outline: 1px solid CanvasText; }} .~__pool {{ display: none; }} .~__option {{ forced-color-adjust: none; color: CanvasText; }} .~__option:has(:checked) {{ background: Highlight; color: HighlightText; }} .~__track {{ background: Canvas; }} }}''', b)
    return _style("liquid", "Liquid", ["liquid", "glossy", "slide", "filter"], html, css,
                  "The selection is a pool that runs to the next option, thinning as it goes. Real radios, so the arrow keys move it. For four options, change the 3 in the grid and in the pool's width and add a fourth --_i rule.")


# ------------------------------------------------------------------ chart

def _bars():
    b = "chart-liquid-bars"
    data = [("Mon", 34, "$340"), ("Tue", 52, "$520"), ("Wed", 28, "$280"), ("Thu", 61, "$610"), ("Fri", 74, "$740"), ("Sat", 92, "$920"), ("Sun", 66, "$660")]
    html = f'<fieldset class="{b}">\n  <legend class="{b}__title">Sales this week</legend>\n  <div class="{b}__plot">\n' + "".join(
        f'    <label class="{b}__day" style="--_v: {v}"><input class="{b}__input" type="radio" name="{b}" value="{d.lower()}"{" checked" if d == "Sat" else ""}><span class="{b}__tube"><span class="{b}__liquid"></span><span class="{b}__value">{t}</span></span><span class="{b}__name">{d}</span></label>\n'
        for d, v, t in data) + "  </div>\n</fieldset>"
    css = _t(f'''
.~ {{ --_liq: $bright; --_drop: $coral; min-width: 0; width: 360px; max-width: 100%; margin: 0; padding: 0; border: 0; color: $fg; font-size: 13px; line-height: 18px; }}
.~__title {{ float: inline-start; width: 100%; margin: 0 0 44px; padding: 0; font-size: 15px; font-weight: 600; line-height: 20px; }}
.~__plot {{ clear: both; display: grid; grid-template-columns: repeat(7, minmax(0, 1fr)); gap: 6px; }}
.~__input {{ $hide }}
.~__day {{ position: relative; display: grid; justify-items: center; gap: 8px; cursor: pointer; -webkit-tap-highlight-color: transparent; }}
.~__tube {{ position: relative; display: block; width: 34px; max-width: 100%; height: 150px; border-radius: 999px; $well; }}
.~__liquid {{ position: absolute; inset: 4px; border-radius: 999px; overflow: hidden; }}
.~__liquid::before {{ content: ""; position: absolute; inset: calc(100% - var(--_v) * 1%) 0 0; border-radius: 13px 13px 0 0; background: radial-gradient(4px 8px at 8px 14px, $glint), linear-gradient(90deg, color-mix(in srgb, var(--_liq) 66%, #fff), var(--_liq) 32% 68%, color-mix(in srgb, var(--_liq) 66%, #fff)); animation: ~-rise .8s $ease backwards; }}
.~__value {{ --_liq: var(--_drop); position: absolute; z-index: 1; left: 50%; bottom: calc(4px + (100% - 8px) * var(--_v) / 100 - 12px); display: grid; place-items: center; width: 48px; height: 48px; margin-left: -24px; border-radius: 50%; background: radial-gradient(9px 6px at 16px 11px, rgb(255 255 255 / .9), transparent), $shade; box-shadow: $body, $cast; color: #fff; font-weight: 700; font-variant-numeric: tabular-nums; opacity: 0; scale: .3; transform-origin: 50% 85%; transition: scale .45s $spring, opacity .12s; pointer-events: none; }}
.~__name {{ color: $muted; }}
.~__day:has(:checked) .~__value, .~__day:hover .~__value {{ opacity: 1; scale: 1; }}
.~__day:hover .~__value {{ z-index: 2; }}
.~__day:has(:checked) .~__name {{ color: $fg; font-weight: 700; }}
.~__day:has(:focus-visible) .~__tube {{ $ring }}
@keyframes ~-rise {{ from {{ top: 100%; }} }}
@media (prefers-reduced-motion: reduce) {{ .~__liquid::before {{ animation: none; }} .~__value {{ transition: none; }} }}
@media (forced-colors: active) {{ .~__tube {{ outline: 1px solid CanvasText; }} .~__liquid::before {{ forced-color-adjust: none; background: CanvasText; }} .~__day:has(:checked) .~__liquid::before {{ background: Highlight; }} .~__value {{ border: 1px solid CanvasText; }} .~__day:has(:focus-visible) .~__tube {{ outline: 3px solid Highlight; }} }}''', b)
    return _style("liquid-bars", "Liquid bars", ["liquid", "bars", "week", "glossy"], html, css,
                  "Seven tubes, one chosen: the figure swells out of the top as a drop. Point at a day to compare, or choose it with the arrow keys (the days are radios, and each is read with its amount). --_v is the share of the tallest tube.")


# ------------------------------------------------------------------ loader

def _merge():
    b = "loader-liquid-merge"
    html = f'''<div class="{b}" role="status">
  <span class="{b}__well" aria-hidden="true"><span class="{b}__goo"><i class="{b}__drop"></i><i class="{b}__drop"></i><i class="{b}__drop"></i></span></span>
  <span class="{b}__text">Mixing your colours</span>
</div>'''
    css = _t(f'''
.~ {{ --_liq: $bright; display: grid; justify-items: center; gap: 16px; color: $fg; font-size: 14px; font-weight: 500; line-height: 20px; }}
.~__well {{ position: relative; isolation: isolate; display: block; width: 176px; height: 72px; border-radius: 999px; overflow: hidden; background: #fff; }}
.~__goo {{ position: absolute; inset: 0; background: #fff; filter: contrast(18); }}
.~__drop {{ position: absolute; left: 50%; top: 50%; width: 34px; height: 34px; margin: -17px; border-radius: 50%; background: #000; filter: blur(6px); }}
.~__drop:nth-child(1) {{ animation: ~-left 2.4s ease-in-out infinite; }}
.~__drop:nth-child(2) {{ animation: ~-right 2.4s ease-in-out infinite; }}
.~__drop:nth-child(3) {{ width: 40px; height: 40px; margin: -20px; animation: ~-mid 2.4s ease-in-out infinite; }}
.~__well::before {{ content: ""; position: absolute; z-index: 1; inset: 0; background: linear-gradient(color-mix(in srgb, var(--_liq) 60%, #fff) 26%, var(--_liq) 42% 60%, color-mix(in srgb, var(--_liq) 66%, #fff) 76%); mix-blend-mode: lighten; }}
.~__well::after {{ content: ""; position: absolute; z-index: 2; inset: 0; border-radius: inherit; box-shadow: inset 0 3px 7px rgb(16 24 40 / .24), inset 0 0 0 1px rgb(16 24 40 / .1); background: rgb(16 24 40 / .05); }}
@keyframes ~-left {{ 0%, 100% {{ translate: -52px 0; }} 50% {{ translate: 6px 0; }} }}
@keyframes ~-right {{ 0%, 100% {{ translate: 52px 0; }} 50% {{ translate: -6px 0; }} }}
@keyframes ~-mid {{ 0%, 100% {{ scale: .8; }} 50% {{ scale: 1.15; }} }}
@media (prefers-reduced-motion: reduce) {{ .~__drop:nth-child(n) {{ animation: none; }} .~__drop:nth-child(1) {{ translate: -34px 0; }} .~__drop:nth-child(2) {{ translate: 34px 0; }} }}
@media (forced-colors: active) {{ .~__well {{ forced-color-adjust: none; outline: 1px solid CanvasText; }} }}''', b)
    return _style("liquid-merge", "Liquid merge", ["liquid", "drops", "merge", "wait"], html, css,
                  "Three drops run together and part again, joined by a real neck of liquid (blurred dots under a hard contrast, tinted on top). For a wait of a few seconds; say what is happening in the line below it.")


# ------------------------------------------------------------------ card

CARD_EDGE = "M38 11C42.4 10.4 47.1 11 51.6 11C56.1 11 60.6 11 65.2 10.9C69.7 10.8 74.2 10.7 78.7 10.4C83.3 10.1 87.8 9.6 92.3 9.1C96.8 8.6 101.4 7.7 105.9 7.2C110.4 6.7 114.9 6.1 119.5 6C124 5.9 128.5 6.3 133 6.8C137.6 7.2 142.1 8.1 146.6 8.7C151.2 9.2 155.7 9.8 160.2 10.2C164.7 10.5 169.3 10.7 173.8 10.8C178.3 10.9 182.8 10.9 187.4 11C191.9 11 196.4 11 200.9 11C205.5 11 210 11 214.5 11C219 11 223.6 11 228.1 11C232.6 11 237.2 11 241.7 11C246.2 11 250.7 11 255.3 11C259.8 11 264.3 11 268.8 11C273.4 11 277.9 11 282.4 11C286.9 11 291.5 10.8 296 11C300.5 11.2 305.3 10.7 309.5 12.1C313.6 13.4 318 15.8 321.1 18.9C324.1 21.9 326.6 26.2 327.9 30.4C329.2 34.6 328.8 39.4 329 43.9C329.2 48.4 329 52.9 329 57.5C329 62 329 66.5 329 71C329 75.6 329 80.1 329 84.6C329.1 89.2 329.1 93.7 329.3 98.2C329.5 102.7 329.8 107.3 330.4 111.8C331 116.3 332.1 120.8 332.9 125.4C333.6 129.9 334.7 134.4 334.9 138.9C335.1 143.5 334.7 148 334.1 152.5C333.5 157 332.2 161.6 331.5 166.1C330.7 170.6 330.7 175.3 329.6 179.7C328.5 184.1 327.3 188.9 324.9 192.5C322.5 196.2 318.8 199.6 315 201.7C311.2 203.7 306.4 204.4 302 205C297.6 205.6 292.9 205 288.4 205C283.9 205 279.4 205 274.8 205.1C270.3 205.2 265.8 205.2 261.3 205.4C256.7 205.6 252.2 205.9 247.7 206.4C243.2 207 238.6 207.8 234.1 208.6C229.6 209.4 225.1 210.6 220.5 211.3C216 212 211.5 212.8 207 212.9C202.4 213.1 197.9 212.7 193.4 212.2C188.8 211.6 184.3 210.5 179.8 209.7C175.3 208.8 170.7 207.8 166.2 207.2C161.7 206.5 157.2 206 152.6 205.9C148.1 205.8 143.6 205.9 139.1 206.5C134.5 207 130 208.5 125.5 209C121 209.6 116.4 210.1 111.9 209.8C107.4 209.5 102.8 207.9 98.3 207.2C93.8 206.4 89.3 205.7 84.7 205.4C80.2 205 75.7 205.1 71.2 205C66.6 205 62.1 205 57.6 205C53.1 205 48.5 205.2 44 205C39.5 204.8 34.7 205.3 30.5 203.9C26.4 202.6 22 200.2 18.9 197.1C15.9 194.1 13.4 189.8 12.1 185.6C10.8 181.4 11.2 176.6 11 172.1C10.8 167.6 11 163.1 11 158.5C11 154 11 149.5 11 145C11 140.4 11 135.9 10.9 131.4C10.9 126.8 10.8 122.3 10.5 117.8C10.2 113.3 9.7 108.7 9.2 104.2C8.6 99.7 7.7 95.2 7.3 90.6C7 86.1 7 81.6 7.3 77.1C7.6 72.5 8.5 68 9.1 63.5C9.6 59 10.2 54.4 10.5 49.9C10.8 45.4 10.2 40.7 11 36.3C11.8 31.9 12.9 27.2 15.2 23.5C17.5 19.9 21.2 16.4 25 14.3C28.8 12.3 33.6 11.6 38 11Z"
CARD_FLOW = "M38 11C42.4 10.4 47.1 11 51.6 11C56.1 11 60.6 11 65.2 11C69.7 11 74.2 11 78.7 11C83.3 11 87.8 11 92.3 11C96.8 11 101.4 11 105.9 11C110.4 11 114.9 11 119.5 11C124 11 128.5 11 133 11C137.6 11 142.1 11 146.6 10.9C151.2 10.8 155.7 10.7 160.2 10.4C164.7 10 169.3 9.6 173.8 9C178.3 8.3 182.8 7.3 187.4 6.7C191.9 6 196.4 5.2 200.9 5.1C205.5 4.9 210 5.2 214.5 5.7C219 6.2 223.6 7.2 228.1 7.9C232.6 8.6 237.2 9.4 241.7 9.8C246.2 10.3 250.7 10.5 255.3 10.7C259.8 10.9 264.3 10.9 268.8 11C273.4 11 277.9 11 282.4 11C286.9 11 291.5 10.8 296 11C300.5 11.2 305.3 10.7 309.5 12.1C313.6 13.4 318 15.8 321.1 18.9C324.1 21.9 326.6 26.2 327.9 30.4C329.3 34.6 328.8 39.4 329.2 43.9C329.5 48.4 329.4 52.9 330 57.5C330.5 62 331.4 66.5 332.2 71C333.1 75.6 334.6 80.1 335.2 84.6C335.8 89.2 336.1 93.7 335.7 98.2C335.4 102.7 334 107.3 333.1 111.8C332.2 116.3 331.1 120.8 330.4 125.4C329.8 129.9 329.5 134.4 329.3 138.9C329 143.5 329.1 148 329 152.5C329 157 329 161.6 329 166.1C329 170.6 329.6 175.3 328.9 179.7C328.2 184.1 327.1 188.8 324.8 192.5C322.5 196.1 318.8 199.6 315 201.7C311.2 203.7 306.4 204.4 302 205C297.6 205.6 292.9 205 288.4 205C283.9 205 279.4 205 274.8 205C270.3 205.1 265.8 205 261.3 205.2C256.7 205.5 252.2 206 247.7 206.6C243.2 207.1 238.6 208.4 234.1 208.7C229.6 209 225.1 208.8 220.5 208.5C216 208.1 211.5 206.9 207 206.6C202.4 206.3 197.9 206.3 193.4 206.7C188.8 207 184.3 207.9 179.8 208.7C175.3 209.5 170.7 210.7 166.2 211.4C161.7 212.1 157.2 212.8 152.6 213C148.1 213.1 143.6 212.7 139.1 212.1C134.5 211.5 130 210.4 125.5 209.5C121 208.7 116.4 207.7 111.9 207.1C107.4 206.4 102.8 206 98.3 205.7C93.8 205.4 89.3 205.3 84.7 205.2C80.2 205.1 75.7 205.1 71.2 205C66.6 205 62.1 205 57.6 205C53.1 205 48.5 205.2 44 205C39.5 204.8 34.7 205.3 30.5 203.9C26.4 202.6 22 200.2 18.9 197.1C15.9 194.1 13.4 189.8 12.1 185.6C10.8 181.4 11.2 176.6 11 172.1C10.8 167.6 11 163.1 11 158.5C10.9 154 10.9 149.5 10.6 145C10.3 140.4 9.8 135.9 9.1 131.4C8.5 126.8 7.3 122.3 6.8 117.8C6.3 113.3 5.9 108.7 6.1 104.2C6.3 99.7 7.4 95.2 8.1 90.6C8.8 86.1 9.7 81.6 10.1 77.1C10.6 72.5 10.7 68 10.9 63.5C11 59 11 54.4 11 49.9C11 45.4 10.4 40.7 11.1 36.3C11.8 31.9 12.9 27.2 15.2 23.5C17.5 19.9 21.2 16.4 25 14.3C28.8 12.3 33.6 11.6 38 11Z"


def _card():
    b = "card-liquid"
    html = f'''<article class="{b}" aria-label="Harbor debit card, ending 9010">
  <svg class="{b}__skin" viewBox="0 0 340 216" preserveAspectRatio="none" aria-hidden="true"><path class="{b}__rim" d="{CARD_EDGE}"/><path class="{b}__fill" d="{CARD_EDGE}"/></svg>
  <p class="{b}__bank">Harbor</p>
  <p class="{b}__number"><span aria-hidden="true">•••• •••• ••••</span> 9010</p>
  <p class="{b}__row"><span>Maya Lind</span><span>08/29</span></p>
</article>'''
    css = _t(f'''
.~ {{ --_liq: $coral; position: relative; isolation: isolate; display: grid; grid-template-rows: 1fr auto auto; gap: 6px; box-sizing: border-box; width: 340px; max-width: 100%; min-height: 216px; padding: 34px 36px; color: #fff; font-size: 14px; line-height: 20px; }}
.~__skin {{ position: absolute; z-index: -1; inset: 0; width: 100%; height: 100%; overflow: visible; filter: drop-shadow(0 12px 12px rgb(16 24 40 / .28)); }}
.~__rim, .~__fill {{ transition: d .9s $soft; }}
.~__rim {{ fill: color-mix(in srgb, var(--_liq) 58%, #fff); }}
.~__fill {{ fill: var(--_liq); filter: blur(3.5px); transform: scale(.979, .966); transform-origin: 50% 50%; }}
.~:hover :is(.~__rim, .~__fill) {{ d: path("{CARD_FLOW}"); }}
.~::before {{ content: ""; position: absolute; left: 34px; top: 17px; width: 40px; height: 9px; border-radius: 50%; background: radial-gradient(closest-side, $glint); rotate: -4deg; }}
.~::after {{ content: ""; position: absolute; left: 82px; top: 17px; width: 8px; height: 5px; border-radius: 50%; background: radial-gradient(closest-side, $glint); }}
.~__bank, .~__number, .~__row {{ margin: 0; background: var(--_liq); }}
.~__bank {{ font-size: 18px; font-weight: 650; line-height: 24px; letter-spacing: -.01em; }}
.~__number {{ font-size: 18px; font-weight: 600; line-height: 26px; letter-spacing: .06em; font-variant-numeric: tabular-nums; white-space: nowrap; }}
.~__row {{ display: flex; justify-content: space-between; gap: 16px; font-weight: 500; }}
@media (prefers-reduced-motion: reduce) {{ .~__rim, .~__fill {{ transition: none; }} .~:hover :is(.~__rim, .~__fill) {{ d: path("{CARD_EDGE}"); }} }}
@media (forced-colors: active) {{ .~ {{ border: 1px solid CanvasText; border-radius: 26px; color: CanvasText; }} .~__skin, .~::before, .~::after {{ display: none; }} }}''', b)
    return _style("liquid", "Liquid", ["liquid", "payment", "bank", "glossy"], html, css,
                  "A bank card that hasn't quite set: its edge swells, and the swells travel along it when you point at it. The words sit still. Show only the last four digits; --_liq recolours the whole card, and needs 4.5:1 with white.")


# ------------------------------------------------------------------ stat

def _spend():
    b = "stat-liquid-spend"
    # name, amount, share of the box: centre x, centre y, size (percent of the width)
    rows = [("Payroll", "$48k", 31.4, 61.7, 62.8), ("Rent", "$22k", 78.8, 37.4, 42.5), ("Software", "$14k", 76.1, 80.5, 33.9), ("Travel", "$9k", 50.4, 15.7, 27.2), ("Food", "$6k", 26.5, 13.9, 22.2)]
    html = f'<figure class="{b}">\n  <figcaption class="{b}__head"><span class="{b}__name">Spent in March</span><span class="{b}__total">$99k</span></figcaption>\n  <ul class="{b}__pool">\n' + "".join(
        f'    <li class="{b}__drop" style="--_x: {x}; --_y: {y}; --_s: {s}"><span class="{b}__amount">{a}</span><span class="{b}__label">{n}</span></li>\n' for n, a, x, y, s in rows) + "  </ul>\n</figure>"
    css = _t(f'''
.~ {{ --_liq: $sea; display: grid; gap: 12px; box-sizing: border-box; width: 300px; max-width: 100%; margin: 0; color: $fg; font-size: 13px; line-height: 16px; }}
.~__head {{ display: grid; gap: 2px; }}
.~__name {{ color: $muted; font-size: 14px; line-height: 20px; }}
.~__total {{ color: $fg; font-size: 32px; font-weight: 600; line-height: 38px; letter-spacing: -.03em; }}
.~__pool {{ container-type: inline-size; position: relative; aspect-ratio: 1.153; margin: 0; padding: 0; list-style: none; }}
.~__drop {{ position: absolute; left: calc(var(--_x) * 1%); top: calc(var(--_y) * 1%); display: grid; align-content: center; justify-items: center; width: calc(var(--_s) * 1%); aspect-ratio: 1; translate: -50% -50%; border-radius: 50%; background: radial-gradient(14% 7% at 33% 11%, $glint), $shade; box-shadow: $body, $cast; color: #fff; animation: ~-form .7s $soft backwards; transition: scale .5s $spring; }}
.~__drop:hover {{ scale: 1.05; }}
.~__drop:nth-child(2) {{ animation-delay: .06s; }}
.~__drop:nth-child(3) {{ animation-delay: .12s; }}
.~__drop:nth-child(4) {{ animation-delay: .18s; }}
.~__drop:nth-child(5) {{ animation-delay: .24s; }}
.~__amount {{ font-size: max(15px, calc(var(--_s) * .24cqw)); font-weight: 700; line-height: 1.15; letter-spacing: -.02em; font-variant-numeric: tabular-nums; }}
.~__label {{ font-size: 12px; font-weight: 500; }}
@keyframes ~-form {{ from {{ scale: 0; }} }}
@media (prefers-reduced-motion: reduce) {{ .~__drop {{ animation: none; transition: none; }} .~__drop:hover {{ scale: none; }} }}
@media (forced-colors: active) {{ .~__drop {{ border: 1px solid CanvasText; }} }}''', b)
    return _style("liquid-spend", "Liquid spend", ["liquid", "drops", "breakdown", "spend"], html, css,
                  "Where the money went, as drops sized by share: read the big ones first. A real list in order of size. Keep each area in proportion (--_s follows the square root of the amount), and fold anything under 5% into Other.")


CREATIVE = {
    "meter": [_battery()],
    "slider": [_slider(), _dial()],
    "toggle": [_toggle()],
    "button": [_splash()],
    "segmented": [_segmented()],
    "chart": [_bars()],
    "loader": [_merge()],
    "card": [_card()],
    "stat": [_spend()],
}
