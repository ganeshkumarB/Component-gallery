"""Tactile set, buttons: eight looks about light, liquid and touch (release 0.48.0).

Drip, Rainbow, Crystal, Gel, Docked icons, Horizon, Hold ring and Ask. The ideas come from references the owner picked; the
drawing, colours and code are the gallery's own. Same rules as the other creative sets: a real control with a
:focus-visible ring, a disabled state, forced-colors and prefers-reduced-motion rules, a pinned fill and ink where the
look has its own colour (rule R1), and nothing that moves at rest. Seven are CSS only; Hold ring takes its two states from
your script, the way Hold to confirm does."""
import importlib.util as _u
from pathlib import Path as _P

_s = _u.spec_from_file_location("_button_visual", _P(__file__).with_name("_button_visual.py"))
_v = _u.module_from_spec(_s)
_s.loader.exec_module(_v)
_base, _svg, EASE, INK, PAPER, ARROW = _v._base, _v._svg, _v.EASE, _v.INK, _v.PAPER, _v.ARROW

SPRING = "cubic-bezier(.34, 1.56, .64, 1)"


def _done(sid, name, tags, html, css, note):
    return dict(id=sid, name=name, family="Creative", tags=["tactile", *tags], html=html, css=css, note=note)


def _drip():
    b = "btn-drip"
    drop = "M0 0C9 0 10 5 10 13V25a4 4 0 0 0 8 0V13C18 5 19 0 28 0Z"
    runs = "".join(f'<svg class="{b}__run" width="28" height="30" viewBox="0 0 28 30" preserveAspectRatio="none"><path d="{drop}"/></svg>' for _ in range(3))
    html = f'<button class="{b}" type="button"><span class="{b}__goo" aria-hidden="true">{runs}</span>Start collecting</button>'
    css = f'''{_base(b, "min-height: 48px; padding-inline: 26px; border-radius: 14px; background: #d4f54a; color: #14180a;")}
.{b}__goo {{ position: absolute; inset-inline: 14px; top: calc(100% - 1px); height: 30px; pointer-events: none; }}
.{b}__run {{ position: absolute; top: 0; fill: #d4f54a; transform-origin: 50% 0; scale: 1 0; transition: scale .45s {EASE}; }}
.{b}__run:nth-child(1) {{ inset-inline-start: 6%; }}
.{b}__run:nth-child(2) {{ inset-inline-start: 34%; }}
.{b}__run:nth-child(3) {{ inset-inline-start: 72%; }}
.{b}__goo::after {{ content: ""; position: absolute; top: 24px; inset-inline-start: calc(34% + 11px); width: 6px; height: 8px; border-radius: 50% 50% 50% 50% / 62% 62% 38% 38%; background: #d4f54a; opacity: 0; }}
.{b}:hover:not(:disabled) .{b}__run:nth-child(1) {{ scale: .8 .5; transition-delay: .12s; }}
.{b}:hover:not(:disabled) .{b}__run:nth-child(2) {{ scale: 1 .95; }}
.{b}:hover:not(:disabled) .{b}__run:nth-child(3) {{ scale: .7 .36; transition-delay: .2s; }}
.{b}:hover:not(:disabled) .{b}__goo::after {{ animation: {b}-fall .7s .4s cubic-bezier(.5, 0, .9, .6) 1; }}
.{b}:active:not(:disabled) .{b}__run:nth-child(n) {{ scale: 1.2 .18; transition-duration: .15s; transition-delay: 0s; }}
@keyframes {b}-fall {{ 0% {{ opacity: 1; translate: 0 0; }} 80% {{ opacity: 1; }} 100% {{ opacity: 0; translate: 0 26px; }} }}
@media (forced-colors: active) {{ .{b} {{ border: 1px solid ButtonText; }} .{b}__goo {{ display: none; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__run {{ transition: none; }} .{b}:hover:not(:disabled) .{b}__goo::after {{ animation: none; }} }}'''
    return _done("drip", "Drip", ["liquid", "slime", "playful", "hover"], html, css,
                 "The button melts. Hovering lets three runs of colour slide off the bottom edge at their own pace, and one drop "
                 "falls away; pressing pulls them back up. The runs hang outside the button, so leave 32px free below it.")


