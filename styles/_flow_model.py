"""Workflow builder, covered end to end: one anatomy (an ordered list of steps from one trigger, where a condition holds
a group of named branches and each branch its own ordered list), six looks, every state and the edge cases of building
an automation. Rendered by render() here and, in the browser, by src/assets/js/render-flow.js (a line-for-line port;
tools/check.py compares the two).

Anatomy:  <div class="flow-{look}[ --wide][ --cap][ --off]" [lang] [dir] data-ug="flow" data-up data-down data-remove data-moved data-stuck data-removed>
            <div __head><strong __name>Lead routing</strong><span __state><svg> On</span></div>
            <div __scroll role="region" aria-label="Lead routing" [tabindex="0"]>
              <ol __steps role="list">
                <li __item [data-fixed="start|end"]>
                  <div __step[ --setup|--error|--off|--run]>
                    <svg __icon> <span __kind>Trigger</span> <a __title href [aria-current="true"]>Form submitted</a>
                    [<span __sum>Contact form · any page</span>] [<span __status --setup><svg __sico> Needs setup</span>]
                    [<span __tools><button __tool data-act="up"> <button __tool data-act="down"> <button __tool --remove data-act="remove"></span>]
                  </div>
                  [<ul __branches[ --end][ --cs][ --ce] role="list" aria-label="Branches of Plan is Pro" style="--_n; --_a1; --_b1">
                    <li __branch[ --end][ --turn]> <span __label>Yes</span> [<button __add>] [<ol __steps role="list"> … </ol>] </li> …
                  </ul>]
                  [<button __add type="button" aria-label="Add a step after Form submitted"><svg __plus></button>]
                </li> …
              </ol>
            </div>
            <p __live role="status"></p>
          loading:  __scroll aria-busy="true" with bones, and <p __wait role="status"> beside it
          empty:    <div __none> <button __start>Add a trigger</button> <p __empty> in place of the list

It is a structured flow, not a free node graph: the connections follow from the order of the nested lists, so nothing
is dragged, measured or drawn with SVG. The lines are CSS. Each list and each branch draws one line down its middle,
behind its steps; step cards, branch labels and add buttons are opaque and sit on it. A group of branches paints the
canvas colour over its parent's line and draws two brackets with borders: one from the first branch to the last at the
top, one across the branches that join again at the bottom (--_n branches, --_a1 and --_b1 the first and last that
join). A branch that ends is only as tall as its steps, so its line stops at its End step.
Every workflow, plan and name in the samples is invented."""
import html as _h
import re as _re

# ------------------------------------------------------------------ looks (the skin over the anatomy)
# root: the look's variables on the root rule (--_canvas the surface, --_card a step's fill, --_edge its border, --_rule
#   the connector colour, --_l its weight, --_ls its style, --_e the radius of an elbow, --_r of a card, --_w a card's
#   width, --_g the gap between steps). rules: before the state rules. late: after them.
MONO = "font-family: ui-monospace, SFMono-Regular, Menlo, monospace;"
TINT = "color-mix(in srgb, var(--accent, #2f62e8) 14%, var(--bg, #ffffff))"
LOOKS = [
    dict(id="hairline", name="Hairline cards", family="Outlined", root="",
         rules=[".{c}__icon { color: var(--_acc); } .{c}__step { box-shadow: 0 1px 2px rgba(16, 24, 40, .04); }"], late=[],
         note="The reference builder: white cards with a hairline edge on a soft grey canvas, joined by thin grey lines with rounded elbows. The kind is a small grey word beside an accent icon. Quiet enough to sit inside a settings page."),
    dict(id="tiles", name="Soft tiles", family="Soft",
         root="--_canvas: var(--bg, #ffffff); --_card: var(--bg-2, #f4f5f7); --_edge: transparent; --_rule: color-mix(in srgb, var(--muted, #666e7b) 84%, var(--bg, #ffffff)); --_l: 2px; --_ls: dotted; --_r: 16px; --_e: 14px; --_in: 12px; ",
         rules=[".{c}__step { column-gap: 10px; } .{c}__icon { grid-row: 1 / span 2; box-sizing: content-box; padding: 8px; border-radius: 10px; background: " + TINT + "; color: var(--accent, #2f62e8); } .{c}__title { grid-column: 2; }",
                ".{c}__label { border-color: transparent; background: " + TINT + "; } .{c}__tools { border-color: var(--line, #e5e7eb); } .{c}__tool { border-color: transparent; background: var(--_canvas); }"],
         late=[],
         note="Borderless grey tiles on the page itself, each with its icon in a tinted square beside the kind and the title. Dotted lines and tinted branch labels keep it light. For a product that already uses filled cards."),
    dict(id="compact", name="Compact ink", family="Dense",
         root="--_canvas: var(--bg, #ffffff); --_edge: var(--fg, #111318); --_rule: var(--fg, #111318); --_l: 1px; --_r: 6px; --_e: 0px; --_g: max(32px, calc(32px * var(--_k))); --_g2: calc(10px * var(--_k)); --_in: 12px; font-size: 13px; line-height: 18px; ",
         rules=[".{c}__scroll { border-radius: 8px; } .{c}__step { padding: calc(8px * var(--_k)) 12px; } .{c}__sum { font-size: 12px; line-height: 16px; } .{c}__label { border-radius: 4px; } .{c}__tool { border-radius: 4px; }"],
         late=[],
         note="Ink on the page and nothing else: one-pixel black edges, square elbows, small type and tight spacing. The densest look, for long flows and for screens where the builder shares the room with a side panel."),
    dict(id="bands", name="Header bands", family="Bold",
         root="--_r: 12px; --_e: 6px; --_sb: var(--_fg); ",
         rules=[".{c}__step { padding-block-start: 6px; background: linear-gradient(var(--_fg) 0 28px, var(--_card) 28px); }",
                ".{c}__icon { color: var(--_card); } .{c}__kind { overflow: hidden; background: var(--_fg); color: var(--_card); font-weight: 600; text-overflow: ellipsis; white-space: nowrap; } .{c}__title { margin-block-start: 11px; } .{c}__bone:first-child { margin-block-end: 20px; }"],
         late=[".{c}__step--off { background: linear-gradient(var(--_mut) 0 28px, var(--_canvas) 28px); } .{c}__step--off .{c}__kind { background: var(--_mut); }"],
         note="Every step wears its kind as a solid ink band across the top, with the title and its setup below. The band is the same ink for every kind, so the word still does the work. Easy to scan down a long flow for the conditions."),
    dict(id="night", name="Night canvas", family="Dark",
         root="--_fg: #f2f4f5; --_mut: #b3bbc4; --_canvas: #15181c; --_card: #20252b; --_edge: #3c444e; --_rule: #7e8893; --_ring: #ffffff; --_sel: #7ddfb8; --_acc: #7ddfb8; --_warn: #ffc56b; --_err: #ff9a8f; --_l: 2px; --_r: 14px; --_e: 12px; --_in: 24px; ",
         rules=[".{c}__scroll { border-radius: 22px; } .{c}__icon { color: var(--_acc); }"], late=[],
         note="A canvas on its own dark surface with fixed light inks, so it reads the same on a light or a dark page. Mint marks the icons, the selected step and a running one. For an automation screen that is dark by design."),
    dict(id="brutalist", name="Brutalist blocks", family="Playful",
         root="--_canvas: color-mix(in srgb, var(--bg, #ffffff) 90%, #ffcd05); --_mut: var(--fg, #111318); --_edge: var(--fg, #111318); --_rule: var(--fg, #111318); --_l: 2px; --_r: 0px; --_e: 0px; --_in: 18px; " + MONO + " font-size: 13px; ",
         rules=[".{c}__scroll { border: 2px solid var(--fg, #111318); border-radius: 0; box-shadow: 4px 4px 0 var(--fg, #111318); }",
                ".{c}__step { border-width: 2px; box-shadow: 3px 3px 0 var(--fg, #111318); } .{c}__title::after { inset: -2px; }",
                ".{c}__kind { justify-self: start; padding: 0 6px; background: var(--fg, #111318); color: var(--bg, #ffffff); text-transform: uppercase; } .{c}__label { border-width: 2px; border-radius: 0; } .{c}__add, .{c}__tool, .{c}__status { border-radius: 0; }"],
         late=[],
         note="Hard black frames, a hard shadow and monospace on a warm fill that follows the page's theme. The kind is a solid ink tab, and lines, elbows and add buttons are all square. For a tool with a loud voice."),
]
FAMILIES = ["Outlined", "Soft", "Dense", "Bold", "Dark", "Playful"]

