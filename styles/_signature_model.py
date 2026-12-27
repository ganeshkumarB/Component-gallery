"""Signature pads, covered end to end: one anatomy (a title, the sentence the signature agrees to, a native radio pair
for the two ways to sign, a pad holding an inline SVG to draw on and a text field to type in, a baseline with its
mark, the printed name and date, a hint, an error, Undo, Clear and one primary button, one status line), six looks,
every state and the edge cases of asking for a signature. Rendered by render() here and, in the browser, by
src/assets/js/render-signature.js (a line-for-line port; tools/check.py compares the two).

Anatomy:  <form class="sig-{look}" [lang] [dir] data-ug="signature" data-start="draw|type" [data-state] [aria-disabled]
                aria-labelledby [aria-describedby] action method="post">
            <div __head> <h3 __title id>
              [<fieldset __modes aria-describedby> <legend __legend>Sign by</legend>
                 <label __mode> <input __pick type="radio" name="{uid}-mode" value="draw" disabled> <span __mode-name>Draw</span> </label>
                 <label __mode> <input __pick type="radio" name="{uid}-mode" value="type" checked> <span __mode-name>Type</span> </label> </fieldset>] </div>
            [<p __terms id>By adopting a signature, I agree to …</p>]
            <div __pad>
              [<div __draw hidden> <svg __surface viewBox="0 0 600 200" role="img" aria-label data-empty data-drawn aria-describedby tabindex="-1">
                 <path __stroke d> … </svg> <span __cue aria-hidden>Sign here</span> </div>]
              [<label __typed> <span __label>Type your full name</span> <input __input type="text" name="signature" required aria-describedby> </label>]
              <span __line aria-hidden>×</span>                         the baseline and its mark
            </div>
            [<p __who> <span __name>Maya Lindqvist</span> <time __date datetime>3 March 2026</time> </p>]
            <p __hint id data-draw data-type>Type your full name to sign. Drawing needs JavaScript.</p>
            <p __error id data-draw data-type hidden></p>
            <div __acts> [<button __undo type="button" hidden>] <button __clear type="button" hidden> <button __adopt type="submit"> </div>
            [<input __store type="hidden" name="strokes">]
            <p __status role="status" data-added data-undone data-cleared data-restored>
          </form>
The markup alone is a working form: Type is chosen, the name field is required and the button posts it. Draw is in
the markup but disabled, the drawing surface, Undo and Clear carry hidden, and the hint says that drawing needs
JavaScript. signature.js enables Draw, appends a <path> per stroke from Pointer Events, and on Adopt fires ug:sign
with the mode, the typed name, the strokes as path data and the time. There is no canvas, no image and no data URL.
Every person, company and document here is invented.
"""
import html as _h
import re as _re

# A sample signature in the pad's 600 × 200 space: three strokes that sit on the baseline at y = 152.
SIGN = ["M92 132c6-30 18-72 30-72 12 0 2 58 12 70 8-26 18-62 30-62 12 0 4 50 12 62 4 6 12 6 20-2 10-10 14-28 4-30-12-2-16 26-4 32 10 4 22-8 30-24 4-8 8-8 8 0 0 10-2 22 6 24 10 2 18-14 28-26-6 14-6 26 4 26 12 0 22-18 34-28-8 12-8 28 6 28 16 0 30-16 52-22",
        "M392 96c-22-4-34 18-26 34 8 14 34 8 38-12 4-16-8-26-18-22 14 6 34 2 44-8 10-10 12-36 4-38-10-2-14 30-10 60 2 16 14 16 26 4 14-14 30-22 56-24",
        "M150 160c80-10 190-14 330-6"]
# The same signature part of the way through its first stroke
PART = ["M92 132c6-30 18-72 30-72 12 0 2 58 12 70 8-26 18-62 30-62 12 0 4 50 12 62 4 6 12 6 20-2 10-10 14-28 4-30-12-2-16 26-4 32"]

SCRIPT = '"Snell Roundhand", "Segoe Script", "Bradley Hand", "Lucida Handwriting", cursive'
SERIF = 'ui-serif, Georgia, "Times New Roman", serif'
MONO = "font-family: ui-monospace, SFMono-Regular, Menlo, monospace;"
ACCENT = "--_ab: var(--accent, #2f62e8); --_af: var(--on-accent, #ffffff);"
FOCUS = "outline: 2px solid var(--_ring); outline-offset: 2px;"
_HIDE = "position: absolute; inset-block-start: 24px; inset-inline-start: 24px; width: 1px; height: 1px; margin: 0; padding: 0; overflow: hidden; clip-path: inset(50%); white-space: nowrap;"
_ERR = "var(--_err, var(--danger, #b42318))"
# the title, the sentence and the switch as rows of the root, in that order: the switch sits right above the pad
STACK = ".{c}__head { display: contents; } .{c}__title { order: -3; } .{c}__terms { order: -2; } .{c}__modes { order: -1; }"
# a pad with no fill and no frame: the error is drawn on the line instead of around the pad
BARE = ('.{c}[data-state="error"] .{c}__pad { box-shadow: none; } .{c}[data-state="error"] .{c}__line { border-color: ' + _ERR + "; }")

