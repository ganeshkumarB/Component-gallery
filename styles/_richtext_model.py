"""Rich text toolbars, covered end to end: one anatomy (history, a text-style select, formats that are on, off or
mixed, a link field, More for narrow widths and a sentence that says why tools are off), six looks, every state and
the edge cases of a formatting bar. Rendered by render() here and, in the browser, by
src/assets/js/render-richtext.js (a line-for-line port; tools/check.py compares the two).

The bar is the control surface of an editor you already have. It formats nothing by itself: your editor sets
aria-pressed, the select's value and aria-disabled from the selection, and runs the command named in data-cmd when
a tool is pressed. There is no contenteditable engine here.

Anatomy:  <div class="rte-{look}[ --l][ --link]" [lang] [dir]>
            <div __frame data-ug="toolbar">                  toolbar.js: arrow keys, toggling, More
              <div __bar role="toolbar" aria-label>
                <div __group[ __group--p2] role="group" aria-label>
                  <span __item>
                    <button __btn data-cmd [aria-pressed="true|false|mixed"] aria-label [aria-keyshortcuts]
                            [aria-disabled aria-describedby] [popovertarget] tabindex> <svg> </button>
                    <span __tip aria-hidden="true"> name [<kbd __kbd>] </span>
                  </span>
                </div>
                <span __sep[ __sep--p2] role="separator" aria-orientation="vertical">
                <label __style> <span __sr>Text style</span> <select __select> <svg __caret> </label>
                <span __item __item--more> <button __btn __more aria-haspopup="menu" aria-controls> <span __tip>
                  <div __menu role="menu" id data-ug="menu" hidden> <button __mi role="menuitemcheckbox" data-sync> … </div>
                </span>
              </div>
            </div>
            [<p __note id> <svg> <span> </p>]                 why tools are off: inside a code block, or view only
            [<div __link id popover role="dialog" aria-label> <label __field> <input __url> </label>
               <div __acts> [<button __act>Remove link</button>] <button __act __act--go>Apply</button> </div> </div>]
          </div>
The markup is complete before any script runs: one tool holds tabindex="0", the rest -1. toolbar.js (the gallery's
toolbar script, reused) adds the arrow keys, Home and End, flips aria-pressed on click for the demo, opens More and
moves the --p2 groups into it when the bar doesn't fit. The link field is the browser's own popover: no script.
"""
import html as _h
import re as _re

SVG = ('<svg{c} aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
       'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>')
ICONS = {"undo": '<path d="M9 14 4 9l5-5"/><path d="M4 9h10a6 6 0 0 1 0 12h-3"/>',
         "redo": '<path d="m15 14 5-5-5-5"/><path d="M20 9H10a6 6 0 0 0 0 12h3"/>',
         "bold": '<path d="M7 5h6a3.5 3.5 0 0 1 0 7H7zM7 12h7a3.5 3.5 0 0 1 0 7H7z"/>',
         "italic": '<path d="M10 5h8M6 19h8M14 5l-4 14"/>',
         "underline": '<path d="M7 4v7a5 5 0 0 0 10 0V4M5 20h14"/>',
         "strike": '<path d="M4 12h16"/><path d="M16 8a4 4 0 0 0-4-3c-2.2 0-4 1.3-4 3.2 0 .7.3 1.3.7 1.8M8 16a4 4 0 0 0 4 3c2.2 0 4-1.3 4-3.2 0-.3 0-.5-.1-.8"/>',
         "code": '<path d="m8 8-4 4 4 4M16 8l4 4-4 4"/>',
         "link": '<path d="M10 14a4 4 0 0 0 5.66 0l3-3a4 4 0 0 0-5.66-5.66l-1 1"/><path d="M14 10a4 4 0 0 0-5.66 0l-3 3a4 4 0 0 0 5.66 5.66l1-1"/>',
         "bullet": '<path d="M9 6h11M9 12h11M9 18h11"/><path d="M4.5 6h.01M4.5 12h.01M4.5 18h.01"/>',
         "number": '<path d="M10 6h10M10 12h10M10 18h10"/><path d="M4 5.5 5.5 4.5V9M4 15.5a1.5 1.5 0 0 1 3 0c0 .9-.7 1.4-3 3.5h3"/>',
         "more": '<circle cx="5" cy="12" r="1.5"/><circle cx="12" cy="12" r="1.5"/><circle cx="19" cy="12" r="1.5"/>',
         "chev": '<path d="m6 9 6 6 6-6"/>',
         "info": '<circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 7.5v.5"/>',
         "lock": '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>'}


def icon(name, size=18, cls=""):
    return SVG.replace("{c}", f' class="{cls}"' if cls else "").replace("{s}", str(size)).replace("{p}", ICONS[name])


