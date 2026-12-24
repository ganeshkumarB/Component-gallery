"""Invoices, covered end to end: one anatomy for an invoice a customer or a finance user reads on screen (who it is
from and to, its number, dates and status, the line items in a real table, the totals, the terms and one or two
buttons), six looks, every state and the edge cases of money, dates and paper. Rendered by render() here and, in the
browser, by src/assets/js/render-invoice.js (a line-for-line port; tools/check.py compares the two).

Anatomy:  <article class="inv-{look} inv-{look}--{status}" aria-labelledby="{uid}-title" [lang] [dir]>
            <div __sheet>
              <header __head>
                <p __brand> [<span __mark aria-hidden>N</span>] <span __seller> </p>
                <div __id> <h2 __title id="{uid}-title">Invoice <span __no>INV-2041</span></h2>
                           <p __status> <svg> <span __state>Overdue</span> [<span __when>by 12 days</span>] </p> </div>
              </header>
              [<div __summary>
                 [<p __due> <span __due-label>Amount due</span> <span __figure>$6,386.75 <span __cur>USD</span></span>
                            <span __by>Due <time datetime></span> </p>]
                 [<div __actions> <button __btn[ --primary] type="button"> ×2 </div>] </div>]
              [<div __parties> <div __party> <p __label>From</p> <p __addr> <span __org> <span __ln>… </p> </div> ×2 </div>]
              [<dl __facts> <div __fact> <dt __label>Issued</dt> <dd __value> <time datetime> </dd> </div> … </dl>]
              <table __table> <caption __caption[ __sr]>
                <thead __thead> <tr> <th __col scope="col"> <th __col --qty> <th __col --unit> <th __col --amt> </tr> </thead>
                <tbody __body> <tr __line> <th __item scope="row"> <span __name> [<span __desc>] <span __calc> </th>
                                           <td __qty> <td __unit> <td __amt> </tr> … </tbody> </table>
              <dl __totals> <div __sum> <dt>Subtotal</dt> <dd> </div> … <div __sum --due> <dt>Amount due <span __cur>USD</span></dt> <dd> </div> </dl>
              [<p __terms>]
            </div>
          </article>
Loading: <article --loading> <div __sheet aria-busy="true"> <div __bones aria-hidden> … </div> </div> <p __sr role="status"> </article>
No script. Every figure is worked out from the lines in whole cents, so an invoice drawn here always adds up. Under
400px of container width the Qty and Unit price columns fold into a labelled line under each description (__calc), so
the table stays a table and nothing scrolls sideways.
"""
import html as _h
import re as _re

SVG = ('<svg aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
       'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>')
ICONS = {
    "unpaid": '<circle cx="12" cy="12" r="9"/>',
    "overdue": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "part": '<circle cx="12" cy="12" r="9"/><path d="M12 3a9 9 0 0 0 0 18z" fill="currentColor"/>',
    "paid": '<circle cx="12" cy="12" r="9"/><path d="m8 12.5 3 3 5-6"/>',
    "draft": '<path d="M4 20h4L19 9l-4-4L4 16z"/>',
    "down": '<path d="M12 4v11"/><path d="m7 11 5 5 5-5"/><path d="M5 20h14"/>',
}
STATUSES = ["unpaid", "overdue", "part", "paid", "draft"]
_HIDE = "position: absolute; width: 1px; height: 1px; margin: 0; padding: 0; overflow: hidden; clip-path: inset(50%); white-space: nowrap; border: 0;"


def svg(name, size=16):
    return SVG.replace("{s}", str(size)).replace("{p}", ICONS[name])


# ------------------------------------------------------------------ looks (the skin over the anatomy)
# vars: the look's private colours and shape on the root (--_bg the sheet's fill, --_fg ink, --_mut muted ink, --_bd
# hairlines and frame, --_bw frame width, --_r frame corner, --_sh shadow, --_pad / --_padn the sheet's padding (wide,
# narrow), --_gap the space between sections, --_st the status colour, --_tr the status tag's corner, --_fr / --_mkbg /
# --_mkfg the seller mark, --_ts the title's size, --_sbg / --_sfg / --_smut / --_sp / --_rc the summary's fill, ink,
# muted ink, padding and corner, --_fig the amount's size, --_acc / --_on / --_acch the primary button, --_cta the
# other button's edge, --_cr their corner, --_bh their height, --_ring focus, --_rule / --_rw the rule under the
# column headers and over the amount due, --_py a line's padding, --_ds the amount due row's size).
# extra: further rules, {c} = the look. forced: more rules inside the forced-colors block.
_BAND = ("background-color: var(--fg, #111318); color: var(--bg, #ffffff); --_bg: var(--fg, #111318); --_fg: var(--bg, #ffffff); "
         "--_mut: color-mix(in srgb, var(--bg, #ffffff) 90%, var(--fg, #111318)); --_st: var(--bg, #ffffff); --_mkbg: var(--bg, #ffffff); --_mkfg: var(--fg, #111318); "
         "--_acc: var(--bg, #ffffff); --_on: var(--fg, #111318); --_acch: color-mix(in srgb, var(--bg, #ffffff) 85%, var(--fg, #111318)); --_cta: var(--bg, #ffffff); --_ring: var(--bg, #ffffff);")