# ------------------------------------------------------------------ looks (the skin over the anatomy)
# root: the look's variables and surface, written into the root rule (--_w width, --_bg fill, --_fg ink, --_mut muted
# ink, --_edge control borders at 3:1, --_ring focus, --_well the pad's fill, --_cue the ink of the words and the line
# on the pad, --_rule the baseline, --_err the error ink, --_ab / --_af the primary button's fill and ink, --_gap the
# space between rows). rules: its own CSS, {c} = the block, {btns…} = the three buttons. m: what it starts with.
LOOKS = [
    dict(id="card", name="Signing card", family="Card",
         root="--_w: 420px; " + ACCENT + " padding: calc(20px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 16px; background: var(--_bg); box-shadow: 0 1px 2px rgba(16, 24, 40, .04);",
         rules=[".{c}__modes { gap: 0; padding: 2px; border-radius: 999px; background: var(--_well); } .{c}__mode { border-color: transparent; border-radius: 999px; }"],
         note="The reference pad: a bordered card with Draw and Type as one pill switch beside the title, the pad as a soft well with the line and its mark, the printed name and date under it, two quiet buttons and an accent Adopt signature."),
    dict(id="clause", name="Contract line", family="Document",
         root="--_w: 460px; --_well: transparent; --_rule: var(--_fg); --_gap: calc(10px * var(--_k));",
         rules=[".{c}__title { font-family: " + SERIF + "; font-size: 18px; font-weight: 500; letter-spacing: 0; } .{c}__terms { color: var(--_fg); font-family: " + SERIF + "; font-size: 15px; line-height: 24px; }",
                ".{c}__modes { gap: 14px; } .{c}__mode { min-width: 0; padding: 0 2px; border: 0; border-block-end: 2px solid transparent; border-radius: 0; color: var(--_mut); }",
                ".{c}__mode:hover { border-color: var(--_edge); color: var(--_fg); }",
                ".{c}__mode:has(:checked) { border-color: var(--_fg); background: none; color: var(--_fg); }",
                ".{c}__pad { aspect-ratio: 4 / 1; border: 0; border-radius: 0; } .{c}__line, .{c}__cue, .{c}__label { inset-inline: 0; } .{c}__line { border-block-end-width: 2px; } .{c}__input { inset-inline: 0; width: 100%; }",
                BARE,
                ".{c}__name, .{c}__date { font-size: 12px; letter-spacing: .04em; text-transform: uppercase; } .{c}__undo, .{c}__clear { padding: 0 4px; border-color: transparent; text-decoration: underline; text-underline-offset: 3px; } .{c}__adopt { border-radius: 4px; }"],
         note="No surface at all: it sits in a contract as part of the page. The sentence is set in a serif, Draw and Type are two words with the chosen one underlined, the pad is only a heavy ink rule to sign on, and the name and date run under it in small capitals like a paper form."),
    dict(id="sheet", name="Touch sheet", family="Panel",
         root=("--_w: 400px; --_gap: calc(14px * var(--_k)); --_h: 48px; " + ACCENT + " padding: calc(20px * var(--_k)) 20px calc(24px * var(--_k)); border: 1px solid var(--line, #e5e7eb); "
               "border-radius: 22px 22px 0 0; background: var(--_bg); font-size: 15px;"),
         rules=[STACK + " .{c}__title { font-size: 18px; text-align: center; }",
                ".{c}__modes { gap: 0; padding: 3px; border-radius: 14px; background: var(--bg-2, #f4f5f7); } .{c}__mode { flex: 1 1 0; min-height: 44px; border-color: transparent; border-radius: 11px; font-size: 15px; }",
                ".{c}__mode:has(:checked) { border-color: var(--_edge); background: var(--_bg); color: var(--_fg); }",
                ".{c}__pad { --_base: 33%; margin-inline: -20px; aspect-ratio: 2 / 1; min-height: 160px; border-inline: 0; border-block-color: var(--line, #e5e7eb); border-radius: 0; }",
                ".{c}__line, .{c}__cue, .{c}__label { inset-inline: 24px; } .{c}__cue, .{c}__label { font-size: 13px; } .{c}__input { inset-inline: 24px; width: calc(100% - 48px); height: 56px; font-size: 36px; line-height: 56px; }",
                ".{c}__acts { gap: 10px; } .{c}__undo, .{c}__clear { flex: 1 1 0; border-radius: 12px; font-size: 15px; } .{c}__adopt { flex: 1 1 100%; min-height: 52px; margin: 0; border-radius: 14px; font-size: 16px; }"],
         note="A bottom sheet for a phone: the title centred, Draw and Type as two halves of one wide switch right above the pad, the pad running from edge to edge at twice the height, Undo and Clear at 48px and Adopt signature across the full width. Everything is sized for a thumb."),
    dict(id="field", name="Inline field", family="Inline", m=dict(mode="type"),
         root="--_w: 360px; --_well: var(--_bg); --_gap: calc(6px * var(--_k)); font-size: 13px;",
         rules=[".{c}__title { font-size: 13px; line-height: 20px; letter-spacing: 0; } .{c}__modes { gap: 0; } .{c}__mode { min-width: 0; padding: 0 8px; border: 0; border-radius: 6px; color: var(--_mut); font-size: 12px; }",
                ".{c}__mode:hover { color: var(--_fg); }",
                ".{c}__mode:has(:checked) { background: var(--bg-2, #f4f5f7); color: var(--_fg); text-decoration: underline; text-underline-offset: 4px; }",
                ".{c}__pad { aspect-ratio: auto; min-height: 0; height: 68px; border: 1px solid var(--_edge); border-radius: 10px; transition: height .2s; } .{c}__label { inset-block-start: 6px; }",
                '.{c}[data-mode="draw"] .{c}__pad { height: 132px; } .{c}:not([data-mode="draw"]) .{c}__line { display: none; }',
                '.{c}:not([data-mode="draw"]) .{c}__input { inset-block-end: 1px; height: 44px; padding-inline-start: 0; font-size: 24px; line-height: 44px; }',
                ".{c}__acts { gap: 6px; } .{c}__undo, .{c}__clear { padding: 0 8px; border-color: transparent; color: var(--_mut); }",
                "@media (prefers-reduced-motion: reduce) { .{c}__pad { transition: none; } }"],
         note="A signature as one more field in a form. It starts in Type: a compact bordered field where the name appears in a script face under a small label. Choosing Draw makes the same field grow into a pad with the line and its mark. Small text buttons keep it as quiet as the fields around it."),
    dict(id="ink", name="Night pad", family="Dark",
         root=("--_bg: #15171c; --_fg: #f4f5f7; --_mut: #b4b9c2; --_edge: #7d838f; --_ring: #ffffff; --_well: #0b0c0f; --_cue: #b4b9c2; --_err: #ff8a80; --_ab: #f4f5f7; --_af: #15171c; --_w: 420px; "
               "padding: calc(20px * var(--_k)); border: 1px solid #2c3038; border-radius: 18px; background: #15171c; color-scheme: dark;"),
         rules=[".{c}__modes { gap: 0; padding: 2px; border: 1px solid #2c3038; border-radius: 10px; } .{c}__mode { border-color: transparent; border-radius: 7px; }",
                ".{c}__pad { border-color: #2c3038; } .{c}__line { border-block-end-style: dashed; } .{c}__adopt { padding: 0 18px; border-radius: 999px; }",
                '.{c}[data-state="signed"] .{c}__line { border-block-end-style: solid; }',
                "@media (forced-colors: active) { .{c} { border-color: CanvasText; } }"],
         note="A fixed dark slab, the same on a light or a dark page, like a signing terminal: light ink on a near-black well, a dashed line that turns solid once the signature is adopted, and a white pill for Adopt signature. Fills and inks are both fixed."),
    dict(id="brutalist", name="Brutalist", family="Playful",
         root=("--_bg: color-mix(in srgb, var(--bg, #ffffff) 90%, #ffcd05); --_mut: var(--fg, #111318); --_edge: var(--fg, #111318); --_cue: var(--fg, #111318); --_well: var(--bg, #ffffff); --_w: 420px; " + ACCENT +
               " padding: calc(16px * var(--_k)); border: 2px solid var(--_fg); background: var(--_bg); box-shadow: 4px 4px 0 var(--_fg); " + MONO),
         rules=[".{c}__title { letter-spacing: .04em; text-transform: uppercase; } .{c}__modes { gap: 0; } .{c}__mode + .{c}__mode { margin-inline-start: -2px; }",
                ".{c}__mode, .{c}__pad, {btns} { border: 2px solid var(--_fg); border-radius: 0; } .{c}__line { border-block-end: 2px dashed var(--_fg); font-weight: 700; }",
                ".{c}__adopt { box-shadow: 3px 3px 0 var(--_fg); letter-spacing: .04em; text-transform: uppercase; transition: translate .12s, box-shadow .12s; }",
                ".{c}__adopt:hover { translate: -1px -1px; box-shadow: 4px 4px 0 var(--_fg); }",
                ".{c}__adopt:active { translate: 2px 2px; box-shadow: 1px 1px 0 var(--_fg); }"],
         note="A hard frame and a hard shadow on a warm fill that follows the page's theme, in monospace: square Draw and Type joined edge to edge, a white pad with a thick dashed line, and an accent Adopt signature that lifts on hover and lands when pressed. For internal tools and products with a personality."),
]
FAMILIES = ["Card", "Document", "Panel", "Inline", "Dark", "Playful"]