# ------------------------------------------------------------------ looks (the skin over the anatomy)
# vars: the look's sizes and inks, set on the root. rules: its own CSS, with {c} for its class, {L} for the guard
# that keeps hover off unavailable tools and {U} for the same on tools that aren't on (those have their own hover).
# Every look draws three states without colour alone: off (the bare glyph), on and mixed, each with its own shape.
LIVE = ':not([aria-disabled="true"])'
UP = ':not([aria-disabled="true"]):not([aria-pressed="true"])'
LOOKS = [
    dict(id="baseline", name="Baseline", family="Minimal", vars="--_r: 4px;", rules=[
        ".{c}__frame { padding-block-end: calc(6px * var(--_k)); border-block-end: 1px solid var(--line, #e5e7eb); }",
        '.{c}__btn::after { content: ""; position: absolute; inset-inline: 7px; inset-block-end: 3px; }',
        '.{c}__btn[aria-pressed="true"]::after { border-block-end: 2px solid var(--accent, #2f62e8); }',
        '.{c}__btn[aria-pressed="mixed"]::after { border-block-end: 2px dashed var(--accent, #2f62e8); }'],
     note="Tools sit straight on the page over one hairline. A format that is on gets a solid accent bar under its glyph; a partly applied one gets the same bar, dashed. For document editors where the bar should recede while people write."),
    dict(id="islands", name="Islands", family="Soft",
         vars="--_r: 999px; --_hov: color-mix(in srgb, var(--fg, #111318) 9%, transparent); --_act: color-mix(in srgb, var(--fg, #111318) 16%, transparent);", rules=[
        ".{c}__bar { gap: calc(6px * var(--_k)); }",
        ".{c}__group, .{c}__style { padding: calc(3px * var(--_k)); border-radius: 999px; background: var(--bg-2, #f4f5f7); }",
        ".{c}__sep { display: none; }",
        ".{c}__more { min-width: calc((var(--_h) + 6px) * var(--_k)); height: calc((var(--_h) + 6px) * var(--_k)); background: var(--bg-2, #f4f5f7); }",
        '.{c}__btn[aria-pressed="true"] { background: var(--fg, #111318); color: var(--bg, #ffffff); }',
        '.{c}__btn[aria-pressed="true"]:hover{L} { background: var(--fg-hover, #2a2d36); }',
        '.{c}__btn[aria-pressed="mixed"] { box-shadow: inset 0 0 0 1.5px var(--fg, #111318); }'],
     note="Each group is its own rounded well, so the bar reads as a few objects and not a dozen buttons. On is a solid ink chip; mixed is the same chip as a ring. For notes and comments that have room around the bar."),
    dict(id="segments", name="Segments", family="Boxed", vars="--_r: 0px;", rules=[
        ".{c}__bar { gap: calc(8px * var(--_k)); }",
        ".{c}__group, .{c}__style, .{c}__item--more { gap: 0; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg, #ffffff); box-shadow: 0 1px 2px rgba(16, 24, 40, .04); }",
        ".{c}__sep { display: none; }",
        ".{c}__group > .{c}__item + .{c}__item { border-inline-start: 1px solid var(--line, #e5e7eb); }",
        ".{c}__group > :first-child > .{c}__btn { border-start-start-radius: 9px; border-end-start-radius: 9px; } .{c}__group > :last-child > .{c}__btn { border-start-end-radius: 9px; border-end-end-radius: 9px; } .{c}__select, .{c}__more { border-radius: 9px; }",
        '.{c}__btn[aria-pressed="true"] { background: var(--accent, #2f62e8); color: var(--on-accent, #ffffff); }',
        '.{c}__btn[aria-pressed="true"]:hover{L} { background: color-mix(in srgb, var(--accent, #2f62e8) 86%, var(--fg, #111318)); }',
        '.{c}__btn[aria-pressed="mixed"] { border: 2px dashed var(--accent, #2f62e8); }'],
     note="Groups are outlined strips cut into square cells by hairlines, like a segmented control. On fills its cell with the accent; mixed leaves the cell empty inside a dashed accent frame. For forms and admin tools that are already boxed."),
    dict(id="bubble", name="Bubble", family="Dark", vars="", rules=[
        ".{c}__bar { --_fg: #f3f4f6; --_hov: #33373f; --_act: #454a54; --_ln: #4a505a; position: relative; margin-block-end: 6px; padding: calc(4px * var(--_k)); border-radius: 12px; background: #1c1e23; color: #f3f4f6; box-shadow: inset 0 0 0 1px #4a505a, 0 6px 20px rgba(0, 0, 0, .22); }",
        '.{c}__bar::after { content: ""; position: absolute; inset-block-start: 100%; inset-inline-start: 22px; border: 6px solid transparent; border-block-start-color: #1c1e23; }',
        '.{c}__btn[aria-pressed="true"] { background: #f3f4f6; color: #111318; }',
        '.{c}__btn[aria-pressed="true"]:hover{L} { background: #ffffff; }',
        '.{c}__btn[aria-pressed="mixed"] { border: 1.5px dashed #f3f4f6; }',
        ".{c}__btn:focus-visible, .{c}__select:focus-visible { outline-color: #f3f4f6; }"],
     note="A dark bar with a pointer, the same on a light or a dark page, made to float over selected text. On flips to a light chip, mixed is a dashed light frame, and the focus ring is light so it shows on the dark fill."),
    dict(id="dock", name="Dock", family="Raised", vars="--_h: 40px; --_r: 10px;", rules=[
        ".{c}__bar { gap: calc(4px * var(--_k)); padding: calc(6px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 16px; background: var(--bg, #ffffff); box-shadow: 0 10px 28px rgba(16, 24, 40, .1), 0 1px 2px rgba(16, 24, 40, .06); }",
        '.{c}__btn { padding-block-end: 4px; } .{c}__btn::after { content: ""; position: absolute; inset-block-end: 3px; inset-inline-start: calc(50% - 3px); width: 6px; }',
        '.{c}__btn[aria-pressed="true"] { background: var(--bg-2, #f4f5f7); } .{c}__btn[aria-pressed="true"]::after { height: 6px; border-radius: 50%; background: var(--accent, #2f62e8); }',
        '.{c}__btn[aria-pressed="mixed"]::after { inset-inline-start: calc(50% - 5px); width: 10px; border-block-end: 2px solid var(--fg, #111318); }'],
     note="A raised card with 40px tools and room between them. A format that is on lights a tile with an accent dot under its glyph, like an open app in a dock; mixed shows a short dash and no tile. For bars that float at the foot of a page or canvas."),
    dict(id="brutalist", name="Brutalist", family="Playful",
         vars="--_r: 0px; --_ln: var(--fg, #111318); --_hov: color-mix(in srgb, var(--bg, #ffffff) 78%, #ffcd05); --_act: color-mix(in srgb, var(--bg, #ffffff) 78%, #ffcd05);", rules=[
        ".{c}__bar { gap: calc(6px * var(--_k)); margin-block-end: 4px; padding: calc(6px * var(--_k)); border: 2px solid var(--fg, #111318); background: color-mix(in srgb, var(--bg, #ffffff) 90%, #ffcd05); box-shadow: 4px 4px 0 var(--fg, #111318); }",
        ".{c}__btn, .{c}__select { border: 2px solid var(--fg, #111318); background: var(--bg, #ffffff); box-shadow: 2px 2px 0 var(--fg, #111318); transition: background-color .15s, translate .1s, box-shadow .1s; }",
        ".{c}__sep { border-inline-start-width: 2px; }",
        ".{c}__btn:active{U} { translate: 2px 2px; box-shadow: none; }",
        '.{c}__btn[aria-pressed="true"] { background: #ffd23f; color: #111318; translate: 2px 2px; box-shadow: none; }',
        '.{c}__btn[aria-pressed="mixed"] { border-style: dashed; }',
        ".{c}__menu, .{c}__link { border: 2px solid var(--fg, #111318); border-radius: 0; box-shadow: 4px 4px 0 var(--fg, #111318); }"],
     note="Keycaps in a hard frame, on a warm fill that follows the theme. On is a yellow key pressed into its shadow; mixed stays raised with a dashed edge. For tools with a personality."),
]
FAMILIES = ["Minimal", "Soft", "Boxed", "Dark", "Raised", "Playful"]