def _rainbow():
    b = "btn-rainbow"
    html = f'<button class="{b}" type="button">Give today</button>'
    # hard bands on a strip seven buttons wide; the strip slides once and rests on the last one
    cols = ["#17131f", "#ff7466", "#ffa647", "#ffdc4a", "#62d98f", "#74baff", "#ff93d6"]
    n = len(cols)
    # the two bands it rests on run a hair wide, so the next colour never shows as a line at the edge
    at = [0, 100 / n + .3, *(i / n * 100 for i in range(2, n - 1)), (n - 1) / n * 100 - .3, 100]
    bands = ", ".join(f"{c} {at[i]:.4g}% {at[i + 1]:.4g}%" for i, c in enumerate(cols))
    css = f'''{_base(b, "min-height: 50px; padding-inline: 30px; border-radius: 999px; overflow: hidden; background: #17131f; color: #ffffff; font-size: 15px; font-weight: 700; transition: color .12s;")}
.{b}::before {{ content: ""; position: absolute; z-index: -1; inset-block: 0; left: 0; width: {n}00%; background: linear-gradient(90deg, {bands}); transition: translate .8s cubic-bezier(.6, 0, .2, 1); }}
.{b}:hover:not(:disabled) {{ color: #111318; transition-delay: .12s; }}
.{b}:hover:not(:disabled)::before {{ translate: {-(n - 1) / n * 100:.5g}% 0; }}
.{b}:active:not(:disabled) {{ scale: .97; }}
@media (forced-colors: active) {{ .{b} {{ border: 1px solid ButtonText; }} .{b}::before {{ display: none; }} .{b}:hover:not(:disabled) {{ color: ButtonText; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}, .{b}::before {{ transition: none; }} .{b}:active:not(:disabled) {{ scale: none; }} }}'''
    return _done("rainbow", "Rainbow", ["colour", "flat", "cause", "hover"], html, css,
                 "Almost black until you hover; then flat bands of red, orange, yellow, green and blue run through it and it "
                 "settles on pink. No gradient and no glow. The label turns dark as the first band arrives, and dark text passes on "
                 "every band.")


