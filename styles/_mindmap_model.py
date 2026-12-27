"""Mind maps, covered end to end: one anatomy (a topic, then a list of branches, each with its own list of ideas), six
looks, every state and the edge cases of reading a map. A map to read and explore, not an editor. Rendered by render()
here and, in the browser, by src/assets/js/render-mindmap.js (a line-for-line port; tools/check.py compares the two).

Anatomy:  <div class="mind-{look}[ --wide]" [lang] [dir] data-ug="mindmap" data-one data-other>
            <div __scroll [role="region" aria-label tabindex="0"]>
              <div __map>
                <strong __topic><span __word>Spring launch [<span __sub>12 March</span>]</span></strong>
                <ul __branches role="list" [style="--_rows"]>
                  <li __branch[ --start][ --down][ --mid] [data-folded] [style="--_d; --_s"]>
                    <div __node>
                      <span __head><span __name>Audience</span></span>
                      <ul __ideas role="list">
                        <li __idea><a __text href [aria-current="true"]>Team leads</a> [<ul __more role="list"> … </ul>]</li> …
                      </ul>
                    </div>
                  </li> …
          with mindmap.js a branch that has ideas gets, in place of its __head span,
                      <button __head __toggle type="button" aria-expanded aria-controls> <span __name> <svg __chev> <span __count>3 ideas hidden</span>
          loading:  __scroll aria-busy="true" with bones, and <p __status role="status"> beside it
          empty:    <div __none> <strong __topic> <p __empty> in place of the map

The markup alone is the whole map: nested lists, read as the topic, then branch 1 with its ideas, then branch 2, on
whichever side they are drawn. The lines are CSS: a branch knows only how far it is from the middle of its side
(--_d, in branch heights, because every branch on a side has the same height) and draws two quarter ellipses across
that distance. Nothing is measured, so the lines stay joined with one branch, a folded branch and right to left.
Every plan, team and note in the samples is invented."""
import html as _h
import re as _re

