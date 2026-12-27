"""Image croppers, covered end to end: one anatomy (a picture in a frame, a crop box over it with handles, a hint,
and the native controls that do everything a drag does: ratios, zoom, rotate, typed numbers, Reset and Apply), six
looks, every state and the edge cases of choosing part of a picture. Rendered by render() here and, in the browser,
by src/assets/js/render-cropper.js (a line-for-line port; tools/check.py compares the two).

Anatomy:  <div class="crop-{look}" [lang] [dir] role="group" aria-labelledby [aria-disabled] data-ug="cropper"
               data-natural="1600 1200" data-box="10 10 80 80" data-zoom="1" data-pan="0 0" data-turn="0"
               data-ratio="free" [data-mask="round"] [data-state] style="--_nw … --_t">
            [<p __title id>]
            <div __stage [aria-busy]>                                   the frame: the picture's own ratio, never mirrored
              <div __canvas [hidden]>                                   the picture as it is turned: the box can't leave it
                <svg __pic role="img" aria-label>                       the gallery's drawing: your <img class="…__pic"> goes here
                <div __box role="slider" aria-label aria-roledescription aria-valuetext data-text aria-describedby hidden>
                  [<span __grid aria-hidden>] [<span __tag aria-hidden>] <span __handle data-handle="nw" aria-hidden> × 4 or 8
                </div>
              </div>
              <p __wait hidden> <div __fail hidden> <svg> <p __error id> <button __retry aria-describedby> </div>
            </div>
            <p __hint id data-ready="Drag the box, or …">Cropping needs JavaScript. …</p>
            <fieldset __controls aria-label disabled>
              [<fieldset __ratios> <legend __legend> <label __ratio> <input __pick type="radio"> [<span __glyph>] <span __ratio-name> </label> × 4 </fieldset>
               | <label __shape> <span __shape-name> <select __select> </label>]
              [<label __zoom> <span __zoom-name> <input __range type="range" min="1" max="3" data-text="{n}%"> </label>]
              [<span __turns> <button __turn data-rotate="-90"> <button __turn data-rotate="90"> </span>]
              [<fieldset __fields> <legend __legend> <label __field> <span __field-name> <input __num type="number" data-field="x"> </label> × 4 </fieldset>]
              [<span __size data-text="{w} × {h} px">]
              <span __acts> <button __reset> <button __apply data-done="Applied"> </span>
            </fieldset>
            <p __status role="status" data-text="Crop {w} by {h}, {ratio}" data-free data-reset data-applied>
          </div>
Without the script the markup is honest: the picture shows, the crop box is hidden, every control is disabled (one
disabled attribute on the controls fieldset) and the hint says that cropping needs JavaScript. cropper.js shows the
box, enables the controls and swaps the hint for data-ready. It never exports pixels: the crop is kept as numbers on
the root and sent in a ug:crop event.
"""
import html as _h
import re as _re

SVG = '<svg{c} aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {"left": '<path d="M4 12a8 8 0 1 0 2.6-5.9"/><path d="M4 4v5h5"/>',
         "right": '<path d="M20 12a8 8 0 1 1-2.6-5.9"/><path d="M20 4v5h-5"/>',
         "alert": '<circle cx="12" cy="12" r="9"/><path d="M12 8v4.5M12 16h.01"/>'}
# The pictures: drawings in flat shapes, 160 × 120 (4:3). Fixed colours, like a photograph: the same in either theme.
# They stand in for the person's own picture and are replaced by an <img> in a product.
PIC = '<svg class="{c}__pic" role="img" aria-label="{alt}" viewBox="0 0 160 120" preserveAspectRatio="xMidYMid slice">{p}</svg>'
SCENES = {
    "lake": ('<rect width="160" height="120" fill="#cfe6f5"/><circle cx="118" cy="32" r="13" fill="#f6c94b"/>'
             '<path d="M0 70l28-22 24 14 30-26 34 24 44-18v50H0z" fill="#8fb39a"/><path d="M0 84l40-16 36 12 40-14 44 12v30H0z" fill="#5f8f73"/>'
             '<rect y="92" width="160" height="28" fill="#4f8fbf"/><rect y="108" width="160" height="12" fill="#3f7aa8"/>'
             '<path d="M58 99h24l-4 6H62z" fill="#f7f7f5"/><path d="M70 98V85l9 11z" fill="#c9705a"/>'),
    "portrait": ('<rect width="160" height="120" fill="#e9e3d8"/><rect x="108" width="52" height="120" fill="#dcd3c4"/>'
                 '<path d="M34 120c2-26 20-40 46-40s44 14 46 40z" fill="#4f6f9a"/><circle cx="80" cy="52" r="20" fill="#eec39a"/>'
                 '<path d="M60 50c0-14 9-22 20-22s20 8 20 22c-6-8-12-11-20-11s-14 3-20 11z" fill="#3c4048"/>'),
    "mug": ('<rect width="160" height="120" fill="#f2efe8"/><rect y="88" width="160" height="32" fill="#e3ddd0"/>'
            '<ellipse cx="80" cy="92" rx="34" ry="6" fill="#cfc7b6"/><path d="M98 52h8a12 12 0 0 1 0 24h-8" fill="none" stroke="#b5553d" stroke-width="6"/>'
            '<rect x="56" y="40" width="44" height="52" rx="6" fill="#c9705a"/><rect x="56" y="40" width="44" height="10" rx="5" fill="#b5553d"/>'),
    "receipt": ('<rect width="160" height="120" fill="#8b6b4e"/><rect y="98" width="160" height="22" fill="#7a5c41"/>'
                '<path d="M48 14l66 4-4 92-66-4z" fill="#fbfaf6"/><path d="M58 30l44 3M57 42l44 3M57 54l30 2M56 66l44 3M56 78l30 2" stroke="#9aa5a8" stroke-width="3"/>'
                '<path d="M55 92l22 1.5M86 94l12 .8" stroke="#3c4048" stroke-width="4"/>'),
}


def icon(name, cls="", size=18):
    return SVG.replace("{c}", f' class="{cls}"' if cls else "").replace("{s}", str(size)).replace("{p}", ICONS[name])