LINE = "var(--_l) var(--_ls) var(--_rule)"
# every look and every pattern starts from these rules; {c} = the block, {root} = the look's own root declarations
BASE_CSS = [
    ".{c} { --_k: var(--density, 1); --_fg: var(--fg, #111318); --_mut: var(--muted, #666e7b); --_canvas: var(--bg-2, #f4f5f7); --_card: var(--bg, #ffffff); --_edge: var(--line, #e5e7eb); --_rule: color-mix(in srgb, var(--muted, #666e7b) 78%, var(--bg-2, #f4f5f7)); "
    "--_ring: var(--accent, #2f62e8); --_acc: var(--accent, #2f62e8); --_warn: var(--warning, #b54708); --_err: var(--danger, #b42318); --_l: 1.5px; --_ls: solid; --_w: 184px; --_g: max(36px, calc(40px * var(--_k))); --_g2: calc(12px * var(--_k)); "
    "--_c: 16px; --_r: 14px; --_e: 10px; --_a: 24px; --_in: 20px; container-type: inline-size; box-sizing: border-box; width: 560px; max-width: 100%; color: var(--fg, #111318); font-size: 14px; line-height: 20px; text-align: start; {root}}",
    ".{c}__head { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 4px 12px; margin-block-end: 12px; padding-inline: 4px; } .{c}__name { font-size: 15px; font-weight: 600; letter-spacing: -.01em; overflow-wrap: anywhere; } "
    ".{c}__state { display: inline-flex; align-items: center; gap: 6px; color: var(--muted, #666e7b); font-size: 13px; }",
    # the canvas: the only thing that scrolls. --_x is where the lines run (the middle, or a rail when there is no room)
    ".{c}__scroll { --_x: 50%; --_al: center; position: relative; box-sizing: border-box; padding: var(--_in); overflow: auto; overscroll-behavior: contain; border: 1px solid transparent; border-radius: 16px; background: var(--_canvas); color: var(--_fg); }",
    ".{c}__scroll:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }",
    ".{c}--cap .{c}__scroll { max-block-size: 400px; } .{c}--wide { width: 100%; max-width: 880px; }",
    ".{c}__steps, .{c}__branches { position: relative; margin: 0; padding: 0; list-style: none; } .{c}__steps { display: flex; flex-direction: column; align-items: var(--_al); gap: var(--_g); } "
    ".{c}__scroll > .{c}__steps { box-sizing: border-box; width: max-content; min-width: 100%; }",
    # one line down the middle of the flow and of every branch, behind the steps that sit on it
    '.{c}__scroll > .{c}__steps::before, .{c}__branch::before { content: ""; position: absolute; inset-block: 0; inset-inline-start: calc(var(--_x) - var(--_l) / 2); border-inline-start: ' + LINE + "; }",
    ".{c}__item { position: relative; z-index: 1; display: flex; flex-direction: column; align-items: var(--_al); min-width: 0; }",
    ".{c}__step { position: relative; display: grid; grid-template-columns: auto minmax(0, 1fr); align-items: center; gap: 2px 6px; box-sizing: border-box; width: var(--_w); padding: calc(12px * var(--_k)) 16px; border: 1px solid var(--_sb, var(--_edge)); "
    "border-radius: var(--_r); background: var(--_card); print-color-adjust: exact; }",
    ".{c}__icon, .{c}__sico { flex: none; } .{c}__icon { color: var(--_mut); } .{c}__kind { color: var(--_mut); font-size: 12px; font-weight: 500; line-height: 16px; }",
    # the title is the step's one link; its ::after covers the card, so the whole card is the target
    '.{c}__title { grid-column: 1 / -1; margin-block: -3px; padding-block: 3px; color: var(--_fg); font-weight: 600; text-decoration: none; overflow-wrap: anywhere; } .{c}__title::after { content: ""; position: absolute; inset: -1px; border-radius: var(--_r); transition: background-color .15s; }',
    ".{c}__sum { grid-column: 1 / -1; color: var(--_mut); font-size: 13px; line-height: 18px; overflow-wrap: anywhere; }",
    ".{c}__status { --_st: var(--_mut); grid-column: 1 / -1; justify-self: start; display: flex; align-items: center; gap: 6px; box-sizing: border-box; max-width: 100%; margin-block-start: 6px; padding: 2px 10px 2px 8px; border: 1px solid transparent; border-radius: 999px; "
    "background: color-mix(in srgb, var(--_st) 12%, var(--_card)); color: color-mix(in srgb, var(--_st) 80%, var(--_fg)); font-size: 12px; font-weight: 600; line-height: 18px; overflow-wrap: anywhere; }",
    ".{c}__tools { position: relative; z-index: 1; grid-column: 1 / -1; display: flex; gap: 4px; margin-block-start: 8px; padding-block-start: 8px; border-block-start: 1px solid var(--_edge); }",
    ".{c}__tool, .{c}__add { display: grid; place-items: center; box-sizing: border-box; margin: 0; padding: 0; color: var(--_fg); font: inherit; cursor: pointer; transition: background-color .15s, color .15s; }",
    ".{c}__tool { position: relative; width: 28px; height: 28px; border: 1px solid var(--_edge); border-radius: 8px; background: none; } .{c}__tool--remove { margin-inline-start: auto; }",
    ".{c}__label { position: relative; z-index: 1; box-sizing: border-box; max-width: min(100%, var(--_w)); min-height: 24px; padding: 2px 10px; border: 1px solid var(--_edge); border-radius: 12px; background: var(--_card); font-size: 12px; font-weight: 600; line-height: 18px; "
    "overflow-wrap: anywhere; print-color-adjust: exact; }",
    # an add button sits on the line: in the gap under its step, or in the flow where a list or a branch ends
    ".{c}__add { position: absolute; z-index: 2; inset-block-end: calc((var(--_g) + var(--_a)) / -2); inset-inline-start: calc(var(--_x) - var(--_a) / 2); width: var(--_a); height: var(--_a); border: var(--_l) solid var(--_rule); border-radius: 50%; background: var(--_card); }",
    ".{c}__item:last-child > .{c}__add, .{c}__branch > .{c}__add { position: relative; inset: auto; flex: none; } .{c}__item:last-child > .{c}__add { margin-block-start: calc((var(--_g) - var(--_a)) / 2); }",
    ".{c}__branch { position: relative; display: flex; flex-direction: column; align-items: var(--_al); gap: var(--_g2); min-width: 0; padding-block: var(--_g2); } .{c}__branch--end { padding-block-end: 0; } .{c}__branch > .{c}__steps { align-self: stretch; }",
    ".{c}__none { display: grid; justify-items: center; gap: 10px; padding-block: 12px; text-align: center; } .{c}__empty { max-width: 34ch; margin: 0; color: var(--_mut); font-size: 13px; line-height: 18px; overflow-wrap: anywhere; }",
    ".{c}__start { display: inline-flex; align-items: center; gap: 8px; box-sizing: border-box; max-width: 100%; min-height: 44px; margin: 0; padding: 8px 16px; border: var(--_l) dashed var(--_rule); border-radius: var(--_r); background: var(--_card); color: var(--_fg); "
    "font: inherit; font-weight: 600; text-align: start; cursor: pointer; transition: border-color .15s; }",
    ".{c}__bone { grid-column: 1 / -1; display: block; width: var(--_b, 72px); max-width: 100%; height: 10px; margin-block: 4px; border-radius: 5px; background: currentColor; opacity: .22; }",
    ".{c}__wait { margin: 8px 0 0; padding-inline: 4px; color: var(--muted, #666e7b); font-size: 13px; line-height: 18px; } .{c}__live { position: absolute; width: 1px; height: 1px; margin: -1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }",
]
# states: after the look's own rules, so a skin never hides one
STATE_CSS = [
    ".{c}__title:hover::after { background: color-mix(in srgb, var(--_fg) 5%, transparent); }",
    ".{c}__title:active::after { background: color-mix(in srgb, var(--_fg) 10%, transparent); }",
    ".{c}__title:focus-visible { outline: none; }",
    ".{c}__title:focus-visible::after { outline: 2px solid var(--_ring); outline-offset: 3px; }",
    '.{c}__title[aria-current="true"]::after { box-shadow: 0 0 0 2px var(--_sel, var(--_ring)); }',
    ".{c}__status--setup { --_st: var(--_warn); } .{c}__status--error { --_st: var(--_err); } .{c}__status--run { --_st: var(--_acc); }",
    ".{c}__step--setup { border-style: dashed; border-color: var(--_warn); } .{c}__step--error { border-color: var(--_err); } .{c}__step--off { border-style: dashed; border-color: var(--_rule); background: var(--_canvas); } "
    ".{c}__step--off .{c}__title { color: var(--_mut); } .{c}__step--run { border-color: var(--_acc); } .{c}--off { --_ls: dashed; }",
    ".{c}__status--run .{c}__sico { animation: {c}-spin 1s linear infinite; } @keyframes {c}-spin { to { rotate: 360deg; } }",
    ".{c}__tool:hover { background: color-mix(in srgb, var(--_fg) 9%, transparent); }",
    ".{c}__add:hover { border-color: var(--_fg); background: var(--_fg); color: var(--_card); }",
    ".{c}__start:hover { border-color: var(--_fg); }",
    ".{c}__tool:active, .{c}__add:active, .{c}__start:active { translate: 0 1px; }",
    '.{c}__tool[aria-disabled="true"] { background: none; color: color-mix(in srgb, var(--_mut) 50%, transparent); cursor: default; translate: none; }',
    ".{c}__tool:focus-visible, .{c}__add:focus-visible, .{c}__start:focus-visible { outline: 2px solid var(--_ring); outline-offset: 2px; }",
]
# no room for branches side by side: the lines run down a rail at the start, and branches stack, indented, each with its label
NARROW_CSS = [
    "@container (width < 400px) {",
    ".{c}__scroll { --_x: 20px; --_al: stretch; } .{c}__scroll > .{c}__steps { width: auto; } .{c}__step { width: auto; }",
    # a branch's own line runs from its label to its last step, so two stacked branches never read as one run
    ".{c}__branch::before { inset-block: calc(var(--_g2) + 12px) var(--_g2); } .{c}__branch--end::before { inset-block-end: 0; }",
    ".{c}__label { align-self: start; margin-inline-start: 4px; } .{c}__item:last-child > .{c}__add, .{c}__branch > .{c}__add { align-self: start; margin-inline-start: calc(var(--_x) - var(--_a) / 2); }",
    '.{c}__branches { margin-inline-start: 36px; } .{c}__label::before { content: ""; position: absolute; inset-block-start: 11px; inset-inline-end: 100%; width: 21px; border-block-start: ' + LINE + "; }",
    '.{c}__branches--end > .{c}__branch:last-child::after { content: ""; position: absolute; inset-block: calc(var(--_g2) + 12px + var(--_l)) 0; inset-inline-start: -19px; width: 6px; background: var(--_canvas); }',
    "}",
]
# room for a canvas: branches side by side in equal columns, under one bracket and, where they join again, over another
MAP_CSS = [
    "@container (width >= 400px) {",
    ".{c}__branches { display: grid; grid-auto-flow: column; grid-auto-columns: 1fr; column-gap: var(--_c); margin-block-start: var(--_g2); background: var(--_canvas); print-color-adjust: exact; "
    "--_h: calc((100% - (var(--_n) - 1) * var(--_c)) / (2 * var(--_n))); --_s: calc(2 * var(--_h) + var(--_c)); }",
    '.{c}__branches::before, .{c}__branches::after { content: ""; position: absolute; box-sizing: border-box; height: var(--_e); border: ' + LINE + "; pointer-events: none; }",
    ".{c}__branches::before { inset-block-start: 0; inset-inline: calc(var(--_h) - var(--_l) / 2); border-block-end: 0; border-start-start-radius: var(--_e); border-start-end-radius: var(--_e); }",
    ".{c}__branches::after { inset-block-end: 0; inset-inline: calc(min(50%, var(--_h) + var(--_a1) * var(--_s)) - var(--_l) / 2) calc(min(50%, var(--_h) + var(--_b1) * var(--_s)) - var(--_l) / 2); border-block-start: 0; "
    "border-end-start-radius: var(--_e); border-end-end-radius: var(--_e); }",
    ".{c}__branches--cs::after { border-inline-start: 0; border-end-start-radius: 0; } .{c}__branches--ce::after { border-inline-end: 0; border-end-end-radius: 0; } .{c}__branches--end::after { content: none; }",
    ".{c}__branch--end { align-self: start; } .{c}__branch:first-child::before, .{c}__branch:last-child::before { inset-block-start: var(--_e); } .{c}__branch--turn::before { inset-block-end: var(--_e); }",
    "}",
]
TAIL_CSS = [
    '@media (pointer: coarse) { .{c} { --_g: 52px; --_a: 28px; } .{c}__tool { width: 44px; height: 44px; } .{c}__add::after { content: ""; position: absolute; inset: -8px; } }',
    "@media (prefers-reduced-motion: reduce) { .{c}__title::after, .{c}__tool, .{c}__add, .{c}__start { transition: none; } .{c}__tool:active, .{c}__add:active, .{c}__start:active { translate: none; } .{c}__status--run .{c}__sico { animation: none; } }",
    '@media (forced-colors: active) { .{c}__title[aria-current="true"]::after { outline: 2px solid Highlight; outline-offset: 1px; } .{c}__title:focus-visible::after { outline: 2px solid Highlight; outline-offset: 5px; } '
    ".{c}__scroll:focus-visible, .{c}__tool:focus-visible, .{c}__add:focus-visible, .{c}__start:focus-visible { outline-color: Highlight; } .{c}__tool[aria-disabled=\"true\"] { color: GrayText; } .{c}__bone { background: GrayText; opacity: 1; } }",
    "@media print { .{c}__scroll { max-block-size: none; overflow: visible; } .{c}__add, .{c}__tools { display: none; } .{c}__step { break-inside: avoid; } }",
]