# every look and every pattern starts from these rules; {c} = the block, {root} = the look's own root declarations,
# {btns…} = Undo, Clear and the primary button with a suffix
BASE_CSS = [
    ".{c} { --_k: var(--density, 1); --_bg: var(--bg, #ffffff); --_fg: var(--fg, #111318); --_mut: var(--muted, #666e7b); --_edge: color-mix(in srgb, var(--_fg) 46%, var(--_bg)); --_ring: var(--accent, #2f62e8); "
    "--_well: var(--bg-2, #f4f5f7); --_cue: color-mix(in srgb, var(--_fg) 72%, var(--_well)); --_gap: calc(12px * var(--_k)); --_h: max(36px, calc(36px * var(--_k))); position: relative; box-sizing: border-box; display: grid; grid-template-columns: minmax(0, 1fr); "
    "gap: var(--_gap); width: var(--_w, 420px); max-width: 100%; margin: 0; color: var(--_fg); font-size: 14px; line-height: 20px; text-align: start; {root} }",
    ".{c} [hidden] { display: none; }",
    ".{c}__head { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px 12px; } "
    ".{c}__title { flex: 1 1 8em; min-width: 0; margin: 0; font-size: 16px; font-weight: 600; line-height: 24px; letter-spacing: -.01em; overflow-wrap: anywhere; } .{c}__terms { margin: 0; color: var(--_mut); overflow-wrap: anywhere; }",
    # the two ways to sign: native radios under their labels. The chosen one swaps fill and ink and goes bold: never a colour alone
    ".{c}__modes { display: inline-flex; gap: 4px; min-width: 0; margin: 0; padding: 0; border: 0; } .{c}__legend { " + _HIDE + " }",
    ".{c}__mode { position: relative; display: inline-flex; align-items: center; justify-content: center; box-sizing: border-box; min-width: 56px; min-height: 36px; padding: 0 12px; border: 1px solid var(--_edge); border-radius: 8px; "
    "font-size: 13px; font-weight: 500; white-space: nowrap; cursor: pointer; transition: background-color .15s, border-color .15s, color .15s; }",
    ".{c}__pick { position: absolute; inset: 0; width: 100%; height: 100%; margin: 0; opacity: 0; cursor: inherit; }",
    ".{c}__mode:hover { border-color: var(--_fg); }",
    ".{c}__mode:has(:checked) { border-color: var(--_fg); background: var(--_fg); color: var(--_bg); font-weight: 600; }",
    ".{c}__mode:has(:focus-visible) { " + FOCUS + " }",
    ".{c}__mode:has(:disabled) { border-style: dashed; background: transparent; color: var(--_mut); cursor: not-allowed; }",
    ".{c}__mode:has(:disabled:checked) { color: var(--_fg); }",
    # the pad: the drawing surface and the name field share one box and one baseline; only one of them shows
    ".{c}__pad { position: relative; box-sizing: border-box; justify-self: stretch; min-width: 0; aspect-ratio: 3 / 1; min-height: 104px; border: 1px solid transparent; border-radius: 12px; background-color: var(--_well); color: var(--_fg); }",
    ".{c}__draw, .{c}__typed { position: absolute; inset: 0; display: block; border-radius: inherit; }",
    # only the surface stops the page from scrolling under a finger; strokes keep their width when the pad resizes
    ".{c}__surface { display: block; width: 100%; height: 100%; border-radius: inherit; cursor: crosshair; touch-action: none; -webkit-user-select: none; user-select: none; } .{c}__stroke { vector-effect: non-scaling-stroke; }",
    ".{c}__cue, .{c}__label { position: absolute; inset-block-start: 10px; inset-inline: 14px; color: var(--_cue); font-size: 12px; line-height: 16px; overflow-wrap: anywhere; pointer-events: none; } "
    ".{c}__surface:has(.{c}__stroke) + .{c}__cue { visibility: hidden; }",
    ".{c}__line { position: absolute; inset-inline: 14px; inset-block-end: var(--_base, 24%); display: block; border-block-end: 1.5px solid var(--_rule, var(--_cue)); color: var(--_cue); font-size: 18px; line-height: 28px; pointer-events: none; }",
    # the typed name sits on the same line, in a script face from the system
    ".{c}__input { position: absolute; inset-inline: 14px; inset-block-end: calc(var(--_base, 24%) - 8px); box-sizing: border-box; width: calc(100% - 28px); height: 48px; margin: 0; padding: 0; padding-inline-start: 26px; border: 0; border-radius: 6px; "
    "background: transparent; color: inherit; font: inherit; font-family: " + SCRIPT + "; font-size: 30px; line-height: 48px; }",
    ".{c}__who { display: flex; flex-wrap: wrap; align-items: baseline; justify-content: space-between; gap: 2px 12px; margin: 0; font-size: 13px; line-height: 18px; } .{c}__name { min-width: 0; font-weight: 600; overflow-wrap: anywhere; } "
    ".{c}__date { color: var(--_mut); font-variant-numeric: tabular-nums; }",
    ".{c}__hint { margin: 0; color: var(--_mut); font-size: 13px; line-height: 18px; overflow-wrap: anywhere; }",
    # the error: words with a drawn mark, and an edge on the pad
    ".{c}__error { display: flex; align-items: flex-start; gap: 6px; margin: 0; color: " + _ERR + "; font-size: 13px; font-weight: 500; line-height: 18px; overflow-wrap: anywhere; }",
    '.{c}__error::before { content: "!"; content: "!" / ""; flex: none; box-sizing: border-box; display: grid; place-items: center; width: 16px; height: 16px; margin-block-start: 1px; border: 1.5px solid currentColor; border-radius: 50%; '
    "font-size: 11px; font-weight: 700; line-height: 1; }",
    '.{c}[data-state="error"] .{c}__pad { border-color: ' + _ERR + "; box-shadow: inset 0 0 0 1px " + _ERR + "; }",
    '.{c}[data-state="drawing"] .{c}__pad { border-color: var(--_fg); } .{c}[data-state="drawing"] .{c}__cue { visibility: hidden; } .{c}[data-state="signed"] .{c}__line { border-color: var(--_fg); color: var(--_fg); }',
    ".{c}__acts { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; min-width: 0; }",
    "{btns} { display: inline-flex; align-items: center; justify-content: center; box-sizing: border-box; max-width: 100%; min-height: var(--_h); margin: 0; padding: 0 12px; border: 1px solid var(--_edge); border-radius: 8px; "
    "background: transparent; color: inherit; font: inherit; font-size: 13px; font-weight: 600; line-height: 18px; cursor: pointer; transition: background-color .15s, border-color .15s, box-shadow .15s; }",
    ".{c}__undo:hover, .{c}__clear:hover { border-color: var(--_fg); background: color-mix(in srgb, var(--_fg) 10%, transparent); }",
    # one primary, at the end; Clear is never it
    ".{c}__adopt { margin-inline-start: auto; padding: 0 16px; border-color: var(--_ab, var(--_fg)); background: var(--_ab, var(--_fg)); color: var(--_af, var(--_bg)); }",
    ".{c}__adopt:hover { box-shadow: 0 0 0 3px color-mix(in srgb, var(--_ab, var(--_fg)) 30%, transparent); }",
    "{btns:active} { translate: 0 1px; }",
    "{btns:focus-visible} { " + FOCUS + " }",
    # focus in the pad rings the whole pad, whichever of the two is inside it
    ".{c}__pad:has(:focus-visible) { " + FOCUS + " }",
    ".{c}__pad:has(:focus-visible) :focus-visible { outline: none; }",
    '{btns:disabled}, {btns[aria-disabled="true"]} { opacity: .5; pointer-events: none; } .{c}[aria-disabled="true"] .{c}__pad { opacity: .6; } .{c}[aria-disabled="true"] .{c}__surface { cursor: not-allowed; }',
    # the status line is a hidden live region until the signature is adopted; then it is the confirmation, in words with a tick
    ".{c}__status { justify-self: start; box-sizing: border-box; max-width: 100%; margin: 0; padding: 3px 12px 3px 10px; border: 1px solid transparent; border-radius: 999px; "
    "background: color-mix(in srgb, var(--success, #067647) 12%, var(--_bg)); color: color-mix(in srgb, var(--success, #067647) 58%, var(--_fg)); font-size: 13px; font-weight: 600; line-height: 18px; overflow-wrap: anywhere; }",
    '.{c}:not([data-state="signed"]) .{c}__status { ' + _HIDE + " }",
    '.{c}[data-state="signed"] .{c}__status::before { content: "✓"; content: "✓" / ""; margin-inline-end: 6px; }',
]
TAIL_CSS = [
    "@media (pointer: coarse) { {btns} { min-height: max(44px, var(--_h)); } .{c}__mode { min-width: 64px; min-height: 44px; } }",
    "@media (prefers-reduced-motion: reduce) { {btns}, .{c}__mode { transition: none; } {btns:active} { translate: none; } }",
    "@media (forced-colors: active) { .{c} { --_fg: CanvasText; --_bg: Canvas; --_mut: CanvasText; --_edge: CanvasText; --_cue: CanvasText; --_rule: CanvasText; --_err: CanvasText; --_ring: Highlight; } "
    ".{c}__pad { border-color: CanvasText; } .{c}__mode:has(:checked) { border-color: Highlight; background: Highlight; color: HighlightText; } {btns} { border: 1px solid ButtonText; } "
    '{btns:disabled}, {btns[aria-disabled="true"]} { border-color: GrayText; color: GrayText; opacity: 1; } .{c}__mode:has(:disabled) { border-color: GrayText; background: Canvas; } }',
]
_BTNS = ("undo", "clear", "adopt")