# ------------------------------------------------------------------ looks (the skin over the anatomy)
# root: the look's variables and surface, written into the root rule (--_bg fill, --_fg ink, --_mut muted ink, --_edge
# control borders at 3:1, --_ring focus, --_wd width, --_stage the frame behind the picture, --_scrim what covers the
# picture outside the box, --_be / --_bw / --_bo the box's edge, its width and the hairline around it, --_hf / --_hb /
# --_hs / --_hr a handle's fill, edge, drawn size and corner, --_gl the grid lines, --_ab / --_af Apply's fill and ink).
# rules: its own CSS, {c} = the block. m: the controls it carries unless a panel choice says otherwise. glyph: each
# ratio draws its shape. tag: the size is written on the box. sides: handles on the four sides as well as the corners.
LOOKS = [
    dict(id="card", name="Editor card", family="Card",
         root=("--_wd: 420px; --_ab: var(--accent, #2f62e8); --_af: var(--on-accent, #ffffff); "
               "padding: calc(20px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 16px; background: var(--_bg); box-shadow: 0 1px 2px rgba(16, 24, 40, .04);"),
         rules=[".{c}__ratios { flex: 1 1 100%; } .{c}__ratio { flex: 1 1 0; }"],
         note="The reference cropper: the picture dimmed outside a white box with four round handles, the ratios as one row of equal chips, then zoom with Rotate beside it, and the size in pixels across from Reset and an accent Apply."),
    dict(id="side", name="Side panel", family="Layout", glyph=True, sides=True,
         root=("--_wd: 640px; --_scrim: rgba(10, 12, 16, .4); --_hf: var(--accent, #2f62e8); --_hb: #ffffff; --_hr: 2px; container-type: inline-size; "
               "grid-template-rows: auto auto auto 1fr; grid-auto-columns: minmax(0, 208px); column-gap: calc(20px * var(--_k)); "
               "padding: calc(20px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 16px; background: var(--_bg); box-shadow: 0 1px 2px rgba(16, 24, 40, .04);"),
         rules=["@container (min-width: 500px) { .{c}__stage { grid-column: 1; grid-row: 1 / span 4; align-self: start; } .{c}__title, .{c}__hint, .{c}__controls { grid-column: 2; } }",
                ".{c}__controls { display: grid; grid-template-columns: auto minmax(0, 1fr); align-content: start; }",
                ".{c}__ratios, .{c}__shape, .{c}__zoom, .{c}__fields, .{c}__acts { grid-column: 1 / -1; } .{c}__size { justify-self: end; }",
                ".{c}__ratios { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); } .{c}__ratio { justify-content: flex-start; gap: 10px; min-width: 0; border-color: transparent; }",
                ".{c}__ratio:hover { border-color: var(--_edge); }",
                ".{c}__ratio:has(:checked) { border-color: var(--_fg); background: var(--bg-2, #f4f5f7); color: var(--_fg); }",
                ".{c}__glyph { flex: none; box-sizing: border-box; width: 18px; max-height: 18px; aspect-ratio: var(--_ga, 1); border: 1.5px solid currentColor; border-radius: 2px; } "
                '.{c}__ratio:has(:checked) .{c}__glyph { background: currentColor; } .{c}__ratio:has([value="free"]) .{c}__glyph { border-style: dashed; }',
                ".{c}__reset, .{c}__apply { flex: 1 1 0; }"],
         note="The picture on the left and the controls in a column on the right, as in a desktop editor: the ratios sit two by two, each with its shape drawn beside its name, square accent handles sit on the corners and the sides, and Reset and Apply share the bottom of the column. Under 500px of its own width it stacks."),
    dict(id="darkroom", name="Darkroom", family="Dark", m=dict(ratio_ui="select"),
         root=("--_bg: #15171c; --_fg: #f4f5f7; --_mut: #b4b9c2; --_edge: #7d838f; --_ring: #ffffff; --_stage: #0b0c0f; --_scrim: rgba(5, 6, 8, .72); --_wd: 480px; "
               "gap: 0; overflow: hidden; border-radius: 16px; background: #15171c; color-scheme: dark;"),
         rules=[".{c}__title { padding: calc(16px * var(--_k)) calc(20px * var(--_k)); } .{c}__stage { border-radius: 0; } .{c}__grid { opacity: .45; }",
                ".{c}__hint { padding: calc(16px * var(--_k)) calc(20px * var(--_k)) 0; } .{c}__controls { padding: calc(12px * var(--_k)) calc(20px * var(--_k)) calc(20px * var(--_k)); }",
                ".{c}__handle::after { inset: 50% 0 0 50%; border: solid #ffffff; border-width: 3px 0 0 3px; border-radius: 0; background: none; box-shadow: none; }",
                '.{c}__handle[data-handle="ne"] { rotate: 90deg; } .{c}__handle[data-handle="se"] { rotate: 180deg; } .{c}__handle[data-handle="sw"] { rotate: 270deg; }',
                ".{c}__zoom { flex: 1 1 120px; } .{c}__apply { padding: 0 18px; border-radius: 999px; }"],
         note="A fixed dark surface, the same on a light or a dark page, so the picture is judged against black: the frame runs edge to edge, the grid of thirds is always on, the corners are white brackets and the ratio is a native select in a toolbar under the picture. Fills and inks are both fixed."),
    dict(id="bare", name="Bare", family="Minimal",
         root=("--_wd: 400px; --_scrim: color-mix(in srgb, var(--bg, #ffffff) 72%, transparent); --_be: var(--fg, #111318); --_bw: 1px; --_bo: var(--bg, #ffffff); "
               "--_hf: var(--fg, #111318); --_hb: var(--bg, #ffffff); --_hs: 8px; --_gl: var(--fg, #111318);"),
         rules=[".{c}__stage { border-radius: 14px; } .{c}__ratios { gap: 2px calc(14px * var(--_k)); }",
                ".{c}__ratio { min-width: 36px; padding: 0 2px; border: 0; border-block-end: 2px solid transparent; border-radius: 0; color: var(--_mut); }",
                ".{c}__ratio:hover { border-color: var(--_edge); color: var(--_fg); }",
                ".{c}__ratio:has(:checked) { border-color: var(--_fg); background: none; color: var(--_fg); }",
                ".{c}__turn, .{c}__reset { border-color: transparent; } .{c}__reset { padding: 0 6px; text-decoration: underline; text-underline-offset: 3px; } .{c}__apply { padding: 0 18px; border-radius: 999px; }"],
         note="No surface at all. The part that will be cut fades towards the page's own colour instead of going dark, the box is a hairline in the text colour, the ratios are words with an underline on the chosen one, and only Apply is filled. For a settings page that is already quiet."),
    dict(id="measured", name="Measured", family="Mono", tag=True, m=dict(fields_on=True, size_on=False),
         root=("--_bg: var(--bg-2, #f4f5f7); --_mut: color-mix(in srgb, var(--fg, #111318) 72%, var(--bg-2, #f4f5f7)); --_stage: var(--bg, #ffffff); --_wd: 440px; --_hr: 0; --_hs: 8px; "
               "padding: calc(16px * var(--_k)); border-radius: 12px; background: var(--_bg); font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 13px;"),
         rules=[".{c}__title { font-size: 12px; letter-spacing: .06em; text-transform: uppercase; } .{c}__stage { border-radius: 4px; } .{c}__box { border-style: dashed; }",
                '.{c}__box::before { content: ""; position: absolute; inset: calc(50% - 6px); background: linear-gradient(#ffffff, #ffffff) 50% 0 / 1px 100% no-repeat, linear-gradient(#ffffff, #ffffff) 0 50% / 100% 1px no-repeat; filter: drop-shadow(0 0 1px #111318); }',
                ".{c}__tag { position: absolute; inset-block-start: 6px; inset-inline-start: 6px; box-sizing: border-box; max-width: calc(100% - 12px); overflow: hidden; padding: 1px 6px; border-radius: 3px; background-color: #111318; color: #ffffff; font-size: 11px; line-height: 16px; "
                "font-variant-numeric: tabular-nums; white-space: nowrap; pointer-events: none; }",
                ".{c}__ratio, .{c}__turn, .{c}__reset, .{c}__apply, .{c}__retry, .{c}__num, .{c}__select { border-radius: 4px; }"],
         note="For work where the numbers matter: monospace, a dashed box with a crosshair at its centre and its size in pixels written on it, square handles, and Left, Top, Width and Height as number fields under the picture, so a crop can be typed as well as dragged."),
    dict(id="brutalist", name="Brutalist", family="Playful",
         root=("--_bg: color-mix(in srgb, var(--bg, #ffffff) 90%, #ffcd05); --_mut: var(--fg, #111318); --_edge: var(--fg, #111318); --_wd: 420px; --_be: #ffcd05; --_bw: 3px; --_bo: #111318; "
               "--_hf: #ffcd05; --_hb: #111318; --_hs: 12px; --_hr: 0; padding: calc(16px * var(--_k)); border: 2px solid var(--_fg); background: var(--_bg); box-shadow: 4px 4px 0 var(--_fg); "
               "font-family: ui-monospace, SFMono-Regular, Menlo, monospace;"),
         rules=[".{c}__title { padding-block-end: calc(10px * var(--_k)); border-block-end: 2px solid var(--_fg); letter-spacing: .02em; text-transform: uppercase; } .{c}__stage { border: 2px solid var(--_fg); border-radius: 0; }",
                ".{c}__ratio, .{c}__turn, .{c}__reset, .{c}__apply, .{c}__retry, .{c}__num, .{c}__select { border: 2px solid var(--_fg); border-radius: 0; }",
                ".{c}__handle::after { box-shadow: 0 0 0 2px var(--_hb); }"],
         note="A hard frame and a hard shadow on a warm fill that follows the page's theme, in monospace: a title strip, a thick yellow box with square yellow handles edged in black, and square controls. For internal tools and products with a personality."),
]
FAMILIES = ["Card", "Layout", "Dark", "Minimal", "Mono", "Playful"]

