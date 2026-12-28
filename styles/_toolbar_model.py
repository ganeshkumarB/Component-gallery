"""Toolbars, covered end to end: one anatomy for three real bars (a text editor's formatting bar, a table's action bar
and a canvas's tool and zoom bar), eleven looks, two orientations, three sizes, every state (an unavailable control,
view only, working, failed) and the edge cases real products hit. Rendered by render() here and, in the browser,
by src/assets/js/render-toolbar.js (a line-for-line port; tools/check.py compares the two).

Anatomy:  <div class="tb-{look}[ --vertical][ --s|--l][ --sticky]" data-ug="toolbar" [dir] [role="region" when sticky]>
            <div __head>
              <div __bar role="toolbar" aria-label [aria-orientation="vertical"]>
                <div __group[ __group--p2] [role="group"|"radiogroup" aria-label]>
                  <span __item>
                    <button __btn[ __btn--text] [aria-pressed | role="radio" aria-checked | aria-haspopup="menu"] [aria-label]
                            [aria-keyshortcuts] [aria-disabled] [aria-describedby] tabindex> __icon [__label] [__chev] </button>
                    [<span __tip aria-hidden="true"> name [<kbd __kbd id>] [<span __why id>] </span>]
                    [<div __menu role="menu" id data-ug="menu" hidden> <button __mi role="menuitem…"> … </div>]
                  </span>
                  <span __item --select> <select __select aria-label> <svg __caret> </span>
                  <span __item --field> <input __input aria-label> </span>
                </div>
                <div __sep[ __sep--p2] role="separator" aria-orientation> …
                <span __item --more> <button __btn __more aria-haspopup="menu"> <span __tip> <div __menu> </span>
              </div>
              <p __status[ --busy|--error|--ro] id role="status"> </p>   the line is in the page from the start
            </div>
            [<div __doc>]   content under a sticky bar
          </div>
The markup is complete before any script runs: one control holds tabindex="0", the rest -1. toolbar.js adds the arrow
keys, toggling, the menus and Esc for tooltips, and moves the --p2 groups into More when the bar doesn't fit.
"""
import html as _h
import re as _re

SVG = '<svg{cls} aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {"bold": '<path d="M7 5h6a3.5 3.5 0 0 1 0 7H7zM7 12h7a3.5 3.5 0 0 1 0 7H7z"/>',
         "italic": '<path d="M10 5h8M6 19h8M14 5l-4 14"/>',
         "underline": '<path d="M7 4v7a5 5 0 0 0 10 0V4M5 20h14"/>',
         "left": '<path d="M4 6h16M4 10h10M4 14h16M4 18h10"/>',
         "center": '<path d="M4 6h16M7 10h10M4 14h16M7 18h10"/>',
         "right": '<path d="M4 6h16M10 10h10M4 14h16M10 18h10"/>',
         "link": '<path d="M10 14a4 4 0 0 0 5.66 0l3-3a4 4 0 0 0-5.66-5.66l-1 1"/><path d="M14 10a4 4 0 0 0-5.66 0l-3 3a4 4 0 0 0 5.66 5.66l1-1"/>',
         "clear": '<path d="M5 6V5h12v1M11 5l-3 14M6 19h5"/><path d="M15 14l5 5M20 14l-5 5"/>',
         "plus": '<path d="M12 5v14M5 12h14"/>',
         "filter": '<path d="M4 5h16l-6 7.5V19l-4-2v-4.5z"/>',
         "columns": '<rect x="4" y="4" width="16" height="16" rx="2"/><path d="M10 4v16M15 4v16"/>',
         "export": '<path d="M12 4v11M7 10l5 5 5-5M5 20h14"/>',
         "trash": '<path d="M4 7h16M10 11v6M14 11v6"/><path d="M6 7l1 13h10l1-13M9 7V4h6v3"/>',
         "pointer": '<path d="M5 4l5 15 2.5-6.5L19 10z"/>',
         "pan": '<path d="M12 3v18M3 12h18M9 6l3-3 3 3M9 18l3 3 3-3M6 9l-3 3 3 3M18 9l3 3-3 3"/>',
         "comment": '<path d="M4 5h16v11H9l-5 4z"/>',
         "zoomout": '<circle cx="11" cy="11" r="6"/><path d="M8.5 11h5M20 20l-4.5-4.5"/>',
         "zoomin": '<circle cx="11" cy="11" r="6"/><path d="M8.5 11h5M11 8.5v5M20 20l-4.5-4.5"/>',
         "fit": '<path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/>',
         "rotate": '<path d="M20 12a8 8 0 1 1-2.34-5.66M20 4v5h-5"/>',
         "more": '<circle cx="5" cy="12" r="1.5"/><circle cx="12" cy="12" r="1.5"/><circle cx="19" cy="12" r="1.5"/>',
         "chev": '<path d="M6 9l6 6 6-6"/>',
         "check": '<path d="M5 12l5 5 9-10"/>',
         "lock": '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>',
         "alert": '<circle cx="12" cy="12" r="9"/><path d="M12 7v6M12 16.5v.5"/>'}


def icon(name, size=16, cls="", width=2):
    return SVG.format(cls=f' class="{cls}"' if cls else "", s=size, w=width, p=ICONS[name])


# ------------------------------------------------------------------ looks (the skin over the anatomy)
# geo: button height and corner radius (px) at size M. rules: the look's own CSS, with {c} for its class,
# {L} for the guard that keeps hover and press off unavailable controls, {U} for the same on controls that
# aren't pressed or checked (those have their own hover), {P} for pressed or checked.
LIVE = ':not([aria-disabled="true"])'
UP = ':not([aria-disabled="true"]):not([aria-pressed="true"]):not([aria-checked="true"])'
ON = ('[aria-pressed="true"]', '[aria-checked="true"]')


def _on(rule):
    """A rule for pressed toggles and checked radios alike: the selector is written once per attribute."""
    if "{P}" not in rule:
        return rule
    sel, body = rule.split(" {", 1)
    return ", ".join(sel.replace("{P}", a) for a in ON) + " {" + body