def look_css(L):
    c = f"flow-{L['id']}"
    lines = BASE_CSS + L["rules"] + STATE_CSS + L.get("late", []) + NARROW_CSS + MAP_CSS + TAIL_CSS
    return "\n".join(x.replace("{root}", L["root"]).replace("{c}", c) for x in lines)


# ------------------------------------------------------------------ the content model and its renderer
# A step is its kind, its title, one line about its setup and, for a condition, its branches. A branch is its label and
# its steps. A branch whose last step is an End (or a condition whose branches all end) does not join the flow again.
def S(kind, t, sum="", *branches):
    d = dict(kind=kind, t=t, sum=sum)
    if branches:
        d["branches"] = list(branches)
    return d


def Br(label, *steps):
    return dict(label=label, steps=list(steps))


ICONS = dict(
    trigger='<path d="M13 2 4 14h7l-1 8 9-12h-7z"/>',
    condition='<path d="M12 3v6M12 9l-6 6v6M12 9l6 6v6"/>',
    action='<circle cx="12" cy="12" r="9"/><path d="m10 8 6 4-6 4z"/>',
    delay='<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    end='<circle cx="12" cy="12" r="9"/><path d="M9 9h6v6H9z"/>',
    setup='<path d="M12 4 3 20h18z"/><path d="M12 10v4M12 17h.01"/>',
    error='<circle cx="12" cy="12" r="9"/><path d="m9 9 6 6M15 9l-6 6"/>',
    off='<circle cx="12" cy="12" r="9"/><path d="M10 9v6M14 9v6"/>',
    run='<path d="M21 12a9 9 0 1 1-6.2-8.6"/>',
    on='<circle cx="12" cy="12" r="9"/><path d="m8 12 3 3 5-6"/>',
    add='<path d="M12 5v14M5 12h14"/>',
    up='<path d="m6 15 6-6 6 6"/>',
    down='<path d="m6 9 6 6 6-6"/>',
    remove='<path d="M4 7h16M10 11v6M14 11v6"/><path d="M6 7l1 13h10l1-13M9 7V4h6v3"/>',
)
LEAD = [S("trigger", "Form submitted", "Contact form · any page"),
        S("condition", "Plan is Pro", "Checks the plan field",
          Br("Yes", S("action", "Send welcome email", "Template: Pro welcome")),
          Br("No", S("action", "Add to list", "Newsletter · weekly"))),
        S("action", "Notify sales", "Channel: New leads")]
