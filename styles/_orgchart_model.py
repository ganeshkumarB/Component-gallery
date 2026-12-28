"""Org charts, covered end to end: one anatomy (people as real nested lists, each person a card with a name, a role and
a count of reports), six looks, every state and the edge cases of reporting lines. Rendered by render() here and, in
the browser, by src/assets/js/render-orgchart.js (a line-for-line port; tools/check.py compares the two).

Anatomy:  <div class="org-{look}" [lang] [dir] data-ug="orgchart">
            [<div __head> <h3 __title>Product team</h3> <p __sub>10 people, 1 open role</p> </div>]
            <div __scroll [role="region" aria-label="Product team" tabindex="0"] [aria-busy]>
              <ul __tree role="list" [aria-label="Product team"]>
                <li __node [data-folded]>
                  <div __card[ __card--vacant]>
                    <a __person href="#" [aria-current="true"]>
                      [<span __avatar aria-hidden>AK</span>]
                      <span __who> <span __name id>Asha Kumar</span> <span __role>Head of product</span> </span>
                    </a>
                    [<p __also>Also reports to Tomas Lind</p>]
                    [<span __count>3 reports</span>]
                  </div>
                  [<ul __reports[ __reports--row] role="list" id> <li __node> … </li> </ul>]
                </li>
              </ul>
            </div>
            [<p __load role="status">Loading the chart…</p>]
          </div>
          an empty chart has <div __empty> <p __etitle> <p __etext> <button __button> </div> in place of the list.
role="list" is there because Safari stops calling a list a list when it has no bullets.
An open role is a __person with no link, whose name is the role and whose second line says "Open role".
The markup alone is the whole chart: every branch open, every name a link, every count plain text. orgchart.js turns
each __count beside a __reports list into <button __count __toggle aria-expanded aria-controls> that folds the branch.
The CSS starts from an indented list, which is what a narrow container and paper get; on a screen, from about 440px
of container width, each look lays the same lists out its own way. __reports--row spreads a group side by side;
without it the group hangs under its manager. Every person, team and company here is invented.
"""
import html as _h
import re as _re

# ------------------------------------------------------------------ looks (the skin over the anatomy)
# region: the chart can be wider than its container, so its wrapper is a named region that scrolls and takes focus.
#   Without it the look always fits its container.
# lines: draws connectors in the indented list. bare: the look has no initials.
# root: the look's variables and surface (--_in one level's indent, --_x where the connector runs inside it, --_mid
#   the height at which it meets a card, --_gap the room between cards, --_ln / --_lw / --_lr the connector's colour,
#   width and corner, --_av the initials' size, --_cp / --_cr a card's padding and corner, --_cw a card's width when
#   the chart is spread out, --_sel the selected person's edge, --_max the widest the chart gets).
# rules: its own CSS at any width. chart: its CSS on a screen with room. print: more rules on paper. {c} = the look.
_ON2 = "color-mix(in srgb, var(--fg, #111318) 70%, var(--bg, #ffffff))"   # muted ink that also holds on the second surface
_INV = "color-mix(in srgb, var(--bg, #ffffff) 90%, var(--fg, #111318))"   # muted ink on a solid ink fill
_MONO = 'ui-monospace, "SF Mono", Menlo, monospace'
_THIRD = "calc((100cqi - 36px) / 3)"

# top-down: groups spread side by side, joined by a stem, a bar and a drop per person. Two pseudo-elements per person
# draw it, so a fold, an only child and right-to-left need nothing more
TOP_DOWN = [
    ".{c}__tree, .{c}__reports--row { display: flex; justify-content: center; gap: 0; padding: 0; } .{c}__tree { inline-size: max-content; min-inline-size: 100%; }",
    ".{c}__tree > .{c}__node, .{c}__reports--row > .{c}__node { flex: none; display: flex; flex-direction: column; align-items: center; padding-inline: 4px; }",
    ":is(.{c}__tree, .{c}__reports--row) > .{c}__node > .{c}__card { grid-template: \"person\" \"also\" \"count\" / minmax(0, 1fr); inline-size: var(--_cw); }",
    ".{c}__reports--row { position: relative; margin: 0; } .{c}__reports--row > .{c}__node { padding-block-start: 32px; }",
    ".{c}__reports--row::before { content: \"\"; position: absolute; inset-block-start: 0; inset-inline-start: calc(50% - var(--_lw)); block-size: 16px; border-inline-start: var(--_lw) solid var(--_ln); }",
    ".{c}__reports--row > .{c}__node::before { inset-block-start: 16px; inset-inline-start: 0; inline-size: 50%; block-size: 16px; border-width: 0; border-block-start-width: var(--_lw); border-inline-end-width: var(--_lw); border-radius: 0; }",
    ".{c}__reports--row > .{c}__node:not(:last-child)::after { inset-block: 16px auto; inset-inline-start: 50%; inline-size: 50%; border-inline-start: 0; border-block-start: var(--_lw) solid var(--_ln); }",
    ".{c}__reports--row > .{c}__node:first-child:not(:last-child)::before { display: none; } .{c}__reports--row > .{c}__node:only-child::before { border-block-start-width: 0; }",
    ".{c}__reports--row > .{c}__node:first-child:not(:last-child)::after { box-sizing: border-box; inset-inline-start: calc(50% - var(--_lw)); inline-size: calc(50% + var(--_lw)); block-size: 16px; border-inline-start: var(--_lw) solid var(--_ln); border-start-start-radius: var(--_lr); }",
    ".{c}__reports--row > .{c}__node:last-child:not(:first-child)::before { border-start-end-radius: var(--_lr); }",
    # a group that hangs: the indented list again, as wide as its manager's card
    ".{c}__reports:not(.{c}__reports--row) { --_in: 20px; --_x: 12px; box-sizing: border-box; inline-size: var(--_cw); }",
]

