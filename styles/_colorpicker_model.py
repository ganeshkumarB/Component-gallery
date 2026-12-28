"""Colour pickers, covered end to end: one anatomy (a labelled field with a swatch button and the value as text, and
a panel with a saturation and brightness area, hue and opacity sliders, a format switch, presets, recently used
colours, an eyedropper and a contrast hint), six looks, three formats, every state and the edge cases real product
screens hit. Rendered by render() here and, in the browser, by src/assets/js/render-colorpicker.js (a line-for-line
port; tools/check.py compares the two).

Anatomy:  <div class="color-{look}[ --empty][ --sheet]" [dir] [lang] data-ug="colorpicker" data-names style="--_hue …">
            <label __label for>Brand colour</label>
            <div __control>
              <input __native type="color" aria-label>       the picker without the script (hidden once it runs)
              <button __trigger aria-haspopup="dialog" aria-expanded aria-controls> <span __swatch> </button>
              <input __field type="text" dir="ltr" aria-describedby data-invalid>   always takes typing and paste
            </div>
            <p __msg>the hint, or the error</p>
            <div __pop role="dialog" aria-labelledby="{label}" [hidden]>
              <div __area role="slider" tabindex="0" aria-roledescription="2D slider" aria-valuenow aria-valuetext>
                <span __thumb> </div>
              <label __range><span>Hue</span><input __hue type="range" aria-valuetext></label>
              [<label __range><span>Opacity</span><input __alpha type="range" aria-valuetext></label>]
              <div __row> <div __formats role="group"> <button __opt data-format aria-pressed> × 3 </div>
                [<button __drop hidden>]  </div>               shown by the script only where window.EyeDropper exists
              [<div __set data-set="presets" role="group" aria-labelledby> <p __h> <div __chips>
                 <button __chip data-color aria-label="Ocean blue, #1E6FD9" aria-pressed tabindex> … </div></div>]
              [<div __set data-set="recent" …> … </div>]
              [<p __contrast data-grades> <span __ratio> <span __aa>Aa</span> <span data-text>4.9:1 on white, AA</span> … </p>]
            </div>
            <p __live role="status" data-text>                colorpicker.js says the colour here, once it settles
          </div>
The 2D area is one tab stop with role="slider": it is a single control with one thumb, so it should be one stop, and
no role describes two values. aria-valuenow carries the saturation (the horizontal axis), aria-valuetext names both
("Saturation 86%, brightness 85%") and aria-roledescription says it is two-dimensional. Every swatch is named with
its colour's name and value, never the hex alone. Colours come from INFO (computed here once) so the browser port
renders the same strings without doing colour maths.
"""
import html as _h
import math as _m
import re as _re

ERR = "var(--danger, #b42318)"
SVG = '<svg aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {"drop": '<path d="m14 7 3 3M5 19l1.5-1.5L15 9l-1-1-8.5 8.5z"/><path d="m16 4 4 4-2.5 2.5-4-4z"/>',
         "alert": '<circle cx="12" cy="12" r="9"/><path d="M12 8v4M12 16h.01"/>'}


def icon(name, size=16):
    return SVG.replace("{s}", str(size)).replace("{p}", ICONS[name])


# ------------------------------------------------------------------ colour maths (here only: INFO is passed to the port)
def _rgb(hx):
    return tuple(int(hx[i:i + 2], 16) for i in (0, 2, 4))


def _r(x):
    return int(x + 0.5)


def _hsv(r, g, b):
    mx, mn = max(r, g, b), min(r, g, b)
    d = mx - mn
    if d == 0:
        h = 0.0
    elif mx == r:
        h = 60 * (((g - b) / d) % 6)
    elif mx == g:
        h = 60 * ((b - r) / d + 2)
    else:
        h = 60 * ((r - g) / d + 4)
    return h, (d / mx * 100 if mx else 0.0), mx / 255 * 100


def _hsl(r, g, b):
    mx, mn = max(r, g, b) / 255, min(r, g, b) / 255
    l = (mx + mn) / 2
    d = mx - mn
    s = 0.0 if d == 0 else d / (1 - abs(2 * l - 1))
    return _hsv(r, g, b)[0], s * 100, l * 100