LOOKS = [
    dict(id="paper", name="Paper", family="Classic",
         vars="--_sh: var(--shadow-sm, 0 1px 2px rgba(16, 24, 40, 0.06));",
         note="A white sheet with a hairline edge: the seller at the top, the amount due and the buttons in one quiet strip, then the addresses, the dates and a table ruled with hairlines. The reference invoice for a customer portal or a billing page."),
    dict(id="ledger", name="Ledger", family="Document",
         vars=("--_bg: transparent; --_bw: 0px; --_r: 0; --_pad: 0px; --_padn: 0px; --_sbg: transparent; --_sp: 0px; --_ts: 20px; --_rule: var(--fg, #111318); --_rw: 2px; "
               "--_acc: var(--fg, #111318); --_on: var(--bg, #ffffff); --_acch: var(--fg-hover, #2a2d36); --_cr: 4px; --_fr: 0; --_mkbg: transparent; --_mkfg: var(--fg, #111318);"),
         extra=[".{c}__head { align-items: flex-end; padding-block-end: calc(16px * var(--_k)); border-block-end: 2px solid var(--_fg); }",
                ".{c}__mark { border: 1.5px solid var(--_fg); }  .{c}__status { padding: 0; background: none; }",
                ".{c}__label, .{c}__col, .{c}__due-label { font-size: 11px; letter-spacing: .06em; text-transform: uppercase; }",
                ".{c}__facts { padding-block: calc(14px * var(--_k)); border-block: 1px solid var(--_bd); }",
                ".{c}__sum--due { padding-block-end: calc(8px * var(--_k)); border-block-end: 3px double var(--_fg); }",
                ".{c}__btn:not(.{c}__btn--primary) { padding-inline: 2px; border-color: transparent; text-decoration: underline; text-underline-offset: 3px; }"],
         forced=".{c}__sheet, .{c}__status { border: 0; } .{c}__head, .{c}__sum--due { border-color: CanvasText; }",
         note="No sheet, no fill and no colour: ink rules, small capitals for the labels and a double rule under the amount due, as in a ledger. The status is a word beside its icon and the second button is underlined text. For documents, statements and plain billing pages."),
    dict(id="split", name="Split header", family="Inverted",
         vars=("--_r: 14px; --_sbg: var(--fg, #111318); --_sfg: var(--bg, #ffffff); --_smut: color-mix(in srgb, var(--bg, #ffffff) 90%, var(--fg, #111318)); --_sp: 0px; --_rc: 0; --_fig: 28px; "
               "--_sh: var(--shadow-sm, 0 1px 2px rgba(16, 24, 40, 0.06));"),
         extra=[".{c}__sheet { overflow: hidden; }",
                ".{c}__head, .{c}__summary { margin-inline: calc(var(--_pad) * var(--_k) * -1); padding-inline: calc(var(--_pad) * var(--_k)); " + _BAND + " }",
                ".{c}__head { margin-block-start: calc(var(--_pad) * var(--_k) * -1); padding-block: calc(var(--_pad) * var(--_k)); }",
                ".{c}__summary { margin-block-start: calc(var(--_gap) * var(--_k) * -1); padding-block: 0 calc(var(--_pad) * var(--_k)); }",
                "@media print { .{c}__summary { margin-block-start: 0; } }"],
         forced=".{c}__summary { border: 0; border-block-end: 1px solid CanvasText; }",
         note="The seller, the number, the status, the amount due and the buttons sit in one block in the page's colours swapped: dark on a light page, light on a dark one. Fill and ink both come from the tokens, so they flip together, and the status there is told by its word and icon alone. Below it, the addresses and the lines on a plain sheet."),
    dict(id="summary", name="Summary first", family="Hero",
         vars="--_r: 16px; --_gap: 24px; --_sbg: transparent; --_sp: 0px; --_rc: 0; --_fig: 40px; --_ts: 14px; --_bh: 44px; --_fr: 6px; --_ds: 14px;",
         extra=[".{c}__head { align-items: center; }  .{c}__mark { width: 24px; height: 24px; font-size: 12px; }  .{c}__id { display: flex; flex-wrap: wrap; align-items: center; gap: 4px 10px; }",
                ".{c}__summary { display: grid; grid-template-columns: minmax(0, 1fr); gap: calc(16px * var(--_k)); padding-block-end: calc(24px * var(--_k)); border-block-end: 1px solid var(--_bd); }",
                ".{c}__due { gap: 4px; }  .{c}__figure { letter-spacing: -.03em; }",
                ".{c}__actions { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 150px), 1fr)); }",
                ".{c}__parties, .{c}__facts, .{c}__table, .{c}__totals, .{c}__terms { font-size: 13px; }",
                "@container (max-width: 400px) { .{c}__figure { font-size: 32px; } }"],
         note="The answer first: how much, by when, and the button to pay, in the largest type on the page with two full-width buttons under it. The document itself follows in smaller type under a hairline. For a customer who opens the invoice to pay it, not to read it."),
    dict(id="grid", name="Ruled form", family="Tabular",
         vars="--_r: 6px; --_pad: 0px; --_padn: 0px; --_gap: 0px; --_sp: 12px; --_rc: 0; --_tr: 4px; --_fr: 4px; --_cr: 4px; --_fig: 20px; --_ts: 16px; --_py: 8px;",
         extra=[".{c} { font-size: 13px; }  .{c}__sheet { overflow: hidden; }",
                ".{c}__head, .{c}__terms { padding: calc(14px * var(--_k)) 12px; }  .{c}__summary, .{c}__parties, .{c}__facts, .{c}__table, .{c}__terms { border-block-start: 1px solid var(--_bd); }",
                # the rule between two cells is the 1px gap: it runs down between columns and across between stacked cells
                ".{c}__parties, .{c}__facts { gap: 1px; background-color: var(--_bd); }  .{c}__party, .{c}__fact { padding: calc(10px * var(--_k)) 12px; background-color: var(--_bg); }  .{c}__fact { flex: 1 1 96px; }",
                ".{c}__col, .{c}__item, .{c}__qty, .{c}__unit, .{c}__amt { padding-inline: 12px; }  .{c}__col:not(:last-child), .{c}__line > :not(:last-child) { border-inline-end: 1px solid var(--_bd); }",
                ".{c}__col, .{c}__sum--due { --_mut: var(--_smut); background-color: var(--_sbg); }  .{c}__col { padding-block: calc(8px * var(--_k)); }  .{c}__caption:not(.{c}__sr) { padding: calc(8px * var(--_k)) 12px; }",
                ".{c}__totals { width: 100%; gap: 0; }  .{c}__sum { justify-content: flex-end; padding: calc(7px * var(--_k)) 12px; border-block-end: 1px solid var(--_bd); }  .{c}__sum > dd { min-width: 96px; }",
                ".{c}__sum--due { margin: 0; padding-block: calc(9px * var(--_k)); border: 0; }"],
         forced=".{c}__party, .{c}__fact, .{c}__sum { border: 1px solid CanvasText; }",
         note="Every fact in its own ruled cell, like a printed form: the addresses side by side, the dates in boxes, column rules through the lines and grey bands for the headers and the amount due. Tighter, at 13px. For finance teams who check one invoice against another."),
    dict(id="brutalist", name="Brutalist", family="Playful",
         vars=("--_bg: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); --_bd: var(--fg, #111318); --_bw: 2px; --_r: 0; --_sh: 4px 4px 0 var(--fg, #111318); --_tr: 0; --_fr: 0; --_cr: 0; --_rc: 0; --_rw: 2px; "
               "--_sbg: #ffd23f; --_sfg: #111318; --_smut: #3d4048; --_acc: #111318; --_on: #ffd23f; --_acch: #2a2d36; --_cta: #111318; --_ring: #111318; "
               "--_mkfg: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05);"),
         extra=['.{c} { font-family: ui-monospace, "SF Mono", Menlo, monospace; font-size: 13px; }',
                ".{c}__summary { border: 2px solid #111318; }  .{c}__btn { border-width: 2px; }",
                ".{c}__status { padding-block: 0; border: 2px solid currentColor; }  .{c}__title { letter-spacing: 0; text-transform: uppercase; }"],
         note="Monospace on cream in a 2px frame with a hard shadow and ink rules; the amount due sits in a yellow box with dark ink in both themes. Loud on purpose: a product with a personality, one invoice per page."),
]
FAMILIES = ["Classic", "Document", "Inverted", "Hero", "Tabular", "Playful"]

_DEF = ("--_bg: var(--bg, #ffffff); --_fg: var(--fg, #111318); --_mut: var(--muted, #666e7b); --_bd: var(--line, #e5e7eb); --_bw: 1px; --_r: 12px; --_sh: none; --_pad: 24px; --_padn: 16px; --_gap: 20px; "
        "--_st: var(--_fg); --_tr: 999px; --_fr: 8px; --_mkbg: var(--fg, #111318); --_mkfg: var(--bg, #ffffff); --_ts: 18px; "
        "--_sbg: var(--bg-2, #f4f5f7); --_sfg: var(--_fg); --_smut: color-mix(in srgb, var(--fg, #111318) 70%, var(--bg-2, #f4f5f7)); --_sp: 16px; --_rc: 10px; --_fig: 24px; "
        "--_acc: var(--accent, #2f62e8); --_on: var(--on-accent, #ffffff); --_acch: color-mix(in srgb, var(--accent, #2f62e8) 86%, var(--fg, #111318)); --_cta: var(--muted, #666e7b); --_cr: 8px; --_bh: 36px; "
        "--_ring: var(--accent, #2f62e8); --_rule: var(--_bd); --_rw: 1px; --_py: 10px; --_ds: 16px;")
_PRINT = ("--_pad: 0px; --_sp: 0px; --_bg: #fff; --_fg: #000; --_mut: #444; --_smut: #444; --_sfg: #000; --_sbg: transparent; --_bd: #999; --_rule: #000; --_st: #000; --_mkbg: #000; --_mkfg: #fff; "
          "background: none; color: #000; box-shadow: none;")