FOCUS = "outline: 2px solid var(--_ring); outline-offset: 2px;"
_HIDE = "position: absolute; inset-block-start: 0; inset-inline-start: 0; width: 1px; height: 1px; margin: 0; padding: 0; overflow: hidden; clip-path: inset(50%); white-space: nowrap;"
_THUMB = "box-sizing: border-box; width: 16px; height: 16px; border: 0; border-radius: 50%; background: var(--_fg);"
_BTNS = ("turn", "reset", "apply", "retry")
_LINE = "linear-gradient(var(--_gl, #ffffff), var(--_gl, #ffffff))"


def look_css(L):
    c = f"crop-{L['id']}"
    btn = lambda suffix="": ", ".join(f".{c}__{p}{suffix}" for p in _BTNS)
    side = lambda rule: f'.{c}[data-turn="90"] .{c}__{rule[0]}, .{c}[data-turn="270"] .{c}__{rule[0]} {{ {rule[1]} }}'
    lines = [
        f".{c} {{ --_k: var(--density, 1); --_bg: var(--bg, #ffffff); --_fg: var(--fg, #111318); --_mut: var(--muted, #666e7b); --_edge: color-mix(in srgb, var(--_fg) 46%, var(--_bg)); --_ring: var(--accent, #2f62e8); "
        f"position: relative; box-sizing: border-box; display: grid; grid-template-columns: minmax(0, 1fr); gap: calc(12px * var(--_k)); width: var(--_wd, 420px); max-width: 100%; "
        f"color: var(--_fg); font-size: 14px; line-height: 20px; text-align: start; {L['root']} }}",
        f".{c} [hidden] {{ display: none; }}",
        f".{c}__title {{ margin: 0; font-size: 15px; font-weight: 600; line-height: 22px; letter-spacing: -.01em; overflow-wrap: anywhere; }}",
        # the frame keeps the picture's own ratio, and never mirrors: x is measured from the left in every language
        f".{c}__stage {{ position: relative; container-type: size; display: grid; place-items: center; aspect-ratio: var(--_nw, 4) / var(--_nh, 3); overflow: hidden; border-radius: 12px; "
        f"background-color: var(--_stage, var(--bg-2, #f4f5f7)); direction: ltr; }}",
        # the picture as it is turned: whole inside the frame, and the only place the box can be
        f".{c}__canvas {{ position: relative; container-type: size; width: min(100cqw, 100cqh * var(--_nw, 4) / var(--_nh, 3)); aspect-ratio: var(--_nw, 4) / var(--_nh, 3); overflow: hidden; }}",
        side(("canvas", "width: min(100cqw, 100cqh * var(--_nh, 3) / var(--_nw, 4)); aspect-ratio: var(--_nh, 3) / var(--_nw, 4);")),
        f".{c}__pic {{ position: absolute; inset: 0; display: block; width: 100%; height: 100%; object-fit: cover; translate: calc(var(--_px, 0) * 1cqw) calc(var(--_py, 0) * 1cqh); "
        f"rotate: calc(var(--_t, 0) * 1deg); scale: var(--_z, 1); user-select: none; pointer-events: none; }}",
        side(("pic", "inset: calc(50cqh - 50cqw) calc(50cqw - 50cqh); width: 100cqh; height: 100cqw;")),
        # the box: a white edge with a dark hairline, so it shows on any picture; everything outside it is covered
        f".{c}__box {{ position: absolute; inset-block-start: calc(var(--_y, 10) * 1%); inset-inline-start: calc(var(--_x, 10) * 1%); box-sizing: border-box; width: calc(var(--_w, 80) * 1%); height: calc(var(--_h, 80) * 1%); "
        f"border: var(--_bw, 1.5px) solid var(--_be, #ffffff); border-radius: var(--_br, 0); box-shadow: 0 0 0 1px var(--_bo, rgba(10, 12, 16, .6)), 0 0 0 200vmax var(--_scrim, rgba(10, 12, 16, .56)); cursor: move; touch-action: none; }}",
        f".{c}__box:hover {{ --_hg: 2px; }}",
        f".{c}__box:focus-visible {{ outline: 2px solid var(--_ring); outline-offset: calc(-2px - var(--_bw, 1.5px)); }}",
        f'.{c}[data-mask="round"] .{c}__box {{ --_br: 50%; }} .{c}[data-state="dragging"] .{c}__box {{ cursor: grabbing; }}',
        f".{c}__grid {{ position: absolute; inset: 0; border-radius: inherit; opacity: 0; background: {_LINE} 33.33% 0 / 1px 100% no-repeat, {_LINE} 66.66% 0 / 1px 100% no-repeat, "
        f"{_LINE} 0 33.33% / 100% 1px no-repeat, {_LINE} 0 66.66% / 100% 1px no-repeat; pointer-events: none; transition: opacity .15s; }}",
        f".{c}__box:hover .{c}__grid {{ opacity: .4; }}",
        f'.{c}[data-state="dragging"] .{c}__grid, .{c}__box:focus-visible .{c}__grid {{ opacity: .7; }}',
        # a handle is drawn at 10px inside a 24px hit area (--_hit), centred on its corner or side
        f".{c}__handle {{ position: absolute; inset-block-start: 50%; inset-inline-start: 50%; width: var(--_hit, 24px); height: var(--_hit, 24px); margin: calc(var(--_hit, 24px) / -2); cursor: nwse-resize; touch-action: none; }}",
        f'.{c}__handle::after {{ content: ""; position: absolute; inset: calc((var(--_hit, 24px) - var(--_hs, 10px) - var(--_hg, 0px)) / 2); border-radius: var(--_hr, 50%); background: var(--_hf, #ffffff); '
        f"box-shadow: 0 0 0 1px var(--_hb, rgba(10, 12, 16, .6)); transition: inset .15s; }}",
        f'.{c}__handle[data-handle*="n"] {{ inset-block-start: 0; }} .{c}__handle[data-handle*="s"] {{ inset-block-start: 100%; }} '
        f'.{c}__handle[data-handle*="w"] {{ inset-inline-start: 0; }} .{c}__handle[data-handle*="e"] {{ inset-inline-start: 100%; }}',
        f'.{c}__handle[data-handle="ne"], .{c}__handle[data-handle="sw"] {{ cursor: nesw-resize; }} .{c}__handle[data-handle="n"], .{c}__handle[data-handle="s"] {{ cursor: ns-resize; }} '
        f'.{c}__handle[data-handle="e"], .{c}__handle[data-handle="w"] {{ cursor: ew-resize; }}',
        f".{c}__hint {{ margin: 0; color: var(--_mut); font-size: 13px; line-height: 18px; overflow-wrap: anywhere; }}",
        # one disabled attribute on this fieldset turns every control off: that is how the markup ships
        f".{c}__controls {{ display: flex; flex-wrap: wrap; align-items: center; gap: calc(10px * var(--_k)) calc(12px * var(--_k)); min-width: 0; margin: 0; padding: 0; border: 0; }}",
        f'.{c}__controls:disabled {{ opacity: .55; pointer-events: none; }} .{c}[aria-disabled="true"] .{c}__stage {{ opacity: .6; }} .{c}[aria-disabled="true"] .{c}__box {{ cursor: default; }}',
        f".{c}__ratios, .{c}__fields {{ display: flex; flex-wrap: wrap; gap: 4px; min-width: 0; margin: 0; padding: 0; border: 0; }} .{c}__fields {{ flex: 1 1 100%; gap: 8px; }}",
        f".{c}__legend, .{c}__shape-name, .{c}__status {{ {_HIDE} }}",
        # ratios: native radios under their labels. The chosen one swaps fill and ink and goes bold: never a colour alone
        f".{c}__ratio {{ position: relative; display: inline-flex; align-items: center; justify-content: center; gap: 6px; box-sizing: border-box; min-width: 44px; min-height: 36px; padding: 0 10px; "
        f"border: 1px solid var(--_edge); border-radius: 8px; font-size: 13px; font-weight: 500; font-variant-numeric: tabular-nums; white-space: nowrap; cursor: pointer; transition: background-color .15s, border-color .15s; }}",
        f".{c}__pick {{ position: absolute; inset: 0; width: 100%; height: 100%; margin: 0; opacity: 0; cursor: inherit; }}",
        f".{c}__ratio:hover {{ border-color: var(--_fg); }}",
        f".{c}__ratio:has(:checked) {{ border-color: var(--_fg); background: var(--_fg); color: var(--_bg); font-weight: 600; }}",
        f".{c}__ratio:has(:focus-visible) {{ {FOCUS} }}",
        f"{btn(':focus-visible')}, .{c}__range:focus-visible, .{c}__num:focus-visible, .{c}__select:focus-visible {{ {FOCUS} }}",
        # zoom: a native range. Its row is the hit area; the line fills as far as --_p (set by cropper.js)
        f".{c}__zoom {{ flex: 1 1 calc(100% - 112px); display: flex; align-items: center; gap: 8px; min-width: 0; color: var(--_mut); font-size: 13px; }}",
        f".{c}__range {{ -webkit-appearance: none; appearance: none; flex: 1 1 auto; width: 100%; min-width: 0; height: 36px; margin: 0; border-radius: 4px; "
        f"background: linear-gradient(var(--_on, var(--_fg)), var(--_on, var(--_fg))) 0 50% / var(--_p, 0%) 2px no-repeat, linear-gradient(var(--_edge), var(--_edge)) 0 50% / 100% 2px no-repeat; cursor: pointer; }}",
        f".{c}__range:dir(rtl) {{ background-position: 100% 50%, 0 50%; }}",
        f".{c}__range::-webkit-slider-thumb {{ -webkit-appearance: none; appearance: none; {_THUMB} }} .{c}__range::-moz-range-thumb {{ {_THUMB} }}",
        f".{c}__turns, .{c}__acts {{ display: inline-flex; gap: 8px; }} .{c}__turns {{ gap: 4px; }} .{c}__acts {{ flex-wrap: wrap; justify-content: flex-end; min-width: 0; margin-inline-start: auto; }} "
        f".{c}__size {{ color: var(--_mut); font-size: 13px; font-variant-numeric: tabular-nums; white-space: nowrap; }}",
        f"{btn()} {{ flex: none; display: inline-flex; align-items: center; justify-content: center; box-sizing: border-box; min-width: 36px; max-width: 100%; min-height: 36px; margin: 0; padding: 0 12px; "
        f"border: 1px solid var(--_edge); border-radius: 8px; background: transparent; color: inherit; font: inherit; font-size: 13px; font-weight: 600; line-height: 18px; cursor: pointer; transition: background-color .15s, border-color .15s, box-shadow .15s; }}",
        f".{c}__turn {{ padding: 0; }} .{c}__retry {{ border-color: var(--_fg); }}",
        f".{c}__turn:hover, .{c}__reset:hover, .{c}__retry:hover {{ border-color: var(--_fg); background: color-mix(in srgb, var(--_fg) 10%, transparent); }}",
        f".{c}__apply {{ border-color: var(--_ab, var(--_fg)); background: var(--_ab, var(--_fg)); color: var(--_af, var(--_bg)); }}",
        f".{c}__apply:hover {{ box-shadow: 0 0 0 3px color-mix(in srgb, var(--_ab, var(--_fg)) 30%, transparent); }}",
        f"{btn(':active')} {{ translate: 0 1px; }}",
        f".{c}__field {{ flex: 1 1 56px; display: grid; gap: 2px; min-width: 0; color: var(--_mut); font-size: 12px; line-height: 16px; }} "
        f".{c}__num, .{c}__select {{ box-sizing: border-box; width: 100%; min-width: 0; height: 36px; margin: 0; padding: 0 8px; border: 1px solid var(--_edge); border-radius: 8px; "
        f"background-color: var(--_bg); color: var(--_fg); font: inherit; font-size: 13px; font-variant-numeric: tabular-nums; }} .{c}__select {{ width: auto; cursor: pointer; }}",
        f".{c}__num:hover, .{c}__select:hover {{ border-color: var(--_fg); }}",
        # loading and error take the picture's place in the frame, in words
        f".{c}__wait, .{c}__error {{ margin: 0; font-size: 13px; line-height: 18px; text-align: center; overflow-wrap: anywhere; }} .{c}__wait {{ padding: 0 16px; }} "
        f".{c}__fail {{ display: grid; justify-items: center; gap: 8px; padding: 8px 16px; }}",
        f'.{c}[data-state="loading"] .{c}__stage::after {{ content: ""; position: absolute; inset-block-end: 0; inset-inline: 0; height: 3px; background: var(--_fg); animation: {c}-wait 1.1s ease-in-out infinite alternate; }}',
        f"@keyframes {c}-wait {{ to {{ opacity: .15; }} }}",
    ]
    lines += [x.replace("{c}", c) for x in L["rules"]]
    lines += [
        f"@media (pointer: coarse) {{ .{c}__box {{ --_hit: 44px; --_hs: 12px; }} {btn()}, .{c}__ratio, .{c}__range, .{c}__num, .{c}__select {{ min-height: 44px; }} .{c}__turn {{ min-width: 44px; }} }}",
        f'@media (prefers-reduced-motion: reduce) {{ {btn()}, .{c}__ratio, .{c}__grid, .{c}__handle::after {{ transition: none; }} .{c}__box:hover {{ --_hg: 0px; }} {btn(":active")} {{ translate: none; }} '
        f'.{c}[data-state="loading"] .{c}__stage::after {{ animation: none; }} }}',
        f"@media (forced-colors: active) {{ .{c} {{ --_fg: CanvasText; --_bg: Canvas; --_mut: CanvasText; --_edge: CanvasText; --_on: Highlight; --_ring: Highlight; }} .{c}__pic, .{c}__range {{ forced-color-adjust: none; }} "
        f".{c}__stage {{ border: 1px solid CanvasText; }} .{c}__box {{ border: 2px solid Highlight; }} .{c}__box:focus-visible {{ outline: 3px solid CanvasText; outline-offset: -5px; }} "
        f".{c}__handle::after {{ forced-color-adjust: none; background: ButtonText; box-shadow: 0 0 0 1px Canvas; }} "
        f".{c}__ratio:has(:checked) {{ border-color: Highlight; background: Highlight; color: HighlightText; }} {btn()} {{ border: 1px solid ButtonText; }} }}",
    ]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