# ------------------------------------------------------------------ looks (the skin over the anatomy)
# sides: 2 = branches either side of the topic, the first half at the start; 1 = all of them after it; 0 = a spine under
#   the topic with branches left and right of it, row by row.
# line: "mid" = a line meets the middle of its branch; "top" = the branch's name; "" = the look draws its own lines.
# root: the look's variables (--_c the topic's width, --_x the room a line crosses, --_l its weight, --_rule its colour,
#   --_in the padding of the surface). rules: anywhere. map: only when there is room for a map.
MONO = "font-family: ui-monospace, SFMono-Regular, Menlo, monospace;"
SERIF = 'font-family: Georgia, "Times New Roman", serif;'
# lines from a branch to each of its ideas, in the list and in the map (Soft pills and the patterns that want them)
RAILS = [
    ".{c}__ideas { padding-inline-start: 26px; } .{c}__idea { position: relative; padding-block-start: 6px; }",
    '.{c}__idea::before { content: ""; position: absolute; box-sizing: border-box; inset-block-start: 0; inset-inline-start: -12px; width: 12px; height: calc(6px + var(--_row) / 2); border: 0 solid var(--_rule); '
    "border-block-end-width: var(--_l); border-inline-start-width: var(--_l); border-end-start-radius: 10px; scale: var(--_fx, 1) 1; }",
    '.{c}__idea:not(:last-child)::after { content: ""; position: absolute; inset-block: 0; inset-inline-start: -12px; border-inline-start: var(--_l) solid var(--_rule); }',
]
RAILS_MAP = [".{c}__branch--start .{c}__ideas { padding-inline: 0 26px; } .{c}__branch--start .{c}__idea::before, .{c}__branch--start .{c}__idea:not(:last-child)::after { inset-inline: auto -12px; }"]
ELBOW = [".{c}__branch::before { border-start-start-radius: 10px; } .{c}__branch::after { border-end-end-radius: 10px; }"]
LOOKS = [
    dict(id="curve", name="Curved lines", family="Line", sides=2, line="mid", root="",
         rules=[".{c}__topic { border: 1px solid transparent; border-radius: 14px; background: var(--fg, #111318); color: var(--bg, #ffffff); --_mut: color-mix(in srgb, var(--bg, #ffffff) 92%, var(--fg, #111318)); }",
                '.{c}__text[aria-current="true"] { text-decoration: underline 3px var(--accent, #2f62e8); text-underline-offset: 5px; }'],
         map=[".{c}__node { padding-inline-start: 4px; border-inline-start: var(--_l) solid var(--_rule); }",
              ".{c}__branch--start .{c}__node { padding-inline: 0 4px; border-inline-start-width: 0; border-inline-end: var(--_l) solid var(--_rule); }"],
         note="The reference mind map: a solid topic in the middle, thin curves out to both sides, and plain words held by a hairline. No boxes around branches or ideas, so the words carry it. The open idea has a thick accent underline."),
    dict(id="pills", name="Soft pills", family="Pill", sides=2, line="top", root="",
         rules=[".{c}__topic { border: 1px solid transparent; border-radius: 24px; background: var(--accent, #2f62e8); color: var(--on-accent, #ffffff); --_mut: var(--on-accent, #ffffff); }",
                ".{c}__head { padding-inline: 12px; border: 1px solid transparent; border-radius: 18px; background: color-mix(in srgb, var(--accent, #2f62e8) 13%, var(--bg, #ffffff)); --_mut: color-mix(in srgb, var(--fg, #111318) 82%, var(--bg, #ffffff)); }",
                ".{c}__toggle:hover { background: color-mix(in srgb, var(--accent, #2f62e8) 24%, var(--bg, #ffffff)); }",
                ".{c}__text { width: fit-content; max-width: 100%; padding-inline: 12px; border: 1px solid transparent; border-radius: 18px; background: var(--bg-2, #f4f5f7); color: var(--_fg); }",
                '.{c}__text[aria-current="true"] { background: var(--accent, #2f62e8); color: var(--on-accent, #ffffff); }'] + RAILS,
         map=[".{c}__branch--start .{c}__text { margin-inline-start: auto; }"] + ELBOW + RAILS_MAP,
         note="Every word is a pill: the topic solid, branches tinted, ideas grey. Rounded elbows run from the topic to each branch and from each branch down to its ideas, so every step is drawn. The open idea fills with the accent."),
    dict(id="words", name="Words on lines", family="Underline", sides=1, line="mid",
         root="--_l: 2px; --_x: 34px; --_c: 100px; --_rule: var(--accent, #2f62e8); ",
         rules=[".{c}__topic { padding: 0 0 4px; " + SERIF + " font-size: 25px; font-weight: 500; line-height: 29px; }",
                ".{c}__head { font-size: 15px; } .{c}__ideas { display: flex; flex-wrap: wrap; } .{c}__text { padding-inline: 8px; font-size: 13px; } .{c}__idea:has(.{c}__more) { flex-basis: 100%; }",
                '.{c}__text[aria-current="true"] { background: var(--fg, #111318); color: var(--bg, #ffffff); }'],
         map=[".{c}__map .{c}__topic { display: grid; grid-template-rows: 1fr 1fr; padding: 0; } .{c}__map .{c}__word { align-self: end; padding-block-end: 4px; }",
              '.{c}__map .{c}__topic::after { content: ""; margin-block-start: calc(var(--_l) / -2); border-block-start: var(--_l) solid var(--_rule); }',
              ".{c}__node { grid-template-rows: 1fr 1fr; } .{c}__head { align-self: end; justify-self: stretch; margin-block-end: calc(var(--_l) / -2); border-block-end: var(--_l) solid var(--_rule); border-radius: 8px 8px 0 0; } .{c}__ideas { align-self: start; }"],
         note="One accent line from the topic to the end of every branch, with the words sitting on it: the way maps are drawn by hand. The topic is in a serif, the ideas run along under the line, and everything reads in one direction. The open idea is a solid block."),
    dict(id="brackets", name="Brackets", family="Outline", sides=1, line="",
         root="--_x: 18px; --_c: 96px; --_rule: var(--fg, #111318); ",
         rules=[".{c}__topic { padding: 0 0 4px; font-size: 20px; line-height: 26px; } .{c}__text { border: 1.5px solid transparent; }",
                '.{c}__text[aria-current="true"] { border-color: var(--_fg); }'],
         map=[".{c}__map .{c}__topic { padding: 0; } .{c}__branches { --_p: 2px; position: relative; display: grid; gap: calc(12px * var(--_k)); padding-inline-start: 14px; }",
              '.{c}__branches::before, .{c}__ideas::before { content: ""; position: absolute; box-sizing: border-box; inset-block: 0; inset-inline-start: 0; width: 8px; border: var(--_l) solid var(--_rule); border-inline-end: 0; }',
              '.{c}__branches::after { content: ""; position: absolute; inset-block-start: calc(50% - var(--_l) / 2); inset-inline-start: calc(-1 * var(--_x) + 6px); width: calc(var(--_x) - 6px); border-block-start: var(--_l) solid var(--_rule); }',
              ".{c}__node { grid-template-columns: minmax(0, 5fr) minmax(0, 7fr); column-gap: 8px; align-items: center; } .{c}__ideas { position: relative; padding-inline-start: 14px; } .{c}__ideas::before { inset-block: 5px; width: 6px; }"],
         note="A bracket map: the topic opens onto one tall square bracket that holds the branches, and each branch onto a small one that holds its ideas. Ink only, no fills and no curves. For breaking a whole into its parts. The open idea is outlined."),
    dict(id="night", name="Night board", family="Dark", sides=2, line="mid",
         root="--_in: 20px; --_fg: #f2f4f5; --_mut: #b3bbc4; --_rule: #7e8893; --_ring: #ffffff; --_l: 2px; --_x: 22px; --_c: 104px; ",
         rules=[".{c}__scroll { border: 1px solid transparent; border-radius: 22px; background: #15181c; }",
                ".{c}__topic { border: 1px solid transparent; border-radius: calc(var(--_c) / 2); background: #7ddfb8; color: #10241c; --_mut: #10241c; }",
                ".{c}__node { box-sizing: border-box; padding: 6px; border: 1px solid #3c444e; border-radius: 16px; background: #20252b; } .{c}__text { font-size: 13px; }",
                '.{c}__text[aria-current="true"] { background: #7ddfb8; color: #10241c; }'],
         map=[".{c}__map .{c}__topic { display: grid; place-content: center; min-height: var(--_c); padding: 8px; }"],
         note="A board on its own dark surface with fixed light inks, so it reads the same on a light or a dark page. The topic is a mint disc and each branch is one card that holds its ideas, so a branch can be found by its shape. For a presentation or a wall screen."),
    dict(id="brutalist", name="Brutalist spine", family="Playful", sides=0, line="",
         root="--_in: 16px; --_mut: var(--fg, #111318); --_rule: var(--fg, #111318); --_l: 2px; --_x: 20px; --_p: calc(16px * var(--_k)); " + MONO + " font-size: 13px; ",
         rules=[".{c}__scroll { border: 2px solid var(--fg, #111318); background: color-mix(in srgb, var(--bg, #ffffff) 90%, #ffcd05); box-shadow: 4px 4px 0 var(--fg, #111318); }",
                ".{c}__topic { border: 2px solid var(--fg, #111318); background: var(--accent, #2f62e8); color: var(--on-accent, #ffffff); font-size: 15px; text-transform: uppercase; --_mut: var(--on-accent, #ffffff); }",
                ".{c}__head { padding-inline: 10px; border: 1px solid transparent; border-radius: 0; background: var(--fg, #111318); color: var(--bg, #ffffff); --_mut: color-mix(in srgb, var(--bg, #ffffff) 92%, var(--fg, #111318)); }",
                ".{c}__toggle:hover { background: var(--fg-hover, #2a2d36); }",
                ".{c}__text { border: 2px solid transparent; border-radius: 0; }",
                '.{c}__text[href]:not([aria-current="true"]):hover { border-color: var(--_fg); background: none; }',
                '.{c}__text[aria-current="true"] { border-color: var(--_fg); background: var(--accent, #2f62e8); color: var(--on-accent, #ffffff); }'],
         map=[],
         note="A thick spine drops from the topic and branches step off it left, right, left, right, so the order on screen is the order in the list. Solid labels, monospace, a hard frame and a hard shadow on a warm fill that follows the page's theme."),
]
FAMILIES = ["Line", "Pill", "Underline", "Outline", "Dark", "Playful"]