BASE = dict(
    name="Lead routing", on=True, steps=LEAD, sel="", marks={}, base="/flows/lead/step-",
    kinds=dict(trigger="Trigger", condition="Condition", action="Action", delay="Delay", end="End"),
    status=dict(setup="Needs setup", error="Failed on last run", off="Paused", run="Running"),
    states=dict(on="On", off="Paused"),
    add_after="Add a step after {name}", add_join="Add a step after the branches of {name}", add_first="Add a step to the {label} branch of {name}", branches_of="Branches of {name}",
    say=[["up", "Move {name} up"], ["down", "Move {name} down"], ["remove", "Remove {name}"], ["moved", "{name} moved to step {pos} of {n}"], ["stuck", "{name} cannot move further"], ["removed", "{name} removed"]],
    start="Add a trigger", empty="A workflow starts with a trigger. Pick what sets it off.", loading_text="Loading the workflow…",
    head_on=True, adds_on=True, sums_on=True, state="", wide=False, cap=False, scroll=False, nojs=False,
)
BONES = [[52, 118, 96], [64, 104, 132], [48, 126, 88]]


def esc(s):
    return _h.escape(str(s))


def svg(c, part, key):
    return (f'<svg class="{c}__{part}" aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
            f'stroke-linecap="round" stroke-linejoin="round">{ICONS[key]}</svg>')


def ends(steps):
    """The list does not join the flow again: its last step is an End, or a condition whose branches all end."""
    if not steps:
        return False
    s = steps[-1]
    return s["kind"] == "end" or (bool(s.get("branches")) and all(ends(b["steps"]) for b in s["branches"]))


def tools(c, m, steps, k, top):
    """Move up, Move down and Remove for the selected step. A move that can't happen stays focusable (aria-disabled)."""
    say, t = dict(m["say"]), steps[k]["t"]

    def b(act, off):
        return (f'<button class="{c}__tool{" " + c + "__tool--remove" if act == "remove" else ""}" type="button" data-act="{act}" aria-label="{esc(say[act].replace("{name}", t))}"'
                + (' aria-disabled="true"' if off else "") + f'>{svg(c, "tico", act)}</button>')
    out = ""
    if steps[k]["kind"] != "end":
        out = b("up", k == 0 or (top and k == 1)) + b("down", k == len(steps) - 1 or steps[k + 1]["kind"] == "end")
    return f'<span class="{c}__tools">{out}{b("remove", False)}</span>'


def branches(c, m, s, p, ind):
    br = s["branches"]
    n = len(br)
    J = [i for i, b in enumerate(br) if not ends(b["steps"])]     # the branches that join the flow again
    a, z = (J[0], J[-1]) if J else (0, n - 1)
    cls = f"{c}__branches" + ("" if J else f" {c}__branches--end") + (f" {c}__branches--cs" if 2 * a >= n - 1 else "") + (f" {c}__branches--ce" if 2 * z <= n - 1 else "")
    h = f'{ind}<ul class="{cls}" role="list" aria-label="{esc(m["branches_of"].replace("{name}", s["t"]))}" style="--_n: {n}; --_a1: {a}; --_b1: {n - 1 - z}">\n'
    for i, b in enumerate(br):
        turn = bool(J) and ((i == a and 2 * a < n - 1) or (i == z and 2 * z > n - 1))
        h += f'{ind}  <li class="{c}__branch' + ("" if i in J else f" {c}__branch--end") + (f" {c}__branch--turn" if turn else "") + '">\n'
        h += f'{ind}    <span class="{c}__label">{esc(b["label"])}</span>\n'
        if m["adds_on"]:
            h += f'{ind}    <button class="{c}__add" type="button" aria-label="{esc(m["add_first"].replace("{label}", b["label"]).replace("{name}", s["t"]))}">{svg(c, "plus", "add")}</button>\n'
        if b["steps"]:
            h += f'{ind}    <ol class="{c}__steps" role="list">\n' + items(c, m, b["steps"], f"{p}-{i + 1}-", ind + "      ", False) + f"\n{ind}    </ol>\n"
        h += f"{ind}  </li>\n"
    return h + f"{ind}</ul>\n"