LOOKS = [
    dict(id="quiet", name="Quiet", family="Flat", geo=(32, 8), rules=[
        ".{c}__btn:hover{U} { background: var(--bg-2, #f4f5f7); }",
        ".{c}__btn:active{U} { background: var(--line, #e5e7eb); }",
        ".{c}__btn{P} { background: color-mix(in srgb, var(--fg, #111318) 10%, transparent); border-color: var(--muted, #666e7b); box-shadow: inset 0 1px 2px rgba(0, 0, 0, .1); }",
        ".{c}__btn{P}:hover{L} { background: color-mix(in srgb, var(--fg, #111318) 15%, transparent); }"],
     note="Borderless buttons straight on the page, for document editors where the bar should recede while people write. Pressed adds a fill and an edge, not just a tint."),
    dict(id="framed", name="Framed", family="Flat", geo=(32, 7), rules=[
        ".{c}__bar { padding: calc(3px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg, #ffffff); box-shadow: 0 1px 2px rgba(16, 24, 40, .04); }",
        ".{c}__sep { margin-block: calc(-3px * var(--_k)); }",
        ".{c}--vertical .{c}__sep { margin-block: calc(4px * var(--_k)); margin-inline: calc(-3px * var(--_k)); }",
        ".{c}__btn:hover{U} { background: var(--bg-2, #f4f5f7); }",
        ".{c}__btn:active{U} { background: var(--line, #e5e7eb); }",
        ".{c}__btn{P} { background: var(--fg, #111318); color: var(--bg, #ffffff); }",
        ".{c}__btn{P}:hover{L} { background: var(--fg-hover, #2a2d36); }"],
     note="One bordered strip with full-height dividers: the classic editor bar, for forms and comment boxes. Pressed inverts, the clearest signal at 16px."),
    dict(id="dense", name="Dense", family="Flat", geo=(28, 2), rules=[
        ".{c}__bar { padding: 2px; border-block-end: 1px solid var(--line, #e5e7eb); background: var(--bg-2, #f4f5f7); }",
        ".{c}--vertical .{c}__bar { border-block-end: 0; border-inline-end: 1px solid var(--line, #e5e7eb); }",
        ".{c}__btn { font-size: 13px; }",
        ".{c}__btn:hover{U} { background: var(--bg, #ffffff); border-color: var(--line, #e5e7eb); }",
        ".{c}__btn:active{U} { background: var(--line, #e5e7eb); }",
        ".{c}__btn{P} { background: var(--line, #e5e7eb); box-shadow: inset 0 1px 2px rgba(0, 0, 0, .14), inset 0 -2px 0 var(--accent, #2f62e8); }",
        ".{c}__btn{P}:hover{L} { background: var(--line, #e5e7eb); }",
        ".{c}__select, .{c}__input { font-size: 13px; }"],
     note="28px squares on a grey rail, for data grids and admin consoles where height is scarce. Pressed sinks and gains a 2px base line."),
    dict(id="track", name="Track", family="Raised", geo=(30, 7), rules=[
        ".{c}__bar { padding: calc(3px * var(--_k)); border-radius: 10px; background: var(--bg-2, #f4f5f7); box-shadow: inset 0 0 0 1px var(--line, #e5e7eb); }",
        ".{c}__btn:hover{U} { background: color-mix(in srgb, var(--fg, #111318) 7%, transparent); }",
        ".{c}__btn:active{U} { background: color-mix(in srgb, var(--fg, #111318) 13%, transparent); }",
        ".{c}__btn{P} { background: var(--bg, #ffffff); box-shadow: 0 1px 2px rgba(0, 0, 0, .16), 0 0 0 1px var(--muted, #666e7b); }",
        ".{c}__btn{P}:hover{L} { background: var(--bg, #ffffff); }",
        ".{c}__select, .{c}__input { border-color: transparent; box-shadow: 0 0 0 1px var(--line, #e5e7eb); }"],
     note="A recessed track where pressed buttons rise as white chips, as in macOS. For settings panels and inspectors that already use segmented controls."),
    dict(id="floating", name="Floating", family="Raised", geo=(32, 8), rules=[
        ".{c}__bar { padding: calc(6px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 14px; background: var(--bg, #ffffff); box-shadow: 0 6px 20px rgba(0, 0, 0, .12), 0 1px 3px rgba(0, 0, 0, .08); }",
        ".{c}__btn:hover{U} { background: var(--bg-2, #f4f5f7); }",
        ".{c}__btn:active{U} { background: var(--line, #e5e7eb); }",
        ".{c}__btn{P} { background: var(--accent, #2f62e8); color: var(--on-accent, #ffffff); }",
        ".{c}__btn{P}:hover{L} { background: color-mix(in srgb, var(--accent, #2f62e8) 88%, var(--fg, #111318)); }"],
     note="A shadowed card that floats over canvases, maps and images. Pressed is a solid accent tile, so it holds up over busy content."),
    dict(id="ink", name="Ink", family="Raised", geo=(32, 6), rules=[
        ".{c}__bar { padding: calc(4px * var(--_k)); border-radius: 10px; background: var(--fg, #111318); color: var(--bg, #ffffff); }",
        ".{c}__sep { border-color: color-mix(in srgb, var(--bg, #ffffff) 22%, transparent); }",
        ".{c}__btn { color: inherit; }",
        ".{c}__btn:hover{U} { background: color-mix(in srgb, var(--bg, #ffffff) 14%, transparent); }",
        ".{c}__btn:active{U} { background: color-mix(in srgb, var(--bg, #ffffff) 24%, transparent); }",
        ".{c}__btn{P} { background: var(--bg, #ffffff); color: var(--fg, #111318); }",
        ".{c}__btn{P}:hover{L} { background: color-mix(in srgb, var(--bg, #ffffff) 85%, var(--fg, #111318)); }",
        ".{c}__btn:focus-visible, .{c}__select:focus-visible, .{c}__input:focus-visible { outline-color: var(--bg, #ffffff); }",
        ".{c}__select, .{c}__input { border-color: color-mix(in srgb, var(--bg, #ffffff) 30%, transparent); background: transparent; color: inherit; }",
        ".{c}__select option { background: var(--bg, #ffffff); color: var(--fg, #111318); }"],
     note="An inverted bar for selection toolbars and media viewers, standing off whatever is beneath. Pressed flips back to light; the focus ring is the page colour so it shows on ink in both themes."),
    dict(id="brutalist", name="Brutalist", family="Playful", geo=(34, 0), rules=[
        ".{c}__bar { gap: calc(4px * var(--_k)); margin-block-end: 4px; padding: calc(4px * var(--_k)); border: 2px solid var(--fg, #111318); background: var(--bg, #ffffff); box-shadow: 4px 4px 0 var(--fg, #111318); }",
        ".{c}__sep { border-inline-start-width: 2px; border-color: var(--fg, #111318); }",
        ".{c}--vertical .{c}__sep { border-block-start-width: 2px; }",
        ".{c}__btn, .{c}__select, .{c}__input { border: 2px solid var(--fg, #111318); box-shadow: 2px 2px 0 var(--fg, #111318); font-weight: 700; }",
        ".{c}__btn { letter-spacing: .04em; text-transform: uppercase; transition: background-color .15s, color .15s, translate .1s, box-shadow .1s; }",
        ".{c}__btn:hover{U} { background: var(--bg-2, #f4f5f7); }",
        ".{c}__btn:active{U} { translate: 2px 2px; box-shadow: none; }",
        ".{c}__btn{P} { background: var(--fg, #111318); color: var(--bg, #ffffff); translate: 2px 2px; box-shadow: none; }",
        ".{c}__btn{P}:hover{L} { background: var(--fg-hover, #2a2d36); }",
        ".{c}__menu { border: 2px solid var(--fg, #111318); border-radius: 0; box-shadow: 4px 4px 0 var(--fg, #111318); }",
        ".{c}__btn:focus-visible { outline-width: 3px; outline-offset: 3px; }"],
     note="Keycaps in an ink frame with hard shadows; a pressed button inverts and sinks into its shadow. Loud on purpose, for playful and creative tools."),
    # ---- 0.66.0: four more looks, each a different idea (same anatomy, bars, states and edge cases)
    dict(id="dock", name="Dock", family="Raised", geo=(36, 999), rules=[
        ".{c}__bar { padding: calc(6px * var(--_k)); gap: calc(4px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: calc((var(--_h) + 12px) * var(--_k) / 2 + 1px); background: color-mix(in srgb, var(--bg, #ffffff) 88%, transparent); "
        "box-shadow: 0 12px 32px -12px rgba(0, 0, 0, .24), 0 1px 2px rgba(0, 0, 0, .06); -webkit-backdrop-filter: blur(12px); backdrop-filter: blur(12px); }",
        ".{c}__sep { margin: calc(9px * var(--_k)) calc(3px * var(--_k)); }",
        ".{c}--vertical .{c}__sep { margin: calc(3px * var(--_k)) calc(9px * var(--_k)); }",
        ".{c}__btn { position: relative; transition: background-color .15s, color .15s, translate .2s cubic-bezier(.2, .8, .2, 1); }",
        ".{c}__btn:hover{L} { translate: 0 -2px; }",
        ".{c}__btn:hover{U} { background: var(--bg-2, #f4f5f7); }",
        ".{c}__btn:active{U} { background: var(--line, #e5e7eb); translate: 0; }",
        # pressed and checked: a soft fill and a short bar under the icon, as an open app sits in a dock
        ".{c}__btn{P} { background: color-mix(in srgb, var(--fg, #111318) 9%, transparent); }",
        ".{c}__btn{P}:hover{L} { background: color-mix(in srgb, var(--fg, #111318) 13%, transparent); }",
        '.{c}__btn{P}::after { content: ""; position: absolute; inset-inline: 0; inset-block-end: 2px; width: 12px; height: 3px; margin-inline: auto; border-radius: 2px; background: currentColor; }',
        ".{c}--vertical .{c}__btn{P}::after { inset-block: 0; inset-inline: 2px auto; width: 3px; height: 12px; margin: auto 0; }",
        ".{c}__select, .{c}__input { border-radius: 999px; }",
        ".{c}__menu { border-radius: 14px; }",
        "@media (prefers-reduced-motion: reduce) { .{c}__btn:hover { translate: none; } }"],
     note="A frosted pill whose tools lift as the pointer passes; what is on gets a short bar under it, as an open app does in a dock. For canvases, whiteboards and photo tools."),
    dict(id="islands", name="Islands", family="Grouped", geo=(32, 8), rules=[
        ".{c}__bar { gap: calc(6px * var(--_k)); }",
        ".{c}__group { gap: calc(2px * var(--_k)); padding: calc(3px * var(--_k)); border-radius: 11px; background: var(--bg-2, #f4f5f7); }",
        ".{c}__sep, .{c}--vertical .{c}__sep { margin: 0; border-color: transparent; }",
        ".{c}__btn:hover{U} { background: color-mix(in srgb, var(--fg, #111318) 7%, transparent); }",
        ".{c}__btn:active{U} { background: color-mix(in srgb, var(--fg, #111318) 13%, transparent); }",
        # on: a tinted chip with an accent edge and accent ink
        ".{c}__btn{P} { background: color-mix(in srgb, var(--accent, #2f62e8) 13%, var(--bg, #ffffff)); color: color-mix(in srgb, var(--accent, #2f62e8) 78%, var(--fg, #111318)); border-color: var(--accent, #2f62e8); }",
        ".{c}__btn{P}:hover{L} { background: color-mix(in srgb, var(--accent, #2f62e8) 20%, var(--bg, #ffffff)); }"],
     note="Each group of tools sits on its own island, with space instead of rules between them; what is on is a tinted chip with an accent edge. For editors with many groups."),
    dict(id="keys", name="Keys", family="Raised", geo=(34, 8), rules=[
        ".{c}__bar { gap: calc(6px * var(--_k)); padding-block-end: 3px; }",
        ".{c}__group { gap: calc(6px * var(--_k)); }",
        ".{c} { --_edge: color-mix(in srgb, var(--muted, #666e7b) 72%, var(--bg, #ffffff)); }",
        ".{c}__btn, .{c}__select, .{c}__input { border-color: var(--_edge); box-shadow: 0 2px 0 var(--_edge), 0 3px 6px -2px rgba(0, 0, 0, .12); }",
        ".{c}__btn { background: var(--bg, #ffffff); transition: background-color .12s, color .12s, translate .08s, box-shadow .08s; }",
        ".{c}__btn:hover{U} { background: var(--bg-2, #f4f5f7); }",
        ".{c}__btn:active{U} { translate: 0 2px; box-shadow: 0 0 0 var(--_edge); }",
        # on: the key stays down, with an ink edge
        ".{c}__btn{P} { translate: 0 2px; border-color: var(--fg, #111318); background: color-mix(in srgb, var(--fg, #111318) 10%, var(--bg, #ffffff)); box-shadow: inset 0 1px 3px rgba(0, 0, 0, .18); }",
        ".{c}__btn{P}:hover{L} { background: color-mix(in srgb, var(--fg, #111318) 14%, var(--bg, #ffffff)); }"],
     note="Soft keycaps with a 2px base: a press sinks the key, and a tool that is on stays down with an ink edge. For tools used from the keyboard as much as the pointer."),
    dict(id="ribbon", name="Ribbon", family="Labelled", geo=(52, 10), rules=[
        # icon tools show their name under the icon; the caption is the button's accessible name, so the two always match
        ".{c}__btn:not(.{c}__btn--text) { flex-direction: column; gap: 3px; height: auto; min-height: calc(var(--_h) * var(--_k)); min-width: calc(56px * var(--_k)); padding: calc(6px * var(--_k)) calc(6px * var(--_k)); }",
        ".{c}__btn[aria-label]:not(.{c}__btn--text)::after { content: attr(aria-label); display: -webkit-box; -webkit-box-orient: vertical; -webkit-line-clamp: 2; overflow: hidden; max-width: calc(76px * var(--_k)); "
        "font-size: 11px; font-weight: 500; line-height: 14px; text-align: center; white-space: normal; }",
        ".{c}__btn--text, .{c}__select, .{c}__input { height: calc(40px * var(--_k)); }",
        ".{c}__item--more .{c}__btn { min-width: calc(40px * var(--_k)); }",
        # too narrow for names: fold them away and become a compact icon bar, as a simplified ribbon does
        ".{c} { container-type: inline-size; }",
        "@container (max-width: 440px) { .{c}__bar { --_h: 36px; } .{c}__btn[aria-label]:not(.{c}__btn--text)::after { content: none; } "
        ".{c}__btn:not(.{c}__btn--text), .{c}__btn--text, .{c}__select, .{c}__input { height: calc(var(--_h) * var(--_k)); min-height: 0; } .{c}__btn:not(.{c}__btn--text) { min-width: calc(var(--_h) * var(--_k)); padding: 0; } }",
        ".{c}__btn:hover{U} { background: var(--bg-2, #f4f5f7); }",
        ".{c}__btn:active{U} { background: var(--line, #e5e7eb); }",
        # on: a lifted tile with an accent base line
        ".{c}__btn{P} { background: var(--bg-2, #f4f5f7); box-shadow: inset 0 -2px 0 var(--accent, #2f62e8); }",
        ".{c}__btn{P}:hover{L} { background: color-mix(in srgb, var(--fg, #111318) 9%, var(--bg-2, #f4f5f7)); }",
        ".{c}--vertical .{c}__btn{P} { box-shadow: inset 2px 0 0 var(--accent, #2f62e8); }",
        ".{c}:dir(rtl).{c}--vertical .{c}__btn{P} { box-shadow: inset -2px 0 0 var(--accent, #2f62e8); }"],
     note="Every tool shows its name under its icon, as in office ribbons and mobile editors. For people who don't use a tool every day; it takes more room, so let More catch the rest."),
]
FAMILIES = ["Flat", "Raised", "Grouped", "Labelled", "Playful"]