LOOKS = [
    dict(id="hairline", name="Hairline", family="Outlined", region=True, lines=True, bp=440,
         root="--_in: 32px; --_x: 20px; --_mid: 26px; --_av: 24px; --_cp: 4px 8px; --_cw: clamp(132px, " + _THIRD + ", 172px);",
         rules=[".{c}__card { border: 1px solid transparent; transition: border-color .15s; }",
                ".{c}__card:has(> .{c}__person[href]:hover) { border-color: var(--_ln); }"],
         chart=TOP_DOWN + [
             ":is(.{c}__tree, .{c}__reports--row) > .{c}__node > .{c}__card { padding: 0; border-color: var(--_ln); background: var(--_bg); }",
             ":is(.{c}__tree, .{c}__reports--row) > .{c}__node > .{c}__card > .{c}__person { padding: 8px; } :is(.{c}__tree, .{c}__reports--row) > .{c}__node > .{c}__card > .{c}__also { padding: 0 8px 8px; }",
             ":is(.{c}__tree, .{c}__reports--row) > .{c}__node > .{c}__card > .{c}__count { justify-content: space-between; padding: 0 8px; border-block-start: 1px solid var(--line, #e5e7eb); border-radius: 0 0 9px 9px; text-align: start; }",
             ".{c}__reports--row > .{c}__node > .{c}__card--vacant { border-style: dashed; } .{c}__role { font-size: 12px; line-height: 16px; }",
             ".{c}__reports:not(.{c}__reports--row) { --_mid: 17px; } .{c}__reports:not(.{c}__reports--row) .{c}__avatar { display: none; } .{c}__reports:not(.{c}__reports--row) .{c}__also { padding: 0; }",
             # a folded branch leaves the edge of a second card behind its manager
             ":is(.{c}__tree, .{c}__reports--row) > .{c}__node > .{c}__card:has(> .{c}__count[aria-expanded=\"false\"]) { box-shadow: 0 3px 0 -1px var(--_bg), 0 3px 0 0 var(--_ln); }"],
         note="The reference chart: managers in hairline boxes joined from the top down, the count of reports as each box's footer, and their teams hanging below as plain text on a line. A folded branch leaves the edge of a second card behind. A wide chart scrolls inside a named region."),
    dict(id="path", name="Left to right", family="Pill", region=True, lines=True, bp=440,
         root="--_in: 32px; --_x: 20px; --_mid: 20px; --_av: 24px; --_gap: 10px; --_cr: 20px; --_ln: var(--accent, #2f62e8); --_lw: 2px; --_lr: 10px; --_mut: " + _ON2 + "; --_sel: transparent; --_cw: clamp(130px, calc((100cqi - 48px) / 3), 184px);",
         rules=[".{c}__person { align-items: center; padding-block: 1px; padding-inline: 8px 12px; border: 1px solid transparent; border-radius: 20px; background: var(--bg-2, #f4f5f7); transition: border-color .15s; } .{c}__name { line-height: 18px; } .{c}__role { font-size: 12px; line-height: 16px; }",
                ".{c}__person[href]:hover { border-color: var(--_fg); } .{c}__card:has(> .{c}__person) > .{c}__also { padding: 4px 9px 0; }",
                ".{c}__avatar { margin: 0; border-color: transparent; background: var(--bg, #ffffff); } .{c}__card--vacant .{c}__person { border: 1px dashed var(--muted, #666e7b); background: transparent; }",
                ".{c}__person[aria-current=\"true\"] { --_mut: " + _INV + "; background: var(--fg, #111318); color: var(--bg, #ffffff); } .{c}__person[aria-current=\"true\"] .{c}__avatar { background: color-mix(in srgb, var(--bg, #ffffff) 16%, var(--fg, #111318)); color: var(--bg, #ffffff); }"],
         chart=[".{c}__tree, .{c}__reports { justify-items: start; } .{c}__tree { inline-size: max-content; }",
                ".{c}__node { display: flex; align-items: flex-start; } .{c}__card { flex: none; grid-template: \"person\" \"also\" \"count\" / minmax(0, 1fr); inline-size: var(--_cw); }",
                ".{c}__count { justify-content: flex-start; margin-inline-start: 4px; padding-inline: 8px; text-align: start; }",
                ".{c}__reports { --_in: 20px; --_x: 11px; margin: 0; }",
                # the first report sits level with its manager, so its line runs straight across
                ".{c}__reports > .{c}__node:first-child::before { inset-block-start: calc(var(--_mid) - var(--_lw)); inset-inline-start: calc(var(--_in) * -1); inline-size: var(--_in); block-size: var(--_lw); border-inline-start-width: 0; border-radius: 0; }",
                ".{c}__reports > .{c}__node:first-child:not(:last-child)::after { inset-block-start: calc(var(--_mid) - 1px); }"],
         print=".{c}__person, .{c}__person[aria-current=\"true\"] { --_mut: #444444; border-color: #999999; background: none; color: #000000; } .{c}__person[aria-current=\"true\"] { border-color: #000000; } .{c}__person .{c}__avatar, .{c}__person[aria-current=\"true\"] .{c}__avatar { background: none; color: #000000; }",
         forced=".{c}__person { border-color: CanvasText; } .{c}__person[aria-current=\"true\"] { --_mut: CanvasText; background: Canvas; color: CanvasText; }",
         note="The chart turned on its side: people as pills in columns, one per level, joined by a rounded accent line that reads like a transit map. The first report sits level with its manager, so the eye runs straight across. The selected person is a solid pill. Best for a few levels and many people per team."),
    dict(id="teams", name="Team panels", family="Grouped", bp=440,
         root="--_mut: " + _ON2 + "; --_gap: 6px; --_av: 28px; --_cp: 6px 8px; --_cr: 12px; --_avr: 8px;",
         rules=[".{c}__reports { padding: 0; } .{c}__tree > .{c}__node > .{c}__reports { gap: calc(10px * var(--_k)); margin-block-start: calc(12px * var(--_k)); }",
                ".{c}__tree > .{c}__node > .{c}__card { padding: 0; } .{c}__tree > .{c}__node > .{c}__card .{c}__name { font-size: 16px; line-height: 22px; }",
                ".{c}__reports > .{c}__node { padding: 8px; border: 1px solid transparent; border-radius: 16px; background: var(--bg-2, #f4f5f7); }",
                # one surface per level, light on dark and back again
                ".{c}__reports .{c}__reports > .{c}__node { padding: 0; border-radius: 12px; background: var(--bg, #ffffff); } .{c}__reports .{c}__reports > .{c}__node:has(> .{c}__reports) { padding: 6px; }",
                ".{c}__reports .{c}__reports .{c}__reports > .{c}__node { background: var(--bg-2, #f4f5f7); } .{c}__reports .{c}__reports .{c}__reports .{c}__reports > .{c}__node { background: var(--bg, #ffffff); }",
                ".{c}__reports > .{c}__node:has(> .{c}__card--vacant) { border: 1px dashed var(--muted, #666e7b); } .{c}__reports .{c}__role { font-size: 12px; } .{c}__reports .{c}__reports { --_cp: 4px 6px; --_av: 22px; }"],
         chart=[".{c}__tree > .{c}__node > .{c}__reports { grid-template-columns: repeat(auto-fit, minmax(min(100%, 136px), 1fr)); }",
                ".{c}__tree > .{c}__node > .{c}__reports > .{c}__node > .{c}__card { grid-template: \"person\" \"also\" \"count\" / minmax(0, 1fr); } .{c}__tree > .{c}__node > .{c}__reports > .{c}__node > .{c}__card > .{c}__person { flex-direction: column; gap: 8px; } .{c}__tree > .{c}__node > .{c}__reports > .{c}__node > .{c}__card > .{c}__person > .{c}__avatar { margin: 0; } .{c}__tree > .{c}__node > .{c}__reports > .{c}__node > .{c}__card > .{c}__also { padding-inline-start: 0; }",
                ".{c}__tree > .{c}__node > .{c}__reports > .{c}__node > .{c}__card > .{c}__count { justify-content: space-between; margin-inline: -8px; padding-inline: 8px; text-align: start; }",
                # a team with teams of its own takes the whole row
                ".{c}__tree > .{c}__node > .{c}__reports > .{c}__node:has(> .{c}__reports .{c}__reports) { grid-column: 1 / -1; }"],
         print=".{c}__reports > .{c}__node { border-color: #999; background: none; }",
         forced=".{c}__reports > .{c}__node { border-color: CanvasText; }",
         note="No lines at all: a team is a panel with its lead at the top and its people as cards inside, so who belongs where is said by what contains what. The panels share the row and wrap, so nothing ever scrolls sideways. For a team page or an intranet home."),
    dict(id="night", name="Night circles", family="Dark", region=True, lines=True, bp=400,
         root=("--_bg: #14161b; --_fg: #f4f5f7; --_mut: #b6bbc6; --_ln: #757c8a; --_sel: transparent; --_ring: #ffffff; --_in: 36px; --_x: 15px; --_mid: 22px; --_av: 28px; --_lr: 10px; --_cw: clamp(120px, " + _THIRD + ", 172px); "
               "padding: calc(20px * var(--_k)) 20px; border: 1px solid transparent; border-radius: 20px; background: var(--_bg);"),
         rules=[".{c}__avatar { border-color: #8d93a0; color: #f4f5f7; } .{c}__person[href]:hover .{c}__avatar { border-color: #f4f5f7; }",
                ".{c}__person[aria-current=\"true\"] .{c}__avatar { border-color: #f4f5f7; background: #f4f5f7; color: #14161b; } .{c}__person[aria-current=\"true\"] .{c}__name { text-decoration: underline; text-decoration-thickness: 2px; text-underline-offset: 4px; }"],
         chart=TOP_DOWN + [
             ":is(.{c}__tree, .{c}__reports--row) > .{c}__node > .{c}__card { justify-items: center; text-align: center; } :is(.{c}__tree, .{c}__reports--row) > .{c}__node > .{c}__card > .{c}__person { --_av: 44px; flex-direction: column; align-items: center; gap: 8px; padding: 0 4px; }",
             ":is(.{c}__tree, .{c}__reports--row) > .{c}__node > .{c}__card .{c}__avatar { margin: 0; font-size: 14px; } .{c}__reports--row > .{c}__node > .{c}__card > .{c}__also { padding: 4px 4px 0; }",
             ":is(.{c}__tree, .{c}__reports--row) > .{c}__node > .{c}__card > .{c}__count { justify-content: center; padding-inline: 8px; text-align: center; } .{c}__who > .{c}__bone { margin-inline: auto; }",
             # a team without teams of its own is one box under its manager, on one stem
             ".{c}__reports:not(.{c}__reports--row) { position: relative; gap: 4px; margin-block-start: 16px; padding: 8px; border: 1px solid var(--_ln); border-radius: 14px; text-align: center; } .{c}__reports:not(.{c}__reports--row) .{c}__avatar { display: none; } .{c}__reports:not(.{c}__reports--row) .{c}__also { padding: 0; }",
             ".{c}__reports:not(.{c}__reports--row)::before { content: \"\"; position: absolute; inset-block-start: -17px; inset-inline-start: calc(50% - var(--_lw)); block-size: 16px; border-inline-start: var(--_lw) solid var(--_ln); }",
             ".{c}__reports:not(.{c}__reports--row) > .{c}__node::before, .{c}__reports:not(.{c}__reports--row) > .{c}__node:not(:last-child)::after { display: none; }"],
         print=".{c} { border-color: transparent; } .{c}__avatar, .{c}__person[aria-current=\"true\"] .{c}__avatar { border-color: #666666; background: none; color: #000000; }",
         forced=".{c} { border-color: CanvasText; } .{c}__avatar { border-color: CanvasText; color: CanvasText; } .{c}__person[aria-current=\"true\"] .{c}__avatar { background: Highlight; color: HighlightText; }",
         note="Its own dark surface with fixed light inks, so it reads the same on a light or a dark page. The people are the shapes: large initials in circles with names centred below, rounded connectors between them, and each team in one outlined box. For a wall screen, an all-hands slide or a dark product."),
    dict(id="directory", name="Directory", family="Tabular", lines=True, bp=440,
         root="--_in: 24px; --_x: 13px; --_mid: 12px; --_gap: 0px; --_cp: 0 6px; --_cr: 0px; --_av: 16px; font-family: " + _MONO + ";",
         rules=[".{c}__title, .{c}__name { font-size: 13px; } .{c}__role, .{c}__sub { font-size: 12px; }",
                ".{c}__card { border-block-end: 1px solid var(--line, #e5e7eb); } .{c}__tree > .{c}__node > .{c}__card { border-block-end-color: var(--_fg); } .{c}__card--vacant { border-block-end-style: dashed; border-block-end-color: var(--_ln); }",
                ".{c}__avatar { block-size: 20px; margin: 0; border: 0; color: var(--_mut); font-size: 13px; font-weight: 400; } .{c}__card:has(> .{c}__person[href]:hover) { background: color-mix(in srgb, var(--_fg) 6%, transparent); }",
                ".{c}__card:has(> .{c}__person[aria-current=\"true\"]) { outline: 0; box-shadow: inset 0 0 0 2px var(--_fg); }"],
         chart=[".{c}__card { grid-template-columns: minmax(0, 1fr) 152px; } .{c}__reports { --_mid: 18px; }",
                ".{c}__person { min-block-size: 36px; padding-block: 8px; } .{c}__who { display: grid; grid-template-columns: minmax(0, 1fr) 116px; column-gap: 8px; } .{c}__role { line-height: 20px; }",
                ".{c}__count { justify-content: space-between; gap: 6px; padding-inline: 16px 4px; text-align: start; }"],
         forced=".{c}__card { border-color: CanvasText; }",
         note="Monospace rows with a rule under each, the names indented on square connectors while the roles and the counts keep their own columns, so it can be read down as a table. It never scrolls sideways: under 440px the role moves below the name. For an admin console or a people directory."),
    dict(id="masthead", name="Masthead", family="Editorial", bare=True, bp=440,
         root="--_gap: 0px; --_sel: transparent;",
         rules=[".{c}__reports { padding: 0; } .{c}__tree > .{c}__node > .{c}__card .{c}__name { font-size: 30px; line-height: 36px; letter-spacing: -.025em; } .{c}__tree > .{c}__node > .{c}__card .{c}__role { font-size: 15px; line-height: 22px; }",
                ".{c}__tree > .{c}__node > .{c}__reports { margin-block-start: calc(14px * var(--_k)); border-block-start: 2px solid var(--_fg); }",
                ".{c}__tree > .{c}__node > .{c}__reports > .{c}__node { padding-block: calc(14px * var(--_k)); } .{c}__tree > .{c}__node > .{c}__reports > .{c}__node + .{c}__node { border-block-start: 1px solid var(--line, #e5e7eb); }",
                ".{c}__tree > .{c}__node > .{c}__reports > .{c}__node > .{c}__card .{c}__name { font-size: 18px; line-height: 24px; letter-spacing: -.01em; }",
                ".{c}__reports .{c}__reports .{c}__name { font-weight: 500; } .{c}__card--vacant .{c}__name { font-style: italic; }",
                ".{c}__reports .{c}__reports .{c}__reports { margin-inline-start: 1px; padding-inline-start: 14px; border-inline-start: 1px solid var(--_ln); }",
                ".{c}__person[aria-current=\"true\"] .{c}__name { text-decoration: underline; text-decoration-color: var(--accent, #2f62e8); text-decoration-thickness: 3px; text-underline-offset: 5px; }"],
         chart=[".{c}__tree > .{c}__node > .{c}__reports > .{c}__node { display: grid; grid-template-columns: minmax(0, 2fr) minmax(0, 3fr); column-gap: 24px; } .{c}__reports .{c}__reports { margin: 0; }",
                ".{c}__tree > .{c}__node > .{c}__reports > .{c}__node > .{c}__card { align-content: start; grid-template: \"person\" \"also\" \"count\" / minmax(0, 1fr); } .{c}__tree > .{c}__node > .{c}__reports > .{c}__node > .{c}__card > .{c}__count { justify-self: start; margin-inline-start: -8px; padding-inline: 8px; text-align: start; }",
                ":where(.{c}__reports .{c}__reports) .{c}__person { min-block-size: 36px; padding-block: 8px; } .{c}__reports .{c}__reports .{c}__who { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); column-gap: 12px; } .{c}__reports .{c}__reports .{c}__role { line-height: 20px; }"],
         note="Set like the masthead of a magazine: the size of the name says the level, a heavy rule sits under the head of the team, and each lead stands beside the people they lead. No boxes, no lines between people, no initials. For an about page, a handbook or a printed list."),
]
FAMILIES = ["Outlined", "Pill", "Grouped", "Dark", "Tabular", "Editorial"]

