"""Version compare, covered end to end: an older and a newer version of a text, line by line, so a reader sees what
changed. One anatomy, two layouts (side by side and one column), six looks, every state and the edge cases of reading a
change. For reading, not for editing or merging. Rendered by render() here and, in the browser, by
src/assets/js/render-diff.js (a line-for-line port; tools/check.py compares the two).

Anatomy:  <div class="diff-{look}[ --code][ --plain][ --stack]" [lang] [dir] [data-ug="diff" data-one data-other]>
            <div __top>
              <p __sum> <strong __what>3 lines added, 2 removed</strong> <span __vs>Version 3 · 12 March to Version 4 · 18 March</span> </p>
              [<fieldset __switch> <legend __sr>Layout</legend>
                 <label __pick> <input __radio type="radio" name value="split" checked> <span __opt>Side by side</span> </label>
                 <label __pick> <input __radio type="radio" name value="unified"> <span __opt>One column</span> </label> </fieldset>]
            </div>
            <div __scroll [role="region" aria-label tabindex="0"]>
              <table __table role="table">
                <caption __sr>Changes from Version 3 to Version 4</caption>
                <thead __head role="rowgroup"> <tr __cols role="row">
                  <th __col --no __a> <span __sr>Line in Version 3</span> </th> <th __col --sign __a> <span __sr>Change in Version 3</span> </th>
                  <th __col --text __a>Version 3 <span __when>12 March</span></th>  then the same three for the newer side, __b, the first with __mid </tr> </thead>
                <tbody __part[ __run] role="rowgroup" [data-folded]>
                  <tr __row --same | --add | --del | --chg role="row" [aria-current="true"]>
                    <td __no __a>2</td> <td __sign __a> <span aria-hidden>−</span> <span __sr>Removed</span> </td>
                    <td __text __a [dir="ltr"]>… within <del __del>14 days</del> … [<span __tag>Moved to line 9</span>]</td>
                    <td __no __b __mid>2</td> <td __sign __b> <span aria-hidden>+</span> <span __sr>Added</span> </td>
                    <td __text __b>… within <ins __ins>30 days</ins> …</td>          a side with no line: <td __void colspan> <span __sr>Not in this version</span> </td>
                  </tr>
                  [<tr __talk role="row"> <td __remark colspan> <strong __who>Mina, legal</strong> <span __said>…</span> </td> </tr>]
                </tbody> …
              </table>
            </div>
          </div>
          with diff.js a run of unchanged lines (__run) gets, as its first row,
                  <tr __more role="row"> <td __gap colspan> <button __fold type="button" aria-expanded> <svg __chev> <span __n>12 unchanged lines</span>
          loading:    __scroll aria-busy="true" with bones, and <p __status role="status"> beside it
          identical:  <div __state> <p __msg> <strong __lead> in place of the table
          error:      <div __state --fail role="alert"> <p __msg> <a __retry href>Try again</a>

Why a real <table>. Each line is a row and each version is a set of columns under its own <th scope="col">, so a screen
reader says which version a cell belongs to and its line number in either layout ("Version 4 · 18 March: … within 30
days"); a pile of divs can only say that by position. gantt and compare do the same for their grids, and like them the
table sits in a frame that becomes a named, focusable region only when it can scroll (--code).
The one cost: the single-column layout lays each row out as a grid, and some browsers drop a table's semantics when its
display changes. So every row group, row, header and cell also says its role (role="row", role="cell", …), which keeps
them a table in the accessibility tree whatever the CSS does.

One column is the base layout. Side by side is added by a container query (560px and up) while the One column radio is
not the checked one: :has() reads the radio, so the switch needs no script. Under 560px the switch is hidden.
Change is never colour alone: a + or a − in its own cell with "Added" or "Removed" as hidden text, and <ins> and <del>
with an underline and a strike-through. Every document, name and date in the samples is invented."""
import html as _h
import re as _re

MONO = "font-family: ui-monospace, SFMono-Regular, Menlo, monospace;"
SERIF = 'font-family: Georgia, "Times New Roman", serif;'
_HIDE = "position: absolute; width: 1px; height: 1px; margin: 0; padding: 0; overflow: hidden; clip-path: inset(50%); white-space: nowrap; border: 0;"
# side by side: there is room, the reader has not picked One column, and nothing forces one column (--stack)
_S = '.{c}:not(.{c}--stack):not(:has(.{c}__radio[value="unified"]:checked))'
_DEL_A = ".{c}__row--del .{c}__sign.{c}__a, .{c}__row--chg .{c}__sign.{c}__a"
_ADD_B = ".{c}__row--add .{c}__sign.{c}__b, .{c}__row--chg .{c}__sign.{c}__b"

# ------------------------------------------------------------------ looks (the skin over the anatomy)
# vars: the look's private colours and shape on the root (--_bg the frame's surface, --_fg ink, --_num line numbers
# and quiet text, --_mut dates, --_bd lines, --_bw frame width, --_r frame corner, --_sh frame shadow, --_gut the number
# gutter, --_add / --_del a changed line's tint, --_addw / --_delw a changed word's tint, --_plus / --_minus the signs,
# --_hov a hovered line, --_ring focus and the selected line, --_nw / --_sw the number and sign columns, --_px / --_py
# cell padding, --_midw / --_mid the rule between the two versions, --_link the retry link).
# extra: further rules, {c} = the look. forced: more rules inside the forced-colors block.
LOOKS = [
    dict(id="classic", name="Classic", family="Classic",
         vars="--_gut: var(--bg-2, #f4f5f7); --_sh: var(--shadow-sm, 0 1px 2px rgba(16, 24, 40, 0.06));",
         extra=[],
         note="A white card with a grey gutter for line numbers and a hairline between the two versions. Changed lines carry a soft tint, the sign and the changed words. The reference compare for a document history or a review screen."),
    dict(id="redline", name="Redline", family="Document",
         vars="--_bw: 0px; --_r: 0; --_add: transparent; --_del: transparent; --_py: 5px; --_px: 8px; --_addw: color-mix(in srgb, var(--success, #067647) 14%, var(--bg, #ffffff)); --_delw: color-mix(in srgb, var(--danger, #b42318) 12%, var(--bg, #ffffff));",
         extra=[".{c}__scroll { border-block: 1.5px solid var(--fg, #111318); }  .{c}__text { " + SERIF + " font-size: 15px; line-height: 24px; }  .{c}__tag { font-family: system-ui, sans-serif; }",
                ".{c}__del, .{c}__row--del .{c}__text { color: var(--_minus); text-decoration: line-through; }",
                ".{c}__ins, .{c}__row--add .{c}__text { color: var(--_plus); text-decoration: underline; text-decoration-thickness: 2px; text-underline-offset: 3px; }",
                ".{c}__switch { padding: 0; border: 0; border-radius: 0; background: transparent; }  .{c}__opt { border-radius: 0; border-block-end: 2px solid transparent; }",
                ".{c}__radio:checked + .{c}__opt { border-block-end-color: var(--fg, #111318); background: transparent; box-shadow: none; }"],
         note="The way a contract is marked up: a serif page with no frame and no fills on the lines. Removed text is struck through and added text is underlined, each in its own ink, with the sign in the margin. For legal text, policies and anything that will be printed."),
    dict(id="soft", name="Soft panel", family="Soft",
         vars="--_bg: var(--bg-2, #f4f5f7); --_bw: 0px; --_r: 16px; --_py: 4px; --_midw: 12px; --_mid: transparent;",
         extra=[".{c}__table { border: calc(8px * var(--_k)) solid transparent; }  .{c}__no, .{c}__sign, .{c}__text, .{c}__void { border-block: 1px solid transparent; background-clip: padding-box; }",
                ".{c}__no { border-start-start-radius: 8px; border-end-start-radius: 8px; }  .{c}__text, .{c}__void { border-start-end-radius: 8px; border-end-end-radius: 8px; }",
                ".{c}__col { border-block-end-color: transparent; }  .{c}__switch, .{c}__opt { border-radius: 999px; }"],
         note="A soft grey panel with no lines at all. Each changed line is a rounded tinted strip, and the two versions sit apart with a gap between them instead of a rule. Calm enough for a help centre or a settings history."),
    dict(id="ruled", name="Ruled sheet", family="Tabular",
         vars="--_r: 10px; --_py: 2px; --_px: 10px; --_nw: 40px; --_gut: var(--bg-2, #f4f5f7);",
         extra=[".{c}__table { " + MONO + " font-size: 13px; line-height: 20px; }  .{c}__no { font-size: 11px; }",
                ".{c}__no, .{c}__sign, .{c}__text, .{c}__void { border-block-end: 1px solid var(--_bd); }  .{c}__no { border-inline-end: 1px solid var(--_bd); }",
                ".{c}__col { padding-block: calc(5px * var(--_k)); background: var(--bg-2, #f4f5f7); font-size: 12px; }  .{c}__switch { border-radius: 6px; }  .{c}__opt { border-radius: 4px; }"],
         note="Monospace at 13px with a rule under every line and a ruled gutter: more lines on screen and every character in its column. For configuration, data files and long documents people look things up in."),
    dict(id="night", name="Night", family="Dark",
         vars=("--_bg: #14171a; --_fg: #eceff1; --_num: #aab3bd; --_mut: #aab3bd; --_bd: #343b44; --_r: 14px; --_gut: #1b1f24; --_add: #143225; --_del: #3b1d20; --_addw: #1f5a3e; --_delw: #6e2a2f; "
               "--_plus: #7ddfb8; --_minus: #ffa59e; --_hov: rgba(255, 255, 255, 0.07); --_none: rgba(255, 255, 255, 0.04); --_ring: #ffffff; --_link: #a9bcff; --_fail: #ffa59e;"),
         extra=[],
         note="The compare on its own dark surface with fixed light inks, so it reads the same on a light or a dark page. Mint for what was added and coral for what was removed, each with its sign. For a review tool people keep open all day."),
    dict(id="brutalist", name="Brutalist", family="Playful",
         vars=("--_bg: color-mix(in srgb, var(--bg, #ffffff) 92%, #ffcd05); --_bd: var(--fg, #111318); --_bw: 2px; --_r: 0; --_sh: 4px 4px 0 var(--fg, #111318); --_num: var(--fg, #111318); --_mut: var(--fg, #111318); "
               "--_add: color-mix(in srgb, var(--success, #067647) 20%, var(--bg, #ffffff)); --_del: color-mix(in srgb, var(--danger, #b42318) 18%, var(--bg, #ffffff)); "
               "--_addw: color-mix(in srgb, var(--success, #067647) 42%, var(--bg, #ffffff)); --_delw: color-mix(in srgb, var(--danger, #b42318) 38%, var(--bg, #ffffff)); --_plus: var(--bg, #ffffff); --_minus: var(--bg, #ffffff);"),
         extra=[".{c}__table { " + MONO + " font-size: 13px; }  .{c}__col { border-block-end-width: 2px; font-size: 12px; letter-spacing: .04em; text-transform: uppercase; }",
                _DEL_A + ", " + _ADD_B + " { background: var(--fg, #111318); }  .{c}__ins, .{c}__del { border-radius: 0; }",
                ".{c}__switch { border: 2px solid var(--fg, #111318); border-radius: 0; background: var(--_bg); }  .{c}__opt { border-radius: 0; }",
                ".{c}__radio:checked + .{c}__opt { background: var(--fg, #111318); color: var(--bg, #ffffff); box-shadow: none; }"],
         print=_DEL_A + ", " + _ADD_B + " { background: none; } ",
         note="Monospace on cream in a 2px frame with a hard shadow. The signs are solid ink blocks, so a changed line is found by its shape before its tint. Loud on purpose: one compare on a page, for a product with a personality."),
]
FAMILIES = ["Classic", "Document", "Soft", "Tabular", "Dark", "Playful"]