BASE_CSS = [
    ".{c} { --_h: {h}px; --_r: {r}px; --_k: var(--density, 1); box-sizing: border-box; width: 100%; min-width: 0; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }",
    ".{c}__head { display: flex; flex-wrap: wrap; align-items: center; gap: calc(8px * var(--_k)) 12px; }",
    # the bar wraps as a last resort so nothing is ever clipped; toolbar.js measures it without wrapping (data-measure)
    ".{c}__bar { display: flex; flex-wrap: wrap; align-items: center; gap: calc(2px * var(--_k)); box-sizing: border-box; min-width: 0; max-width: 100%; }",
    '.{c}__group { display: flex; flex-wrap: wrap; align-items: center; gap: inherit; min-width: 0; } .{c}[data-measure] :is(.{c}__bar, .{c}__group) { flex-wrap: nowrap; }',
    ".{c}__sep { flex: none; align-self: stretch; margin: calc(5px * var(--_k)) calc(4px * var(--_k)); border: 0; border-inline-start: 1px solid var(--line, #e5e7eb); }",
    ".{c}__item { position: relative; display: inline-flex; flex: none; }",
    ".{c}__btn { display: inline-flex; align-items: center; justify-content: center; gap: 6px; box-sizing: border-box; min-width: calc(var(--_h) * var(--_k)); height: calc(var(--_h) * var(--_k)); margin: 0; padding: 0; border: 1px solid transparent; border-radius: var(--_r); background: none; color: var(--fg, #111318); font: inherit; font-size: 14px; font-weight: 500; line-height: 1; white-space: nowrap; cursor: pointer; transition: background-color .15s, color .15s, box-shadow .15s, border-color .15s; }",
    ".{c}__btn--text { padding: 0 calc(10px * var(--_k)); }",
    '.{c}__icon { flex: none; width: 16px; height: 16px; } .{c}__chev { flex: none; margin-inline-start: -2px; opacity: .7; }',
    ".{c}__btn:focus-visible, .{c}__select:focus-visible, .{c}__input:focus-visible, .{c}__mi:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }",
    '.{c}__btn[aria-disabled="true"], .{c}__select[aria-disabled="true"] { opacity: .45; cursor: not-allowed; }',
    ".{c}__btn[aria-expanded=\"true\"] { background: var(--bg-2, #f4f5f7); }",
    # a native select and a text field keep their own keys; the chevron is drawn, not a background image
    '.{c}__item--select, .{c}__item--field { align-items: center; } .{c}__select { appearance: none; box-sizing: border-box; height: calc(var(--_h) * var(--_k)); margin: 0; padding: 0 calc(26px * var(--_k)) 0 calc(10px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: var(--_r); background: var(--bg, #ffffff); color: var(--fg, #111318); font: inherit; font-size: 14px; cursor: pointer; } .{c}:dir(rtl) .{c}__select { padding: 0 calc(10px * var(--_k)) 0 calc(26px * var(--_k)); } .{c}__caret { position: absolute; inset-inline-end: calc(8px * var(--_k)); top: 50%; translate: 0 -50%; pointer-events: none; }',
    '.{c}__input { box-sizing: border-box; width: calc(64px * var(--_k)); height: calc(var(--_h) * var(--_k)); margin: 0; padding: 0 6px; border: 1px solid var(--line, #e5e7eb); border-radius: var(--_r); background: var(--bg, #ffffff); color: var(--fg, #111318); font: inherit; font-size: 13px; font-variant-numeric: tabular-nums; text-align: center; } .{c}__input[aria-invalid="true"] { border-color: var(--danger, #b42318); box-shadow: inset 0 0 0 1px var(--danger, #b42318); } .{c}__input:read-only { background: var(--bg-2, #f4f5f7); }',
    # tooltips: after a pause on hover, at once on focus; hoverable (the ::before bridges the gap); Esc hides them
    ".{c}__tip { position: absolute; z-index: 3; top: calc(100% + 6px); left: 50%; translate: -50% 0; display: none; box-sizing: border-box; width: max-content; max-width: 240px; padding: 6px 10px; border-radius: 8px; background: var(--fg, #111318); color: var(--bg, #ffffff); font-size: 12px; font-weight: 500; line-height: 16px; letter-spacing: 0; text-align: center; text-transform: none; white-space: normal; }",
    # the bridge keeps the tooltip hoverable; the first one lines up with the bar's start and More's with its end
    '.{c}__tip::before { content: ""; position: absolute; inset: -8px 0 100%; } .{c}:not(.{c}--vertical) .{c}__group:first-child > .{c}__item:first-child > .{c}__tip { left: auto; inset-inline-start: 0; translate: none; } .{c}__item--more > .{c}__tip { left: auto; inset-inline-end: 0; translate: none; }',
    '.{c}__kbd { display: inline-block; margin-inline-start: 6px; padding: 0 5px; border-radius: 4px; background: color-mix(in srgb, var(--bg, #ffffff) 20%, transparent); font: inherit; font-family: ui-monospace, "SF Mono", Menlo, Consolas, monospace; font-size: 11px; } .{c}__why { display: block; margin-top: 2px; font-weight: 400; }',
    ".{c}__btn:hover + .{c}__tip, .{c}__tip:hover { display: block; animation: {c}-tip .15s ease-out .5s both; }",
    ".{c}__btn:focus-visible + .{c}__tip, .{c}__tip--show { display: block; animation: none; }",
    '.{c}__item[data-tip="off"] > .{c}__tip, .{c}__btn[aria-expanded="true"] + .{c}__tip { display: none; }',
    "@keyframes {c}-tip { from { opacity: 0; } }",
    # menus (Columns, More)
    ".{c}__menu { position: absolute; z-index: 4; top: calc(100% + 4px); inset-inline-start: 0; box-sizing: border-box; min-width: 200px; max-width: 280px; padding: 6px; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #ffffff); color: var(--fg, #111318); box-shadow: 0 1px 2px rgba(16, 24, 40, .04), 0 12px 32px -8px rgba(16, 24, 40, .16); }",
    '.{c}__menu[hidden] { display: none; } .{c}__item--more .{c}__menu { inset-inline-start: auto; inset-inline-end: 0; }',
    '.{c}__mi { position: relative; display: flex; align-items: center; gap: 8px; box-sizing: border-box; width: 100%; min-height: 32px; margin: 0; padding: 6px 10px 6px 30px; border: 0; border-radius: 8px; background: none; color: inherit; font: inherit; font-size: 14px; font-weight: 400; line-height: 20px; text-align: start; text-transform: none; letter-spacing: 0; cursor: pointer; } .{c}:dir(rtl) .{c}__mi { padding: 6px 30px 6px 10px; }',
    ".{c}__mi:hover{L}, .{c}__mi:focus{L} { background: var(--bg-2, #f4f5f7); }",
    ".{c}__mi:active{L} { background: var(--line, #e5e7eb); }",
    '.{c}__mi[aria-disabled="true"] { color: var(--muted, #666e7b); cursor: not-allowed; } .{c}__check { position: absolute; inset-inline-start: 9px; visibility: hidden; } .{c}__mi[aria-checked="true"] > .{c}__check { visibility: visible; } .{c}__mlabel { flex: 1; min-width: 0; } .{c}__mkbd { color: var(--muted, #666e7b); font-size: 12px; } .{c}__msep { margin: 4px 0; border-block-start: 1px solid var(--line, #e5e7eb); }',
    # overflow: toolbar.js sets data-overflow when the full bar doesn't fit; the --p2 groups then live in More
    '.{c}__item--more { display: none; } .{c}__more { flex: none; } .{c}[data-overflow="true"] .{c}__item--more { display: inline-flex; } .{c}[data-overflow="true"] :is(.{c}__group--p2, .{c}__sep--p2) { display: none; }',
    # the status line beside the bar: saving, failed, view only
    ".{c}__status { display: flex; align-items: center; gap: 6px; margin: 0; margin-inline-start: auto; color: var(--muted, #666e7b); font-size: 13px; line-height: 18px; }",
    '.{c}__status:empty { display: none; } .{c}__status svg { flex: none; } .{c}__status--error { color: var(--danger, #b42318); }',
    '.{c}__spinner { flex: none; box-sizing: border-box; width: 14px; height: 14px; border: 2px solid currentColor; border-right-color: transparent; border-radius: 50%; animation: {c}-spin .8s linear infinite; } @keyframes {c}-spin { to { transform: rotate(1turn); } }',
    # sizes
    '.{c}--s { --_k: calc(.85 * var(--density, 1)); } .{c}--l { --_k: calc(1.25 * var(--density, 1)); } .{c}--l .{c}__btn, .{c}--l .{c}__select, .{c}--l .{c}__input { min-width: max(44px, calc(var(--_h) * var(--_k))); height: max(44px, calc(var(--_h) * var(--_k))); }',
    # vertical: the bar, its groups and separators turn; tooltips open to the inline end
    '.{c}--vertical { display: flex; align-items: flex-start; gap: 12px; } .{c}--vertical .{c}__head { flex: none; flex-direction: column; align-items: flex-start; } .{c}--vertical .{c}__bar, .{c}--vertical .{c}__group { flex-direction: column; flex-wrap: nowrap; align-items: stretch; } .{c}--vertical .{c}__item { justify-content: center; } .{c}--vertical .{c}__btn--text { flex: 1; justify-content: flex-start; } .{c}--vertical .{c}__sep { margin: calc(4px * var(--_k)) calc(5px * var(--_k)); border-inline-start: 0; border-block-start: 1px solid var(--line, #e5e7eb); }',
    '.{c}--vertical .{c}__status { max-width: 160px; margin-inline-start: 0; } .{c}--vertical .{c}__tip { inset: auto; inset-block-start: 50%; inset-inline-start: calc(100% + 8px); translate: 0 -50%; } .{c}--vertical .{c}__tip::before { inset: 0; inset-inline: -10px 100%; } .{c}--vertical .{c}__menu { top: 0; inset-inline-start: calc(100% + 4px); }',
    # sticky: the head stays at the top of whatever scrolls (here the frame itself)
    ".{c}--sticky { max-height: calc(220px * var(--_k)); overflow-y: auto; overscroll-behavior: contain; border: 1px solid var(--line, #e5e7eb); border-radius: 14px; background: var(--bg, #ffffff); }",
    ".{c}--sticky:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }",
    '.{c}--sticky .{c}__head { position: sticky; top: 0; z-index: 2; padding: calc(8px * var(--_k)); background: var(--bg, #ffffff); box-shadow: 0 1px 0 var(--line, #e5e7eb); } .{c}--sticky.{c}--vertical .{c}__head { align-self: stretch; box-shadow: 1px 0 0 var(--line, #e5e7eb); }',
    '.{c}__doc { padding: 16px 20px; color: var(--fg, #111318); } .{c}__doc p { margin: 0 0 12px; } .{c}__dtitle { font-weight: 650; letter-spacing: -.01em; }',
]