# The picture is 1600 × 1200 pixels. box is the crop box in percent of the picture as it is shown: left, top, width,
# height. zoom magnifies the picture under the box, pan is how far it has slid (percent of the frame), turn is 0, 90,
# 180 or 270. ratio is "free" or "16:9"; ratios are the choices offered.
BASE = dict(
    title="Crop photo", alt="Your picture: hills above a lake", scene="lake", natural="1600 1200",
    box="10 10 80 80", zoom="1", pan="0 0", turn="0", ratio="free", round=False, state="",
    group="Crop controls", box_label="Crop area", box_role="crop box", box_text="{w} by {h} at {x}, {y}",
    hint="Drag the box, or use the arrow keys. Shift + arrow keys resize it.",
    hint_off="Cropping needs JavaScript. Without it, the whole picture is used.",
    ratio_label="Aspect ratio", ratios=[["free", "Free"], ["1:1", "1:1"], ["4:3", "4:3"], ["16:9", "16:9"]],
    zoom_label="Zoom", zoom_text="{n}%", left="Rotate left", right="Rotate right",
    fields_label="Crop box, in percent of the picture", fields=[["x", "Left"], ["y", "Top"], ["w", "Width"], ["h", "Height"]],
    size_text="{w} × {h} px", reset="Reset", apply="Apply", applied="Applied",
    say="Crop {w} by {h}, {ratio}", say_reset="Crop reset.", say_applied="Crop applied.",
    wait="Loading picture…", error="This picture couldn't be loaded.", retry="Try again",
    nojs=False, title_on=True, grid_on=True, ratios_on=True, ratio_ui="chips", zoom_on=True, turn_on=True, fields_on=False, size_on=True,
)
HANDLES = ["nw", "ne", "se", "sw"]
SIDES = ["n", "e", "s", "w"]