_DEF = ("--_bg: var(--bg, #ffffff); --_fg: var(--fg, #111318); --_num: color-mix(in srgb, var(--fg, #111318) 76%, var(--bg, #ffffff)); --_mut: var(--muted, #666e7b); --_bd: var(--line, #e5e7eb); --_bw: 1px; --_r: 14px; --_sh: none; "
        "--_gut: transparent; --_add: color-mix(in srgb, var(--success, #067647) 12%, var(--bg, #ffffff)); --_del: color-mix(in srgb, var(--danger, #b42318) 10%, var(--bg, #ffffff)); "
        "--_addw: color-mix(in srgb, var(--success, #067647) 28%, var(--bg, #ffffff)); --_delw: color-mix(in srgb, var(--danger, #b42318) 24%, var(--bg, #ffffff)); "
        "--_plus: color-mix(in srgb, var(--success, #067647) 80%, var(--fg, #111318)); --_minus: color-mix(in srgb, var(--danger, #b42318) 80%, var(--fg, #111318)); "
        "--_hov: color-mix(in srgb, var(--fg, #111318) 6%, transparent); --_none: color-mix(in srgb, var(--fg, #111318) 4%, transparent); --_ring: var(--accent, #2f62e8); --_link: var(--accent, #2f62e8); --_fail: var(--danger, #b42318); "
        "--_nw: 44px; --_sw: 24px; --_px: 12px; --_py: 3px; --_midw: 1px; --_mid: var(--_bd);")