def look_css(L):
    c = f"tb-{L['id']}"
    h, r = L["geo"]
    B = f".{c}__btn"
    lines = [x.replace("{c}", c).replace("{h}", str(h)).replace("{r}", str(r)).replace("{L}", LIVE) for x in BASE_CSS]
    lines += [_on(x.replace("{c}", c).replace("{L}", LIVE).replace("{U}", UP)) for x in L["rules"]]
    lines += [
        f"@media (prefers-reduced-motion: reduce) {{ {B}, .{c}__mi {{ transition: none; }} .{c}__spinner {{ animation: none; }} {B}:hover + .{c}__tip, .{c}__tip:hover {{ animation-duration: 1ms; }} }}",
        # forced colours drop fills and shadows: edges on every control, Highlight for pressed and checked
        f'@media (forced-colors: active) {{ .{c}__bar, .{c}__tip, .{c}__menu {{ border: 1px solid CanvasText; }} {B} {{ border-color: ButtonText; }} {B}{ON[0]}, {B}{ON[1]} {{ forced-color-adjust: none; background: Highlight; color: HighlightText; border-color: Highlight; }} {B}[aria-disabled="true"], .{c}__mi[aria-disabled="true"] {{ color: GrayText; }} {B}:focus-visible, .{c}__select:focus-visible, .{c}__input:focus-visible, .{c}__mi:focus-visible {{ outline-color: Highlight; }} }}',
    ]
    return "\n".join(lines)