def _lin(c):
    c /= 255
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _lum(rgb):
    r, g, b = (_lin(x) for x in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _ratio(a, b):
    x, y = _lum(a), _lum(b)
    return (max(x, y) + 0.05) / (min(x, y) + 0.05)


def _over(rgb, a, bg):
    return tuple(c * a / 100 + k * (1 - a / 100) for c, k in zip(rgb, bg))


def hue_index(h):
    """The hue's family: red, orange, yellow, green, teal, blue, purple, pink (colorpicker.js uses the same bands)."""
    for i, top in enumerate((15, 45, 70, 160, 195, 255, 290, 345)):
        if h < top:
            return i
    return 0


def name_index(h, s, v):
    """A name for a colour that isn't a preset: the hue family, or grey (8), white (9), black (10)."""
    if v < 20:
        return 10
    if s < 12 and v > 90:
        return 9
    if s < 15:
        return 8
    return hue_index(h)


def _grade(r):
    return 0 if r >= 7 else 1 if r >= 4.5 else 2 if r >= 3 else 3


def _floor1(r):
    return f"{_m.floor(r * 10) / 10:.1f}"   # never round a ratio up into a pass


def info(hx):
    r, g, b = _rgb(hx)
    h, s, v = _hsv(r, g, b)
    hh, sl, ll = _hsl(r, g, b)
    on = "#ffffff" if _ratio((r, g, b), (255, 255, 255)) >= _ratio((r, g, b), (17, 19, 24)) else "#111318"
    return dict(hex="#" + hx.upper(), rgb=f"{r} {g} {b}", hsl=f"{_r(hh) % 360} {_r(sl)}% {_r(ll)}%", css=f"{r} {g} {b}",
                h=_r(h) % 360, s=_r(s), v=_r(v), hue=hue_index(_r(h) % 360), name=name_index(h, s, v), on=on)


def contrast(hx, a):
    rgb = _rgb(hx)
    w, k = _ratio(_over(rgb, a, (255, 255, 255)), (255, 255, 255)), _ratio(_over(rgb, a, (0, 0, 0)), (0, 0, 0))
    return dict(w=_floor1(w), wg=_grade(w), b=_floor1(k), bg=_grade(k))


def alpha_hex(a):
    return "%02X" % int(a * 255 / 100 + 0.5)


# ------------------------------------------------------------------ looks (the skin over the anatomy)
# vars: the look's sizes (field height, radii, swatch size, track thickness). rules: its own CSS, {c} = the look.
FOCUS = "outline: 2px solid var(--_fc); outline-offset: 2px;"
LOOKS = [
    dict(id="outline", name="Outline", family="Outline", vars="", rules=[
        ".{c}__control { border: 1px solid var(--muted, #666e7b); background: var(--bg, #fff); }",
        ".{c}__control:hover { border-color: var(--fg, #111318); }",
        ".{c}:has(.{c}__field:focus-visible) .{c}__control { border-color: var(--accent, #2f62e8); " + FOCUS + " }",
        ".{c}__pop { border: 1px solid var(--line, #e5e7eb); box-shadow: 0 12px 32px -8px rgba(16, 24, 40, .18), 0 2px 6px rgba(16, 24, 40, .05); }"],
     note="The reference picker: an outlined field with the swatch at its start and the value as text, and the panel on a raised card. Square-cornered swatches, round thumbs."),
    dict(id="soft", name="Soft", family="Filled", vars="--_sw: 26px; --_sr: 50%; --_ar: 12px; --_t: 14px; --_pr: 16px; --_cg: 4px;", rules=[
        ".{c}__control { border: 1px solid transparent; border-bottom-color: var(--muted, #666e7b); background: var(--bg-2, #f4f5f7); }",
        ".{c}__control:hover { border-bottom-color: var(--fg, #111318); }",
        ".{c}:has(.{c}__field:focus-visible) .{c}__control { border-color: var(--accent, #2f62e8); background: var(--bg, #fff); " + FOCUS + " }",
        ".{c}__trigger { border-radius: 50%; }",
        ".{c}__pop { box-shadow: 0 0 0 1px var(--line, #e5e7eb), 0 18px 40px -12px rgba(16, 24, 40, .25); }",
        ".{c}__formats { border-color: transparent; background: var(--bg-2, #f4f5f7); }"],
     note="A filled field and a soft panel with round swatches and thick tracks, for settings pages and onboarding. The field keeps a --muted baseline so its edge passes 3:1."),
    dict(id="studio", name="Studio", family="Dense", vars="--_h: 32px; --_fr: 4px; --_sr: 3px; --_ar: 4px; --_t: 8px; --_tr: 2px; --_pr: 6px; --_cg: 4px;", rules=[
        ".{c} { font-size: 13px; }",
        ".{c}__control { padding-inline-start: 3px; border: 1px solid var(--muted, #666e7b); background: var(--bg, #fff); }",
        ".{c}__control:hover { border-color: var(--fg, #111318); }",
        ".{c}:has(.{c}__field:focus-visible) .{c}__control { border-color: var(--accent, #2f62e8); " + FOCUS + " }",
        ".{c}__field, .{c}__opt { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; }",
        ".{c}__trigger { width: 26px; height: 26px; }",
        ".{c}__pop { --_pbg: #1c1e23; --_pfg: #f3f4f6; --_psub: #b4bac4; --_pline: #7a818c; --_phover: #2c3038; --_fc: #8ab4f8; --_edge: rgba(255, 255, 255, .3); gap: 8px; padding: 10px; border: 1px solid #3b4048; box-shadow: 0 10px 28px -6px rgba(0, 0, 0, .5); font-size: 12px; }"],
     note="A design tool's picker: a 32px field with a monospace value and a dark panel with thin tracks, the same in light and dark pages, for editors, dashboards and builders."),
    dict(id="underline", name="Underline", family="Editorial", vars="--_fr: 0px; --_sr: 0px; --_ar: 0px; --_t: 8px; --_tr: 0px; --_pr: 0px;", rules=[
        ".{c}__control { padding-inline: 0 4px; border-bottom: 1px solid var(--muted, #666e7b); }",
        ".{c}__control:hover { border-bottom-color: var(--fg, #111318); }",
        ".{c}:has(.{c}__field:focus-visible) .{c}__control { border-bottom-color: var(--accent, #2f62e8); " + FOCUS + " }",
        ".{c}:has(.{c}__field[readonly]) .{c}__control, .{c}:has(.{c}__field:disabled) .{c}__control { background: transparent; border-bottom: 1px dashed var(--muted, #666e7b); }",
        ".{c}__pop { border-top: 2px solid var(--fg, #111318); box-shadow: 0 14px 30px -10px rgba(16, 24, 40, .22); }",
        ".{c}__formats { border-width: 0 0 1px; }"],
     note="A single line and square swatches, for reports, documents and editorial screens where the picker should sit quietly in a form."),
    dict(id="pill", name="Pill", family="Rounded", vars="--_h: 44px; --_fr: 999px; --_sw: 26px; --_sr: 50%; --_ar: 16px; --_t: 14px; --_pr: 22px; --_cg: 4px;", rules=[
        ".{c}__control { padding-inline: 6px 18px; border: 1px solid var(--muted, #666e7b); background: var(--bg, #fff); }",
        ".{c}__control:hover { border-color: var(--fg, #111318); }",
        ".{c}:has(.{c}__field:focus-visible) .{c}__control { border-color: var(--accent, #2f62e8); " + FOCUS + " }",
        ".{c}__trigger { border-radius: 50%; }",
        ".{c}__pop { border: 1px solid var(--line, #e5e7eb); box-shadow: 0 16px 36px -12px rgba(16, 24, 40, .28); }"],
     note="A 44px pill with a round swatch and round everything in the panel: a touch-first picker for consumer settings, profiles and onboarding."),
    dict(id="brutalist", name="Brutalist", family="Playful", vars="--_fr: 0px; --_sr: 0px; --_ar: 0px; --_tr: 0px; --_pr: 0px; --_t: 14px; --_edge: var(--fg, #111318); --_pline: var(--fg, #111318);", rules=[
        ".{c}__control { border: 2px solid var(--fg, #111318); background: var(--bg, #fff); box-shadow: 3px 3px 0 var(--fg, #111318); }",
        ".{c}__control:hover { box-shadow: 4px 4px 0 var(--fg, #111318); }",
        ".{c}:has(.{c}__field:focus-visible) .{c}__control { " + FOCUS + " }",
        ".{c}__pop { --_pbg: color-mix(in srgb, var(--bg, #ffffff) 94%, #ffcd05); border: 2px solid var(--fg, #111318); box-shadow: 5px 5px 0 var(--fg, #111318); font-family: ui-monospace, monospace; }",
        ".{c}__formats, .{c}__drop { border-width: 2px; }"],
     note="Hard edges, a frame and a hard shadow, on a warm panel that follows the page's theme. For internal tools with a personality."),
]
FAMILIES = ["Outline", "Filled", "Dense", "Editorial", "Rounded", "Playful"]


def look_css(L):
    c = f"color-{L['id']}"
    thumb = "box-sizing: border-box; width: 18px; height: 18px; border: 2px solid #fff; border-radius: 50%; box-shadow: 0 0 0 1px rgba(17, 19, 24, .6), 0 1px 4px rgba(17, 19, 24, .4);"
    big = f".{c}[data-open] .{c}__opt, .{c}[data-open] .{c}__drop"
    lines = [
        f".{c} {{ --_k: var(--density, 1); --_h: 40px; --_fr: 10px; --_sw: 24px; --_sr: 6px; --_ar: 10px; --_t: 12px; --_tr: 999px; --_pr: 14px; --_cg: 6px; --_to: right; "
        f"--_pbg: var(--bg, #fff); --_pfg: var(--fg, #111318); --_psub: var(--muted, #666e7b); --_pline: var(--muted, #666e7b); --_phover: var(--bg-2, #f4f5f7); --_fc: var(--accent, #2f62e8); "
        f"--_edge: color-mix(in srgb, var(--fg, #111318) 32%, transparent); --_chk: repeating-conic-gradient(#d5d9df 0 25%, #fff 0 50%) 50% / 8px 8px; {L['vars']} "
        f"position: relative; display: inline-grid; gap: 6px; box-sizing: border-box; width: 264px; max-width: 100%; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}",
        f".{c}:dir(rtl) {{ --_to: left; }}",
        f".{c}__label {{ font-size: 13px; font-weight: 500; line-height: 18px; overflow-wrap: anywhere; }}",
        f".{c}__control {{ display: flex; align-items: center; gap: 8px; box-sizing: border-box; min-height: calc(var(--_h) * var(--_k)); padding-inline: 4px 12px; border-radius: var(--_fr); transition: border-color .15s, background-color .15s, box-shadow .15s; }}",
        f".{c}__field {{ flex: 1; box-sizing: border-box; width: 100%; min-width: 0; height: calc((var(--_h) - 4px) * var(--_k)); margin: 0; padding: 0; border: 0; background: transparent; color: inherit; font: inherit; font-variant-numeric: tabular-nums; }}",
        f".{c}__field:focus-visible {{ outline: none; }}",
        f".{c}:dir(rtl) .{c}__field {{ text-align: end; }}",
        f".{c}__field::placeholder {{ color: var(--muted, #666e7b); opacity: 1; }}",
        f".{c}__trigger, .{c}__native {{ flex: none; display: grid; place-items: center; box-sizing: border-box; width: 32px; height: 32px; margin: 0; padding: 0; border: 0; border-radius: max(0px, calc(var(--_fr) - 2px)); background: transparent; cursor: pointer; transition: background-color .15s; }}",
        f'.{c}__trigger:hover, .{c}__trigger[aria-expanded="true"] {{ background: var(--bg-2, #f4f5f7); }}',
        f".{c}__trigger:disabled, .{c}__native:disabled {{ cursor: not-allowed; }}",
        f".{c}__trigger:active, .{c}__chip:active, .{c}__opt:active, .{c}__drop:active {{ scale: .94; }}",
        f".{c}__trigger:focus-visible, .{c}__native:focus-visible, .{c}__area:focus-visible, .{c}__hue:focus-visible, .{c}__alpha:focus-visible, .{c}__opt:focus-visible, .{c}__drop:focus-visible {{ {FOCUS} }}",
        f".{c}__swatch, .{c}__chip {{ box-sizing: border-box; display: block; flex: none; width: var(--_sw); height: var(--_sw); border-radius: var(--_sr); background: linear-gradient(var(--_c), var(--_c)), var(--_chk); box-shadow: inset 0 0 0 1px var(--_edge); }}",
        f".{c}--empty .{c}__swatch {{ background: linear-gradient(to top right, transparent calc(50% - 1px), {ERR} 0 calc(50% + 1px), transparent 0), var(--bg, #fff); }}",
        f".{c}__msg {{ display: flex; gap: 6px; margin: 0; color: var(--muted, #666e7b); font-size: 12px; line-height: 16px; overflow-wrap: anywhere; }}",
        f".{c}__msg svg {{ flex: none; margin-top: 1px; }}",
        # error: a border, an icon and a message that says how to fix it (never colour alone)
        f'.{c}:has(.{c}__field[aria-invalid="true"]) .{c}__control {{ border-color: {ERR}; box-shadow: inset 0 0 0 1px {ERR}; }}',
        f'.{c}:has(.{c}__field[aria-invalid="true"]) .{c}__msg {{ color: color-mix(in srgb, {ERR} 72%, var(--fg, #111318)); font-weight: 500; }}',
        # disabled: unavailable for now; read-only: the colour and its value, with no picker
        f".{c}:has(.{c}__field:disabled) {{ color: var(--muted, #666e7b); }}",
        f".{c}:has(.{c}__field:disabled) .{c}__control, .{c}:has(.{c}__field[readonly]) .{c}__control {{ border-color: transparent; background: var(--bg-2, #f4f5f7); box-shadow: none; }}",
        f".{c}:has(.{c}__field:disabled) .{c}__control {{ opacity: .7; cursor: not-allowed; }}",
        f".{c}:has(.{c}__field[readonly]:focus-visible) .{c}__control {{ outline: 2px solid var(--muted, #666e7b); outline-offset: 2px; }}",
        # the panel: a popover under the field once the script opens it; drawn in the flow when the markup ships it open
        f".{c}__pop {{ position: absolute; top: calc(100% + 6px); inset-inline-start: 0; z-index: 20; box-sizing: border-box; display: grid; gap: calc(12px * var(--_k)); width: 100%; min-width: min(240px, 100%); max-width: calc(100vw - 16px); padding: calc(16px * var(--_k)); border-radius: var(--_pr); background: var(--_pbg); color: var(--_pfg); }}",
        f".{c}__pop[hidden], .{c}__drop[hidden], .{c}__contrast[hidden], .{c}__msg:empty, .{c}:not([data-ug-ready]) .{c}__trigger, .{c}:not([data-ug-ready]) .{c}__pop, .{c}[data-ug-ready] .{c}__native {{ display: none; }}",
        f".{c}:not([data-open]) .{c}__pop {{ position: relative; top: auto; }}",
        f".{c}__area {{ position: relative; height: calc(136px * var(--_k)); border-radius: var(--_ar); background: linear-gradient(to top, #000, transparent), linear-gradient(to var(--_to), #fff, hsl(var(--_hue, 0) 100% 50%)); box-shadow: inset 0 0 0 1px var(--_edge); cursor: crosshair; touch-action: none; }}",
        f".{c}__thumb {{ position: absolute; top: var(--_y, 100%); inset-inline-start: var(--_x, 0%); margin: -9px; background: var(--_o, transparent); pointer-events: none; {thumb} }}",
        f".{c}__range {{ display: grid; grid-template-columns: 5.5em minmax(0, 1fr); align-items: center; gap: 8px; color: var(--_psub); font-size: 12px; line-height: 16px; overflow-wrap: anywhere; }}",
        f".{c}__hue, .{c}__alpha {{ -webkit-appearance: none; appearance: none; box-sizing: border-box; width: 100%; height: var(--_t); margin: 0; border-radius: var(--_tr); background: linear-gradient(to var(--_to), #f00, #ff0, #0f0, #0ff, #00f, #f0f, #f00); box-shadow: inset 0 0 0 1px var(--_edge); cursor: pointer; }}",
        f".{c}__alpha {{ background: linear-gradient(to var(--_to), transparent, var(--_o, #000)), var(--_chk); }}",
        f".{c}__hue::-webkit-slider-thumb, .{c}__alpha::-webkit-slider-thumb {{ -webkit-appearance: none; appearance: none; background: transparent; {thumb} }}",
        f".{c}__hue::-moz-range-thumb, .{c}__alpha::-moz-range-thumb {{ background: transparent; {thumb} }}",
        f".{c}__row {{ display: flex; align-items: center; gap: 8px; }}",
        f".{c}__formats {{ display: flex; flex: 1; gap: 2px; padding: 2px; border: 1px solid var(--_pline); border-radius: var(--_fr); }}",
        f".{c}__opt {{ flex: 1; min-height: 28px; padding: 0 6px; border: 0; border-radius: max(0px, calc(var(--_fr) - 3px)); background: transparent; color: inherit; font: inherit; font-size: 12px; font-weight: 600; letter-spacing: .03em; cursor: pointer; transition: background-color .15s, color .15s; }}",
        f".{c}__opt:hover, .{c}__drop:hover {{ background: var(--_phover); }}",
        f'.{c}__opt[aria-pressed="true"] {{ background: var(--_pfg); color: var(--_pbg); }}',
        f".{c}__drop {{ flex: none; display: grid; place-items: center; box-sizing: border-box; width: 34px; height: 34px; padding: 0; border: 1px solid var(--_pline); border-radius: var(--_fr); background: transparent; color: inherit; cursor: pointer; }}",
        f".{c}__set {{ display: grid; gap: 8px; }}",
        f".{c}__h {{ margin: 0; color: var(--_psub); font-size: 12px; font-weight: 600; line-height: 16px; }}",
        f".{c}__chips {{ display: flex; flex-wrap: wrap; gap: var(--_cg); }}",
        f".{c}__chip {{ display: grid; place-items: center; margin: 0; padding: 0; border: 0; cursor: pointer; transition: scale .12s, box-shadow .12s; }}",
        f".{c}__chip:hover {{ scale: 1.1; }}",
        # the chosen swatch: a ring and a tick (in the ink that reads on that colour), never the colour alone
        f'.{c}__chip[aria-pressed="true"] {{ box-shadow: inset 0 0 0 1px var(--_edge), 0 0 0 2px var(--_pbg), 0 0 0 4px var(--_pfg); }}',
        f'.{c}__chip[aria-pressed="true"]::after {{ content: ""; box-sizing: border-box; width: 11px; height: 6px; margin-top: -3px; border: solid var(--_on, #fff); border-width: 0 0 2px 2px; rotate: -45deg; }}',
        f".{c}__chip:focus-visible {{ outline: 2px solid var(--_fc); outline-offset: 6px; }}",
        f".{c}__contrast {{ display: grid; gap: 4px; margin: 0; font-size: 12px; line-height: 16px; }}",
        f".{c}__ratio {{ display: flex; align-items: center; gap: 8px; }}",
        f".{c}__aa {{ flex: none; display: grid; place-items: center; width: 28px; height: 20px; border-radius: 6px; background: #fff; color: var(--_c, #111318); font-weight: 700; box-shadow: inset 0 0 0 1px rgba(17, 19, 24, .3); }}",
        f".{c}__ratio--dark .{c}__aa {{ background: #000; box-shadow: inset 0 0 0 1px rgba(255, 255, 255, .45); }}",
        f".{c}__live {{ position: absolute; inset-block-start: 0; inset-inline-start: 0; width: 1px; height: 1px; margin: 0; padding: 0; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }}",
        # phones: the panel as a bottom sheet with 44px targets (--sheet draws it in place, as the gallery shows it)
        f".{c}--sheet .{c}__pop {{ --_sw: 44px; --_cg: 8px; border-radius: 16px 16px 0 0; }}",
        f".{c}--sheet .{c}__opt {{ min-width: 0; min-height: 44px; }} .{c}--sheet .{c}__drop {{ min-width: 44px; min-height: 44px; }}",
        f"@media (max-width: 480px) {{ .{c}[data-open] .{c}__pop {{ position: fixed; inset: auto 0 0; z-index: 50; width: auto; min-width: 0; max-width: none; max-height: 85vh; overflow-y: auto; --_sw: 44px; --_cg: 8px; border-radius: 16px 16px 0 0; }} {big} {{ min-width: 44px; min-height: 44px; }} }}",
    ]
    lines += [x.replace("{c}", c) for x in L["rules"]]
    lines += [
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__control, .{c}__trigger, .{c}__chip, .{c}__opt {{ transition: none; }} .{c}__trigger:active, .{c}__chip:active, .{c}__opt:active, .{c}__drop:active, .{c}__chip:hover {{ scale: none; }} }}",
        # forced colours: the swatches, the area and the sliders keep their real colours with a CanvasText edge; the
        # chosen swatch gets a Highlight outline (and keeps its tick), the chosen format Highlight
        f"@media (forced-colors: active) {{ .{c}__control, .{c}__pop {{ border: 1px solid CanvasText; }} .{c}__swatch, .{c}__chip, .{c}__area, .{c}__hue, .{c}__alpha, .{c}__aa {{ forced-color-adjust: none; border: 1px solid CanvasText; }} "
        f'.{c}__chip[aria-pressed="true"] {{ outline: 2px solid Highlight; outline-offset: 2px; }} .{c}__chip:focus-visible, .{c}__area:focus-visible, .{c}__hue:focus-visible, .{c}__alpha:focus-visible {{ outline: 2px dashed CanvasText; outline-offset: 3px; }} '
        f'.{c}__opt[aria-pressed="true"] {{ forced-color-adjust: none; background: Highlight; color: HighlightText; }} }}',
    ]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