def _crystal():
    b = "btn-crystal"
    up = _svg('<path d="M7 18a4.5 4.5 0 0 1-.6-8.96A6 6 0 0 1 18 8.6 4.7 4.7 0 0 1 17.5 18"/>'
              f'<path class="{b}__up" d="M12 20v-8M9 14.5l3-3 3 3"/>', b + "__icon", 18)
    html = f'<button class="{b}" type="button"><span class="{b}__edge" aria-hidden="true"></span><span class="{b}__face">{up}Upload</span></button>'
    css = f'''{_base(b, "min-height: 50px; padding: 2.5px; border-radius: 999px; background: #dfe3e9; color: #1b1d22; box-shadow: 0 0 0 1px #aeb4bf, 0 1px 2px #1b1d2226, 0 10px 20px -10px #1b1d2259; transition: box-shadow .25s, scale .15s;")}
.{b}__edge {{ position: absolute; z-index: -1; inset: 0; border-radius: 999px; overflow: hidden; }}
.{b}__edge::before {{ content: ""; position: absolute; inset-inline: 0; top: 50%; aspect-ratio: 1; translate: 0 -50%; background: conic-gradient(from 70deg, #f4f6f8 0 8%, #23262e 15% 29%, #ff5a3c 32%, #ffd84a 34%, #36c6ff 36%, #f4f6f8 39% 58%, #23262e 65% 79%, #36c6ff 82%, #ffd84a 84%, #ff5a3c 86%, #f4f6f8 89%); transition: rotate 1.1s {EASE}; }}
.{b}__face {{ display: inline-flex; align-items: center; justify-content: center; gap: 9px; min-height: 45px; padding-inline: 23px 25px; border-radius: 999px; background: linear-gradient(#ffffff, #f1f3f6); color: #1b1d22; font-size: 15px; box-shadow: inset 0 -4px 7px -3px #c9ced7, inset 0 1px 0 #ffffff; transition: box-shadow .15s; }}
.{b}__icon {{ color: #4d525d; overflow: visible; }}
.{b}__up {{ transition: translate .3s {SPRING}; }}
.{b}:hover:not(:disabled) {{ box-shadow: 0 0 0 1px #9aa1ad, 0 2px 4px #1b1d2226, 0 14px 26px -10px #1b1d2266; }}
.{b}:hover:not(:disabled) .{b}__edge::before {{ rotate: 180deg; }}
.{b}:hover:not(:disabled) .{b}__up {{ translate: 0 -2.5px; }}
.{b}:active:not(:disabled) {{ scale: .98; box-shadow: 0 0 0 1px #9aa1ad, 0 1px 2px #1b1d2233; }}
.{b}:active:not(:disabled) .{b}__face {{ box-shadow: inset 0 2px 5px #b4bac5; }}
.{b}:active:not(:disabled) .{b}__up {{ translate: 0 0; }}
@media (forced-colors: active) {{ .{b} {{ border: 1px solid ButtonText; }} .{b}__edge {{ display: none; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}, .{b}__edge::before, .{b}__up, .{b}__face {{ transition: none; }} .{b}:hover:not(:disabled) .{b}__edge::before {{ rotate: none; }} .{b}:hover:not(:disabled) .{b}__up {{ translate: 0 0; }} .{b}:active:not(:disabled) {{ scale: none; }} }}'''
    return _done("crystal", "Crystal", ["glass", "refraction", "upload", "hover"], html, css,
                 "A polished piece of clear glass with nothing behind it. Its cut edge bends the light into black, white and two small "
                 "splits of colour; hovering turns that light halfway round the edge and lifts the arrow out of the cloud. The face "
                 "stays white, so the label is always dark on light.")


def _gel():
    b = "btn-gel"
    cam = (f'<svg class="{b}__icon" width="22" height="16" viewBox="0 0 22 16" fill="currentColor" aria-hidden="true"><rect width="14" height="16" rx="5"/>'
           f'<path class="{b}__lens" d="M16 6.2l4.2-2.6A1.2 1.2 0 0 1 22 4.7v6.6a1.2 1.2 0 0 1-1.8 1.1L16 9.8z"/></svg>')
    html = f'<button class="{b}" type="button">{cam}Meet</button>'
    css = f'''{_base(b, "min-height: 50px; padding-inline: 24px 26px; gap: 10px; border: 3px solid #ffffff; border-radius: 999px; background: #7fd6f7; color: #08323f; font-size: 15px; box-shadow: 0 0 0 1px #9ccfe2, 0 8px 18px -8px #2aa7d6; transition: scale .35s " + SPRING + ", box-shadow .25s;")}
.{b}::before {{ content: ""; position: absolute; z-index: -1; inset: 0; border-radius: inherit; background: radial-gradient(70% 60% at 50% 0, #d9f6ff, #d9f6ff00), radial-gradient(90% 70% at 50% 110%, #45bfea, #45bfea00); box-shadow: inset 0 0 8px #ffffffb3; }}
.{b}::after {{ content: ""; position: absolute; z-index: -1; inset-block-start: 4px; inset-inline-start: 18px; width: 34%; height: 9px; border-radius: 999px; background: linear-gradient(#ffffffe6, #ffffff26); transition: width .4s {EASE}; }}
.{b}__icon {{ overflow: visible; }}
.{b}__lens {{ transform-origin: 16px 8px; transition: scale .3s {SPRING}; }}
.{b}:hover:not(:disabled) {{ box-shadow: 0 0 0 1px #7fc3da, 0 12px 22px -8px #2aa7d6; }}
.{b}:hover:not(:disabled)::after {{ width: calc(100% - 36px); }}
.{b}:hover:not(:disabled) .{b}__lens {{ scale: 1.25; }}
.{b}:active:not(:disabled) {{ scale: 1.04 .92; transition-duration: .1s; }}
@media (forced-colors: active) {{ .{b} {{ border: 1px solid ButtonText; }} .{b}::before, .{b}::after {{ display: none; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}, .{b}::after, .{b}__lens {{ transition: none; }} .{b}:active:not(:disabled) {{ scale: none; }} }}'''
    return _done("gel", "Gel", ["soft", "gloss", "call", "squish"], html, css,
                 "A soft blue gel capsule in a white shell. The light on top stretches across it on hover and the camera leans in; "
                 "pressing squashes it and it springs back. The label is dark blue, because white on this blue would not be readable.")