# Rules with :hover, :active or :focus-visible stand alone on their line: the gallery's state switcher copies them
# line by line (tools/complete.py forced_css).
BASE_CSS = [
    ".{c} { --_h: 36px; --_r: 8px; --_k: var(--density, 1); --_fg: var(--fg, #111318); --_hov: var(--bg-2, #f4f5f7); --_act: var(--line, #e5e7eb); --_ln: var(--line, #e5e7eb); {vars} anchor-scope: all; position: relative; box-sizing: border-box; display: grid; gap: calc(6px * var(--_k)); width: 100%; min-width: 0; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }",
    # the bar wraps whole groups as a last resort, so nothing is clipped; toolbar.js measures it unwrapped (data-measure)
    ".{c}__frame { display: flex; min-width: 0; } .{c}__bar { display: flex; flex-wrap: wrap; align-items: center; gap: calc(2px * var(--_k)); box-sizing: border-box; min-width: 0; max-width: 100%; } .{c}__frame[data-measure] .{c}__bar { flex-wrap: nowrap; }",
    ".{c}__group { display: flex; align-items: center; gap: inherit; } .{c}__item { position: relative; display: inline-flex; flex: none; }",
    ".{c}__sep { flex: none; align-self: stretch; margin: calc(7px * var(--_k)) 4px; border-inline-start: 1px solid var(--_ln); }",
    ".{c}__btn { position: relative; display: inline-flex; align-items: center; justify-content: center; box-sizing: border-box; min-width: calc(var(--_h) * var(--_k)); height: calc(var(--_h) * var(--_k)); margin: 0; padding: 0; border: 1px solid transparent; border-radius: var(--_r); background: none; color: var(--_fg); font: inherit; cursor: pointer; transition: background-color .15s, color .15s, box-shadow .15s, border-color .15s; }",
    # Undo, Redo and the bulleted list point with the text, so they mirror in right-to-left
    ".{c}__btn svg { flex: none; } .{c}:dir(rtl) .{c}__flip { scale: -1 1; }",
    ".{c}__btn:hover{U} { background: var(--_hov); }",
    ".{c}__btn:active{U} { background: var(--_act); }",
    ".{c}__btn:focus-visible, .{c}__select:focus-visible, .{c}__mi:focus-visible, .{c}__url:focus-visible, .{c}__act:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }",
    # unavailable tools stay focusable (aria-disabled, never disabled) and say why through aria-describedby
    '.{c}__btn[aria-disabled="true"], .{c}__select[aria-disabled="true"] { opacity: .45; cursor: not-allowed; } .{c}__btn[aria-expanded="true"] { background: var(--_hov); }',
    # the text style: a native select in a label whose words are kept for screen readers
    ".{c}__style { position: relative; display: inline-flex; align-items: center; flex: none; } .{c}__sr { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }",
    ".{c}__select { appearance: none; box-sizing: border-box; max-width: 13em; height: calc(var(--_h) * var(--_k)); margin: 0; padding-block: 0; padding-inline: 10px 28px; border: 1px solid transparent; border-radius: var(--_r); background: transparent; color: var(--_fg); font: inherit; font-size: 14px; font-weight: 500; text-overflow: ellipsis; cursor: pointer; } .{c}__select option { background: var(--bg, #ffffff); color: var(--fg, #111318); } .{c}__caret { position: absolute; inset-inline-end: 8px; pointer-events: none; }",
    ".{c}__select:hover{L} { background: var(--_hov); }",
    # tooltips: the tool's name and its keys, after a pause on hover and at once on focus; hoverable; Esc hides them
    ".{c}__tip { position: absolute; z-index: 3; inset-block-start: calc(100% + 6px); inset-inline-start: 50%; translate: -50% 0; display: none; box-sizing: border-box; width: max-content; max-width: 220px; padding: 4px 8px; border-radius: 8px; background: var(--fg, #111318); color: var(--bg, #ffffff); font-size: 12px; font-weight: 500; line-height: 16px; text-align: center; } .{c}:dir(rtl) .{c}__tip { translate: 50% 0; }",
    '.{c}__tip::before { content: ""; position: absolute; inset: -8px 0 100%; } .{c}__kbd { margin-inline-start: 6px; font: inherit; font-family: ui-monospace, "SF Mono", Menlo, Consolas, monospace; font-size: 11px; opacity: .75; }',
    # the first tool's tooltip lines up with the bar's start and More's with its end, so neither leaves the page
    ".{c}__bar > .{c}__group:first-child > .{c}__item:first-child > .{c}__tip { inset-inline-start: 0; translate: none; } .{c} .{c}__item--more > .{c}__tip { inset-inline: auto 0; translate: none; }",
    ".{c}__btn:hover + .{c}__tip, .{c}__tip:hover { display: block; animation: {c}-tip .15s ease-out .5s both; }",
    ".{c}__btn:focus-visible + .{c}__tip, .{c}__tip--show { display: block; animation: none; }",
    '.{c}__item[data-tip="off"] > .{c}__tip, .{c}__btn[aria-expanded="true"] + .{c}__tip { display: none; } @keyframes {c}-tip { from { opacity: 0; } }',
    # More: the --p2 groups as a menu of checkbox items that keep their state, mixed included
    ".{c}__menu { position: absolute; z-index: 4; inset-block-start: calc(100% + 4px); inset-inline-end: 0; box-sizing: border-box; min-width: 220px; padding: 4px; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #ffffff); color: var(--fg, #111318); box-shadow: 0 8px 24px rgba(0, 0, 0, .14); }",
    ".{c}__menu[hidden] { display: none; }",
    ".{c}__mi { display: flex; align-items: center; gap: 10px; box-sizing: border-box; width: 100%; min-height: 36px; margin: 0; padding-block: 8px; padding-inline: 12px; border: 0; border-radius: 8px; background: none; color: inherit; font: inherit; font-size: 14px; line-height: 20px; text-align: start; cursor: pointer; }",
    ".{c}__mi:hover{L}, .{c}__mi:focus-visible{L} { background: var(--bg-2, #f4f5f7); }",
    '.{c}__mi[aria-disabled="true"] { color: var(--muted, #666e7b); cursor: not-allowed; } .{c}__mlabel { flex: 1; min-width: 0; } .{c}__mkbd { color: var(--muted, #666e7b); font-size: 12px; } .{c}__msep { margin-block: 4px; border-block-start: 1px solid var(--line, #e5e7eb); }',
    '.{c}__tick { flex: none; box-sizing: border-box; width: 12px; height: 0; } .{c}__mi[aria-checked="true"] .{c}__tick { height: 7px; border: solid currentColor; border-width: 0 0 2px 2px; rotate: -45deg; translate: 0 -2px; } .{c}__mi[aria-checked="mixed"] .{c}__tick { border-block-start: 2px solid currentColor; }',
    # overflow: toolbar.js sets data-overflow when the full bar doesn't fit; the --p2 groups then live in More
    '.{c}__item--more { display: none; } .{c}__frame[data-overflow="true"] .{c}__item--more { display: inline-flex; } .{c}__frame[data-overflow="true"] :is(.{c}__group--p2, .{c}__sep--p2) { display: none; }',
    # why tools are off, in one sentence under the bar
    ".{c}__note { display: flex; align-items: center; gap: 6px; margin: 0; color: var(--muted, #666e7b); font-size: 13px; line-height: 18px; } .{c}__note svg { flex: none; }",
    # the link field: the browser's popover, next to the Link button where anchor positioning works, centred elsewhere;
    # --link draws it in place under the bar (the gallery's pictures and docs)
    ".{c}__link { box-sizing: border-box; width: 280px; max-width: calc(100vw - 16px); padding: 16px; border: 1px solid var(--line, #e5e7eb); border-radius: 14px; background: var(--bg, #ffffff); color: var(--fg, #111318); box-shadow: 0 8px 24px rgba(0, 0, 0, .14); font-size: 13px; line-height: 18px; }",
    ".{c}__link:popover-open, .{c}--link .{c}__link { display: grid; gap: 12px; } .{c}--link .{c}__link:not(:popover-open) { position: relative; inset: auto; margin: 0; }",
    "@supports (position-area: block-end) { .{c}__btn[popovertarget] { anchor-name: --rte-link; } .{c}__link { inset: auto; margin: 0; margin-block-start: 6px; position-anchor: --rte-link; position-area: block-end span-inline-end; position-try-fallbacks: flip-block, flip-inline; } }",
    ".{c}__field { display: grid; gap: 4px; font-weight: 500; } .{c}__url { box-sizing: border-box; width: 100%; height: 36px; margin: 0; padding: 0 10px; border: 1px solid var(--muted, #666e7b); border-radius: 8px; background: var(--bg, #ffffff); color: var(--fg, #111318); font: inherit; font-size: 14px; font-weight: 400; }",
    ".{c}__acts { display: flex; flex-wrap: wrap; justify-content: flex-end; gap: 8px; } .{c}__act { box-sizing: border-box; height: 36px; margin: 0; padding: 0 12px; border: 1px solid var(--muted, #666e7b); border-radius: 8px; background: transparent; color: var(--fg, #111318); font: inherit; font-size: 13px; font-weight: 600; cursor: pointer; } .{c}__act--go { border-color: var(--fg, #111318); background: var(--fg, #111318); color: var(--bg, #ffffff); }",
    ".{c}__act:hover { box-shadow: 0 0 0 1px var(--fg, #111318); }",
    ".{c}__act:active { translate: 0 1px; }",
    # Large, and every tool where the pointer is coarse: 44px
    ".{c}--l { --_h: 44px; }",
    "@media (pointer: coarse) { .{c} { --_h: 44px; } .{c}__mi, .{c}__url, .{c}__act { min-height: 44px; } }",
]