def look_css(L):
    c = f"inv-{L['id']}"
    lines = [
        ".{c} { --_k: var(--density, 1); " + _DEF + " " + L["vars"] + " position: relative; container-type: inline-size; box-sizing: border-box; width: 560px; max-width: 100%; "
        "color: var(--fg, #111318); font-size: 14px; line-height: 20px; text-align: start; }",
        # the status is a word and an icon; its colour is one variable, set by the modifier on the root
        ".{c}--paid { --_st: var(--success, #067647); }  .{c}--overdue { --_st: var(--warning, #b54708); }  .{c}--part { --_st: var(--accent, #2f62e8); }  .{c}--draft { --_st: var(--muted, #666e7b); }",
        ".{c}__sheet { display: grid; grid-template-columns: minmax(0, 1fr); gap: calc(var(--_gap) * var(--_k)); padding: calc(var(--_pad) * var(--_k)); border: var(--_bw) solid var(--_bd); "
        "border-radius: var(--_r); background: var(--_bg); color: var(--_fg); box-shadow: var(--_sh); }",
        # who it is from, what it is and where it stands
        ".{c}__head { display: flex; flex-wrap: wrap; align-items: flex-start; justify-content: space-between; gap: 12px 16px; }",
        ".{c}__brand { display: inline-flex; align-items: center; gap: 10px; min-width: 0; margin: 0; font-weight: 600; overflow-wrap: anywhere; }",
        ".{c}__mark { flex: none; display: grid; place-items: center; box-sizing: border-box; width: 32px; height: 32px; border-radius: var(--_fr); background: var(--_mkbg); color: var(--_mkfg); font-size: 14px; font-weight: 700; line-height: 1; }",
        ".{c}__id { display: grid; justify-items: end; gap: 6px; margin-inline-start: auto; text-align: end; }",
        ".{c}__title { margin: 0; font-size: var(--_ts); font-weight: 600; line-height: 1.3; letter-spacing: -.01em; }  .{c}__no { color: var(--_mut); font-weight: 400; font-variant-numeric: tabular-nums; white-space: nowrap; }",
        ".{c}__status { display: inline-flex; flex-wrap: wrap; align-items: center; gap: 0 6px; margin: 0; padding: 2px 10px 2px 8px; border-radius: var(--_tr); background: color-mix(in srgb, var(--_st) 12%, var(--_bg)); "
        "color: color-mix(in srgb, var(--_st) 80%, var(--_fg)); font-size: 12px; font-weight: 600; line-height: 20px; text-align: start; }",
        ".{c}__status > svg { flex: none; }  .{c}__when { font-weight: 400; }",
        # the amount due, when, and the one or two things to do about it
        ".{c}__summary { --_mut: var(--_smut); display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: calc(12px * var(--_k)) 16px; padding: calc(var(--_sp) * var(--_k)); "
        "border-radius: var(--_rc); background: var(--_sbg); color: var(--_sfg); }",
        ".{c}__due { display: grid; gap: 2px; min-width: 0; margin: 0; }  .{c}__due-label, .{c}__by { color: var(--_mut); font-size: 13px; }",
        ".{c}__figure { font-size: var(--_fig); font-weight: 700; line-height: 1.2; letter-spacing: -.02em; font-variant-numeric: tabular-nums; overflow-wrap: anywhere; }",
        ".{c}__cur { color: var(--_mut); font-size: 12px; font-weight: 500; letter-spacing: .02em; }",
        ".{c}__actions { display: flex; flex-wrap: wrap; gap: 8px; }",
        ".{c}__btn { display: inline-flex; align-items: center; justify-content: center; gap: 6px; box-sizing: border-box; min-height: var(--_bh); padding: 4px 14px; border: 1px solid var(--_cta); border-radius: var(--_cr); "
        "background: var(--_bb, transparent); color: var(--_bf, inherit); font-family: inherit; font-size: 14px; font-weight: 600; line-height: 20px; white-space: nowrap; cursor: pointer; transition: background-color .15s; }",
        ".{c}__btn:hover { background: var(--_bhov, color-mix(in srgb, currentColor 9%, transparent)); }",
        ".{c}__btn:active { background: var(--_bhov, color-mix(in srgb, currentColor 16%, transparent)); translate: 0 1px; }",
        ".{c}__btn--primary { --_bb: var(--_acc); --_bhov: var(--_acch); --_bf: var(--_on); border-color: var(--_acc); }",
        ".{c}__btn:focus-visible { outline: 2px solid var(--_ring); outline-offset: 2px; }",
        # from and to, then the dates
        ".{c}__parties { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: calc(16px * var(--_k)); }",
        ".{c}__label { margin: 0 0 2px; color: var(--_mut); font-size: 12px; font-weight: 500; line-height: 18px; }",
        ".{c}__addr { display: grid; margin: 0; overflow-wrap: anywhere; }  .{c}__org { font-weight: 600; }",
        ".{c}__facts { display: flex; flex-wrap: wrap; gap: calc(12px * var(--_k)) 32px; margin: 0; }  .{c}__value { margin: 0; font-weight: 500; font-variant-numeric: tabular-nums; overflow-wrap: anywhere; }",
        # the lines: a real table. Money sits at the inline end in tabular figures and never wraps; descriptions do
        ".{c}__table { width: 100%; border-collapse: collapse; font-variant-numeric: tabular-nums; }",
        ".{c}__caption { padding-block-end: calc(8px * var(--_k)); font-weight: 600; text-align: start; }",
        ".{c}__col { padding: 0 0 calc(8px * var(--_k)); border-block-end: var(--_rw) solid var(--_rule); color: var(--_mut); font-size: 12px; font-weight: 500; line-height: 18px; text-align: start; white-space: nowrap; }",
        ".{c}__item, .{c}__qty, .{c}__unit, .{c}__amt { padding: calc(var(--_py) * var(--_k)) 0; border-block-end: 1px solid var(--_bd); font-weight: 400; vertical-align: top; }",
        ".{c}__item { text-align: start; overflow-wrap: anywhere; }  .{c}__name { display: block; font-weight: 500; }",
        ".{c}__col--qty, .{c}__col--unit, .{c}__col--amt, .{c}__qty, .{c}__unit, .{c}__amt { padding-inline-start: 16px; text-align: end; white-space: nowrap; }",
        ".{c}__desc, .{c}__calc { color: var(--_mut); font-size: 13px; }  .{c}__desc { display: block; }  .{c}__calc { display: none; }",
        # the totals: label and figure pairs under the Amount column, and the amount due is the heaviest row
        ".{c}__totals { display: grid; gap: calc(6px * var(--_k)); justify-self: end; box-sizing: border-box; width: min(100%, 300px); margin: 0; font-variant-numeric: tabular-nums; }",
        ".{c}__sum { display: flex; align-items: baseline; justify-content: space-between; gap: 16px; }  .{c}__sum > dt { color: var(--_mut); }  .{c}__sum > dd { margin: 0; text-align: end; white-space: nowrap; }",
        ".{c}__sum--due { margin-block-start: calc(4px * var(--_k)); padding-block-start: calc(10px * var(--_k)); border-block-start: var(--_rw) solid var(--_rule); font-size: var(--_ds); font-weight: 700; }  .{c}__sum--due > dt { color: inherit; }",
        ".{c}__terms { margin: 0; color: var(--_mut); font-size: 13px; overflow-wrap: break-word; }",
        ".{c}__sr { " + _HIDE + " }",
        # loading: bones at the sheet's size, hidden from screen readers, with one sentence said instead
        ".{c}__bones { display: grid; gap: calc(14px * var(--_k)); }",
        ".{c}__bone { display: block; height: 12px; border-radius: 6px; background: color-mix(in srgb, currentColor 14%, transparent); animation: {c}-wait 1.4s ease-in-out infinite alternate; }",
        ".{c}__bone--head { width: 44%; height: 20px; }  .{c}__bone--fig { width: 60%; height: 36px; margin-block-end: calc(10px * var(--_k)); }  .{c}__bone--short { width: 62%; }",
        "@keyframes {c}-wait { to { opacity: .45; } }",
    ]
    lines += L.get("extra", [])
    lines += [
        # a narrow container: less padding and full-width buttons, then the two middle columns fold into each description
        "@container (max-width: 460px) { .{c}__sheet { --_pad: var(--_padn); } .{c}__id { justify-items: start; margin-inline-start: 0; text-align: start; } .{c}__actions { flex: 1 1 100%; } .{c}__btn { flex: 1 1 auto; } }",
        "@container (max-width: 400px) { .{c}__col--qty, .{c}__col--unit, .{c}__qty, .{c}__unit { display: none; } .{c}__calc { display: flex; flex-wrap: wrap; gap: 0 12px; } "
        ".{c}__parties { grid-template-columns: minmax(0, 1fr); } .{c}__totals { width: 100%; } }",
        "@media (pointer: coarse) { .{c}__btn { min-height: 44px; } }",
        "@media (prefers-reduced-motion: reduce) { .{c}__bone { animation: none; } .{c}__btn { transition: none; } .{c}__btn:active { translate: none; } }",
        "@media (forced-colors: active) { .{c}__sheet, .{c}__summary, .{c}__status, .{c}__mark { border: 1px solid CanvasText; } .{c}__btn { border-color: ButtonText; } .{c}__btn--primary { border-width: 3px; } "
        ".{c}__bone { background: GrayText; } .{c}__btn:focus-visible { outline-color: Highlight; } " + L.get("forced", "") + " }",
        # paper: black ink on white whatever the theme, no buttons, no shadow, and no line or totals block split across pages
        "@media print { .{c} { width: auto; max-width: none; } .{c}__sheet, .{c}__head, .{c}__summary { " + _PRINT + " } .{c}__sheet, .{c}__summary { border-width: 0; } .{c}__actions { display: none; } "
        ".{c}__thead { display: table-header-group; } .{c}__line, .{c}__totals { break-inside: avoid; } }",
    ]
    return "\n".join(x.replace("{c}", c) for x in lines)


