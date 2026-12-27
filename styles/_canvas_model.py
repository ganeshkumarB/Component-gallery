"""Node canvas, covered end to end: one anatomy (a list of steps placed anywhere on a surface, joined by drawn lines),
six looks, every state and the edge cases of a free diagram. Rendered by render() here and, in the browser, by
src/assets/js/render-canvas.js (a line-for-line port; tools/check.py compares the two).

Anatomy:  <div class="canvas-{look}[ --wide][ --cap][ --ro][ --linking]" [lang] [dir] data-ug="canvas" [data-readonly] [data-moved="…" …]>
            <div __head><strong __name>Lead routing</strong><span __state><svg> Editing</span></div>
            <div __scroll role="region" aria-label="Lead routing" tabindex="0">
              <div __plane style="--_pw: 840; --_ph: 280">
                <svg __edges aria-hidden="true" focusable="false">
                  <g __wire[ --on] data-from="n1" data-to="n2"><path __edge d="M168 110C196 110 …"/><path __tip d="M224 110l-8 -4v8z"/></g> …
                  [<path __band d>]                                   the line that follows the pointer while connecting
                </svg>
                [<div __labels aria-hidden="true"><span __label data-from data-to style="--_x; --_y">Yes</span> …</div>]
                <ol __nodes role="list">
                  <li __node[ --error|--setup][ --from][ --bad][ --over] data-id="n1" style="--_x: 0; --_y: 88">
                    <svg __icon> <span __kind>Trigger</span> <a __title href [aria-current="true"]>Form submitted</a>
                    [<span __sum>Contact form · any page</span>] [<span __status --error><svg __sico> Failed on last run</span>]
                    <span __links>Comes from Form submitted. Goes to Send welcome email (Yes), Add to list (No).</span>
                    [<button __port type="button" aria-label="Connect Plan is Pro to another step" aria-pressed="false">]
                    [<span __tools><span __moves><button __tool data-act="left|up|down|right"> <button __tool --remove data-act="remove"></span>
                                   [<span __cuts><button __cut data-to="n3" aria-label="Remove connection to Send welcome email"><svg><span>…</span></button> …</span>]</span>]
                  </li> …
                </ol>
              </div>
            </div>
            <p __live role="status"></p>
          loading:  __scroll aria-busy="true" with bones, and <p __wait role="status"> beside it
          empty:    <div __none> <button __start>Add a step</button> <p __empty> in place of the plane

It is a free diagram: a step sits where --_x and --_y put it (pixels from the start and the top of the surface) and a
line runs from the port on the end side of one step to the start side of another. The lines are one SVG, hidden from
screen readers, so every step also says its connections in words (__links). The geometry needs no measuring: a step
has one fixed width per look and its port sits a fixed distance below its top edge, so a step can grow taller without
its lines moving. render() works every path out from the positions, and canvas.js draws them again with the same sums
after a move. Right to left, the surface is mirrored: --_x counts from the right and the SVG is flipped with a transform.
Every workflow, team and name in the samples is invented."""
import html as _h
import re as _re

# ------------------------------------------------------------------ geometry (the same numbers in render-canvas.js and canvas.js)
W = 168     # a step's width, unless the look says otherwise ("w")
P = 22      # the port: this far below a step's top edge
TIP = 8     # the arrowhead's length
H0 = 104    # a step's height, only to size the surface: a taller step still scrolls into view


def curve(sx, sy, ex, ey):
    """A cubic that leaves its start and reaches its end level, so the arrowhead always points along the row."""
    d = abs(ex - sx) // 2
    d = max(24, d) if ex >= sx else min(120, max(56, d))     # a line that goes back swings out and around
    return f"M{sx} {sy}C{sx + d} {sy} {ex - d} {ey} {ex} {ey}"


# ------------------------------------------------------------------ looks (the skin over the anatomy)
# root: the look's variables on the root rule (--_canvas the surface, --_card a step's fill, --_edge its border, --_rule
#   the line colour, --_l its weight, --_dash its dashes, --_bw a step's border width, --_r its radius, --_in the room
#   around the diagram). w: the step width, written into --_w. rules: before the state rules. late: after them.
MONO = "font-family: ui-monospace, SFMono-Regular, Menlo, monospace;"
TINT = "color-mix(in srgb, var(--accent, #2f62e8) 14%, var(--bg, #ffffff))"
LOOKS = [
    dict(id="hairline", name="Hairline", family="Outlined", root="",
         rules=[".{c}__icon { color: var(--_acc); }"], late=[],
         note="The reference canvas: white cards with a hairline edge on a soft grey surface, joined by thin grey curves that end in an arrowhead. Quiet enough to sit inside a settings page."),
    dict(id="tiles", name="Soft tiles", family="Soft",
         root="--_canvas: var(--bg, #ffffff); --_card: var(--bg-2, #f4f5f7); --_edge: transparent; --_rule: color-mix(in srgb, var(--muted, #666e7b) 84%, var(--bg, #ffffff)); --_l: 2.5px; --_dash: 1 7; --_r: 16px; ",
         rules=[".{c}__scroll { border: 1px solid var(--line, #e5e7eb); } .{c}__node { column-gap: 10px; } .{c}__icon { grid-row: 1 / span 2; box-sizing: content-box; padding: 8px; border-radius: 10px; background: " + TINT + "; color: var(--accent, #2f62e8); } .{c}__title { grid-column: 2; }",
                ".{c}__label { background: " + TINT + "; } .{c}__tools, .{c}__cut { border-color: var(--line, #e5e7eb); } .{c}__tool { border-color: transparent; background: var(--_canvas); }"],
         late=[],
         note="Borderless grey tiles on the page itself, each with its icon in a tinted square. The lines are rows of round dots and the branch labels are tinted. For a product that already uses filled cards."),
    dict(id="dots", name="Dot grid", family="Accent",
         root="--_canvas: var(--bg, #ffffff); --_rule: var(--accent, #2f62e8); --_sel: var(--fg, #111318); --_l: 2px; --_r: 10px; ",
         rules=[".{c}__scroll { border: 1px solid var(--line, #e5e7eb); } .{c}__plane { background-image: radial-gradient(circle, color-mix(in srgb, var(--muted, #666e7b) 50%, transparent) 1px, transparent 1.5px); background-size: 16px 16px; }",
                ".{c}__node { box-shadow: 0 1px 2px rgb(0 0 0 / .08); } .{c}__icon { color: var(--_acc); } .{c}__port::before { border-color: var(--_acc); }"],
         late=[],
         note="A dotted grid under white cards, with the lines in the accent colour. The grid is the snap: a step moves in 8px steps, two to a dot. The look most people expect from a diagram tool."),
    dict(id="blueprint", name="Blueprint", family="Dark",
         root="--_fg: #eef4ff; --_mut: #b7c6de; --_canvas: #12294a; --_card: #1b3866; --_edge: #6a8dc4; --_rule: #9dbbe8; --_ring: #ffffff; --_sel: #ffd166; --_acc: #8fd0ff; --_warn: #ffcf70; --_err: #ffa59c; --_r: 4px; ",
         rules=[".{c}__scroll { border-radius: 8px; } .{c}__plane { background-image: linear-gradient(#ffffff14 1px, transparent 1px), linear-gradient(90deg, #ffffff14 1px, transparent 1px); background-size: 24px 24px; }",
                ".{c}__icon { color: var(--_acc); } .{c}__kind { " + MONO + " font-size: 11px; letter-spacing: .06em; text-transform: uppercase; } .{c}__label { border-radius: 4px; } .{c}__tool, .{c}__cut { border-radius: 4px; }"],
         late=[],
         note="A drawing on its own deep blue surface with ruled squares and fixed light inks, so it reads the same on a light or a dark page. Amber marks the selected step and its lines. For a tool that is dark by design."),
    dict(id="compact", name="Compact ink", family="Dense", w=152,
         root="--_canvas: var(--bg, #ffffff); --_edge: var(--fg, #111318); --_rule: var(--fg, #111318); --_l: 1px; --_r: 6px; --_in: 12px; font-size: 13px; line-height: 18px; ",
         rules=[".{c}__scroll { border: 1px solid var(--line, #e5e7eb); border-radius: 8px; } .{c}__node { padding-inline: 10px; } .{c}__sum { font-size: 12px; line-height: 16px; } .{c}__label { border-radius: 4px; } .{c}__tool, .{c}__cut { border-radius: 4px; }"],
         late=[],
         note="Ink on the page and nothing else: one-pixel black edges and lines, small type and narrower steps. The densest look, for large maps and for screens where the canvas shares the room with a side panel."),
    dict(id="brutalist", name="Brutalist", family="Playful",
         root="--_canvas: color-mix(in srgb, var(--bg, #ffffff) 90%, #ffcd05); --_mut: var(--fg, #111318); --_edge: var(--fg, #111318); --_rule: var(--fg, #111318); --_l: 2px; --_bw: 2px; --_r: 0px; " + MONO + " font-size: 13px; ",
         rules=[".{c}__scroll { border: 2px solid var(--fg, #111318); border-radius: 0; box-shadow: 4px 4px 0 var(--fg, #111318); }",
                ".{c}__node { box-shadow: 3px 3px 0 var(--fg, #111318); } .{c}__port::before { border-radius: 0; }",
                ".{c}__kind { justify-self: start; padding: 0 6px; background: var(--fg, #111318); color: var(--bg, #ffffff); text-transform: uppercase; } .{c}__label { border-width: 2px; border-radius: 0; } .{c}__tool, .{c}__cut, .{c}__tools { border-radius: 0; }"],
         late=[],
         note="Hard black frames, a hard shadow and monospace on a warm fill that follows the page's theme. The kind is a solid ink tab and the ports are squares. For a tool with a loud voice."),
]
FAMILIES = ["Outlined", "Soft", "Accent", "Dark", "Dense", "Playful"]