def look_css(L):
    c = f"rte-{L['id']}"
    B = f".{c}__btn"
    fix = lambda x: x.replace("{c}", c).replace("{vars}", L["vars"]).replace("{L}", LIVE).replace("{U}", UP)
    lines = [fix(x) for x in BASE_CSS] + [fix(x) for x in L["rules"]]
    lines += [
        f"@media (prefers-reduced-motion: reduce) {{ {B}, .{c}__select {{ transition: none; }} {B}:hover + .{c}__tip, .{c}__tip:hover {{ animation: none; }} }}",
        # forced colours drop fills and shadows: an edge on every tool, Highlight for on, a dashed Highlight frame for mixed
        f'@media (forced-colors: active) {{ .{c}__bar, .{c}__tip, .{c}__menu, .{c}__link {{ border: 1px solid CanvasText; }} {B} {{ border-color: ButtonText; }} '
        f'{B}[aria-pressed="true"] {{ forced-color-adjust: none; background: Highlight; color: HighlightText; border-color: Highlight; }} {B}[aria-pressed="mixed"] {{ border: 2px dashed Highlight; }} '
        f'{B}[aria-disabled="true"], .{c}__select[aria-disabled="true"], .{c}__mi[aria-disabled="true"] {{ opacity: 1; color: GrayText; border-color: GrayText; }} '
        f"{B}:focus-visible, .{c}__select:focus-visible, .{c}__mi:focus-visible, .{c}__url:focus-visible, .{c}__act:focus-visible {{ outline-color: Highlight; }} }}",
    ]
    return "\n".join(lines)


# ------------------------------------------------------------------ the tools and their words
# A tool: id (also its data-cmd), t (button, toggle or link), icon, ks / mks (aria-keyshortcuts on Windows and Linux,
# and on Apple devices), flip (the icon mirrors in right-to-left).
TOOLS = [
    dict(id="undo", t="button", icon="undo", ks="Control+Z", mks="Meta+Z", flip=True),
    dict(id="redo", t="button", icon="redo", ks="Control+Y", mks="Meta+Shift+Z", flip=True),
    dict(id="bold", t="toggle", icon="bold", ks="Control+B", mks="Meta+B"),
    dict(id="italic", t="toggle", icon="italic", ks="Control+I", mks="Meta+I"),
    dict(id="underline", t="toggle", icon="underline", ks="Control+U", mks="Meta+U"),
    dict(id="link", t="link", icon="link", ks="Control+K", mks="Meta+K"),
    dict(id="strike", t="toggle", icon="strike", ks="Control+Shift+X", mks="Meta+Shift+X"),
    dict(id="code", t="toggle", icon="code", ks="Control+E", mks="Meta+E"),
    dict(id="bullet", t="toggle", icon="bullet", ks="Control+Shift+8", mks="Meta+Shift+8", flip=True),
    dict(id="number", t="toggle", icon="number", ks="Control+Shift+7", mks="Meta+Shift+7"),
]
# A group: id (its name is BASE["groups"][id]), part (the model key that switches it), select (the text style),
# p2 (moves into More when the bar doesn't fit), items (tool ids).
GROUPS = [
    dict(id="history", part="history", items=["undo", "redo"]),
    dict(id="style", part="style_on", select=True),
    dict(id="inline", items=["bold", "italic", "underline", "link"]),
    dict(id="extra", p2=True, items=["strike", "code"]),
    dict(id="lists", part="lists", p2=True, items=["bullet", "number"]),
]
FORMATS = ["bold", "italic", "underline", "link", "strike", "code", "bullet", "number"]   # off inside a code block

BASE = dict(
    label="Formatting", more="More tools", style_label="Text style", mixed_style="Mixed",
    groups=dict(history="History", inline="Text formatting", extra="Strikethrough and code", lists="Lists"),
    names=dict(undo="Undo", redo="Redo", bold="Bold", italic="Italic", underline="Underline", link="Link",
               strike="Strikethrough", code="Code", bullet="Bulleted list", number="Numbered list"),
    keys=dict(undo="Ctrl+Z", redo="Ctrl+Y", bold="Ctrl+B", italic="Ctrl+I", underline="Ctrl+U", link="Ctrl+K",
              strike="Ctrl+Shift+X", code="Ctrl+E", bullet="Ctrl+Shift+8", number="Ctrl+Shift+7"),
    mac_keys=dict(undo="⌘Z", redo="⇧⌘Z", bold="⌘B", italic="⌘I", underline="⌘U", link="⌘K",
                  strike="⇧⌘X", code="⌘E", bullet="⇧⌘8", number="⇧⌘7"),
    styles=[["p", "Paragraph"], ["h1", "Heading 1"], ["h2", "Heading 2"], ["h3", "Heading 3"], ["quote", "Quote"], ["code", "Code block"]],
    style="p",
    why_code="Formatting is off inside a code block.", why_ro="View only. Ask Dana Okafor for edit access.",
    link_edit="Edit link", link_title="Link", link_label="Link address", link_value="northwind.example/returns",
    apply="Apply", unlink="Remove link",
    on=[], mixed=[], undo=True, redo=False, in_code=False, readonly=False, linked=False, link_open=False,
    tip="", size="", mac=False, history=True, style_on=True, lists=True, shortcuts=True, overflow=True,
)


