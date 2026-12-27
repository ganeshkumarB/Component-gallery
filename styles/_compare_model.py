"""Feature comparison tables, covered end to end: one anatomy for plans or products compared feature by feature, six
looks, a highlighted plan, the visitor's current plan, feature groups, footnotes, a sticky header, a sticky first column
and a plan switcher for phones. Rendered by render() here and, in the browser, by src/assets/js/render-compare.js (a
line-for-line port; tools/check.py compares the two).

Anatomy:  <div class="cmp-{look}[ --sticky][ --loading]" [lang] [dir]>
            [<fieldset __switch> <legend __legend>
               <label __pick> <input __radio type="radio" name value="1"> <span>Starter</span> </label> … </fieldset>
             <p __said role="status"> <span>Showing Starter, plan 1 of 3.</span> … </p>]     which plan a phone shows
            [<p __sr role="status">Loading plans…</p>]
            <div __scroll role="region" aria-label tabindex="0">
              <table __table [aria-busy]>
                <caption __caption[ __sr]>
                <colgroup __cols> <col __col> ×(1 + plans) </colgroup>                    the highlighted column's fill
                <thead __head>
                  <tr __plans> <th __corner scope="col"> <th __plan[ --rec][ --current] scope="col"> <span __name> [<span __badge>] </th> … </tr>
                  [<tr __row> <th __feat scope="row">Price</th> <td __cell> <span __num> <span __per> </td> … </tr>]
                  [<tr __row> <th __feat scope="row"> <span __sr>Choose a plan</span> </th>
                     <td __cell> <a __cta[ --primary] href> | <span __now> <svg> You're on this plan </span> </td> … </tr>]
                </thead>
                <tbody __group> ×groups
                  [<tr __grow> <th __ghead scope="rowgroup">Core</th> </tr>]
                  <tr __row> <th __feat scope="row"> <td __cell[ --yes| --no]> text | <svg> <span __word>Included</span>
                     [<sup __ref aria-hidden>1</sup> <span __sr>. Note 1: …</span>] </td> … </tr>
                </tbody>
                [<tfoot __foot> the buttons again </tfoot>]
              </table>
            </div>
            [<ol __notes> <li __note> … </ol>]
          </div>
No script. The plan is marked once, on its column header: :has() fills its <col>, so the column runs unbroken through
the group headings. The same mechanism shows one plan's column on a phone (radios + :has() inside a container query).
"""
import html as _h
import re as _re

SVG = ('<svg aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
       'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>')
ICONS = {"yes": '<path d="m5 12 5 5 9-10"/>', "no": '<path d="M6 12h12"/>'}
_HIDE = "position: absolute; width: 1px; height: 1px; margin: 0; padding: 0; overflow: hidden; clip-path: inset(50%); white-space: nowrap; border: 0;"
MAX_PLANS = 5


def svg(name, size=16):
    return SVG.replace("{s}", str(size)).replace("{p}", ICONS[name])


def _cols(tpl):
    """One selector per plan column: {n} is the cell's place in its row (2 to 6), {v} the plan's number (1 to 5)."""
    return ", ".join(tpl.replace("{n}", str(v + 1)).replace("{v}", str(v)) for v in range(1, MAX_PLANS + 1))


_REC = ".{c}__table:has(.{c}__plan--rec:nth-child({n}))"
_LAST = _REC + " > :last-child > .{c}__row:last-child > :nth-child({n})"