AT = "inset-inline-start: calc(var(--_x) * 1px + var(--_in)); inset-block-start: calc(var(--_y) * 1px + var(--_in));"
HIDE = "position: absolute; width: 1px; height: 1px; margin: -1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap;"
# every look and every pattern starts from these rules; {c} = the block, {root} = the look's own root declarations, {w} = its step width
BASE_CSS = [
    ".{c} { --_k: var(--density, 1); --_fg: var(--fg, #111318); --_mut: var(--muted, #666e7b); --_canvas: var(--bg-2, #f4f5f7); --_card: var(--bg, #ffffff); --_edge: var(--line, #e5e7eb); --_rule: color-mix(in srgb, var(--muted, #666e7b) 78%, var(--bg-2, #f4f5f7)); "
    "--_ring: var(--accent, #2f62e8); --_acc: var(--accent, #2f62e8); --_warn: var(--warning, #b54708); --_err: var(--danger, #b42318); --_l: 1.5px; --_bw: 1px; --_w: {w}px; --_p: 22px; --_r: 12px; --_in: 16px; "
    "container-type: inline-size; box-sizing: border-box; width: 880px; max-width: 100%; color: var(--fg, #111318); font-size: 14px; line-height: 20px; text-align: start; {root}}",
    ".{c}__head { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 4px 12px; margin-block-end: 10px; padding-inline: 4px; } .{c}__name { font-size: 15px; font-weight: 600; overflow-wrap: anywhere; } "
    ".{c}__state { display: inline-flex; align-items: center; gap: 6px; color: var(--muted, #666e7b); font-size: 13px; }",
    # the surface: the only thing that scrolls, both ways
    ".{c}__scroll { position: relative; box-sizing: border-box; overflow: auto; overscroll-behavior: contain; border: 1px solid transparent; border-radius: 16px; background: var(--_canvas); color: var(--_fg); }",
    ".{c}__scroll:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }",
    ".{c}--cap .{c}__scroll { max-block-size: 320px; } .{c}--wide { width: 100%; max-width: 1200px; }",
    # the plane: as large as the diagram (--_pw by --_ph) plus the room around it, and never smaller than the frame
    ".{c}__plane { position: relative; box-sizing: border-box; width: calc(var(--_pw) * 1px + 2 * var(--_in)); min-width: 100%; height: calc(var(--_ph) * 1px + 2 * var(--_in)); }",
    # the lines: one SVG over the plane, in the same pixels as --_x and --_y; mirrored where the text runs right to left
    ".{c}__edges { position: absolute; inset: var(--_in); width: calc(100% - 2 * var(--_in)); height: calc(100% - 2 * var(--_in)); overflow: visible; pointer-events: none; } .{c}:dir(rtl) .{c}__edges { transform: scaleX(-1); }",
    ".{c}__edge, .{c}__band { fill: none; stroke: var(--_rule); stroke-width: var(--_l); stroke-linecap: round; stroke-dasharray: var(--_dash, none); } .{c}__tip { fill: var(--_rule); }",
    ".{c}__band { stroke: var(--_ring); stroke-width: 2px; stroke-dasharray: 6 5; }",
    ".{c}__label { position: absolute; z-index: 2; " + AT + " translate: -50% -50%; box-sizing: border-box; max-width: 120px; padding: 0 8px; border: 1px solid var(--_edge); border-radius: 10px; background: var(--_card); color: var(--_fg); font-size: 12px; font-weight: 600; line-height: 18px; "
    "text-align: center; overflow-wrap: anywhere; pointer-events: none; print-color-adjust: exact; } .{c}:dir(rtl) .{c}__label { translate: 50% -50%; }",
    ".{c}__nodes { margin: 0; padding: 0; list-style: none; }",
    # a step: placed by --_x and --_y, one fixed width, as tall as its words. The port line is --_p below its top edge
    ".{c}__node { position: absolute; z-index: 1; " + AT + " display: grid; grid-template-columns: auto minmax(0, 1fr); align-items: center; gap: 2px 6px; box-sizing: border-box; width: var(--_w); "
    "padding: calc(12px - var(--_bw)) 12px calc(10px * var(--_k)); border: var(--_bw) solid var(--_sb, var(--_edge)); border-radius: var(--_r); background: var(--_card); print-color-adjust: exact; }",
    ".{c}:not(.{c}--ro) .{c}__node { touch-action: none; -webkit-user-select: none; user-select: none; } .{c}:not(.{c}--ro) .{c}__title { cursor: grab; }",
    ".{c}__icon, .{c}__sico, .{c}__tico { flex: none; } .{c}__icon { color: var(--_mut); } .{c}__kind { color: var(--_mut); font-size: 12px; font-weight: 500; line-height: 20px; }",
    # the title is the step's one link; its ::after covers the card, so the whole card is the target and the handle
    '.{c}__title { grid-column: 1 / -1; margin-block: -3px; padding-block: 3px; color: var(--_fg); font-weight: 600; text-decoration: none; overflow-wrap: anywhere; } .{c}__title::after { content: ""; position: absolute; inset: calc(-1 * var(--_bw)); border-radius: var(--_r); transition: background-color .15s; }',
    ".{c}__sum { grid-column: 1 / -1; color: var(--_mut); font-size: 13px; line-height: 18px; overflow-wrap: anywhere; }",
    ".{c}__status { grid-column: 1 / -1; display: flex; align-items: center; gap: 6px; margin-block-start: 4px; color: var(--_mut); font-size: 13px; font-weight: 500; line-height: 18px; overflow-wrap: anywhere; }",
    ".{c}__links, .{c}__live { " + HIDE + " }",
    # the port: a 24px button centred on the step's end edge, where its lines leave
    '.{c}__port { position: absolute; z-index: 2; inset-inline-end: calc(-12px - var(--_bw)); inset-block-start: calc(var(--_p) - 12px - var(--_bw)); width: 24px; height: 24px; margin: 0; padding: 0; border: 0; border-radius: 50%; background: none; cursor: crosshair; touch-action: none; }',
    '.{c}__port::before { content: ""; position: absolute; inset: 6px; box-sizing: border-box; border: 2px solid var(--_fg); border-radius: 50%; background: var(--_card); transition: background-color .15s; }',
    # Move, Remove and the step's connections: a small panel under the selected step, over whatever is below it
    ".{c}__tools { position: absolute; z-index: 3; inset-block-start: calc(100% + 6px); inset-inline-start: calc(-1 * var(--_bw)); display: grid; gap: 6px; box-sizing: border-box; min-width: calc(100% + 2 * var(--_bw)); width: max-content; max-width: 280px; padding: 6px; "
    "border: 1px solid var(--_edge); border-radius: var(--_r); background: var(--_card); box-shadow: 0 6px 16px rgb(0 0 0 / .16); }",
    ".{c}__moves { display: flex; gap: 4px; direction: ltr; } .{c}__cuts { display: flex; flex-wrap: wrap; gap: 4px; }",
    ".{c}__tool, .{c}__cut { box-sizing: border-box; margin: 0; border: 1px solid var(--_edge); background: none; color: var(--_fg); font: inherit; cursor: pointer; transition: background-color .15s; }",
    ".{c}__tool { display: grid; place-items: center; width: 28px; height: 28px; padding: 0; border-radius: 8px; } .{c}__tool--remove { margin-inline-start: auto; }",
    ".{c}__cut { display: inline-flex; align-items: center; gap: 4px; max-width: 100%; min-height: 24px; padding: 1px 8px 1px 6px; border-radius: 12px; font-size: 12px; line-height: 16px; text-align: start; overflow-wrap: anywhere; }",
    ".{c}__none { display: grid; justify-items: center; gap: 10px; padding: 28px 16px; text-align: center; } .{c}__empty { max-width: 36ch; margin: 0; color: var(--_mut); font-size: 13px; line-height: 18px; overflow-wrap: anywhere; }",
    ".{c}__start { display: inline-flex; align-items: center; gap: 8px; box-sizing: border-box; max-width: 100%; min-height: 44px; margin: 0; padding: 8px 16px; border: 1.5px dashed var(--_rule); border-radius: var(--_r); background: var(--_card); color: var(--_fg); "
    "font: inherit; font-weight: 600; text-align: start; cursor: pointer; transition: border-color .15s; }",
    ".{c}__bone { grid-column: 1 / -1; display: block; width: var(--_b, 72px); max-width: 100%; height: 10px; margin-block: 4px; border-radius: 5px; background: currentColor; opacity: .22; }",
    ".{c}__wait { margin: 8px 0 0; padding-inline: 4px; color: var(--muted, #666e7b); font-size: 13px; line-height: 18px; }",
]
# states: after the look's own rules, so a skin never hides one
STATE_CSS = [
    ".{c}__title:hover::after { background: color-mix(in srgb, var(--_fg) 5%, transparent); }",
    ".{c}__title:active::after { background: color-mix(in srgb, var(--_fg) 10%, transparent); }",
    ".{c}__title:focus-visible { outline: none; }",
    ".{c}__title:focus-visible::after { outline: 2px solid var(--_ring); outline-offset: 3px; }",
    '.{c}__title[aria-current="true"]::after { box-shadow: 0 0 0 2px var(--_sel, var(--_ring)); } .{c}__node:has([aria-current="true"]) { z-index: 3; }',
    ".{c}__wire--on .{c}__edge { stroke: var(--_sel, var(--_ring)); stroke-width: calc(var(--_l) + 1px); } .{c}__wire--on .{c}__tip { fill: var(--_sel, var(--_ring)); }",
    ".{c}__status--setup { color: var(--_warn); } .{c}__status--error { color: var(--_err); } .{c}__node--setup { border-style: dashed; border-color: var(--_warn); } .{c}__node--error { border-color: var(--_err); }",
    ".{c}__node--drag { z-index: 4; box-shadow: 0 10px 24px rgb(0 0 0 / .22); } .{c}__node--drag .{c}__title { cursor: grabbing; }",
    # connecting: every step that can take the line is ringed with dashes, the one under the pointer with a solid ring, and one that can't with red dots
    ".{c}--linking .{c}__tools { display: none; } .{c}--linking .{c}__title { cursor: copy; } .{c}--linking .{c}__node:not(.{c}__node--from):not(.{c}__node--bad) { outline: 2px dashed var(--_ring); outline-offset: 2px; }",
    ".{c}--linking .{c}__node--over:not(.{c}__node--bad) { outline-style: solid; outline-width: 3px; } .{c}--linking .{c}__node--bad .{c}__title { cursor: not-allowed; } .{c}--linking .{c}__node--bad.{c}__node--over { outline: 2px dotted var(--_err); outline-offset: 2px; }",
    '.{c}__port:hover::before { background: var(--_fg); } .{c}__port[aria-pressed="true"]::before { inset: 4px; border-color: var(--_ring); background: var(--_ring); }',
    ".{c}__tool:hover, .{c}__cut:hover { background: color-mix(in srgb, var(--_fg) 9%, transparent); }",
    ".{c}__start:hover { border-color: var(--_fg); }",
    ".{c}__tool:active, .{c}__cut:active, .{c}__start:active { translate: 0 1px; }",
    ".{c}__port:focus-visible, .{c}__tool:focus-visible, .{c}__cut:focus-visible, .{c}__start:focus-visible { outline: 2px solid var(--_ring); outline-offset: 2px; }",
]
# no room for the diagram: the surface keeps its size and scrolls both ways inside a frame of its own
NARROW_CSS = [
    "@container (width < 400px) { .{c}__scroll { max-block-size: 360px; } .{c}__head { padding-inline: 0; } }",
]
TAIL_CSS = [
    '@media (pointer: coarse) { .{c}__tool { width: 44px; height: 44px; } .{c}__cut { min-height: 44px; padding-inline: 10px 12px; } .{c}__port::after { content: ""; position: absolute; inset: -10px; } }',
    "@media (prefers-reduced-motion: reduce) { .{c}__title::after, .{c}__port::before, .{c}__tool, .{c}__cut, .{c}__start { transition: none; } .{c}__tool:active, .{c}__cut:active, .{c}__start:active { translate: none; } }",
    '@media (forced-colors: active) { .{c}__edge { stroke: CanvasText; } .{c}__tip { fill: CanvasText; } .{c}__band, .{c}__wire--on .{c}__edge { stroke: Highlight; } .{c}__wire--on .{c}__tip { fill: Highlight; } '
    '.{c}__port::before { border-color: ButtonText; background: ButtonFace; } .{c}__port[aria-pressed="true"]::before { border-color: Highlight; background: Highlight; } '
    '.{c}__title[aria-current="true"]::after { outline: 2px solid Highlight; outline-offset: 1px; } .{c}__title:focus-visible::after { outline: 2px solid Highlight; outline-offset: 5px; } '
    ".{c}__scroll:focus-visible, .{c}__port:focus-visible, .{c}__tool:focus-visible, .{c}__cut:focus-visible, .{c}__start:focus-visible { outline-color: Highlight; } .{c}__bone { background: GrayText; opacity: 1; } }",
    "@media print { .{c}__scroll { max-block-size: none; overflow: visible; } .{c}__port, .{c}__tools { display: none; } .{c}__node { break-inside: avoid; } }",
]