def esc(s):
    return _h.escape(str(s))


def pixels(m):
    """The crop in the picture's own pixels, as the picture is turned: left, top, width, height."""
    nw, nh = (int(v) for v in str(m["natural"]).split())
    if str(m["turn"]) in ("90", "270"):
        nw, nh = nh, nw
    b = [float(v) for v in str(m["box"]).split()]
    p = [float(v) for v in str(m["pan"]).split()]
    z = float(m["zoom"])
    return (int((50 + (b[0] - 50 - p[0]) / z) / 100 * nw + 0.5), int((50 + (b[1] - 50 - p[1]) / z) / 100 * nh + 0.5),
            int(b[2] / 100 * nw / z + 0.5), int(b[3] / 100 * nh / z + 0.5))


def render(look, m, uid="crop"):
    """HTML for one look in one state. m is BASE, then the look's own controls, then the content, the panel choices,
    the state and the parts. The markup is what ships before cropper.js runs: the box hidden, the controls disabled.
    uid names the ids (title, hint, error) and the radio group: two croppers on a page need two uids."""
    m = {**BASE, **look.get("m", {}), **m}
    c = f"crop-{look['id']}"
    state, ratio = str(m.get("state") or ""), str(m["ratio"])
    nat, box, pan = str(m["natural"]).split(), str(m["box"]).split(), str(m["pan"]).split()
    x, y, w, h = pixels(m)
    rname = ratio
    for r in m["ratios"]:
        if r[0] == ratio:
            rname = r[1]
    fill = lambda k: esc(str(m[k]).replace("{w}", str(w)).replace("{h}", str(h)).replace("{x}", str(x)).replace("{y}", str(y)).replace("{ratio}", rname))
    attrs = [f'class="{c}"']
    if m.get("lang"):
        attrs.append(f'lang="{m["lang"]}"')
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    attrs.append('role="group"')
    attrs.append(f'aria-labelledby="{uid}-title"' if m.get("title_on") else f'aria-label="{esc(m["title"])}"')
    if state == "disabled":
        attrs.append('aria-disabled="true"')
    if not m.get("nojs"):
        attrs.append('data-ug="cropper"')
    attrs.append(f'data-natural="{nat[0]} {nat[1]}" data-box="{" ".join(box)}" data-zoom="{m["zoom"]}" data-pan="{" ".join(pan)}" data-turn="{m["turn"]}" data-ratio="{esc(ratio)}"')
    if m.get("round"):
        attrs.append('data-mask="round"')
    if state in ("dragging", "loading", "error"):
        attrs.append(f'data-state="{state}"')
    attrs.append(f'style="--_nw: {nat[0]}; --_nh: {nat[1]}; --_x: {box[0]}; --_y: {box[1]}; --_w: {box[2]}; --_h: {box[3]}; --_z: {m["zoom"]}; --_px: {pan[0]}; --_py: {pan[1]}; --_t: {m["turn"]}"')
    out = [f'<div {" ".join(attrs)}>']
    if m.get("title_on"):
        out.append(f'  <p class="{c}__title" id="{uid}-title">{esc(m["title"])}</p>')
    gone = state in ("loading", "error")
    out.append(f'  <div class="{c}__stage"{" aria-busy=" + chr(34) + "true" + chr(34) if state == "loading" else ""}>')
    out.append(f'    <div class="{c}__canvas"{" hidden" if gone else ""}>')
    out.append("      " + PIC.replace("{c}", c).replace("{alt}", esc(m["alt"])).replace("{p}", SCENES[m["scene"]]))
    out.append(f'      <div class="{c}__box" role="slider" aria-label="{esc(m["box_label"])}" aria-roledescription="{esc(m["box_role"])}" aria-valuemin="0" aria-valuemax="100" aria-valuenow="{box[2]}" '
               f'aria-valuetext="{fill("box_text")}" data-text="{esc(m["box_text"])}" aria-describedby="{uid}-hint"{" aria-disabled=" + chr(34) + "true" + chr(34) if state == "disabled" else ""} hidden>')
    if m.get("grid_on"):
        out.append(f'        <span class="{c}__grid" aria-hidden="true"></span>')
    if look.get("tag"):
        out.append(f'        <span class="{c}__tag" aria-hidden="true">{w} × {h}</span>')
    out.append("        " + "".join(f'<span class="{c}__handle" data-handle="{d}" aria-hidden="true"></span>' for d in HANDLES + (SIDES if look.get("sides") else [])))
    out.append("      </div>")
    out.append("    </div>")
    out.append(f'    <p class="{c}__wait"{"" if state == "loading" else " hidden"}>{esc(m["wait"])}</p>')
    out.append(f'    <div class="{c}__fail"{"" if state == "error" else " hidden"}>{icon("alert", c + "__warn")}<p class="{c}__error" id="{uid}-error">{esc(m["error"])}</p>'
               f'<button class="{c}__retry" type="button" aria-describedby="{uid}-error">{esc(m["retry"])}</button></div>')
    out.append("  </div>")
    out.append(f'  <p class="{c}__hint" id="{uid}-hint" data-ready="{esc(m["hint"])}">{esc(m["hint_off"])}</p>')
    out.append(f'  <fieldset class="{c}__controls" aria-label="{esc(m["group"])}" disabled>')
    if m.get("ratios_on") and m["ratio_ui"] == "select":
        opts = "".join(f'<option value="{esc(r[0])}"{" selected" if r[0] == ratio else ""}>{esc(r[1])}</option>' for r in m["ratios"])
        out.append(f'    <label class="{c}__shape"><span class="{c}__shape-name">{esc(m["ratio_label"])}</span><select class="{c}__select">{opts}</select></label>')
    elif m.get("ratios_on"):
        out.append(f'    <fieldset class="{c}__ratios"><legend class="{c}__legend">{esc(m["ratio_label"])}</legend>')
        for r in m["ratios"]:
            glyph = ""
            if look.get("glyph"):
                glyph = f'<span class="{c}__glyph" aria-hidden="true" style="--_ga: {r[0].replace(":", " / ") if ":" in r[0] else "4 / 3"}"></span>'
            out.append(f'      <label class="{c}__ratio"><input class="{c}__pick" type="radio" name="{uid}-ratio" value="{esc(r[0])}"{" checked" if r[0] == ratio else ""}>'
                       f'{glyph}<span class="{c}__ratio-name">{esc(r[1])}</span></label>')
        out.append("    </fieldset>")
    if m.get("zoom_on"):
        z = float(m["zoom"])
        pct = str(m["zoom_text"]).replace("{n}", str(int(z * 100 + 0.5)))
        out.append(f'    <label class="{c}__zoom"><span class="{c}__zoom-name">{esc(m["zoom_label"])}</span><input class="{c}__range" type="range" min="1" max="3" step="0.1" value="{m["zoom"]}" '
                   f'aria-valuetext="{esc(pct)}" data-text="{esc(m["zoom_text"])}" style="--_p: {int((z - 1) / 2 * 100 + 0.5)}%"></label>')
    if m.get("turn_on"):
        out.append(f'    <span class="{c}__turns"><button class="{c}__turn" type="button" data-rotate="-90" aria-label="{esc(m["left"])}">{icon("left")}</button>'
                   f'<button class="{c}__turn" type="button" data-rotate="90" aria-label="{esc(m["right"])}">{icon("right")}</button></span>')
    if m.get("fields_on"):
        out.append(f'    <fieldset class="{c}__fields"><legend class="{c}__legend">{esc(m["fields_label"])}</legend>')
        for i, f in enumerate(m["fields"]):
            out.append(f'      <label class="{c}__field"><span class="{c}__field-name">{esc(f[1])}</span><input class="{c}__num" type="number" min="0" max="100" step="1" value="{box[i]}" data-field="{f[0]}"></label>')
        out.append("    </fieldset>")
    if m.get("size_on"):
        out.append(f'    <span class="{c}__size" data-text="{esc(m["size_text"])}">{fill("size_text")}</span>')
    out.append(f'    <span class="{c}__acts"><button class="{c}__reset" type="button">{esc(m["reset"])}</button>'
               f'<button class="{c}__apply" type="button" data-done="{esc(m["applied"])}">{esc(m["apply"])}</button></span>')
    out.append("  </fieldset>")
    out.append(f'  <p class="{c}__status" role="status" data-text="{esc(m["say"])}" data-free="{esc(m["ratios"][0][1])}" data-reset="{esc(m["say_reset"])}" data-applied="{esc(m["say_applied"])}"></p>')
    out.append("</div>")
    return "\n".join(out)