# ------------------------------------------------------------------ the three bars and their words
# An item: t (toggle, radio, button, menu, select, field), id, key (its words), icon, text (label shown),
# on (pressed or checked), kbd/ks (shortcut shown / aria-keyshortcuts), edit (off when view only),
# dis (the control the Disabled state makes unavailable), busy (the control the Working state is running).
# A group: key (its name, or None for no group role), role, p2 (moves into More when the bar doesn't fit).
KINDS = {
    "editor": dict(p="e", groups=[
        dict(key="e_style", role="group", items=[
            dict(t="toggle", id="bold", key="e_bold", icon="bold", on=True, kbd="kb_b", ks="Control+B", edit=True),
            dict(t="toggle", id="italic", key="e_italic", icon="italic", kbd="kb_i", ks="Control+I", edit=True),
            dict(t="toggle", id="underline", key="e_under", icon="underline", kbd="kb_u", ks="Control+U", edit=True),
            dict(t="button", id="link", key="e_link", icon="link", kbd="kb_k", ks="Control+K", edit=True, dis=True)]),
        dict(key=None, items=[dict(t="select", id="size", key="e_size", opts="e_sizes", value="14", edit=True)]),
        dict(key="e_align", role="radiogroup", p2=True, items=[
            dict(t="radio", id="left", key="e_left", icon="left", on=True, edit=True),
            dict(t="radio", id="center", key="e_center", icon="center", edit=True),
            dict(t="radio", id="right", key="e_right", icon="right", edit=True)]),
        dict(key=None, p2=True, items=[dict(t="button", id="clear", key="e_clear", icon="clear", edit=True)]),
    ]),
    "table": dict(p="t", groups=[
        dict(key=None, items=[dict(t="button", id="add", key="t_add", icon="plus", text=True, edit=True)]),
        dict(key="t_view", role="group", items=[
            dict(t="toggle", id="filter", key="t_filter", icon="filter", text=True),
            dict(t="menu", id="columns", key="t_cols", icon="columns", text=True,
                 opts=[("t_c1", True), ("t_c2", True), ("t_c3", True), ("t_c4", True), ("t_c5", False)])]),
        dict(key="t_data", role="group", p2=True, items=[
            dict(t="button", id="export", key="t_export", icon="export", text=True, busy=True),
            dict(t="button", id="delete", key="t_delete", icon="trash", text=True, edit=True, dis=True)]),
    ]),
    "canvas": dict(p="c", groups=[
        dict(key="c_tool", role="radiogroup", items=[
            dict(t="radio", id="select", key="c_select", icon="pointer", on=True, kbd="kb_v", ks="V"),
            dict(t="radio", id="pan", key="c_pan", icon="pan", kbd="kb_h", ks="H"),
            dict(t="radio", id="comment", key="c_note", icon="comment", kbd="kb_c", ks="C", edit=True, dis=True)]),
        dict(key="c_zoom", role="group", items=[
            dict(t="button", id="zoomout", key="c_out", icon="zoomout", kbd="kb_out", ks="Control+-"),
            dict(t="field", id="level", key="c_level", val="c_val", bad="c_bad"),
            dict(t="button", id="zoomin", key="c_in", icon="zoomin", kbd="kb_in", ks="Control+=")]),
        dict(key="c_view", role="group", p2=True, items=[
            dict(t="button", id="fit", key="c_fit", icon="fit"),
            dict(t="button", id="rotate", key="c_rotate", icon="rotate"),
            dict(t="button", id="download", key="c_download", icon="export")]),
    ]),
}

KEYS = dict(kb_b="Ctrl+B", kb_i="Ctrl+I", kb_u="Ctrl+U", kb_k="Ctrl+K", kb_v="V", kb_h="H", kb_c="C", kb_out="Ctrl+−", kb_in="Ctrl+=")

BASE = dict(
    kind="editor", shortcuts=True, overflow=True, tip="",
    more="More",
    e_aria="Text formatting", e_style="Text", e_bold="Bold", e_italic="Italic", e_under="Underline",
    e_align="Alignment", e_left="Align left", e_center="Align centre", e_right="Align right",
    e_size="Font size", e_sizes=["12", "14", "16", "20", "24"], e_link="Insert link", e_clear="Clear formatting",
    e_dis="Select some text to add a link.", e_busy="Saving…", e_err="Couldn't save. Your changes are kept on this device.",
    e_ro="View only. Ask Priya Nair for edit access.",
    t_aria="Invoice actions", t_view="View", t_data="Data", t_add="Add row", t_filter="Filter", t_cols="Columns",
    t_c1="Customer", t_c2="Amount", t_c3="Due date", t_c4="Status", t_c5="Owner",
    t_export="Export CSV", t_delete="Delete", t_dis="Select rows to delete them.", t_busy="Exporting 1,284 rows…",
    t_err="Export failed. Check your connection and try again.", t_ro="View only. Ask Marcus Lee for edit access.",
    c_aria="Floor plan tools", c_tool="Tool", c_select="Select", c_pan="Pan", c_note="Comment", c_zoom="Zoom",
    c_out="Zoom out", c_level="Zoom level", c_val="100%", c_bad="4000%", c_in="Zoom in", c_view="View",
    c_fit="Fit to screen", c_rotate="Rotate", c_download="Download", c_dis="Only editors can comment.",
    c_busy="Loading full resolution…", c_err="Enter a zoom between 10% and 400%.", c_ro="View only. Ask Priya Nair for edit access.",
    d_title="Weekly update · Field Operations",
    d_1="Northwind Traders confirmed the March delivery window for all four depots.",
    d_2="Acme Logistics moved two pickups to Thursday; the route sheets are updated.",
    d_3="Priya Nair owns the depot handover. Marcus Lee covers the North region until Friday.",
    d_4="Open questions go in the comments on this page, not in email.",
    **KEYS,
)


def _e(s):
    return _h.escape(str(s))


def _desc(ids):
    out = []
    for i in ids:
        if i and i not in out:
            out.append(i)
    return out


def _menu(c, mid, label, rows):
    return (f'<div class="{c}__menu" role="menu" id="{mid}" aria-label="{_e(label)}" data-ug="menu" hidden>'
            + "".join(rows) + "</div>")


def _mi(c, role, label, checked=None, off=False, desc=(), sync="", ks="", kbd=""):
    a = [f'class="{c}__mi"', 'type="button"', f'role="{role}"', 'tabindex="-1"']
    if checked is not None:
        a.append(f'aria-checked="{"true" if checked else "false"}"')
    if ks:
        a.append(f'aria-keyshortcuts="{ks}"')
    if off:
        a.append('aria-disabled="true"')
    if desc:
        a.append(f'aria-describedby="{" ".join(desc)}"')
    if sync:
        a.append(f'data-sync="{sync}"')
    inner = icon("check", 14, c + "__check") if checked is not None else ""
    inner += f'<span class="{c}__mlabel">{_e(label)}</span>'
    if kbd:
        inner += f'<span class="{c}__mkbd" aria-hidden="true">{_e(kbd)}</span>'
    return f'<button {" ".join(a)}>{inner}</button>'


def _flags(it, m, p, uid):
    """Whether an item is unavailable, and what describes it: its shortcut, why it's off, the status line."""
    dis = bool(m.get("disabled") and it.get("dis"))
    ro = bool(m.get("readonly") and it.get("edit"))
    busy = bool(m.get("loading") and it.get("busy"))
    err = bool(m.get("error") and it["t"] == "field")
    reason = m[p + "_dis"] if dis else ""
    kbd = m[it["kbd"]] if m.get("shortcuts") and it.get("kbd") else ""
    why = _desc([f"{uid}-why-{it['id']}" if reason else "", f"{uid}-status" if ro or busy or err else ""])
    desc = _desc([f"{uid}-key-{it['id']}" if kbd else ""] + why)
    return dict(off=dis or ro or busy, ro=ro, err=err, reason=reason, kbd=kbd, why=why, desc=desc)


def _item(c, it, m, p, uid, first, sync, v):
    t, label = it["t"], m[it["key"]]
    f = _flags(it, m, p, uid)
    tab = 'tabindex="0"' if first else 'tabindex="-1"'
    if t == "select":
        a = [f'class="{c}__select"', f'aria-label="{_e(label)}"']
        if f["off"]:
            a.append('aria-disabled="true"')
        if f["desc"]:
            a.append(f'aria-describedby="{" ".join(f["desc"])}"')
        a.append(tab)
        opts = "".join(f'<option{" selected" if o == it["value"] else ""}>{_e(o)}</option>' for o in m[it["opts"]])
        return f'<span class="{c}__item {c}__item--select"><select {" ".join(a)}>{opts}</select>{icon("chev", 14, c + "__caret")}</span>'
    if t == "field":
        a = [f'class="{c}__input"', 'type="text"', 'inputmode="decimal"', 'autocomplete="off"', 'size="5"',
             f'aria-label="{_e(label)}"', f'value="{_e(m[it["bad"]] if f["err"] else m[it["val"]])}"']
        if f["ro"]:
            a.append("readonly")
        if f["err"]:
            a.append('aria-invalid="true"')
        if f["desc"]:
            a.append(f'aria-describedby="{" ".join(f["desc"])}"')
        a.append(tab)
        return f'<span class="{c}__item {c}__item--field"><input {" ".join(a)}></span>'
    shown = bool(it.get("text"))
    a = [f'class="{c}__btn{"" if not shown else " " + c + "__btn--text"}"', 'type="button"']
    if t == "toggle":
        a.append(f'aria-pressed="{"true" if it.get("on") else "false"}"')
    if t == "radio":
        a += ['role="radio"', f'aria-checked="{"true" if it.get("on") else "false"}"']
    if t == "menu":
        a += ['aria-haspopup="menu"', 'aria-expanded="false"', f'aria-controls="{uid}-{it["id"]}-menu"']
    if not shown:
        a.append(f'aria-label="{_e(label)}"')
    if f["kbd"]:
        a.append(f'aria-keyshortcuts="{it["ks"]}"')
    if f["off"]:
        a.append('aria-disabled="true"')
    if f["desc"]:
        a.append(f'aria-describedby="{" ".join(f["desc"])}"')
    if sync:
        a.append(f'data-sync="{it["id"]}"')
    a.append(tab)
    inner = icon(it["icon"], 16, c + "__icon")
    if shown:
        inner += f'<span class="{c}__label">{_e(label)}</span>'
    if t == "menu":
        inner += icon("chev", 14, c + "__chev")
    tip = ""
    if not shown or f["kbd"] or f["reason"]:
        tcls = f"{c}__tip" + (f" {c}__tip--show" if m.get("tip") == it["id"] else "")
        tip = f'<span class="{tcls}" aria-hidden="true">' + ("" if shown else _e(label))
        if f["kbd"]:
            tip += f'<kbd class="{c}__kbd" id="{uid}-key-{it["id"]}">{_e(f["kbd"])}</kbd>'
        if f["reason"]:
            tip += f'<span class="{c}__why" id="{uid}-why-{it["id"]}">{_e(f["reason"])}</span>'
        tip += "</span>"
    menu = ""
    if t == "menu":
        menu = _menu(c, f'{uid}-{it["id"]}-menu', label, [_mi(c, "menuitemcheckbox", m[k], on) for k, on in it["opts"]])
    return f'<span class="{c}__item"><button {" ".join(a)}>{inner}</button>{tip}{menu}</span>'