# ------------------------------------------------------------------ looks (the skin over the anatomy)
# vars: the look's private colours and shape on the root (--_bg the table's surface, --_fg ink, --_mut muted ink,
# --_bd row lines and frame, --_bw frame width, --_r frame corner, --_sh frame shadow, --_px / --_py cell padding,
# --_al how values align, --_hov a hovered row's tint, --_hbg / --_hfg the header block, --_hi the highlighted
# column's fill with --_hifg / --_himut / --_hiyes / --_hiring / --_hibd / --_hiw its ink, muted ink, tick, focus
# ring, row lines and weight, --_acc / --_on / --_acch the primary button, --_yes ticks, --_cta the other buttons' edge, --_cr their
# corner, --_ring focus, --_band / --_gbg a group heading's row and cell, --_badge / --_badgefg the Recommended badge, --_sw the switcher's edge).
# extra: further rules, {c} = the look. forced: more rules inside the forced-colors block.
LOOKS = [
    dict(id="classic", name="Classic", family="Classic",
         vars="--_sh: var(--shadow-sm, 0 1px 2px rgba(16, 24, 40, 0.06));",
         extra=[".{c}__plan--rec { --_top: inset 0 3px 0 var(--_acc); }"],
         note="A white card with one hairline per row, accent ticks and small caps for the group headings. The recommended plan's column is tinted from its name to the last row, under an accent bar. The reference comparison for a pricing page."),
    dict(id="words", name="Plain words", family="Document",
         vars=("--_bw: 0px; --_r: 0; --_al: start; --_px: 12px; --_hi: var(--bg, #ffffff); --_hiw: 600; --_cr: 6px; --_acc: var(--fg, #111318); --_on: var(--bg, #ffffff); "
               "--_acch: var(--fg-hover, #2a2d36); --_yes: var(--fg, #111318); --_badge: transparent; --_badgefg: var(--fg, #111318);"),
         extra=[".{c}__word { position: static; width: auto; height: auto; overflow: visible; clip-path: none; white-space: normal; }  .{c}__cell svg { display: none; }",
                ".{c}__corner, .{c}__feat, .{c}__ghead, .{c}__caption { padding-inline-start: 0; }  .{c}__notes { padding-inline-start: 1.2em; }",
                ".{c}__caption { font-size: 20px; line-height: 28px; letter-spacing: -.01em; }",
                ".{c}__head > :last-child > * { border-block-end: 1.5px solid var(--fg, #111318); }",
                ".{c}__plan--rec { --_top: inset 0 2px 0 var(--fg, #111318); }",
                ".{c}__badge { padding: 0; font-size: 11px; letter-spacing: .06em; text-transform: uppercase; }  .{c}__badge--now { box-shadow: none; color: var(--_mut); }",
                ".{c}__ghead { color: var(--_fg); font-size: 14px; letter-spacing: 0; text-transform: none; }  .{c}__bone { margin-inline: 0; }",
                ".{c}__switch { padding: 0; border: 0; border-radius: 0; background: transparent; }  .{c}__pick { border-radius: 0; border-block-end: 2px solid transparent; }",
                ".{c}__pick:has(.{c}__radio:checked) { background: transparent; border-block-end-color: var(--fg, #111318); box-shadow: none; }"],
         note="No frame, no icons and no colour: every cell says Included or Not included in words, set from the start edge like a document. A heavy rule closes the header, and the recommended column is bolder under an ink bar. Docs, terms and plain pricing pages."),
    dict(id="lane", name="Lane", family="Soft",
         vars=("--_bg: var(--bg-2, #f4f5f7); --_bw: 0px; --_bd: transparent; --_r: 16px; --_cr: 999px; --_hi: var(--bg, #ffffff); "
               "--_hov: color-mix(in srgb, var(--fg, #111318) 6%, transparent); --_badge: var(--accent, #2f62e8); --_badgefg: var(--on-accent, #ffffff);"),
         extra=[".{c}__table { border-inline: calc(12px * var(--_k)) solid transparent; border-block-end: calc(12px * var(--_k)) solid transparent; }  .{c}__caption:not(.{c}__sr) { padding-inline: calc((12px + var(--_px)) * var(--_k)); }",
                ".{c}__cell--yes > svg { box-sizing: content-box; padding: 3px; border-radius: 50%; background: var(--_acc); color: var(--_on); }",
                # the lane's round ends: its first and last cells cover the column's fill and draw it again with round corners
                ".{c}__plan--rec { position: relative; z-index: 0; background-color: var(--_bg); }",
                _cols(_LAST) + " { position: relative; z-index: 0; background-color: var(--_bg); }",
                ".{c}__plan--rec::before, " + _cols(_LAST + "::before") + ' { content: ""; position: absolute; inset: 0; z-index: -1; border-radius: 14px 14px 0 0; background: var(--_hi); box-shadow: inset 0 0 0 999px var(--_t); }',
                _cols(_LAST + "::before") + " { border-radius: 0 0 14px 14px; }",
                ".{c}__switch, .{c}__pick { border-radius: 999px; }"],
         note="A soft grey panel with no lines. The recommended plan is a white lane with round ends running down the panel, ticks are filled accent discs and buttons are pills. For a landing page where one plan should stand out."),
    dict(id="spec", name="Spec sheet", family="Tabular",
         vars=("--_r: 10px; --_px: 12px; --_py: 8px; --_cr: 6px; --_band: var(--bg-2, #f4f5f7); --_gbg: var(--bg-2, #f4f5f7); --_yes: var(--fg, #111318); "
               "--_hi: var(--bg, #ffffff); --_hiw: 600; --_badge: transparent; --_badgefg: var(--on-accent, #ffffff);"),
         extra=[".{c}__table { font-size: 13px; }  .{c}__caption { font-size: 15px; }",
                ".{c}__plans > :not(:last-child), .{c}__row > :not(:last-child) { border-inline-end: 1px solid var(--_bd); }",
                ".{c}__head > :not(:last-child) > * { border-block-end-color: var(--_bd); }",
                ".{c}__plan, .{c}__corner { background-color: var(--bg-2, #f4f5f7); }",
                ".{c}__plan--rec { background-color: var(--accent, #2f62e8); color: var(--on-accent, #ffffff); }  .{c}__plan--rec .{c}__badge { padding-inline: 0; }",
                ".{c}__ghead { padding-block: calc(6px * var(--_k)); font-size: 11px; }",
                "@container (max-width: 520px) { .{c}:has(.{c}__switch) :is(.{c}__plan, .{c}__cell) { border-inline-end: 0; } }"],
         note="Every cell ruled, group headings as grey bands and tighter rows at 13px: a matrix to look things up in. The recommended plan is an accent-filled header over a bolder column. Technical comparisons, admin consoles and long feature lists."),
    dict(id="inverted", name="Inverted header", family="Inverted",
         vars="--_r: 16px; --_hbg: var(--fg, #111318); --_hfg: var(--bg, #ffffff);",
         extra=[".{c}__caption { background: var(--fg, #111318); color: var(--bg, #ffffff); }",
                (".{c}__head { --_mut: color-mix(in srgb, var(--bg, #ffffff) 80%, var(--fg, #111318)); --_himut: var(--_mut); --_hifg: var(--bg, #ffffff); --_cta: var(--bg, #ffffff); "
                 "--_ring: var(--bg, #ffffff); --_hiring: var(--bg, #ffffff); --_acc: var(--bg, #ffffff); --_on: var(--fg, #111318); --_acch: color-mix(in srgb, var(--bg, #ffffff) 85%, var(--fg, #111318)); "
                 "--_yes: var(--bg, #ffffff); --_hiyes: var(--bg, #ffffff); --_bd: transparent; --_hibd: transparent; --_badge: transparent; --_badgefg: var(--bg, #ffffff); }"),
                ".{c}__head :is(.{c}__plan, .{c}__corner, .{c}__feat) { background-color: var(--fg, #111318); }",
                ".{c}__head .{c}__badge { box-shadow: inset 0 0 0 1px currentColor; }"],
         note="The title, plan names, prices and buttons sit in one block in the page's colours swapped: dark on a light page, light on a dark one. Fill and ink both come from the tokens, so they flip together. Below it, plain rows and a tinted recommended column."),
    dict(id="brutalist", name="Brutalist", family="Playful",
         vars=("--_bg: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); --_bd: var(--fg, #111318); --_bw: 2px; --_r: 0; --_cr: 0; --_sh: 4px 4px 0 var(--fg, #111318); --_px: 12px; "
               "--_hi: #ffd23f; --_hifg: #111318; --_himut: #3d4048; --_hiyes: #111318; --_hiring: #111318; --_hibd: #111318; --_yes: var(--fg, #111318); --_cta: var(--fg, #111318); "
               "--_acc: #111318; --_on: #ffd23f; --_acch: #2a2d36; --_badge: #111318; --_badgefg: #ffd23f; --_hov: color-mix(in srgb, var(--fg, #111318) 8%, transparent);"),
         extra=['.{c} { font-family: ui-monospace, "SF Mono", Menlo, monospace; }',
                ".{c}__plan, .{c}__corner, .{c}__feat, .{c}__cell { border-block-end-width: 2px; }  .{c}__cta { border-width: 2px; }  .{c}__badge { border-radius: 0; }",
                ".{c}__cell > svg, .{c}__now > svg { stroke-width: 3; }  .{c}__ghead { color: var(--_fg); }",
                ".{c}__switch { border: 2px solid var(--fg, #111318); border-radius: 0; background: var(--_bg); box-shadow: 3px 3px 0 var(--fg, #111318); }  .{c}__pick { border-radius: 0; }",
                ".{c}__pick:has(.{c}__radio:checked) { background: #ffd23f; color: #111318; box-shadow: none; }",
                # a fixed fill with a fixed ink: the yellow is on the cells too, not only on the <col>, so both always sit on one element
                _cols(_REC + " .{c}__row > .{c}__cell:nth-child({n})") + " { background-color: #ffd23f; }"],
         note="Monospace on cream in a 2px frame with a hard shadow and 2px rules; the recommended column is yellow with dark ink in both themes. Loud on purpose: a product with a personality, one table per page."),
]
FAMILIES = ["Classic", "Document", "Soft", "Tabular", "Inverted", "Playful"]