FOCUS = "outline: 2px solid var(--_ring); outline-offset: 2px;"
# every look and every pattern starts from these rules; {c} = the block, {root} = the look's own root declarations
BASE_CSS = [
    ".{c} { --_k: var(--density, 1); --_fg: var(--fg, #111318); --_mut: var(--muted, #666e7b); --_rule: color-mix(in srgb, var(--muted, #666e7b) 84%, var(--bg, #ffffff)); --_ring: var(--accent, #2f62e8); "
    "--_l: 1.5px; --_x: 26px; --_c: 112px; --_in: 4px; --_p: calc(10px * var(--_k)); --_row: max(36px, calc(36px * var(--_k))); "
    "container-type: inline-size; box-sizing: border-box; width: 560px; max-width: 100%; color: var(--fg, #111318); font-size: 14px; line-height: 20px; text-align: start; {root}}",
    # the only thing that ever scrolls sideways; its padding keeps a focus ring inside it
    ".{c}__scroll { position: relative; box-sizing: border-box; padding: var(--_in); color: var(--_fg); } .{c}__scroll[tabindex] { overflow-x: auto; overscroll-behavior-x: contain; }",
    ".{c}__scroll:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }",
    ".{c}__map { display: grid; grid-template-columns: minmax(0, 1fr); }",
    ".{c}__topic { position: relative; z-index: 1; display: block; box-sizing: border-box; justify-self: start; min-width: 0; max-width: 100%; padding: calc(12px * var(--_k)) 16px; font-size: 16px; hyphens: auto; hyphenate-limit-chars: 10; font-weight: 650; line-height: 21px; letter-spacing: -.01em; overflow-wrap: anywhere; } "
    ".{c}__word, .{c}__sub { display: block; } .{c}__sub { margin-block-start: 2px; color: var(--_mut); font-size: 12px; font-weight: 400; line-height: 16px; }",
    ".{c}__branches, .{c}__ideas, .{c}__more { margin: 0; padding: 0; list-style: none; } .{c}__branch, .{c}__idea { min-width: 0; }",
    ".{c}__node { display: grid; grid-template-columns: minmax(0, 1fr); justify-items: start; } .{c}__ideas { justify-self: stretch; min-width: 0; } .{c}__ideas[hidden] { display: none; }",
    # a branch's name: a span as it ships, a button once the script runs. Same class, same box
    ".{c}__head { display: inline-grid; grid-template-columns: minmax(0, max-content) auto minmax(0, 1fr); align-items: center; align-content: center; box-sizing: border-box; max-width: 100%; min-height: var(--_row); margin: 0; padding: 4px 8px; border: 0; border-radius: 8px; "
    "background: none; color: inherit; font: inherit; font-weight: 600; letter-spacing: -.005em; text-align: inherit; overflow-wrap: anywhere; }",
    ".{c}__toggle { cursor: pointer; transition: background-color .15s; } .{c}__chev { display: block; grid-area: 1 / 2; margin-inline-start: 6px; color: var(--_mut); transition: rotate .15s; }",
    ".{c}__toggle:hover { background: color-mix(in srgb, var(--_fg) 9%, transparent); }",
    ".{c}__toggle:active { translate: 0 1px; }",
    ".{c}__toggle:focus-visible, .{c}__text:focus-visible { " + FOCUS + " }",
    '.{c}__toggle[aria-expanded="false"] .{c}__chev { rotate: calc(-90deg * var(--_fx, 1)); } .{c}__toggle[aria-expanded="false"]:dir(rtl) .{c}__chev { rotate: calc(90deg * var(--_fx, 1)); }',
    ".{c}__count { grid-area: 2 / 1 / auto / -1; color: var(--_mut); font-size: 13px; font-weight: 400; line-height: 18px; } .{c}__count[hidden] { display: none; }",
    ".{c}__text { display: flex; align-items: center; box-sizing: border-box; min-height: var(--_row); padding: 4px 8px; border-radius: 8px; color: var(--_mut); text-decoration: none; overflow-wrap: anywhere; transition: background-color .15s, color .15s; }",
    '.{c}__text[href]:not([aria-current="true"]):hover { background: color-mix(in srgb, var(--_fg) 9%, transparent); color: var(--_fg); }',
    '.{c}__text[aria-current="true"] { color: var(--_fg); font-weight: 600; }',
    ".{c}__more { padding-inline-start: 14px; font-size: 13px; } .{c}__more .{c}__text { font-size: inherit; }",
    ".{c}__none { display: grid; justify-items: start; gap: calc(12px * var(--_k)); } .{c}__empty { margin: 0; color: var(--_mut); overflow-wrap: anywhere; } .{c}__status { margin: 8px 0 0; padding-inline: 4px; color: var(--muted, #666e7b); font-size: 13px; line-height: 18px; }",
    ".{c}__bone { display: block; width: var(--_b, 72px); max-width: 100%; height: 10px; border-radius: 5px; background: currentColor; opacity: .28; }",
    # no room for a map: the topic, then the branches as an indented list on one line down the side
    "@container (width < 400px) {",
    ".{c}__branch { position: relative; padding-block-start: var(--_p); padding-inline-start: 28px; }",
    '.{c}__branch::before { content: ""; position: absolute; box-sizing: border-box; inset-block-start: 0; inset-inline-start: 10px; width: 14px; height: calc(var(--_p) + var(--_row) / 2); border: 0 solid var(--_rule); border-block-end-width: var(--_l); border-inline-start-width: var(--_l); border-end-start-radius: 8px; }',
    '.{c}__branch:not(:last-child)::after { content: ""; position: absolute; inset-block: 0; inset-inline-start: 10px; border-inline-start: var(--_l) solid var(--_rule); }',
    "}",
]
# room for a map: what every layout shares
MAP_CSS = [
    ".{c}__branch { position: relative; display: grid; grid-template-columns: minmax(0, 1fr); align-items: center; padding-block: var(--_p); }",
    ".{c}__branch--start { --_fx: -1; text-align: end; } .{c}__branch--start .{c}__node { justify-items: end; } .{c}__branch--start .{c}__head { grid-template-columns: minmax(0, 1fr) auto minmax(0, max-content); } .{c}__branch--start .{c}__name { grid-area: 1 / 3; } .{c}__branch--start .{c}__chev { margin-inline: 0 6px; } "
    ".{c}__branch--start .{c}__text { justify-content: flex-end; } .{c}__branch--start .{c}__more { padding-inline: 0 14px; }",
]
WIDE_CSS = ".{c}--wide .{c}__map { --_x: 44px; --_c: 132px; min-width: 760px; }"
TWO_CSS = [  # the topic and the list share one cell: the list leaves a gap in the middle the width of the topic and its lines
    ".{c}__map { align-items: center; } .{c}__map .{c}__topic { grid-area: 1 / 1; justify-self: center; width: var(--_c); padding-inline: 10px; text-align: center; }",
    ".{c}__branches { grid-area: 1 / 1; display: grid; grid-template: repeat(var(--_rows), 1fr) / repeat(2, minmax(0, 1fr)); grid-auto-flow: column; column-gap: calc(var(--_c) + 2 * var(--_x)); }",
    ".{c}__branch { grid-area: span var(--_s, 1) / 2; } .{c}__branch--start { grid-column: 1; }",
]
ONE_CSS = [".{c}__map { grid-template-columns: var(--_c) minmax(0, 1fr); column-gap: var(--_x); align-items: center; }"]
ONE_LINE = [".{c}__map .{c}__topic { justify-self: stretch; } .{c}__branches { display: grid; grid-template-rows: repeat(var(--_rows), 1fr); }"]
SPINE_CSS = [
    ".{c}__map { justify-items: center; } .{c}__map .{c}__topic { justify-self: center; text-align: center; }",
    ".{c}__branches { justify-self: stretch; display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); column-gap: calc(2 * var(--_x)); } .{c}__branch { align-items: start; padding-block-end: 0; }",
    '.{c}__branch::before { content: ""; position: absolute; inset-block-start: calc(var(--_p) + (var(--_row) - var(--_l)) / 2); inset-inline-start: calc(-1 * var(--_x)); width: var(--_x); border-block-start: var(--_l) solid var(--_rule); } .{c}__branch--start::before { inset-inline: auto calc(-1 * var(--_x)); }',
    '.{c}__branch--start::after { content: ""; position: absolute; inset-block: 0; inset-inline-end: calc(-1 * var(--_x) - var(--_l) / 2); border-inline-start: var(--_l) solid var(--_rule); }',
    ".{c}__branch--start:nth-last-child(-n+2)::after { inset-block-end: auto; height: calc(var(--_p) + (var(--_row) + var(--_l)) / 2); }",
]
# the curve from the topic to one branch: two quarter ellipses, ::before at the branch and ::after at the topic, drawn for
# a branch above the middle and flipped for one below (--_fy) or at the start (--_fx). --_j: where on the branch the line
# lands. --_h: half the distance it covers
CURVE_CSS = [
    ".{c}__branch { --_j: 50%; --_h: calc(var(--_d) * 50%); }",
    '.{c}__branch::before, .{c}__branch::after { content: ""; position: absolute; box-sizing: border-box; width: calc((var(--_x) + var(--_l)) / 2); height: calc(var(--_h) + var(--_l) / 2); border: 0 solid var(--_rule); scale: var(--_fx, 1) var(--_fy, 1); pointer-events: none; }',
    ".{c}__branch::before { inset-block-start: calc(var(--_j) - var(--_l) / 2); inset-inline-start: calc((var(--_x) + var(--_l)) / -2); border-block-start-width: var(--_l); border-inline-start-width: var(--_l); border-start-start-radius: 100%; }",
    ".{c}__branch::after { inset-block-start: calc(var(--_j) + var(--_h)); inset-inline-start: calc(-1 * var(--_x)); border-block-end-width: var(--_l); border-inline-end-width: var(--_l); border-end-end-radius: 100%; }",
    ".{c}__branch--start::before { inset-inline: auto calc((var(--_x) + var(--_l)) / -2); } .{c}__branch--start::after { inset-inline: auto calc(-1 * var(--_x)); }",
    ".{c}__branch--down { --_fy: -1; } .{c}__branch--down::before { inset-block: auto calc(100% - var(--_j) - var(--_l) / 2); } .{c}__branch--down::after { inset-block: auto calc(100% - var(--_j) + var(--_h)); }",
]
MID_CSS = [".{c}__branch--mid::before, .{c}__branch--mid::after { inset-block-start: calc(50% - var(--_l) / 2); height: var(--_l); border-width: var(--_l) 0 0; border-radius: 0; }"]
TOP_CSS = [".{c}__branch { --_j: calc(var(--_p) + var(--_row) / 2); --_h: calc((var(--_d) + .5) * 50% - var(--_j) / 2); align-items: start; } .{c}__branch--down { --_h: calc((var(--_d) - .5) * 50% + var(--_j) / 2); }"]
TAIL_CSS = [
    "@media (pointer: coarse) { .{c} { --_row: 44px; } }",
    "@media (prefers-reduced-motion: reduce) { .{c}__toggle, .{c}__chev, .{c}__text { transition: none; } .{c}__toggle:active { translate: none; } }",
    '@media (forced-colors: active) { .{c}__text[aria-current="true"] { forced-color-adjust: none; background: Highlight; color: HighlightText; } '
    ".{c}__scroll:focus-visible, .{c}__toggle:focus-visible, .{c}__text:focus-visible { outline-color: Highlight; } .{c}__bone { background: GrayText; opacity: 1; } }",
]