def _fill(line, c, root):
    line = _re.sub(r"\{btns([^}]*)\}", lambda m: ", ".join(".{c}__" + b + m.group(1) for b in _BTNS), line)
    return line.replace("{root}", root).replace("{c}", c)


def look_css(L):
    c = f"sig-{L['id']}"
    return "\n".join(_fill(x, c, L["root"]) for x in BASE_CSS + L["rules"] + TAIL_CSS)


# ------------------------------------------------------------------ the content model and its renderer
# ways is "both" (Draw and Type, as every look ships), "type" (a typed signature only) or "draw" (shown only as what
# not to do). mode is the way it starts in once the script runs. strokes are path data in the pad's own space (box).
BASE = dict(
    title="Your signature", terms="By adopting a signature, I agree to the Service agreement dated 3 March 2026.",
    modes_label="Sign by", draw="Draw", type="Type",
    pad_empty="Your signature: empty", pad_drawn="Your signature: drawn", cue="Sign here",
    field_label="Type your full name", autocomplete="name", caps="words",
    name="Maya Lindqvist", date="3 March 2026", datetime="2026-03-03",
    hint_off="Type your full name to sign. Drawing needs JavaScript.", hint_none="Signing here needs JavaScript.",
    hint_draw="Draw with a mouse, a finger or a pen, or choose Type.", hint_type="Your typed name is shown as your signature.",
    locked="Signing opens when the fields above are complete.",
    error_draw="Draw your signature first, or choose Type.", error_type="Type your full name first.",
    undo="Undo", clear="Clear", adopt="Adopt signature",
    s_added="Signature added", s_undone="Last stroke removed.", s_cleared="Signature cleared.", s_restored="Signature restored.",
    action="/sign", box="600 200", strokes=[], value="", mode="draw", ways="both", state="", nojs=False, terms_on=True, who_on=True,
)


def esc(s):
    return _h.escape(str(s))