def _docked():
    b = "btn-docked"
    cal = (f'<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
           f'<rect x="4" y="5" width="16" height="15" rx="3"/><path d="M8 3v4M16 3v4M4 10h16"/><path class="{b}__tick" d="M9 15l2.2 2.2L15.5 13" pathLength="1"/></svg>')
    html = (f'<button class="{b}" type="button"><span class="{b}__well">{cal}</span>Book a call'
            f'<span class="{b}__well {b}__well--go">{_svg("<path d=" + chr(34) + "M9 6l6 6-6 6" + chr(34) + "/>", b + "__go", 16)}</span></button>')
    css = f'''{_base(b, "min-height: 54px; padding-inline: 8px; gap: 14px; border-radius: 999px; background: #2445c9; color: #ffffff; font-size: 15px; box-shadow: inset 0 0 0 2px #1b37ad, inset 0 3px 0 -1px #6f8bff, 0 10px 20px -10px #2445c9;")}
.{b}::before {{ content: ""; position: absolute; z-index: -1; inset: 2px; border-radius: inherit; background: linear-gradient(#3558ea, #1f3cb4); }}
.{b}__well {{ display: inline-grid; place-items: center; width: 38px; height: 38px; border-radius: 50%; background: #2a4bd6; box-shadow: inset 0 1px 0 #7f99ff, 0 0 0 2px #1b37ad, 0 4px 6px #14298099; transition: translate .3s {SPRING}, box-shadow .15s; }}
.{b}__well--go {{ width: 32px; height: 32px; margin-inline-end: 3px; }}
.{b}__go:dir(rtl) {{ scale: -1 1; }}
.{b}__tick {{ stroke-dasharray: 1; stroke-dashoffset: 1; transition: stroke-dashoffset .35s {EASE}; }}
.{b}:hover:not(:disabled) .{b}__tick {{ stroke-dashoffset: 0; }}
.{b}:hover:not(:disabled) .{b}__well--go {{ translate: 3px 0; }}
.{b}:dir(rtl):hover:not(:disabled) .{b}__well--go {{ translate: -3px 0; }}
.{b}:active:not(:disabled) .{b}__well {{ box-shadow: inset 0 2px 4px #0f2170, 0 0 0 2px #1b37ad; }}
@media (forced-colors: active) {{ .{b} {{ border: 1px solid ButtonText; }} .{b}::before {{ display: none; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__well, .{b}__tick {{ transition: none; }} .{b}:hover:not(:disabled) .{b}__well--go {{ translate: none; }} }}'''
    return _done("docked", "Docked icons", ["icon", "booking", "depth", "hover"], html, css,
                 "Two round keys docked into one button: what it does on the left, that it goes somewhere on the right. Hovering "
                 "ticks the day in the calendar and slides the right key outwards; pressing pushes both keys in. The white label "
                 "passes contrast on every part of the blue.")