_DEF = ("--_bg: var(--bg, #ffffff); --_fg: var(--fg, #111318); --_mut: var(--muted, #666e7b); --_bd: var(--line, #e5e7eb); --_bw: 1px; --_r: 14px; --_sh: none; "
        "--_px: 16px; --_py: 12px; --_al: center; --_t: transparent; --_hov: color-mix(in srgb, var(--fg, #111318) 5%, transparent); --_hbg: transparent; --_hfg: var(--_fg); "
        "--_hi: color-mix(in srgb, var(--accent, #2f62e8) 7%, var(--bg, #ffffff)); --_hifg: var(--_fg); --_himut: var(--_mut); --_hiyes: var(--_yes); --_hiring: var(--_ring); --_hibd: var(--_bd); --_hiw: 400; "
        "--_acc: var(--accent, #2f62e8); --_on: var(--on-accent, #ffffff); --_acch: color-mix(in srgb, var(--accent, #2f62e8) 86%, var(--fg, #111318)); --_yes: var(--accent, #2f62e8); "
        "--_cta: var(--muted, #666e7b); --_cr: 10px; --_ring: var(--accent, #2f62e8); --_band: transparent; --_gbg: var(--_bg); --_sw: var(--line, #e5e7eb); "
        "--_badge: color-mix(in srgb, var(--accent, #2f62e8) 12%, var(--bg, #ffffff)); --_badgefg: color-mix(in srgb, var(--accent, #2f62e8) 78%, var(--fg, #111318));")


def look_css(L):
    c = f"cmp-{L['id']}"
    lines = [
        ".{c} { --_k: var(--density, 1); " + _DEF + " " + L["vars"] + " container-type: inline-size; display: grid; grid-template-columns: minmax(0, 1fr); gap: calc(12px * var(--_k)); "
        "box-sizing: border-box; width: 760px; max-width: 100%; color: var(--fg, #111318); font-size: 14px; line-height: 20px; text-align: start; }",
        # the plan switcher and its status line: only shown by the container query at the end
        ".{c}__switch, .{c}__said { display: none; }",
        ".{c}__switch { flex-wrap: wrap; gap: 2px; min-width: 0; margin: 0; padding: 3px; border: 1px solid var(--_sw); border-radius: 10px; background: var(--bg-2, #f4f5f7); }",
        ".{c}__pick { position: relative; flex: 1 1 auto; display: inline-flex; align-items: center; justify-content: center; box-sizing: border-box; min-height: 36px; padding: 4px calc(12px * var(--_k)); "
        "border-radius: 8px; color: var(--muted, #666e7b); font-weight: 500; text-align: center; cursor: pointer; transition: background-color .15s, color .15s; }",
        ".{c}__pick:hover { color: var(--fg, #111318); }",
        ".{c}__pick:has(.{c}__radio:checked) { background: var(--bg, #ffffff); color: var(--fg, #111318); font-weight: 600; box-shadow: 0 0 0 1px var(--muted, #666e7b); }",
        ".{c}__pick:has(.{c}__radio:focus-visible) { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }",
        ".{c}__radio { position: absolute; opacity: 0; width: 1px; height: 1px; margin: 0; pointer-events: none; }",
        # the frame: a named, focusable region that scrolls, around a real table with equal plan columns
        ".{c}__scroll { position: relative; overflow-x: auto; border: var(--_bw) solid var(--_bd); border-radius: var(--_r); background: var(--_bg); color: var(--_fg); box-shadow: var(--_sh); }",
        ".{c}__scroll:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }",
        ".{c}--sticky .{c}__scroll { max-block-size: 420px; overflow-y: auto; }",
        ".{c}__table { table-layout: fixed; width: 100%; min-width: 520px; border-collapse: separate; border-spacing: 0; font-variant-numeric: tabular-nums; }",
        ".{c}__table:has(.{c}__plan:nth-child(5)) { min-width: 720px; }  .{c}__table:has(.{c}__plan:nth-child(6)) { min-width: 880px; }",
        ".{c}__caption { padding: calc(20px * var(--_k)) calc(var(--_px) * var(--_k)) calc(8px * var(--_k)); font-size: 17px; font-weight: 650; line-height: 24px; letter-spacing: -.01em; text-align: start; }",
        ".{c}__legend, .{c}__said, .{c}__sr, .{c}__word { " + _HIDE + " }",
        # cells: a hairline under each row; a row's tint (hover) is an inset layer, so it also lies over a filled column
        ".{c}__plan, .{c}__corner, .{c}__feat, .{c}__cell, .{c}__ghead { padding: calc(var(--_py) * var(--_k)) calc(var(--_px) * var(--_k)); border-block-end: 1px solid var(--_bd); "
        "box-shadow: inset 0 0 0 999px var(--_t); font-weight: 400; text-align: var(--_al); vertical-align: middle; overflow-wrap: break-word; }",
        # the first column stays put when the table scrolls sideways, so it needs a fill of its own
        ".{c}__plan, .{c}__corner, .{c}__feat, .{c}__ghead { background-color: var(--_bg); }  .{c}__feat { font-weight: 500; }",
        ".{c}__corner, .{c}__feat, .{c}__ghead { position: sticky; inset-inline-start: 0; z-index: 1; text-align: start; }",
        # the header block: plan names, then a price row and a button row with no lines between them
        ".{c}__head { background-color: var(--_hbg); color: var(--_hfg); }  .{c}__head > :not(:last-child) > * { border-block-end-color: transparent; }",
        ".{c}__plans > * { vertical-align: top; box-shadow: var(--_top, 0 0 #0000), var(--_under, 0 0 #0000); }  .{c}__corner { width: 32%; }",
        ".{c}--sticky .{c}__plans > * { position: sticky; inset-block-start: 0; z-index: 2; --_under: 0 1px 0 var(--_bd); }  .{c}--sticky .{c}__corner { z-index: 3; }",
        ".{c}__name { display: block; font-size: 15px; font-weight: 650; line-height: 22px; letter-spacing: -.01em; }",
        ".{c}__badge { display: inline-block; margin-block-start: 4px; padding: 1px 8px; border-radius: 999px; background: var(--_badge); color: var(--_badgefg); font-size: 12px; font-weight: 600; line-height: 18px; }  "
        ".{c}__badge--now { background: transparent; color: inherit; box-shadow: inset 0 0 0 1px currentColor; }",
        ".{c}__num { display: block; font-size: 24px; font-weight: 650; line-height: 30px; letter-spacing: -.03em; }  .{c}__per { display: block; color: var(--_mut); font-size: 12px; line-height: 16px; }",
        ".{c}__cta { display: flex; align-items: center; justify-content: center; box-sizing: border-box; min-height: 36px; padding: 4px calc(12px * var(--_k)); border: 1px solid var(--_cta); "
        "border-radius: var(--_cr); background: var(--_ctabg, transparent); color: inherit; font-weight: 600; text-align: center; text-decoration: none; transition: background-color .15s, border-color .15s; }",
        ".{c}__cta:hover { background: var(--_ctah, color-mix(in srgb, currentColor 9%, transparent)); }",
        ".{c}__cta:active { background: var(--_ctah, color-mix(in srgb, currentColor 16%, transparent)); translate: 0 1px; }",
        ".{c}__cta--primary { --_ctabg: var(--_acc); --_ctah: var(--_acch); border-color: var(--_acc); color: var(--_on); }",
        ".{c}__cta:focus-visible { outline: 2px solid var(--_ring); outline-offset: 2px; }",
        ".{c}__now { display: inline-flex; align-items: center; gap: 6px; min-height: 36px; font-weight: 500; }  .{c}__now > svg { flex: none; color: var(--_yes); }",
        # feature groups: a <tbody> each, named by a row-group header that sits in the first column only
        ".{c}__grow { background-color: var(--_band); }",
        ".{c}__ghead { padding-block: calc(20px * var(--_k)) calc(6px * var(--_k)); border-block-end-color: transparent; background-color: var(--_gbg); color: var(--_mut); font-size: 12px; font-weight: 600; letter-spacing: .05em; text-transform: uppercase; }",
        ".{c}__group .{c}__row:hover { --_t: var(--_hov); }",
        ".{c}__cell > svg { vertical-align: middle; }  .{c}__cell--yes > svg { color: var(--_yes); }  .{c}__cell--no { color: var(--_mut); }",
        ".{c}__ref { margin-inline-start: 2px; color: var(--_mut); font-size: 11px; line-height: 1; }",
        # the highlighted plan: marked once, on its header. :has() fills its <col> and sets the ink of its cells
        _cols(_REC + " .{c}__col:nth-child({n})") + " { background-color: var(--_hi); }",
        _cols(_REC + " .{c}__row > :nth-child({n})") + " { color: var(--_hifg); font-weight: var(--_hiw); --_mut: var(--_himut); --_yes: var(--_hiyes); --_ring: var(--_hiring); --_bd: var(--_hibd); }",
        ".{c}__plan--rec { background-color: var(--_hi); color: var(--_hifg); }",
        ".{c}__table > :last-child > .{c}__row:last-child > * { border-block-end: 0; }",
        ".{c}__notes { margin: 0; padding-inline-start: calc(var(--_px) * var(--_k) + 1.2em); color: var(--muted, #666e7b); font-size: 12px; line-height: 18px; }",
        # loading: bones in every value cell, hidden from screen readers, with one sentence said instead
        ".{c}__bone { display: block; width: 56%; height: 10px; margin: 5px auto; border-radius: 5px; background: color-mix(in srgb, currentColor 14%, transparent); animation: {c}-wait 1.4s ease-in-out infinite alternate; }",
        "@keyframes {c}-wait { to { opacity: .45; } }",
    ]
    lines += L.get("extra", [])
    lines += [
        # a narrow container: the switcher appears and keeps the feature names and one plan's column
        "@container (max-width: 520px) { .{c}__switch { display: flex; } .{c}__said { display: block; } .{c}__said > span { display: none; } .{c}__scroll { --_px: 10px; } "
        ".{c}:has(.{c}__switch) .{c}__table { min-width: 0; } .{c}:has(.{c}__switch) .{c}__corner { width: 52%; } "
        + _cols('.{c}:has(.{c}__radio[value="{v}"]:checked) :is(.{c}__cols, .{c}__plans, .{c}__row) > :not(:first-child):not(:nth-child({n}))') + " { display: none; } "
        + _cols('.{c}:has(.{c}__radio[value="{v}"]:checked) .{c}__said > :nth-child({v})') + " { display: inline; } "
        # no radio checked (two copies on a page sharing one name): fall back to the first plan, never to every column squeezed
        ".{c}:has(.{c}__switch):not(:has(.{c}__radio:checked)) :is(.{c}__cols, .{c}__plans, .{c}__row) > :nth-child(n + 3) { display: none; } "
        ".{c}:has(.{c}__switch):not(:has(.{c}__radio:checked)) .{c}__said > :first-child { display: inline; } }",
        "@media (pointer: coarse) { .{c}__cta, .{c}__pick, .{c}__now { min-height: 44px; } }",
        "@media (prefers-reduced-motion: reduce) { .{c}__bone { animation: none; } .{c}__cta, .{c}__pick { transition: none; } .{c}__cta:active { translate: none; } }",
        "@media (forced-colors: active) { .{c}__scroll { border: 1px solid CanvasText; } .{c}__plan--rec { border-block-start: 4px solid Highlight; } "
        ".{c}__pick:has(.{c}__radio:checked) { forced-color-adjust: none; background: Highlight; color: HighlightText; } .{c}__cta { border-color: ButtonText; } .{c}__cta--primary { border-width: 3px; } "
        ".{c}__badge { border: 1px solid CanvasText; } .{c}__bone { background: GrayText; } .{c}__cell > svg, .{c}__now > svg { color: CanvasText; } "
        ".{c}__cta:focus-visible, .{c}__scroll:focus-visible, .{c}__pick:has(.{c}__radio:focus-visible) { outline-color: Highlight; } " + L.get("forced", "") + "}",
    ]
    return "\n".join(x.replace("{c}", c) for x in lines)