def _twin(c, it, m, p, uid):
    """The More menu's copy of a toolbar control: same state, same reason, kept in step by toolbar.js."""
    f = _flags(it, m, p, uid)
    role = {"toggle": "menuitemcheckbox", "radio": "menuitemradio"}.get(it["t"], "menuitem")
    checked = bool(it.get("on")) if it["t"] in ("toggle", "radio") else None
    return _mi(c, role, m[it["key"]], checked, f["off"], f["why"], it["id"],
               it["ks"] if f["kbd"] else "", f["kbd"])


def render(look, m, uid="toolbar"):
    """HTML for one look in one state. m is BASE updated with the kind, orientation, size, state, content and parts."""
    m = {**BASE, **m}
    c = f"tb-{look['id']}"
    kind = KINDS[m["kind"]]
    p = kind["p"]
    v = bool(m.get("vertical"))
    mods = ""
    if v:
        mods += f" {c}--vertical"
    if m.get("size") and m["size"] != "m":
        mods += f" {c}--{m['size']}"
    if m.get("sticky"):
        mods += f" {c}--sticky"
    attrs = [f'class="{c}{mods}"', 'data-ug="toolbar"']
    if m.get("sticky"):
        attrs += ['role="region"', f'aria-label="{_e(m["d_title"])}"', 'tabindex="0"']
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    bar = [f'class="{c}__bar"', 'role="toolbar"', f'aria-label="{_e(m[p + "_aria"])}"']
    if v:
        bar.append('aria-orientation="vertical"')
    out = [f'<div {" ".join(attrs)}>', f'  <div class="{c}__head">', f'    <div {" ".join(bar)}>']
    first = True
    for gi, g in enumerate(kind["groups"]):
        p2 = bool(m.get("overflow") and g.get("p2"))
        if gi:
            out.append(f'      <div class="{c}__sep{" " + c + "__sep--p2" if p2 else ""}" role="separator" aria-orientation="{"horizontal" if v else "vertical"}"></div>')
        ga = [f'class="{c}__group{" " + c + "__group--p2" if p2 else ""}"']
        if g.get("key"):
            ga += [f'role="{g["role"]}"', f'aria-label="{_e(m[g["key"]])}"']
        out.append(f'      <div {" ".join(ga)}>')
        for it in g["items"]:
            out.append("        " + _item(c, it, m, p, uid, first, p2, v))
            first = False
        out.append("      </div>")
    late = [g for g in kind["groups"] if g.get("p2")]
    if m.get("overflow") and late:
        rows = []
        for g in late:
            if rows:
                rows.append(f'<div class="{c}__msep" role="separator"></div>')
            twins = [_twin(c, it, m, p, uid) for it in g["items"]]
            if g.get("role") == "radiogroup":
                rows.append(f'<div class="{c}__mgroup" role="group" aria-label="{_e(m[g["key"]])}">' + "".join(twins) + "</div>")
            else:
                rows += twins
        out.append(f'      <span class="{c}__item {c}__item--more"><button class="{c}__btn {c}__more" type="button" aria-haspopup="menu" aria-expanded="false" aria-controls="{uid}-more" aria-label="{_e(m["more"])}" tabindex="-1">{icon("more", 16, c + "__icon")}</button>'
                   f'<span class="{c}__tip" aria-hidden="true">{_e(m["more"])}</span>{_menu(c, uid + "-more", m["more"], rows)}</span>')
    out.append("    </div>")
    if m.get("error"):
        st, body = " " + c + "__status--error", icon("alert", 14) + _e(m[p + "_err"])
    elif m.get("loading"):
        st, body = " " + c + "__status--busy", f'<span class="{c}__spinner" aria-hidden="true"></span>' + _e(m[p + "_busy"])
    elif m.get("readonly"):
        st, body = " " + c + "__status--ro", (icon("lock", 14) + _e(m[p + "_ro"])) if m[p + "_ro"] else ""
    else:
        st, body = "", ""
    out.append(f'    <p class="{c}__status{st}" id="{uid}-status" role="status">{body}</p>')
    out.append("  </div>")
    if m.get("sticky"):
        out.append(f'  <div class="{c}__doc"><p class="{c}__dtitle">{_e(m["d_title"])}</p><p>{_e(m["d_1"])}</p><p>{_e(m["d_2"])}</p><p>{_e(m["d_3"])}</p><p>{_e(m["d_4"])}</p></div>')
    out.append("</div>")
    return "\n".join(out)


def named(html):
    """The toolbar has a name; every button, select and field has one too."""
    if not _re.search(r'role="toolbar" aria-label="[^"]+"', html):
        return False
    for tag, inner in _re.findall(r"(<button\b[^>]*>)(.*?)</button>", html, flags=_re.S):
        if 'aria-label="' not in tag and not _re.search(r'__m?label">[^<]+<', inner):
            return False
    return all('aria-label="' in x for x in _re.findall(r"<(?:select|input)\b[^>]*>", html))


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = ('aria-pressed="true"', 'aria-checked="true"', 'aria-disabled="true"', 'aria-invalid="true"', 'aria-expanded="true"',
                ":read-only", "focus-visible", ":hover", ":active", ":dir(rtl)", "--vertical", "--s ", "--l ", "--sticky", "--p2",
                "data-overflow", "__tip", "__kbd", "__why", "__sep", "__more", "__menu", "__status--error", "__spinner",
                "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="pressed", name="Pressed", m={}, force="active"),
    dict(id="disabled", name="Unavailable item", m=dict(disabled=True)),
    dict(id="readonly", name="View only", m=dict(readonly=True)),
    dict(id="loading", name="Working", m=dict(loading=True)),
    dict(id="error", name="Error", m=dict(error=True)),
]
PARITY_STATES = ("default", "disabled", "readonly", "loading", "error")