def look_css(L):
    c = f"mind-{L['id']}"
    room = list(MAP_CSS)
    room += TWO_CSS if L["sides"] == 2 else ONE_CSS if L["sides"] == 1 else SPINE_CSS
    if L["line"]:
        room += (ONE_LINE if L["sides"] == 1 else []) + CURVE_CSS + (TOP_CSS if L["line"] == "top" else MID_CSS)
    lines = (BASE_CSS + L["rules"] + [".{c}--wide { width: 100%; max-width: 880px; }", "@container (width >= 400px) {"]
             + room + L["map"] + [WIDE_CSS, "}"] + TAIL_CSS)
    return "\n".join(x.replace("{root}", L["root"]).replace("{c}", c) for x in lines)


# ------------------------------------------------------------------ the content model and its renderer
# A branch is a name and its ideas. An idea is its text, or dict(t=…, more=[…]) with a third level under it.
# Every plan, team and note here is invented.
def B(name, *ideas):
    return dict(name=name, ideas=list(ideas))


PLAN = [B("Audience", "Team leads", "Early users", "Free trials"), B("Message", "One promise", "Short demo"),
        B("Channels", "Email", "Webinar", "Help centre"), B("Timing", "Beta, March", "Launch, May")]
BASE = dict(
    topic="Spring launch", sub="Due 14 May", sub_on=False,
    branches=PLAN, folded=[], now="", links=True, base="/launch/",
    hidden=[["one", "{n} idea hidden"], ["other", "{n} ideas hidden"]],
    empty="No ideas yet. Branches show here as they are added.", loading_text="Loading the map…",
    state="", wide=False, nojs=False,
)
BONES = [[64, [84, 72, 80]], [58, [88, 70]], [66, [48, 62, 82]], [52, [78, 86]]]