def _horizon():
    b = "btn-horizon"
    html = f'<button class="{b}" type="button"><span class="{b}__light" aria-hidden="true"></span>More yours<span class="{b}__caret" aria-hidden="true"></span></button>'
    css = f'''{_base(b, "min-height: 52px; padding-inline: 32px 28px; gap: 3px; border-radius: 999px; overflow: hidden; background: #05070c; color: #ffffff; font-size: 16px; box-shadow: inset 0 0 0 1px #3b4454;")}
.{b}__light {{ position: absolute; z-index: -1; inset-inline: -50%; bottom: 0; height: 100%; opacity: .6; translate: -14% 0; background: radial-gradient(13% 13% at 50% 100%, #ffffff, #ffffff00), radial-gradient(23% 34% at 50% 104%, #8fd0ff, #8fd0ff00), radial-gradient(40% 74% at 50% 112%, #1f5f9e, #1f5f9e00); transition: translate .9s {EASE}, opacity .5s; }}
.{b}__caret {{ width: 2px; height: 20px; border-radius: 2px; background: linear-gradient(#ffd7b0, #ffffff 45%, #8fd0ff); opacity: 0; }}
.{b}:hover:not(:disabled) .{b}__light {{ translate: 0 0; opacity: 1; }}
.{b}:hover:not(:disabled) .{b}__caret {{ opacity: 1; animation: {b}-blink .9s steps(1, end) 3; }}
.{b}:active:not(:disabled) .{b}__light {{ opacity: .7; translate: 0 6px; transition-duration: .12s; }}
@keyframes {b}-blink {{ 0% {{ opacity: 1; }} 50% {{ opacity: 0; }} }}
@media (forced-colors: active) {{ .{b} {{ border: 1px solid ButtonText; }} .{b}__light, .{b}__caret {{ display: none; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__light {{ transition: none; translate: 0 0; }} .{b}:hover:not(:disabled) .{b}__caret {{ animation: none; }} .{b}:active:not(:disabled) .{b}__light {{ translate: 0 0; }} }}'''
    return _done("horizon", "Horizon", ["dark", "glow", "sunrise", "hover"], html, css,
                 "Black glass with a sunrise along its lower edge. At rest the light is low and off to one side; hovering brings it to "
                 "the middle and up, and a text cursor blinks three times after the label. The bright part stays under the words, "
                 "never behind them.")