def look_css(L):
    c = f"canvas-{L['id']}"
    lines = BASE_CSS + L["rules"] + STATE_CSS + L.get("late", []) + NARROW_CSS + TAIL_CSS
    return "\n".join(x.replace("{root}", L["root"]).replace("{w}", str(L.get("w", W))).replace("{c}", c) for x in lines)


# ------------------------------------------------------------------ the content model and its renderer
# A step is its id, its kind, its title, one line about its setup and where it sits: x from the start edge and y from
# the top, in pixels, on an 8px grid. A connection is the step it leaves, the step it reaches and, at a split, a label.
def N(id, kind, t, sum, x, y):
    return dict(id=id, kind=kind, t=t, sum=sum, x=x, y=y)


def E(a, b, label=""):
    return [a, b, label]


ICONS = dict(
    trigger='<path d="M13 2 4 14h7l-1 8 9-12h-7z"/>',
    condition='<path d="M12 3v6M12 9l-6 6v6M12 9l6 6v6"/>',
    action='<circle cx="12" cy="12" r="9"/><path d="m10 8 6 4-6 4z"/>',
    delay='<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    end='<circle cx="12" cy="12" r="9"/><path d="M9 9h6v6H9z"/>',
    setup='<path d="M12 4 3 20h18z"/><path d="M12 10v4M12 17h.01"/>',
    error='<circle cx="12" cy="12" r="9"/><path d="m9 9 6 6M15 9l-6 6"/>',
    edit='<path d="M4 20h4L19 9l-4-4L4 16z"/><path d="m13 7 4 4"/>',
    ro='<rect x="5" y="11" width="14" height="9" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>',
    add='<path d="M12 5v14M5 12h14"/>',
    left='<path d="m15 6-6 6 6 6"/>',
    up='<path d="m6 15 6-6 6 6"/>',
    down='<path d="m6 9 6 6 6-6"/>',
    right='<path d="m9 6 6 6-6 6"/>',
    remove='<path d="M4 7h16M10 11v6M14 11v6"/><path d="M6 7l1 13h10l1-13M9 7V4h6v3"/>',
    cut='<path d="m6 6 12 12M18 6 6 18"/>',
)
MOVES = ["left", "up", "down", "right"]
LEAD = [N("n1", "trigger", "Form submitted", "Contact form · any page", 0, 88),
        N("n2", "condition", "Plan is Pro", "Checks the plan field", 224, 88),
        N("n3", "action", "Send welcome email", "Template: Pro welcome", 448, 0),
        N("n4", "action", "Add to list", "Newsletter · weekly", 448, 176),
        N("n5", "action", "Notify sales", "Channel: New leads", 672, 88)]