# ------------------------------------------------------------------ the content model and its renderer
# Every plan, price and feature here is invented. A value is a string as it is, True (included) or False (not
# included); dict(v=…, n=1) hangs note 1 on a cell.
def _p(pid, name, price, per, cta):
    return dict(id=pid, name=name, price=price, per=per, cta=cta)


def _r(name, *vals):
    return dict(name=name, vals=list(vals))


def _g(name, *rows):
    return dict(name=name, rows=list(rows))


ALL = ["starter", "team", "business", "scale", "enterprise"]
PLANS = [
    _p("starter", "Starter", "$0", "per month", "Choose Starter"),
    _p("team", "Team", "$12", "per user per month", "Choose Team"),
    _p("business", "Business", "$24", "per user per month", "Choose Business"),
    _p("scale", "Scale", "$40", "per user per month", "Choose Scale"),
    _p("enterprise", "Enterprise", "Custom", "annual contract", "Contact sales"),
]
GROUPS = [
    _g("Core",
       _r("Projects", "3", "Unlimited", "Unlimited", "Unlimited", "Unlimited"),
       _r("Storage", "5 GB", "100 GB", "1 TB", "5 TB", "Custom"),
       _r("Version history", "7 days", "90 days", "1 year", "Unlimited", "Unlimited")),
    _g("Collaboration",
       _r("Guests", False, "Up to 5", "Unlimited", "Unlimited", "Unlimited"),
       _r("Shared libraries", False, True, True, True, True)),
    _g("Security",
       _r("Two-step sign-in", True, True, True, True, True),
       _r("Single sign-on", False, dict(v="Add-on", n=1), True, True, True),
       _r("Audit log", False, False, True, True, True)),
]
NOTES = ["Single sign-on is billed separately on Team: $4 per user per month."]

BASE = dict(
    plans=PLANS, show=["starter", "team", "business"], groups=GROUPS, notes=NOTES, rec="", current="", shown="",
    caption="Compare plans", corner="Feature", price_label="Price", act_label="Choose a plan",
    rec_label="Recommended", current_label="Current plan", current_text="You're on this plan",
    yes="Included", no="Not included", note_sr=". Note {n}: {text}",
    legend="Plan shown", said="Showing {plan}, plan {i} of {n}.", loading_text="Loading plans…",
    caption_on=True, prices_on=True, actions_on=True, foot_on=False, groups_on=True, notes_on=True, switch_on=True,
    sticky=False, loading=False,
)


def esc(s):
    return _h.escape(str(s))