PRESETS = [["1e6fd9", "Ocean blue"], ["0e9384", "Teal"], ["2e7d32", "Forest green"], ["f5b800", "Sunflower"],
           ["f26b1d", "Tangerine"], ["c8332b", "Brick red"], ["9c3fc9", "Orchid"], ["475467", "Slate"]]
RECENT = [["1b2a4a", "Midnight"], ["ff6f61", "Coral"], ["7bd3b0", "Mint"], ["6e2c5e", "Plum"], ["d9c3a0", "Sand"]]
EXTRA = ["3a7bd5"]  # colours that appear only typed or picked in the edge cases
INFO = {hx: info(hx) for hx in [p[0] for p in PRESETS + RECENT] + EXTRA}
NONE = dict(hex="", rgb="", hsl="", css="", h=0, s=0, v=0, hue=0, name=0, on="#ffffff")
CONTRAST = {f"{hx}/{a}": contrast(hx, a) for hx in INFO for a in (100, 80)}

BASE = dict(
    label="Brand colour", hint="Type or paste a HEX, RGB or HSL value.",
    placeholders=dict(hex="#RRGGBB", rgb="rgb(R G B)", hsl="hsl(H S% L%)"),
    choose="Choose colour", area_label="Saturation and brightness", area_role="2D slider",
    area_text="Saturation {s}%, brightness {v}%", hue_label="Hue", hue_text="{h} degrees, {name}",
    alpha_label="Opacity", alpha_text="{a}% opacity", format_label="Format", formats=[["hex", "HEX"], ["rgb", "RGB"], ["hsl", "HSL"]],
    dropper_label="Pick a colour from the screen", presets_label="Presets", recent_label="Recently used",
    on_white="{r}:1 on white, {g}", on_black="{r}:1 on black, {g}", grades=["AAA", "AA", "AA large text", "Fails"], dec=".",
    live_text="{name}, {value}", invalid="{v} isn't a colour. Try #1E6FD9 or rgb(30 111 217).",
    names=["Red", "Orange", "Yellow", "Green", "Teal", "Blue", "Purple", "Pink", "Grey", "White", "Black"],
    preset_list=PRESETS, recent_list=RECENT,
    color="1e6fd9", alpha=100, fmt="hex", text=None, error="", open=False,
    show_alpha=False, show_presets=True, show_recent=True, show_contrast=True, show_dropper=True,
)