CONTENT = [
    dict(id="long", name="Long labels", m=dict(
        e_aria="Formatting for the Northwind Traders delivery notes", e_bold="Bold (strong emphasis)", e_italic="Italic (emphasis)",
        e_under="Underline", e_left="Align text to the left", e_center="Centre text", e_right="Align text to the right",
        e_link="Insert or edit a link", e_clear="Clear all formatting from the selection",
        e_dis="Select some text first, then add a link to a page, a file or an email address.",
        e_busy="Saving the delivery notes for Northwind Traders…",
        e_err="Couldn't save the delivery notes for Northwind Traders. Your changes are kept on this device until the connection returns.",
        e_ro="You have view access to this document. Ask Priya Nair, its owner, for edit access.",
        t_aria="Actions for the Acme Logistics invoice table", t_add="Add invoice row", t_filter="Filter by status and owner",
        t_cols="Show or hide columns", t_export="Export 1,284 rows as CSV", t_delete="Delete selected invoices",
        t_dis="Select one or more invoices from Acme Logistics or Northwind Traders to delete them.",
        t_busy="Exporting 1,284 invoice rows for Acme Logistics and Northwind Traders…",
        t_err="The export failed before it finished. Check your connection and try again; nothing was downloaded.",
        t_ro="You have view access to these invoices. Ask Marcus Lee, the finance admin, for edit access.",
        c_aria="Tools for the North depot floor plan", c_select="Select and move", c_pan="Pan around the plan", c_note="Add a comment pin",
        c_out="Zoom out by 10%", c_in="Zoom in by 10%", c_fit="Fit the whole plan to the screen", c_rotate="Rotate 90° clockwise",
        c_download="Download as PDF", c_dis="Only editors of the North depot floor plan can add comments. Ask Priya Nair for access.",
        c_busy="Loading the full-resolution North depot floor plan…", c_err="Enter a zoom level between 10% and 400%, such as 150%.")),
    dict(id="translated", name="Translated (+30%)", m=dict(
        more="Mehr",
        e_aria="Textformatierung", e_style="Text", e_bold="Fett", e_italic="Kursiv", e_under="Unterstrichen",
        e_align="Ausrichtung", e_left="Linksbündig", e_center="Zentriert", e_right="Rechtsbündig", e_size="Schriftgröße",
        e_link="Link einfügen", e_clear="Formatierung löschen",
        e_dis="Markieren Sie Text, um einen Link hinzuzufügen.", e_busy="Wird gespeichert…",
        e_err="Speichern fehlgeschlagen. Ihre Änderungen bleiben auf diesem Gerät erhalten.",
        e_ro="Nur Ansicht. Bitten Sie Priya Nair um Bearbeitungsrechte.",
        t_aria="Rechnungsaktionen", t_view="Ansicht", t_data="Daten", t_add="Zeile hinzufügen", t_filter="Filtern", t_cols="Spalten",
        t_c1="Kunde", t_c2="Betrag", t_c3="Fälligkeitsdatum", t_c4="Status", t_c5="Verantwortlich",
        t_export="Als CSV exportieren", t_delete="Löschen", t_dis="Wählen Sie Zeilen aus, um sie zu löschen.",
        t_busy="1.284 Zeilen werden exportiert…", t_err="Export fehlgeschlagen. Prüfen Sie Ihre Verbindung und versuchen Sie es erneut.",
        t_ro="Nur Ansicht. Bitten Sie Marcus Lee um Bearbeitungsrechte.",
        c_aria="Grundriss-Werkzeuge", c_tool="Werkzeug", c_select="Auswählen", c_pan="Verschieben", c_note="Kommentieren",
        c_zoom="Zoom", c_out="Verkleinern", c_level="Zoomstufe", c_val="100 %", c_bad="4000 %", c_in="Vergrößern", c_view="Ansicht",
        c_fit="An Bildschirm anpassen", c_rotate="Drehen", c_download="Herunterladen", c_dis="Nur Bearbeiter können kommentieren.",
        c_busy="Volle Auflösung wird geladen…", c_err="Geben Sie einen Zoom zwischen 10 % und 400 % ein.",
        c_ro="Nur Ansicht. Bitten Sie Priya Nair um Bearbeitungsrechte.",
        d_title="Wochenbericht · Field Operations",
        d_1="Northwind Traders hat das Lieferfenster im März für alle vier Depots bestätigt.",
        d_2="Acme Logistics hat zwei Abholungen auf Donnerstag verschoben; die Tourenpläne sind aktualisiert.",
        d_3="Priya Nair verantwortet die Depotübergabe. Marcus Lee betreut die Region Nord bis Freitag.",
        d_4="Offene Fragen bitte in den Kommentaren auf dieser Seite, nicht per E-Mail.",
        kb_b="Strg+B", kb_i="Strg+I", kb_u="Strg+U", kb_k="Strg+K", kb_out="Strg+−", kb_in="Strg+=")),
    dict(id="rtl", name="Right to left", m=dict(
        dir="rtl", more="المزيد",
        e_aria="تنسيق النص", e_style="النص", e_bold="غامق", e_italic="مائل", e_under="تسطير",
        e_align="المحاذاة", e_left="محاذاة لليسار", e_center="توسيط", e_right="محاذاة لليمين", e_size="حجم الخط",
        e_link="إدراج رابط", e_clear="مسح التنسيق",
        e_dis="حدّد نصًا لإضافة رابط.", e_busy="جارٍ الحفظ…", e_err="تعذّر الحفظ. تغييراتك محفوظة على هذا الجهاز.",
        e_ro="عرض فقط. اطلب من Priya Nair صلاحية التعديل.",
        t_aria="إجراءات الفواتير", t_view="العرض", t_data="البيانات", t_add="إضافة صف", t_filter="تصفية", t_cols="الأعمدة",
        t_c1="العميل", t_c2="المبلغ", t_c3="تاريخ الاستحقاق", t_c4="الحالة", t_c5="المسؤول",
        t_export="تصدير CSV", t_delete="حذف", t_dis="حدّد صفوفًا لحذفها.", t_busy="جارٍ تصدير 1,284 صفًا…",
        t_err="فشل التصدير. تحقّق من اتصالك وحاول مرة أخرى.", t_ro="عرض فقط. اطلب من Marcus Lee صلاحية التعديل.",
        c_aria="أدوات المخطط", c_tool="الأداة", c_select="تحديد", c_pan="تحريك", c_note="تعليق", c_zoom="التكبير",
        c_out="تصغير", c_level="مستوى التكبير", c_in="تكبير", c_view="العرض", c_fit="ملاءمة الشاشة", c_rotate="تدوير",
        c_download="تنزيل", c_dis="يمكن للمحررين فقط إضافة تعليقات.", c_busy="جارٍ تحميل الدقة الكاملة…",
        c_err="أدخل نسبة تكبير بين 10% و400%.", c_ro="عرض فقط. اطلب من Priya Nair صلاحية التعديل.",
        d_title="التحديث الأسبوعي · Field Operations",
        d_1="أكّدت Northwind Traders موعد التسليم في مارس لجميع المستودعات الأربعة.",
        d_2="نقلت Acme Logistics عمليتَي استلام إلى يوم الخميس، وجداول المسارات محدّثة.",
        d_3="تتولى Priya Nair تسليم المستودع، ويغطي Marcus Lee المنطقة الشمالية حتى الجمعة.",
        d_4="ضع الأسئلة المفتوحة في التعليقات على هذه الصفحة، لا في البريد الإلكتروني.")),
]

CONTROLS = [
    dict(id="kind", name="Toolbar", default="editor", options=[
        dict(id="editor", name="Editor", m={}),
        dict(id="table", name="Table", m=dict(kind="table")),
        dict(id="canvas", name="Canvas", m=dict(kind="canvas"))]),
    dict(id="orient", name="Orientation", default="h", options=[
        dict(id="h", name="Horizontal", m={}),
        dict(id="v", name="Vertical", m=dict(vertical=True))]),
    dict(id="size", name="Size", default="m", options=[
        dict(id="s", name="S", m=dict(size="s")),
        dict(id="m", name="M", m={}),
        dict(id="l", name="L", m=dict(size="l"))]),
]