def esc(s):
    return _h.escape(str(s))


def _off(tid, m):
    """(unavailable, has a reason): view only switches every tool off, a code block the formats, and Undo and Redo
    follow the history."""
    if m.get("readonly"):
        return True, True
    if tid == "undo":
        return not m.get("undo"), False
    if tid == "redo":
        return not m.get("redo"), False
    if m.get("in_code") and tid in FORMATS:
        return True, True
    return False, False


def _pressed(tid, m):
    return "mixed" if tid in m["mixed"] else ("true" if tid in m["on"] else "false")


def _tool(c, t, m, keys, uid, first, sync, noted, link_open):
    tid = t["id"]
    off, why = _off(tid, m)
    label = m["link_edit"] if tid == "link" and m.get("linked") else m["names"][tid]
    a = [f'class="{c}__btn"', 'type="button"', f'data-cmd="{tid}"']
    if t["t"] == "toggle":
        a.append(f'aria-pressed="{_pressed(tid, m)}"')
    a.append(f'aria-label="{esc(label)}"')
    if t["t"] == "link":
        a.append('aria-haspopup="dialog"')
        if not off:
            a.append(f'popovertarget="{uid}-link"')
        if link_open:
            a.append('aria-expanded="true"')
    if m.get("shortcuts"):
        a.append(f'aria-keyshortcuts="{t["mks"] if m.get("mac") else t["ks"]}"')
    if off:
        a.append('aria-disabled="true"')
    if why and noted:
        a.append(f'aria-describedby="{uid}-why"')
    if sync:
        a.append(f'data-sync="{tid}"')
    a.append('tabindex="0"' if first else 'tabindex="-1"')
    tip = f'<span class="{c}__tip{" " + c + "__tip--show" if m.get("tip") == tid else ""}" aria-hidden="true">{esc(label)}'
    if m.get("shortcuts"):
        tip += f'<kbd class="{c}__kbd">{esc(keys[tid])}</kbd>'
    tip += "</span>"
    return f'<span class="{c}__item"><button {" ".join(a)}>{icon(t["icon"], 18, c + "__flip" if t.get("flip") else "")}</button>{tip}</span>'


def _select(c, m, uid, first, noted):
    cur = "code" if m.get("in_code") else m["style"]
    a = [f'class="{c}__select"']
    if m.get("readonly"):
        a.append('aria-disabled="true"')
        if noted:
            a.append(f'aria-describedby="{uid}-why"')
    a.append('tabindex="0"' if first else 'tabindex="-1"')
    opts = f'<option value="" selected disabled hidden>{esc(m["mixed_style"])}</option>' if cur == "mixed" else ""
    for sid, name in m["styles"]:
        opts += f'<option value="{sid}"{" selected" if sid == cur else ""}>{esc(name)}</option>'
    return (f'<label class="{c}__style"><span class="{c}__sr">{esc(m["style_label"])}</span>'
            f'<select {" ".join(a)}>{opts}</select>{icon("chev", 14, c + "__caret")}</label>')


def _twin(c, t, m, keys, uid, noted):
    """The More menu's copy of a tool: same state, same shortcut, same reason, kept in step by toolbar.js."""
    tid = t["id"]
    off, why = _off(tid, m)
    a = [f'class="{c}__mi"', 'type="button"', 'role="menuitemcheckbox"', 'tabindex="-1"', f'aria-checked="{_pressed(tid, m)}"']
    if m.get("shortcuts"):
        a.append(f'aria-keyshortcuts="{t["mks"] if m.get("mac") else t["ks"]}"')
    if off:
        a.append('aria-disabled="true"')
    if why and noted:
        a.append(f'aria-describedby="{uid}-why"')
    a.append(f'data-sync="{tid}"')
    inner = f'<span class="{c}__tick" aria-hidden="true"></span><span class="{c}__mlabel">{esc(m["names"][tid])}</span>'
    if m.get("shortcuts"):
        inner += f'<span class="{c}__mkbd" aria-hidden="true">{esc(keys[tid])}</span>'
    return f'<button {" ".join(a)}>{inner}</button>'


def render(look, m, uid="rte"):
    """HTML for one look in one state. m is BASE updated with the content, the size and keys controls, the state and
    the parts. uid prefixes the three ids: the More menu, the link field and the reason."""
    m = {**BASE, **m}
    c = f"rte-{look['id']}"
    tools = {t["id"]: t for t in TOOLS}
    keys = m["mac_keys"] if m.get("mac") else m["keys"]
    ro, in_code = bool(m.get("readonly")), bool(m.get("in_code"))
    note = m["why_ro"] if ro else (m["why_code"] if in_code else "")
    noted = bool(note)
    link_off = ro or in_code
    link_open = bool(m.get("link_open")) and not link_off
    mods = ""
    if m.get("size"):
        mods += f" {c}--{m['size']}"
    if link_open:
        mods += f" {c}--link"
    attrs = [f'class="{c}{mods}"']
    if m.get("lang"):
        attrs.append(f'lang="{m["lang"]}"')
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    out = [f'<div {" ".join(attrs)}>', f'  <div class="{c}__frame" data-ug="toolbar">',
           f'    <div class="{c}__bar" role="toolbar" aria-label="{esc(m["label"])}">']
    shown = [g for g in GROUPS if not g.get("part") or m.get(g["part"])]
    first = True
    for i, g in enumerate(shown):
        p2 = bool(m.get("overflow") and g.get("p2"))
        if i:
            out.append(f'      <span class="{c}__sep{" " + c + "__sep--p2" if p2 else ""}" role="separator" aria-orientation="vertical"></span>')
        if g.get("select"):
            out.append("      " + _select(c, m, uid, first, noted))
            first = False
            continue
        out.append(f'      <div class="{c}__group{" " + c + "__group--p2" if p2 else ""}" role="group" aria-label="{esc(m["groups"][g["id"]])}">')
        for tid in g["items"]:
            out.append("        " + _tool(c, tools[tid], m, keys, uid, first, p2, noted, link_open))
            first = False
        out.append("      </div>")
    late = [g for g in shown if g.get("p2")]
    if m.get("overflow") and late:
        rows = []
        for g in late:
            if rows:
                rows.append(f'<div class="{c}__msep" role="separator"></div>')
            for tid in g["items"]:
                rows.append(_twin(c, tools[tid], m, keys, uid, noted))
        out.append(f'      <span class="{c}__item {c}__item--more"><button class="{c}__btn {c}__more" type="button" aria-haspopup="menu" aria-expanded="false" '
                   f'aria-controls="{uid}-more" aria-label="{esc(m["more"])}" tabindex="-1">{icon("more", 18)}</button>'
                   f'<span class="{c}__tip" aria-hidden="true">{esc(m["more"])}</span>'
                   f'<div class="{c}__menu" role="menu" id="{uid}-more" aria-label="{esc(m["more"])}" data-ug="menu" hidden>{"".join(rows)}</div></span>')
    out.append("    </div>")
    out.append("  </div>")
    if noted:
        out.append(f'  <p class="{c}__note" id="{uid}-why">{icon("lock" if ro else "info", 14)}<span>{esc(note)}</span></p>')
    if not link_off:
        linked = bool(m.get("linked"))
        value = f' value="{esc(m["link_value"])}"' if linked else ""
        out.append(f'  <div class="{c}__link" id="{uid}-link" popover role="dialog" aria-label="{esc(m["link_title"])}">')
        out.append(f'    <label class="{c}__field"><span class="{c}__flabel">{esc(m["link_label"])}</span>'
                   f'<input class="{c}__url" type="url" inputmode="url" autocomplete="off" spellcheck="false"{value} autofocus></label>')
        acts = ""
        if linked:
            acts += f'<button class="{c}__act" type="button" data-cmd="unlink" popovertarget="{uid}-link" popovertargetaction="hide">{esc(m["unlink"])}</button>'
        acts += f'<button class="{c}__act {c}__act--go" type="button" data-cmd="link-apply" popovertarget="{uid}-link" popovertargetaction="hide">{esc(m["apply"])}</button>'
        out.append(f'    <div class="{c}__acts">{acts}</div>')
        out.append("  </div>")
    out.append("</div>")
    return "\n".join(out)