def look_css(L):
    c = f"diff-{L['id']}"
    lines = [
        ".{c} { --_k: var(--density, 1); " + _DEF + " " + L["vars"] + " container-type: inline-size; display: grid; grid-template-columns: minmax(0, 1fr); gap: calc(12px * var(--_k)); "
        "box-sizing: border-box; width: 720px; max-width: 100%; color: var(--fg, #111318); font-size: 14px; line-height: 22px; text-align: start; }",
        # above the frame: what changed in words, both versions by name, and the layout switch (shown from 560px)
        ".{c}__top { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px 16px; }",
        ".{c}__sum { min-width: 0; margin: 0; color: var(--muted, #666e7b); font-size: 13px; line-height: 20px; overflow-wrap: anywhere; }  .{c}__what { display: block; color: var(--fg, #111318); font-size: 16px; font-weight: 650; line-height: 24px; letter-spacing: -.01em; }",
        ".{c}__switch { display: none; gap: 2px; min-width: 0; margin: 0; padding: 3px; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg-2, #f4f5f7); }",
        ".{c}__pick { position: relative; display: inline-flex; cursor: pointer; }  .{c}__radio { position: absolute; opacity: 0; width: 1px; height: 1px; margin: 0; pointer-events: none; }",
        ".{c}__opt { display: inline-flex; align-items: center; box-sizing: border-box; min-height: 36px; padding: 4px 12px; border-radius: 7px; color: var(--muted, #666e7b); font-size: 13px; font-weight: 500; white-space: nowrap; transition: background-color .15s, color .15s; }",
        ".{c}__pick:hover .{c}__opt { color: var(--fg, #111318); }",
        ".{c}__radio:checked + .{c}__opt { background: var(--bg, #ffffff); color: var(--fg, #111318); font-weight: 600; box-shadow: 0 0 0 1px var(--muted, #666e7b); }",
        ".{c}__radio:focus-visible + .{c}__opt { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }",
        # the frame: it clips the corners, and scrolls sideways only when lines don't wrap (--code), as a named region
        ".{c}__scroll { position: relative; overflow: hidden; border: var(--_bw) solid var(--_bd); border-radius: var(--_r); background: var(--_bg); color: var(--_fg); box-shadow: var(--_sh); }",
        ".{c}__scroll[tabindex] { overflow-x: auto; overscroll-behavior-x: contain; }",
        ".{c}__scroll:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }",
        # one column, the base layout: each row is a grid of old number, new number, sign and text
        ".{c}__table { --_ind: calc(2 * var(--_nw) + var(--_sw) + 4px); display: block; box-sizing: border-box; width: 100%; border-collapse: separate; border-spacing: 0; font-variant-numeric: tabular-nums; }  .{c}__part { display: block; }",
        ".{c}__sr, .{c}__head { " + _HIDE + " }",
        ".{c}__row { display: grid; grid-template-columns: var(--_nw) var(--_nw) var(--_sw) minmax(0, 1fr); }  :is(.{c}__row, .{c}__talk)[hidden] { display: none; }",
        ".{c}__no, .{c}__sign, .{c}__text { grid-row: 1; box-sizing: border-box; min-width: 0; padding: calc(var(--_py) * var(--_k)) 0; box-shadow: inset 0 0 0 999px var(--_t, transparent); font-weight: 400; text-align: start; vertical-align: top; }",
        ".{c}__no { grid-column: 1; padding-inline: 4px 10px; background: var(--_gut); color: var(--_num); font-size: 12px; text-align: end; -webkit-user-select: none; user-select: none; }  .{c}__no.{c}__b { grid-column: 2; }",
        ".{c}__sign { grid-column: 3; " + MONO + " font-weight: 700; text-align: center; -webkit-user-select: none; user-select: none; }",
        ".{c}__text { grid-column: 4; padding-inline: 4px var(--_px); white-space: pre-wrap; overflow-wrap: anywhere; }",
        # a side with no line is left out, and an unchanged line is written once
        ".{c}__void { background: var(--_none); }  .{c}__void, .{c}__row--same .{c}__sign.{c}__b, .{c}__row--same .{c}__text.{c}__b { display: none; }",
        ".{c}__row--chg .{c}__b { grid-row: 2; }  .{c}__row--chg .{c}__no, .{c}__row--del .{c}__no, .{c}__row--add .{c}__no { grid-column: 1 / 3; }",
        ".{c}__row--chg .{c}__no.{c}__a, .{c}__row--del .{c}__no.{c}__a { padding-inline-end: calc(var(--_nw) + 10px); }",
        # what changed: a tint on the line, the sign in its ink, and the words as <ins> and <del>
        ".{c}__row--del .{c}__a, .{c}__row--chg .{c}__a { background: var(--_del); }  .{c}__row--add .{c}__b, .{c}__row--chg .{c}__b { background: var(--_add); }",
        _DEL_A + " { color: var(--_minus); }  " + _ADD_B + " { color: var(--_plus); }",
        ".{c}__ins, .{c}__del { padding-block: 1px; border-radius: 3px; color: inherit; }  .{c}__ins { background: var(--_addw); text-decoration: underline; text-decoration-thickness: 2px; text-underline-offset: 3px; }  .{c}__del { background: var(--_delw); text-decoration: line-through; }",
        ".{c}__tag { display: inline-block; margin-inline-start: 8px; padding: 0 7px; border: 1px solid currentColor; border-radius: 6px; color: var(--_num); font-size: 11px; font-weight: 600; line-height: 16px; white-space: nowrap; vertical-align: 1px; }",
        ".{c}__row:hover > * { --_t: var(--_hov); }",
        # the line a comment or a link points at: a rule above and below it, across both versions
        '.{c}__row[aria-current="true"] > * { box-shadow: inset 0 2px 0 var(--_ring), inset 0 -2px 0 var(--_ring), inset 0 0 0 999px var(--_t, transparent); }  .{c}__row[aria-current="true"] .{c}__no { color: var(--_fg); font-weight: 700; }',
        ".{c}__talk, .{c}__more, .{c}__gap { display: block; padding: 0; }",
        ".{c}__remark { display: block; padding: calc(8px * var(--_k)) var(--_px) calc(10px * var(--_k)) var(--_ind); border-block: 1px solid var(--_bd); font-size: 13px; font-weight: 400; line-height: 20px; text-align: start; }  .{c}__who { display: block; font-weight: 600; }",
        # a run of unchanged lines: diff.js adds this button as the run's first row
        ".{c}__fold { display: flex; align-items: center; gap: 8px; box-sizing: border-box; width: 100%; min-height: 36px; margin: 0; padding: 4px var(--_px) 4px var(--_ind); border: 0; border-block: 1px dashed var(--_bd); background: var(--_none); "
        "color: var(--_num); font: inherit; font-size: 13px; text-align: start; cursor: pointer; transition: background-color .15s, color .15s; }",
        ".{c}__fold:hover { background: var(--_hov); color: var(--_fg); }",
        ".{c}__fold:active { background: color-mix(in srgb, var(--_fg) 12%, transparent); }",
        ".{c}__fold:focus-visible { outline: 2px solid var(--_ring); outline-offset: -2px; }",
        '.{c}__chev { flex: none; transition: rotate .15s; }  .{c}__fold[aria-expanded="false"] .{c}__chev { rotate: -90deg; }  .{c}__fold[aria-expanded="false"]:dir(rtl) .{c}__chev { rotate: 90deg; }',
        # nothing to compare: the same, failed or still loading
        ".{c}__state { display: grid; justify-items: start; gap: calc(6px * var(--_k)); padding: calc(20px * var(--_k)); }  .{c}__state--fail { border-inline-start: 4px solid var(--_fail); }  .{c}__msg { margin: 0; overflow-wrap: anywhere; }  .{c}__lead { display: block; font-weight: 600; }",
        ".{c}__retry { display: inline-flex; align-items: center; min-height: 36px; color: var(--_link); font-weight: 600; text-decoration: underline; text-underline-offset: 3px; }",
        ".{c}__retry:hover { text-decoration-thickness: 2px; }",
        ".{c}__retry:focus-visible { outline: 2px solid var(--_ring); outline-offset: 2px; border-radius: 4px; }",
        ".{c}__bones { display: grid; gap: calc(12px * var(--_k)); padding: calc(18px * var(--_k)) calc(20px * var(--_k)); }  .{c}__bone { display: block; width: var(--_b, 60%); height: 10px; border-radius: 5px; background: currentColor; opacity: .16; animation: {c}-wait 1.4s ease-in-out infinite alternate; }",
        "@keyframes {c}-wait { to { opacity: .07; } }",
        ".{c}__status { margin: 0; color: var(--muted, #666e7b); font-size: 13px; line-height: 18px; }",
        # the column headers: read by screen readers in both layouts, seen side by side
        ".{c}__col { padding: calc(8px * var(--_k)) 0; border-block-end: 1px solid var(--_bd); font-size: 13px; font-weight: 600; line-height: 20px; text-align: start; overflow-wrap: anywhere; }  .{c}__col--no { width: var(--_nw); }  .{c}__col--sign { width: var(--_sw); }  "
        ".{c}__col--text { padding-inline: 4px var(--_px); }  .{c}__when { margin-inline-start: 4px; color: var(--_mut); font-weight: 400; }",
        # no line numbers, and lines that scroll instead of wrapping
        ".{c}--plain { --_nw: 0px; }  .{c}--code .{c}__table { width: max-content; min-width: 100%; }  .{c}--code .{c}__text { " + MONO + " font-size: 13px; white-space: pre; overflow-wrap: normal; }",
    ]
    lines += L.get("extra", [])
    lines += [
        # side by side: the table is a table again, so a changed line and its older wording share a row
        "@container (min-width: 560px) { .{c}__switch { display: inline-flex; }",
        _S + " .{c}__table { --_ind: calc(var(--_nw) + var(--_sw) + 4px); display: table; table-layout: fixed; }  " + _S.replace(".{c}:not", ".{c}--code:not") + " .{c}__table { table-layout: auto; }",
        _S + " .{c}__head { position: static; display: table-header-group; width: auto; height: auto; overflow: visible; clip-path: none; white-space: normal; }  " + _S + " .{c}__part { display: table-row-group; }",
        _S + " :is(.{c}__row, .{c}__cols, .{c}__more, .{c}__talk) { display: table-row; }  " + _S + " :is(.{c}__row, .{c}__talk)[hidden] { display: none; }",
        _S + " :is(.{c}__col, .{c}__no, .{c}__sign, .{c}__text, .{c}__void, .{c}__gap, .{c}__remark) { display: table-cell; }",
        _S + " .{c}__no.{c}__a { padding-inline-end: 10px; }  " + _S + " .{c}__mid { border-inline-start: var(--_midw) solid var(--_mid); } }",
        "@media (pointer: coarse) { .{c}__opt, .{c}__fold, .{c}__retry { min-height: 44px; } }",
        "@media (prefers-reduced-motion: reduce) { .{c}__opt, .{c}__fold, .{c}__chev { transition: none; } .{c}__bone { animation: none; } }",
        '@media (forced-colors: active) { .{c}__scroll { border: 1px solid CanvasText; } .{c}__radio:checked + .{c}__opt { forced-color-adjust: none; background: Highlight; color: HighlightText; } '
        '.{c}__row[aria-current="true"] > * { border-block: 2px solid Highlight; } .{c}__sign, .{c}__tag { color: CanvasText; } .{c}__bone { background: GrayText; opacity: 1; } '
        ".{c}__scroll:focus-visible, .{c}__fold:focus-visible, .{c}__retry:focus-visible, .{c}__radio:focus-visible + .{c}__opt { outline-color: Highlight; } " + L.get("forced", "") + "}",
        # on paper: black on white whatever the theme, no tints (the signs, the underline and the strike-through stay), long lines wrap
        "@media print { .{c} { --_bg: transparent; --_fg: #000; --_num: #333; --_mut: #333; --_plus: #000; --_minus: #000; --_bd: #999; --_gut: transparent; --_none: transparent; "
        "--_add: transparent; --_del: transparent; --_addw: transparent; --_delw: transparent; width: auto; max-width: none; } .{c}__switch { display: none; } .{c}__scroll { overflow: visible; box-shadow: none; } "
        ".{c}--code .{c}__table { width: 100%; min-width: 0; } .{c}--code .{c}__text { white-space: pre-wrap; overflow-wrap: anywhere; } .{c}__row { break-inside: avoid; } " + L.get("print", "") + "}",
    ]
    return "\n".join(x.replace("{c}", c) for x in lines)