FOCUS = "outline: 2px solid var(--_ring); outline-offset: 2px;"
# every look and every pattern starts from these rules; {c} = the block, {root} = the look's own root declarations
BASE_CSS = [
    ".{c} { --_k: var(--density, 1); --_bg: var(--bg, #ffffff); --_fg: var(--fg, #111318); --_mut: var(--muted, #666e7b); --_ln: color-mix(in srgb, var(--fg, #111318) 52%, var(--bg, #ffffff)); --_lw: 1px; --_lr: 0px; "
    "--_sel: var(--_fg); --_ring: var(--accent, #2f62e8); --_in: 28px; --_x: 14px; --_mid: 22px; --_gap: 6px; --_av: 28px; --_avr: 50%; --_cp: 0px; --_cr: 10px; "
    "container-type: inline-size; position: relative; box-sizing: border-box; inline-size: 100%; max-inline-size: var(--_max, none); margin: 0; color: var(--_fg); font-size: 14px; line-height: 20px; text-align: start; {root} }",
    ".{c}__head { display: flex; flex-wrap: wrap; align-items: baseline; gap: 2px 12px; margin: 0 0 calc(14px * var(--_k)); } .{c}__title { margin: 0; color: inherit; font-size: 17px; font-weight: 650; line-height: 24px; letter-spacing: -.01em; overflow-wrap: anywhere; } "
    ".{c}__sub, .{c}__load { margin: 0; color: var(--_mut); font-size: 13px; line-height: 20px; }",
    # the indented list: what a narrow container and paper get
    ".{c}__tree, .{c}__reports { display: grid; grid-template-columns: minmax(0, 1fr); gap: calc(var(--_gap) * var(--_k)); margin: 0; padding: 0; list-style: none; }",
    ".{c}__reports { margin-block-start: calc(var(--_gap) * var(--_k)); padding-inline-start: var(--_in); } .{c}__reports[hidden] { display: none; }",
    ".{c}__node { position: relative; min-inline-size: 0; }",
    ".{c}__card { position: relative; box-sizing: border-box; display: grid; grid-template: \"person count\" \"also also\" / minmax(0, 1fr) fit-content(44%); padding: var(--_cp); border-radius: var(--_cr); }",
    ".{c}__card:has(> .{c}__person[aria-current=\"true\"]) { outline: 2px solid var(--_sel); outline-offset: -1px; }",
    ".{c}__person { grid-area: person; display: flex; align-items: flex-start; gap: 8px; box-sizing: border-box; min-inline-size: 0; min-block-size: 40px; padding-block: 2px; border-radius: 6px; color: inherit; text-decoration: none; }",
    ".{c}__avatar { flex: none; display: grid; place-content: center; box-sizing: border-box; inline-size: var(--_av); block-size: var(--_av); margin-block-start: calc(19px - var(--_av) / 2); border: 1px solid var(--_ln); border-radius: var(--_avr); font-size: 11px; font-weight: 600; line-height: 1; } "
    ".{c}__card--vacant .{c}__avatar { border-style: dashed; }",
    ".{c}__who { flex: 1 1 auto; min-inline-size: 0; max-inline-size: 100%; } .{c}__name, .{c}__role { display: block; overflow-wrap: anywhere; } .{c}__name { font-weight: 600; letter-spacing: -.005em; } .{c}__role { color: var(--_mut); font-size: 13px; line-height: 18px; }",
    # long words in a job title break with a hyphen where the browser knows the language, and anywhere otherwise
    "@supports (hyphenate-limit-chars: 12 4 4) { .{c}__role { hyphens: auto; hyphenate-limit-chars: 12 4 4; } }",
    ".{c}__person[href]:hover .{c}__name { text-decoration: underline; text-underline-offset: 3px; }",
    ".{c}__also { grid-area: also; margin: 0; padding-block-end: 4px; color: var(--_mut); font-size: 12px; line-height: 16px; overflow-wrap: anywhere; } .{c}__card:has(.{c}__avatar) .{c}__also { padding-inline-start: calc(var(--_av) + 8px); }",
    # how many reports: text, or the button the script makes of it
    ".{c}__count { grid-area: count; display: flex; align-items: center; justify-content: flex-end; gap: 8px; box-sizing: border-box; min-block-size: 36px; margin: 0; padding: 0; padding-inline-start: 8px; border: 0; background: transparent; "
    "color: var(--_mut); font: inherit; font-size: 12px; line-height: 16px; text-align: end; font-variant-numeric: tabular-nums; }",
    ".{c}__toggle { padding-inline: 8px; border-radius: 6px; cursor: pointer; transition: background-color .15s, color .15s; }",
    ".{c}__toggle::after { content: \"\"; flex: none; box-sizing: border-box; inline-size: 7px; block-size: 7px; border: solid currentColor; border-width: 0 1.5px 1.5px 0; rotate: 45deg; translate: 0 -2px; transition: rotate .15s, translate .15s; }",
    ".{c}__toggle[aria-expanded=\"true\"]::after { rotate: 225deg; translate: 0 2px; }",
    ".{c}__toggle:hover { background: color-mix(in srgb, var(--_fg) 8%, transparent); color: var(--_fg); }",
    ".{c}__toggle:active { background: color-mix(in srgb, var(--_fg) 14%, transparent); }",
    ".{c}__empty { padding-block: calc(16px * var(--_k)); } .{c}__etitle, .{c}__etext { margin: 0; } .{c}__etitle { font-weight: 600; } .{c}__etext { color: var(--_mut); font-size: 13px; line-height: 20px; }",
    ".{c}__button { min-block-size: 40px; margin: calc(14px * var(--_k)) 0 0; padding: 0 16px; border: 1px solid transparent; border-radius: 8px; background: var(--_fg); color: var(--_bg); font: inherit; font-size: 14px; font-weight: 600; cursor: pointer; transition: background-color .15s; }",
    ".{c}__button:hover { background: color-mix(in srgb, var(--_fg) 84%, var(--_bg)); }",
    ".{c}__button:active { translate: 0 1px; }",
    ".{c}__bone { background: color-mix(in srgb, var(--_fg) 14%, transparent); } .{c}__avatar.{c}__bone { border-color: transparent; } .{c}__who > .{c}__bone { display: block; inline-size: 82%; block-size: 10px; margin-block: 5px; border-radius: 4px; } .{c}__person:has(.{c}__bone), .{c}__who:has(> .{c}__bone) { inline-size: 100%; } .{c}__who > .{c}__bone--b { inline-size: 56%; }",
]
REGION_CSS = [
    ".{c}__scroll { position: relative; box-sizing: border-box; padding: 4px; overflow-x: auto; overscroll-behavior-x: contain; border-radius: 8px; }",
    ".{c}__scroll:focus-visible { " + FOCUS + " }",
]
# connectors of the indented list: an elbow into each person, and the line carried on to the next one
LINE_CSS = [
    ".{c}__reports > .{c}__node::before { content: \"\"; position: absolute; inset-block-start: calc(var(--_gap) * var(--_k) * -1); inset-inline-start: calc(var(--_x) - var(--_in)); box-sizing: border-box; inline-size: calc(var(--_in) - var(--_x)); "
    "block-size: calc(var(--_gap) * var(--_k) + var(--_mid)); border: 0 solid var(--_ln); border-block-end-width: var(--_lw); border-inline-start-width: var(--_lw); border-end-start-radius: var(--_lr); }",
    ".{c}__reports > .{c}__node:not(:last-child)::after { content: \"\"; position: absolute; inset-block: 0 calc(var(--_gap) * var(--_k) * -1); inset-inline-start: calc(var(--_x) - var(--_in)); border-inline-start: var(--_lw) solid var(--_ln); }",
]
# from the fifth level the indent halves, and from the fourth, in a narrow container, the count goes under the name
DEEP_CSS = [
    ".{c}__reports .{c}__reports .{c}__reports .{c}__reports { --_in: 16px; --_x: 8px; }",
    "@container (max-width: 439px) { .{c}__reports .{c}__reports .{c}__reports .{c}__card { grid-template: \"person\" \"also\" \"count\" / minmax(0, 1fr); } .{c}__reports .{c}__reports .{c}__reports .{c}__count { justify-content: flex-start; text-align: start; } }",
]
TAIL_CSS = [
    ".{c}__person:focus-visible, .{c}__toggle:focus-visible, .{c}__button:focus-visible { " + FOCUS + " }",
    "@media (pointer: coarse) { .{c}__person, .{c}__count, .{c}__button { min-block-size: 44px; } }",
    "@media (prefers-reduced-motion: reduce) { .{c}__card, .{c}__person, .{c}__toggle, .{c}__toggle::after, .{c}__button { transition: none; } .{c}__button:active { translate: none; } }",
    "@media print { .{c} { --_bg: #ffffff; --_fg: #000000; --_mut: #444444; --_ln: #666666; max-inline-size: none; padding: 0; background: none; } .{c}__scroll { padding: 0; overflow: visible; } .{c}__reports[hidden] { display: grid; } "
    ".{c}__toggle::after, .{c}__button { display: none; } .{c}__card { break-inside: avoid; } {print} }",
    "@media (forced-colors: active) { .{c} { --_fg: CanvasText; --_bg: Canvas; --_mut: CanvasText; --_ln: CanvasText; --_ring: Highlight; } {forced} .{c}__person[aria-current=\"true\"] { outline: 2px solid Highlight; outline-offset: -2px; } "
    ".{c}__person:focus-visible { outline: 2px solid Highlight; outline-offset: 2px; } .{c}__button { border-color: ButtonText; } .{c}__bone { background: GrayText; } }",
]