def _hold_ring():
    b = "btn-hold-ring"
    bin_ = f'<svg class="{b}__bin" width="22" height="22" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path class="{b}__lid" d="M9.5 3h5l1 1.5H19a1 1 0 0 1 0 2.5H5a1 1 0 0 1 0-2.5h3.500z"/><path d="M6 8.500h12l-.9 10.700A2 2 0 0 1 15.100 21H8.900a2 2 0 0 1-2-1.800z"/></svg>'
    html = (f'<button class="{b}" type="button" data-hold="1200"><span class="{b}__tip">Hold to delete</span>'
            f'<svg class="{b}__ring" viewBox="0 0 60 60" fill="none" aria-hidden="true"><circle cx="30" cy="30" r="28.5" pathLength="1"/></svg>'
            f'<span class="{b}__disc">{bin_}</span><span class="{b}__ok">{_svg("<path d=" + chr(34) + "M5 12.500l4.500 4.500L19 7.500" + chr(34) + "/>", "", 24)}<span class="{b}__said">Deleted</span></span></button>')
    css = f'''{_base(b, "width: 60px; min-height: 60px; padding: 0; border-radius: 50%; background: none; color: #ffffff; user-select: none; touch-action: none;")}
.{b}__disc, .{b}__ok {{ position: absolute; inset: 0; display: grid; place-items: center; border-radius: 50%; background: linear-gradient(#d93a2f, #b3211a); color: #ffffff; transition: scale .25s {EASE}; }}
.{b}__ok {{ visibility: hidden; }}
.{b}__said {{ position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }}
.{b}__ring {{ position: absolute; inset: 0; rotate: -90deg; }}
.{b}__ring circle {{ stroke: #c22a21; stroke-width: 3; stroke-dasharray: 1; stroke-dashoffset: 1; transition: stroke-dashoffset .2s; }}
.{b}__lid {{ transform-origin: 80% 30%; transition: rotate .25s {SPRING}, translate .25s {SPRING}; }}
.{b}__tip {{ position: absolute; z-index: 1; bottom: calc(100% + 12px); left: 50%; translate: -50% 4px; padding: 9px 12px; border-radius: 9px; background: #1a1d27; color: #ffffff; font-size: 13px; opacity: 0; pointer-events: none; transition: opacity .15s, translate .2s {EASE}; }}
.{b}__tip::after {{ content: ""; position: absolute; top: 100%; left: calc(50% - 6px); border: 6px solid #1a1d2700; border-top-color: #1a1d27; border-bottom: 0; }}
.{b}:hover:not(:disabled) .{b}__tip, .{b}:focus-visible .{b}__tip {{ opacity: 1; translate: -50% 0; }}
.{b}:hover:not(:disabled) .{b}__lid {{ rotate: 14deg; translate: 0 -1px; }}
.{b}:active:not(:disabled) .{b}__disc, .{b}[data-state="holding"] .{b}__disc {{ scale: .84; }}
.{b}[data-state="holding"] .{b}__ring circle {{ stroke-dashoffset: 0; transition: stroke-dashoffset 1.2s linear; }}
.{b}[data-state="done"] .{b}__ok {{ visibility: visible; }}
.{b}[data-state="done"] .{b}__tip, .{b}[data-state="done"] .{b}__disc {{ visibility: hidden; }}
@media (forced-colors: active) {{ .{b} {{ border: 1px solid ButtonText; color: ButtonText; }} .{b}__disc, .{b}__ok {{ color: ButtonText; }} .{b}__ring circle {{ stroke: Highlight; }} .{b}__tip {{ border: 1px solid ButtonText; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}__disc, .{b}__ok, .{b}__lid, .{b}__tip {{ transition: none; }} .{b}:hover:not(:disabled) .{b}__lid {{ rotate: none; translate: none; }} }}'''
    return dict(js=True, **_done("hold-ring", "Hold ring", ["destructive", "confirm", "press-and-hold", "icon"], html, css,
                 "A round delete button that has to be held. The label above it appears on hover and keyboard focus; holding draws a "
                 "ring around the button in 1.2 seconds, and letting go early cancels. Your script sets data-state=\"holding\" on "
                 "pointerdown or Space and Enter, then \"done\". Follow it with a message that offers Undo. Leave 48px free above it."))