def items(c, m, steps, path, ind, top):
    out = []
    for k, s in enumerate(steps):
        p, t, kind = f"{path}{k + 1}", s["t"], s["kind"]
        mark, sel = m["marks"].get(t, ""), m["sel"] == t
        fixed = "start" if top and k == 0 else "end" if kind == "end" else ""
        h = f'{ind}<li class="{c}__item"' + (f' data-fixed="{fixed}"' if fixed else "") + ">\n"
        h += f'{ind}  <div class="{c}__step' + (f" {c}__step--{mark}" if mark else "") + f'">{svg(c, "icon", kind)}<span class="{c}__kind">{esc(m["kinds"][kind])}</span>'
        h += f'<a class="{c}__title" href="{esc(m["base"] + p)}"' + (' aria-current="true"' if sel else "") + f">{esc(t)}</a>"
        if m["sums_on"] and s["sum"]:
            h += f'<span class="{c}__sum">{esc(s["sum"])}</span>'
        if mark:
            h += f'<span class="{c}__status {c}__status--{mark}">{svg(c, "sico", mark)}{esc(m["status"][mark])}</span>'
        if sel and not m["nojs"] and fixed != "start":
            h += tools(c, m, steps, k, top)
        h += "</div>\n"
        br = s.get("branches") or []
        if br:
            h += branches(c, m, s, p, ind + "  ")
        if m["adds_on"] and kind != "end" and not (br and all(ends(b["steps"]) for b in br)):
            h += f'{ind}  <button class="{c}__add" type="button" aria-label="{esc(m["add_join" if br else "add_after"].replace("{name}", t))}">{svg(c, "plus", "add")}</button>\n'
        out.append(h + f"{ind}</li>")
    return "\n".join(out)


def render(look, m, uid="flow"):
    """HTML for one look in one state. m is BASE updated with the content, the panel choices, the state and the parts.
    Nothing in the markup has an id."""
    m = {**BASE, **m}
    c = f"flow-{look['id']}"
    a = [f'class="{c}' + (f" {c}--wide" if m["wide"] else "") + (f" {c}--cap" if m["cap"] else "") + ("" if m["on"] else f" {c}--off") + '"']
    if m.get("lang"):
        a.append(f'lang="{m["lang"]}"')
    if m.get("dir"):
        a.append(f'dir="{m["dir"]}"')
    st = "on" if m["on"] else "off"
    head = [f'  <div class="{c}__head"><strong class="{c}__name">{esc(m["name"])}</strong><span class="{c}__state">{svg(c, "sico", st)}{esc(m["states"][st])}</span></div>'] if m["head_on"] else []
    if m["state"] == "loading":
        out = [f'<div {" ".join(a)}>'] + head + [f'  <div class="{c}__scroll" aria-busy="true"><ol class="{c}__steps" role="list" aria-hidden="true">']
        for ws in BONES:
            out.append(f'    <li class="{c}__item"><div class="{c}__step">' + "".join(f'<span class="{c}__bone" style="--_b: {w}px"></span>' for w in ws) + "</div></li>")
        # beside the busy box, never inside it: a busy region silences the live regions it holds
        return "\n".join(out + ["  </ol></div>", f'  <p class="{c}__wait" role="status">{esc(m["loading_text"])}</p>', "</div>"])
    if not m["nojs"]:
        a.append('data-ug="flow"')
        a += [f'data-{k}="{esc(v)}"' for k, v in m["say"]]
    if m["state"] == "empty" or not m["steps"]:
        return "\n".join([f'<div {" ".join(a)}>'] + head + [
            f'  <div class="{c}__scroll"><div class="{c}__none">', f'    <button class="{c}__start" type="button">{svg(c, "plus", "add")}<span>{esc(m["start"])}</span></button>',
            f'    <p class="{c}__empty">{esc(m["empty"])}</p>', "  </div></div>", "</div>"])
    region = f' role="region" aria-label="{esc(m["name"])}"' + (' tabindex="0"' if m["scroll"] or m["cap"] else "")
    out = [f'<div {" ".join(a)}>'] + head + [f'  <div class="{c}__scroll"{region}>', f'    <ol class="{c}__steps" role="list">',
                                           items(c, m, m["steps"], "", "      ", True), "    </ol>", "  </div>"]
    if not m["nojs"]:
        out.append(f'  <p class="{c}__live" role="status"></p>')
    return "\n".join(out + ["</div>"])


def named(html):
    """Loading says so; an empty flow has a start button with words; otherwise the canvas is a named region, every step
    has its kind in words and a title that is a link, every button has a name, every group of branches is named and
    every branch starts with its label, at most one step is the current one, and nothing has an id."""
    if "aria-busy" in html:
        return bool(_re.search(r'</ol></div>\n  <p class="[^"]*__wait" role="status">[^<\s]', html))
    if "__none" in html:
        return bool(_re.search(r'<button class="[^"]*__start" type="button"><svg [^>]*>.*?</svg><span>[^<\s]', html))
    if not _re.search(r'__scroll" role="region" aria-label="[^"\s][^"]*"', html):
        return False
    if len(_re.findall(r'<li class="[^"]*__item"', html)) != len(_re.findall(r'</svg><span class="[^"]*__kind">[^<\s][^<]*</span><a class="[^"]*__title" href="[^"]+"[^>]*>[^<\s]', html)):
        return False
    if len(_re.findall(r"<button\b", html)) != len(_re.findall(r'<button class="[^"]*" type="button"(?: data-act="\w+")? aria-label="[^"\s][^"]*"', html)):
        return False
    if len(_re.findall(r'<ul class="[^"]*__branches', html)) != len(_re.findall(r'__branches[^"]*" role="list" aria-label="[^"\s]', html)):
        return False
    if len(_re.findall(r'<li class="[^"]*__branch[ "]', html)) != len(_re.findall(r'__branch[^"]*">\n\s*<span class="[^"]*__label">[^<\s]', html)):
        return False
    if len(_re.findall(r'__status ', html)) != len(_re.findall(r'__status [^"]*"><svg [^>]*>.*?</svg>[^<\s]', html)):
        return False
    return html.count("aria-current") <= 1 and " id=" not in html


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = ("container-type", "@container (width < 400px)", "@container (width >= 400px)", "overflow: auto", "--cap", "--wide", "__title:hover", "__title:active", "__title:focus-visible", "__scroll:focus-visible",
                'aria-current="true"', 'aria-disabled="true"', "__step--setup", "__step--error", "__step--off", "__step--run", "__status--setup", "__status--error", "__add:hover", "__add:focus-visible",
                "__tool:focus-visible", "__branches::before", "__branches--end", "__branch--end", "--off", "__bone", "__empty", "pointer: coarse", "prefers-reduced-motion", "forced-colors", "@media print")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="selected", name="Selected", m=dict(sel="Notify sales")),
    dict(id="needs-setup", name="Needs setup", m=dict(marks={"Send welcome email": "setup"})),
    dict(id="error", name="Failed", m=dict(marks={"Notify sales": "error"})),
    dict(id="paused", name="Step paused", m=dict(marks={"Add to list": "off"})),
    dict(id="running", name="Running", m=dict(marks={"Send welcome email": "run"})),
    dict(id="empty", name="Empty", m=dict(state="empty")),
    dict(id="loading", name="Loading", m=dict(state="loading")),
]
PARITY_STATES = ("default", "selected", "needs-setup", "paused", "empty", "loading")
# Hover and Focus are drawn on one step: the trigger
FORCE_FIRST = ("__item", "__title", ':first-child:not([class*="__branches"] *)')