# ------------------------------------------------------------------ the content model and its renderer
# A document is a list of lines. S: the same in both versions. R: only in the older one. A: only in the newer one.
# C: changed, with [[…]] around the words that differ. tag: a few words said beside the line ("Moved to line 9").
def S(t):
    return dict(k="=", t=t)


def R(t, tag=""):
    return dict(k="-", t=t, tag=tag)


def A(t, tag=""):
    return dict(k="+", t=t, tag=tag)


def C(a, b, tag=""):
    return dict(k="~", a=a, b=b, tag=tag)


POLICY = [
    S("Refund policy"),
    C("You can ask for a refund within [[14 days]] of purchase.", "You can ask for a refund within [[30 days]] of purchase."),
    S("Send the request from the account that placed the order."),
    S("We reply within two working days."),
    S("Refunds go back to the original payment method."),
    S("Bank transfers can take up to five days."),
    R("Shipping costs are not refunded."),
    S("Gift cards are refunded as store credit."),
    A("Sale items can be returned for store credit."),
    A("Contact us if a refund has not arrived after ten days."),
]
BASE = dict(
    old=dict(name="Version 3", date="12 March"), new=dict(name="Version 4", date="18 March"),
    rows=POLICY, start=[1, 1], sel=-1, comment=dict(at=-1, who="", text=""), only="", view="split", state="", failed="old",
    code=False, folded=False, fold_min=4, nojs=False, switch=True, numbers=True, dates=True, summary="",
    sum_added=["{n} line added", "{n} lines added"], sum_removed=["{n} line removed", "{n} lines removed"], sum_also=["{n} removed", "{n} removed"], sum_join="{a}, {r}",
    vs="{a} to {b}", vs_new="New in {b}. There is no earlier version.", vs_old="{a}. Removed in {b}.",
    legend="Layout", split="Side by side", unified="One column", caption="Changes from {a} to {b}",
    col_no="Line in {v}", col_sign="Change in {v}", added="Added", removed="Removed", absent="Not in this version",
    unchanged=[["one", "{n} unchanged line"], ["other", "{n} unchanged lines"]],
    same_title="No changes", same_lead="The two versions are the same.", same_text="Nothing was added, removed or changed.",
    error_title="Nothing to compare yet", error_lead="{v} could not be loaded.", error_text="{v} is ready. Try again to compare the two.", retry="Try again", retry_href="?retry",
    loading_text="Loading both versions…",
)
BONES = [62, 88, 74, 91, 55, 80]


def esc(s):
    return _h.escape(str(s))


def fill(tpl, **kw):
    for k, v in kw.items():
        tpl = tpl.replace("{" + k + "}", str(v))
    return tpl


def label(m, v):
    return v["name"] + (" · " + v["date"] if m["dates"] and v.get("date") else "")


def marks(c, t, tag):
    """[[…]] around the words that differ becomes <del> on the older side and <ins> on the newer one."""
    return esc(t).replace("[[", f'<{tag} class="{c}__{tag}">').replace("]]", f"</{tag}>")


def summary(m, na, nr):
    """What changed, in words: "3 lines added, 2 removed". A product that knows its language's plurals passes summary."""
    if m["summary"]:
        return m["summary"]
    a = fill(m["sum_added"][0 if na == 1 else 1], n=na)
    if not nr:
        return a
    if not na:
        return fill(m["sum_removed"][0 if nr == 1 else 1], n=nr)
    return fill(m["sum_join"], a=a, r=fill(m["sum_also"][0 if nr == 1 else 1], n=nr))


def side(c, m, s, n, kind, text, tag):
    """The cells of one version in one row: line number, sign, text. kind: "" unchanged, "add" or "del"."""
    mid = f" {c}__mid" if s == "b" else ""
    no = f'<td class="{c}__no {c}__{s}{mid}" role="cell">{n}</td>' if m["numbers"] else ""
    sign = ""
    if kind:
        sign = f'<span aria-hidden="true">{"+" if kind == "add" else "−"}</span><span class="{c}__sr">{esc(m["added"] if kind == "add" else m["removed"])}</span>'
    note = f' <span class="{c}__tag">{esc(tag)}</span>' if tag else ""
    ltr = ' dir="ltr"' if m["code"] else ""       # code reads left to right, whatever the page does
    return (no + f'<td class="{c}__sign {c}__{s}{"" if m["numbers"] else mid}" role="cell">{sign}</td>'
            + f'<td class="{c}__text {c}__{s}" role="cell"{ltr}>{text}{note}</td>')


def void(c, m, s):
    """The side that has no such line: one empty cell that says so."""
    mid = f" {c}__mid" if s == "b" else ""
    return f'<td class="{c}__void {c}__{s}{mid}" role="cell" colspan="{3 if m["numbers"] else 2}"><span class="{c}__sr">{esc(m["absent"])}</span></td>'


def heads(c, m, s, v):
    mid = f" {c}__mid" if s == "b" else ""
    no = f'<th class="{c}__col {c}__col--no {c}__{s}{mid}" role="columnheader" scope="col"><span class="{c}__sr">{esc(fill(m["col_no"], v=v["name"]))}</span></th>' if m["numbers"] else ""
    when = f' <span class="{c}__when">{esc(v["date"])}</span>' if m["dates"] and v.get("date") else ""
    return (no + f'<th class="{c}__col {c}__col--sign {c}__{s}{"" if m["numbers"] else mid}" role="columnheader" scope="col"><span class="{c}__sr">{esc(fill(m["col_sign"], v=v["name"]))}</span></th>'
            + f'<th class="{c}__col {c}__col--text {c}__{s}" role="columnheader" scope="col">{esc(v["name"])}{when}</th>')