def named(html):
    """The toolbar has a name, every button has one (an aria-label or its own text), every format says its state
    with aria-pressed, and the select and the link field sit inside a label."""
    if not _re.search(r'role="toolbar" aria-label="[^"]+"', html):
        return False
    for tag, inner in _re.findall(r"(<button\b[^>]*>)(.*?)</button>", html, flags=_re.S):
        if not _re.search(r'aria-label="[^"]+"', tag) and not _re.sub(r"<[^>]+>", "", inner).strip():
            return False
    if _re.search(r'aria-pressed="(?!true"|false"|mixed")', html):
        return False
    fields = len(_re.findall(r"<(?:select|input)\b", html))
    return fields == len(_re.findall(r"<label\b[^>]*>(?:(?!</label>).)*?<(?:select|input)\b", html, flags=_re.S))


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = ('aria-pressed="true"', 'aria-pressed="mixed"', 'aria-checked="mixed"', 'aria-disabled="true"', 'aria-expanded="true"',
                ":hover", ":active", "focus-visible", ":dir(rtl)", "--l ", "--p2", "data-overflow", "data-measure",
                "__tip", "__kbd", "__sep", "__select", "--more", "__menu", "__note", "__link", "popover-open",
                "pointer: coarse", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
ON = dict(on=["bold", "underline"])
MIXED = dict(mixed=["bold"], on=["italic"], style="mixed")
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="pressed", name="Pressed", m={}, force="active"),
    dict(id="on", name="On", m=ON),
    dict(id="mixed", name="Mixed", m=MIXED),
    dict(id="disabled", name="In a code block", m=dict(in_code=True)),
    dict(id="readonly", name="View only", m=dict(readonly=True)),
]
PARITY_STATES = ("default", "on", "mixed", "disabled", "readonly")

CONTENT = [
    dict(id="long", name="Long names", m=dict(
        label="Formatting for the Northwind returns policy", more="More formatting tools", style_label="Text style of this block",
        groups=dict(history="Undo and redo history", inline="Text formatting", extra="Strikethrough and inline code", lists="Bulleted and numbered lists"),
        names=dict(undo="Undo the last change", redo="Redo the change you undid", bold="Bold (strong importance)", italic="Italic (emphasis)",
                   underline="Underline", link="Add a link to a page, a file or an email address", strike="Strikethrough (no longer correct)",
                   code="Inline code", bullet="Bulleted list", number="Numbered list"),
        styles=[["p", "Normal paragraph text"], ["h1", "Heading 1 · Page title"], ["h2", "Heading 2 · Section"],
                ["h3", "Heading 3 · Subsection"], ["quote", "Block quote"], ["code", "Code block (fixed width)"]],
        why_code="Bold, italic, underline, links and lists are off while the caret is inside a code block. Move out of the block or change its text style.",
        why_ro="You have view access to this document. Ask Dana Okafor, its owner, for edit access to format the text.",
        link_edit="Edit or remove this link", link_label="Link address, or search for a page")),
    dict(id="translated", name="Translated (+30%)", m=dict(
        lang="de", label="Formatierung", more="Weitere Werkzeuge", style_label="Textstil", mixed_style="Gemischt",
        groups=dict(history="Verlauf", inline="Textformatierung", extra="Durchgestrichen und Code", lists="Listen"),
        names=dict(undo="Rückgängig", redo="Wiederholen", bold="Fett", italic="Kursiv", underline="Unterstrichen", link="Link",
                   strike="Durchgestrichen", code="Code", bullet="Aufzählungsliste", number="Nummerierte Liste"),
        keys=dict(undo="Strg+Z", redo="Strg+Y", bold="Strg+B", italic="Strg+I", underline="Strg+U", link="Strg+K",
                  strike="Strg+Umschalt+X", code="Strg+E", bullet="Strg+Umschalt+8", number="Strg+Umschalt+7"),
        styles=[["p", "Absatz"], ["h1", "Überschrift 1"], ["h2", "Überschrift 2"], ["h3", "Überschrift 3"], ["quote", "Zitat"], ["code", "Codeblock"]],
        why_code="In einem Codeblock ist die Formatierung ausgeschaltet.", why_ro="Nur Ansicht. Bitten Sie Dana Okafor um Bearbeitungsrechte.",
        link_edit="Link bearbeiten", link_title="Link", link_label="Linkadresse", apply="Übernehmen", unlink="Link entfernen")),
    dict(id="rtl", name="Right to left", m=dict(
        lang="ar", dir="rtl", label="التنسيق", more="أدوات أخرى", style_label="نمط النص", mixed_style="متعدد",
        groups=dict(history="السجل", inline="تنسيق النص", extra="يتوسطه خط ورمز برمجي", lists="القوائم"),
        names=dict(undo="تراجع", redo="إعادة", bold="غامق", italic="مائل", underline="تسطير", link="رابط",
                   strike="يتوسطه خط", code="رمز برمجي", bullet="قائمة نقطية", number="قائمة مرقّمة"),
        styles=[["p", "فقرة"], ["h1", "عنوان 1"], ["h2", "عنوان 2"], ["h3", "عنوان 3"], ["quote", "اقتباس"], ["code", "كتلة برمجية"]],
        why_code="التنسيق غير متاح داخل كتلة برمجية.", why_ro="عرض فقط. اطلب من Dana Okafor صلاحية التعديل.",
        link_edit="تعديل الرابط", link_title="رابط", link_label="عنوان الرابط", apply="تطبيق", unlink="إزالة الرابط")),
]