def look_css(L):
    c = f"org-{L['id']}"
    lines = BASE_CSS + (REGION_CSS if L.get("region") else []) + (LINE_CSS if L.get("lines") else []) + (DEEP_CSS if L.get("lines") else DEEP_CSS[1:]) + L.get("rules", [])
    if L.get("chart"):
        lines = lines + ["@media screen { @container (min-width: {bp}px) {"] + ["  " + x for x in L["chart"]] + ["} }"]
    pr = L.get("print", "")
    if pr and "{" not in pr.replace("{c}", ""):
        pr = ".{c} { " + pr + " }"
    lines = lines + TAIL_CSS
    return "\n".join(x.replace("{root}", L["root"]).replace("{bp}", str(L.get("bp", 440))).replace("{print}", pr).replace("{forced}", L.get("forced", "")).replace("{c}", c) for x in lines)


# ------------------------------------------------------------------ the content model and its renderer
# A person: id, name, role, kids (their reports), and where they apply: vac (an open role: name is the role's title),
# also (whom else they report to), ini (initials, when the first letters won't do), size (a count written as given,
# for a team that isn't drawn), when (a word after "Open role"), href (an open role with a page of its own).
def _p(pid, name, role="", *kids, **more):
    return dict(id=pid, name=name, role=role, kids=list(kids), **more)