# ------------------------------------------------------------------ the content model and its renderer
# Every company, person, address and amount here is invented. Amounts are whole cents (or whole yen); money() writes
# them in the invoice's format, and the totals are worked out from the lines, so they always add up.
def _d(iso, text, **kw):
    return dict(iso=iso, text=text, **kw)


def _l(name, desc, qty, unit):
    return dict(name=name, desc=desc, qty=qty, unit=unit)


NB = "\u00a0"
MINUS = "\u2212"
USD = dict(before="$", after="", group=",", point=".", digits=2, minus=MINUS, code="USD")
LINES = [
    _l("Brand workshop", "Two days on site with the leadership team", 2, 120000),
    _l("Website design", "Home, pricing and five inner pages", 1, 320000),
    _l("Hosting", "12 months, billed in advance", 12, 2500),
]

BASE = dict(
    title="Invoice", number="INV-2041", mark="N",
    seller=dict(label="From", name="Northfold Studio", lines=["14 Harbour Lane", "Brightwater"]),
    buyer=dict(label="Billed to", name="Marlowe Dental Group", lines=["Priya Raman", "8 Mill Street", "Eastbrook"]),
    issued=_d("2026-05-15", "15 May 2026"), due=_d("2026-06-14", "14 Jun 2026"),
    issued_label="Issued", due_date_label="Due", ref_label="Reference", ref="PO-7731",
    status="unpaid", days_late=12,
    status_labels=dict(unpaid="Unpaid", overdue="Overdue", part="Part paid", paid="Paid", draft="Draft"),
    status_notes=dict(unpaid="", overdue="by {days} days", part="{paid} received", paid="on {date}", draft="not sent"),
    sum_labels=dict(unpaid="Amount due", overdue="Amount due", part="Amount due", paid="Amount paid", draft="Total"),
    sum_notes=dict(unpaid="Due {due}", overdue="Was due {due}", part="Balance due {due}", paid="Nothing left to pay", draft="Not sent yet"),
    acts=dict(pay="Pay invoice", send="Send invoice", receipt="Download receipt", pdf="Download PDF"),
    caption="Line items", cols=["Description", "Qty", "Unit price", "Amount"],
    lines=LINES, money=USD,
    subtotal_label="Subtotal", discount=dict(label="Discount", rate="10%", bp=1000), tax=dict(label="Sales tax", rate="8.25%", bp=825),
    total_label="Total", paid_label="Paid {date}", due_label="Amount due",
    paid_on=_d("2026-06-09", "9 Jun 2026", method="Bank transfer"),
    payments=[_d("2026-06-02", "2 Jun 2026", method="Bank transfer", amount=300000)],
    terms="Payment within 30 days by bank transfer. Quote INV-2041 as the reference.",
    loading_text="Loading invoice…",
    mark_on=True, summary_on=True, actions_on=True, parties_on=True, facts_on=True, ref_on=False, items_on=True, desc_on=True,
    discount_on=False, tax_on=True, terms_on=True, caption_on=False, loading=False,
)


def esc(s):
    return _h.escape(str(s))


def fill(tpl, **kw):
    for k, v in kw.items():
        tpl = tpl.replace("{" + k + "}", v)
    return tpl