def esc(s):
    return _h.escape(str(s))


def place(look, n, k):
    """Where branch k of n is drawn: its modifiers and its inline style (none in the looks without curves)."""
    c = f"mind-{look['id']}"
    a = n // 2 if look["sides"] == 2 else 0          # how many sit at the start side
    if look["sides"] == 0:
        return (f" {c}__branch--start" if k % 2 == 0 else ""), ""
    start = k < a
    size, i = (a, k) if start else (n - a, k - a)
    away = size - 1 - 2 * i                          # twice the distance from the middle of its side, up is positive
    mods = f" {c}__branch--start" if start else ""
    if not look["line"]:
        return mods, ""
    if away < 0:
        mods += f" {c}__branch--down"
        away = -away
    elif away == 0 and look["line"] == "mid":
        mods += f" {c}__branch--mid"
    style = f"--_d: {away // 2}{'.5' if away % 2 else ''}"
    if a and a != n - a:
        style += f"; --_s: {n - a if start else a}"  # sides of different lengths: each branch spans the other side's count
    return mods, f' style="{style}"'


def rows(look, n):
    a = n // 2 if look["sides"] == 2 else 0
    if not look["line"]:
        return ""
    return f' style="--_rows: {n if not a else a if a == n - a else a * (n - a)}"'


def idea(c, m, x, path):
    t = x if isinstance(x, str) else x["t"]
    now = ' aria-current="true"' if m["now"] and t == m["now"] else ""
    word = f'<a class="{c}__text" href="{esc(m["base"] + path)}"{now}>{esc(t)}</a>' if m["links"] else f'<span class="{c}__text"{now}>{esc(t)}</span>'
    more = "" if isinstance(x, str) else x["more"]
    if more:
        word += f'<ul class="{c}__more" role="list">' + "".join(idea(c, m, y, f"{path}-{j + 1}") for j, y in enumerate(more)) + "</ul>"
    return f'<li class="{c}__idea">{word}</li>'


def render(look, m, uid="mindmap"):
    """HTML for one look in one state. m is BASE updated with the content, the panel choices, the state and the parts.
    Nothing in the markup has an id: mindmap.js gives each list of ideas one when it writes aria-controls."""
    m = {**BASE, **m}
    c = f"mind-{look['id']}"
    a = [f'class="{c}{" " + c + "--wide" if m["wide"] else ""}"']
    if m.get("lang"):
        a.append(f'lang="{m["lang"]}"')
    if m.get("dir"):
        a.append(f'dir="{m["dir"]}"')
    topic = f'<strong class="{c}__topic"><span class="{c}__word">{esc(m["topic"])}' + (f' <span class="{c}__sub">{esc(m["sub"])}</span>' if m["sub_on"] and m["sub"] else "") + "</span></strong>"
    if m["state"] == "loading":
        out = [f'<div {" ".join(a)}>', f'  <div class="{c}__scroll" aria-busy="true"><div class="{c}__map" aria-hidden="true">',
               f'    <span class="{c}__topic"><span class="{c}__bone"></span></span>', f'    <ul class="{c}__branches" role="list"{rows(look, len(BONES))}>']
        for k, (w, ws) in enumerate(BONES):
            mods, style = place(look, len(BONES), k)
            out.append(f'      <li class="{c}__branch{mods}"{style}><div class="{c}__node"><span class="{c}__head"><span class="{c}__bone" style="--_b: {w}px"></span></span><ul class="{c}__ideas" role="list">'
                       + "".join(f'<li class="{c}__idea"><span class="{c}__text"><span class="{c}__bone" style="--_b: {x}px"></span></span></li>' for x in ws) + "</ul></div></li>")
        # beside the busy box, never inside it: a busy region silences the live regions it holds
        return "\n".join(out + ["    </ul>", "  </div></div>", f'  <p class="{c}__status" role="status">{esc(m["loading_text"])}</p>', "</div>"])
    branches = m["branches"]
    if m["state"] == "empty" or not branches:
        return "\n".join([f'<div {" ".join(a)}>', f'  <div class="{c}__scroll"><div class="{c}__none">', f"    {topic}", f'    <p class="{c}__empty">{esc(m["empty"])}</p>', "  </div></div>", "</div>"])
    if not m["nojs"]:
        a.append('data-ug="mindmap"')
        a += [f'data-{k}="{esc(v)}"' for k, v in m["hidden"]]
    region = f' role="region" aria-label="{esc(m["topic"])}" tabindex="0"' if m["wide"] else ""
    out = [f'<div {" ".join(a)}>', f'  <div class="{c}__scroll"{region}><div class="{c}__map">', f"    {topic}", f'    <ul class="{c}__branches" role="list"{rows(look, len(branches))}>']
    for k, b in enumerate(branches):
        mods, style = place(look, len(branches), k)
        ideas = "".join(f"\n          {idea(c, m, x, f'{k + 1}-{j + 1}')}" for j, x in enumerate(b["ideas"]))
        if ideas:
            ideas = f'\n        <ul class="{c}__ideas" role="list">{ideas}\n        </ul>\n      '
        out.append(f'      <li class="{c}__branch{mods}"{" data-folded" if k in m["folded"] else ""}{style}><div class="{c}__node">'
                   f'<span class="{c}__head"><span class="{c}__name">{esc(b["name"])}</span></span>{ideas}</div></li>')
    return "\n".join(out + ["    </ul>", "  </div></div>", "</div>"])