def fill(tpl, **kw):
    for k, v in kw.items():
        tpl = tpl.replace("{" + k + "}", v)
    return tpl


def _note(v):
    """The note a cell value carries (0 for none)."""
    return int(v.get("n") or 0) if isinstance(v, dict) else 0


def _cell(c, m, v, used):
    """One value cell: text as it is, or an icon with the words; a note marker and its sentence when the cell has one."""
    if m.get("loading"):
        return f'<td class="{c}__cell"><span class="{c}__bone" aria-hidden="true"></span></td>'
    n = _note(v)
    if isinstance(v, dict):
        v = v["v"]
    if v is True:
        mod, inner = f" {c}__cell--yes", svg("yes") + f'<span class="{c}__word">{esc(m["yes"])}</span>'
    elif v is False:
        mod, inner = f" {c}__cell--no", svg("no") + f'<span class="{c}__word">{esc(m["no"])}</span>'
    else:
        mod, inner = "", esc(v)
    if n in used:
        k = str(used.index(n) + 1)
        inner += (f'<sup class="{c}__ref" aria-hidden="true">{k}</sup>'
                  f'<span class="{c}__sr">{esc(fill(m["note_sr"], n=k, text=m["notes"][n - 1]))}</span>')
    return f'<td class="{c}__cell{mod}">{inner}</td>'


def _acts(c, m, plans):
    """The row of buttons: a link per plan, and plain text where the plan is the one they have."""
    cells = ""
    for p in plans:
        if m.get("loading"):
            inner = f'<span class="{c}__bone" aria-hidden="true"></span>'
        elif p["id"] == m.get("current"):
            inner = f'<span class="{c}__now">{svg("yes")}{esc(m["current_text"])}</span>'
        else:
            prim = f" {c}__cta--primary" if p["id"] == m.get("rec") else ""
            inner = f'<a class="{c}__cta{prim}" href="#{p["id"]}">{esc(p["cta"])}</a>'
        cells += f'<td class="{c}__cell">{inner}</td>'
    return f'<tr class="{c}__row"><th class="{c}__feat" scope="row"><span class="{c}__sr">{esc(m["act_label"])}</span></th>{cells}</tr>'


def render(look, m, uid="compare"):
    """HTML for one look in one state. m is BASE updated with the control, state, content and parts."""
    m = {**BASE, **m}
    c = f"cmp-{look['id']}"
    busy = bool(m.get("loading"))
    idx = [i for i, p in enumerate(m["plans"]) if p["id"] in m["show"]][:MAX_PLANS]
    plans = [m["plans"][i] for i in idx]
    ids = [p["id"] for p in plans]
    shown = m.get("shown") or m.get("rec") or ""
    if shown not in ids:
        shown = ids[0]
    groups = m["groups"] if m.get("groups_on") else [dict(name="", rows=[r for g in m["groups"] for r in g["rows"]])]
    # the notes the cells on screen point at, numbered in the order they appear
    used = []
    if m.get("notes_on") and not busy:
        for g in groups:
            for r in g["rows"]:
                for i in idx:
                    n = _note(r["vals"][i])
                    if n and n <= len(m["notes"]) and n not in used:
                        used.append(n)
    mods = (f" {c}--sticky" if m.get("sticky") else "") + (f" {c}--loading" if busy else "")
    attrs = [f'class="{c}{mods}"']
    if m.get("lang"):
        attrs.append(f'lang="{m["lang"]}"')
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    out = [f'<div {" ".join(attrs)}>']
    if m.get("switch_on") and len(plans) > 1:
        out += [f'  <fieldset class="{c}__switch">', f'    <legend class="{c}__legend">{esc(m["legend"])}</legend>']
        said = ""
        for i, p in enumerate(plans):
            ck = " checked" if p["id"] == shown else ""
            out.append(f'    <label class="{c}__pick"><input class="{c}__radio" type="radio" name="{uid}-plan" value="{i + 1}"{ck}><span>{esc(p["name"])}</span></label>')
            said += f'<span>{esc(fill(m["said"], plan=p["name"], i=str(i + 1), n=str(len(plans))))}</span>'
        out += ["  </fieldset>", f'  <p class="{c}__said" role="status">{said}</p>']
    if busy:
        out.append(f'  <p class="{c}__sr" role="status">{esc(m["loading_text"])}</p>')
    out.append(f'  <div class="{c}__scroll" role="region" aria-label="{esc(m["caption"])}" tabindex="0">')
    out.append(f'    <table class="{c}__table"' + (' aria-busy="true"' if busy else "") + ">")
    cap = f"{c}__caption" + ("" if m.get("caption_on") else f" {c}__sr")
    out.append(f'      <caption class="{cap}">{esc(m["caption"])}</caption>')
    out.append(f'      <colgroup class="{c}__cols">' + f'<col class="{c}__col">' * (len(plans) + 1) + "</colgroup>")
    out.append(f'      <thead class="{c}__head">')
    head = f'<th class="{c}__corner" scope="col"><span class="{c}__sr">{esc(m["corner"])}</span></th>'
    for p in plans:
        rec, cur = p["id"] == m.get("rec"), p["id"] == m.get("current")
        cls = f"{c}__plan" + (f" {c}__plan--rec" if rec else "") + (f" {c}__plan--current" if cur else "")
        badge = (f' <span class="{c}__badge">{esc(m["rec_label"])}</span>' if rec else "") + \
                (f' <span class="{c}__badge {c}__badge--now">{esc(m["current_label"])}</span>' if cur else "")
        head += f'<th class="{cls}" scope="col"><span class="{c}__name">{esc(p["name"])}</span>{badge}</th>'
    out.append(f'        <tr class="{c}__plans">{head}</tr>')
    if m.get("prices_on"):
        cells = ""
        for p in plans:
            if busy:
                cells += f'<td class="{c}__cell"><span class="{c}__bone" aria-hidden="true"></span></td>'
            else:
                per = f' <span class="{c}__per">{esc(p["per"])}</span>' if p["per"] else ""
                cells += f'<td class="{c}__cell"><span class="{c}__num">{esc(p["price"])}</span>{per}</td>'
        out.append(f'        <tr class="{c}__row"><th class="{c}__feat" scope="row">{esc(m["price_label"])}</th>{cells}</tr>')
    if m.get("actions_on"):
        out.append("        " + _acts(c, m, plans))
    out.append("      </thead>")
    for g in groups:
        out.append(f'      <tbody class="{c}__group">')
        if g["name"]:
            out.append(f'        <tr class="{c}__grow"><th class="{c}__ghead" scope="rowgroup">{esc(g["name"])}</th></tr>')
        for r in g["rows"]:
            cells = "".join(_cell(c, m, r["vals"][i], used) for i in idx)
            out.append(f'        <tr class="{c}__row"><th class="{c}__feat" scope="row">{esc(r["name"])}</th>{cells}</tr>')
        out.append("      </tbody>")
    if m.get("foot_on") and m.get("actions_on"):
        out += [f'      <tfoot class="{c}__foot">', "        " + _acts(c, m, plans), "      </tfoot>"]
    out += ["    </table>", "  </div>"]
    if used:
        out.append(f'  <ol class="{c}__notes">' + "".join(f'<li class="{c}__note">{esc(m["notes"][n - 1])}</li>' for n in used) + "</ol>")
    out.append("</div>")
    return "\n".join(out)