def render(look, m, uid="diff"):
    """HTML for one look in one state. m is BASE updated with the content, the panel choices, the state and the parts.
    Nothing has an id; the radios of the layout switch share the name {uid}-view."""
    m = {**BASE, **m}
    c = f"diff-{look['id']}"
    old, new, rows = m["old"], m["new"], m["rows"]
    na = len([r for r in rows if r["k"] in "+~"])
    nr = len([r for r in rows if r["k"] in "-~"])
    state = m["state"]
    if not state and not na and not nr:
        state = "same"
    table = not state
    if m["only"] == "new":
        vs = fill(m["vs_new"], b=label(m, new))
    elif m["only"] == "old":
        vs = fill(m["vs_old"], a=label(m, old), b=new["name"])
    else:
        vs = fill(m["vs"], a=label(m, old), b=label(m, new))
    count = "" if state == "loading" else m["error_title"] if state == "error" else m["same_title"] if state == "same" else summary(m, na, nr)
    # the lines, numbered on each side, then gathered into parts: a long run of unchanged lines is a part that can fold
    items, a, b = [], m["start"][0], m["start"][1]
    for i, r in enumerate(rows if table else []):
        k = r["k"]
        if k == "=":
            cells = side(c, m, "a", a, "", esc(r["t"]), "") + side(c, m, "b", b, "", esc(r["t"]), "")
        elif k == "-":
            cells = side(c, m, "a", a, "del", marks(c, r["t"], "del"), r["tag"]) + void(c, m, "b")
        elif k == "+":
            cells = void(c, m, "a") + side(c, m, "b", b, "add", marks(c, r["t"], "ins"), r["tag"])
        else:
            cells = side(c, m, "a", a, "del", marks(c, r["a"], "del"), "") + side(c, m, "b", b, "add", marks(c, r["b"], "ins"), r["tag"])
        if k != "+":
            a += 1
        if k != "-":
            b += 1
        kind = "same" if k == "=" else "del" if k == "-" else "add" if k == "+" else "chg"
        cur = ' aria-current="true"' if m["sel"] == i else ""
        lines = [f'<tr class="{c}__row {c}__row--{kind}" role="row"{cur}>{cells}</tr>']
        if m["comment"]["at"] == i:
            lines.append(f'<tr class="{c}__talk" role="row"><td class="{c}__remark" role="cell" colspan="{6 if m["numbers"] else 4}">'
                         f'<strong class="{c}__who">{esc(m["comment"]["who"])}</strong> <span class="{c}__said">{esc(m["comment"]["text"])}</span></td></tr>')
        items.append([k, lines])
    parts, i = [], 0
    while i < len(items):
        j = i
        while j < len(items) and items[j][0] == "=":
            j += 1
        run = bool(m["fold_min"]) and j - i >= m["fold_min"]
        if not run:
            j = i + 1          # a changed line, or an unchanged one in a run too short to fold
        got = [x for it in items[i:j] for x in it[1]]
        if not run and parts and not parts[-1][0]:
            parts[-1][1] += got
        else:
            parts.append([run, got])
        i = j
    runs = any(p[0] for p in parts)
    stack = bool(m["only"]) or (m["view"] == "unified" and not m["switch"])
    mods = ""
    if table:
        mods = (f" {c}--code" if m["code"] else "") + ("" if m["numbers"] else f" {c}--plain") + (f" {c}--stack" if stack else "")
    attrs = [f'class="{c}{mods}"']
    if m.get("lang"):
        attrs.append(f'lang="{m["lang"]}"')
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    if runs and not m["nojs"]:
        attrs.append('data-ug="diff"')
        attrs += [f'data-{k}="{esc(v)}"' for k, v in m["unchanged"]]
    out = [f'<div {" ".join(attrs)}>', f'  <div class="{c}__top">',
           f'    <p class="{c}__sum">' + (f'<strong class="{c}__what">{esc(count)}</strong> ' if count else "") + f'<span class="{c}__vs">{esc(vs)}</span></p>']
    if table and m["switch"] and not m["only"]:
        picks = "".join(f'<label class="{c}__pick"><input class="{c}__radio" type="radio" name="{uid}-view" value="{v}"{" checked" if m["view"] == v else ""}><span class="{c}__opt">{esc(m[v])}</span></label>'
                        for v in ("split", "unified"))
        out.append(f'    <fieldset class="{c}__switch"><legend class="{c}__sr">{esc(m["legend"])}</legend>{picks}</fieldset>')
    out.append("  </div>")
    if state == "loading":
        bones = "".join(f'<span class="{c}__bone" style="--_b: {w}%"></span>' for w in BONES)
        # the status sits beside the busy box, never inside it: a busy region silences the live regions it holds
        return "\n".join(out + [f'  <div class="{c}__scroll" aria-busy="true"><div class="{c}__bones" aria-hidden="true">{bones}</div></div>',
                                f'  <p class="{c}__status" role="status">{esc(m["loading_text"])}</p>', "</div>"])
    if state == "error":
        bad, good = (old, new) if m["failed"] == "old" else (new, old)
        return "\n".join(out + [f'  <div class="{c}__scroll"><div class="{c}__state {c}__state--fail" role="alert">',
                                f'    <p class="{c}__msg"><strong class="{c}__lead">{esc(fill(m["error_lead"], v=bad["name"]))}</strong> {esc(fill(m["error_text"], v=good["name"]))}</p>',
                                f'    <a class="{c}__retry" href="{esc(m["retry_href"])}">{esc(m["retry"])}</a>', "  </div></div>", "</div>"])
    if state == "same":
        return "\n".join(out + [f'  <div class="{c}__scroll"><div class="{c}__state">',
                                f'    <p class="{c}__msg"><strong class="{c}__lead">{esc(m["same_lead"])}</strong> {esc(m["same_text"])}</p>', "  </div></div>", "</div>"])
    cap = esc(fill(m["caption"], a=old["name"], b=new["name"]))
    region = f' role="region" aria-label="{cap}" tabindex="0"' if m["code"] else ""
    out += [f'  <div class="{c}__scroll"{region}>', f'    <table class="{c}__table" role="table">', f'      <caption class="{c}__sr">{cap}</caption>',
            f'      <thead class="{c}__head" role="rowgroup"><tr class="{c}__cols" role="row">{heads(c, m, "a", old)}{heads(c, m, "b", new)}</tr></thead>']
    for run, got in parts:
        out.append(f'      <tbody class="{c}__part{" " + c + "__run" if run else ""}" role="rowgroup"{" data-folded" if run and m["folded"] else ""}>')
        out += ["        " + x for x in got]
        out.append("      </tbody>")
    return "\n".join(out + ["    </table>", "  </div>", "</div>"])


def _text(s):
    return _re.sub(r"<[^>]+>", "", s).strip()


def named(html):
    """Both versions are named in the line above; a compare has a caption, a text header on every column and a role on
    every row and cell; every + and − comes with its word and every changed line has one; <ins> and <del> are real
    elements; a scrolling frame is a named region; the switch has a legend; a state without a table says what it is in
    words; a loading compare says so beside the busy box. Nothing has an id."""
    if " id=" in html or not _re.search(r'__vs">[^<\s]', html):
        return False
    if "aria-busy" in html:
        return bool(_re.search(r'</div></div>\n  <p class="[^"]*__status" role="status">[^<\s]', html))
    if not _re.search(r'<strong class="[^"]*__what">[^<\s]', html):
        return False
    if "<table" not in html:
        return bool(_re.search(r'<strong class="[^"]*__lead">[^<\s]', html)) and ("__retry" not in html or bool(_re.search(r'<a class="[^"]*__retry" href="[^"]+">[^<\s]', html)))
    if not _re.search(r'<caption class="[^"]*">[^<\s]', html) or any(not _text(x) for x in _re.findall(r"<th [^>]*>(.*?)</th>", html, flags=_re.S)):
        return False
    if len(_re.findall(r"<(?:tr|td|th|thead|tbody|table)[ >]", html)) != len(_re.findall(r'<(?:tr|td|th|thead|tbody|table) [^>]*role="(?:row|cell|columnheader|rowgroup|table)"', html)):
        return False
    signs = len(_re.findall(r'<span aria-hidden="true">[+−]</span>', html))
    if signs != len(_re.findall(r'<span aria-hidden="true">[+−]</span><span class="[^"]*__sr">[^<\s]', html)):
        return False
    changed = len(_re.findall(r'__row--(?:add|del)"', html)) + 2 * len(_re.findall(r'__row--chg"', html))
    if signs != changed or len(_re.findall(r"__void ", html)) != len(_re.findall(r'__void [^>]*><span class="[^"]*__sr">[^<\s]', html)):
        return False
    if len(_re.findall(r"<(?:ins|del)[ >]", html)) != len(_re.findall(r'<(?:ins|del) class="[^"]*__(?:ins|del)">[^<]', html)):
        return False
    if len(_re.findall('role="region"', html)) != len(_re.findall(r'role="region" aria-label="[^"\s][^"]*" tabindex="0"', html)):
        return False
    return "<fieldset" not in html or bool(_re.search(r"<legend [^>]*>[^<\s]", html))


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = ("container-type", "@container (min-width: 560px)", ":has(", ":checked", "display: grid", "display: table-row", "table-layout: fixed", "--stack", "--code", "--plain",
                "__row:hover", "__fold:hover", "__fold:active", "__pick:hover", "focus-visible", 'aria-expanded="false"', ":dir(rtl)", "[hidden]", 'aria-current="true"',
                "__ins", "__del", "text-decoration: underline", "line-through", "__sign", "__void", "__tag", "__remark", "__bone", "__retry", "overflow-x: auto", "white-space: pre-wrap",
                "user-select: none", "tabular-nums", "pointer: coarse", "prefers-reduced-motion", "forced-colors", "@media print", "break-inside: avoid")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="selected", name="Selected", m=dict(sel=1)),
    dict(id="collapsed", name="Collapsed", m=dict(folded=True)),
    dict(id="identical", name="Identical", m=dict(state="same")),
    dict(id="error", name="Error", m=dict(state="error")),
    dict(id="loading", name="Loading", m=dict(state="loading")),
]
PARITY_STATES = ("default", "selected", "collapsed", "identical", "error", "loading")
# hover is shown on one line, the changed one (the second row of the first part); focus on the first layout option
FORCE_FIRST = ("__row", "__radio", {"hover": ":is(tbody:first-of-type > :nth-child(2))", "focus": ':not(*), [data-force="focus"] fieldset > :first-of-type >'})