CONTROLS = [
    dict(id="size", name="Size", default="m", options=[
        dict(id="m", name="Regular", m={}),
        dict(id="l", name="Large", m=dict(size="l"))]),
    dict(id="keys", name="Shortcut keys", default="ctrl", options=[
        dict(id="ctrl", name="Ctrl", m={}),
        dict(id="mac", name="⌘ on Apple", m=dict(mac=True))]),
]

PARTS = [
    dict(id="history", name="Undo and redo", on=True, m=dict(history=True), off=dict(history=False)),
    dict(id="style", name="Text style select", on=True, m=dict(style_on=True), off=dict(style_on=False)),
    dict(id="lists", name="Lists", on=True, m=dict(lists=True), off=dict(lists=False)),
    dict(id="shortcuts", name="Shortcut hints", on=True, m=dict(shortcuts=True), off=dict(shortcuts=False)),
    dict(id="overflow", name="More when narrow", on=True, js=True, m=dict(overflow=True), off=dict(overflow=False)),
]

# Page settings read by tools/complete.py and tools/build.py
SHOW = dict(on=["bold"], mixed=["italic"])   # what a look's tile draws; the copied code starts with every format off
LOCKED = ("Bold, Italic, Underline and Link", "the core tools")
WIDTH_LABEL = "Container width"
JS = dict(file="toolbar.js", parts=["*"], required=True,
          note="The bar formats nothing by itself: your editor sets aria-pressed from the selection and runs each data-cmd. The arrow keys, Home and End, the demo's toggling and More need",
          facts="adds the arrow keys, Home and End, flips aria-pressed on click and moves the low-priority groups into More; the same script as Toolbars. Your editor does the formatting")