def named(html):
    """There is a topic with text and, unless the map is empty or loading, a list of branches that each start with a
    name; every idea has text; at most one idea is the current one; a region has a name; nothing is a tree or an id."""
    if "aria-busy" in html:
        return bool(_re.search(r'</div></div>\n  <p class="[^"]*__status" role="status">[^<\s]', html))
    if not _re.search(r'<strong class="[^"]*__topic"><span class="[^"]*__word">[^<\s]', html):
        return False
    if len(_re.findall(r'<li class="[^"]*__branch[ "]', html)) != len(_re.findall(r'__node"><span class="[^"]*__head"><span class="[^"]*__name">[^<\s]', html)):
        return False
    if len(_re.findall(r'<li class="[^"]*__idea">', html)) != len(_re.findall(r'<li class="[^"]*__idea"><(?:a|span) class="[^"]*__text"[^>]*>[^<\s]', html)):
        return False
    if len(_re.findall('role="region"', html)) != len(_re.findall(r'role="region" aria-label="[^"\s][^"]*" tabindex="0"', html)):
        return False
    return html.count("aria-current") <= 1 and 'role="tree' not in html and " id=" not in html


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = ("container-type", "@container (width < 400px)", "@container (width >= 400px)", "--wide", "overflow-x: auto", "__toggle:hover", "__toggle:active", ':not([aria-current="true"]):hover', "focus-visible",
                'aria-expanded="false"', ":dir(rtl)", "[hidden]", 'aria-current="true"', "__branch--start", "__bone", "__empty", "pointer: coarse", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="selected", name="Selected", m=dict(now="Webinar")),
    dict(id="collapsed", name="Collapsed", m=dict(folded=[0])),
    dict(id="empty", name="Empty", m=dict(state="empty")),
    dict(id="loading", name="Loading", m=dict(state="loading")),
]
PARITY_STATES = ("default", "selected", "collapsed", "empty", "loading")
FORCE_FIRST = ("__branch", "__toggle")   # hover and focus are shown on the first branch's button only

LONG = dict(
    topic="Plan for opening the second workshop before the summer holidays", sub="Last changed on Thursday 12 March",
    branches=[B("Finding a place", "A ground floor with a loading door", "Close to the tram", "Rent we can still pay in a slow month"),
              B("People and training", "Two apprentices from the evening course", "One lead for each shift"),
              B("Tools, benches and safety equipment", "Move the old bench saw", "Buy extraction before anything else", "Fire inspection"),
              B("Telling customers", "Letter to everyone with an open order", "Open day")],
    empty="No ideas have been added to this map yet. Branches show here as the team adds them.")
DE = dict(
    lang="de", topic="Frühjahrsstart", sub="Fällig am 14. Mai", base="/start/",
    branches=[B("Zielgruppe", "Teamleitungen", "Erste Nutzende", "Testphase"), B("Botschaft", "Ein Versprechen", "Kurze Vorführung"),
              B("Kanäle", "E-Mail", "Webinar", "Hilfebereich"), B("Zeitplan", "Beta im März", "Start im Mai")],
    hidden=[["one", "{n} Idee ausgeblendet"], ["other", "{n} Ideen ausgeblendet"]],
    empty="Noch keine Ideen. Zweige erscheinen hier, sobald sie hinzugefügt werden.", loading_text="Karte wird geladen…")
AR = dict(
    lang="ar", dir="rtl", topic="إطلاق الربيع", sub="الموعد 14 مايو", base="/launch/",
    branches=[B("الجمهور", "قادة الفرق", "المستخدمون الأوائل", "فترة التجربة"), B("الرسالة", "وعد واحد", "عرض قصير"),
              B("القنوات", "البريد", "ندوة", "مركز المساعدة"), B("التوقيت", "تجربة في مارس", "إطلاق في مايو")],
    hidden=[["zero", "لا أفكار مخفية"], ["one", "فكرة واحدة مخفية"], ["two", "فكرتان مخفيتان"], ["few", "{n} أفكار مخفية"], ["many", "{n} فكرة مخفية"], ["other", "{n} فكرة مخفية"]],
    empty="لا توجد أفكار بعد. تظهر الفروع هنا عند إضافتها.", loading_text="جارٍ تحميل الخريطة…")
CONTENT = [
    dict(id="long", name="Long text", m=LONG),
    dict(id="translated", name="Translated (German)", m=DE),
    dict(id="rtl", name="Right to left (Arabic)", m=AR),
]
DEEP = [B("Audience", dict(t="Team leads", more=["Weekly digest", "Admin guide"]), "Early users"), B("Message", "One promise", "Short demo"),
        B("Channels", "Email", dict(t="Webinar", more=["Live, 6 May", "Recording"])), B("Timing", "Beta, March", "Launch, May")]