LEAD_EDGES = [E("n1", "n2"), E("n2", "n3", "Yes"), E("n2", "n4", "No"), E("n3", "n5"), E("n4", "n5")]
# every word the script says or puts on a button. Only the ones that differ from these are written on the root as data-*
SAY = [["left", "Move {name} left"], ["up", "Move {name} up"], ["down", "Move {name} down"], ["right", "Move {name} right"], ["remove", "Remove {name}"],
       ["port", "Connect {name} to another step"], ["cut", "Remove connection to {to}"],
       ["comes", "Comes from {list}."], ["goes", "Goes to {list}."], ["alone", "Not connected."], ["sep", ", "],
       ["moved", "{name} moved to {x}, {y}"], ["stuck", "{name} cannot move further"],
       ["linking", "Connecting from {name}. Choose a step, or press Escape to cancel."], ["linked", "{name} connected to {to}"], ["unlinked", "Connection from {name} to {to} removed"],
       ["self", "A step cannot connect to itself"], ["dup", "{name} is already connected to {to}"], ["cancelled", "Connecting cancelled"], ["removed", "{name} removed"]]
BASE = dict(
    name="Lead routing", nodes=LEAD, edges=LEAD_EDGES, sel="", link="", over="", band=None, marks={}, base="/maps/lead-routing/",
    kinds=dict(trigger="Trigger", condition="Condition", action="Action", delay="Delay", end="End"),
    status=dict(setup="Needs setup", error="Failed on last run"),
    states=dict(edit="Editing", ro="Read only"),
    say=SAY, start="Add a step", empty="Nothing on this canvas yet. Add the step that starts it.", loading_text="Loading the canvas…",
    head_on=True, sums_on=True, labels_on=True, readonly=False, state="", wide=False, cap=False, nojs=False,
)
BONES = [[0, 88, [52, 118, 96]], [224, 24, [64, 104, 132]], [224, 152, [48, 126, 88]], [448, 88, [56, 112, 100]]]


def esc(s):
    return _h.escape(str(s))


def svg(c, part, key):
    return (f'<svg class="{c}__{part}" aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
            f'stroke-linecap="round" stroke-linejoin="round">{ICONS[key]}</svg>')


def links(m, n, by, say):
    """A step's connections in words, for the people the drawn lines say nothing to."""
    ins = [by[a]["t"] for a, b, lab in m["edges"] if b == n["id"] and a in by]
    outs = [by[b]["t"] + (f" ({lab})" if lab else "") for a, b, lab in m["edges"] if a == n["id"] and b in by]
    parts = []
    if ins:
        parts.append(say["comes"].replace("{list}", say["sep"].join(ins)))
    if outs:
        parts.append(say["goes"].replace("{list}", say["sep"].join(outs)))
    return " ".join(parts) or say["alone"]


def tools(c, m, n, by, say):
    """Move, Remove and one button for each connection that leaves the selected step."""
    t = n["t"]
    out = "".join(f'<button class="{c}__tool" type="button" data-act="{act}" aria-label="{esc(say[act].replace("{name}", t))}">{svg(c, "tico", act)}</button>' for act in MOVES)
    out += f'<button class="{c}__tool {c}__tool--remove" type="button" data-act="remove" aria-label="{esc(say["remove"].replace("{name}", t))}">{svg(c, "tico", "remove")}</button>'
    cuts = "".join(f'<button class="{c}__cut" type="button" data-to="{esc(b)}" aria-label="{esc(say["cut"].replace("{to}", by[b]["t"]))}">{svg(c, "tico", "cut")}<span>{esc(by[b]["t"])}</span></button>'
                   for a, b, lab in m["edges"] if a == n["id"] and b in by)
    return f'<span class="{c}__tools"><span class="{c}__moves">{out}</span>' + (f'<span class="{c}__cuts">{cuts}</span>' if cuts else "") + "</span>"


def render(look, m, uid="canvas"):
    """HTML for one look in one state. m is BASE updated with the content, the panel choices, the state and the parts.
    Nothing in the markup has an id (the arrowheads are paths of their own, not markers), so uid is not used."""
    m = {**BASE, **m}
    c = f"canvas-{look['id']}"
    w = look.get("w", W)
    ro = m["readonly"] or m["nojs"]
    say, say0 = dict(m["say"]), dict(SAY)
    by = {n["id"]: n for n in m["nodes"]}
    link = m["link"] if m["link"] in by and not ro else ""
    a = [f'class="{c}' + (f" {c}--wide" if m["wide"] else "") + (f" {c}--cap" if m["cap"] else "") + (f" {c}--ro" if ro else "") + (f" {c}--linking" if link and m["state"] != "loading" else "") + '"']
    if m.get("lang"):
        a.append(f'lang="{m["lang"]}"')
    if m.get("dir"):
        a.append(f'dir="{m["dir"]}"')
    st = "ro" if ro else "edit"
    head = [f'  <div class="{c}__head"><strong class="{c}__name">{esc(m["name"])}</strong><span class="{c}__state">{svg(c, "sico", st)}{esc(m["states"][st])}</span></div>'] if m["head_on"] else []
    if m["state"] == "loading":
        pw, ph = max(b[0] for b in BONES) + w, max(b[1] for b in BONES) + H0
        out = [f'<div {" ".join(a)}>'] + head + [f'  <div class="{c}__scroll" aria-busy="true"><div class="{c}__plane" style="--_pw: {pw}; --_ph: {ph}"><ol class="{c}__nodes" role="list" aria-hidden="true">']
        for x, y, ws in BONES:
            out.append(f'    <li class="{c}__node" style="--_x: {x}; --_y: {y}">' + "".join(f'<span class="{c}__bone" style="--_b: {b}px"></span>' for b in ws) + "</li>")
        # beside the busy box, never inside it: a busy region silences the live regions it holds
        return "\n".join(out + ["  </ol></div></div>", f'  <p class="{c}__wait" role="status">{esc(m["loading_text"])}</p>', "</div>"])
    if not m["nojs"]:
        a.append('data-ug="canvas"')
        if ro:
            a.append("data-readonly")
        a += [f'data-{k}="{esc(v)}"' for k, v in m["say"] if v != say0[k]]
    if m["state"] == "empty" or not m["nodes"]:
        return "\n".join([f'<div {" ".join(a)}>'] + head + [
            f'  <div class="{c}__scroll"><div class="{c}__none">', f'    <button class="{c}__start" type="button">{svg(c, "plus", "add")}<span>{esc(m["start"])}</span></button>',
            f'    <p class="{c}__empty">{esc(m["empty"])}</p>', "  </div></div>", "</div>"])
    pw, ph = max(n["x"] for n in m["nodes"]) + w, max(n["y"] for n in m["nodes"]) + H0
    out = [f'<div {" ".join(a)}>'] + head + [f'  <div class="{c}__scroll" role="region" aria-label="{esc(m["name"])}" tabindex="0">', f'    <div class="{c}__plane" style="--_pw: {pw}; --_ph: {ph}">',
                                           f'      <svg class="{c}__edges" aria-hidden="true" focusable="false">']
    labels, bad = [], set()
    for f, t, lab in m["edges"]:
        if f not in by or t not in by:
            continue
        sx, sy, ex, ey = by[f]["x"] + w, by[f]["y"] + P, by[t]["x"], by[t]["y"] + P
        on = f" {c}__wire--on" if m["sel"] in (f, t) else ""
        out.append(f'        <g class="{c}__wire{on}" data-from="{esc(f)}" data-to="{esc(t)}"><path class="{c}__edge" d="{curve(sx, sy, ex - TIP, ey)}"/><path class="{c}__tip" d="M{ex} {ey}l-{TIP} -4v8z"/></g>')
        if lab and m["labels_on"]:
            labels.append(f'<span class="{c}__label" data-from="{esc(f)}" data-to="{esc(t)}" style="--_x: {(sx + ex - TIP) // 2}; --_y: {(sy + ey) // 2}">{esc(lab)}</span>')
        if f == link:
            bad.add(t)
    if link and m["band"]:
        out.append(f'        <path class="{c}__band" d="{curve(by[link]["x"] + w, by[link]["y"] + P, m["band"][0], m["band"][1])}"/>')
    out.append("      </svg>")
    if labels:
        out.append(f'      <div class="{c}__labels" aria-hidden="true">' + "".join(labels) + "</div>")
    out.append(f'      <ol class="{c}__nodes" role="list">')
    for n in m["nodes"]:
        i, t, mark = n["id"], n["t"], m["marks"].get(n["id"], "")
        cls = f"{c}__node" + (f" {c}__node--{mark}" if mark else "")
        if link:
            cls += (f" {c}__node--from" if i == link else "") + (f" {c}__node--bad" if i in bad else "") + (f" {c}__node--over" if i == m["over"] else "")
        h = f'        <li class="{cls}" data-id="{esc(i)}" style="--_x: {n["x"]}; --_y: {n["y"]}">\n'
        h += f'          {svg(c, "icon", n["kind"])}<span class="{c}__kind">{esc(m["kinds"][n["kind"]])}</span>'
        h += f'<a class="{c}__title" href="{esc(m["base"] + i)}"' + (' aria-current="true"' if m["sel"] == i else "") + f">{esc(t)}</a>"
        if m["sums_on"] and n["sum"]:
            h += f'<span class="{c}__sum">{esc(n["sum"])}</span>'
        if mark:
            h += f'<span class="{c}__status {c}__status--{mark}">{svg(c, "sico", mark)}{esc(m["status"][mark])}</span>'
        h += f'<span class="{c}__links">{esc(links(m, n, by, say))}</span>\n'
        if not ro:
            h += f'          <button class="{c}__port" type="button" aria-label="{esc(say["port"].replace("{name}", t))}" aria-pressed="{"true" if i == link else "false"}"></button>\n'
            if m["sel"] == i:
                h += f"          {tools(c, m, n, by, say)}\n"
        out.append(h + "        </li>")
    out += ["      </ol>", "    </div>", "  </div>"]
    if not m["nojs"]:
        out.append(f'  <p class="{c}__live" role="status"></p>')
    return "\n".join(out + ["</div>"])