def _text(s):
    return _re.sub(r"<[^>]+>", "", s).strip()


def named(html):
    """The table has a caption and its region a name; every header and every cell says something in text (a tick
    alone is not text); the switcher has a legend, and a loading table says so."""
    if not _re.search(r'<caption class="[^"]*">[^<\s]', html) or not _re.search(r'role="region" aria-label="[^"]+"', html):
        return False
    if any(not _text(x) for x in _re.findall(r"<th [^>]*>(.*?)</th>", html, flags=_re.S)):
        return False
    if any("__bone" not in x and not _text(x) for x in _re.findall(r"<td [^>]*>(.*?)</td>", html, flags=_re.S)):
        return False
    if "__bone" in html and not _re.search(r'role="status">[^<\s]', html):
        return False
    return "<fieldset" not in html or bool(_re.search(r"<legend [^>]*>[^<\s]", html))


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = (":hover", ":active", "focus-visible", ":checked", ":has(", "__plan--rec", "__cta--primary", "__cell--no", "__col:nth-child", "__ghead", "__notes", "__bone",
                "position: sticky", "inset-inline-start", "--sticky", "table-layout: fixed", "container-type", "@container", "pointer: coarse", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="pressed", name="Pressed", m={}, force="active"),
    dict(id="highlighted", name="Highlighted", m=dict(rec="team")),
    dict(id="current", name="Current plan", m=dict(rec="team", current="starter", shown="starter")),
    dict(id="loading", name="Loading", m=dict(loading=True)),
]
PARITY_STATES = ("default", "highlighted", "current", "loading")

NB = " "
LONG = dict(
    plans=[_p("starter", "Starter for individuals and side projects", "$0", "per month, with no time limit", "Choose Starter"),
           _p("team", "Team (annual option, up to 250 seats)", "$12", "per user per month, billed monthly", "Choose Team and invite colleagues"),
           _p("business", "Business with advanced security", "$24", "per user per month, billed monthly", "Choose Business"),
           PLANS[3], PLANS[4]],
    groups=[_g("Core features in every workspace",
               _r("Projects, including archived ones and templates shared with other workspaces", "3 active, unlimited archived", "Unlimited", "Unlimited", "Unlimited", "Unlimited"),
               _r("Storage for files, attachments and exported reports", "5 GB per workspace", "100 GB per workspace", "1 TB per workspace", "5 TB", "Custom"),
               _r("Version history with restore", "7 days", "90 days", "1 year, then monthly snapshots", "Unlimited", "Unlimited")),
            _g("Collaboration with people outside your organisation",
               _r("Guests who can comment without a paid seat", False, "Up to 5 per project", "Unlimited", "Unlimited", "Unlimited"),
               _r("Shared libraries published across every project", False, True, True, True, True)),
            _g("Security, sign-in and compliance",
               _r("Two-step sign-in with an authenticator app or a security key", True, True, True, True, True),
               _r("Single sign-on with your identity provider (SAML 2.0)", False, dict(v="Add-on", n=1), True, True, True),
               _r("Audit log of every sign-in and permission change", False, False, True, True, True))],
    notes=["Single sign-on is billed separately on Team, at $4 per user per month, and can be added or removed at any time from the billing page."],
)
DE = dict(
    lang="de",
    plans=[_p("starter", "Starter", f"0{NB}€", "pro Monat", "Starter wählen"),
           _p("team", "Team", f"12{NB}€", "pro Nutzer und Monat", "Team wählen"),
           _p("business", "Business", f"24{NB}€", "pro Nutzer und Monat", "Business wählen"),
           _p("scale", "Scale", f"40{NB}€", "pro Nutzer und Monat", "Scale wählen"),
           _p("enterprise", "Enterprise", "Individuell", "Jahresvertrag", "Vertrieb kontaktieren")],
    groups=[_g("Grundfunktionen",
               _r("Projekte", "3", "Unbegrenzt", "Unbegrenzt", "Unbegrenzt", "Unbegrenzt"),
               _r("Speicherplatz", f"5{NB}GB", f"100{NB}GB", f"1{NB}TB", f"5{NB}TB", "Individuell"),
               _r("Versionsverlauf", "7 Tage", "90 Tage", "1 Jahr", "Unbegrenzt", "Unbegrenzt")),
            _g("Zusammenarbeit",
               _r("Gäste", False, "Bis zu 5", "Unbegrenzt", "Unbegrenzt", "Unbegrenzt"),
               _r("Gemeinsame Bibliotheken", False, True, True, True, True)),
            _g("Sicherheit",
               _r("Zwei-Faktor-Anmeldung", True, True, True, True, True),
               _r("Single Sign-on", False, dict(v="Zusatzoption", n=1), True, True, True),
               _r("Audit-Protokoll", False, False, True, True, True))],
    notes=[f"Single Sign-on wird im Tarif Team separat berechnet: 4{NB}€ pro Nutzer und Monat."],
    caption="Tarife vergleichen", corner="Funktion", price_label="Preis", act_label="Tarif wählen",
    rec_label="Empfohlen", current_label="Aktueller Tarif", current_text="Sie nutzen diesen Tarif",
    yes="Enthalten", no="Nicht enthalten", note_sr=". Hinweis {n}: {text}",
    legend="Angezeigter Tarif", said="{plan} wird angezeigt, Tarif {i} von {n}.", loading_text="Tarife werden geladen…",
)
AR = dict(
    lang="ar", dir="rtl",
    plans=[_p("starter", "المبتدئ", "$0", "شهريًا", "اختر المبتدئ"),
           _p("team", "الفريق", "$12", "لكل مستخدم شهريًا", "اختر الفريق"),
           _p("business", "الأعمال", "$24", "لكل مستخدم شهريًا", "اختر الأعمال"),
           _p("scale", "التوسّع", "$40", "لكل مستخدم شهريًا", "اختر التوسّع"),
           _p("enterprise", "المؤسسات", "مخصص", "عقد سنوي", "تواصل مع المبيعات")],
    groups=[_g("الأساسيات",
               _r("المشاريع", "3", "غير محدودة", "غير محدودة", "غير محدودة", "غير محدودة"),
               _r("مساحة التخزين", "5 غيغابايت", "100 غيغابايت", "1 تيرابايت", "5 تيرابايت", "مخصصة"),
               _r("سجل الإصدارات", "7 أيام", "90 يومًا", "سنة واحدة", "غير محدود", "غير محدود")),
            _g("التعاون",
               _r("الضيوف", False, "حتى 5", "بلا حد", "بلا حد", "بلا حد"),
               _r("مكتبات مشتركة", False, True, True, True, True)),
            _g("الأمان",
               _r("التحقق بخطوتين", True, True, True, True, True),
               _r("تسجيل الدخول الموحد", False, dict(v="إضافة مدفوعة", n=1), True, True, True),
               _r("سجل التدقيق", False, False, True, True, True))],
    notes=["تسجيل الدخول الموحد في خطة الفريق إضافة مدفوعة: 4 دولارات لكل مستخدم شهريًا."],
    caption="قارن بين الخطط", corner="الميزة", price_label="السعر", act_label="اختر خطة",
    rec_label="موصى بها", current_label="خطتك الحالية", current_text="أنت مشترك في هذه الخطة",
    yes="متضمن", no="غير متضمن", note_sr=". ملاحظة {n}: {text}",
    legend="الخطة المعروضة", said="تُعرض الآن خطة {plan}، الخطة {i} من {n}.", loading_text="جارٍ تحميل الخطط…",
)