def money(n, f):
    """An amount in whole minor units, written in the invoice's format: 638675 -> $6,386.75."""
    neg = n < 0
    n = abs(n)
    p = 10 ** f["digits"]
    s, frac = str(n // p), n % p
    groups = []
    while len(s) > 3:
        groups.insert(0, s[-3:])
        s = s[:-3]
    groups.insert(0, s)
    out = f["group"].join(groups)
    if f["digits"]:
        out += f["point"] + str(frac).rjust(f["digits"], "0")
    return (f["minus"] if neg else "") + f["before"] + out + f["after"]


def share(n, bp):
    """bp hundredths of a percent of n, rounded half up, in whole numbers only (so the browser gets the same figure)."""
    return (n * bp + 5000) // 10000


def when(d):
    return f'<time datetime="{d["iso"]}">{esc(d["text"])}</time>'


def render(look, m, uid="invoice"):
    """HTML for one look in one state. m is BASE updated with the control, state, content and parts."""
    m = {**BASE, **m}
    c = f"inv-{look['id']}"
    st = m["status"] if m["status"] in STATUSES else "unpaid"
    f = m["money"]
    attrs = ""
    if m.get("lang"):
        attrs += f' lang="{m["lang"]}"'
    if m.get("dir"):
        attrs += f' dir="{m["dir"]}"'
    if m.get("loading"):
        bones = "".join(f'<span class="{c}__bone{mod}"></span>' for mod in (f" {c}__bone--head", f" {c}__bone--fig", "", "", f" {c}__bone--short"))
        return "\n".join([
            f'<article class="{c} {c}--loading"{attrs}>',
            f'  <div class="{c}__sheet" aria-busy="true">',
            f'    <div class="{c}__bones" aria-hidden="true">{bones}</div>',
            "  </div>",
            # beside the busy sheet, never inside it: a busy region silences the live regions it holds
            f'  <p class="{c}__sr" role="status">{esc(m["loading_text"])}</p>',
            "</article>"])
    # the sums, in whole minor units
    sub = sum(x["qty"] * x["unit"] for x in m["lines"])
    disc = share(sub, m["discount"]["bp"]) if m.get("discount_on") else 0
    tax = share(sub - disc, m["tax"]["bp"]) if m.get("tax_on") else 0
    total = sub - disc + tax
    if st == "paid":
        pays = [{**m["paid_on"], "amount": total}]
    elif st == "part":
        pays = m["payments"]
    else:
        pays = []
    got = sum(p["amount"] for p in pays)
    due = total - got
    out = [f'<article class="{c} {c}--{st}" aria-labelledby="{uid}-title"{attrs}>', f'  <div class="{c}__sheet">']
    # head: the seller, the title with the number, the status in words
    mark = f'<span class="{c}__mark" aria-hidden="true">{esc(m["mark"])}</span>' if m.get("mark_on") and m["mark"] else ""
    out.append(f'    <header class="{c}__head">')
    out.append(f'      <p class="{c}__brand">{mark}<span class="{c}__seller">{esc(m["seller"]["name"])}</span></p>')
    out.append(f'      <div class="{c}__id">')
    out.append(f'        <h2 class="{c}__title" id="{uid}-title">{esc(m["title"])} <span class="{c}__no">{esc(m["number"])}</span></h2>')
    note = m["status_notes"][st]
    if note:
        note = esc(fill(note, days=str(m["days_late"]), paid=money(got, f))).replace("{date}", when(pays[-1]) if pays else "")
        note = f' <span class="{c}__when">{note}</span>'
    out.append(f'        <p class="{c}__status">{svg(st, 14)}<span class="{c}__state">{esc(m["status_labels"][st])}</span>{note}</p>')
    out += ["      </div>", "    </header>"]
    # summary: the amount, when it is due, and the buttons
    if m.get("summary_on") or m.get("actions_on"):
        out.append(f'    <div class="{c}__summary">')
        if m.get("summary_on"):
            by = esc(m["sum_notes"][st]).replace("{due}", when(m["due"]))
            out.append(f'      <p class="{c}__due"><span class="{c}__due-label">{esc(m["sum_labels"][st])}</span> '
                       f'<span class="{c}__figure">{esc(money(total if st == "paid" else due, f))} <span class="{c}__cur">{esc(f["code"])}</span></span> '
                       f'<span class="{c}__by">{by}</span></p>')
        if m.get("actions_on"):
            first = "receipt" if st == "paid" else "send" if st == "draft" else "pay"
            lead = (f'<button class="{c}__btn" type="button">{svg("down")}' if st == "paid" else f'<button class="{c}__btn {c}__btn--primary" type="button">')
            out.append(f'      <div class="{c}__actions">{lead}{esc(m["acts"][first])}</button>'
                       f'<button class="{c}__btn" type="button">{svg("down")}{esc(m["acts"]["pdf"])}</button></div>')
        out.append("    </div>")
    if m.get("parties_on"):
        out.append(f'    <div class="{c}__parties">')
        for key in ("seller", "buyer"):
            p = m[key]
            lns = "".join(f'<span class="{c}__ln">{esc(x)}</span>' for x in p["lines"])
            out.append(f'      <div class="{c}__party"><p class="{c}__label">{esc(p["label"])}</p><p class="{c}__addr"><span class="{c}__org">{esc(p["name"])}</span>{lns}</p></div>')
        out.append("    </div>")
    if m.get("facts_on"):
        facts = [(m["issued_label"], when(m["issued"])), (m["due_date_label"], when(m["due"]))]
        if m.get("ref_on") and m["ref"]:
            facts.append((m["ref_label"], esc(m["ref"])))
        out.append(f'    <dl class="{c}__facts">' + "".join(
            f'<div class="{c}__fact"><dt class="{c}__label">{esc(k)}</dt><dd class="{c}__value">{v}</dd></div>' for k, v in facts) + "</dl>")
    if m.get("items_on"):
        cols = m["cols"]
        cap = f"{c}__caption" + ("" if m.get("caption_on") else f" {c}__sr")
        out.append(f'    <table class="{c}__table">')
        out.append(f'      <caption class="{cap}">{esc(m["caption"])}</caption>')
        out.append(f'      <thead class="{c}__thead"><tr><th class="{c}__col" scope="col">{esc(cols[0])}</th><th class="{c}__col {c}__col--qty" scope="col">{esc(cols[1])}</th>'
                   f'<th class="{c}__col {c}__col--unit" scope="col">{esc(cols[2])}</th><th class="{c}__col {c}__col--amt" scope="col">{esc(cols[3])}</th></tr></thead>')
        out.append(f'      <tbody class="{c}__body">')
        for x in m["lines"]:
            unit = esc(money(x["unit"], f))
            desc = f'<span class="{c}__desc">{esc(x["desc"])}</span>' if m.get("desc_on") and x["desc"] else ""
            calc = f'<span class="{c}__calc"><span>{esc(cols[1])} {x["qty"]}</span><span>{esc(cols[2])} {unit}</span></span>'
            out.append(f'        <tr class="{c}__line"><th class="{c}__item" scope="row"><span class="{c}__name">{esc(x["name"])}</span>{desc}{calc}</th>'
                       f'<td class="{c}__qty">{x["qty"]}</td><td class="{c}__unit">{unit}</td><td class="{c}__amt">{esc(money(x["qty"] * x["unit"], f))}</td></tr>')
        out += ["      </tbody>", "    </table>"]
        # totals: only the rows this invoice has, then the amount due with the currency code
        rows = []
        if m.get("discount_on") or m.get("tax_on"):
            rows.append(("", esc(m["subtotal_label"]), sub))
        if m.get("discount_on"):
            rows.append(("", f'{esc(m["discount"]["label"])} <span class="{c}__rate">{esc(m["discount"]["rate"])}</span>', -disc))
        if m.get("tax_on"):
            rows.append(("", f'{esc(m["tax"]["label"])} <span class="{c}__rate">{esc(m["tax"]["rate"])}</span>', tax))
        if pays:
            rows.append(("", esc(m["total_label"]), total))
        for p in pays:
            how = f' <span class="{c}__rate">{esc(p["method"])}</span>' if p.get("method") else ""
            rows.append(("", esc(m["paid_label"]).replace("{date}", when(p)) + how, -p["amount"]))
        rows.append((f" {c}__sum--due", f'{esc(m["due_label"])} <span class="{c}__cur">{esc(f["code"])}</span>', due))
        out.append(f'    <dl class="{c}__totals">')
        for mod, label, n in rows:
            out.append(f'      <div class="{c}__sum{mod}"><dt>{label}</dt><dd>{esc(money(n, f))}</dd></div>')
        out.append("    </dl>")
    if m.get("terms_on") and m["terms"]:
        out.append(f'    <p class="{c}__terms">{esc(m["terms"])}</p>')
    out += ["  </div>", "</article>"]
    return "\n".join(out)


def _text(s):
    return _re.sub(r"<[^>]+>", "", s).strip()


def named(html):
    """The invoice is an article named by its title (or says it's loading); the status is a word; the table has a
    caption and every header and cell holds text; every date is a <time> with a machine date, and every button has
    a visible name."""
    if "--loading" in html.split(">")[0]:
        return bool(_re.search(r'role="status">[^<\s]', html))
    ref = _re.match(r'<article [^>]*aria-labelledby="([^"]+)"', html)
    if not ref or not _re.search(r'<h2 [^>]*id="' + _re.escape(ref.group(1)) + r'">[^<\s]', html):
        return False
    if not _re.search(r'__state">[^<\s]', html):
        return False
    if "<table" in html:
        if not _re.search(r'<caption class="[^"]*">[^<\s]', html):
            return False
        if any(not _text(x) for x in _re.findall(r"<t[hd] [^>]*>(.*?)</t[hd]>", html, flags=_re.S)):
            return False
        if any(not _text(x) for x in _re.findall(r"<d[td]>(.*?)</d[td]>", html, flags=_re.S)):
            return False
    if any(not _re.match(r' datetime="\d{4}-\d{2}-\d{2}">[^<\s]', x) for x in _re.findall(r"<time([^<]*)", html)):
        return False
    return all(_text(x) for x in _re.findall(r"<button [^>]*>(.*?)</button>", html, flags=_re.S))


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = (":hover", ":active", "focus-visible", "--paid", "--overdue", "--draft", "--part", "__btn--primary", "__calc", "__sum--due", "__bone",
                "tabular-nums", "text-align: end", "white-space: nowrap", "container-type", "@container", "@media print", "break-inside: avoid",
                "pointer: coarse", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="paid", name="Paid", m=dict(status="paid")),
    dict(id="overdue", name="Overdue", m=dict(status="overdue")),
    dict(id="draft", name="Draft", m=dict(status="draft")),
    dict(id="loading", name="Loading", m=dict(loading=True)),
]
PARITY_STATES = ("default", "paid", "overdue", "draft")