def named(html):
    """The cropper is a named group; the picture is a named image and carries no URL; the crop box is a named slider
    that says its value in words and is described by the hint; the controls ship inside one disabled fieldset; every
    button has a name or text; every range, number field and select sits in a label with text; every radio has text
    and the group a legend; and there is one status line."""
    root = _re.match(r"<div\b[^>]*>", html)
    if not root or 'role="group"' not in root.group(0) or not _re.search(r'aria-label(ledby)?="[^"]+"', root.group(0)):
        return False
    pic = _re.search(r'<svg class="[^"]+__pic"[^>]*>', html)
    if not pic or not _re.search(r'role="img" aria-label="[^"]+"', pic.group(0)) or _re.search(r"\s(src|href)=|url\(", html):
        return False
    box = _re.search(r'<div class="[^"]+__box"[^>]*>', html)
    if not box or any(not _re.search(rf'\s{a}="[^"]+"', box.group(0)) for a in ("role", "aria-label", "aria-valuenow", "aria-valuetext", "aria-describedby")) or " hidden" not in box.group(0):
        return False
    if not _re.search(r'<fieldset class="[^"]+__controls" aria-label="[^"]+" disabled>', html) or not _re.search(r'__hint" id="[^"]+" data-ready="[^"]+">[^<\s]', html):
        return False
    for b in _re.findall(r"<button\b[^>]*>.*?</button>", html, flags=_re.S):
        if not _re.search(r'aria-label="[^"]+"', b) and not _re.sub(r"<[^>]+>", "", b).strip():
            return False
    labels = _re.findall(r"<label\b[^>]*>.*?</label>", html, flags=_re.S)
    if any(not _re.sub(r"<option\b.*?</option>|<[^>]+>", "", s, flags=_re.S).strip() for s in labels):
        return False
    if len(_re.findall(r"<(?:input|select)\b", html)) != sum(len(_re.findall(r"<(?:input|select)\b", s)) for s in labels):
        return False
    if html.count("<legend") != html.count("<fieldset") - 1:
        return False
    return html.count('role="status"') == 1


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = ("[hidden]", "direction: ltr", "container-type: size", '[data-turn="90"]', '[data-mask="round"]', '[data-state="dragging"]', '[data-state="loading"]',
                'aria-disabled="true"', ":disabled", ":has(:checked)", "touch-action: none", "tabular-nums", "::-webkit-slider-thumb", "::-moz-range-thumb", ":dir(rtl)",
                ":hover", ":active", "focus-visible", "pointer: coarse", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="dragging", name="Dragging", m=dict(state="dragging", box="16 20 62 66")),
    dict(id="zoomed", name="Zoomed", m=dict(zoom="2")),
    dict(id="locked-ratio", name="Locked ratio", m=dict(ratio="16:9", box="10 20 80 60")),
    dict(id="loading", name="Loading", m=dict(state="loading")),
    dict(id="error", name="Error", m=dict(state="error")),
    dict(id="disabled", name="Disabled", m=dict(state="disabled")),
]
PARITY_STATES = ("default", "zoomed", "locked-ratio", "error")
FORCE_FIRST = ("__box", "__box", "")   # Hover and Focus are drawn on the crop box alone, not on every control at once

CONTENT = [
    dict(id="long", name="Long text", m=dict(
        title="Crop the photo that appears beside your name in comments, mentions and the team directory",
        alt="Your picture: hills above a lake, with a small boat near the shore in the early morning",
        hint="Drag the box or one of its corners to choose the part to keep, or use the arrow keys to move it. Hold Shift with an arrow key to make it larger or smaller.",
        hint_off="Cropping needs JavaScript, which is switched off or hasn't loaded. Without it, the whole picture is used as it is.",
        reset="Reset to the whole picture", apply="Apply and continue",
        error="This picture couldn't be loaded. It may have been moved, or the connection dropped while it was on its way.")),
    dict(id="translated", name="Translated (German)", m=dict(
        lang="de", title="Foto zuschneiden", alt="Ihr Bild: Hügel über einem See", group="Zuschneide-Steuerung", box_label="Ausschnitt", box_role="Zuschnittrahmen",
        box_text="{w} mal {h} bei {x}, {y}", hint="Ziehen Sie den Rahmen oder nutzen Sie die Pfeiltasten. Umschalt + Pfeiltasten ändern die Größe.",
        hint_off="Zuschneiden benötigt JavaScript. Ohne JavaScript wird das ganze Bild verwendet.",
        ratio_label="Seitenverhältnis", ratios=[["free", "Frei"], ["1:1", "1:1"], ["4:3", "4:3"], ["16:9", "16:9"]],
        zoom_label="Zoom", left="Nach links drehen", right="Nach rechts drehen",
        fields_label="Zuschnittrahmen, in Prozent des Bildes", fields=[["x", "Links"], ["y", "Oben"], ["w", "Breite"], ["h", "Höhe"]],
        reset="Zurücksetzen", apply="Übernehmen", applied="Übernommen",
        say="Ausschnitt {w} mal {h}, {ratio}", say_reset="Ausschnitt zurückgesetzt.", say_applied="Ausschnitt übernommen.",
        wait="Bild wird geladen…", error="Dieses Bild konnte nicht geladen werden.", retry="Erneut versuchen")),
    dict(id="rtl", name="Right to left (Arabic)", m=dict(
        lang="ar", dir="rtl", title="قص الصورة", alt="صورتك: تلال فوق بحيرة", group="عناصر التحكم في القص", box_label="منطقة القص", box_role="إطار القص",
        box_text="{w} في {h} عند {x}، {y}", hint="اسحب الإطار أو استخدم مفاتيح الأسهم. Shift مع مفاتيح الأسهم يغيّر الحجم.",
        hint_off="القص يحتاج إلى JavaScript. بدونه تُستخدم الصورة كاملة.",
        ratio_label="نسبة الأبعاد", ratios=[["free", "حر"], ["1:1", "1:1"], ["4:3", "4:3"], ["16:9", "16:9"]],
        zoom_label="تكبير", left="تدوير لليسار", right="تدوير لليمين",
        fields_label="إطار القص، بالنسبة المئوية من الصورة", fields=[["x", "اليسار"], ["y", "الأعلى"], ["w", "العرض"], ["h", "الارتفاع"]],
        size_text="{w} × {h} بكسل", reset="إعادة ضبط", apply="تطبيق", applied="تم التطبيق",
        say="القص {w} في {h}، {ratio}", say_reset="أُعيد ضبط القص.", say_applied="تم تطبيق القص.",
        wait="جارٍ تحميل الصورة…", error="تعذّر تحميل هذه الصورة.", retry="حاول مرة أخرى")),
]