CONTENT = [
    dict(id="long", name="Long text", m=LONG),
    dict(id="translated", name="Translated (German)", m=DE),
    dict(id="rtl", name="Right to left (Arabic)", m=AR),
]

CONTROLS = [
    dict(id="plans", name="Plans", default="three", options=[
        dict(id="two", name="Two", m=dict(show=["team", "business"])),
        dict(id="three", name="Three", m={}),
        dict(id="five", name="Five", m=dict(show=ALL))]),
]

PARTS = [
    dict(id="caption", name="Visible title", on=True, m=dict(caption_on=True), off=dict(caption_on=False)),
    dict(id="prices", name="Price row", on=True, m=dict(prices_on=True), off=dict(prices_on=False)),
    dict(id="actions", name="Buttons", on=True, m=dict(actions_on=True), off=dict(actions_on=False)),
    dict(id="foot", name="Buttons under the table too", m=dict(foot_on=True)),
    dict(id="groups", name="Feature groups", on=True, m=dict(groups_on=True), off=dict(groups_on=False)),
    dict(id="notes", name="Footnotes", on=True, m=dict(notes_on=True), off=dict(notes_on=False)),
    dict(id="sticky", name="Sticky header", m=dict(sticky=True)),
    dict(id="switch", name="Plan switcher on phones", on=True, m=dict(switch_on=True), off=dict(switch_on=False)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Plans and features", "column and row headers")
WIDTH_LABEL = "Container width"
FORCE_FIRST = ("__cell", "__cta", ":nth-child(2)")   # hover, focus and press are shown on one button: the first plan's
ANATOMY_DEMO = dict(rec="team", current="starter")
ANATOMY_BOX = ""
ANATOMY_SIDES = {"__scroll": "right", "__caption": "left", "__plan": "top", "__badge": "right", "__num": "left", "__cta": "right", "__now": "left",
                 "__ghead": "left", "__feat": "left", "__cell": "right", "__ref": "right", "__notes": "left"}
ANATOMY_PICK = {"__plan": 1, "__badge": 1, "__num": 1, "__cta": 0, "__ghead": 1, "__feat": 2, "__cell": 7, "__ref": 0}


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel control, then state, then the parts switched on.
    The page's render-compare.js composes the same way; tools/check.py compares the two."""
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
    """What render-compare.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG, maxPlans=MAX_PLANS,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
EDGES = [
    dict(id="table-semantics", title="A real table", why="A grid of divs looks the same, but a screen reader can't say which plan and which feature a tick belongs to.",
         rule="A <table> with a <caption>, a <th scope=\"col\"> per plan and a <th scope=\"row\"> per feature, so every cell is read with both: “Audit log, Business, Included”. Price and the buttons are rows of their own, which keeps a column's header down to the plan's name.",
         ms=[dict(rec="team")]),
    dict(id="tick-with-text", title="Ticks come with words", why="A tick and a dash are pictures. A screen reader skips them, and a dash can mean no, not yet or not applicable.",
         rule="The icon is hidden from screen readers and the cell holds the words Included or Not included: visually hidden in the icon looks, shown in Plain words. The two icons differ in shape, so colour never carries it alone.",
         ms=[dict(rec="team", show=["starter", "team"])]),
    dict(id="sticky-header", title="Plan names that stay", why="Twenty rows down, nobody remembers which column is which plan.",
         rule="With --sticky the region gets a maximum height and the row of plan names sticks to its top. Only that row sticks, so it never covers more than a line or two of a small screen; the buttons can be repeated under the last row.",
         ms=[dict(rec="team", sticky=True, foot_on=True)]),
    dict(id="sticky-first-column", title="Feature names that stay", why="When the plans don't fit, the table scrolls sideways and the feature names leave the screen. A tick then belongs to nothing.",
         rule="The first column sticks to the start edge (inset-inline-start: 0, so it mirrors in right-to-left) on a fill of its own. The scrolling box is a named region with tabindex=\"0\", so the arrow keys scroll it. Here the switcher is left out, so a narrow table scrolls instead.",
         ms=[dict(rec="team", switch_on=False, width="narrow")]),
    dict(id="groups", title="Feature groups", why="A flat list of thirty features can't be scanned, and a bold row that only looks like a heading is read as one more feature.",
         rule="Each group is its own <tbody> and starts with a <th scope=\"rowgroup\">, so the heading belongs to its rows. The heading sits in the first column only: the highlighted column runs through it unbroken, and it still fits when a phone shows one plan.",
         ms=[dict(rec="business")]),
    dict(id="plan-switcher", title="One plan at a time on a phone", why="Three plan columns don't fit in 320px, and a table that scrolls sideways hides the plan being compared.",
         rule="Under 520px of container width a row of native radios appears: one tab stop, arrow keys. :has() keeps the feature names and the chosen plan's column and hides the others, so nothing scrolls sideways. It starts on the recommended plan.",
         ms=[dict(rec="team", width="narrow")]),
    dict(id="partial-value", title="Partly included", why="A tick for a feature that is capped or paid for separately overstates the plan, and a dash understates it.",
         rule="Write the limit in the cell (Up to 5, 90 days, Add-on) instead of an icon. A tick means included with no condition.",
         ms=[dict(rec="team", show=["starter", "team"], notes_on=False)]),
    dict(id="footnotes", title="Conditions as footnotes", why="An asterisk linked by id breaks when the table is pasted twice into one page, and a marker alone tells a screen reader nothing.",
         rule="The marker is a number hidden from screen readers, and the same cell carries the note's sentence as hidden text, so it is read in place: “Add-on. Note 1: …”. The notes follow the table as an ordered list the browser numbers, and only notes for the plans shown are listed. No ids.",
         ms=[dict(rec="team")]),
    dict(id="many-plans", title="Four or five plans", why="Each plan added narrows every column until prices and buttons wrap into a ragged block.",
         rule="Plan columns keep equal widths (table-layout: fixed) and the table's minimum width grows with the number of plans; past the container it scrolls sideways with the feature names pinned. On a phone the switcher wraps onto a second line. The CSS covers up to five plans.",
         ms=[dict(rec="business", show=ALL)]),
    dict(id="long-feature", title="Long feature names and values", why="Real feature names run to a sentence, and a cell that clips them hides what a plan includes.",
         rule="Names, values and buttons wrap inside their column and the row grows; the columns keep their widths because the layout is fixed. Nothing is cut off with an ellipsis.",
         ms=[dict(LONG, rec="team")]),
    dict(id="announce", title="Says which plan is shown", why="On a phone the switcher swaps a whole column. Without a word, a screen-reader user hears the radio change and has no idea the table did.",
         rule="One visually hidden role=\"status\" line holds a sentence per plan and CSS shows the chosen one, so each switch is said once: “Showing Business, plan 3 of 3.” While the table is wide the line is display: none, so nothing is said. A loading table says so once, the same way.",
         ms=[dict(rec="team", shown="business", width="narrow")]),
    dict(id="translation", title="30% longer when translated", why="German runs 30 to 40% longer: plan buttons, “Not included” and feature names all grow.",
         rule="Nothing has a fixed height or a nowrap: headers, values and buttons wrap, and the words for the icons, the status sentences and the notes are translated with the rest. Set lang on the wrapper.",
         ms=[dict(DE, rec="team")]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the feature names sit on the right and the table scrolls the other way, so a column pinned with left ends up over the values.",
         rule="The table follows dir=\"rtl\" on its own; the sticky column, the note marker and every padding use logical properties, so the pinned column moves to the right edge with nothing else to change.",
         ms=[dict(AR, rec="team")]),
    dict(id="narrow", title="Narrow containers", why="A comparison often sits in a settings page or a side panel, not across a full page.",
         rule="The switch is a container query, not a media query: the table changes when its own box is under 520px, wherever it sits. From 320px to 390px the feature names take 52% of the width and the chosen plan the rest; buttons wrap their text and are 44px tall on touch screens.",
         ms=[dict(rec="team", current="starter", shown="starter", width="narrow")]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove fills, so a tinted column and a filled button look like every other.",
         rule="Under forced-colors: active the frame draws a CanvasText edge, the recommended plan's header a 4px Highlight bar, its button a 3px edge and the chosen plan in the switcher a Highlight fill; ticks use CanvasText and focus rings Highlight. Recommended and Current plan are always words.",
         ms=[dict(rec="team", current="starter")]),
]
for _e in EDGES:
    if not any(x.get("width") for x in _e["ms"]):
        _e["wide"] = True   # a table needs the full width of the page's edge grid; the phone cases keep a narrow box

SPEC = dict(
    use=["Comparing two to five plans or products feature by feature, under the pricing cards or on a page of its own.",
         "An upgrade screen inside a product: the plan people have beside the one they are considering.",
         "A long list of features in groups, where people come to look up one row."],
    avoid=[("Choosing a plan at a glance, with a price and a few key features each", "pricing cards, with a link to the comparison"),
           ("Rows of records with sorting, selection and row actions", "a table"),
           ("Who may do what, with boxes to tick", "a permissions matrix"),
           ("The details of one product", "a description list"),
           ("More than five plans or products at once", "let people pick which ones to compare first")],
    anatomy=[("Wrapper", "", "Required", "Holds the switcher, the table and the notes; a container, so the table answers to the space it gets."),
             ("Plan switcher", "__switch", "Optional", "A <fieldset> of native radios, one per plan, shown only when the container is under 520px."),
             ("Status line", "__said", "Optional", "role=\"status\", visually hidden: one sentence per plan, and CSS shows the chosen one."),
             ("Scrolling region", "__scroll", "Required", "A named region with tabindex=\"0\" around the table; it scrolls sideways when the plans don't fit."),
             ("Caption", "__caption", "Required", "The table's name. It can be visually hidden when a heading above already says it."),
             ("Plan header", "__plan", "Required", "A <th scope=\"col\"> with the plan's name and nothing else, so it stays short when read with every cell."),
             ("Badge", "__badge", "Optional", "Recommended or Current plan, in words, in the plan's header."),
             ("Price", "__num", "Optional", "A row of its own under the names: the amount and its period."),
             ("Button", "__cta", "Optional", "A link per plan in a row of its own; the highlighted plan's is filled."),
             ("Current plan", "__now", "Optional", "Text where the button would be: nothing to press, so no dead button."),
             ("Group heading", "__ghead", "Optional", "A <th scope=\"rowgroup\"> at the top of its <tbody>."),
             ("Feature", "__feat", "Required", "A <th scope=\"row\">; the column sticks to the start edge."),
             ("Value", "__cell", "Required", "Text as it is, or an icon with the words Included or Not included."),
             ("Note marker", "__ref", "Optional", "A superscript number, hidden from screen readers; the cell carries the note's sentence as hidden text."),
             ("Notes", "__notes", "Optional", "An ordered list under the table, one item per marker.")],
    keys=[("Tab / Shift+Tab", "Moves to the plan switcher when it is shown (one stop: the chosen plan), then the scrolling region, then each plan's button in column order. Headers and cells are not stops."),
          ("← →", "In the switcher: chooses the previous or next plan and shows its column; swapped in right-to-left. On the focused region: scrolls it sideways."),
          ("↑ ↓", "In the switcher: the same as ← and →. On the focused region with a sticky header: scrolls the rows."),
          ("Enter", "On a plan's button: follows it. The current plan has text, not a button, so there is nothing to skip.")],
    sr=[("Region and table", "“Compare plans, region.” Then: “Compare plans, table, 4 columns.”"),
        ("Cell", "“Audit log, Business, Included.” Along a row only the plan's name changes."),
        ("Plan header", "“Team, Recommended, column header.”"),
        ("Partial value", "“Single sign-on, Team, Add-on. Note 1: Single sign-on is billed separately on Team: $4 per user per month.”"),
        ("Group", "“Security” is read as the header of its group of rows."),
        ("Current plan", "“Choose a plan, Starter, You're on this plan.”"),
        ("Switcher", "“Plan shown, group. Team, radio button, checked, 2 of 3.” After a change, once: “Showing Business, plan 3 of 3.”"),
        ("Loading", "“Loading plans…”; the table is marked busy and the bones are hidden.")],
    responsive=[("Width", "The table fills its container up to 760px. Plan columns share the width equally and the feature names take 32%."),
                ("Phones", "Under 520px of container width the switcher shows one plan beside the feature names, so nothing scrolls sideways from 320px up."),
                ("Many plans", "Four or five plans give the table a minimum width; it scrolls inside its frame with the feature names pinned."),
                ("Sticky header", "With --sticky the region is at most 420px tall and the plan names stay at its top."),
                ("Zoom 200%", "Text wraps and rows grow; no cell has a fixed height."),
                ("Touch", "Buttons and the switcher's options are at least 36px tall, 44px where the pointer is coarse."),
                ("High contrast", "The frame, the recommended header and the chosen option use system colours; every state is also in words.")],
    dos=[({}, "Don't leave people to work out which plan fits them.",
          dict(rec="team"), "Do recommend one plan, in words, on its column header."),
         (dict(rec="team", notes_on=False), "Don't write Add-on and leave the cost for the checkout.",
          dict(rec="team"), "Do hang a numbered note on the cell and say the condition under the table."),
         (dict(rec="team", groups_on=False), "Don't run every feature in one unbroken list.",
          dict(rec="team"), "Do group features under headings that belong to their rows.")],
)