def named(html):
    """Loading says so; an empty canvas has a start button with words; otherwise the surface is a named region that
    takes focus, the drawing is hidden from screen readers, every step has its kind in words, a title that is a link and
    its connections in words, every button has a name, at most one step is the current one, and nothing has an id."""
    if "aria-busy" in html:
        return bool(_re.search(r'</ol></div></div>\n  <p class="[^"]*__wait" role="status">[^<\s]', html))
    if "__none" in html:
        return bool(_re.search(r'<button class="[^"]*__start" type="button"><svg [^>]*>.*?</svg><span>[^<\s]', html))
    if not _re.search(r'__scroll" role="region" aria-label="[^"\s][^"]*" tabindex="0"', html) or not _re.search(r'<svg class="[^"]*__edges" aria-hidden="true"', html):
        return False
    n = len(_re.findall(r'<li class="[^"]*__node[ "]', html))
    if n != len(_re.findall(r'</svg><span class="[^"]*__kind">[^<\s][^<]*</span><a class="[^"]*__title" href="[^"]+"[^>]*>[^<\s]', html)):
        return False
    if n != len(_re.findall(r'<span class="[^"]*__links">[^<\s]', html)):
        return False
    if len(_re.findall(r"<button\b", html)) != len(_re.findall(r'<button class="[^"]*" type="button"(?: data-(?:act|to)="[^"]+")? aria-label="[^"\s][^"]*"', html)):
        return False
    if len(_re.findall(r'__status ', html)) != len(_re.findall(r'__status [^"]*"><svg [^>]*>.*?</svg>[^<\s]', html)):
        return False
    return html.count("aria-current") <= 1 and " id=" not in html


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = ("container-type", "@container (width < 400px)", "overflow: auto", "--cap", "--wide", "--ro", "--_pw", "--_x", "--_y", ":dir(rtl)", "touch-action: none", "__title:hover", "__title:active",
                "__title:focus-visible", "__scroll:focus-visible", 'aria-current="true"', 'aria-pressed="true"', "__wire--on", "__band", "__tip", "__label", "__links", "__node--error", "__node--setup",
                "__status--error", "__node--drag", "--linking", "__node--bad", "__node--over", "__port:focus-visible", "__tool:focus-visible", "__cut:focus-visible", "__start:focus-visible",
                "__bone", "__empty", "pointer: coarse", "prefers-reduced-motion", "forced-colors", "@media print")

# ------------------------------------------------------------------ the Inspector
MANY = [N("m1", "trigger", "Order placed", "Any channel", 0, 0), N("m2", "action", "Check stock", "Warehouse: North", 224, 0), N("m3", "condition", "In stock", "All lines", 448, 0),
        N("m4", "action", "Reserve items", "For 48 hours", 672, 0), N("m5", "action", "Take payment", "Card on file", 896, 0), N("m6", "action", "Print label", "Carrier: Standard", 1120, 0),
        N("m7", "action", "Order from supplier", "Lead time: 5 days", 448, 144), N("m8", "delay", "Wait for delivery", "Up to 7 days", 672, 144), N("m9", "action", "Tell the customer", "Email: Delay notice", 896, 144),
        N("m10", "action", "Pack the order", "Station 4", 1120, 144), N("m11", "action", "Hand to carrier", "Daily at 16:00", 1120, 288), N("m12", "end", "Order complete", "Send the receipt", 1344, 288)]
MANY_EDGES = [E("m1", "m2"), E("m2", "m3"), E("m3", "m4", "Yes"), E("m3", "m7", "No"), E("m4", "m5"), E("m5", "m6"), E("m6", "m10"), E("m7", "m8"), E("m8", "m9"), E("m9", "m5"), E("m10", "m11"), E("m11", "m12")]
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="selected", name="Selected", m=dict(sel="n2")),
    dict(id="connecting", name="Connecting", m=dict(link="n1", band=[436, 30], over="n3")),
    dict(id="invalid-target", name="Invalid target", m=dict(link="n2", band=[520, 212], over="n4")),
    dict(id="error", name="Failed", m=dict(marks={"n5": "error"})),
    dict(id="readonly", name="Read only", m=dict(readonly=True)),
    dict(id="empty", name="Empty", m=dict(state="empty")),
    dict(id="loading", name="Loading", m=dict(state="loading")),
    dict(id="many", name="Many steps", m=dict(name="Order handling", nodes=MANY, edges=MANY_EDGES, base="/maps/orders/", cap=True)),
    dict(id="no-script", name="No script", m=dict(nojs=True)),
]
PARITY_STATES = ("default", "selected", "connecting", "readonly", "empty", "loading")
# Hover and Focus are drawn on one step: the first
FORCE_FIRST = ("__node", "__title")

LONG = dict(
    name="Route every new enquiry from the contact form to the right team",
    nodes=[N("n1", "trigger", "A visitor submits the contact form on any page of the site", "Contact form, pricing form and the form in the footer", 0, 112),
           N("n2", "condition", "The plan they chose is Pro or higher", "Checks the plan field, then the company size", 288, 112),
           N("n3", "action", "Send the long welcome email with the setup guide", "Template: Pro welcome, sent from the account lead", 576, 0),
           N("n4", "action", "Add the address to the weekly newsletter list", "Newsletter · weekly · unsubscribe link included", 576, 240),
           N("n5", "action", "Tell the sales channel about the new lead", "Channel: New leads, with the form answers", 864, 112)],
    edges=[E("n1", "n2"), E("n2", "n3", "Yes, Pro or higher"), E("n2", "n4", "No, anything else"), E("n3", "n5"), E("n4", "n5")],
    empty="Nothing has been placed on this canvas yet. Every map starts somewhere, so add the step that sets it off first.")