def esc(s):
    return _h.escape(str(s))


def _value(I, a, fmt):
    if fmt == "rgb":
        return "rgb(" + I["rgb"] + (f" / {a}%" if a < 100 else "") + ")"
    if fmt == "hsl":
        return "hsl(" + I["hsl"] + (f" / {a}%" if a < 100 else "") + ")"
    return I["hex"] + (alpha_hex(a) if a < 100 else "")


def _chips(c, m, uid, key, items, col, a):
    """One group of named swatches; the chosen one (or the first) holds the group's tab stop."""
    stop = next((i for i, p in enumerate(items) if p[0] == col and a == 100), 0)
    out = [f'    <div class="{c}__set" data-set="{key}" role="group" aria-labelledby="{uid}-{key}">',
           f'      <p class="{c}__h" id="{uid}-{key}">{esc(m[key + "_label"])}</p>',
           f'      <div class="{c}__chips">']
    for i, p in enumerate(items):
        I = INFO[p[0]]
        on = "true" if p[0] == col and a == 100 else "false"
        out.append(f'        <button class="{c}__chip" type="button" data-color="#{p[0]}" aria-label="{esc(p[1])}, {I["hex"]}" aria-pressed="{on}" '
                   f'tabindex="{0 if i == stop else -1}" style="--_c: #{p[0]}; --_on: {I["on"]}"></button>')
    out += ["      </div>", "    </div>"]
    return out