LONG = dict(
    seller=dict(label="From", name="Northfold Studio for Brand, Web and Product Design", lines=["Unit 4, The Old Sailmakers' Yard, 14 Harbour Lane", "Brightwater"]),
    buyer=dict(label="Billed to", name="Marlowe Dental Group and Orthodontic Partners", lines=["Accounts payable, for the attention of Priya Raman-Castellanos", "Second floor, 8 Mill Street", "Eastbrook"]),
    lines=[_l("Brand workshop with the leadership team, including preparation and a written summary",
              "Two days on site, travel included, with follow-up notes sent within five working days of the second session", 2, 120000),
           _l("Website design", "Home, pricing and five inner pages, design files and a component library (reference NF-WEB-2026-0417-MARLOWE-REDESIGN-PHASE-2)", 1, 320000),
           _l("Hosting and maintenance", "12 months, billed in advance, including security updates and one restore test each quarter", 12, 2500)],
    ref="PO-7731-MARLOWE-2026-Q2", ref_on=True,
    terms=("Payment within 30 days of the issue date by bank transfer to the account on your remittance advice. Quote INV-2041 as the reference so the payment is matched to this invoice. "
           "For a question about a line, reply to the message this invoice came with."),
)
DE = dict(
    lang="de", title="Rechnung", number="RE-2041",
    seller=dict(label="Von", name="Nordfeld Studio", lines=["Hafenweg 14", "Lichtenau"]),
    buyer=dict(label="Rechnung an", name="Zahnärzte am Mühlbach", lines=["Paula Reinhardt", "Mühlstraße 8", "Ostbrück"]),
    issued=_d("2026-05-15", "15. Mai 2026"), due=_d("2026-06-14", "14. Juni 2026"),
    issued_label="Rechnungsdatum", due_date_label="Fällig am", ref_label="Bestellnummer",
    status_labels=dict(unpaid="Offen", overdue="Überfällig", part="Teilweise bezahlt", paid="Bezahlt", draft="Entwurf"),
    status_notes=dict(unpaid="", overdue="seit {days} Tagen", part="{paid} erhalten", paid="am {date}", draft="nicht gesendet"),
    sum_labels=dict(unpaid="Offener Betrag", overdue="Offener Betrag", part="Offener Betrag", paid="Bezahlter Betrag", draft="Gesamtbetrag"),
    sum_notes=dict(unpaid="Fällig am {due}", overdue="War fällig am {due}", part="Restbetrag fällig am {due}", paid="Nichts mehr zu zahlen", draft="Noch nicht gesendet"),
    acts=dict(pay="Rechnung bezahlen", send="Rechnung senden", receipt="Quittung herunterladen", pdf="PDF herunterladen"),
    caption="Rechnungspositionen", cols=["Beschreibung", "Menge", "Einzelpreis", "Betrag"],
    lines=[_l("Markenworkshop", "Zwei Tage vor Ort mit der Geschäftsleitung", 2, 120000),
           _l("Webdesign", "Startseite, Preise und fünf Unterseiten", 1, 320000),
           _l("Hosting", "12 Monate, im Voraus berechnet", 12, 2500)],
    money=dict(before="", after=f"{NB}€", group=".", point=",", digits=2, minus=MINUS, code="EUR"),
    subtotal_label="Zwischensumme", discount=dict(label="Rabatt", rate=f"10{NB}%", bp=1000), tax=dict(label="Umsatzsteuer", rate=f"19{NB}%", bp=1900),
    total_label="Gesamtbetrag", paid_label="Bezahlt am {date}", due_label="Offener Betrag",
    paid_on=_d("2026-06-09", "9. Juni 2026", method="Überweisung"),
    payments=[_d("2026-06-02", "2. Juni 2026", method="Überweisung", amount=300000)],
    terms="Zahlbar innerhalb von 30 Tagen per Überweisung. Bitte geben Sie RE-2041 als Verwendungszweck an.",
    loading_text="Rechnung wird geladen…",
)
AR = dict(
    lang="ar", dir="rtl", title="فاتورة",
    seller=dict(label="من", name="استوديو نورثفولد", lines=["14 شارع الميناء", "برايت ووتر"]),
    buyer=dict(label="فاتورة إلى", name="مجموعة مارلو لطب الأسنان", lines=["بريا رامان", "8 شارع الطاحونة", "إيست بروك"]),
    issued=_d("2026-05-15", "15 مايو 2026"), due=_d("2026-06-14", "14 يونيو 2026"),
    issued_label="تاريخ الإصدار", due_date_label="تاريخ الاستحقاق", ref_label="المرجع",
    status_labels=dict(unpaid="غير مدفوعة", overdue="متأخرة", part="مدفوعة جزئيًا", paid="مدفوعة", draft="مسودة"),
    status_notes=dict(unpaid="", overdue="منذ {days} يومًا", part="تم استلام {paid}", paid="في {date}", draft="لم تُرسل"),
    sum_labels=dict(unpaid="المبلغ المستحق", overdue="المبلغ المستحق", part="المبلغ المستحق", paid="المبلغ المدفوع", draft="الإجمالي"),
    sum_notes=dict(unpaid="يستحق في {due}", overdue="كان يستحق في {due}", part="الرصيد يستحق في {due}", paid="لا يوجد مبلغ مستحق", draft="لم تُرسل بعد"),
    acts=dict(pay="ادفع الفاتورة", send="أرسل الفاتورة", receipt="تنزيل الإيصال", pdf="تنزيل PDF"),
    caption="بنود الفاتورة", cols=["الوصف", "الكمية", "سعر الوحدة", "المبلغ"],
    lines=[_l("ورشة العلامة التجارية", "يومان في الموقع مع فريق الإدارة", 2, 120000),
           _l("تصميم الموقع", "الصفحة الرئيسية والأسعار وخمس صفحات داخلية", 1, 320000),
           _l("الاستضافة", "12 شهرًا، تُدفع مقدمًا", 12, 2500)],
    # a minus in front of an amount drifts to the far side in a right-to-left line: the format carries a left-to-right mark, as Intl.NumberFormat does
    money=dict(USD, minus="\u200e" + MINUS),
    subtotal_label="المجموع الفرعي", discount=dict(label="خصم", rate="10%", bp=1000), tax=dict(label="ضريبة القيمة المضافة", rate="15%", bp=1500),
    total_label="الإجمالي", paid_label="دُفع في {date}", due_label="المبلغ المستحق",
    paid_on=_d("2026-06-09", "9 يونيو 2026", method="تحويل مصرفي"),
    payments=[_d("2026-06-02", "2 يونيو 2026", method="تحويل مصرفي", amount=300000)],
    terms="السداد خلال 30 يومًا بتحويل مصرفي. اذكر الرقم INV-2041 مرجعًا للدفع.",
    loading_text="جارٍ تحميل الفاتورة…",
)

CONTENT = [
    dict(id="long", name="Long text", m=LONG),
    dict(id="translated", name="Translated (German)", m=DE),
    dict(id="rtl", name="Right to left (Arabic)", m=AR),
]