LONG = dict(
    old=dict(name="Service agreement, draft 6", date="Monday 2 February"), new=dict(name="Service agreement, draft 7", date="Thursday 5 February"),
    rows=[S("4. Fees and payment"),
          C("The customer pays the fees set out in the order form within [[30 days of the invoice date]], by bank transfer to the account named on the invoice.",
            "The customer pays the fees set out in the order form within [[45 days of receiving a correct invoice]], by bank transfer to the account named on the invoice."),
          S("Fees do not include taxes, which are added at the rate that applies on the invoice date and shown as a separate line."),
          R("Late payments carry interest at 8% a year above the base rate, charged for each day from the due date until the day the payment arrives."),
          A("If a payment is more than 15 days late, the supplier may pause the service after giving seven days' notice in writing to the customer's billing contact."),
          S("Either side may dispute an invoice in good faith within ten working days, and the undisputed part stays payable on time.")])
CODE = dict(
    code=True, old=dict(name="delivery.conf, saved 09:12", date=""), new=dict(name="delivery.conf, saved 14:40", date=""),
    rows=[S("# Delivery settings"), S('region = "north"'), C("timeout_seconds = [[30]]", "timeout_seconds = [[45]]"), S("retries = 3"),
          R('cache = "memory"'), A('cache = "disk"'), A('cache_path = "/var/cache/app/delivery/regional/north/current"'),
          S('allowed_hosts = ["app.example.test", "admin.example.test", "status.example.test", "files.example.test"]'), S('log_level = "info"')])
_DE_WORDS = dict(
    lang="de", sum_added=["{n} Zeile hinzugefügt", "{n} Zeilen hinzugefügt"], sum_removed=["{n} Zeile entfernt", "{n} Zeilen entfernt"], sum_also=["{n} entfernt", "{n} entfernt"],
    vs="Von {a} zu {b}", vs_new="Neu in {b}. Es gibt keine frühere Version.", vs_old="{a}. In {b} entfernt.",
    legend="Ansicht", split="Nebeneinander", unified="Eine Spalte", caption="Änderungen von {a} zu {b}",
    col_no="Zeile in {v}", col_sign="Änderung in {v}", added="Hinzugefügt", removed="Entfernt", absent="Nicht in dieser Version",
    unchanged=[["one", "{n} unveränderte Zeile"], ["other", "{n} unveränderte Zeilen"]],
    same_title="Keine Änderungen", same_lead="Beide Versionen sind gleich.", same_text="Nichts wurde hinzugefügt, entfernt oder geändert.",
    error_title="Noch kein Vergleich", error_lead="{v} konnte nicht geladen werden.", error_text="{v} ist bereit. Versuchen Sie es erneut, um beide zu vergleichen.", retry="Erneut versuchen",
    loading_text="Beide Versionen werden geladen…")
DE = dict(
    _DE_WORDS, old=dict(name="Version 3", date="12. März"), new=dict(name="Version 4", date="18. März"),
    rows=[S("Rückgaberichtlinie"),
          C("Sie können innerhalb von [[14 Tagen]] nach dem Kauf eine Erstattung beantragen.", "Sie können innerhalb von [[30 Tagen]] nach dem Kauf eine Erstattung beantragen."),
          S("Senden Sie die Anfrage von dem Konto, mit dem bestellt wurde."), S("Wir antworten innerhalb von zwei Werktagen."),
          S("Erstattungen gehen an die ursprüngliche Zahlungsart zurück."), S("Banküberweisungen können bis zu fünf Tage dauern."),
          R("Versandkosten werden nicht erstattet."), S("Geschenkkarten werden als Guthaben erstattet."),
          A("Reduzierte Artikel können gegen Guthaben zurückgegeben werden."), A("Melden Sie sich, wenn eine Erstattung nach zehn Tagen nicht angekommen ist.")])
_AR_WORDS = dict(
    lang="ar", dir="rtl", summary="أُضيفت 3 أسطر وحُذف سطران",
    vs="من {a} إلى {b}", vs_new="جديد في {b}. لا يوجد إصدار سابق.", vs_old="{a}. حُذف في {b}.",
    legend="طريقة العرض", split="جنبًا إلى جنب", unified="عمود واحد", caption="التغييرات من {a} إلى {b}",
    col_no="السطر في {v}", col_sign="التغيير في {v}", added="مُضاف", removed="محذوف", absent="غير موجود في هذا الإصدار",
    unchanged=[["zero", "لا أسطر دون تغيير"], ["one", "سطر واحد دون تغيير"], ["two", "سطران دون تغيير"], ["few", "{n} أسطر دون تغيير"], ["many", "{n} سطرًا دون تغيير"], ["other", "{n} سطر دون تغيير"]],
    same_title="لا تغييرات", same_lead="الإصداران متطابقان.", same_text="لم يُضف شيء ولم يُحذف شيء ولم يتغير شيء.",
    error_title="لا مقارنة بعد", error_lead="تعذّر تحميل {v}.", error_text="{v} جاهز. أعد المحاولة للمقارنة بينهما.", retry="أعد المحاولة",
    loading_text="جارٍ تحميل الإصدارين…")
_AR_V = dict(old=dict(name="الإصدار 3", date="12 مارس"), new=dict(name="الإصدار 4", date="18 مارس"))
AR = dict(
    _AR_WORDS, **_AR_V,
    rows=[S("سياسة الاسترداد"),
          C("يمكنك طلب استرداد المبلغ خلال [[14 يومًا]] من الشراء.", "يمكنك طلب استرداد المبلغ خلال [[30 يومًا]] من الشراء."),
          S("أرسل الطلب من الحساب الذي أجرى الطلبية."), S("نرد خلال يومي عمل."),
          S("يعود المبلغ إلى وسيلة الدفع الأصلية."), S("قد تستغرق التحويلات البنكية حتى خمسة أيام."),
          R("لا تُسترد تكاليف الشحن."), S("تُسترد بطاقات الهدايا كرصيد في المتجر."),
          A("يمكن إرجاع سلع التخفيضات مقابل رصيد في المتجر."), A("تواصل معنا إذا لم يصل المبلغ بعد عشرة أيام.")])
AR_CODE = dict(_AR_WORDS, **_AR_V, code=True, rows=CODE["rows"])
CONTENT = [
    dict(id="long", name="Long lines", m=LONG),
    dict(id="code", name="Code, scrolls sideways", m=CODE),
    dict(id="translated", name="Translated (German)", m=DE),
    dict(id="rtl", name="Right to left (Arabic)", m=AR),
]
RULES = [S("Studio rules"), C("The studio is open from [[8:00]] to 20:00 on weekdays.", "The studio is open from [[7:00]] to 20:00 on weekdays."),
         S("Sign in at the front desk when you arrive."), S("Keep the fire doors closed."), S("Book the large table at least a day ahead."), S("Return tools to the wall after use."),
         S("Label anything you leave to dry."), S("Wipe the benches before you go."), S("Food stays in the kitchen."), S("Guests are welcome for up to two hours."),
         S("Headphones only: no speakers."), S("Report a broken tool the same day."), S("Lockers are emptied on the last Friday of the month."), S("The last person out sets the alarm."),
         A("Weekend access needs a key card.")]
MANY = [C("[[Summer]] opening hours", "[[Winter]] opening hours"), C("Monday to Friday: 9:00 to [[18:00]]", "Monday to Friday: 9:00 to [[17:00]]"), C("Saturday: 10:00 to [[16:00]]", "Saturday: 10:00 to [[14:00]]"),
        R("Sunday: 11:00 to 15:00"), A("Sunday: closed"), S("Public holidays: closed"), C("Last entry is [[30]] minutes before closing.", "Last entry is [[45]] minutes before closing."),
        R("The garden stays open until dusk."), A("The garden closes with the building."), A("The café closes one hour earlier."), C("These hours apply from [[1 May]].", "These hours apply from [[1 November]].")]