CONTROLS = [
    dict(id="set", name="Controls", default="look", options=[
        dict(id="look", name="As the look has them", m={}),
        dict(id="all", name="All", m=dict(ratios_on=True, zoom_on=True, turn_on=True, fields_on=True, size_on=True)),
        dict(id="few", name="Essential", m=dict(turn_on=False, fields_on=False, size_on=False))]),
    dict(id="ratios", name="Ratios as", default="look", options=[
        dict(id="look", name="As the look has them", m={}),
        dict(id="chips", name="Radios", m=dict(ratio_ui="chips")),
        dict(id="select", name="A select", m=dict(ratio_ui="select"))]),
]

PARTS = [
    dict(id="title", name="Title", on=True, m=dict(title_on=True), off=dict(title_on=False)),
    dict(id="grid", name="Grid lines", on=True, m=dict(grid_on=True), off=dict(grid_on=False)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Picture, crop box and hint", "what is cropped and how to move it")
WIDTH_LABEL = "Container width"
ANATOMY_DEMO = dict(fields_on=True)
ANATOMY_BOX = "__stage"
ANATOMY_SIDES = {"__title": "left", "__pic": "left", "__box": "top", "__handle": "right", "__grid": "right", "__hint": "left", "__ratios": "left", "__range": "left",
                 "__turn": "right", "__fields": "left", "__size": "left", "__reset": "top", "__apply": "right"}
ANATOMY_PICK = {"__handle": 1, "__turn": 0}   # one handle and one Rotate button, not all of them
JS = dict(file="cropper.js", parts=["*"], required=True,
          note="The picture is the gallery's drawing: put your <img> in its place and set data-natural to its size in pixels. The crop box, its keys, the controls and the status line need",
          facts="shows the crop box and enables the controls: drag, arrow keys, a click to centre, ratios, zoom, rotate and typed numbers, all kept inside the picture. It says the result once when a change stops and fires ug:crop with the crop as numbers; it never exports pixels")


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel choices, then state, then the parts switched on.
    The page's render-cropper.js composes the same way; tools/check.py compares the two."""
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
    """What render-cropper.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG, pic=PIC, scenes=SCENES, handles=HANDLES, sides=SIDES,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[{k: L[k] for k in ("id", "m", "glyph", "tag", "sides") if k in L} for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
_DE, _AR = CONTENT[1]["m"], CONTENT[2]["m"]
FACE = dict(scene="portrait", alt="Your picture: a person facing the camera", title="Profile photo")
EDGES = [
    dict(id="keyboard", title="Arrow keys on the crop box", why="A crop box that only answers to a mouse leaves out everyone who works from the keyboard, and anyone who needs a steadier way to make a small move.",
         rule="The crop box is one Tab stop: a slider named Crop area. The arrow keys move it by 1% of the picture; Shift with an arrow key resizes it from its top left corner, so → and ↓ grow it and ← and ↑ shrink it. Esc during a drag puts the box back. Zoom, the ratios, Rotate, Reset and Apply are native controls and keep their own keys.",
         ms=[{}]),
    dict(id="no-drag-needed", title="Nothing needs a drag", why="Dragging is hard or impossible with a head pointer, a switch, voice control or a tremor, and it is the only gesture most croppers offer (WCAG 2.5.7).",
         rule="Every result of a drag has a way without one. A click or tap on the picture centres the box there. The ratios are native radios, zoom is a native range whose track can be clicked, Rotate is two buttons, and Left, Top, Width and Height are number fields that set the box in percent of the picture. Switch the fields on wherever exact or pointer-only cropping matters.",
         ms=[dict(fields_on=True)]),
    dict(id="announce", title="Said once, when you stop", why="A live region that follows a drag would read a new size at every pixel, and never finish a sentence.",
         rule="One role=\"status\" line says the result in words, “Crop 1280 by 720, 16:9”, when the change stops: as the pointer lifts, or 0.6 seconds after the last key or slider step. While the crop box itself has focus its own value is read instead (“1280 by 720 at 160, 240”), so nothing is said twice. Reset and Apply say what they did.",
         ms=[dict(ratio="16:9", box="10 20 80 60")]),
    dict(id="bounds", title="The box stays on the picture", why="A crop that hangs over the edge asks for pixels that don't exist, and the server fills them with black or fails.",
         rule="The box stops at the picture's edges, whether it is dragged, moved with keys or typed. When the picture is zoomed in and the box reaches the edge of the frame, the picture slides under it instead, until the picture's own edge arrives.",
         ms=[dict(box="0 0 56 62")]),
    dict(id="min-size", title="A smallest size", why="A box dragged down to nothing can't be picked up again, and a crop a few pixels wide is never what was meant.",
         rule="The box is never smaller than 20% of the picture's width and height, or the room two handles need on screen, whichever is larger. Dragging a handle past that point does nothing more.",
         ms=[dict(box="40 40 20 20")]),
    dict(id="aspect-lock", title="Locked ratios", why="A cover or an avatar slot has one shape, and a crop that doesn't match it is stretched or cropped a second time by the page.",
         rule="With 1:1, 4:3 or 16:9 chosen, the box keeps that shape from every handle, from Shift with an arrow key and from the number fields: the other side follows. Choosing a ratio refits the box around its centre; Free lets each side move alone. For a slot with one shape, set data-ratio on the root and leave the ratio control out.",
         ms=[dict(ratio="1:1", box="20 10 60 80"), dict(ratio="16:9", box="10 20 80 60")]),
    dict(id="zoom", title="Zoom without a pinch", why="A pinch or a scroll wheel is a gesture some people can't make, and no keyboard has one.",
         rule="Zoom is a native range from 100% to 300%: the arrow keys, Home and End work, and it says its value as a percentage. It magnifies the picture around the middle of the crop box; the box stays where it is, and the size shows how many of the picture's pixels are now inside it.",
         ms=[dict(zoom="2")]),
    dict(id="rotate", title="Rotate in quarter turns", why="Phone photos and scans arrive on their side, and a free-angle dial is hard to set exactly.",
         rule="Two buttons turn the picture 90° left or right. The crop turns with the picture, and is refitted if a ratio is locked. The frame keeps its size and the turned picture sits whole inside it, so nothing under the cropper moves.",
         ms=[dict(turn="90")]),
    dict(id="round-mask", title="A circle for profile photos", why="A profile photo is shown in a circle, and a square box hides what the circle will cut from its corners.",
         rule="data-mask=\"round\" on the root draws the box as a circle and locks it to 1:1. The output is still a square: the left, top, width and height of the circle's bounding box. Round it where it is shown, with border-radius: 50%.",
         ms=[dict(FACE, round=True, ratio="1:1", box="20 10 60 80", ratios_on=False, say="Crop {w} by {h}, circle")]),
    dict(id="output", title="Numbers out, never pixels", why="A script that exports an image has to pick a format, a quality and a size limit, and those belong to the product, not to a cropper.",
         rule="cropper.js draws and uploads nothing. When a change stops it writes data-crop on the root (left, top, width and height in percent of the picture as it is turned), keeps data-zoom and data-turn up to date, and fires a ug:crop event with the same numbers, the size in pixels and applied: false. Apply fires it again with applied: true. Crop on the server, or with a canvas, from those numbers.",
         ms=[{}]),
    dict(id="no-src", title="No image in the copied code", why="The gallery ships no image files and no URLs, and a cropper that looks finished would be pasted with the drawing still inside it.",
         rule="The picture in the code is an inline SVG drawing. Replace it with your <img> carrying the same __pic class, and set data-natural to its width and height in pixels; from a loaded <img> the script reads them itself. Until cropper.js runs, the crop box is hidden, every control is disabled and the hint says so, as in the second example here: nothing pretends to work.",
         ms=[{}, dict(nojs=True)]),
    dict(id="touch-size", title="Handles a finger can hit", why="A 10px handle is a fair target for a mouse and a miss for a thumb.",
         rule="Each handle is drawn at 10px inside a 24px hit area; where the pointer is coarse it is 12px inside 44px. Buttons, ratios, number fields and the zoom track are 36px tall, 44px on touch screens. A touch on the box never scrolls the page (touch-action: none); a touch on the rest of the picture still does.",
         ms=[{}]),
    dict(id="translation", title="30% longer when translated", why="German and Finnish run long, and a script that writes English into the page breaks the translation.",
         rule="Ratios are numbers and Rotate is two icons named in aria-label, so only the title, the hint, Reset and Apply can grow: they wrap, and the controls wrap to more rows. Every word the script uses comes from the markup: data-ready on the hint, data-text on the box, the zoom range, the size and the status line, data-done on Apply, data-reset and data-applied on the status line.",
         ms=[dict(_DE)]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the page mirrors, but a photograph doesn't: a crop measured from the right would cut the wrong side.",
         rule="The title, the hint and the controls follow the page's direction, and the zoom range fills from the right. The picture area is direction: ltr in every language: Left is measured from the left, and the ← key moves the box left.",
         ms=[dict(_AR)]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours drop box-shadows, and the cover over the part being cut is one: the box would be a thin line on a full picture.",
         rule="The box gets a 2px Highlight border and its handles become ButtonText squares; the picture keeps its own colours. The chosen ratio is filled with Highlight, buttons get ButtonText borders, and focus on the box is a CanvasText ring inside the Highlight border.",
         ms=[dict(ratio="4:3")]),
    dict(id="reduced-motion", title="Reduced motion", why="A frame that pulses while it loads and handles that swell under the pointer are movement beside the picture someone is studying.",
         rule="Under prefers-reduced-motion the loading pulse stops, the grid lines appear without a fade, handles keep their size on hover and buttons don't move when pressed. The box still follows the pointer and the keys: that is the task, not decoration.",
         ms=[dict(state="loading"), dict(state="dragging", box="16 20 62 66")]),
]

SPEC = dict(
    use=["Choosing the part of a picture to keep before it is saved: a profile photo, a cover image, a product shot, a scanned page.",
         "A slot with one fixed shape, where the person should see what will be cut before it happens."],
    avoid=[("Looking at a picture larger", "a lightbox"),
           ("A slot where any centred crop will do", "no cropper: object-fit: cover, with object-position if the subject is off centre"),
           ("Changing colour or exposure, or drawing on the picture", "an image editor; a cropper only chooses a rectangle"),
           ("Choosing which file to send", "a file upload first, then the cropper on the chosen file")],
    anatomy=[("Title", "__title", "Optional", "What is being cropped, as text. It names the group; without it the root carries aria-label."),
             ("Picture", "__pic", "Required", "The gallery's drawing in inline SVG, named for screen readers. Put your <img> here with the same class."),
             ("Crop box", "__box", "Required", "One Tab stop with role=\"slider\": arrow keys move it, Shift with an arrow key resizes it. Shipped hidden; cropper.js shows it."),
             ("Handles", "__handle", "Required", "Pointer targets on the corners (and the sides in two looks): 10px drawn, 24px to hit, 44px on touch screens. Hidden from screen readers."),
             ("Grid", "__grid", "Optional", "Lines at the thirds, shown while the box is dragged or has focus."),
             ("Hint", "__hint", "Required", "Says that cropping needs JavaScript until the script runs, then how to move the box. It is the box's description."),
             ("Ratios", "__ratios", "Optional", "Native radios in a fieldset with a legend: Free, 1:1, 4:3, 16:9. A native select in the Darkroom look."),
             ("Zoom", "__range", "Optional", "A native range input, 100% to 300%, that says its value as a percentage."),
             ("Rotate", "__turn", "Optional", "Two buttons named Rotate left and Rotate right: 90° each."),
             ("Number fields", "__fields", "Optional", "Left, Top, Width and Height in percent of the picture: the crop without a pointer at all."),
             ("Size", "__size", "Optional", "The crop in the picture's own pixels, in tabular numerals."),
             ("Reset", "__reset", "Required", "Back to the box, zoom, turn and ratio the markup started with."),
             ("Apply", "__apply", "Required", "Fires ug:crop with applied: true. What happens next is the product's.")],
    keys=[("Tab / Shift+Tab", "Moves through the crop box, the ratios (one stop), zoom, Rotate left, Rotate right, the number fields, Reset and Apply."),
          ("← → ↑ ↓", "On the crop box: moves it by 1% of the picture. On the ratios: chooses the next one. On zoom: 10% in or out. In a number field: 1% up or down."),
          ("Shift + ← → ↑ ↓", "On the crop box: resizes it from its top left corner. → and ↓ grow it, ← and ↑ shrink it; with a ratio locked the other side follows."),
          ("Home / End", "On zoom: 100% or 300%."),
          ("Enter or Space", "Presses Rotate, Reset, Apply or Try again."),
          ("Esc", "During a drag: puts the box back where it was.")],
    sr=[("The cropper", "“Crop photo, group.”"),
        ("Crop box", "“Crop area, crop box, 1280 by 960 at 160, 120. Drag the box, or use the arrow keys. Shift + arrow keys resize it.”"),
        ("After a change", "Once, when it stops: “Crop 1280 by 720, 16:9.” While the crop box has focus, its new value is read instead."),
        ("Ratios", "“Aspect ratio, group. Free, radio button, checked, 1 of 4.”"),
        ("Zoom", "“Zoom, slider, 150%.”"),
        ("Rotate", "“Rotate left, button.” Then the new crop is said."),
        ("Apply", "“Apply, button.” After a press: “Crop applied. Crop 1280 by 720, 16:9.”"),
        ("Error", "“This picture couldn't be loaded.” is read as the description of Try again, and said once when it happens."),
        ("Without the script", "The picture, then “Cropping needs JavaScript. Without it, the whole picture is used.” The controls are read as unavailable.")],
    responsive=[("Width", "Each look has its own width, from 400 to 640px, and never exceeds its container."),
                ("Frame", "The picture area keeps the picture's own ratio. Rotating turns the picture inside it, so the height never changes."),
                ("Wrapping", "The controls wrap to more rows in the same order; the Side panel look stacks under 500px of its own width."),
                ("Touch", "Handles have a 44px hit area and controls are 44px tall where the pointer is coarse. Only the box stops the page from scrolling."),
                ("Zoom 200%", "Text reflows and the controls wrap; the picture and the box scale together because the box is placed in percent."),
                ("High contrast", "System colours for the box, the handles, the chosen ratio and the buttons; the picture keeps its own.")],
    dos=[(dict(ratios_on=False, zoom_on=False, turn_on=False, size_on=False, hint="Drag the box to choose the part to keep."), "Don't make a drag the only way to set the crop.",
          dict(fields_on=True), "Do give every drag another way: keys, ratios, zoom, Rotate and typed numbers."),
         (dict(FACE, ratio="1:1", box="20 10 60 80", ratios_on=False), "Don't crop a photo with a square box when it will be shown in a circle.",
          dict(FACE, round=True, ratio="1:1", box="20 10 60 80", ratios_on=False, say="Crop {w} by {h}, circle"), "Do draw the mask in the shape it will be shown in. The output stays a square."),
         (dict(size_on=False, zoom="2"), "Don't hide how large the result is: a zoomed crop can be too small to use.",
          dict(zoom="2"), "Do show the size in the picture's own pixels as it changes.")],
)