def render(look, m, uid="brand"):
    """HTML for one look in one state. m is BASE updated with the content, the panel controls, the state and the parts."""
    m = {**BASE, **m}
    c = f"color-{look['id']}"
    ro, off = bool(m.get("readonly")), bool(m.get("disabled"))
    opened = bool(m.get("open")) and not ro and not off
    col = m.get("color") or ""
    I = INFO[col] if col else NONE
    a = m["alpha"] if m.get("show_alpha") else 100
    fmt = m.get("fmt") or "hex"
    text = m["text"] if m.get("text") is not None else (_value(I, a, fmt) if col else "")
    err = m.get("error") or ""
    msg = err or m.get("hint") or ""
    mods = ("" if col else f" {c}--empty") + (f" {c}--sheet" if m.get("sheet") else "")
    attrs = [f'class="{c}{mods}"']
    if m.get("lang"):
        attrs.append(f'lang="{m["lang"]}"')
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    if not m.get("nojs"):
        attrs.append('data-ug="colorpicker"')
    attrs.append(f'data-names="{esc("|".join(m["names"]))}"')
    style = f"--_hue: {I['h']}; --_x: {I['s']}%; --_y: {100 - I['v']}%"
    if col:
        style += f"; --_o: #{col}; --_c: " + (f"rgb({I['css']} / {a}%)" if a < 100 else f"#{col}")
    attrs.append(f'style="{style}"')
    out = [f'<div {" ".join(attrs)}>',
           f'  <label class="{c}__label" id="{uid}-label" for="{uid}">{esc(m["label"])}</label>',
           f'  <div class="{c}__control">']
    dis = " disabled" if off else ""
    if ro:
        out.append(f'    <span class="{c}__swatch"></span>')
    else:
        val = f' value="#{col}"' if col else ""
        out.append(f'    <input class="{c}__native" type="color"{val} aria-label="{esc(m["choose"])}"{dis}>')
        out.append(f'    <button class="{c}__trigger" type="button" aria-label="{esc(m["choose"])}" aria-haspopup="dialog" '
                   f'aria-expanded="{"true" if opened else "false"}" aria-controls="{uid}-pop"{dis}><span class="{c}__swatch"></span></button>')
    f = [f'class="{c}__field"', f'id="{uid}"', 'type="text"', 'dir="ltr"']
    if text:
        f.append(f'value="{esc(text)}"')
    f += [f'placeholder="{esc(m["placeholders"][fmt])}"', 'spellcheck="false"', 'autocomplete="off"', 'autocapitalize="off"',
          f'aria-describedby="{uid}-msg"', f'data-invalid="{esc(m["invalid"])}"']
    if err:
        f.append('aria-invalid="true"')
    if off:
        f.append("disabled")
    if ro:
        f.append("readonly")
    out.append(f'    <input {" ".join(f)}>')
    out.append("  </div>")
    out.append(f'  <p class="{c}__msg" id="{uid}-msg">{icon("alert", 14) if err else ""}{esc(msg)}</p>')
    if not ro:
        out += _panel(c, m, uid, I, col, a, fmt, opened)
    out.append(f'  <p class="{c}__live" role="status" data-text="{esc(m["live_text"])}"></p>')
    out.append("</div>")
    return "\n".join(out)


def _panel(c, m, uid, I, col, a, fmt, opened):
    area = m["area_text"].replace("{s}", str(I["s"])).replace("{v}", str(I["v"]))
    hue = m["hue_text"].replace("{h}", str(I["h"])).replace("{name}", m["names"][I["hue"]])
    out = [f'  <div class="{c}__pop" role="dialog" id="{uid}-pop" aria-labelledby="{uid}-label"{"" if opened else " hidden"}>',
           f'    <div class="{c}__area" role="slider" tabindex="0" aria-label="{esc(m["area_label"])}" aria-roledescription="{esc(m["area_role"])}" '
           f'aria-valuemin="0" aria-valuemax="100" aria-valuenow="{I["s"]}" aria-valuetext="{esc(area)}" data-text="{esc(m["area_text"])}"><span class="{c}__thumb"></span></div>',
           f'    <label class="{c}__range"><span>{esc(m["hue_label"])}</span><input class="{c}__hue" type="range" min="0" max="360" value="{I["h"]}" '
           f'aria-valuetext="{esc(hue)}" data-text="{esc(m["hue_text"])}"></label>']
    if m.get("show_alpha"):
        out.append(f'    <label class="{c}__range"><span>{esc(m["alpha_label"])}</span><input class="{c}__alpha" type="range" min="0" max="100" value="{a}" '
                   f'aria-valuetext="{esc(m["alpha_text"].replace("{a}", str(a)))}" data-text="{esc(m["alpha_text"])}"></label>')
    opts = "".join(f'<button class="{c}__opt" type="button" data-format="{k}" aria-pressed="{"true" if k == fmt else "false"}">{esc(t)}</button>' for k, t in m["formats"])
    out.append(f'    <div class="{c}__row">')
    out.append(f'      <div class="{c}__formats" role="group" aria-label="{esc(m["format_label"])}">{opts}</div>')
    if m.get("show_dropper"):
        out.append(f'      <button class="{c}__drop" type="button" aria-label="{esc(m["dropper_label"])}" hidden>{icon("drop", 18)}</button>')
    out.append("    </div>")
    if m.get("show_presets"):
        out += _chips(c, m, uid, "presets", m["preset_list"], col, a)
    if m.get("show_recent"):
        out += _chips(c, m, uid, "recent", m["recent_list"], col, a)
    if m.get("show_contrast"):
        k = CONTRAST[f"{col}/{a}"] if col else dict(w="", wg=3, b="", bg=3)
        def line(key, r, g):
            return m[key].replace("{r}", r.replace(".", m["dec"])).replace("{g}", m["grades"][g]) if col else ""
        out.append(f'    <p class="{c}__contrast" data-grades="{esc("|".join(m["grades"]))}"{"" if col else " hidden"}>'
                   f'<span class="{c}__ratio"><span class="{c}__aa" aria-hidden="true">Aa</span><span data-text="{esc(m["on_white"])}">{esc(line("on_white", k["w"], k["wg"]))}</span></span>'
                   f'<span class="{c}__ratio {c}__ratio--dark"><span class="{c}__aa" aria-hidden="true">Aa</span><span data-text="{esc(m["on_black"])}">{esc(line("on_black", k["b"], k["bg"]))}</span></span></p>')
    out.append("  </div>")
    return out