SPACE = [S("Payment terms"), C("Fees are due[[  ]]within 30 days.", "Fees are due[[ ]]within 30 days.", "Spacing only"), C("Send invoices to the billing [[contact]].", "Send invoices to the billing [[team]].")]
NOTES = [A("Release notes"), A("Export a report as a spreadsheet."), A("Search now finds archived projects."), A("Fixed: reminders sent twice.")]
MOVED = [S("Refund policy"), R("Refunds go back to the original payment method.", "Moved to line 4"), S("You can ask for a refund within 30 days of purchase."), S("We reply within two working days."),
         A("Refunds go back to the original payment method.", "Moved from line 2"), A("Bank transfers can take up to five days.")]

CONTROLS = [
    dict(id="view", name="Starts as", default="split", options=[
        dict(id="split", name="Side by side", m={}), dict(id="unified", name="One column", m=dict(view="unified"))]),
]
PARTS = [
    dict(id="switch", name="Layout switch", on=True, m=dict(switch=True), off=dict(switch=False)),
    dict(id="numbers", name="Line numbers", on=True, m=dict(numbers=True), off=dict(numbers=False)),
    dict(id="dates", name="Version dates", on=True, m=dict(dates=True), off=dict(dates=False)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Signs and words", "+ and − with Added and Removed")
WIDTH_LABEL = "Container width"
ANATOMY_DEMO = dict(sel=1, rows=POLICY[:2] + [R("Shipping costs are not refunded."), A("Sale items can be returned for store credit.", "New in this draft")])
ANATOMY_BOX = ""
ANATOMY_SIDES = {"__sum": "left", "__switch": "right", "__col": "top", "__no": "left", "__sign": "left", "__text": "right", "__ins": "bottom", "__del": "bottom", "__tag": "bottom", "__void": "right"}
ANATOMY_PICK = {"__col": 2, "__no": 1, "__sign": 2, "__text": 3}
JS = dict(file="diff.js", parts=["*"], required=False,
          note="Without the script every line is shown, so nothing is hidden. Folding a long run of unchanged lines and the ug:toggle event need",
          facts="adds a button to each long run of unchanged lines that folds it and opens it again, says how many lines it holds in the page's language, and fires ug:toggle")


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel choices, then state, then the parts switched on.
    The page's render-diff.js composes the same way; tools/check.py compares the two."""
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
    """What render-diff.js needs to render exactly as render() does."""
    return dict(base=BASE, bones=BONES, icons={},
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
EDGES = [
    dict(id="sign-not-colour", title="A sign, not a colour", why="Green and red are the pair most often confused, and a tint disappears in print, in greyscale and in high contrast. A compare that only tints its lines says nothing to those readers.",
         rule="Every added line has a + and every removed line a − in a cell of its own, next to the text. The cell also holds the word, Added or Removed, as hidden text, so a screen reader says it. The tint is extra: take it away and nothing is lost.",
         ms=[{}]),
    dict(id="ins-del-semantics", title="Real ins and del", why="A span with a background is only paint. Copy the line, read it aloud or turn off the styles, and nobody can tell which words went and which came.",
         rule="Inside a changed line the words that differ are <del> on the older side and <ins> on the newer one. Each has a strike-through or an underline as well as its tint. Mark whole words, not single letters, so the change can be read.",
         ms=[dict(rows=[S("Refund policy"), C("You can ask for a refund within [[14 days]] of purchase.", "You can ask for a refund within [[30 days]] of purchase."),
                        C("We reply within [[two]] working days.", "We reply within [[three]] working days.")])]),
    dict(id="table-semantics", title="A table in both layouts", why="Two columns of divs look the same, but a screen reader can't say which version a line belongs to, and the one-column layout changes how rows are displayed, which makes some browsers forget they are a table.",
         rule="Each line is a row, and each version has its columns under a header that names it, so a cell is read with its version: “Version 4, 18 March: … within 30 days”. The headers stay in the markup when the one-column layout hides them. Every row and cell also carries its role, so the table survives the layout change.",
         ms=[{}, dict(view="unified")]),
    dict(id="line-numbers", title="Two sets of line numbers", why="After the first added or removed line the two versions no longer share numbers. One column of numbers is then wrong for one of them, and a reviewer quotes the wrong line.",
         rule="Each version keeps its own numbers, in cells of their own, so they are read with the line and can be left out of a copy (user-select: none). A side with no such line has no number and says “Not in this version”. Start from the real line number when the compare shows part of a document.",
         ms=[dict(start=[41, 41], rows=POLICY[1:])]),
    dict(id="unchanged-fold", title="Folding lines that did not change", why="In a long document two changes can sit two hundred lines apart. Left open, the reader scrolls past text that tells them nothing; cut out, they lose where they are.",
         rule="A run of four or more unchanged lines becomes a part of its own. diff.js gives it a button that says how many lines it holds, “12 unchanged lines”, with aria-expanded. Folding hides the lines and leaves the button. A run marked data-folded starts folded, unless it holds the selected line.",
         ms=[dict(rows=RULES, folded=True)]),
    dict(id="long-line", title="Long lines wrap", why="A sentence in a contract is often 200 characters. On one line it runs off the frame; cut short, the changed words may be the ones that are hidden.",
         rule="Lines wrap inside their column and the row grows, so side by side the two versions of a line still start level. The line number stays at the top of its line. Nothing is cut off with an ellipsis.",
         ms=[LONG]),
    dict(id="many-changes", title="When most lines changed", why="When nearly every line is tinted, the tint stops meaning anything and the eye has nowhere to start.",
         rule="The line above the frame gives the count in words, so the size of the change is known before reading. A changed line stays one row with its older wording beside it; lines only added or removed get a row of their own with an empty side. If almost nothing is the same, show the newer version alone and link to the older one.",
         ms=[dict(rows=MANY, old=dict(name="Summer hours", date="1 May"), new=dict(name="Winter hours", date="1 November"))]),
    dict(id="whitespace-only", title="A change you can't see", why="Two spaces became one, or a line ended in a space. The line is marked as changed and the reader can't find the difference, so they stop trusting the compare.",
         rule="The spaces are inside <del> and <ins> like any other change, and lines keep their spaces (white-space: pre-wrap), so the tint and the strike-through show where they are. A short tag beside the line says it in words: “Spacing only”.",
         ms=[dict(rows=SPACE)]),
    dict(id="new-file", title="Nothing to compare with", why="A document that is new has no older version. Side by side, half the frame would be an empty column.",
         rule="Set --stack and leave out the switch: the compare is one column at any width. Every line is an added line with its sign, and the line above says there is no earlier version. The older columns stay in the table, each saying “Not in this version”.",
         ms=[dict(only="new", rows=NOTES, old=dict(name="Earlier version", date=""), new=dict(name="Version 1", date="2 June"))]),
    dict(id="deleted", title="Removed in the newer version", why="A section that was deleted has nothing on the newer side. Showing nothing at all hides the fact that something went.",
         rule="The same as a new document, turned round: one column, every line a removed line with its sign, and the line above says in which version it was removed.",
         ms=[dict(only="old", rows=[R(x["t"]) for x in NOTES], old=dict(name="Version 6", date="2 June"), new=dict(name="Version 7", date="9 June"))]),
    dict(id="moved-block", title="A line that moved", why="A compare by line sees a move as one line removed and one added. Read that way, a reviewer checks the same sentence twice and may think something was deleted.",
         rule="The line is still shown where it left and where it arrived, with its sign in both places, because that is what happened to the text. A tag beside each says where the other end is: “Moved to line 4”, “Moved from line 2”. The line above counts it as moved. Only tag a move when the text is the same.",
         ms=[dict(rows=MOVED, summary="1 line moved, 1 line added")]),
    dict(id="layout-switch", title="Two layouts, no script", why="Side by side is best for comparing wording and one column for reading down. A switch that needs a script is one more thing to load, and breaks when it fails.",
         rule="Two native radios in a fieldset: one Tab stop, arrow keys choose. CSS reads the checked one with :has() and lays the same rows out the other way. Nothing is rendered twice, so there is no second copy for a screen reader to read.",
         ms=[{}, dict(view="unified")]),
    dict(id="scroll-region", title="Code scrolls in its own frame", why="Wrapping a configuration file changes what it looks like: an indented value on a second line reads as a new setting.",
         rule="With --code lines keep their spaces and don't wrap, in a monospace face. The frame scrolls sideways as a region named after the two versions, with tabindex=\"0\" and a focus ring, so ← and → scroll it. The page itself never scrolls sideways. Without --code there is no region and no extra Tab stop.",
         ms=[CODE]),
    dict(id="print", title="On paper", why="A tinted line prints as plain text on most printers, a dark theme prints pale ink on white, and a scrolling frame prints only the part that was on screen.",
         rule="An @media print rule sets the ink to black, drops the tints and the switch, lets the frame grow and wraps long lines. The signs, the underline and the strike-through carry the change. No line is split across two pages.",
         ms=[{}]),
    dict(id="no-script", title="Without the script", why="If a compare starts folded and the script that opens it is blocked, the hidden lines can never be read.",
         rule="The markup holds every line, open. diff.js adds the fold buttons, so there is never a button that does nothing, and a run marked data-folded only folds once the script is there to open it again. The layout switch and everything else is CSS.",
         ms=[dict(rows=RULES, folded=True, nojs=True)]),
    dict(id="touch-size", title="Touch targets", why="The lines of a compare are close together, and the controls between them are easy to make as small as the text.",
         rule="The layout options, the fold buttons and the retry link are 36px tall, and 44px where the pointer is coarse. The lines themselves do nothing when tapped, so text can be selected and copied.",
         ms=[dict(rows=RULES, folded=True)]),
    dict(id="translation", title="Longer when translated", why="German runs a third longer, and “3 lines added, 2 removed” built by gluing English words to numbers is wrong in most languages.",
         rule="Every label is text in the markup: the count, the layout names, the column headers, Added and Removed. Write the count as a whole sentence on the server. The fold button reads its words from data-one, data-other and the other plural forms, chosen by the language of the page.",
         ms=[dict(DE, folded=True)]),
    dict(id="rtl", title="Right to left", why="In Arabic and Hebrew the older version belongs on the right. Code is different: a file path or a setting reads left to right in every language.",
         rule="Set dir=\"rtl\" and the columns, the numbers and the rule between the versions turn round, because every edge is a logical property. With --code each line carries dir=\"ltr\", so code stays left to right inside a right-to-left page.",
         ms=[AR, AR_CODE]),
    dict(id="narrow", title="Narrow columns", why="Two versions side by side need about 560px. On a phone, or in a side panel, each would be a column of four words.",
         rule="The compare asks its container, not the screen. Under 560px it is always one column, the removed line above the added one, and the switch is hidden because there is nothing to choose. Nothing scrolls sideways unless it is code.",
         ms=[dict(width="narrow", sel=1)]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove every tint, so a compare that relies on them shows two identical columns.",
         rule="The signs and the words Added and Removed are text, and <ins> and <del> keep their underline and strike-through. The frame draws a CanvasText edge, the selected line a Highlight rule above and below, the chosen layout a Highlight fill and focus rings use Highlight.",
         ms=[dict(sel=1)]),
]
for _e in EDGES:
    if not any(x.get("width") for x in _e["ms"]):
        _e["wide"] = True   # two versions side by side need the full width of the page's edge grid

_PARA = "Refunds are available within 30 days of purchase for items that are unused and in their original packaging."
SPEC = dict(
    use=["Showing what changed between two versions of a text: a policy, a contract clause, a product description, a settings file.",
         "A history or review screen, where someone reads a change before they accept it or comment on it."],
    avoid=[("Comparing plans or products feature by feature", "a comparison table"),
           ("Editing the text, or choosing which side to keep line by line", "an editor with a merge tool; this one is for reading"),
           ("Two images or two designs", "a before and after slider"),
           ("A list of what happened and when", "a timeline or an activity log"),
           ("Changes to rows of data, cell by cell", "a table with the changed cells marked")],
    anatomy=[("Summary", "__sum", "Required", "What changed in words, then both versions by name and date."),
             ("Layout switch", "__switch", "Optional", "A <fieldset> of two native radios, shown when the container is 560px or wider."),
             ("Frame", "__scroll", "Required", "Holds the table. With --code it is a named region that scrolls sideways and takes focus."),
             ("Column header", "__col", "Required", "A <th scope=\"col\"> per column that names the version. Hidden to the eye in one column, always read."),
             ("Line number", "__no", "Optional", "Each version's own number, in its own cell."),
             ("Sign", "__sign", "Required", "+ or −, hidden from screen readers, with Added or Removed as hidden text."),
             ("Line", "__text", "Required", "The text of the line. Wraps, or keeps its spaces and scrolls with --code."),
             ("Changed words", "__ins", "Optional", "<ins> and <del> around the words that differ, underlined or struck through."),
             ("Tag", "__tag", "Optional", "A few words beside a line: “Spacing only”, “Moved to line 9”."),
             ("Missing side", "__void", "Optional", "One empty cell where a version has no such line. It says “Not in this version”."),
             ("Comment", "__remark", "Optional", "A row under the line it is about, in its own cell across both versions."),
             ("Fold button", "__fold", "Optional", "Added by diff.js to a long run of unchanged lines, with the number of lines.")],
    keys=[("Tab / Shift+Tab", "Moves to the layout switch (one stop: the chosen layout), then to each fold button in reading order. With code, the scrolling frame is a stop before them. Lines, numbers and signs are not stops."),
          ("← → ↑ ↓", "In the layout switch: chooses the other layout. On a focused code frame: ← and → scroll it sideways."),
          ("Enter / Space", "On a fold button: folds the unchanged lines or opens them again. Focus stays on the button. Enter on Try again follows it.")],
    sr=[("The summary", "“3 lines added, 2 removed. Version 3, 12 March to Version 4, 18 March.”"),
        ("The switch", "“Layout, group. Side by side, radio button, checked, 1 of 2.”"),
        ("The table", "“Changes from Version 3 to Version 4, table.” With code, first: “Changes from … , region.”"),
        ("A changed line", "“Line in Version 3: 2. Change in Version 3: Removed. Version 3, 12 March: You can ask for a refund within 14 days of purchase.” Then the same for Version 4, with Added."),
        ("An added line", "On the older side: “Not in this version”. On the newer side: “9. Added. Sale items can be returned for store credit.”"),
        ("The selected line", "The row is the current item: “current”."),
        ("A folded run", "“4 unchanged lines, button, collapsed.”"),
        ("Identical", "“No changes. The two versions are the same.”"),
        ("Error", "Said at once: “Version 3 could not be loaded. Version 4 is ready. Try again to compare the two.”"),
        ("Loading", "“Loading both versions…”, politely.")],
    responsive=[("Width", "720px at most, and never wider than its container."),
                ("From 560px", "Side by side: the older version at the start, the newer at the end, a changed line in one row. The switch is shown."),
                ("Under 560px", "One column: the removed line above the added one. The switch is hidden."),
                ("Code", "Lines don't wrap; the frame scrolls sideways as a named region. On paper they wrap."),
                ("Touch", "Layout options, fold buttons and the retry link are 44px tall."),
                ("Zoom 200%", "The container gets narrower in CSS pixels, so the compare turns into one column. Nothing is cut off."),
                ("High contrast", "Signs, underline and strike-through stay; the selected line and the chosen layout use Highlight.")],
    dos=[(dict(rows=[S("Refund policy"), R(_PARA.replace("30 days", "14 days")), A(_PARA)]), "Don't mark a whole paragraph as replaced when two words changed.",
          dict(rows=[S("Refund policy"), C(_PARA.replace("30 days", "[[14 days]]"), _PARA.replace("30 days", "[[30 days]]"))]), "Do keep the line and mark the words that differ."),
         (dict(old=dict(name="Old", date=""), new=dict(name="New", date="")), "Don't call them Old and New. Nobody knows which draft that is.",
          {}, "Do name both versions and say when each was saved."),
         (dict(rows=RULES, nojs=True), "Don't make people scroll past lines that are the same.",
          dict(rows=RULES, folded=True), "Do fold long unchanged runs and say how many lines they hold.")],
)