NODES = [
    _p("asha", "Asha Kumar", "Head of product",
       _p("tomas", "Tomas Lind", "Design lead",
          _p("mina", "Mina Park", "Product designer"),
          _p("research", "UX researcher", vac=True)),
       _p("dara", "Dara Obi", "Engineering lead",
          _p("jonas", "Jonas Weil", "Frontend"),
          _p("priya", "Priya Nair", "Backend", also="Tomas Lind"),
          _p("owen", "Owen Blake", "Quality")),
       _p("elif", "Elif Sahin", "Support lead",
          _p("marco", "Marco Silva", "Support agent"),
          _p("ines", "Ines Duarte", "Help writer")))
]
LEADS = ["tomas", "dara", "elif"]
BASE = dict(
    title="Product team", sub="", head_on=True, avatars=True, also_on=False, count_on=True,
    nodes=NODES, fold=[], current="", vacant=[],
    s_reports=[["one", "{n} report"], ["other", "{n} reports"]], s_open=[["one", "{n} open"], ["other", "{n} open"]],
    s_people=[["one", "{n} person"], ["other", "{n} people"]], s_roles=[["one", "{n} open role"], ["other", "{n} open roles"]],
    join=", ", open_role="Open role", also="Also reports to {name}",
    e_title="No one here yet", e_text="Add the first person. Their reports will sit below.", e_button="Add a person",
    s_loading="Loading the chart…", bones=[3, 2],
    state="", nojs=False,
)


def esc(s):
    return _h.escape(str(s))


def plural(n, lang):
    """The plural category of n, as Intl.PluralRules names it (Arabic has six, most languages here two)."""
    if (lang or "")[:2] == "ar":
        if n == 0:
            return "zero"
        if n == 1:
            return "one"
        if n == 2:
            return "two"
        if 3 <= n % 100 <= 10:
            return "few"
        if 11 <= n % 100 <= 99:
            return "many"
        return "other"
    return "one" if n == 1 else "other"


def count(forms, n, lang):
    """The sentence for n: its own plural form, or the last one."""
    form, said = plural(n, lang), forms[-1][1]
    for k, v in forms:
        if k == form:
            said = v
    return said.replace("{n}", str(n))


def initials(n):
    """The first letters of the first and the last word of a name, unless the person brings their own."""
    if n.get("ini"):
        return n["ini"]
    words = str(n["name"]).split(" ")
    return words[0][:1] + (words[-1][:1] if len(words) > 1 else "")


def is_open(n, m):
    return bool(n.get("vac")) or n["id"] in m["vacant"]


def tally(nodes, m):
    """How many people and how many open roles there are in these branches."""
    people = roles = 0
    for n in nodes:
        a, b = tally(n["kids"], m)
        people += a
        roles += b
        if is_open(n, m):
            roles += 1
        else:
            people += 1
    return people, roles


def said(people, roles, a, b, m):
    """“3 reports”, “1 report, 1 open” or “2 open”: a part that is zero is left out."""
    out = []
    if people or not roles:
        out.append(count(a, people, m.get("lang")))
    if roles:
        out.append(count(b, roles, m.get("lang")))
    return m["join"].join(out)


def node(c, look, n, m, uid, depth, pad):
    """One person and their reports, as lines of HTML."""
    kids = n["kids"]
    vac = is_open(n, m)
    name = n["name"]
    role = n["role"]
    if vac:
        name = n["name"] if n.get("vac") else n["role"]
        role = m["open_role"] + (m["join"] + n["when"] if n.get("when") else "")
    href = n.get("href", "") if vac else n.get("href", "#")
    tag = "a" if href else "span"
    a = f'class="{c}__person"' + (f' href="{esc(href)}"' if href else "") + (' aria-current="true"' if n["id"] == m["current"] else "")
    face = f'<span class="{c}__avatar" aria-hidden="true">{"" if vac else esc(initials(n))}</span>' if m["avatars"] and not look.get("bare") else ""
    card = (f'<{tag} {a}>{face}<span class="{c}__who"><span class="{c}__name" id="{uid}-{n["id"]}">{esc(name)}</span> '
            f'<span class="{c}__role">{esc(role)}</span></span></{tag}>')
    if m["also_on"] and n.get("also"):
        card += f'<p class="{c}__also">{esc(str(m["also"]).replace("{name}", n["also"]))}</p>'
    if m["count_on"] and (kids or n.get("size")):
        people = roles = 0
        for k in kids:
            if is_open(k, m):
                roles += 1
            else:
                people += 1
        card += f'<span class="{c}__count">{esc(n["size"] if n.get("size") else said(people, roles, m["s_reports"], m["s_open"], m))}</span>'
    fold = " data-folded" if kids and n["id"] in m["fold"] else ""
    head = f'{pad}<li class="{c}__node"{fold}><div class="{c}__card{" " + c + "__card--vacant" if vac else ""}">{card}</div>'
    if not kids:
        return [head + "</li>"]
    row = any(k["kids"] for k in kids) or (depth == 0 and len(kids) <= 4)
    out = [head, f'{pad}  <ul class="{c}__reports{" " + c + "__reports--row" if row else ""}" role="list" id="{uid}-{n["id"]}-team">']
    for k in kids:
        out += node(c, look, k, m, uid, depth + 1, pad + "    ")
    out.append(f"{pad}  </ul></li>")
    return out


def bones(c, look, m, spread, depth, pad):
    """The loading chart: the same lists with bars in place of words."""
    face = f'<span class="{c}__avatar {c}__bone"></span>' if m["avatars"] and not look.get("bare") else ""
    card = (f'{pad}<li class="{c}__node"><div class="{c}__card"><span class="{c}__person">{face}<span class="{c}__who">'
            f'<span class="{c}__bone"></span><span class="{c}__bone {c}__bone--b"></span></span></span></div>')
    if depth >= len(spread):
        return [card + "</li>"]
    out = [card, f'{pad}  <ul class="{c}__reports{" " + c + "__reports--row" if depth == 0 else ""}" role="list">']
    for _ in range(spread[depth]):
        out += bones(c, look, m, spread, depth + 1, pad + "    ")
    out.append(f"{pad}  </ul></li>")
    return out


def render(look, m, uid="org"):
    """HTML for one look in one state. m is BASE updated with the content, the Branches choice, the state and the
    parts. uid starts every id the markup has (each name and each list of reports): two charts on a page need two."""
    m = {**BASE, **m}
    c = f"org-{look['id']}"
    state = m["state"] or ""
    attrs = [f'class="{c}"']
    if m.get("lang"):
        attrs.append(f'lang="{m["lang"]}"')
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    if not m["nojs"]:
        attrs.append('data-ug="orgchart"')
    out = [f'<div {" ".join(attrs)}>']
    if m["head_on"]:
        people, roles = tally(m["nodes"], m)
        sub = m["sub"] or said(people, roles, m["s_people"], m["s_roles"], m)
        line = "" if state else f'<p class="{c}__sub">{esc(sub)}</p>'
        out.append(f'  <div class="{c}__head"><h3 class="{c}__title">{esc(m["title"])}</h3>{line}</div>')
    if state == "empty":
        out.append(f'  <div class="{c}__empty"><p class="{c}__etitle">{esc(m["e_title"])}</p><p class="{c}__etext">{esc(m["e_text"])}</p>'
                   f'<button class="{c}__button" type="button">{esc(m["e_button"])}</button></div>')
        out.append("</div>")
        return "\n".join(out)
    loading = state == "loading"
    name = f' aria-label="{esc(m["title"])}"'
    region = f' role="region"{name} tabindex="0"' if look.get("region") and not loading else ""
    out.append(f'  <div class="{c}__scroll"{region}{" aria-busy=\"true\"" if loading else ""}>')
    if loading:
        out.append(f'    <ul class="{c}__tree" role="list" aria-hidden="true">')
        out += bones(c, look, m, m["bones"], 0, "      ")
    else:
        out.append(f'    <ul class="{c}__tree" role="list"{"" if look.get("region") else name}>')
        for n in m["nodes"]:
            out += node(c, look, n, m, uid, 0, "      ")
    out.append("    </ul>")
    out.append("  </div>")
    if loading:
        out.append(f'  <p class="{c}__load" role="status">{esc(m["s_loading"])}</p>')
    out.append("</div>")
    return "\n".join(out)