def render(look, m, uid="sig"):
    """HTML for one look in one state. m is BASE, then what the look starts with, then the content, the panel choices,
    the state and the parts. The markup is what ships before signature.js runs: Type chosen, the drawing surface,
    Undo and Clear hidden. uid starts every id (title, sentence, hint, error) and names the radio pair: two pads on a
    page need two uids."""
    m = {**BASE, **look.get("m", {}), **m}
    c = f"sig-{look['id']}"
    state, ways = str(m.get("state") or ""), str(m["ways"])
    draw, typ = ways != "type", ways != "draw"
    mode = str(m["mode"]) if draw and typ else "draw" if draw else "type"
    off, bad = state == "disabled", state == "error"
    dis = " disabled" if off else ""
    strokes = m["strokes"] if draw else []
    told = f'aria-describedby="{uid}-error {uid}-hint"'
    attrs = [f'class="{c}"']
    if m.get("lang"):
        attrs.append(f'lang="{m["lang"]}"')
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    if not m.get("nojs"):
        attrs.append('data-ug="signature"')
    if draw:
        attrs.append(f'data-start="{mode}"')
    if state in ("drawing", "signed", "error"):
        attrs.append(f'data-state="{state}"')
    if off:
        attrs.append('aria-disabled="true"')
    attrs.append(f'aria-labelledby="{uid}-title"')
    terms = m.get("terms_on") and m["terms"]
    if terms:
        attrs.append(f'aria-describedby="{uid}-terms"')
    attrs.append(f'action="{esc(m["action"])}" method="post"')
    out = [f'<form {" ".join(attrs)}>']
    out.append(f'  <div class="{c}__head">')
    out.append(f'    <h3 class="{c}__title" id="{uid}-title">{esc(m["title"])}</h3>')
    if draw and typ:
        out.append(f'    <fieldset class="{c}__modes" aria-describedby="{uid}-hint"><legend class="{c}__legend">{esc(m["modes_label"])}</legend>')
        out.append(f'      <label class="{c}__mode"><input class="{c}__pick" type="radio" name="{uid}-mode" value="draw" disabled><span class="{c}__mode-name">{esc(m["draw"])}</span></label>')
        out.append(f'      <label class="{c}__mode"><input class="{c}__pick" type="radio" name="{uid}-mode" value="type" checked{dis}><span class="{c}__mode-name">{esc(m["type"])}</span></label>')
        out.append("    </fieldset>")
    out.append("  </div>")
    if terms:
        out.append(f'  <p class="{c}__terms" id="{uid}-terms">{esc(m["terms"])}</p>')
    out.append(f'  <div class="{c}__pad">')
    if draw:
        paths = "".join(f'<path class="{c}__stroke" d="{esc(d)}"/>' for d in strokes)
        out.append(f'    <div class="{c}__draw" hidden>')
        out.append(f'      <svg class="{c}__surface" viewBox="0 0 {esc(m["box"])}" role="img" aria-label="{esc(m["pad_drawn"] if strokes else m["pad_empty"])}" data-empty="{esc(m["pad_empty"])}" data-drawn="{esc(m["pad_drawn"])}" '
                   f'{told} tabindex="-1" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">{paths}</svg>')
        out.append(f'      <span class="{c}__cue" aria-hidden="true">{esc(m["cue"])}</span>')
        out.append("    </div>")
    if typ:
        value = f' value="{esc(m["value"])}"' if m["value"] else ""
        invalid = ' aria-invalid="true"' if bad and mode == "type" else ""
        out.append(f'    <label class="{c}__typed"><span class="{c}__label">{esc(m["field_label"])}</span><input class="{c}__input" type="text" name="signature"{value} autocomplete="{esc(m["autocomplete"])}" '
                   f'autocapitalize="{esc(m["caps"])}" spellcheck="false" required {told}{invalid}{dis}></label>')
    out.append(f'    <span class="{c}__line" aria-hidden="true">×</span>')
    out.append("  </div>")
    if m.get("who_on") and (m["name"] or m["date"]):
        name = f'<span class="{c}__name">{esc(m["name"])}</span>' if m["name"] else ""
        date = f'<time class="{c}__date" datetime="{esc(m["datetime"])}">{esc(m["date"])}</time>' if m["date"] else ""
        out.append(f'  <p class="{c}__who">{name}{date}</p>')
    shown = m["locked"] if off else m["hint_type"] if not draw else m["hint_off"] if typ else m["hint_none"]
    words = lambda a, b: (f' data-draw="{esc(m[a])}"' if draw else "") + (f' data-type="{esc(m[b])}"' if typ else "")
    out.append(f'  <p class="{c}__hint" id="{uid}-hint"{words("hint_draw", "hint_type")}>{esc(shown)}</p>')
    wrong = (m["error_draw"] if mode == "draw" else m["error_type"]) if bad else ""
    out.append(f'  <p class="{c}__error" id="{uid}-error"{words("error_draw", "error_type")}{"" if bad else " hidden"}>{esc(wrong)}</p>')
    out.append(f'  <div class="{c}__acts">')
    if draw:
        out.append(f'    <button class="{c}__undo" type="button" hidden{dis}>{esc(m["undo"])}</button>')
    out.append(f'    <button class="{c}__clear" type="button" hidden{dis}>{esc(m["clear"])}</button>')
    out.append(f'    <button class="{c}__adopt" type="submit"{dis}>{esc(m["adopt"])}</button>')
    out.append("  </div>")
    if draw:
        out.append(f'  <input class="{c}__store" type="hidden" name="strokes" value="">')
    out.append(f'  <p class="{c}__status" role="status" data-added="{esc(m["s_added"])}" data-undone="{esc(m["s_undone"])}" data-cleared="{esc(m["s_cleared"])}" data-restored="{esc(m["s_restored"])}">'
               f'{esc(m["s_added"]) if state == "signed" else ""}</p>')
    out.append("</form>")
    return "\n".join(out)


def named(html):
    """The pad is a form named by its title; the drawing surface is a named image that says whether it is empty and
    is described by the error and the hint, and it carries no URL; the name field sits in a label with text and is
    described the same way; the two ways to sign are radios with text in a fieldset with a legend; every button has
    text; the hint and the error are each named in an aria-describedby; and there is one status line."""
    root = _re.match(r"<form\b[^>]*>", html)
    if not root or not _re.search(r'aria-labelledby="[^"]+"', root.group(0)) or not _re.search(r'__title" id="[^"]+">[^<\s]', html):
        return False
    svg = _re.search(r'<svg class="[^"]+__surface"[^>]*>', html)
    if svg and any(not _re.search(rf'\s{a}="[^"]+"', svg.group(0)) for a in ("viewBox", "role", "aria-label", "aria-describedby", "data-empty", "data-drawn")):
        return False
    if _re.search(r"\s(src|href)=|url\(|<canvas", html):
        return False
    texts = _re.findall(r'<input\b[^>]*type="text"[^>]*>', html)
    if not svg and not texts:
        return False
    if any("aria-describedby=" not in t for t in texts):
        return False
    labels = _re.findall(r"<label\b[^>]*>.*?</label>", html, flags=_re.S)
    if any(not _re.sub(r"<[^>]+>", "", s).strip() for s in labels):
        return False
    if len(_re.findall(r'<input\b(?![^>]*type="hidden")', html)) != sum(len(_re.findall(r"<input\b", s)) for s in labels):
        return False
    if html.count("<legend") != html.count("<fieldset"):
        return False
    for b in _re.findall(r"<button\b[^>]*>.*?</button>", html, flags=_re.S):
        if not _re.sub(r"<[^>]+>", "", b).strip():
            return False
    for part in ("hint", "error"):
        own = _re.search(rf'__{part}" id="([^"]+)"', html)
        if not own or not _re.search(r'aria-describedby="[^"]*(?<![\w-])' + _re.escape(own.group(1)) + r'(?![\w-])', html):
            return False
    return html.count('role="status"') == 1


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = ("[hidden]", "touch-action: none", "vector-effect: non-scaling-stroke", "cursive", '[data-state="drawing"]', '[data-state="signed"]', '[data-state="error"]',
                'aria-disabled="true"', ":disabled", ":has(:checked)", "tabular-nums", ":hover", ":active", "focus-visible", "pointer: coarse", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
WHO = "Maya Lindqvist"
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="drawing", name="Drawing", m=dict(mode="draw", state="drawing", strokes=PART)),
    dict(id="signed", name="Signed", m=dict(mode="draw", state="signed", strokes=SIGN, value=WHO)),   # value: what a typed-only pad shows as signed
    dict(id="typed", name="Typed", m=dict(mode="type", value=WHO)),
    dict(id="error", name="Error", m=dict(state="error")),
    dict(id="disabled", name="Disabled", m=dict(state="disabled")),
]
PARITY_STATES = ("default", "signed", "typed", "error")
FORCE_FIRST = ("__adopt", "__adopt", "")   # Hover and Focus are drawn on the primary button alone, not on every control at once