LONG = dict(
    name="Route every new enquiry from the contact form to the right team",
    steps=[S("trigger", "A visitor submits the contact form on any page of the site", "Contact form, pricing form and the form in the footer"),
           S("condition", "The plan they chose is Pro or higher", "Checks the plan field, then the company size",
             Br("Yes, Pro or higher", S("action", "Send the long welcome email with the setup guide", "Template: Pro welcome, sent from the account lead")),
             Br("No, anything else", S("action", "Add the address to the weekly newsletter list", "Newsletter · weekly · unsubscribe link included"))),
           S("action", "Tell the sales channel about the new lead", "Channel: New leads, with the form answers")],
    empty="This workflow has no steps yet. A workflow starts with a trigger, so pick what sets it off first.")
DE = dict(
    lang="de", name="Lead-Verteilung", base="/ablauf/lead/schritt-",
    steps=[S("trigger", "Formular abgeschickt", "Kontaktformular · jede Seite"),
           S("condition", "Tarif ist Pro", "Prüft das Feld „Tarif“",
             Br("Ja", S("action", "Begrüßungsmail senden", "Vorlage: Willkommen Pro")),
             Br("Nein", S("action", "Zur Liste hinzufügen", "Newsletter · wöchentlich"))),
           S("action", "Vertrieb benachrichtigen", "Kanal: Neue Leads")],
    kinds=dict(trigger="Auslöser", condition="Bedingung", action="Aktion", delay="Wartezeit", end="Ende"),
    status=dict(setup="Einrichtung fehlt", error="Letzter Lauf fehlgeschlagen", off="Pausiert", run="Läuft"),
    states=dict(on="Aktiv", off="Pausiert"),
    add_after="Schritt nach „{name}“ hinzufügen", add_join="Schritt nach den Zweigen von „{name}“ hinzufügen", add_first="Schritt zum Zweig „{label}“ von „{name}“ hinzufügen", branches_of="Zweige von „{name}“",
    say=[["up", "„{name}“ nach oben verschieben"], ["down", "„{name}“ nach unten verschieben"], ["remove", "„{name}“ entfernen"], ["moved", "„{name}“ ist jetzt Schritt {pos} von {n}"],
         ["stuck", "„{name}“ kann nicht weiter verschoben werden"], ["removed", "„{name}“ entfernt"]],
    start="Auslöser hinzufügen", empty="Ein Ablauf beginnt mit einem Auslöser. Wählen Sie, was ihn startet.", loading_text="Ablauf wird geladen…")
AR = dict(
    lang="ar", dir="rtl", name="توزيع العملاء المحتملين", base="/flows/lead/step-",
    steps=[S("trigger", "تم إرسال النموذج", "نموذج الاتصال · أي صفحة"),
           S("condition", "الخطة احترافية", "يتحقق من حقل الخطة",
             Br("نعم", S("action", "إرسال بريد الترحيب", "القالب: ترحيب احترافي")),
             Br("لا", S("action", "إضافة إلى القائمة", "النشرة · أسبوعية"))),
           S("action", "إبلاغ المبيعات", "القناة: عملاء جدد")],
    kinds=dict(trigger="مشغّل", condition="شرط", action="إجراء", delay="انتظار", end="نهاية"),
    status=dict(setup="يحتاج إلى إعداد", error="فشل في آخر تشغيل", off="متوقف مؤقتًا", run="قيد التشغيل"),
    states=dict(on="يعمل", off="متوقف مؤقتًا"),
    add_after="إضافة خطوة بعد {name}", add_join="إضافة خطوة بعد فروع {name}", add_first="إضافة خطوة إلى فرع {label} من {name}", branches_of="فروع {name}",
    say=[["up", "نقل {name} إلى الأعلى"], ["down", "نقل {name} إلى الأسفل"], ["remove", "إزالة {name}"], ["moved", "تم نقل {name} إلى الخطوة {pos} من {n}"],
         ["stuck", "لا يمكن نقل {name} أكثر"], ["removed", "تمت إزالة {name}"]],
    start="إضافة مشغّل", empty="يبدأ سير العمل بمشغّل. اختر ما يبدؤه.", loading_text="جارٍ تحميل سير العمل…")
CONTENT = [
    dict(id="long", name="Long text", m=LONG),
    dict(id="translated", name="Translated (German)", m=DE),
    dict(id="rtl", name="Right to left (Arabic)", m=AR),
]
THREE = [S("trigger", "Form submitted", "Contact form · any page"),
         S("condition", "Plan", "Checks the plan field",
           Br("Pro", S("action", "Send welcome email", "Template: Pro welcome")),
           Br("Free", S("action", "Add to list", "Newsletter · weekly")),
           Br("Otherwise", S("action", "Ask for the plan", "Email: one question"))),
         S("action", "Notify sales", "Channel: New leads")]
DEEP = [S("trigger", "Form submitted", "Contact form · any page"),
        S("condition", "Plan is Pro", "Checks the plan field",
          Br("Yes", S("condition", "More than 10 seats", "Checks the seats field",
                      Br("Yes", S("action", "Assign an account lead", "Team: Key accounts")),
                      Br("No", S("action", "Send welcome email", "Template: Pro welcome")))),
          Br("No", S("action", "Add to list", "Newsletter · weekly"))),
        S("action", "Notify sales", "Channel: New leads")]
MANY = [S("trigger", "Account created", "Any plan"), S("action", "Send welcome email", "Template: Welcome"), S("delay", "Wait 2 days", "Skips weekends"),
        S("action", "Send setup tips", "Template: First project"), S("delay", "Wait 5 days", "Skips weekends"), S("action", "Ask for feedback", "Survey: 3 questions"),
        S("delay", "Wait 14 days", "Skips weekends"), S("action", "Offer a call", "Calendar: Onboarding")]
KINDS = [S("trigger", "Trial started", "Any plan"), S("delay", "Wait 3 days", "Skips weekends"),
         S("condition", "Has signed in", "In the last 3 days",
           Br("Yes", S("action", "Send tips email", "Template: Next steps")),
           Br("No", S("action", "Send reminder", "Template: Come back"), S("end", "Stop here", "No more steps"))),
         S("action", "Add to digest", "Weekly digest")]
MARKED = {"Plan is Pro": "run", "Send welcome email": "setup", "Add to list": "off", "Notify sales": "error"}