MANY = [B("Audience", "Team leads", "Early users"), B("Message", "One promise", "Short demo"), B("Pricing", "Keep the plans"), B("Support", "Help articles", "Office hours"),
        B("Channels", "Email", "Webinar"), B("Partners", "Joint webinar", "Press kit"), B("Timing", "Beta, March", "Launch, May")]

CONTROLS = [
    dict(id="room", name="Map width", default="fit", options=[
        dict(id="fit", name="Fits", m={}), dict(id="wide", name="Wide, scrolls", m=dict(wide=True))]),
    dict(id="levels", name="Levels", default="two", options=[
        dict(id="two", name="Two", m={}), dict(id="three", name="Three", m=dict(branches=DEEP))]),
]
PARTS = [
    dict(id="links", name="Ideas as links", on=True, m=dict(links=True), off=dict(links=False)),
    dict(id="sub", name="Topic note", m=dict(sub_on=True), off=dict(sub_on=False)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Map", "topic, branches and ideas")
WIDTH_LABEL = "Container width"
ANATOMY_DEMO = dict(sub_on=True, now="Webinar", branches=DEEP)
ANATOMY_BOX = "__map"
ANATOMY_SIDES = {"__topic": "top", "__sub": "bottom", "__branch": "left", "__head": "left", "__ideas": "right", "__text": "left", "__more": "right"}
JS = dict(file="mindmap.js", parts=["*"], required=True,
          note="Without the script the whole map is open and every branch name is plain text. Folding a branch, the hidden count and the ug:toggle event need",
          facts="turns each branch name into a button with aria-expanded that folds its ideas, writes how many are hidden, and fires ug:toggle on every change")


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel choices, then state, then the parts switched on.
    The page's render-mindmap.js composes the same way; tools/check.py compares the two."""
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
    """What render-mindmap.js needs to render exactly as render() does."""
    return dict(base=BASE, bones=BONES, icons={},
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"], sides=L["sides"], line=L["line"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
EDGES = [
    dict(id="nested-lists", title="Lists inside a list", why="A map drawn on a canvas, or built from positioned boxes, is one silent picture to a screen reader, and its words can't be searched, copied or translated.",
         rule="The topic is strong text (make it a heading where the page needs one), the branches are one list, and each branch holds the list of its ideas. A screen reader says how many branches there are and how many ideas each one has. Lines and brackets are CSS, so there is nothing extra to hear.",
         ms=[{}]),
    dict(id="reading-order", title="One reading order", why="On a map drawn both ways from the middle it is not obvious what comes next. A list built side by side, or in drawing order, jumps about when read aloud.",
         rule="The markup goes topic, branch 1 with its ideas, branch 2 with its ideas, and so on. On screen the first half runs down the start side and the rest down the end side; on a spine it goes left, right, row by row. Tab follows the same order, and so does the list on a phone.",
         ms=[{}], wide=True),
    dict(id="two-sides", title="Uneven sides", why="Five branches don't divide by two. Lines measured by a script break as soon as text wraps, a font loads late or a side has one branch.",
         rule="The end side takes the extra branch, and each side is centred on the topic. Branches on a side have equal heights, so a line needs one number, how many branches it is from the middle, written as --_d when the map is rendered. A single branch gets a straight line.",
         ms=[dict(branches=PLAN + [B("Budget", "Ads", "Print")]), dict(branches=PLAN[:1])], wide=True),
    dict(id="branch-not-colour", title="No colour code", why="Many mind maps give each branch a colour and expect people to match ideas to it. That fails for anyone who can't tell the colours apart, and on a printout.",
         rule="A branch is known by its name, which is always text beside its ideas, and by the line that holds them. Every branch looks the same: one accent at most, the rest neutral. The open idea is marked with a fill, an outline or a thick underline, not a tint.",
         ms=[dict(now="Webinar")]),
    dict(id="collapse", title="Folding says what it hides", why="A folded branch with only an arrow looks like a branch with nothing in it.",
         rule="Each branch with ideas has a button that folds it, with the number of hidden ideas in words: “Audience, 3 ideas hidden”. Third-level ideas are counted too. The line to the branch stays joined. A branch marked data-folded starts folded, unless it holds the open idea. A branch without ideas has no button.",
         ms=[dict(folded=[0, 3], branches=PLAN + [B("Budget")])]),
    dict(id="keyboard", title="Buttons and links, no arrow keys", why="A map given role=\"tree\" promises arrow keys, type-ahead and one Tab stop. People who only want to read it then have to learn it first.",
         rule="It is lists with buttons and links, so Tab moves through them in reading order. Enter or Space folds a branch or opens it, and focus stays on the button. Folded ideas leave the Tab order. Fold the branches you don't need to get through a large map quickly.",
         ms=[dict(folded=[1])]),
    dict(id="long-topic", title="Long topics and ideas", why="Real topics are sentences. A fixed node cuts them off, or grows over its neighbours.",
         rule="The topic keeps its width and grows taller, still centred on the lines. Names and ideas wrap inside their column and every branch on that side gets the same height, so nothing overlaps. Keep an idea to a few words where you can; use the wide map where you can't.",
         ms=[LONG], wide=True),
    dict(id="many-branches", title="Many branches", why="People stop taking in a map at around seven branches, and a radial layout that squeezes in twelve puts text on top of text.",
         rule="The map grows downwards, never into itself: seven branches are three at the start side and four at the end. Past nine or so, group them under fewer names, or split the map and link the two.",
         ms=[dict(branches=MANY)], wide=True),
    dict(id="deep-levels", title="A third level", why="Every level narrows the column. By the fourth, on a phone, there is one word to a line.",
         rule="An idea can hold one more list, indented under it in smaller text. It folds with its branch and is counted with it. For anything deeper, make the idea a link to its own map or use a tree view.",
         ms=[dict(branches=DEEP)], wide=True),
    dict(id="scroll-region", title="A wide map scrolls in its own frame", why="A map wider than its column makes the whole page scroll sideways, or is cut off with no way to reach the rest from the keyboard.",
         rule="With --wide the map is at least 760px, for long ideas, and scrolls inside a region that is named after the topic and takes focus, so ← and → scroll it. The page never scrolls sideways. Without --wide the map always fits, so there is no region and no extra Tab stop.",
         ms=[{**LONG, "wide": True}], wide=True),
    dict(id="no-script", title="Without the script", why="If the script is blocked, a map that starts folded hides its content for good, and buttons that do nothing are worse than no buttons.",
         rule="The markup is the whole map, open. Branch names are plain text, and a branch marked data-folded shows its ideas. mindmap.js makes the buttons, so there is never one that doesn't work. The lines don't need the script at all.",
         ms=[dict(nojs=True, folded=[0])]),
    dict(id="touch-size", title="Touch targets", why="Ideas are short words set close together, and a finger covers two of them.",
         rule="Branch buttons and idea links are 36px tall, and 44px where the pointer is coarse. The target is the whole row, or the whole pill, not only the word.",
         ms=[{}]),
    dict(id="translation", title="Longer when translated", why="German words run long and don't break, and a script that writes “3 ideas hidden” in English breaks the translation.",
         rule="Words wrap anywhere as a last resort, and the row grows. The hidden count is written from data-one, data-other and the other plural forms in the markup, chosen by the language of the page.",
         ms=[dict(DE, folded=[2])]),
    dict(id="rtl", title="Right to left", why="In Arabic and Hebrew the first branch belongs on the right, and curves drawn as images still bend the other way.",
         rule="Set dir=\"rtl\" and the start side is the right. Lines, brackets and elbows use logical borders, so they turn round with the text, and the arrow on a folded branch points outwards on both sides.",
         ms=[dict(AR, folded=[1])], wide=True),
    dict(id="narrow", title="Narrow columns", why="Two sides and a topic need about 400px. On a phone each side would be 90px wide.",
         rule="The map asks its container, not the screen. Under 400px it is one column: the topic, then the branches as an indented list on one line down the side, in the same order and still foldable. Nothing scrolls sideways, not even with --wide.",
         ms=[dict(width="narrow", now="Webinar")]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove fills, so a solid topic, a tinted branch and a filled idea all become plain text on the page.",
         rule="Lines and brackets are borders, so they stay, in the system's text colour. A solid topic gets an outline, the open idea uses Highlight and HighlightText, and focus rings use Highlight.",
         ms=[dict(now="Webinar")]),
]

SPEC = dict(
    use=["Showing one subject and its parts at a glance: a plan, meeting notes, a chapter, the themes of a study.",
         "Content with one centre and two or three levels, where the overview matters more than the detail."],
    avoid=[("Drawing or editing a map: dragging, adding nodes, zooming", "a whiteboard or diagram tool; this one is for reading"),
           ("Files, folders or anything with many levels", "a tree view: arrow keys, one Tab stop, any depth"),
           ("People and who they report to", "an org chart"),
           ("Steps in a fixed order", "a stepper or a timeline"),
           ("Ideas that connect to several branches", "a diagram, or a list with cross-links")],
    anatomy=[("Topic", "__topic", "Required", "The one subject in the middle, as strong text or a heading."),
             ("Topic note", "__sub", "Optional", "A date or an owner, in small text."),
             ("Branch", "__branch", "Required", "A list item: one part of the subject. It draws the line that joins it to the topic."),
             ("Branch name", "__head", "Required", "The name as text. With the script it is the button that folds the ideas and says how many are hidden."),
             ("Ideas", "__ideas", "Optional", "The list inside the branch. A branch without one has no button."),
             ("Idea", "__text", "Required", "A few words, as a link to more or as plain text. One can be the open one, with aria-current."),
             ("Third level", "__more", "Optional", "One more list under an idea, indented.")],
    keys=[("Tab / Shift+Tab", "Moves to the next or previous branch button or idea link, in reading order: a branch, its ideas, then the next branch. A wide map's scrolling region is a stop before them."),
          ("Enter / Space", "On a branch: folds its ideas or opens them again. Focus stays on the button. Enter on an idea follows its link."),
          ("← →", "With a wide map's region focused: scrolls it.")],
    sr=[("The topic", "“Spring launch”, then “list, 4 items”."),
        ("A branch", "“Audience, button, expanded”, then “list, 3 items”. Without the script: “Audience”."),
        ("A folded branch", "“Audience 3 ideas hidden, button, collapsed”. The ideas are skipped until it is opened."),
        ("An idea", "“Team leads, link”."),
        ("The open idea", "“Webinar, link, current”."),
        ("A wide map", "“Spring launch, region” on entering it."),
        ("Loading", "“Loading the map…”, politely.")],
    responsive=[("Width", "560px at most, and never wider than its container. The wide map fills its container up to 880px."),
                ("Under 400px", "One column: the topic, then the branches as an indented list, in the same order."),
                ("Wide map", "At least 760px, scrolled inside a named region that takes focus."),
                ("Touch", "Branch buttons and idea links are 44px tall."),
                ("Zoom 200%", "The container gets narrower in CSS pixels, so the map turns into the list. Nothing is cut off."),
                ("High contrast", "Lines stay as borders; the open idea and focus rings use Highlight.")],
    dos=[(dict(branches=[B("Audience", "The people who lead a team and already use the product every week"), B("Message", "One clear promise that fits on a slide and in a subject line"),
                         B("Channels", "Email first, then a webinar for the people who opened it"), B("Timing", "Beta in March if testing is done, launch in May")]), "Don't write sentences. A map of paragraphs is a document in the wrong shape.",
          {}, "Do keep ideas to a few words, and link to the page that holds the rest."),
         (dict(branches=[B("Team leads"), B("Email"), B("Beta, March"), B("One promise"), B("Webinar"), B("Launch, May"), B("Early users"), B("Short demo")]), "Don't hang everything on the topic. Eight equal branches is a list.",
          {}, "Do group ideas under three to seven names that say what they share."),
         (dict(folded=[0, 1, 2, 3]), "Don't start with everything folded: there is nothing to see at a glance.",
          dict(folded=[3]), "Do start open, and fold only the branches that matter least.")],
)