def named(html):
    """The chart is lists, never a tree widget; every person has a name with an id and a second line; every list of
    reports sits in a person's item and has an id; a count is never empty; and at most one person is current."""
    if 'role="tree' in html or 'role="group"' in html:
        return False
    if "__empty" in html:
        return bool(_re.search(r'<button class="[^"]*__button" type="button">[^<\s]', html))
    if 'aria-busy="true"' in html:
        return bool(_re.search(r'role="status">[^<\s]', html)) and "__name" not in html
    people = len(_re.findall(r'class="[^"]*__person"', html))
    if not people or people != len(_re.findall(r'__name" id="[^"]+">[^<\s]', html)) or people != len(_re.findall(r'__role">[^<\s]', html)):
        return False
    if len(_re.findall(r"<li ", html)) != people or len(_re.findall(r'<ul class="[^"]*__reports[^"]*"', html)) != len(_re.findall(r'__reports[^"]*" role="list" id="[^"]+-team"', html)):
        return False
    if len(_re.findall(r'__count">', html)) != len(_re.findall(r'__count">[^<\s]', html)):
        return False
    return html.count("aria-current") <= 1 and 'aria-label="' in html


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = ("__reports[hidden]", "__reports > ", "__card--vacant", 'aria-current="true"', '__toggle[aria-expanded="true"]', "__toggle:hover", "__toggle:active", "__toggle:focus-visible",
                "__person:focus-visible", "[href]:hover", "__also", "__bone", "__empty", "container-type", "@container", "@media screen", "@media print", "pointer: coarse",
                "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="selected", name="Selected", m=dict(current="dara")),
    dict(id="collapsed", name="Folded branch", m=dict(fold=["dara"])),
    dict(id="vacant", name="Open lead role", m=dict(vacant=["tomas"])),
    dict(id="empty", name="Empty", m=dict(state="empty")),
    dict(id="loading", name="Loading", m=dict(state="loading")),
]
PARITY_STATES = ("default", "selected", "collapsed", "vacant", "empty", "loading")
# Hover and Focus are drawn on one person: the one at the top of the chart
FORCE_FIRST = ("__person", "__person", ':not([class*="__reports"] *)')


def _team(t):
    """The sample team in another language: the same shape, with t = the names and roles in order."""
    it = iter(t)

    def go(n):
        x = next(it)
        more = {k: n[k] for k in ("vac",) if k in n}
        if len(x) > 2:
            more["ini"] = x[2]
        if len(x) > 3:
            more["also"] = x[3]
        return dict(id=n["id"], name=x[0], role=x[1], kids=[go(k) for k in n["kids"]], **more)
    return [go(n) for n in NODES]


CONTENT = [
    dict(id="long", name="Long text", m=dict(
        title="Product, design and customer experience", also_on=True,
        nodes=[_p("asha", "Aleksandra Konstantinopolsky", "Head of product, design and customer experience",
                  _p("tomas", "Tomas Lindqvist-Bergström", "Design lead, web and mobile",
                     _p("mina", "Mina Park", "Senior product designer, onboarding"),
                     _p("research", "UX researcher, enterprise accounts", vac=True)),
                  _p("dara", "Oluwadarasimi Obi", "Engineering lead, platform and integrations",
                     _p("jonas", "Jonas Weil", "Frontend"),
                     _p("priya", "Priya Venkataraghavan", "Backend, billing and reporting", also="Tomas Lindqvist-Bergström"),
                     _p("owen", "Owen Blake", "Quality")),
                  _p("elif", "Elif Sahin", "Support lead",
                     _p("marco", "Marco Silva", "Support agent, evenings and weekends"),
                     _p("ines", "Ines Duarte", "Help writer")))])),
    dict(id="translated", name="Translated (German)", m=dict(
        lang="de", title="Produktteam",
        nodes=_team([("Asha Kumar", "Leitung Produkt"), ("Tomas Lind", "Leitung Gestaltung"), ("Mina Park", "Produktgestaltung"), ("Nutzerforschung", ""),
                     ("Dara Obi", "Leitung Entwicklung"), ("Jonas Weil", "Frontend-Entwicklung"), ("Priya Nair", "Backend-Entwicklung", "", "Tomas Lind"), ("Owen Blake", "Qualitätssicherung"),
                     ("Elif Sahin", "Leitung Kundendienst"), ("Marco Silva", "Kundenbetreuung"), ("Ines Duarte", "Hilfetexte")]),
        s_reports=[["one", "{n} Person"], ["other", "{n} Personen"]], s_open=[["one", "{n} offen"], ["other", "{n} offen"]],
        s_people=[["one", "{n} Person"], ["other", "{n} Personen"]], s_roles=[["one", "{n} offene Stelle"], ["other", "{n} offene Stellen"]],
        open_role="Offene Stelle", also="Berichtet auch an {name}",
        e_title="Noch niemand hier", e_text="Fügen Sie die erste Person hinzu. Ihr Team erscheint darunter.", e_button="Person hinzufügen", s_loading="Organigramm wird geladen…")),
    dict(id="rtl", name="Right to left (Arabic)", m=dict(
        lang="ar", dir="rtl", title="فريق المنتج", join="، ",
        nodes=_team([("ليلى حداد", "إدارة المنتج", "ل"), ("سامر نجار", "قيادة التصميم", "س"), ("رنا خوري", "تصميم المنتج", "ر"), ("باحث تجربة المستخدم", ""),
                     ("كريم منصور", "قيادة الهندسة", "ك"), ("هدى صالح", "تطوير الواجهات", "ه"), ("يوسف عمر", "تطوير الخوادم", "ي", "سامر نجار"), ("دينا فارس", "ضمان الجودة", "د"),
                     ("نادر حسن", "قيادة الدعم", "ن"), ("مريم زيد", "دعم العملاء", "م"), ("طارق سعد", "كتابة المساعدة", "ط")]),
        s_reports=[["zero", "لا أحد"], ["one", "شخص واحد"], ["two", "شخصان"], ["few", "{n} أشخاص"], ["many", "{n} شخصًا"], ["other", "{n} شخص"]],
        s_people=[["zero", "لا أحد"], ["one", "شخص واحد"], ["two", "شخصان"], ["few", "{n} أشخاص"], ["many", "{n} شخصًا"], ["other", "{n} شخص"]],
        s_open=[["one", "وظيفة شاغرة"], ["two", "وظيفتان شاغرتان"], ["few", "{n} وظائف شاغرة"], ["many", "{n} وظيفة شاغرة"], ["other", "{n} وظيفة شاغرة"]],
        s_roles=[["one", "وظيفة شاغرة"], ["two", "وظيفتان شاغرتان"], ["few", "{n} وظائف شاغرة"], ["many", "{n} وظيفة شاغرة"], ["other", "{n} وظيفة شاغرة"]],
        open_role="وظيفة شاغرة", also="يتبع أيضًا {name}",
        e_title="لا أحد هنا بعد", e_text="أضف أول شخص، وسيظهر فريقه أسفله.", e_button="إضافة شخص", s_loading="جارٍ تحميل المخطط…")),
]

CONTROLS = [
    dict(id="branches", name="Branches", default="open", options=[
        dict(id="open", name="All open", m={}),
        dict(id="leads", name="Teams folded", m=dict(fold=LEADS))]),
]