LONG_NAME = "Alexandria Wilhelmina Montgomery-Castellanos"
CONTENT = [
    dict(id="long", name="Long text", m=dict(
        title="Sign the tenancy renewal for Flat 4, 18 Harbour Street",
        terms="By adopting a signature, I confirm that I have read the renewal terms, the updated rent schedule and the inventory, and that I agree to all three as they stand on 3 March 2026.",
        field_label="Type your full name as it appears on the agreement", name=LONG_NAME, date="Tuesday 3 March 2026, 14:20", datetime="2026-03-03T14:20",
        hint_off="Type your full name, as it appears on the agreement, to sign. Drawing a signature needs JavaScript, which is switched off or hasn't loaded.",
        hint_draw="Draw your signature with a mouse, a finger or a pen. If you would rather use the keyboard, choose Type and enter your full name instead.",
        hint_type="Type your full name exactly as it appears on the agreement. It is shown here as your signature.",
        locked="Signing opens when every field above is complete and the other tenant has confirmed the inventory.",
        error_draw="Draw your signature in the box first, or choose Type and enter your full name instead.",
        error_type="Type your full name, as it appears on the agreement, before you adopt it.",
        undo="Undo last stroke", clear="Clear and start again", adopt="Adopt signature and continue")),
    dict(id="translated", name="Translated (German)", m=dict(
        lang="de", title="Ihre Unterschrift", terms="Mit der Übernahme einer Unterschrift stimme ich dem Dienstleistungsvertrag vom 3. März 2026 zu.",
        modes_label="Unterschreiben durch", draw="Zeichnen", type="Tippen",
        pad_empty="Ihre Unterschrift: leer", pad_drawn="Ihre Unterschrift: gezeichnet", cue="Hier unterschreiben",
        field_label="Vollständigen Namen eingeben", date="3. März 2026",
        hint_off="Geben Sie Ihren vollständigen Namen ein, um zu unterschreiben. Zeichnen benötigt JavaScript.", hint_none="Unterschreiben benötigt hier JavaScript.",
        hint_draw="Zeichnen Sie mit Maus, Finger oder Stift, oder wählen Sie Tippen.", hint_type="Ihr getippter Name wird als Unterschrift angezeigt.",
        locked="Unterschreiben ist möglich, sobald die Felder oben ausgefüllt sind.",
        error_draw="Zeichnen Sie zuerst Ihre Unterschrift, oder wählen Sie Tippen.", error_type="Geben Sie zuerst Ihren vollständigen Namen ein.",
        undo="Rückgängig", clear="Löschen", adopt="Unterschrift übernehmen",
        s_added="Unterschrift hinzugefügt", s_undone="Letzter Strich entfernt.", s_cleared="Unterschrift gelöscht.", s_restored="Unterschrift wiederhergestellt.")),
    dict(id="rtl", name="Right to left (Arabic)", m=dict(
        lang="ar", dir="rtl", title="توقيعك", terms="باعتماد التوقيع، أوافق على اتفاقية الخدمة المؤرخة 3 مارس 2026.",
        modes_label="طريقة التوقيع", draw="رسم", type="كتابة",
        pad_empty="توقيعك: فارغ", pad_drawn="توقيعك: مرسوم", cue="وقّع هنا",
        field_label="اكتب اسمك الكامل", name="مايا ليندكفيست", date="3 مارس 2026",
        hint_off="اكتب اسمك الكامل للتوقيع. الرسم يحتاج إلى JavaScript.", hint_none="التوقيع هنا يحتاج إلى JavaScript.",
        hint_draw="ارسم بالفأرة أو الإصبع أو القلم، أو اختر كتابة.", hint_type="يظهر اسمك المكتوب كتوقيع لك.",
        locked="يُتاح التوقيع بعد إكمال الحقول أعلاه.",
        error_draw="ارسم توقيعك أولًا، أو اختر كتابة.", error_type="اكتب اسمك الكامل أولًا.",
        undo="تراجع", clear="مسح", adopt="اعتماد التوقيع",
        s_added="تمت إضافة التوقيع", s_undone="أُزيل آخر خط.", s_cleared="تم مسح التوقيع.", s_restored="تمت استعادة التوقيع.")),
]

CONTROLS = [
    dict(id="start", name="Starts in", default="look", options=[
        dict(id="look", name="As the look has it", m={}),
        dict(id="draw", name="Draw", m=dict(mode="draw")),
        dict(id="type", name="Type", m=dict(mode="type"))]),
    dict(id="ways", name="Ways to sign", default="both", options=[
        dict(id="both", name="Draw and type", m={}),
        dict(id="type", name="Type only", m=dict(ways="type"))]),
]