CONTROLS = [
    dict(id="power", name="Workflow", default="on", options=[
        dict(id="on", name="On", m={}), dict(id="off", name="Paused", m=dict(on=False))]),
    dict(id="paths", name="Branches", default="two", options=[
        dict(id="two", name="Two", m={}), dict(id="three", name="Three, scrolls", m=dict(steps=THREE, scroll=True)), dict(id="deep", name="Nested", m=dict(steps=DEEP, scroll=True))]),
]
PARTS = [
    dict(id="head", name="Name and state", on=True, m=dict(head_on=True), off=dict(head_on=False)),
    dict(id="adds", name="Add buttons", on=True, m=dict(adds_on=True), off=dict(adds_on=False)),
    dict(id="sums", name="Setup lines", on=True, m=dict(sums_on=True), off=dict(sums_on=False)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Steps", "kind in words, icon, title and status")
WIDTH_LABEL = "Container width"
ANATOMY_DEMO = dict(sel="Notify sales", marks={"Send welcome email": "setup"})
ANATOMY_BOX = "__step"
ANATOMY_SIDES = {"__name": "left", "__state": "right", "__step": "left", "__kind": "right", "__title": "left", "__sum": "right", "__status": "left", "__add": "right", "__branches": "left", "__label": "right", "__tools": "right"}
ANATOMY_PICK = {"__step": 0, "__kind": 0, "__title": 0, "__sum": 0, "__status": 0, "__add": 0, "__branches": 0, "__label": 0, "__tools": 0}   # one of each, not all of them
JS = dict(file="flow.js", parts=["*"], required=True,
          note="Without the script the whole flow is there to read: every step title is a link and every add button a plain button. Selecting a step, moving and removing it, and the announcements need",
          facts="selects a step (aria-current), adds Move up, Move down and Remove to it, moves a step with Alt+↑ and Alt+↓, returns focus after a remove, announces each change and fires ug:flow-select, ug:flow-move, ug:flow-remove and ug:flow-add")


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel choices, then state, then the parts switched on.
    The page's render-flow.js composes the same way; tools/check.py compares the two."""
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
    """What render-flow.js needs to render exactly as render() does."""
    return dict(base=BASE, bones=BONES, icons=ICONS,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
EDGES = [
    dict(id="nested-lists", title="Lists inside a list", why="A flow drawn on a canvas, or built from boxes placed by a script, is one silent picture to a screen reader. Its steps can't be searched, copied or translated.",
         rule="The flow is one ordered list. A condition holds a named group of branches, and each branch holds its own ordered list. A screen reader says how many steps there are, which branch it is in and how many steps that branch has. The lines are CSS borders, so there is nothing extra to hear.",
         ms=[{}]),
    dict(id="reading-order", title="One reading order", why="Branches sit side by side on screen. If the markup follows the drawing, a reader hears the first step of every branch, then the second, and the logic is lost.",
         rule="The markup goes trigger, then each step in turn. At a condition it goes through the first branch to its end, then the next branch, then on to the step where they join. Tab follows the same order, and so does the stacked list on a phone.",
         ms=[{}]),
    dict(id="kind-not-colour", title="Kind is a word", why="Many builders colour triggers green and conditions orange. That fails for anyone who can't tell the colours apart, and for anyone who has not learned the code.",
         rule="Each step says its kind in words: Trigger, Condition, Action, Delay or End. The icon repeats it and is hidden from screen readers. Every kind uses the same colours, so nothing depends on telling two tints apart.",
         ms=[dict(steps=KINDS)]),
    dict(id="status-not-colour", title="Status is an icon and words", why="A red edge on a card is easy to miss and says nothing to a screen reader. It also does not say what is wrong.",
         rule="A step that needs attention says so in the card: Needs setup, Failed on last run, Paused or Running, each with its own icon. The edge changes too, dashed or coloured, as a second cue. A step with nothing to report shows no status at all.",
         ms=[dict(marks=MARKED)]),
    dict(id="branches", title="Two or three branches", why="Real conditions are not always yes or no. Lines measured by a script break when a label wraps or a branch grows.",
         rule="A condition holds two or three branches, each with a label that is always text. They share the row in equal columns, under one bracket. The bracket is a border, so it stays joined when a branch gets longer. Past three, split the condition in two.",
         ms=[dict(steps=THREE, scroll=True, wide=True)], wide=True),
    dict(id="joins-and-ends", title="Branches that join or end", why="If every branch looks the same at the bottom, nobody can tell whether the flow carries on after it.",
         rule="A branch that joins the flow again runs down to a second bracket, and the flow continues under it. A branch that stops has an End step and its line stops there. The bracket only reaches the branches that join.",
         ms=[dict(steps=KINDS)]),
    dict(id="long-title", title="Long titles and setup lines", why="Real step names are sentences. A fixed card cuts them off, or grows over the line and the next step.",
         rule="A card keeps its width and grows taller. Titles, setup lines and branch labels wrap, anywhere as a last resort. Branches in a row stretch to the tallest one, so the brackets stay level.",
         ms=[LONG]),
    dict(id="many-steps", title="Many steps", why="A flow of twenty steps pushes everything else off the page, and the way back to the top is a long scroll.",
         rule="With --cap the canvas is at most 400px tall and scrolls inside itself. Tab still moves through every step and the canvas follows the focus. Past a dozen steps, think about two flows where one starts the other.",
         ms=[dict(name="Welcome emails", steps=MANY, cap=True)]),
    dict(id="deep-nesting", title="A condition inside a branch", why="Each level of nesting doubles the width. Three levels in, a branch is too narrow to read or the canvas is wider than any screen.",
         rule="A branch can hold a condition of its own. Columns in a row are equal, so the outer branches widen to make room and the canvas scrolls sideways when it must. Keep to two levels. For more, end the branch by starting another workflow.",
         ms=[dict(steps=DEEP, scroll=True, wide=True)], wide=True),
    dict(id="add-button-names", title="Add buttons say where", why="Ten round plus buttons that are all called “Add” are ten identical stops for a screen reader user.",
         rule="Every add button is a real button whose name says where the new step goes: “Add a step after Form submitted”, “Add a step to the Yes branch of Plan is Pro”, “Add a step after the branches of Plan is Pro”. The names are written when the flow is rendered.",
         ms=[{}]),
    dict(id="keyboard-reorder", title="Reordering without a mouse", why="Dragging a card needs a steady hand and a pointer. A builder that only drags can't be used with a keyboard, a switch or a screen reader.",
         rule="On a focused step, Alt+↑ and Alt+↓ move it one place within its list. The selected step also shows Move up and Move down buttons. A polite live region says the result: “Notify sales moved to step 2 of 3”. A move that can't happen says so and nothing changes. The trigger stays first and an End stays last. A step moves within its own list, not into another branch. There is no pointer dragging in this version: a drag needs a pointer and a steady hand, and it can't be copied as HTML and CSS.",
         ms=[dict(sel="Notify sales")]),
    dict(id="focus-return", title="Focus after a remove", why="When the focused step is removed, focus falls to the top of the page and a keyboard user has to find their place again.",
         rule="Remove takes the step out, moves focus to the step before it, or to the condition when the branch is now empty, and announces it: “Send welcome email removed”. The script asks first with a ug:flow-remove event you can cancel, so you can confirm or offer undo.",
         ms=[dict(sel="Send welcome email")]),
    dict(id="scroll-region", title="The canvas scrolls, the page does not", why="Three branches of cards are wider than most columns. If the page scrolls sideways, the rest of the screen goes with it.",
         rule="The canvas is a region named after the workflow. When the flow can be wider or taller than its frame, give the region tabindex=\"0\" so the arrow keys scroll it. A flow that always fits needs no extra Tab stop.",
         ms=[dict(steps=THREE, scroll=True)]),
    dict(id="no-script", title="Without the script", why="If the script is blocked, a builder that draws itself is an empty box, and buttons that do nothing are worse than none.",
         rule="The markup is the whole flow, with its lines. Every title is a link to that step's own page, where it can be edited, and the open one carries aria-current. Move and Remove are made by flow.js, so there is never one that doesn't work. Wire the add buttons to your own step picker, or leave them out.",
         ms=[dict(nojs=True, sel="Notify sales")]),
    dict(id="touch-size", title="Touch targets", why="A plus on a line is a small thing to hit, and it sits between two cards that are also targets.",
         rule="The whole card is the target for its title. Add buttons are 24px, Move and Remove 28px. Where the pointer is coarse, the gap between steps grows so each add button has a 44px target of its own, and Move and Remove are 44px.",
         ms=[dict(sel="Notify sales")]),
    dict(id="translation", title="Longer when translated", why="German titles run long, and a script that says “moved to step 2 of 3” in English breaks the translation.",
         rule="Kinds, statuses, button names and the announcements are all in the markup: the script reads data-moved, data-stuck, data-removed and the rest from the root and fills in the name and the numbers. Words wrap and cards grow.",
         ms=[dict(DE, sel="Vertrieb benachrichtigen", marks={"Begrüßungsmail senden": "setup"})]),
    dict(id="rtl", title="Right to left", why="In Arabic and Hebrew the first branch belongs on the right. Lines drawn with left and right, or as images, stay the wrong way round.",
         rule="Set dir=\"rtl\" and the first branch is on the right. Lines, brackets and the rail on a phone use logical borders and insets, so they turn with the text. Steps still run top to bottom.",
         ms=[dict(AR, sel="إبلاغ المبيعات")]),
    dict(id="narrow", title="Narrow columns", why="Two branches of cards need about 400px. On a phone each card would be 130px wide.",
         rule="The flow asks its container, not the screen. Under 400px the cards fill the width and the line runs down a rail at the start. Branches stack under each other, indented, each still under its label, in the same order as the markup. Nothing scrolls sideways.",
         ms=[dict(width="narrow", sel="Notify sales")]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove fills and shadows, so a tinted status, a coloured edge and a selection ring drawn with a shadow all disappear.",
         rule="Lines, brackets and card edges are borders, so they stay, in the system's text colour. Status is words with an icon, so it stays too. The selected step gets a Highlight outline and focus rings use Highlight.",
         ms=[dict(sel="Notify sales", marks=MARKED)]),
    dict(id="print", title="On paper", why="A flow is often printed or saved as a PDF for a review. A scrolling box prints only what was in view, and browsers drop backgrounds.",
         rule="In print the canvas stops scrolling and shows the whole flow, add buttons and Move and Remove are left out, and a card never breaks across two pages. Cards keep their fill, so the lines still pass behind them.",
         ms=[dict(adds_on=False, marks={"Send welcome email": "setup"})]),
]

SPEC = dict(
    use=["Building an automation that runs top to bottom from one trigger: when this happens, check that, then do these things.",
         "Showing a workflow that already runs, with the state of each step, so someone can check it or fix it."],
    avoid=[("Free diagrams where anything connects to anything, or lines people draw by hand", "a diagram tool or a whiteboard; this one keeps steps in lists"),
           ("Dragging steps around with a pointer", "not in this version: use Move up and Move down, which work with a tap, a click and the keyboard"),
           ("Steps a person works through themselves, one screen at a time", "a stepper"),
           ("Work items that move between stages", "a kanban board"),
           ("A history of what happened and when", "a timeline"),
           ("One subject and its parts, with no order", "a mind map")],
    anatomy=[("Name", "__name", "Optional", "What the workflow is called. The canvas region takes the same name."),
             ("State", "__state", "Optional", "On or Paused, as an icon and a word. A paused workflow also draws its lines dashed. If you leave the state out, say it elsewhere on the page."),
             ("Step", "__step", "Required", "One card in the ordered list. The first is always the trigger."),
             ("Kind", "__kind", "Required", "Trigger, Condition, Action, Delay or End, in words, with an icon."),
             ("Title", "__title", "Required", "What the step does. A link: the whole card is its target, and the selected one carries aria-current."),
             ("Setup line", "__sum", "Optional", "One line about how the step is set up."),
             ("Status", "__status", "Optional", "Needs setup, Failed on last run, Paused or Running: an icon and words."),
             ("Add button", "__add", "Optional", "A round button on the line. Its name says where the new step goes."),
             ("Branches", "__branches", "Optional", "The named group under a condition: two or three branches side by side."),
             ("Branch label", "__label", "Required", "Yes, No, Pro, Otherwise: always text, at the top of its branch."),
             ("Move and Remove", "__tools", "Optional", "Move up, Move down and Remove, on the selected step. Made by the script.")],
    keys=[("Tab / Shift+Tab", "Moves through the flow in reading order: a step's title, then its add button; at a condition, each branch from top to bottom, then the step after them. On the selected step, Move up, Move down and Remove come right after its title."),
          ("Enter", "On a step title: selects the step and shows Move up, Move down and Remove. Without the script it follows the link to the step's page. On a button: presses it."),
          ("Alt+↑ / Alt+↓", "On a step title: moves the step up or down one place within its list. Focus stays on the step and the new position is announced."),
          ("Esc", "On the selected step: clears the selection. Focus stays on the title."),
          ("Space", "On a button: presses it."),
          ("← → ↑ ↓", "With the canvas region focused: scrolls it.")],
    sr=[("The canvas", "“Lead routing, region”, then “list, 3 items”."),
        ("A step", "“Trigger, Form submitted, link”, then “Contact form · any page”."),
        ("The selected step", "“Action, Notify sales, link, current”, then “Move Notify sales up, button”."),
        ("A step with a status", "“Action, Send welcome email, link”, then “Needs setup”."),
        ("A condition", "“Condition, Plan is Pro, link”, then “Branches of Plan is Pro, list, 2 items”, then “Yes” and its list."),
        ("An add button", "“Add a step after Form submitted, button”."),
        ("After a move", "“Notify sales moved to step 2 of 3”, politely. A move that can't happen: “Notify sales cannot move further”."),
        ("After a remove", "“Send welcome email removed”, and focus is on the step before it."),
        ("Loading", "“Loading the workflow…”, politely.")],
    responsive=[("Width", "560px at most, and never wider than its container. With --wide it fills its container up to 880px."),
                ("Under 400px", "Cards fill the width, the line runs down a rail at the start, and branches stack under each other with their labels."),
                ("Wide flows", "Three branches or a nested condition scroll sideways inside the canvas region, never the page."),
                ("Long flows", "With --cap the canvas is at most 400px tall and scrolls inside itself."),
                ("Touch", "Add buttons get a 44px target and more room between steps. Move and Remove are 44px."),
                ("Zoom 200%", "The container gets narrower in CSS pixels, so the flow turns into the stacked list. Nothing is cut off."),
                ("Print", "The whole flow, without add buttons or Move and Remove.")],
    dos=[(dict(steps=[S("trigger", "Form", ""), S("condition", "Check", "", Br("Yes", S("action", "Email", "")), Br("No", S("action", "List", ""))), S("action", "Notify", "")]),
          "Don't name a step after its type. “Email” and “Check” say nothing about what will happen.",
          {}, "Do name a step by what it does, and give it one line about its setup."),
         (dict(steps=DEEP, scroll=True), "Don't nest conditions to cover every case. The canvas gets wide and nobody can follow it.",
          {}, "Do keep one level of branches where you can, and start a second workflow for the rest."),
         (dict(marks={"Send welcome email": "setup"}, sums_on=False, steps=[LEAD[0], dict(LEAD[1], branches=[Br("A", LEAD[1]["branches"][0]["steps"][0]), Br("B", LEAD[1]["branches"][1]["steps"][0])]), LEAD[2]]),
          "Don't label branches A and B, or hide the setup. The reader has to open the condition to learn what each one means.",
          dict(marks={"Send welcome email": "setup"}), "Do label each branch with the answer it stands for: Yes and No, or Pro, Free and Otherwise.")],
)