PARTS = [
    dict(id="shortcuts", name="Shortcut hints", m=dict(shortcuts=True), off=dict(shortcuts=False), on=True),
    dict(id="overflow", name="More menu when narrow", m=dict(overflow=True), off=dict(overflow=False), on=True),
    dict(id="sticky", name="Sticky over content", m=dict(sticky=True)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Toolbar label", "names the set of controls")
WIDTH_LABEL = "Container width"
JS = dict(file="toolbar.js", parts=["*"], required=True, note="The arrow keys, toggling, the menus and the More overflow need",
          facts="adds the arrow keys, toggling, the menus and the More overflow")
# focus shows on the control that holds the tab stop (Bold, Add row, Select); hover and pressed on one control
# that isn't pressed: the tab stop if it isn't (Add row), else the second control of the first group (Italic, Pan)
_LOOSE = (':is([tabindex="0"]:not([aria-pressed="true"]):not([aria-checked="true"]), '
          ':first-child > :nth-child(2) > [aria-pressed="false"], :first-child > :nth-child(2) > [aria-checked="false"])')
FORCE_FIRST = ("__btn", "__btn", {"hover": _LOOSE, "active": _LOOSE, "focus": '[tabindex="0"]'})
ANATOMY_DEMO = dict(tip="bold", loading=True, overflow=False)   # no overflow: the bar must not change after the pins are placed
ANATOMY_BOX = "__bar"
ANATOMY_SIDES = {"__bar": "left", "__group": "top", "__btn": "top", "__tip": "left", "__kbd": "right", "__sep": "top",
                 "__select": "top", "__status": "top"}
ANATOMY_PICK = {"__group": 0, "__btn": 2, "__tip": 0, "__kbd": 0, "__sep": 0}


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-toolbar.js composes the same way; tools/check.py compares the two."""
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
    """What render-toolbar.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG, kinds=KINDS,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
EDGES = [
    dict(id="long-label", title="Long labels", why="Text buttons in a table bar grow with every product decision (“Export 1,284 rows as CSV”), and tooltips and reasons grow with them.",
         rule="Buttons never wrap or truncate their own label. The bar moves its low-priority group into More, then wraps whole groups; tooltips wrap at 240px.",
         ms=[dict(CONTENT[0]["m"], kind="table")]),
    dict(id="translation", title="30% longer when translated", why="A bar that fits in English overflows in German, and a breakpoint picked for English collapses at the wrong width.",
         rule="toolbar.js measures the real bar in the real language, so More appears exactly when the labels stop fitting, not at a fixed width. Shortcut names translate too (Strg+B).",
         ms=[dict(CONTENT[1]["m"], kind="table"), dict(CONTENT[1]["m"])]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the first control is on the right, and arrow keys that ignore that send people the wrong way.",
         rule="The bar is laid out with flex and logical properties. toolbar.js reads the direction, so → always moves to the control on the right; More opens towards the bar.",
         ms=[CONTENT[2]["m"], dict(CONTENT[2]["m"], kind="canvas")]),
    dict(id="keyboard", title="One tab stop, arrow keys inside", why="A formatting bar with twelve buttons costs twelve Tab presses before people reach the document they came to edit.",
         rule="Only one control has tabindex=\"0\"; the rest have -1. ← → move (wrapping at the ends; add data-wrap=\"false\" to stop), Home and End jump, and Tab returns to the last control used.",
         ms=[{}]),
    dict(id="fields", title="Selects and fields keep their keys", why="If the toolbar takes ↑ ↓ from a font-size select or ← → from a zoom field, people can't change the size or move the caret.",
         rule="A select keeps ↑ ↓; ← → leave it. A text field keeps ← →, Home and End until the caret reaches its start or end, then the arrow moves on. Neither needs Tab to escape.",
         ms=[dict(kind="canvas")]),
    dict(id="separators", title="Groups and separators", why="A flat row of twenty icons reads as noise; without groups people scan every button to find alignment.",
         rule="Related controls sit in a named role=\"group\" (a radiogroup for one-of choices) with a role=\"separator\" between groups. Separators aren't focusable, and the arrow keys skip them.",
         ms=[{}]),
    dict(id="overflow", title="More when the bar is narrow", why="Clipped controls are unreachable, and a bar that wraps on every resize moves buttons under people's pointers.",
         rule="Mark the low-priority groups --p2. When the bar doesn't fit its container, they move into More, a menu with the same controls in the same state; past that, whole groups wrap.",
         ms=[dict(width="narrow")]),
    dict(id="disabled-item", title="Unavailable, but still findable", why="A disabled button drops out of the arrow-key path, so keyboard and screen-reader users never learn that commenting exists or why they can't.",
         rule="Use aria-disabled=\"true\", not disabled: the control stays focusable, is announced as unavailable, ignores presses, and its tooltip says why (linked with aria-describedby).",
         ms=[dict(kind="canvas", disabled=True, tip="comment")]),
    dict(id="tooltips", title="Icon-only buttons and shortcuts", why="An icon people can't name is a guess, and a shortcut only shown in a help page is never learned.",
         rule="Every icon-only button has an aria-label and a tooltip with the same name, shown at once on focus and after a pause on hover, hoverable and dismissed with Esc. The shortcut is in the tooltip and in aria-keyshortcuts.",
         ms=[dict(tip="bold")]),
    dict(id="not-colour", title="Pressed without colour alone", why="A pressed Bold that is only a shade darker is invisible to many colour-blind people and in sunlight.",
         rule="Toggles carry aria-pressed and change shape as well as colour: a fill with an edge, an inverted tile or a raised chip. Alignment options are radios with aria-checked, so only one is on.",
         ms=[{}]),
    dict(id="vertical", title="Vertical toolbars", why="A canvas's tool rail runs down the side, and ← → there should pan the canvas, not jump between tools.",
         rule="Add aria-orientation=\"vertical\": ↑ ↓ move between controls, groups stack and separators turn horizontal, and tooltips open to the side.",
         ms=[dict(kind="canvas", vertical=True)]),
    dict(id="sticky", title="Sticky over long content", why="In a long document the formatting bar scrolls away, and people scroll back up for every Bold.",
         rule="Make the head sticky at the top of whatever scrolls, with a solid background and a rule under it so text doesn't show through. Scroll the demo.",
         ms=[dict(sticky=True)]),
    dict(id="permission", title="View only", why="Someone with view access sees a full formatting bar, presses Bold, and nothing happens.",
         rule="Keep the bar so the document looks the same, but mark editing controls aria-disabled and say why in the status line, with who can grant access. Viewing controls (Filter, Columns, Export, zoom) still work.",
         ms=[dict(readonly=True, kind="table"), dict(readonly=True)]),
    dict(id="toolbar-or-buttons", title="Toolbar or plain buttons", why="Wrapping two buttons in role=\"toolbar\" hides the second from people who Tab, and adds arrow-key rules no one expects.",
         rule="Use a toolbar for three or more controls that act on one thing. For a form's Save and Cancel, or one or two actions, use plain buttons; for selected rows, a bulk action bar.",
         ms=[dict(kind="table")]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove fills and shadows, so a pressed Bold looks like every other button.",
         rule="Under forced-colors: active every button gets an edge, pressed and checked controls turn Highlight, and separators are borders, so they survive.",
         ms=[{}]),
]

SPEC = dict(
    use=["Three or more related controls that act on one thing: a document, a table, a canvas.",
         "Tools people use all session, where one tab stop keeps the rest of the page quick to reach.",
         "Formatting toggles, a one-of choice and a value picker that belong in one predictable strip."],
    avoid=[("One or two actions", "plain buttons"),
           ("Moving between pages or sections", "a nav of links or tabs"),
           ("Actions on selected rows", "a bulk action bar"),
           ("A form's Save and Cancel", "plain buttons in the form footer")],
    anatomy=[("Toolbar", "__bar", "Required", "role=\"toolbar\" with an aria-label. One tab stop; the arrow keys move inside."),
             ("Group", "__group", "Optional", "role=\"group\" (or radiogroup for a one-of choice) with a name, when its controls belong together."),
             ("Button", "__btn", "Required", "A real <button>. Toggles carry aria-pressed; one-of options are role=\"radio\" with aria-checked."),
             ("Tooltip", "__tip", "Optional", "Names an icon-only button on hover and focus, and says why it is unavailable."),
             ("Shortcut", "__kbd", "Optional", "The key in the tooltip, linked with aria-describedby; aria-keyshortcuts on the button."),
             ("Separator", "__sep", "Optional", "role=\"separator\" between groups. Not focusable."),
             ("Select", "__select", "Optional", "A native select with an aria-label. Keeps ↑ ↓."),
             ("Status", "__status", "Optional", "A role=\"status\" line beside the bar: saving, failed, or why it is view only.")],
    keys=[("Tab", "Moves into the toolbar, to the control used last, then out of it. The other controls are skipped."),
          ("← →", "Previous or next control, following the reading direction, wrapping at the ends. ↑ ↓ in a vertical toolbar."),
          ("Home / End", "First or last control."),
          ("Enter / Space", "Press a button, toggle Bold or Filter, choose an alignment or tool, open a menu."),
          ("↓ on a menu button", "Opens Columns or More; ↑ ↓ move, Enter or Space choose, Esc closes and returns focus."),
          ("In a select or field", "A select keeps ↑ ↓. A field keeps ← → until the caret is at its start or end."),
          ("Esc", "Hides the tooltip; closes an open menu.")],
    sr=[("Entering", "“Text formatting, toolbar,” then the focused control. Wording varies by screen reader."),
        ("Toggle", "“Bold, toggle button, pressed,” then the shortcut, Ctrl+B, from its description."),
        ("One-of choice", "“Align left, radio button, checked, 1 of 3,” inside the “Alignment” group."),
        ("Unavailable", "“Insert link, button, unavailable,” then “Select some text to add a link.”"),
        ("Menu button", "“More, menu button, collapsed.” Its items keep their state: “Align centre, radio, not checked.”"),
        ("Status", "“Saving…”, the error or the view-only reason is read from the status line without moving focus.")],
    responsive=[("Narrow containers", "toolbar.js measures the bar: when it doesn't fit, the --p2 groups move into More. If that's still too wide, whole groups wrap."),
                ("Touch", "Size L gives 44px controls. Tooltips don't show on touch, so prefer labelled buttons on touch-first screens."),
                ("Zoom 200%", "Controls keep their size; the bar collapses into More, then wraps. Nothing is clipped."),
                ("Vertical", "For canvas tool rails. Put selects and fields at the end; ↑ ↓ belong to them."),
                ("High contrast", "Every button gets an edge; pressed and checked turn Highlight under forced colours.")],
    dos=[(dict(kind="canvas", disabled=True, c_dis="", tip="comment"), "Don't dim a tool without saying why.",
          dict(kind="canvas", disabled=True, tip="comment"), "Do say who can use it, in its tooltip."),
         (dict(vertical=True), "Don't stack text controls in a vertical bar.",
          dict(kind="canvas", vertical=True), "Do keep vertical bars to icon tools."),
         (dict(readonly=True, e_ro=""), "Don't leave a view-only bar unexplained.",
          dict(readonly=True), "Do say why, and who can give access."),
         (dict(size="s", kind="table"), "Don't use 27px controls where people tap.",
          dict(size="l", kind="table"), "Do use size L for 44px targets on touch.")],
)