PARTS = [
    dict(id="terms", name="Consent sentence", on=True, m=dict(terms_on=True), off=dict(terms_on=False)),
    dict(id="who", name="Name and date", on=True, m=dict(who_on=True), off=dict(who_on=False)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Title, pad and hint", "what is signed and how")
WIDTH_LABEL = "Container width"
ANATOMY_DEMO = dict(mode="draw", strokes=SIGN)
ANATOMY_BOX = "__pad"
ANATOMY_SIDES = {"__title": "left", "__modes": "right", "__terms": "left", "__surface": "top", "__line": "right", "__who": "left", "__hint": "left",
                 "__undo": "left", "__clear": "right", "__adopt": "right"}
JS = dict(file="signature.js", parts=["*"], required=True,
          note="Without the script this is already a form that takes a typed name. Drawing, Undo, Clear, the message under an empty pad and the ug:sign event need",
          facts="enables Draw: strokes from a mouse, a finger or a pen become SVG paths, with Undo and Clear. Adopt with nothing signed shows a linked message and keeps focus on the pad; otherwise it says Signature added and fires ug:sign with the mode, the typed name, the strokes as path data and the time. It stores and sends nothing")


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel choices, then state, then the parts switched on.
    The page's render-signature.js composes the same way; tools/check.py compares the two."""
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
    """What render-signature.js needs to render exactly as render() does."""
    return dict(base=BASE, parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[{k: L[k] for k in ("id", "m") if k in L} for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
_DE, _AR = CONTENT[1]["m"], CONTENT[2]["m"]
EDGES = [
    dict(id="keyboard-alternative", title="Type instead of draw", why="A pad that only answers to a pointer leaves out anyone who signs from the keyboard, with a switch or by voice, and anyone whose hand can't draw a steady line.",
         rule="Draw and Type are a native radio pair, always both: one Tab stop, and the arrow keys choose. Type is a text field whose value is shown as the signature in a script face from the system, and Enter adopts it. It is a full way to sign, with the same button and the same result, never a fallback. Switching keeps what each side holds.",
         ms=[dict(mode="type", value=WHO)]),
    dict(id="clear-and-undo", title="Undo a stroke, or clear and get it back", why="One slip of the pen and the only way out is to start again, and a Clear pressed by mistake throws away a careful signature.",
         rule="Undo takes back the last stroke. Clear empties the pad, and Undo straight after it puts every stroke back. Both are quiet buttons before the one primary. With nothing to undo or clear they stay focusable and are marked aria-disabled, so focus is never dropped. Each says what it did once: “Last stroke removed.”, “Signature cleared.”, “Signature restored.”",
         ms=[dict(mode="draw", strokes=SIGN)]),
    dict(id="empty-submit", title="Adopt with nothing signed", why="A greyed-out button gives no reason, and a form that posts an empty signature fails on the server a page later.",
         rule="The button stays on. Pressed with nothing drawn or typed, nothing is posted: a message in words with a mark appears under the pad, the pad gets an edge, and focus moves to the pad, which reads the message as its description. The words fit the way chosen (“Draw your signature first, or choose Type.”, “Type your full name first.”) and go as soon as you draw or type.",
         ms=[dict(mode="draw", state="error"), dict(mode="type", state="error")]),
    dict(id="pointer-and-touch", title="Mouse, finger and pen", why="Separate mouse and touch handlers drift apart: one draws, the other scrolls, and a stylus does neither.",
         rule="One set of Pointer Events serves mouse, touch and pen. The first pointer down draws and is captured, so a stroke carries on if it leaves the pad and ends where it is lifted. A second finger or a resting palm is ignored, and a touch the system cancels takes its unfinished stroke with it. Points are joined with curves; a tap leaves a dot.",
         ms=[dict(mode="draw", state="drawing", strokes=PART)]),
    dict(id="scroll-lock", title="The page still scrolls", why="A pad that blocks scrolling across the whole form traps a phone user above it; one that blocks nothing turns every stroke into a scroll.",
         rule="touch-action: none is set on the drawing surface and nowhere else. A finger on the pad draws; a finger on the title, the hint, the buttons or the page around them scrolls as usual. Keep the pad shorter than the screen, so there is always page to take hold of.",
         ms=[dict(mode="draw")]),
    dict(id="resize", title="Strokes survive a resize", why="A canvas pad is wiped when it changes size, so turning the phone or opening the keyboard loses the signature.",
         rule="Strokes are SVG paths in the pad's own 600 by 200 space (its viewBox), so they scale with the pad when the window, the phone's rotation or the zoom level changes. Nothing is redrawn and nothing is lost. The line stays 2.5px wide at any size (vector-effect: non-scaling-stroke).",
         ms=[dict(mode="draw", strokes=SIGN)]),
    dict(id="consent-text", title="Say what the signature agrees to", why="A pad on its own asks for a signature without saying what is being signed; people sign the wrong thing, or stop.",
         rule="One sentence naming the document sits with the pad as text and is the form's description (aria-describedby), so it is read when the form is entered. Write it in the first person, as something the signer can agree to, and link to the full terms instead of pasting them in.",
         ms=[dict(terms="I have read the Service agreement, version 4 of 3 March 2026, and I agree to its terms on behalf of Lindqvist Studio.")]),
    dict(id="honest-record", title="What is recorded, and what is not", why="Words that promise proof on a drawing box claim things the component can't know: who held the pointer, or what the mark will be worth later.",
         rule="The component records three things and says no more: how it was signed (drawn or typed), the strokes as path data or the typed name, and the time on the device. signature.js keeps them in the page and hands them to your code in a ug:sign event; it sets no cookie, uses no storage and makes no request. It does not record who signed, where from or on what device. Who the signer is, and what the signature counts for, are for your product to establish and to say in its own words.",
         ms=[dict(mode="draw", state="signed", strokes=SIGN, hint_draw="We keep the drawing, your printed name and the time. Nothing else.")]),
    dict(id="date-stamp", title="The name and date are text", why="A date that exists only inside a picture can't be read aloud, searched or checked, and a device clock can be hours out.",
         rule="The printed name and the date sit under the line as text, the date in a <time> with a machine-readable datetime, written by your server in the signer's own format and time zone. ug:sign carries its own time, at: the device's clock in ISO 8601, in UTC. Store your server's time as the record and treat at as a hint.",
         ms=[dict(mode="draw", strokes=SIGN, date="3 March 2026, 14:20 GMT", datetime="2026-03-03T14:20Z")]),
    dict(id="long-name", title="Long names", why="A typed signature in a large script face runs past the line after about twenty letters, and a clipped name is not the name.",
         rule="The typed name is one line that scrolls inside its field like any text input, and the value keeps every character. The printed name under the line wraps and is never truncated, so the whole name is always on screen.",
         ms=[dict(mode="type", value=LONG_NAME, name=LONG_NAME)]),
    dict(id="no-script", title="Without the script", why="A drawing pad with no script is a dead box, and a signature step that can't be finished stops the whole form.",
         rule="The markup alone is a working form: Type is chosen, the name field is required and the button posts it. Draw is in the markup but disabled, the drawing surface, Undo and Clear carry the hidden attribute, and the hint says that drawing needs JavaScript. Nothing pretends to work.",
         ms=[dict(nojs=True)]),
    dict(id="touch-size", title="Touch targets", why="Draw and Type sit side by side and Clear sits beside Undo; at 24px a thumb takes the wrong one.",
         rule="Draw, Type, Undo, Clear and the primary button are at least 36px tall, and 44px where the pointer is coarse. The Touch sheet look is 44px and up everywhere, with the primary across the full width. The pad itself is the largest target on the form.",
         ms=[dict(mode="draw", strokes=SIGN)]),
    dict(id="translation", title="30% longer when translated", why="German labels run long, and a script that writes English into the page breaks the translation.",
         rule="Buttons grow with their text and wrap to a new row; the switch drops under the title when the two no longer fit. Every word the script uses comes from the markup: data-draw and data-type on the hint and the error, data-empty and data-drawn on the surface, data-added, data-undone, data-cleared and data-restored on the status line.",
         ms=[dict(_DE, mode="draw"), dict(_DE, mode="type", value=WHO)]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the form mirrors, but a signature is a drawing: flipping it would make it someone else's.",
         rule="The title, the switch, the mark at the start of the line, the name and date and the buttons follow the page's direction. The strokes never mirror: they stay where they were drawn. A typed name uses the same script stack, and where that has no letters for the language the system's own face shows it: a readable name matters more than a slanted one.",
         ms=[dict(_AR, mode="draw", strokes=SIGN), dict(_AR, mode="type", value="مايا ليندكفيست")]),
    dict(id="narrow", title="Narrow columns", why="A title, a switch, a pad and three buttons don't fit across a 240px panel.",
         rule="The switch drops under the title, the name and date stack, and the buttons wrap with the primary on its own row. The pad keeps its shape down to 104px tall, and nothing scrolls sideways.",
         ms=[dict(mode="draw", strokes=SIGN, width="narrow")]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove fills and shadows, so a soft pad, a filled switch and a red edge all lose their shape.",
         rule="The pad gets a CanvasText edge and its line, its mark and the strokes are drawn in CanvasText. The chosen way to sign is filled with Highlight, buttons get ButtonText borders and focus rings use Highlight. The error is words with a mark in every case.",
         ms=[dict(mode="draw", state="error"), dict(mode="draw", state="signed", strokes=SIGN)]),
]

SPEC = dict(
    use=["A step where the person's own mark is expected: accepting a contract, signing for a delivery, a consent form, a timesheet.",
         "Letting the signer see their mark on the line, with their printed name and the date, before they commit."],
    avoid=[("Agreeing to terms where no mark is expected", "a checkbox with the sentence as its label"),
           ("Proving who someone is", "sign-in first: a password, a passkey or a one-time code"),
           ("Free drawing, or marking up a picture", "a drawing tool; a pad keeps one small set of strokes"),
           ("A signature that needs certificates and an audit trail", "a signing service; this is the pad, not the record")],
    anatomy=[("Title", "__title", "Required", "Names the form, so a screen reader can say what is being signed."),
             ("Draw or Type", "__modes", "Required", "A native radio pair in a fieldset with a legend. Type swaps the surface for a text field (__input) shown in a script face."),
             ("Consent sentence", "__terms", "Optional", "What the signature agrees to, as text. It is the form's description."),
             ("Drawing surface", "__surface", "Required", "An inline SVG named as an image that says whether it is empty. signature.js appends a path per stroke; shipped hidden."),
             ("Line and mark", "__line", "Required", "The baseline with × at its start: a text character and a border, hidden from screen readers."),
             ("Name and date", "__who", "Optional", "The signer's printed name and the date as text, the date in a <time>."),
             ("Hint", "__hint", "Required", "Says how to sign in the way chosen; before the script runs, that drawing needs JavaScript. It describes the switch and the pad."),
             ("Undo", "__undo", "Required", "Takes back the last stroke, or puts back what Clear removed. Only in Draw; shipped hidden."),
             ("Clear", "__clear", "Required", "Empties the pad or the name field. Never the primary; shipped hidden."),
             ("Adopt signature", "__adopt", "Required", "The one primary: the form's submit button. With nothing signed it shows the error instead.")],
    keys=[("Tab / Shift+Tab", "Moves through Draw or Type (one stop), the name field when Type is chosen, then Undo, Clear and Adopt signature. The drawing surface is not a stop: there is nothing to do there with keys."),
          ("← → ↑ ↓", "On Draw or Type: chooses the other way to sign."),
          ("Enter", "In the name field: adopts the typed signature."),
          ("Enter or Space", "Presses Undo, Clear or Adopt signature.")],
    sr=[("The form", "“Your signature, form. By adopting a signature, I agree to the Service agreement dated 3 March 2026.”"),
        ("Draw or Type", "“Sign by, group. Draw, radio button, checked, 1 of 2. Draw with a mouse, a finger or a pen, or choose Type.”"),
        ("Name field", "“Type your full name, edit text, required. Your typed name is shown as your signature.”"),
        ("The drawing", "“Your signature: drawn, image.” Empty, it says “Your signature: empty”."),
        ("Undo and Clear", "Once each: “Last stroke removed.” “Signature cleared.” “Signature restored.”"),
        ("Adopt with nothing signed", "Focus moves to the pad: “Your signature: empty, image. Draw your signature first, or choose Type.”"),
        ("Adopt", "“Signature added.”"),
        ("Without the script", "“Draw, radio button, unavailable. Type, radio button, checked.” Then “Type your full name to sign. Drawing needs JavaScript.”")],
    responsive=[("Width", "Each look has its own width, from 360 to 460px, and never exceeds its container."),
                ("Pad", "Three times as wide as it is tall and never under 104px tall; twice as wide in the Touch sheet. Strokes scale with it."),
                ("Wrapping", "The switch drops under the title, the name and date stack, and the buttons wrap."),
                ("Touch", "Controls are 36px tall, 44px where the pointer is coarse. Only the drawing surface stops the page from scrolling."),
                ("Zoom 200%", "Text reflows and the pad keeps its shape; drawn strokes scale with it."),
                ("High contrast", "System colours for the pad's edge, the line, the strokes and the chosen way to sign; the error is words with a mark.")],
    dos=[(dict(ways="draw", hint_draw="Draw your signature with a mouse, a finger or a pen.", error_draw="Draw your signature first."), "Don't make drawing the only way to sign.",
          dict(mode="type", value=WHO), "Do offer Type beside Draw, as a full way to sign from the keyboard."),
         (dict(mode="draw", terms_on=False, strokes=SIGN), "Don't ask for a signature without saying what it agrees to.",
          dict(mode="draw", strokes=SIGN), "Do put the sentence the signature agrees to with the pad, as text."),
         (dict(mode="draw", who_on=False, strokes=SIGN), "Don't leave a drawing to say who signed and when: a scrawl can't be read.",
          dict(mode="draw", strokes=SIGN), "Do print the signer's name and the date under the line as text.")],
)