DE = dict(
    lang="de", name="Lead-Verteilung", base="/karten/lead-verteilung/",
    nodes=[N("n1", "trigger", "Formular abgeschickt", "Kontaktformular · jede Seite", 0, 88), N("n2", "condition", "Tarif ist Pro", "Prüft das Feld „Tarif“", 224, 88),
           N("n3", "action", "Begrüßungsmail senden", "Vorlage: Willkommen Pro", 448, 0), N("n4", "action", "Zur Liste hinzufügen", "Newsletter · wöchentlich", 448, 176),
           N("n5", "action", "Vertrieb benachrichtigen", "Kanal: Neue Leads", 672, 88)],
    edges=[E("n1", "n2"), E("n2", "n3", "Ja"), E("n2", "n4", "Nein"), E("n3", "n5"), E("n4", "n5")],
    kinds=dict(trigger="Auslöser", condition="Bedingung", action="Aktion", delay="Wartezeit", end="Ende"),
    status=dict(setup="Einrichtung fehlt", error="Letzter Lauf fehlgeschlagen"), states=dict(edit="Bearbeiten", ro="Nur lesen"),
    say=[["left", "„{name}“ nach links verschieben"], ["up", "„{name}“ nach oben verschieben"], ["down", "„{name}“ nach unten verschieben"], ["right", "„{name}“ nach rechts verschieben"], ["remove", "„{name}“ entfernen"],
         ["port", "„{name}“ mit einem anderen Schritt verbinden"], ["cut", "Verbindung zu „{to}“ entfernen"],
         ["comes", "Kommt von {list}."], ["goes", "Führt zu {list}."], ["alone", "Nicht verbunden."], ["sep", ", "],
         ["moved", "„{name}“ verschoben nach {x}, {y}"], ["stuck", "„{name}“ kann nicht weiter verschoben werden"],
         ["linking", "Verbindung von „{name}“. Wählen Sie einen Schritt oder drücken Sie Escape zum Abbrechen."], ["linked", "„{name}“ mit „{to}“ verbunden"], ["unlinked", "Verbindung von „{name}“ zu „{to}“ entfernt"],
         ["self", "Ein Schritt kann nicht mit sich selbst verbunden werden"], ["dup", "„{name}“ ist bereits mit „{to}“ verbunden"], ["cancelled", "Verbinden abgebrochen"], ["removed", "„{name}“ entfernt"]],
    start="Schritt hinzufügen", empty="Auf dieser Fläche liegt noch nichts. Fügen Sie den Schritt hinzu, mit dem alles beginnt.", loading_text="Fläche wird geladen…")
AR = dict(
    lang="ar", dir="rtl", name="توزيع العملاء المحتملين", base="/maps/lead-routing/",
    nodes=[N("n1", "trigger", "تم إرسال النموذج", "نموذج الاتصال · أي صفحة", 0, 88), N("n2", "condition", "الخطة احترافية", "يتحقق من حقل الخطة", 224, 88),
           N("n3", "action", "إرسال بريد الترحيب", "القالب: ترحيب احترافي", 448, 0), N("n4", "action", "إضافة إلى القائمة", "النشرة · أسبوعية", 448, 176),
           N("n5", "action", "إبلاغ المبيعات", "القناة: عملاء جدد", 672, 88)],
    edges=[E("n1", "n2"), E("n2", "n3", "نعم"), E("n2", "n4", "لا"), E("n3", "n5"), E("n4", "n5")],
    kinds=dict(trigger="مشغّل", condition="شرط", action="إجراء", delay="انتظار", end="نهاية"),
    status=dict(setup="يحتاج إلى إعداد", error="فشل في آخر تشغيل"), states=dict(edit="تحرير", ro="للقراءة فقط"),
    say=[["left", "نقل {name} إلى اليسار"], ["up", "نقل {name} إلى الأعلى"], ["down", "نقل {name} إلى الأسفل"], ["right", "نقل {name} إلى اليمين"], ["remove", "إزالة {name}"],
         ["port", "ربط {name} بخطوة أخرى"], ["cut", "إزالة الربط مع {to}"],
         ["comes", "يأتي من {list}."], ["goes", "يذهب إلى {list}."], ["alone", "غير مرتبط."], ["sep", "، "],
         ["moved", "تم نقل {name} إلى {x}، {y}"], ["stuck", "لا يمكن نقل {name} أكثر"],
         ["linking", "الربط من {name}. اختر خطوة أو اضغط Escape للإلغاء."], ["linked", "تم ربط {name} مع {to}"], ["unlinked", "تمت إزالة الربط من {name} إلى {to}"],
         ["self", "لا يمكن ربط خطوة بنفسها"], ["dup", "{name} مرتبط بالفعل مع {to}"], ["cancelled", "تم إلغاء الربط"], ["removed", "تمت إزالة {name}"]],
    start="إضافة خطوة", empty="لا يوجد شيء على هذه اللوحة بعد. أضف الخطوة التي تبدأ بها.", loading_text="جارٍ تحميل اللوحة…")
CONTENT = [
    dict(id="long", name="Long text", m=LONG),
    dict(id="translated", name="Translated (German)", m=DE),
    dict(id="rtl", name="Right to left (Arabic)", m=AR),
]
CHAIN = dict(name="Welcome emails", base="/maps/welcome/",
             nodes=[N("c1", "trigger", "Account created", "Any plan", 0, 40), N("c2", "action", "Send welcome email", "Template: Welcome", 224, 40),
                    N("c3", "delay", "Wait 2 days", "Skips weekends", 448, 40), N("c4", "action", "Send setup tips", "Template: First project", 672, 40)],
             edges=[E("c1", "c2"), E("c2", "c3"), E("c3", "c4")])
CROSS = dict(name="Ticket hand-offs", base="/maps/hand-offs/",
             nodes=[N("x1", "trigger", "Billing question", "Form: Billing", 0, 0), N("x2", "trigger", "Technical question", "Form: Support", 0, 176),
                    N("x3", "action", "Technical team", "Queue: Tier 2", 336, 0), N("x4", "action", "Billing team", "Queue: Accounts", 336, 176),
                    N("x5", "end", "Close the ticket", "After the reply", 672, 88)],
             edges=[E("x1", "x4"), E("x2", "x3"), E("x3", "x5"), E("x4", "x5")])
LOOP = dict(name="Trial follow-up", base="/maps/trial/",
            nodes=[N("l1", "trigger", "Trial started", "Any plan", 0, 0), N("l2", "delay", "Wait 3 days", "Skips weekends", 224, 0),
                   N("l3", "condition", "Has signed in", "In the last 3 days", 448, 0), N("l4", "action", "Send reminder", "Template: Come back", 448, 176),
                   N("l5", "end", "Stop here", "Nothing more to do", 672, 0)],
            edges=[E("l1", "l2"), E("l2", "l3"), E("l3", "l5", "Yes"), E("l3", "l4", "No"), E("l4", "l2")])
ONE = dict(nodes=[LEAD[0]], edges=[])
EDGE_NODE = dict(nodes=[N("n1", "trigger", "Form submitted", "Contact form · any page", 0, 0), N("n2", "action", "Notify sales", "Channel: New leads", 304, 96)], edges=[E("n1", "n2")])
MARKED = {"n3": "setup", "n5": "error"}