def named(html):
    """Every field has a label or an aria-label, every range sits in a label with text, the area and every button
    have a name, and every swatch is named with words as well as its value."""
    fors = set(_re.findall(r'\sfor="([^"]+)"', html))
    ranges = len(_re.findall(r'__range"><span>[^<]+</span><input ', html))
    for tag in _re.findall(r"<input [^>]*>", html):
        if 'type="range"' in tag:
            continue
        if "aria-label=" not in tag and not any(f'id="{f}"' in tag for f in fors):
            return False
    if ranges != html.count('type="range"'):
        return False
    if 'role="slider"' in html and not _re.search(r'role="slider" tabindex="0" aria-label="[^"]+"', html):
        return False
    if any(not _re.search(r"[^\W\d_]", lab.split(",")[0]) for lab in _re.findall(r'__chip"[^>]*aria-label="([^"]*)"', html)):
        return False
    return all("aria-label=" in b or _re.search(r">[^<\s]", b) for b in _re.findall(r"<button [^>]*>[^<]*", html))


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = (":disabled", "[readonly]", 'aria-invalid="true"', 'aria-expanded="true"', 'aria-pressed="true"', "[hidden]", "[data-ug-ready]",
                "[data-open]", "--empty", "--sheet", "-webkit-slider-thumb", "-moz-range-thumb", ":dir(rtl)", "max-width: 480px",
                "focus-visible", ":hover", ":active", "prefers-reduced-motion", "forced-colors", "forced-color-adjust: none")

# ------------------------------------------------------------------ the Inspector
ERROR = dict(open=False, text="#1E6FD", error="#1E6FD isn't a colour. Use 6 hex digits, like #1E6FD9, or rgb(30 111 217).")
STATES = [
    dict(id="default", name="Open", m=dict(open=True)),
    dict(id="empty", name="Empty", m=dict(open=False, color="")),
    dict(id="filled", name="Filled", m=dict(open=False)),
    dict(id="hover", name="Hover", m=dict(open=False), force="hover"),
    dict(id="focus", name="Focus", m=dict(open=False), force="focus"),
    dict(id="disabled", name="Disabled", m=dict(open=False, disabled=True, hint="Locked while the theme is published.")),
    dict(id="readonly", name="Read-only", m=dict(open=False, readonly=True, hint="Set by the brand kit. Ask an admin to change it.")),
    dict(id="error", name="Error", m=ERROR),
]
PARITY_STATES = ("default", "empty", "error")

_DE_NAMES = ["Ozeanblau", "Petrol", "Waldgrün", "Sonnengelb", "Mandarine", "Ziegelrot", "Orchidee", "Schiefer"]
_DE_RECENT = ["Mitternacht", "Koralle", "Minze", "Pflaume", "Sand"]
_AR_NAMES = ["أزرق المحيط", "أزرق مخضر", "أخضر الغابة", "أصفر عباد الشمس", "يوسفي", "أحمر طوبي", "أوركيدي", "أردوازي"]
_AR_RECENT = ["كحلي", "مرجاني", "نعناعي", "برقوقي", "رملي"]


def _named(items, names):
    return [[p[0], n] for p, n in zip(items, names)]


CONTENT = [
    dict(id="long", name="Long text", m=dict(label="Accent colour for buttons, links and charts in the customer portal",
         hint="Type or paste a HEX, RGB or HSL value. We check it against white and black so text on it stays readable.")),
    dict(id="translated", name="Translated (+30%)", m=dict(
        lang="de", label="Markenfarbe", hint="HEX-, RGB- oder HSL-Wert eingeben oder einfügen.", choose="Farbe auswählen",
        area_label="Sättigung und Helligkeit", area_role="2D-Schieberegler", area_text="Sättigung {s} %, Helligkeit {v} %",
        hue_label="Farbton", hue_text="{h} Grad, {name}", alpha_label="Deckkraft", alpha_text="{a} % Deckkraft", format_label="Format",
        dropper_label="Farbe vom Bildschirm aufnehmen", presets_label="Vorgaben", recent_label="Zuletzt verwendet",
        on_white="{r}:1 auf Weiß, {g}", on_black="{r}:1 auf Schwarz, {g}", grades=["AAA", "AA", "AA für großen Text", "Nicht ausreichend"], dec=",",
        invalid="{v} ist keine Farbe. Zum Beispiel #1E6FD9 oder rgb(30 111 217).",
        names=["Rot", "Orange", "Gelb", "Grün", "Türkis", "Blau", "Lila", "Rosa", "Grau", "Weiß", "Schwarz"],
        preset_list=_named(PRESETS, _DE_NAMES), recent_list=_named(RECENT, _DE_RECENT))),
    dict(id="rtl", name="Right to left", m=dict(
        lang="ar", dir="rtl", label="لون العلامة التجارية", hint="اكتب أو الصق قيمة HEX أو RGB أو HSL.", choose="اختر اللون",
        area_label="التشبّع والسطوع", area_role="منزلق ثنائي الأبعاد", area_text="التشبّع {s}٪، السطوع {v}٪",
        hue_label="درجة اللون", hue_text="{h} درجة، {name}", alpha_label="العتامة", alpha_text="العتامة {a}٪", format_label="الصيغة",
        dropper_label="التقاط لون من الشاشة", presets_label="ألوان جاهزة", recent_label="المستخدمة مؤخرًا",
        on_white="{r}:1 على الأبيض، {g}", on_black="{r}:1 على الأسود، {g}", grades=["AAA", "AA", "AA للنص الكبير", "غير كافٍ"],
        invalid="{v} ليست قيمة لون. مثال: #1E6FD9",
        names=["أحمر", "برتقالي", "أصفر", "أخضر", "فيروزي", "أزرق", "بنفسجي", "وردي", "رمادي", "أبيض", "أسود"],
        preset_list=_named(PRESETS, _AR_NAMES), recent_list=_named(RECENT, _AR_RECENT))),
]