def _ask():
    b = "btn-ask"
    star = f'<span class="{b}__star" aria-hidden="true"></span>'
    send = _svg('<path d="M12 19V5M6 11l6-6 6 6"/>', "", 16)
    html = (f'<div class="{b}"><label class="{b}__open">{star}<span class="{b}__word">Ask</span>'
            f'<input class="{b}__field" type="text" placeholder="Ask anything" autocomplete="off"></label>'
            f'<button class="{b}__send" type="button" aria-label="Send">{send}</button></div>')
    is_open = f".{b}:is(:focus-within)"
    kept = f".{b}:has(.{b}__field:not(:placeholder-shown))"

    def on(tail, rule):
        return f"{is_open}{tail}, {kept}{tail} {{ {rule} }}"
    css = f'''.{b} {{ position: relative; display: inline-flex; align-items: center; box-sizing: border-box; width: 108px; max-width: 100%; height: 50px; border-radius: 17px; background: linear-gradient(color-mix(in srgb, {INK} 3%, {PAPER}), color-mix(in srgb, {INK} 9%, {PAPER})); color: {INK}; font-size: 16px; font-weight: 600; line-height: 1.2; box-shadow: inset 0 0 0 1px color-mix(in srgb, {INK} 16%, transparent), inset 0 2px 1px -1px color-mix(in srgb, {PAPER} 80%, transparent), 0 6px 14px -8px color-mix(in srgb, #111318 55%, transparent); transition: width .45s {EASE}, border-radius .45s {EASE}, box-shadow .2s; }}
.{b}__open {{ position: relative; display: flex; align-items: center; gap: 11px; flex: 1; min-width: 0; height: 100%; padding-inline: 20px 0; cursor: pointer; -webkit-tap-highlight-color: transparent; }}
.{b}__star {{ flex: none; width: 24px; height: 24px; background: radial-gradient(circle at 50% 6%, #f2694c, #f2694c00 46%), radial-gradient(circle at 4% 54%, #f7c23c, #f7c23c00 46%), #3f86f0; clip-path: path("M12 0C12.800 7.200 16.800 11.200 24 12C16.800 12.800 12.800 16.800 12 24C11.200 16.800 7.200 12.800 0 12C7.200 11.200 11.200 7.200 12 0Z"); transition: rotate .6s {EASE}, scale .3s {SPRING}; }}
.{b}__word {{ white-space: nowrap; transition: opacity .15s; }}
.{b}__field {{ position: absolute; inset-block: 0; inset-inline: 54px 0; box-sizing: border-box; min-width: 0; width: calc(100% - 54px); margin: 0; padding: 0; border: 0; background: none; color: inherit; font: inherit; font-weight: 500; opacity: 0; outline: 0; cursor: pointer; transition: opacity .2s; }}
.{b}__field::placeholder {{ color: var(--muted, #666e7b); opacity: 1; }}
.{b}__send {{ flex: none; display: grid; place-items: center; width: 0; height: 36px; margin: 0; padding: 0; border: 0; border-radius: 12px; background: {INK}; color: {PAPER}; cursor: pointer; visibility: hidden; scale: .6; transition: scale .3s {SPRING}; }}
.{b}:hover {{ box-shadow: inset 0 0 0 1px color-mix(in srgb, {INK} 30%, transparent), inset 0 2px 1px -1px color-mix(in srgb, {PAPER} 80%, transparent), 0 8px 18px -8px #3f86f0; }}
.{b}:hover .{b}__star {{ rotate: 90deg; }}
.{b}:active .{b}__star {{ scale: .82; }}
{on("", "width: 288px; border-radius: 25px;")}
{on(f" .{b}__word", "opacity: 0;")}
{on(f" .{b}__field", "opacity: 1; cursor: text;")}
{on(f" .{b}__send", "visibility: visible; width: 36px; margin-inline: 7px; border-radius: 50%; scale: 1;")}
.{b}:has(.{b}__field:focus-visible) {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.{b}__send:hover {{ background: var(--fg-hover, #2a2d36); }}
.{b}__send:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}
.{b}:has(.{b}__field:disabled) {{ opacity: .45; }}
.{b}__field:disabled {{ cursor: not-allowed; }}
@media (forced-colors: active) {{ .{b} {{ border: 1px solid ButtonText; }} .{b}__star {{ forced-color-adjust: none; }} .{b}__send {{ border: 1px solid ButtonText; }} }}
@media (prefers-reduced-motion: reduce) {{ .{b}, .{b}__star, .{b}__word, .{b}__field, .{b}__send {{ transition: none; }} .{b}:hover .{b}__star {{ rotate: none; }} .{b}:active .{b}__star {{ scale: none; }} }}'''
    css = css.replace(":is(:focus-within)", ":focus-within")
    return _done("ask", "Ask", ["ai", "prompt", "expand", "field"], html, css,
                 "A button that opens into a prompt. It looks like a button at first; click it, or reach it with Tab, and it grows into a "
                 "text field with a Send button, and stays open while there is text in it. It is a labelled text field underneath, so "
                 "it needs no script to open. Wrap it in your form and make Send its submit button. Give it 288px of room.")


TACTILE = [_drip(), _rainbow(), _crystal(), _gel(), _docked(), _horizon(), _hold_ring(), _ask()]