CONTROLS = [
    dict(id="mode", name="Canvas", default="edit", options=[
        dict(id="edit", name="Editing", m={}), dict(id="ro", name="Read only", m=dict(readonly=True))]),
    dict(id="graph", name="Diagram", default="split", options=[
        dict(id="split", name="A split", m={}), dict(id="chain", name="A chain", m=CHAIN), dict(id="cross", name="Crossing lines", m=CROSS), dict(id="loop", name="A loop", m=LOOP)]),
]
PARTS = [
    dict(id="head", name="Name and state", on=True, m=dict(head_on=True), off=dict(head_on=False)),
    dict(id="sums", name="Setup lines", on=True, m=dict(sums_on=True), off=dict(sums_on=False)),
    dict(id="labels", name="Line labels", on=True, m=dict(labels_on=True), off=dict(labels_on=False)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Steps", "kind in words, icon, title and connections in words")
WIDTH_LABEL = "Container width"
ANATOMY_DEMO = dict(sel="n2", marks={"n5": "error"})
ANATOMY_BOX = "__node"
ANATOMY_SIDES = {"__name": "left", "__state": "right", "__node": "left", "__kind": "right", "__title": "left", "__sum": "right", "__status": "right", "__port": "right", "__edge": "left", "__label": "right", "__tools": "left"}
ANATOMY_PICK = {"__node": 0, "__kind": 0, "__title": 0, "__sum": 0, "__status": 0, "__port": 2, "__edge": 0, "__label": 0, "__tools": 0}   # one of each, not all of them
JS = dict(file="canvas.js", parts=["*"], required=True,
          note="Without the script the whole diagram is there to read: every step title is a link, the lines are drawn and each step says its connections in words. Render it read-only, without ports. Moving steps and connecting them need",
          facts="selects a step (aria-current), moves it by dragging, with the arrow keys or with the Move buttons, connects two steps by dragging from a port or by pressing the port and then a step, removes a connection or a step, draws the lines again, announces each change and fires ug:canvas-select, ug:canvas-move, ug:canvas-connect, ug:canvas-disconnect and ug:canvas-remove")


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: the panel choices, then content, then state, then the parts switched on.
    The page's render-canvas.js composes the same way; tools/check.py compares the two."""
    m = {}
    for x in (controls or {}, content or {}, state or {}):
        m.update(x)
    for p in PARTS:
        if p["id"] in parts:
            m.update(p.get("m", {}))
        elif "off" in p:
            m.update(p["off"])
    return m


def render_data():
    """What render-canvas.js needs to render exactly as render() does."""
    return dict(base=BASE, bones=BONES, icons=ICONS, moves=MOVES, w=W, p=P, tip=TIP, h0=H0,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"], **({"w": L["w"]} if "w" in L else {})) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
EDGES = [
    dict(id="real-list", title="A list under the drawing", why="A diagram drawn on a canvas element, or built from boxes a script places, is one silent picture to a screen reader. Its steps can't be searched, copied or translated.",
         rule="The steps are one ordered list in reading order, and each title is a link. A screen reader says how many steps there are and reads them in turn. Where a step sits on the surface is only style: two numbers on the list item.",
         ms=[{}]),
    dict(id="connections-in-words", title="Connections in words", why="The lines are the whole point of the diagram, and a drawn line says nothing to someone who can't see it.",
         rule="The drawing is hidden from screen readers. Every step says its own connections after its title: “Comes from Form submitted. Goes to Send welcome email (Yes), Add to list (No).” The script writes the sentence again whenever a connection changes.",
         ms=[{}]),
    dict(id="move-without-drag", title="Moving without a drag", why="Dragging needs a pointer held down and a steady hand. WCAG 2.2 asks for another way to do anything a drag does (2.5.7).",
         rule="On a focused step the arrow keys move it 8px, and 40px with Shift. The selected step also shows four Move buttons that move it 40px with one tap or click. A polite live region says where it went once the keys stop: “Plan is Pro moved to 264, 88”.",
         ms=[dict(sel="n2")]),
    dict(id="connect-without-drag", title="Connecting without a drag", why="Drawing a line from one small port to another is the hardest drag in any diagram tool, and it can't be done from a keyboard at all.",
         rule="The port is a real button: “Connect Form submitted to another step”. Press it, then press the step the line should reach. Esc cancels. Steps that can take the line are ringed while you choose. Dragging from the port does the same job for a pointer.",
         ms=[dict(link="n1", band=[436, 30], over="n3")]),
    dict(id="invalid-target", title="No loops to itself, no doubles", why="A second line between the same two steps hides under the first, and a step joined to itself has nowhere to draw the line.",
         rule="A step can't connect to itself or twice to the same step. Those steps get no ring while you choose, the one under the pointer gets a dotted red outline, and the script says why: “Plan is Pro is already connected to Add to list”. Nothing changes.",
         ms=[dict(link="n2", band=[520, 212], over="n4")]),
    dict(id="remove-connection", title="Removing a connection", why="A line is a few pixels wide and curves. As a click target it fails anyone without a precise pointer, and it can't take focus.",
         rule="Lines are not targets. The selected step lists each connection that leaves it as a small button with the other step's name: “Remove connection to Add to list”. Its lines are drawn heavier, in the selection colour, so you can see which ones they are.",
         ms=[dict(sel="n2")]),
    dict(id="focus-return", title="Focus after a remove", why="When the focused step is removed, focus falls to the top of the page and a keyboard user has to find their place again.",
         rule="Remove, or Delete on a focused step, takes the step and its lines out, moves focus to the step before it in the list, or the next one, and announces it. The script asks first with a ug:canvas-remove event you can cancel, so you can confirm or offer undo.",
         ms=[dict(sel="n4")]),
    dict(id="long-title", title="Long titles", why="Real step names are sentences. If lines aim at the middle of a card, a card that grows taller pulls every line off its mark.",
         rule="A step keeps its width and grows downwards. Its lines leave and arrive 22px below its top edge, level with the kind, however tall it gets. So a long title never moves a line and nothing has to be measured.",
         ms=[LONG]),
    dict(id="edge-of-surface", title="A step at the edge", why="A step dragged past the edge is lost, and one that sits right on the edge has its focus ring and its port cut off.",
         rule="A step can't leave the surface: dragging, the keys and the buttons all stop at its edges, and a move that can't happen says so. The surface keeps 16px of room around the diagram, so a step at 0, 0 still shows its ring and its port.",
         ms=[EDGE_NODE]),
    dict(id="crossing-lines", title="Lines that cross", why="In a free diagram lines cross, and where two cross it is hard to tell which one carries on where.",
         rule="Curves cross at an angle, never on top of each other for long. Select a step and its own lines are drawn heavier in the selection colour. The words on each step say the same thing without the drawing. If many lines cross, move the steps: that is what the canvas is for.",
         ms=[dict(CROSS, sel="x1")]),
    dict(id="loop-back", title="A line that goes back", why="A retry or a reminder loop points at an earlier step. Tools that only draw forwards can't show it at all.",
         rule="A line always leaves the end side of a step and arrives at the start side. When the step it reaches is behind, the curve swings out and around, and the arrowhead still points into it. This is the case a structured flow can't draw.",
         ms=[LOOP]),
    dict(id="one-step", title="One step, no lines", why="A new diagram is a single step for a while. An empty drawing layer or a sentence with nothing in it is noise.",
         rule="One step is a list of one. With no connections it says “Not connected.” in place of an empty sentence, and its port is ready to start the first line.",
         ms=[ONE]),
    dict(id="many-steps", title="Many steps", why="A map of thirty steps is far larger than the room it is given, and it pushes everything else off the page.",
         rule="With --cap the surface is at most 320px tall and scrolls both ways inside itself. Tab still moves through every step in list order and the surface follows the focus. A step moved with the keys is kept in view.",
         ms=[dict(name="Order handling", nodes=MANY, edges=MANY_EDGES, base="/maps/orders/", cap=True)]),
    dict(id="scroll-region", title="The surface scrolls, the page does not", why="A diagram is wider than most columns. If the page scrolls sideways, the rest of the screen goes with it.",
         rule="The surface is a region named after the diagram, and it takes focus so the arrow keys scroll it. Scrolling stops at its edges and doesn't carry on into the page. Dragging a step near an edge scrolls the surface along with it.",
         ms=[dict(CHAIN)]),
    dict(id="status-not-colour", title="Status is an icon and words", why="A red edge on a card is easy to miss and says nothing to a screen reader. It also does not say what is wrong.",
         rule="A step that needs attention says so in the card: Needs setup or Failed on last run, each with its own icon. The edge changes too, dashed or coloured, as a second cue. Every kind of step uses the same colours and says its kind in words.",
         ms=[dict(marks=MARKED)]),
    dict(id="read-only", title="Read only", why="Most people who open a diagram only read it. Ports and handles that do nothing for them are clutter, and a drag that silently fails is worse.",
         rule="With --ro and data-readonly there are no ports and no Move or Remove buttons. Steps can't be dragged, so touch scrolling works anywhere on the surface. A step can still be selected to see its lines. The state says Read only in words.",
         ms=[dict(readonly=True, sel="n2")]),
    dict(id="no-script", title="Without the script", why="If the script is blocked, a canvas that draws itself is an empty box, and ports that do nothing are worse than none.",
         rule="The markup is the whole diagram: steps in their places and lines already drawn, because the server works the paths out from the positions. Every title is a link to that step's own page. Render it with --ro and without ports, so nothing is offered that can't work.",
         ms=[dict(nojs=True)]),
    dict(id="touch-size", title="Touch targets", why="A port is a 12px dot on the edge of a card, between two cards that are also targets.",
         rule="The port's target is 24px, Move and Remove are 28px and connection buttons 24px tall. Where the pointer is coarse the port's target is 44px, and the buttons are 44px. Only steps and ports stop the browser's own touch scrolling: drag the surface between them to scroll.",
         ms=[dict(sel="n2")]),
    dict(id="translation", title="Longer when translated", why="German titles run long, and a script that says “moved to” in English breaks the translation.",
         rule="Kinds, statuses, button names, the connection sentences and every announcement are words you supply. The script has English defaults and reads any other wording from data-* on the root, such as data-moved and data-goes, filling in the names and numbers. Words wrap and steps grow.",
         ms=[dict(DE, sel="n2")]),
    dict(id="rtl", title="Right to left", why="In Arabic and Hebrew a process runs from right to left. A diagram that keeps left-to-right positions reads backwards.",
         rule="Set dir=\"rtl\" and the surface is mirrored: a step's position counts from the right, lines leave a step on its left side and the drawing is flipped to match. The same numbers work in both directions. The left and right arrow keys still move a step the way they point.",
         ms=[dict(AR, sel="n2")]),
    dict(id="narrow", title="Narrow columns", why="On a phone the diagram is three times wider than the screen. Shrinking it makes the words unreadable, and restacking it loses the layout people made.",
         rule="The canvas asks its container, not the screen. Under 400px it keeps every step at full size, the surface is at most 360px tall and it scrolls both ways inside its own frame. The frame takes focus and shows a focus ring. When reading matters more than layout on a phone, show Workflow builder there.",
         ms=[dict(width="narrow")]),
    dict(id="zoom", title="Zoom to 200%", why="At 200% a fixed-size drawing is either cut off or pushes the page sideways (WCAG 1.4.10 lets a diagram scroll in two directions, but only itself).",
         rule="Zoom makes the container narrower in CSS pixels, so the surface scrolls inside its frame as it does on a phone, and the page never scrolls sideways. Text in steps wraps and steps grow taller. Lines and steps scale together because both are in CSS pixels.",
         ms=[dict(width="narrow", sel="n1")]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove fills and shadows. Lines drawn in SVG keep whatever colour they had, which may now be invisible on the system background.",
         rule="Lines and arrowheads use the system's text colour, and the selected step's lines and the line being drawn use Highlight. Ports use the button colours. The selected step gets a Highlight outline, and status is words with an icon, so it stays.",
         ms=[dict(sel="n2", marks=MARKED)]),
    dict(id="print", title="On paper", why="A diagram is often printed or saved as a PDF for a review. A scrolling box prints only what was in view, and browsers drop backgrounds.",
         rule="In print the surface stops scrolling and shows the whole diagram, ports and buttons are left out, and cards keep their fill. A diagram wider than the paper is still cut at the edge: print in landscape, or scale to fit.",
         ms=[dict(marks={"n5": "error"})]),
]

SPEC = dict(
    use=["Drawing a process that is a graph, not a list: steps with more than one way in, loops back to an earlier step, or parallel paths that people want to lay out themselves.",
         "Showing a pipeline, an approval map or a routing diagram where position carries meaning, with the state of each step."],
    avoid=[("A process that runs top to bottom from one trigger, with branches that join again", "Workflow builder: it reads in order, needs no script to work and turns into a list on a phone"),
           ("Steps a person works through themselves, one screen at a time", "a stepper"),
           ("People and who they report to", "an org chart"),
           ("One subject and its parts, with no direction", "a mind map"),
           ("Work items that move between stages", "a kanban board"),
           ("Free drawing with shapes, notes and hand-drawn lines", "a whiteboard tool; this one only has steps and connections")],
    anatomy=[("Name", "__name", "Optional", "What the diagram is called. The surface region takes the same name."),
             ("State", "__state", "Optional", "Editing or Read only, as an icon and a word."),
             ("Step", "__node", "Required", "One card in the list, placed on the surface by --_x and --_y."),
             ("Kind", "__kind", "Required", "Trigger, Condition, Action, Delay or End, in words, with an icon."),
             ("Title", "__title", "Required", "What the step does. A link: the whole card is its target and its handle, and the selected one carries aria-current."),
             ("Setup line", "__sum", "Optional", "One line about how the step is set up."),
             ("Status", "__status", "Optional", "Needs setup or Failed on last run: an icon and words."),
             ("Port", "__port", "Optional", "The button on the step's end edge where its lines leave. Press it or drag from it to connect. Left out when the canvas is read-only."),
             ("Line", "__edge", "Required", "A curve from one step's port to another step, ending in an arrowhead. Drawn in one SVG that is hidden from screen readers."),
             ("Line label", "__label", "Optional", "Yes, No, Approved: the answer a line stands for, at its middle. Also said in the step's connections."),
             ("Move, Remove and connections", "__tools", "Optional", "On the selected step: four Move buttons, Remove, and one button for each connection that leaves it. Made by the script.")],
    keys=[("Tab / Shift+Tab", "Moves through the steps in list order: a step's title, then its port. On the selected step, Move, Remove and its connection buttons come right after the port."),
          ("Enter", "On a step title: selects the step. While connecting, makes that step the target. Without the script it follows the link to the step's page. On a button: presses it."),
          ("← → ↑ ↓", "On a step title: moves the step 8px. With the surface region focused: scrolls it."),
          ("Shift+← → ↑ ↓", "On a step title: moves the step 40px."),
          ("Space", "On a port: starts connecting from that step, or stops. On any other button: presses it."),
          ("Delete / Backspace", "On a step title: removes the step and its lines. Focus moves to the step before it."),
          ("Esc", "While connecting: cancels, and focus returns to the port. Otherwise, on the selected step: clears the selection.")],
    sr=[("The surface", "“Lead routing, region”, then “list, 5 items”."),
        ("A step", "“Trigger, Form submitted, link”, then “Contact form · any page”, then “Goes to Plan is Pro.”"),
        ("A step at a split", "“Condition, Plan is Pro, link”, then “Comes from Form submitted. Goes to Send welcome email (Yes), Add to list (No).”"),
        ("The selected step", "“Condition, Plan is Pro, link, current”, then its port, then “Move Plan is Pro left, button”."),
        ("A port", "“Connect Plan is Pro to another step, toggle button, not pressed”."),
        ("While connecting", "“Connecting from Plan is Pro. Choose a step, or press Escape to cancel.”, politely."),
        ("After connecting", "“Plan is Pro connected to Notify sales”. One that can't happen: “Plan is Pro is already connected to Add to list”."),
        ("After a move", "“Plan is Pro moved to 264, 88”, politely, once the keys stop."),
        ("After a remove", "“Add to list removed”, and focus is on the step before it."),
        ("Loading", "“Loading the canvas…”, politely.")],
    responsive=[("Width", "880px at most, and never wider than its container. With --wide it fills its container up to 1200px."),
                ("Larger diagrams", "The surface is as large as the diagram and scrolls both ways inside its frame, never the page."),
                ("Under 400px", "Steps keep their size; the surface is at most 360px tall and scrolls both ways."),
                ("Tall diagrams", "With --cap the surface is at most 320px tall."),
                ("Touch", "Drag a step to move it and drag from a port to connect; drag the surface between steps to scroll. Ports get a 44px target and buttons are 44px."),
                ("Zoom 200%", "The surface scrolls inside its frame. Text wraps and steps grow taller without moving their lines."),
                ("Print", "The whole diagram, without ports or buttons.")],
    dos=[(dict(nodes=[N("n1", "trigger", "Form", "", 0, 88), N("n2", "condition", "Check", "", 224, 88), N("n3", "action", "Email", "", 448, 0), N("n4", "action", "List", "", 448, 176), N("n5", "action", "Notify", "", 672, 88)],
               edges=[E("n1", "n2"), E("n2", "n3"), E("n2", "n4"), E("n3", "n5"), E("n4", "n5")]),
          "Don't name a step after its type or leave the lines of a split without labels. Nobody can tell which way is which.",
          {}, "Do name a step by what it does, give it one line about its setup and label each line that leaves a condition."),
         (dict(CHAIN), "Don't use a free canvas for a straight run of steps. There is nothing to lay out, and it needs a script to be edited.",
          dict(LOOP), "Do use it when the shape matters: a loop back, two ways in, or paths people want to arrange. For a straight run use Workflow builder."),
         (dict(CROSS), "Don't leave steps where their lines cross when they don't have to. Each crossing is a place to lose the thread.",
          dict(CROSS, nodes=[CROSS["nodes"][0], CROSS["nodes"][1], dict(CROSS["nodes"][2], y=176), dict(CROSS["nodes"][3], y=0), CROSS["nodes"][4]]),
          "Do move the steps until the lines run clear. That is what a free canvas is for.")],
)