MANY = [_l("Discovery interviews", "", 6, 18000), _l("Brand workshop", "", 2, 120000), _l("Naming shortlist", "", 1, 90000), _l("Logo and wordmark", "", 1, 240000),
        _l("Colour and type system", "", 1, 160000), _l("Website design", "", 1, 320000), _l("Website build", "", 1, 410000), _l("Copywriting", "", 14, 9500),
        _l("Photography direction", "", 1, 75000), _l("Illustration set", "", 8, 12000), _l("Accessibility review", "", 1, 68000), _l("Hosting", "", 12, 2500)]
CONTROLS = [
    dict(id="lines", name="Line items", default="three", options=[
        dict(id="one", name="One", m=dict(lines=LINES[1:2])),
        dict(id="three", name="Three", m={}),
        dict(id="twelve", name="Twelve", m=dict(lines=MANY))]),
]

PARTS = [
    dict(id="mark", name="Seller mark", on=True, m=dict(mark_on=True), off=dict(mark_on=False)),
    dict(id="summary", name="Amount due at the top", on=True, m=dict(summary_on=True), off=dict(summary_on=False)),
    dict(id="actions", name="Buttons", on=True, m=dict(actions_on=True), off=dict(actions_on=False)),
    dict(id="parties", name="Addresses", on=True, m=dict(parties_on=True), off=dict(parties_on=False)),
    dict(id="facts", name="Dates", on=True, m=dict(facts_on=True), off=dict(facts_on=False)),
    dict(id="ref", name="Reference", m=dict(ref_on=True)),
    dict(id="desc", name="Line descriptions", on=True, m=dict(desc_on=True), off=dict(desc_on=False)),
    dict(id="discount", name="Discount", m=dict(discount_on=True)),
    dict(id="tax", name="Tax", on=True, m=dict(tax_on=True), off=dict(tax_on=False)),
    dict(id="terms", name="Payment terms", on=True, m=dict(terms_on=True), off=dict(terms_on=False)),
    dict(id="caption", name="Visible table title", m=dict(caption_on=True)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Line items and totals", "a real table")
WIDTH_LABEL = "Container width"
FORCE_FIRST = ("__btn", "__btn", ":first-child")   # hover and focus are shown on one button: the first
ANATOMY_DEMO = dict(discount_on=True, ref_on=True)
ANATOMY_BOX = ""
ANATOMY_SIDES = {"__brand": "left", "__title": "right", "__status": "right", "__due": "left", "__actions": "right", "__parties": "left", "__facts": "left",
                 "__table": "left", "__item": "left", "__amt": "right", "__totals": "left", "__sum--due": "right", "__terms": "left"}
ANATOMY_PICK = {"__item": 1, "__amt": 1}


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel control, then state, then the parts switched on.
    The page's render-invoice.js composes the same way; tools/check.py compares the two."""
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
    """What render-invoice.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG, statuses=STATUSES,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
_BRIEF = dict(parties_on=False, facts_on=False, items_on=False, terms_on=False)   # the head and the summary only
_LINES = dict(parties_on=False, facts_on=False, terms_on=False, summary_on=False, actions_on=False)   # the head, the table and the totals
EDGES = [
    dict(id="table-semantics", title="A real table", why="Lines laid out with divs look the same, but a screen reader can't say which line a figure belongs to, or whether 2 is a quantity or a price.",
         rule="The lines are a <table> with a <caption>, a <th scope=\"col\"> per column and a <th scope=\"row\"> per line, so every figure is read with both: “Brand workshop, Amount, $2,400.00”. The caption can be visually hidden when a heading already says it. The invoice itself is an <article> named by its title and number.",
         ms=[dict(_LINES, caption_on=True)]),
    dict(id="totals", title="Totals that add up", why="A total with no working is a figure people have to trust, and a column of figures in one weight hides the only one they came for.",
         rule="Under the table a <dl> pairs each label with its figure, in the order the sum is done: subtotal, discount, tax, then the amount due. The amount due is the heaviest row and, in the summary, the largest figure on the page. Rows the invoice doesn't have are left out, never shown as zero.",
         ms=[dict(_LINES, discount_on=True)]),
    dict(id="status-not-colour", title="Status in words", why="A green or amber dot means nothing to someone who can't tell them apart, in greyscale print or in high contrast.",
         rule="The status is always a word (Unpaid, Overdue, Part paid, Paid, Draft) beside an icon whose shape differs for each; colour only repeats it. Overdue says by how many days, as a fact, in the same size and weight as any other status. In Split header the status has no colour at all.",
         ms=[dict(_BRIEF, status="overdue", actions_on=False), dict(_BRIEF, status="part", actions_on=False), dict(_BRIEF, status="paid", actions_on=False), dict(_BRIEF, status="draft", actions_on=False)]),
    dict(id="money-align", title="Money lines up", why="Amounts set from the start edge, or in proportional figures, can't be compared down a column: $9.50 looks as large as $12,480.00.",
         rule="Quantities, prices and amounts sit at the inline end in tabular figures (font-variant-numeric: tabular-nums), so the decimal points fall in one line. Every amount keeps its two decimals, and none of them ever wraps: the description gives way.",
         ms=[dict(_LINES, lines=[_l("Domain renewal", "", 1, 1450), _l("Website build", "", 1, 1248000), _l("Stock photographs", "", 3, 950), _l("Support retainer", "", 10, 14800)])]),
    dict(id="dates", title="Dates nobody can misread", why="05/06/2026 is 5 June in one country and 6 May in another, and on an invoice that is the difference between on time and late.",
         rule="Every date is a <time> with the machine date in datetime (2026-06-14) and the month written as a word: 14 Jun 2026. The issue date, the due date and each payment's date are all marked up the same way.",
         ms=[dict(parties_on=False, terms_on=False, status="paid")]),
    dict(id="long-description", title="Long names and descriptions", why="Real lines carry a sentence of scope, a contract reference or a part number with no spaces, and a cell that clips them hides what was billed.",
         rule="Names, descriptions, addresses and the terms wrap, and a string with no spaces breaks where it must (overflow-wrap: anywhere). The figures keep their width and stay on one line, so a long line makes its row taller and nothing is cut off.",
         ms=[LONG]),
    dict(id="many-lines", title="Twelve lines or more", why="A long invoice in a box that scrolls hides its totals, and on paper a row split across two pages can't be read.",
         rule="The table grows with its lines and nothing scrolls inside the invoice: a long invoice is a long page. In print the column headers repeat on each page, and no line and no totals block is split across pages.",
         ms=[dict(_LINES, lines=MANY, desc_on=False)]),
    dict(id="tax-and-discount", title="Discount and tax", why="A discount folded into the prices and a tax folded into the total can't be checked against an order or claimed back.",
         rule="The discount is its own row with its rate and a minus sign (the real one, U+2212), and the tax is its own row with its name and rate. Tax is worked out on the amount after the discount, so the rows read in the order the sum is done.",
         ms=[dict(_LINES, discount_on=True)]),
    dict(id="part-paid", title="Part paid", why="When half has been paid, an invoice that still shows the full total as due gets paid twice, or not at all.",
         rule="Each payment received is a row under the total with its date and how it was paid, and the amount due is the balance. The status says Part paid and how much has come in; the summary and the last row show the same balance.",
         ms=[dict(parties_on=False, terms_on=False, status="part")]),
    dict(id="print", title="On paper", why="A screen invoice printed as it is wastes ink on buttons and shadows, and from a dark theme it prints light grey text on white.",
         rule="An @media print rule hides the buttons, drops the frame, the fills and the shadow, and sets every ink to black on white whatever the theme. Rows and the totals never split across pages. Shown here without its buttons, as it prints.",
         ms=[dict(actions_on=False)]),
    dict(id="narrow", title="Narrow containers", why="An invoice is opened from an email on a phone, or sits in a side panel. Four columns of figures don't fit in 320px, and a page that scrolls sideways loses the amounts.",
         rule="A container query, not a media query. Under 460px the padding tightens and the buttons take the full width. Under 400px the Qty and Unit price columns fold into a labelled line under each description, so it is still a table with a row header and an amount, nothing is cut off and nothing scrolls sideways.",
         ms=[dict(width="narrow")]),
    dict(id="currency", title="Which currency", why="More than twenty currencies write their amounts with $. A total with a symbol alone can be paid in the wrong one.",
         rule="Every amount carries the symbol in the currency's own format, and the three-letter code is written once where it matters: beside the amount due. A currency with no minor unit, such as the yen, shows no decimals.",
         ms=[dict(_BRIEF, actions_on=False, money=dict(USD, code="CAD"), tax=dict(label="GST", rate="5%", bp=500)),
             dict(_LINES, money=dict(before="¥", after="", group=",", point=".", digits=0, minus=MINUS, code="JPY"), tax=dict(label="Consumption tax", rate="10%", bp=1000),
                  lines=[_l("Brand workshop", "", 2, 180000), _l("Website design", "", 1, 480000), _l("Hosting", "", 12, 3800)])]),
    dict(id="translation", title="30% longer when translated", why="German runs 30 to 40% longer: Unit price becomes Einzelpreis, the buttons grow, and amounts are written 1.200,00 € with the symbol after.",
         rule="Nothing has a fixed width or height: labels, buttons and the status wrap or grow, and the amounts follow the language's own format. Set lang on the article so dates and hyphenation are read correctly.",
         ms=[dict(DE, discount_on=True)]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the description sits on the right and the amounts on the left, and a minus sign in front of a figure drifts to its far side.",
         rule="The table follows dir=\"rtl\" on its own, and every alignment and padding is logical (text-align: end, padding-inline-start), so the columns mirror with nothing else to change. Format amounts for the locale: the minus then carries a left-to-right mark and stays in front of the figure.",
         ms=[dict(AR, discount_on=True)]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove fills and shadows, so the sheet, the summary and the status tag lose their edges and a filled button looks like the other.",
         rule="Under forced-colors: active the sheet, the summary, the status and the seller mark draw a CanvasText edge, the primary button a 3px edge and focus rings use Highlight. The status is a word and an icon, so nothing is lost with its colour.",
         ms=[dict(status="overdue", parties_on=False, facts_on=False, terms_on=False)]),
]
for _e in EDGES:
    if not any(x.get("width") for x in _e["ms"]):
        _e["wide"] = True   # an invoice needs the full width of the page's edge grid; the narrow case keeps a narrow box

_SHOUT = dict(_BRIEF, status="overdue",
              status_labels=dict(BASE["status_labels"], overdue="PAYMENT OVERDUE!"), status_notes=dict(BASE["status_notes"], overdue="pay immediately"),
              sum_notes=dict(BASE["sum_notes"], overdue="Final warning"))
SPEC = dict(
    use=["An invoice a customer opens to check and pay: who it is from, what it is for, how much is due and by when.",
         "An invoice a finance or support user reads in a billing area, with its status and the lines behind the total.",
         "A paid invoice kept as a record, on screen and on paper."],
    avoid=[("Many invoices at once, to sort, filter or select", "a table, with each number linking to its invoice"),
           ("A basket someone is still changing", "a cart"),
           ("Proof of one payment at a till or in an app", "the Receipt pattern on this page"),
           ("Writing or editing an invoice", "a form; show this view as its preview"),
           ("A plan's price before anyone has bought", "pricing cards")],
    anatomy=[("Invoice", "", "Required", "An <article> named by its title and number. It is a container, so the layout answers to the space it gets."),
             ("Seller", "__brand", "Required", "Who the invoice is from, with an optional mark that is hidden from screen readers."),
             ("Title and number", "__title", "Required", "A heading with the word Invoice and the number. Use the heading level that fits your page."),
             ("Status", "__status", "Required", "A word with an icon: Unpaid, Overdue, Part paid, Paid or Draft, and a short fact after it."),
             ("Amount due", "__due", "Optional", "The figure people came for, with the currency code and the due date as a <time>."),
             ("Buttons", "__actions", "Optional", "One or two real buttons. Which ones depends on the status: Pay invoice, Send invoice or Download receipt, then Download PDF."),
             ("Addresses", "__parties", "Optional", "From and Billed to, side by side; one under the other when narrow."),
             ("Dates", "__facts", "Optional", "A <dl> of the issue date, the due date and an optional reference."),
             ("Line items", "__table", "Required", "A <table> with a caption and a header per column."),
             ("Line", "__item", "Required", "A <th scope=\"row\"> with the name, an optional description and the folded quantity and price for narrow widths."),
             ("Amount", "__amt", "Required", "Quantity times unit price, at the inline end in tabular figures."),
             ("Totals", "__totals", "Required", "A <dl> under the Amount column: only the rows this invoice has."),
             ("Amount due row", "__sum--due", "Required", "The last and heaviest row, with the currency code."),
             ("Terms", "__terms", "Optional", "How and by when to pay, in a sentence.")],
    keys=[("Tab / Shift+Tab", "Moves to the first button, then the second. Nothing else is a stop: the table, the totals and the status are read, not operated."),
          ("Enter or Space", "Presses the focused button."),
          ("Ctrl+P or ⌘P", "Prints the invoice without its buttons, frame and shadow, in black on white.")],
    sr=[("Invoice", "“Invoice INV-2041, article.” The heading is level 2: “Invoice INV-2041”."),
        ("Status", "“Overdue by 12 days.” The icon is not read."),
        ("Amount due", "“Amount due, $6,386.75 USD, Was due 14 Jun 2026.”"),
        ("Table", "“Line items, table, 4 columns, 4 rows.”"),
        ("Cell", "“Brand workshop, Two days on site with the leadership team, Amount, $2,400.00.”"),
        ("Totals", "“Subtotal, $5,900.00. Sales tax 8.25%, $486.75. Amount due USD, $6,386.75.”"),
        ("Part paid", "“Paid 2 Jun 2026 Bank transfer, −$3,000.00. Amount due USD, $3,386.75.”"),
        ("Loading", "“Loading invoice…”; the article is marked busy and the bones are hidden.")],
    responsive=[("Width", "The invoice fills its container up to 560px."),
                ("Under 460px", "Less padding, the title and status move to the start edge and the buttons share the full width."),
                ("Under 400px", "Qty and Unit price fold into a labelled line under each description; addresses stack and the totals take the full width. Nothing scrolls sideways from 320px up."),
                ("Print", "No buttons, frame, fills or shadow; black on white in any theme; headers repeat and rows don't split across pages."),
                ("Zoom 200%", "Text wraps and rows grow; no part has a fixed height."),
                ("Touch", "Buttons are at least 36px tall, 44px where the pointer is coarse."),
                ("High contrast", "The sheet, summary, status and mark get a system edge; the status is always a word.")],
    dos=[(_SHOUT, "Don't raise the alarm with capitals, exclamation marks and threats.",
          dict(_BRIEF, status="overdue"), "Do state it as a fact: overdue by 12 days, the amount, and the date it was due."),
         (dict(_LINES, tax_on=False), "Don't show one total and leave people to work out what is in it.",
          dict(_LINES, discount_on=True), "Do show the subtotal, the discount and the tax with its rate, then the amount due."),
         (dict(_BRIEF, actions_on=False, sum_notes=dict(BASE["sum_notes"], unpaid="Due 06/05/2026")), "Don't write a date in numbers alone: 06/05 is June in one country and May in another.",
          dict(_BRIEF, actions_on=False), "Do write the month as a word, in a <time> element: 14 Jun 2026.")],
)