# hover, focus and pressed are drawn on Bold
FORCE_FIRST = ("__btn", "__btn", '[data-cmd="bold"]')
ANATOMY_DEMO = dict(on=["bold"], mixed=["italic"], tip="underline", overflow=False)   # no More: the bar must not change after the pins are placed
ANATOMY_BOX = "__bar"
ANATOMY_SIDES = {"__bar": "left", "__group": "top", "__btn": "top", "__tip": "left", "__kbd": "right", "__sep": "top", "__select": "top"}
ANATOMY_PICK = {"__group": 0, "__btn": 2, "__tip": 4, "__kbd": 4, "__sep": 0}


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the size and keys controls, then state, then the parts switched
    on. The page's render-richtext.js composes the same way; tools/check.py compares the two."""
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
    """What render-richtext.js needs to render exactly as render() does."""
    return dict(base=BASE, svg=SVG, icons=ICONS, tools=TOOLS, groups=GROUPS, formats=FORMATS,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
_DE, _AR = CONTENT[1]["m"], CONTENT[2]["m"]
EDGES = [
    dict(id="roving-tabindex", title="One Tab stop", why="A formatting bar has ten or more tools. If each is a Tab stop, people press Tab ten times between the title and the text they came to write.",
         rule="One tool has tabindex=\"0\" and the rest -1. ← → move between tools, following the reading direction; Home and End jump to the ends; Tab leaves the bar and, coming back, lands on the tool used last.",
         ms=[{}]),
    dict(id="aria-pressed", title="On and off are said", why="A Bold button that only changes how it looks tells a screen reader nothing: people can't hear whether the text at the caret is bold.",
         rule="Every format is a toggle button with aria-pressed=\"true\" or \"false\", which your editor sets from the selection each time it changes. The name stays “Bold”: it never turns into “Remove bold”.",
         ms=[ON]),
    dict(id="mixed-selection", title="A selection that is partly bold", why="Select a sentence in which two words are bold: Bold is neither on nor off, and showing either one is wrong.",
         rule="The button carries aria-pressed=\"mixed\" and its own mark, different from on and from off. Pressing it makes the whole selection bold. When the selection spans two text styles, the select shows “Mixed” and not the first style.",
         ms=[MIXED]),
    dict(id="text-style-select", title="Text styles in a native select", why="Paragraph and the heading levels are one choice out of several, with names. Six toggle buttons take the room of the whole bar, and a custom list needs its own keyboard code.",
         rule="A native <select> inside a <label> (“Text style”) lists Paragraph, Heading 1 to 3, Quote and Code block, and shows the style at the caret. Inside the bar it keeps ↑ ↓ for its options; ← → move on to the next tool.",
         ms=[dict(style="h2")]),
    dict(id="overflow-menu", title="More, when the bar doesn't fit", why="Tools that are clipped can't be reached, and a bar that wraps on every resize moves buttons under people's pointers.",
         rule="The groups marked --p2 (strikethrough, code and the lists) move into More, a menu of checkbox items that keep their state, mixed included, and their shortcuts. toolbar.js measures the real bar, so it happens when the tools stop fitting and not at a fixed width. Bold, Italic, Underline and Link never move.",
         ms=[dict(width="narrow", on=["strike"], mixed=["bullet"])]),
    dict(id="shortcuts", title="Shortcuts shown and exposed", why="People who format all day use Ctrl+B, and nobody learns a shortcut that is only written in a help page.",
         rule="Each tool's tooltip shows its name and its keys on hover and on focus, and the button carries aria-keyshortcuts (Control+B, or Meta+B on Apple devices) for assistive tech. The bar doesn't listen for the keys: your editor does. Print the keys it really binds.",
         ms=[dict(tip="bold"), dict(tip="bold", mac=True)]),
    dict(id="disabled-in-code", title="Off inside a code block", why="Bold means nothing in a code block. If the tools vanish, the bar jumps; if they are disabled the usual way, they drop out of the arrow keys and nobody learns why.",
         rule="The formats and Link get aria-disabled=\"true\", not disabled: they stay in the arrow-key path, do nothing when pressed, and each points with aria-describedby to one sentence under the bar. The select reads Code block and still works, so do Undo and Redo.",
         ms=[dict(in_code=True)]),
    dict(id="link-field", title="A field for the link, not a prompt", why="window.prompt() can't be styled, labelled or checked, and it blocks the whole page while it is open.",
         rule="Link opens a small popover (the browser's popover attribute, no script) with one labelled field and Apply. Focus moves into the field; Esc closes it and returns focus to Link. In a link the button reads “Edit link”, the field holds the address and Remove link appears. Your editor reads the field when Apply is pressed.",
         ms=[dict(link_open=True), dict(link_open=True, linked=True)]),
    dict(id="undo-redo", title="Undo and Redo know when they're empty", why="A Redo with nothing to redo does nothing when pressed, and people press it twice to make sure.",
         rule="Undo and Redo are plain buttons, not toggles. With nothing to undo or redo the button gets aria-disabled=\"true\" and stays where it is, focusable, so the bar never reshuffles. In right-to-left pages their arrows mirror.",
         ms=[dict(undo=False, redo=False), dict(undo=True, redo=True)]),
    dict(id="not-colour", title="Three states without colour alone", why="On, off and partly on drawn as three shades of one colour can't be told apart by many colour-blind people, in sunlight or in a greyscale print.",
         rule="Off is the bare glyph. On adds a shape: a bar, a filled tile, a sunk key. Mixed adds a different one: a dashed bar or frame, a ring, a dash. Each mark has 3:1 against what is behind it, and aria-pressed says the same thing.",
         ms=[dict(on=["bold"], mixed=["italic"])]),
    dict(id="touch-size", title="44px on touch screens", why="A 36px icon button is easy with a mouse and a mis-tap with a thumb, and the tool next to Bold is often Italic.",
         rule="Tools are 36px, 40px in Dock. Where the pointer is coarse every tool, menu item and field is 44px, and the Large size does the same for any pointer. Tooltips need hover, so on touch the name comes from aria-label alone: keep the icons conventional.",
         ms=[dict(size="l")]),
    dict(id="translation", title="30% longer when translated", why="German names are longer (Durchgestrichen), the select grows with its longest option, and the shortcut labels change too (Strg+B).",
         rule="Names, the select's options, the reason and the shortcut labels all come from the markup, so they translate. aria-keyshortcuts keeps its fixed vocabulary (Control+B). More appears as soon as the translated bar stops fitting.",
         ms=[dict(_DE, tip="underline"), dict(_DE, in_code=True)]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the bar starts at the right. Arrow keys that ignore that send people the wrong way, and an Undo arrow that points left now points at the future.",
         rule="The bar is laid out with flex and logical properties, and toolbar.js reads the direction: → always moves to the tool on the right. Undo, Redo and the bulleted list mirror; glyphs drawn from letters and digits don't.",
         ms=[dict(_AR, on=["bold"]), dict(_AR, readonly=True)]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove fills and shadows, so a Bold that is on looks like every other tool.",
         rule="Under forced-colors: active every tool gets an edge, on turns Highlight, mixed gets a dashed Highlight frame and unavailable tools turn GrayText. The bar, the tooltip, the menu and the link field keep a CanvasText border.",
         ms=[dict(on=["bold"], mixed=["italic"])]),
    dict(id="reduced-motion", title="Reduced motion", why="A bar people use hundreds of times a day shouldn't move every time it is touched.",
         rule="Nothing in the bar moves by itself. Tooltips fade in over 150ms and More settles into place; under prefers-reduced-motion both appear at once and every state change is instant.",
         ms=[dict(tip="bold")]),
]

SPEC = dict(
    use=["The formatting controls of a rich text editor you already have. The bar is the control surface: it shows the state at the caret and names the command. It formats nothing by itself.",
         "Writing surfaces where people format often: documents, comments, notes, email.",
         "A fixed set of text formats that should stay in one predictable place, with one Tab stop."],
    avoid=[("A plain-text or Markdown-only field", "a message composer with a Markdown hint"),
           ("Tools for a table, a canvas or a file", "a toolbar"),
           ("One or two formats on a short field", "plain toggle buttons, or no formatting"),
           ("Actions on selected rows", "a bulk action bar")],
    anatomy=[("Toolbar", "__bar", "Required", "role=\"toolbar\" with an aria-label. One Tab stop; the arrow keys move inside."),
             ("Group", "__group", "Optional", "role=\"group\" with a name. Groups marked --p2 move into More when the bar is narrow."),
             ("Tool", "__btn", "Required", "A real <button> with data-cmd and an aria-label. Formats carry aria-pressed: true, false or mixed."),
             ("Tooltip", "__tip", "Optional", "The tool's name on hover and focus. Hidden from screen readers: the name is the aria-label."),
             ("Shortcut", "__kbd", "Optional", "The keys in the tooltip; the same keys in aria-keyshortcuts on the button."),
             ("Separator", "__sep", "Optional", "role=\"separator\" between groups. Not focusable."),
             ("Text style", "__select", "Optional", "A native select in a label: Paragraph, the headings, Quote, Code block."),
             ("More", "__more", "Optional", "A menu button for the groups that don't fit, with the same tools as checkbox items."),
             ("Reason", "__note", "Optional", "One sentence under the bar that says why tools are off, linked with aria-describedby."),
             ("Link field", "__link", "Optional", "A popover with a labelled address field, Apply and, in a link, Remove link.")],
    keys=[("Tab", "Moves into the bar, to the tool used last, then out to the text. The other tools are skipped."),
          ("← →", "Previous or next tool, following the reading direction, wrapping at the ends."),
          ("Home / End", "First or last tool."),
          ("Enter / Space", "Turns a format on or off, runs Undo or Redo, opens Link or More."),
          ("↑ ↓ in the select", "Change the text style. ← → leave the select for the next tool."),
          ("↓ on More", "Opens the menu: ↑ ↓ move, Enter or Space tick a format, Esc closes it and returns focus."),
          ("Esc", "Hides a tooltip; closes the link field or More and returns focus to its button."),
          ("Ctrl+B, Ctrl+I, Ctrl+U, Ctrl+K", "Belong to your editor, pressed in the text. The bar only shows them.")],
    sr=[("Entering", "“Formatting, toolbar,” then the focused tool. Wording varies by screen reader."),
        ("A format", "“Bold, toggle button, not pressed.” Screen readers that read aria-keyshortcuts add “Control+B”."),
        ("Partly applied", "“Bold, toggle button, partially pressed” (some say “mixed”)."),
        ("Text style", "“Text style, Paragraph,” as for any native select."),
        ("Unavailable", "“Bold, toggle button, unavailable. Formatting is off inside a code block.”"),
        ("Link", "“Link, button.” After Enter, focus is in the field: “Link address, edit text.”"),
        ("More", "“More tools, menu button.” Its items keep their state: “Strikethrough, menu item checkbox, not checked.”")],
    responsive=[("Narrow containers", "toolbar.js measures the bar: when it doesn't fit, strikethrough, code and the lists move into More. Narrower still, whole groups wrap; nothing is clipped."),
                ("Touch", "Every tool is 44px where the pointer is coarse, or anywhere with the Large size. Tooltips don't show on touch."),
                ("Zoom 200%", "Tools keep their size; the bar collapses into More, then wraps."),
                ("Above a phone keyboard", "Use one row that scrolls sideways, pinned to the foot of the editor with safe-area padding: the Mobile bar pattern."),
                ("High contrast", "On turns Highlight, mixed a dashed Highlight frame, unavailable GrayText.")],
    dos=[(dict(in_code=True, why_code=""), "Don't dim the tools without saying why.",
          dict(in_code=True), "Do keep them reachable and give the reason in one sentence."),
         (dict(on=["bold"]), "Don't show a partly bold selection as on, or as off.",
          dict(mixed=["bold"]), "Do mark it mixed, with a shape of its own."),
         (dict(tip="bold", shortcuts=False), "Don't keep the shortcuts in a help page.",
          dict(tip="bold"), "Do show the keys beside the tool's name."),
         (dict(on=["bullet", "number"], overflow=False), "Don't let two list types read as on at once.",
          dict(on=["bullet"], overflow=False), "Do set every state from the selection, in your editor.")],
)