CONTROLS = [
    dict(id="format", name="Format", default="hex", options=[
        dict(id="hex", name="HEX", m={}),
        dict(id="rgb", name="RGB", m=dict(fmt="rgb")),
        dict(id="hsl", name="HSL", m=dict(fmt="hsl"))]),
    dict(id="panel", name="Panel", default="popover", options=[
        dict(id="popover", name="Popover", m={}),
        dict(id="sheet", name="Bottom sheet", m=dict(sheet=True))]),
]

PARTS = [
    dict(id="hint", name="Hint", on=True, off=dict(hint="")),
    dict(id="alpha", name="Opacity slider", m=dict(show_alpha=True, alpha=80), off=dict(show_alpha=False)),
    dict(id="presets", name="Presets", on=True, m=dict(show_presets=True), off=dict(show_presets=False)),
    dict(id="recent", name="Recently used", on=True, m=dict(show_recent=True), off=dict(show_recent=False)),
    dict(id="contrast", name="Contrast hint", on=True, m=dict(show_contrast=True), off=dict(show_contrast=False)),
    dict(id="dropper", name="Eyedropper", on=True, js=True, m=dict(show_dropper=True), off=dict(show_dropper=False)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Label, swatch and value", "name the field and show the colour")
WIDTH_LABEL = "Container width"
ANATOMY_DEMO = dict(open=True, show_alpha=True)
ANATOMY_BOX = "__control"
ANATOMY_SIDES = {"__label": "left", "__trigger": "left", "__field": "right", "__msg": "left", "__area": "right", "__hue": "right",
                 "__alpha": "right", "__formats": "left", "__drop": "right", "__chips": "left", "__contrast": "left"}
ANATOMY_PICK = {}
INLINE = True  # the field and its panel size to their content: centre them on the canvas
FORCE_FIRST = ("__control", "__control", "")   # hover and focus show on the field's box
JS = dict(file="colorpicker.js", parts=["*"], required=True, note="The panel, the area's arrow keys, presets, formats and the announcements need",
          facts="opens the panel, moves the area and sliders, reads typed and pasted values, keeps recent colours and announces the colour once it settles")


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-colorpicker.js composes the same way; tools/check.py compares the two."""
    m = {}
    for x in (content or {}, controls or {}, state or {}):
        m.update(x)
    for p in PARTS:
        if p["id"] in parts:
            m.update(p.get("m", {}))
        elif "off" in p:
            m.update(p["off"])
    return m


def render_data():
    """What render-colorpicker.js needs to render exactly as render() does."""
    return dict(base=BASE, info=INFO, none=NONE, contrast=CONTRAST, icons={k: icon(k, s) for k, s in (("drop", 18), ("alert", 14))},
                hexa={str(a): alpha_hex(a) for a in range(0, 101)},
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
_OPEN = dict(open=True)
EDGES = [
    dict(id="typing", title="Typing and pasting", why="People copy colours from brand guides, design files and CSS, in whatever form they find them: #1e6fd9, 1E6FD9 or rgb(30, 111, 217).",
         rule="The field takes #1e6fd9, 1e6fd9, #1E6, rgb(30 111 217), rgb(30, 111, 217) and hsl(214 76% 48%), in any case, with or without #. It previews as you type, keeps the format you typed in and tidies the value when you leave the field.",
         ms=[dict(text="1e6fd9", hint="Pasted as 1e6fd9: reads as #1E6FD9 when you leave the field.")]),
    dict(id="formats", title="HEX, RGB and HSL", why="Developers want HEX or rgb() for CSS, designers think in hue and lightness; a picker locked to one format makes the others retype.",
         rule="One value, three ways to write it. The HEX, RGB and HSL buttons in the panel (aria-pressed) rewrite the field; the swatch and the panel don't move.",
         ms=[dict(), dict(fmt="rgb"), dict(fmt="hsl")]),
    dict(id="alpha", title="Opacity", why="See-through colours look different on every background, and an 8-digit hex like #1E6FD9CC is hard to read.",
         rule="Add the opacity slider only where see-through colours work (overlays, highlights). The swatch and slider sit on a checkerboard, the value gains / 80% or two hex digits, and the contrast hint measures it over white and over black.",
         ms=[dict(open=True, show_alpha=True, alpha=80)]),
    dict(id="presets", title="Presets", why="Brand and product colours are chosen once; asking people to recreate them by eye gives near misses like #1E70DA.",
         rule="Offer the product's colours as named swatches (“Ocean blue, #1E6FD9”), never the hex alone. The chosen one carries aria-pressed=\"true\", a ring and a tick; one swatch holds the tab stop and the arrow keys move between them.",
         ms=[_OPEN]),
    dict(id="recent", title="Recently used", why="People reuse the colour they picked a minute ago on the next chart series or label, and can't remember its value.",
         rule="Keep the last five colours, newest first, added when the panel closes with a new colour. Named like the presets; a colour already in the list moves to the front instead of repeating.",
         ms=[dict(open=True, color="ff6f61")]),
    dict(id="eyedropper", title="Eyedropper", why="Matching a colour already on screen (a logo, a photo) is the fastest way to pick it, but only some browsers can read the screen.",
         rule="The eyedropper button is in the markup with hidden. colorpicker.js shows it only where window.EyeDropper exists; elsewhere it stays out of the page and the tab order, not shown disabled.",
         ms=[dict(open=True, show_dropper=True)]),
    dict(id="contrast-hint", title="Contrast hint", why="A light brand yellow looks fine as a swatch and fails as text or a button fill; people find out after launch.",
         rule="Under the swatches, the chosen colour's contrast on white and on black, as text with its grade (“1.8:1 on white, Fails”), and an Aa sample on each. Ratios round down, so 4.47 never shows as a pass.",
         ms=[dict(open=True, color="f5b800")]),
    dict(id="keyboard", title="Keyboard", why="A colour area built for the mouse leaves keyboard users with only the text field, and a row of 13 swatches is 13 Tab stops.",
         rule="Tab moves swatch button, field, then in the panel: area, hue, opacity, the formats, the eyedropper, one stop per swatch group. In the area ← → change saturation and ↑ ↓ brightness (Shift ×10), Page Up and Page Down brightness by 10, Home and End the ends. Esc closes and returns focus.",
         ms=[_OPEN]),
    dict(id="announce", title="Announced once it settles", why="A live region that speaks on every drag step reads dozens of hex codes over each other.",
         rule="The area and sliders keep their aria-valuetext up to date as they move (the screen reader reads a focused slider itself). colorpicker.js says the colour (“Ocean blue, #1E6FD9”) in a polite role=\"status\" only on release, 600ms after the last key, or when a swatch or typed value is chosen.",
         ms=[_OPEN]),
    dict(id="translation", title="30% longer when translated", why="German labels and colour names run longer, decimal commas change the ratios and the slider texts read differently.",
         rule="Labels wrap, slider names sit in their own column, and every text the script writes comes from the markup (data-text, data-names, data-grades, data-invalid), so it speaks the page's language.",
         ms=[dict(CONTENT[1]["m"], open=True)]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the range inputs run right to left; a colour area that doesn't follow feels inverted next to them.",
         rule="The hue and opacity tracks and the area mirror under dir=\"rtl\" (logical positions, --_to: left), ← and → swap in the area like in the native sliders, and the value field stays left to right.",
         ms=[dict(CONTENT[2]["m"], open=True)]),
    dict(id="invalid", title="Values that aren't colours", why="#1E6FD is one digit short; a picker that ignores it, or quietly turns it into black, saves the wrong colour.",
         rule="Keep what was typed, mark the field aria-invalid with a border and an icon, and say what to type in the message. The swatch keeps the last valid colour until the value is fixed.",
         ms=[ERROR]),
    dict(id="mobile", title="Phones", why="24px swatches and a popover that covers the field are hard to use under a thumb.",
         rule="Under 480px the panel opens as a bottom sheet across the screen, and swatches, formats and the eyedropper grow to 44px. The field keeps taking typing.",
         ms=[dict(open=True, sheet=True, width="narrow")]),
    dict(id="no-js", title="Without the script", why="If the script fails to load, a button that opens nothing leaves people with no way to choose.",
         rule="The markup ships the browser's own <input type=\"color\"> next to the text field: the system picker and typing both work. colorpicker.js swaps it for the swatch button and the panel (data-ug-ready).",
         ms=[dict(nojs=True)]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours would paint every swatch the same system colour, and the chosen one with it.",
         rule="Swatches, the area and the tracks keep their real colours (forced-color-adjust: none) with a CanvasText edge; the chosen swatch has a Highlight outline and its tick, the chosen format Highlight.",
         ms=[_OPEN]),
    dict(id="reduced-motion", title="Reduced motion", why="Swatches that grow on hover and a panel that zooms in bother people who are sensitive to motion.",
         rule="Under prefers-reduced-motion the panel appears without settling, swatches don't grow and nothing scales when pressed.",
         ms=[_OPEN]),
]

SPEC = dict(
    use=["A colour people choose for something they own: a brand or accent colour, a label, a chart series, a calendar.",
         "Settings where the exact value matters and is often pasted from somewhere else."],
    avoid=[("Choosing between a few fixed colours", "a radio group of named swatches (Label colours, below)"),
           ("A status or a meaning (error, done)", "the status itself, with text; let the design system own the colours"),
           ("Theme colours for a whole product", "design tokens, edited with contrast checks (Colour tokens, below)")],
    anatomy=[("Label", "__label", "Required", "Names the field; the panel dialog is labelled by it too."),
             ("Swatch button", "__trigger", "Required", "Shows the colour and opens the panel; aria-expanded says whether it's open."),
             ("Value", "__field", "Required", "A text field that takes typing and paste in HEX, RGB or HSL."),
             ("Message", "__msg", "Optional", "The hint, replaced by the error when the value isn't a colour."),
             ("Colour area", "__area", "Required", "Saturation across, brightness up: one role=\"slider\" with both values in its text."),
             ("Hue", "__hue", "Required", "A native range, 0 to 360 degrees, named with the hue's family."),
             ("Opacity", "__alpha", "Optional", "A native range over a checkerboard, 0 to 100%."),
             ("Formats", "__formats", "Required", "HEX, RGB and HSL toggle buttons (aria-pressed)."),
             ("Eyedropper", "__drop", "Optional", "Shown only where the browser has window.EyeDropper."),
             ("Swatches", "__chips", "Optional", "Presets and recently used, each named in words and value."),
             ("Contrast", "__contrast", "Optional", "The ratio on white and on black, as text with its grade.")],
    keys=[("Tab", "The swatch button, then the field; in the panel the area, hue, opacity, the format buttons, the eyedropper and one stop per swatch group."),
          ("Enter or Space on the swatch button", "Opens the panel with focus on the colour area. Alt + ↓ in the field does the same."),
          ("← →", "In the area: saturation down and up (swapped in right-to-left). In a swatch group: the previous and next swatch."),
          ("↑ ↓", "In the area: brightness up and down. Shift moves 10 at a time."),
          ("Page Up / Page Down", "In the area: brightness by 10. On the hue and opacity sliders: a big step."),
          ("Home / End", "In the area: no saturation and full saturation. In a swatch group: the first and last swatch."),
          ("Enter or Space on a swatch", "Chooses it; the panel stays open."),
          ("Esc", "Closes the panel and returns focus to the swatch button.")],
    sr=[("Field", "“Brand colour, edit text, #1E6FD9. Type or paste a HEX, RGB or HSL value.”"),
        ("Swatch button", "“Choose colour, button, collapsed, has popup dialog.”"),
        ("Opening", "“Brand colour, dialog. Saturation and brightness, 2D slider, Saturation 86%, brightness 85%.”"),
        ("Hue", "“Hue, slider, 214 degrees, Blue.”"),
        ("A swatch", "“Ocean blue, #1E6FD9, toggle button, pressed.”"),
        ("Settled", "Politely, once: “Ocean blue, #1E6FD9.”"),
        ("Error", "“Brand colour, edit text, invalid entry. #1E6FD isn't a colour. Use 6 hex digits, like #1E6FD9.”")],
    responsive=[("Placement", "Under the field, aligned to its start (its end in right-to-left), as wide as the field and never under 240px."),
                ("Under 480px", "The panel opens as a bottom sheet across the screen; swatches and buttons grow to 44px."),
                ("Touch", "The area takes touch-action: none so dragging the thumb doesn't scroll the page; the native sliders keep their own touch handling."),
                ("Zoom 200%", "The panel scrolls inside the screen; the field stays typeable."),
                ("High contrast", "Swatches and tracks keep their colours with a CanvasText edge; the chosen swatch and format use Highlight.")],
    dos=[(dict(open=True, show_presets=False, show_recent=False), "Don't make people recreate the brand colours by eye every time.",
          dict(open=True), "Do offer the product's own colours as named presets, and the recent ones."),
         (dict(open=True, color="f5b800", show_contrast=False), "Don't let a brand yellow ship as text without knowing it fails.",
          dict(open=True, color="f5b800"), "Do show its contrast on white and black, as text with the grade."),
         (dict(open=False, text="#1E6FD"), "Don't quietly keep or drop a value that isn't a colour.",
          ERROR, "Do keep what was typed and say how to fix it."),
         (dict(open=True, show_alpha=True, alpha=80), "Don't offer opacity where see-through colours can't be used.",
          dict(open=True), "Do add the opacity slider only for overlays and highlights.")],
)