PARTS = [
    dict(id="head", name="Title and size", on=True, m=dict(head_on=True), off=dict(head_on=False)),
    dict(id="initials", name="Initials", on=True, m=dict(avatars=True), off=dict(avatars=False)),
    dict(id="second", name="Second manager", m=dict(also_on=True), off=dict(also_on=False)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("People", "nested lists: a name, a role and a count of reports")
WIDTH_LABEL = "Container width"
ANATOMY_DEMO = dict(also_on=True)
ANATOMY_BOX = "__person"
ANATOMY_SIDES = {"__title": "left", "__sub": "right", "__card": "left", "__person": "right", "__name": "right", "__role": "right", "__avatar": "top", "__count": "left", "__reports": "left", "__also": "right"}
ANATOMY_PICK = {"__card": 0, "__person": 1, "__avatar": 0, "__name": 0, "__role": 0, "__count": 2, "__reports": 1, "__also": 0}   # one of each, not all of them
JS = dict(file="orgchart.js", parts=["*"], required=True,
          note="Without the script this is already the whole chart: every branch open, every name a link and every count plain text. Folding a branch needs",
          facts="turns each count of reports into a button that folds and opens the branch, keeps focus on it and the button in place while the chart changes width, and fires ug:toggle")


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the Branches choice, then state, then the parts switched on.
    The page's render-orgchart.js composes the same way; tools/check.py compares the two."""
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
    """What render-orgchart.js needs to render exactly as render() does."""
    return dict(base=BASE, parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"], region=bool(L.get("region")), bare=bool(L.get("bare"))) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
_DE, _AR = CONTENT[1]["m"], CONTENT[2]["m"]
_SMALL = [_p("dara", "Dara Obi", "Engineering lead", _p("jonas", "Jonas Weil", "Frontend"), _p("priya", "Priya Nair", "Backend", also="Tomas Lind"), _p("owen", "Owen Blake", "Quality"))]
MIXED = [_p("asha", "Asha Kumar", "Head of product",
            _p("tomas", "Tomas Lind", "Design lead", _p("mina", "Mina Park", "Product designer"), _p("research", "UX researcher", vac=True)),
            _p("dara", "Dara Obi", "Engineering lead", _p("fe", "Frontend engineer", vac=True), _p("be", "Backend engineer", vac=True)),
            _p("elif", "Elif Sahin", "Support lead"))]
MANY = [_p("asha", "Asha Kumar", "Head of product",
           _p("tomas", "Tomas Lind", "Design lead", _p("mina", "Mina Park", "Product designer")),
           _p("dara", "Dara Obi", "Engineering lead", *[_p(f"e{i}", n, r) for i, (n, r) in enumerate([
               ("Jonas Weil", "Frontend"), ("Priya Nair", "Backend"), ("Owen Blake", "Quality"), ("Sana Aziz", "Frontend"), ("Leo Hartmann", "Backend"), ("Grace Adeyemi", "Data"),
               ("Nils Berg", "Platform"), ("Hana Mori", "Mobile"), ("Rui Costa", "Mobile"), ("Vera Novak", "Security"), ("Amit Shah", "Backend"), ("Zoe Lang", "Frontend")])]),
           _p("elif", "Elif Sahin", "Support lead", _p("marco", "Marco Silva", "Support agent")))]
DEEP = [_p("asha", "Asha Kumar", "Head of product",
           _p("dara", "Dara Obi", "Engineering lead",
              _p("nils", "Nils Berg", "Platform manager",
                 _p("sana", "Sana Aziz", "Services lead",
                    _p("leo", "Leo Hartmann", "Senior engineer",
                       _p("zoe", "Zoe Lang", "Apprentice"), _p("amit", "Amit Shah", "Apprentice"))))))]
WIDE = [_p("runa", "Runa Vale", "Managing director", *[
    _p(f"w{i}", n, r, _p(f"w{i}a", a, b), _p(f"w{i}b", d, e)) for i, (n, r, a, b, d, e) in enumerate([
        ("Asha Kumar", "Product", "Tomas Lind", "Design", "Elif Sahin", "Support"), ("Dara Obi", "Engineering", "Jonas Weil", "Frontend", "Priya Nair", "Backend"),
        ("Paul Renner", "Sales", "Hana Mori", "Accounts", "Rui Costa", "Partners"), ("Grace Adeyemi", "Finance", "Vera Novak", "Payroll", "Amit Shah", "Reporting"),
        ("Leo Hartmann", "People", "Zoe Lang", "Hiring", "Sana Aziz", "Learning")])])]
NAMES = [_p("asha", "Aleksandra Konstantinopolsky-Featherstonehaugh", "Head of product, design and customer experience",
            _p("tomas", "Tomas Lind", "Design lead"),
            _p("dara", "Oluwadarasimi Obi", "Engineering lead, platform and integrations", _p("jonas", "Christopher-Alexander Wolfeschlegel", "Frontend")))]
FACES = [_p("asha", "Asha Kumar", "Head of product", _p("li", "Li", "Design lead"), _p("maria", "Maria de la Cruz", "Engineering lead"), _p("sana", "Sana Aziz", "Support lead"))]
EDGES = [
    dict(id="nested-lists", title="Real nested lists", why="A chart drawn as boxes and lines on a canvas is a picture: a screen reader finds loose names and no hint of who leads whom.",
         rule="Each person is an <li>, and their reports are a <ul> inside it, so the reporting line is the markup: “list with 3 items, nesting level 2”. The lines are CSS and carry nothing the lists don't already say. It is not role=\"tree\": that is for moving through files and folders with arrow keys, and people here are ordinary links.",
         ms=[{}]),
    dict(id="reports-count", title="A count that adds up", why="“4” in a circle could be people, levels or unread messages, and a count that hides a vacancy makes a short team look full.",
         rule="The count is in words and covers direct reports only. Open roles are counted apart: “1 report, 1 open”. A team of nothing but vacancies says “2 open”, and someone with no reports has no count at all. The line beside the title adds up the whole chart the same way.",
         ms=[dict(nodes=MIXED)]),
    dict(id="collapse", title="Folding a branch", why="Four teams on one screen are too many when you came for one, and a branch that vanishes without a trace looks like people who left.",
         rule="With orgchart.js the count is a <button> with aria-expanded that names its list with aria-controls. Folding hides the list and keeps the button, its words and the focus where they were, and the chart scrolls to keep the button under the pointer. The connector to the branch goes with it. To start folded, put data-folded on the person's <li>; a branch that holds the selected person stays open.",
         ms=[dict(fold=["dara", "elif"])]),
    dict(id="keyboard", title="Tab, Enter and Space", why="A chart that answers only to clicks and drags can't be used without a mouse, and arrow keys nobody announced are a puzzle.",
         rule="Tab goes through the names and the counts in reading order: a person, their count, then their reports. Enter follows a name, Enter or Space folds a branch, and a folded branch is skipped. In the looks that scroll, the chart's region is the first stop, so the arrow keys can move it. There are no keys to learn.",
         ms=[{}]),
    dict(id="dotted-line", title="A second manager", why="A dashed line across the chart crosses other lines, means nothing to someone who hasn't seen the key and is silent to a screen reader.",
         rule="The second reporting line is a sentence on the person's own card: “Also reports to Tomas Lind”. The person appears once, under the manager they mainly report to, so nobody is counted twice.",
         ms=[dict(also_on=True)]),
    dict(id="vacancy", title="Open roles", why="A greyed-out box could be someone on leave, someone who left or a role nobody has started hiring for.",
         rule="An open role is named by the job (“UX researcher”) and says “Open role” in words under it. Its edge is dashed as well. It is not a link unless you give it a page of its own, and a vacant lead keeps the team below in place.",
         ms=[dict(vacant=["tomas"])]),
    dict(id="many-reports", title="Many direct reports", why="Twelve people side by side make a chart three screens wide with one name in view.",
         rule="A group whose people have no reports of their own hangs under its manager in one column, however long, so the chart grows down and not across. Only managers sit side by side (__reports--row). Fold the group when the names aren't needed.",
         ms=[dict(nodes=MANY)]),
    dict(id="deep-levels", title="Many levels", why="At a fixed indent the sixth level of a list on a phone has no room left for a name.",
         rule="Spread out, a deep chart grows down, or to the right in Left to right. As a list, each level is indented by the same step until the fifth, where the step halves, and in a narrow container the count moves under the name from the fourth level.",
         ms=[dict(nodes=DEEP)]),
    dict(id="long-name", title="Long names", why="A name cut to “Aleksandra K…” is the one thing on the card people came to read.",
         rule="Names and roles wrap and the card grows; nothing is cut and nothing has a fixed height. A single word longer than the card breaks (overflow-wrap: anywhere). Connectors meet a card at its first line, so they stay joined when a card gets taller.",
         ms=[dict(nodes=NAMES)]),
    dict(id="no-photo", title="No photos", why="Half the photos are missing, two are ten years old, and one broken image makes the whole team look unfinished.",
         rule="Initials stand in for a face: the first letters of the first and last word, or one letter for a single name, and an empty dashed circle for an open role. They are hidden from screen readers, because the name is right beside them, and can be left out altogether.",
         ms=[dict(nodes=FACES), dict(nodes=FACES, avatars=False)]),
    dict(id="scroll-region", title="Wider than its container", why="A chart that spills out makes the whole page scroll sideways, and one shrunk to fit is too small to read.",
         rule="Cards stop shrinking at about 120 to 132px. Past that, Hairline, Left to right and Night circles scroll inside a region with the chart's name, which takes focus and has a ring. orgchart.js starts it on the selected person, or on the top of the chart. The other three looks always fit.",
         ms=[dict(nodes=WIDE)], wide=True),
    dict(id="print", title="On paper", why="A chart in a scrolling box prints only the part that was on screen, and a folded branch is simply missing.",
         rule="An @media print rule sets the chart as the indented list, whatever the width of the page, opens every folded branch, drops the fills and prints in black on white. No card is split across two pages. This is the layout it prints in.",
         ms=[dict(width="narrow")]),
    dict(id="no-script", title="Without the script", why="If the script is blocked or fails, a chart that was built by it is an empty box.",
         rule="The markup is the whole chart: every branch open, even one marked data-folded, every name a link and every count plain text. Nothing looks like a button until the script is there to answer it.",
         ms=[dict(nojs=True, fold=["dara"])]),
    dict(id="touch-size", title="Touch targets", why="A 16px arrow beside a name is a coin toss for a thumb: open the page or fold the branch.",
         rule="The link covers the initials, the name and the role, not the name alone. The count is its own target beside or under it. Both are at least 36px tall. Where the pointer is coarse, at least 44px.",
         ms=[dict(nodes=_SMALL)]),
    dict(id="translation", title="30% longer when translated", why="German job titles are long single words, and “1 report” and “2 reports” need different words in every language.",
         rule="Every word comes from the markup, so the script adds none. Counts are written in full by your server in the right plural form. Titles wrap inside the card. With lang set, a long word breaks with a hyphen where the browser can do it, and breaks anyway where it can't.",
         ms=[_DE]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the first report sits on the right, and lines drawn with left and right end up on the wrong side of the names.",
         rule="Every indent, line and corner is a logical property, so with dir=\"rtl\" the list hangs from the right, Left to right runs from right to left and the connectors stay joined. Nothing else changes.",
         ms=[_AR]),
    dict(id="narrow", title="Narrow containers", why="Three columns of people don't fit a phone or a side panel, and a chart you drag around with a thumb loses its shape.",
         rule="A container query, not a media query: under 440px (400px in Night circles) every look is one indented list with its connectors down the side, the count beside each name. Nothing scrolls sideways there, whatever the screen.",
         ms=[dict(width="narrow")]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove fills and shadows, so a tinted panel, a dark board and a solid selected pill all turn into the same empty box.",
         rule="Connectors, card edges and circles are borders, so they are redrawn in CanvasText. Panels and pills get an edge they don't need otherwise. The selected person and the focus ring use Highlight, one inside the card and one outside.",
         ms=[dict(current="dara")]),
]
for _e in EDGES:
    if _e["id"] not in ("narrow", "print", "touch-size"):
        _e["wide"] = True   # a spread-out chart needs the full width of the page's edge grid

_PAIR = [_p("dara", "Dara Obi", "Engineering lead", _p("jonas", "Jonas Weil", "Frontend"), _p("be", "Backend engineer", vac=True))]
_GHOST = [_p("dara", "Dara Obi", "Engineering lead", _p("jonas", "Jonas Weil", "Frontend"), _p("be", "TBC", "TBC"))]
_SHOUT = [_p("dara", "Dara Obi", "Engineering lead", _p("jonas", "Jonas Weil", "Frontend", size="0"), _p("priya", "Priya Nair", "Backend", size="0"), size="2")]
_TWICE = [_p("asha", "Asha Kumar", "Head of product", _p("tomas", "Tomas Lind", "Design lead", _p("priya2", "Priya Nair", "Backend")), _p("dara", "Dara Obi", "Engineering lead", _p("priya", "Priya Nair", "Backend")))]
_ONCE = [_p("asha", "Asha Kumar", "Head of product", _p("tomas", "Tomas Lind", "Design lead", _p("mina", "Mina Park", "Product designer")), _p("dara", "Dara Obi", "Engineering lead", _p("priya", "Priya Nair", "Backend", also="Tomas Lind")))]
SPEC = dict(
    use=["Who reports to whom, in a team, a department or a small company.",
         "Finding the right person by where they sit: a new joiner, a request for approval, a handover.",
         "Planning a team: the people in place and the roles still open, in one picture."],
    avoid=[("Files and folders, or any hierarchy people move through with arrow keys", "a tree view"),
           ("Finding one person in hundreds by name", "a search field over a table or a list"),
           ("Ideas around a topic, with no one in charge of anyone", "a mind map"),
           ("Steps in an order, or work over time", "a stepper, a timeline or a Gantt chart"),
           ("A whole company of thousands on one page", "one branch at a time, with links up and down")],
    anatomy=[("Title", "__title", "Optional", "The team's name. In the looks that scroll it is the region's name too."),
             ("Size", "__sub", "Optional", "How many people and how many open roles there are in the whole chart."),
             ("Card", "__card", "Required", "One person: the link, the count and, when there is one, the second manager."),
             ("Person", "__person", "Required", "A link to the person's page around the initials, the name and the role. An open role has no link."),
             ("Initials", "__avatar", "Optional", "Stand in for a photo and are hidden from screen readers. An open role has an empty dashed circle."),
             ("Name", "__name", "Required", "In full. For an open role, the job's title."),
             ("Role", "__role", "Required", "What the person does, or “Open role”."),
             ("Count", "__count", "Optional", "Direct reports in words. With orgchart.js it is the button that folds the branch."),
             ("Reports", "__reports", "Optional", "The list inside the person's item. With --row its people sit side by side."),
             ("Second manager", "__also", "Optional", "A dotted-line report, said as a sentence.")],
    keys=[("Tab / Shift+Tab", "Moves through the names and the counts in reading order: a person, their count, their reports. In a look that scrolls, the chart's region comes first. A folded branch is skipped."),
          ("Enter", "On a name: follows the link. On a count: folds the branch, or opens it."),
          ("Space", "On a count: folds the branch, or opens it. Focus stays on the count."),
          ("← →", "On the focused region: scroll a chart that is wider than its container.")],
    sr=[("The chart", "“Product team, region. List with 1 item.”"),
        ("A person", "“Asha Kumar Head of product, link.” Then the count, then “list with 3 items, nesting level 2”."),
        ("A count", "“3 reports Dara Obi, button, expanded.” The person's name is added so the button makes sense in a list of buttons."),
        ("After folding", "“Collapsed.” The button is the same one, so nothing else is said."),
        ("An open role", "“UX researcher Open role.” It is text, not a link."),
        ("A second manager", "“Also reports to Tomas Lind”, read after the person's name and role."),
        ("The selected person", "“Dara Obi Engineering lead, current, link.”"),
        ("Loading", "“Loading the chart…”, once. The bars are hidden.")],
    responsive=[("Width", "The chart fills its container. Spread out, a card is a third of it, between about 120 and 184px."),
                ("Under 440px", "One indented list in every look (400px in Night circles), with the count beside each name. Nothing scrolls sideways."),
                ("Wider than fits", "Hairline, Left to right and Night circles scroll inside a named, focusable region. Team panels wrap; Directory and Masthead always fit."),
                ("Many levels", "In a list the indent halves from the fifth level, and in a narrow container the count drops under the name from the fourth."),
                ("Touch", "Names and counts are at least 44px tall."),
                ("Print", "The indented list with every branch open, black on white."),
                ("Zoom 200%", "The container gets narrower, so the chart turns into the list. Names wrap and cards grow."),
                ("High contrast", "Edges and connectors in CanvasText, the selected person and focus in Highlight.")],
    dos=[(dict(nodes=_SHOUT, head_on=False, nojs=True), "Don't show a bare number, or a zero for people who lead no one.",
          dict(nodes=_SMALL, head_on=False), "Do say what is counted, and only where there is something to count."),
         (dict(nodes=_GHOST, head_on=False), "Don't fill a vacancy with a placeholder that looks like a person.",
          dict(nodes=_PAIR, head_on=False), "Do name the job and say “Open role” in words."),
         (dict(nodes=_TWICE, head_on=False), "Don't draw one person twice to show two managers: the team looks one larger than it is.",
          dict(nodes=_ONCE, head_on=False, also_on=True), "Do draw them once and say the second manager on their card.")],
)
