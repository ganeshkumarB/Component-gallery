"""Invoices, covered end to end. The anatomy, the six looks, every state and the edge cases live in
styles/_invoice_model.py; tools/build.py renders them into the complete component page. STYLES keeps the default of
each look (for counts and styles.css) plus the one-job patterns below, which are hand-built and copied as they are.
CSS only: the line items are a real <table> with a caption, column headers and a row header per line, the totals a
<dl> or a <tfoot>, every date a <time>, the status a word with an icon, and print is an @media print rule.
Every company, person, address and amount in the samples is invented."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_invoice_model", _P(__file__).with_name("_invoice_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    roomy=True,  # the page shows two styles to a row: an invoice is wider than a tile
    slug="invoice",
    name="Invoices",
    short="Invoices",
    prefix="inv",
    blurb="An invoice to read on screen and on paper: who it is from and to, its status in words, line items in a real table, totals that add up and a button to pay.",
    families=MODEL.FAMILIES + ["Pattern"],
)

LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "invoice", "billing", "table", "totals"],
         html=MODEL.render(L, {}, f"inv-{L['id']}"), css=MODEL.look_css(L), note=L["note"], look=True, wide=True)
    for L in MODEL.LOOKS
]

_HIDE = MODEL._HIDE
_RING = "outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px;"
_BTN = ("display: inline-flex; align-items: center; justify-content: center; gap: 6px; box-sizing: border-box; min-height: 36px; padding: 4px 14px; border: 1px solid var(--muted, #666e7b); "
        "border-radius: 8px; background: transparent; color: inherit; font-family: inherit; font-size: 14px; font-weight: 600; line-height: 20px; white-space: nowrap; cursor: pointer; transition: background-color .15s;")
_PRIMARY = "border-color: var(--accent, #2f62e8); background: var(--accent, #2f62e8); color: var(--on-accent, #ffffff);"
_PRIMARY_HOVER = "background: color-mix(in srgb, var(--accent, #2f62e8) 86%, var(--fg, #111318));"
_TINT = "background: color-mix(in srgb, currentColor 9%, transparent);"
_MUTED_ON_2 = "color-mix(in srgb, var(--fg, #111318) 70%, var(--bg-2, #f4f5f7))"   # muted ink that holds 4.5:1 on --bg-2 in every theme
_PRINT_INK = "border-color: #999; background: none; color: #000; box-shadow: none;"
_DOWN = MODEL.svg("down")


def _tag(c, status, word, tail=""):
    """A status: the icon, the word, and a short fact after it."""
    return f'<span class="{c}__status {c}__status--{status}">{MODEL.svg(status, 14)}<span>{word}</span>{tail}</span>'


def _tag_css(c):
    return (f".{c}__status {{ --_st: var(--fg, #111318); display: inline-flex; align-items: center; gap: 6px; padding: 2px 10px 2px 8px; border-radius: 999px; "
            f"background: color-mix(in srgb, var(--_st) 12%, var(--bg, #ffffff)); color: color-mix(in srgb, var(--_st) 80%, var(--fg, #111318)); font-size: 12px; font-weight: 600; line-height: 20px; white-space: nowrap; }}\n"
            f".{c}__status > svg {{ flex: none; }}\n"
            f".{c}__status--paid {{ --_st: var(--success, #067647); }}  .{c}__status--overdue {{ --_st: var(--warning, #b54708); }}  .{c}__status--part {{ --_st: var(--accent, #2f62e8); }}")


# ------------------------------------------------------------------ 1. Pay page
c = "inv-pay"
_PAY = [("Brand workshop", "2 × $1,200.00", "$2,400.00"), ("Website design", "1 × $3,200.00", "$3,200.00"), ("Hosting", "12 × $25.00", "$300.00")]
PAY = dict(
    id="pay", name="Pay page", family="Pattern", wide=True,
    tags=["pay", "customer", "checkout", "two columns", "hosted"],
    html=f'''<section class="{c}" aria-label="Invoice INV-2041 from Northfold Studio">
  <div class="{c}__ask">
    <p class="{c}__from">Northfold Studio sent you an invoice</p>
    <p class="{c}__due"><span class="{c}__label">Amount due</span> <span class="{c}__figure">$6,386.75 <span class="{c}__cur">USD</span></span> <span class="{c}__by">Due <time datetime="2026-06-14">14 Jun 2026</time></span></p>
    <div class="{c}__actions"><button class="{c}__btn {c}__btn--primary" type="button">Pay $6,386.75</button><button class="{c}__btn" type="button">{_DOWN}Download PDF</button></div>
    <p class="{c}__note">Pay by bank transfer or card. A receipt follows by email.</p>
  </div>
  <div class="{c}__doc">
    <div class="{c}__head"><h2 class="{c}__title">Invoice <span class="{c}__no">INV-2041</span></h2>{_tag(c, "unpaid", "Unpaid")}</div>
    <table class="{c}__table"><caption class="{c}__sr">Line items</caption>
      <thead><tr><th scope="col">Description</th><th scope="col">Amount</th></tr></thead>
      <tbody>''' + "".join(f'<tr><th scope="row">{n} <span class="{c}__calc">{q}</span></th><td>{a}</td></tr>' for n, q, a in _PAY) + f'''</tbody>
      <tfoot><tr><th scope="row">Subtotal</th><td>$5,900.00</td></tr><tr><th scope="row">Sales tax 8.25%</th><td>$486.75</td></tr><tr class="{c}__total"><th scope="row">Amount due</th><td>$6,386.75</td></tr></tfoot>
    </table>
  </div>
</section>''',
    css=f'''.{c} {{ --_k: var(--density, 1); position: relative; display: flex; flex-wrap: wrap; align-items: flex-start; gap: calc(20px * var(--_k)) calc(28px * var(--_k)); box-sizing: border-box; width: 680px; max-width: 100%; color: var(--fg, #111318); font-size: 14px; line-height: 20px; text-align: start; }}
/* what to pay on one side, what it is for on the other; they wrap one under the other when there isn't room for both */
.{c}__ask {{ flex: 1 1 240px; display: grid; grid-template-columns: minmax(0, 1fr); gap: calc(16px * var(--_k)); box-sizing: border-box; min-width: 0; padding: calc(24px * var(--_k)); border-radius: 14px; background: var(--bg-2, #f4f5f7); }}
.{c}__doc {{ flex: 1.3 1 280px; box-sizing: border-box; min-width: 0; padding-block: calc(24px * var(--_k)) 0; }}
.{c}__from, .{c}__note {{ margin: 0; color: {_MUTED_ON_2}; font-size: 13px; }}
.{c}__due {{ display: grid; gap: 2px; margin: 0; }}
.{c}__label, .{c}__by {{ color: {_MUTED_ON_2}; font-size: 13px; }}
.{c}__figure {{ font-size: 32px; font-weight: 700; line-height: 1.2; letter-spacing: -.02em; font-variant-numeric: tabular-nums; overflow-wrap: anywhere; }}
.{c}__cur {{ color: {_MUTED_ON_2}; font-size: 12px; font-weight: 500; letter-spacing: .02em; }}
.{c}__actions {{ display: grid; grid-template-columns: minmax(0, 1fr); gap: 8px; }}
.{c}__btn {{ {_BTN} min-height: 44px; }}
.{c}__btn:hover {{ {_TINT} }}
.{c}__btn--primary {{ {_PRIMARY} }}
.{c}__btn--primary:hover {{ {_PRIMARY_HOVER} }}
.{c}__btn:active {{ translate: 0 1px; }}
.{c}__btn:focus-visible {{ {_RING} }}
.{c}__head {{ display: flex; flex-wrap: wrap; align-items: center; gap: 6px 10px; margin-block-end: calc(16px * var(--_k)); }}
.{c}__title {{ margin: 0; font-size: 16px; font-weight: 600; line-height: 24px; }}
.{c}__no {{ color: var(--muted, #666e7b); font-weight: 400; font-variant-numeric: tabular-nums; white-space: nowrap; }}
{_tag_css(c)}
.{c}__table {{ width: 100%; border-collapse: collapse; font-variant-numeric: tabular-nums; }}
.{c} th, .{c} td {{ padding: calc(9px * var(--_k)) 0; border-block-end: 1px solid var(--line, #e5e7eb); font-weight: 400; text-align: start; vertical-align: top; overflow-wrap: anywhere; }}
.{c} td {{ padding-inline-start: 16px; text-align: end; white-space: nowrap; }}
.{c} thead th {{ padding-block-start: 0; color: var(--muted, #666e7b); font-size: 12px; font-weight: 500; }}
.{c} thead th:last-child {{ text-align: end; }}
.{c} tbody th {{ font-weight: 500; }}
.{c}__calc {{ display: block; color: var(--muted, #666e7b); font-size: 13px; font-weight: 400; }}
.{c} tfoot th, .{c} tfoot td {{ padding-block: calc(5px * var(--_k)); border-block-end: 0; }}
.{c} tfoot th {{ color: var(--muted, #666e7b); }}
.{c} tfoot tr:first-child > * {{ padding-block-start: calc(12px * var(--_k)); }}
.{c} .{c}__total > * {{ color: var(--fg, #111318); font-size: 16px; font-weight: 700; }}
.{c}__sr {{ {_HIDE} }}
@media (pointer: coarse) {{ .{c}__btn {{ min-height: 44px; }} }}
@media (prefers-reduced-motion: reduce) {{ .{c}__btn {{ transition: none; }} .{c}__btn:active {{ translate: none; }} }}
@media (forced-colors: active) {{ .{c}__ask, .{c}__status {{ border: 1px solid CanvasText; }} .{c}__btn {{ border-color: ButtonText; }} .{c}__btn--primary {{ border-width: 3px; }} .{c}__btn:focus-visible {{ outline-color: Highlight; }} }}
@media print {{ .{c}__ask {{ {_PRINT_INK} }} .{c}__actions, .{c}__note {{ display: none; }} .{c} tr {{ break-inside: avoid; }} }}''',
    note="The page a customer lands on from the invoice email. One side asks: who it is from, the amount due, the date and a button that says the amount it will charge. The other side shows what it is for, with the quantity and price folded under each line so the table has two columns at any width. The totals are a tfoot with a row header each. When there isn't room for both, the two sides stack, the ask first.",
)

# ------------------------------------------------------------------ 2. Receipt
c = "inv-receipt"
_REC = [("Brand workshop", "× 2", "$2,400.00"), ("Website design", "× 1", "$3,200.00"), ("Hosting", "× 12", "$300.00")]
RECEIPT = dict(
    id="receipt", name="Receipt", family="Pattern",
    tags=["receipt", "paid", "compact", "confirmation", "narrow"],
    html=f'''<article class="{c}" aria-label="Receipt R-2041 from Northfold Studio">
  <header class="{c}__head">
    <h2 class="{c}__title">Receipt <span class="{c}__no">R-2041</span></h2>
    <p class="{c}__paid">{MODEL.svg("paid", 16)}<span>Paid</span></p>
    <p class="{c}__figure">$6,386.75 <span class="{c}__cur">USD</span></p>
    <p class="{c}__when">on <time datetime="2026-06-09">9 Jun 2026</time>, by bank transfer</p>
  </header>
  <table class="{c}__table"><caption class="{c}__sr">What was paid for</caption>
    <thead><tr><th scope="col">Item</th><th scope="col">Amount</th></tr></thead>
    <tbody>''' + "".join(f'<tr><th scope="row">{n} <span class="{c}__qty">{q}</span></th><td>{a}</td></tr>' for n, q, a in _REC) + f'''</tbody>
    <tfoot><tr><th scope="row">Sales tax 8.25%</th><td>$486.75</td></tr><tr class="{c}__total"><th scope="row">Total paid</th><td>$6,386.75</td></tr></tfoot>
  </table>
  <dl class="{c}__facts"><div><dt>Paid to</dt><dd>Northfold Studio</dd></div><div><dt>For invoice</dt><dd>INV-2041</dd></div></dl>
  <button class="{c}__btn" type="button">{_DOWN}Download receipt</button>
</article>''',
    css=f'''.{c} {{ --_k: var(--density, 1); position: relative; display: grid; grid-template-columns: minmax(0, 1fr); gap: calc(16px * var(--_k)); box-sizing: border-box; width: 320px; max-width: 100%; padding: calc(20px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #ffffff); color: var(--fg, #111318); font-size: 13px; line-height: 20px; text-align: start; }}
.{c}__head {{ display: grid; justify-items: center; gap: 4px; padding-block-end: calc(16px * var(--_k)); border-block-end: 1px dashed var(--muted, #666e7b); text-align: center; }}
/* paid is a word beside a tick; the colour only repeats it */
.{c}__paid {{ display: inline-flex; align-items: center; gap: 6px; margin: 0; color: color-mix(in srgb, var(--success, #067647) 80%, var(--fg, #111318)); font-weight: 600; }}
.{c}__title {{ margin: 0; font-size: 13px; font-weight: 600; line-height: 20px; }}
.{c}__no {{ color: var(--muted, #666e7b); font-weight: 400; font-variant-numeric: tabular-nums; white-space: nowrap; }}
.{c}__figure {{ margin: 0; font-size: 28px; font-weight: 700; line-height: 1.2; letter-spacing: -.02em; font-variant-numeric: tabular-nums; overflow-wrap: anywhere; }}
.{c}__cur {{ color: var(--muted, #666e7b); font-size: 12px; font-weight: 500; letter-spacing: .02em; }}
.{c}__when {{ margin: 0; color: var(--muted, #666e7b); }}
.{c}__table {{ width: 100%; border-collapse: collapse; font-variant-numeric: tabular-nums; }}
.{c} th, .{c} td {{ padding: calc(4px * var(--_k)) 0; font-weight: 400; text-align: start; vertical-align: top; overflow-wrap: anywhere; }}
.{c} td {{ padding-inline-start: 12px; text-align: end; white-space: nowrap; }}
.{c} thead th {{ color: var(--muted, #666e7b); font-size: 12px; }}
.{c} thead th:last-child {{ text-align: end; }}
.{c}__qty {{ color: var(--muted, #666e7b); white-space: nowrap; }}
.{c} tfoot th {{ color: var(--muted, #666e7b); }}
.{c} tfoot tr:first-child > * {{ padding-block-start: calc(12px * var(--_k)); }}
.{c} .{c}__total > * {{ color: var(--fg, #111318); font-size: 14px; font-weight: 700; }}
.{c}__facts {{ display: flex; flex-wrap: wrap; justify-content: space-between; gap: 8px 16px; margin: 0; padding-block-start: calc(16px * var(--_k)); border-block-start: 1px dashed var(--muted, #666e7b); font-variant-numeric: tabular-nums; }}
.{c}__facts dt {{ color: var(--muted, #666e7b); font-size: 12px; line-height: 16px; }}
.{c}__facts dd {{ margin: 0; font-weight: 500; white-space: nowrap; }}
.{c}__btn {{ {_BTN} }}
.{c}__btn:hover {{ {_TINT} }}
.{c}__btn:active {{ translate: 0 1px; }}
.{c}__btn:focus-visible {{ {_RING} }}
.{c}__sr {{ {_HIDE} }}
@media (pointer: coarse) {{ .{c}__btn {{ min-height: 44px; }} }}
@media (prefers-reduced-motion: reduce) {{ .{c}__btn {{ transition: none; }} .{c}__btn:active {{ translate: none; }} }}
@media (forced-colors: active) {{ .{c} {{ border-color: CanvasText; }} .{c}__btn {{ border-color: ButtonText; }} .{c}__btn:focus-visible {{ outline-color: Highlight; }} }}
@media print {{ .{c} {{ {_PRINT_INK} }} .{c}__paid {{ color: #000; }} .{c}__btn {{ display: none; }} }}''',
    note="Proof that an invoice was paid, small enough for a confirmation screen or an email: its number, the word Paid with a tick, the amount, the date and how. The lines are a two-column table with the quantity beside each name, and who was paid and for which invoice sit under a dashed rule. It fits 320px with nothing to scroll.",
)

# ------------------------------------------------------------------ 3. Side panel with history
c = "inv-panel"
_PANEL = [("Brand workshop", "$2,400.00"), ("Website design", "$3,200.00"), ("Hosting, 12 months", "$300.00")]
_LOG = [("2026-06-21", "21 Jun 2026", "Reminder sent to Priya Raman"), ("2026-05-18", "18 May 2026", "Opened by the customer"),
        ("2026-05-15", "15 May 2026", "Sent by Tomas Lindqvist")]
PANEL = dict(
    id="panel", name="Side panel with history", family="Pattern",
    tags=["admin", "side panel", "history", "status", "finance"],
    html=f'''<section class="{c}" aria-label="Invoice INV-2041">
  <header class="{c}__head">
    <h2 class="{c}__title">INV-2041</h2>
    {_tag(c, "overdue", "Overdue", " by 12 days")}
    <p class="{c}__who">Marlowe Dental Group</p>
  </header>
  <dl class="{c}__facts"><div><dt>Amount due</dt><dd class="{c}__due">$6,386.75 USD</dd></div><div><dt>Issued</dt><dd><time datetime="2026-05-15">15 May 2026</time></dd></div><div><dt>Due</dt><dd><time datetime="2026-06-14">14 Jun 2026</time></dd></div></dl>
  <table class="{c}__table"><caption class="{c}__sub">Lines</caption>
    <thead><tr><th scope="col"><span class="{c}__sr">Description</span></th><th scope="col"><span class="{c}__sr">Amount</span></th></tr></thead>
    <tbody>''' + "".join(f'<tr><th scope="row">{n}</th><td>{a}</td></tr>' for n, a in _PANEL) + f'''</tbody>
    <tfoot><tr><th scope="row">Sales tax 8.25%</th><td>$486.75</td></tr><tr class="{c}__total"><th scope="row">Total</th><td>$6,386.75</td></tr></tfoot>
  </table>
  <h3 class="{c}__sub">History</h3>
  <ol class="{c}__log">''' + "".join(f'<li><time datetime="{i}">{t}</time> <span>{x}</span></li>' for i, t, x in _LOG) + f'''</ol>
  <div class="{c}__actions"><button class="{c}__btn {c}__btn--primary" type="button">Send reminder</button><button class="{c}__btn" type="button">Record payment</button></div>
</section>''',
    css=f'''.{c} {{ --_k: var(--density, 1); position: relative; display: grid; grid-template-columns: minmax(0, 1fr); gap: calc(18px * var(--_k)); box-sizing: border-box; width: 360px; max-width: 100%; padding: calc(20px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #ffffff); color: var(--fg, #111318); font-size: 13px; line-height: 20px; text-align: start; }}
.{c}__head {{ display: flex; flex-wrap: wrap; align-items: center; gap: 6px 10px; }}
.{c}__title {{ margin: 0; font-size: 18px; font-weight: 600; line-height: 24px; font-variant-numeric: tabular-nums; white-space: nowrap; }}
{_tag_css(c)}
.{c}__who {{ flex: 1 1 100%; margin: 0; color: var(--muted, #666e7b); }}
.{c}__facts {{ display: flex; flex-wrap: wrap; gap: 12px 24px; margin: 0; padding-block: calc(14px * var(--_k)); border-block: 1px solid var(--line, #e5e7eb); font-variant-numeric: tabular-nums; }}
.{c}__facts dt, .{c}__sub {{ margin: 0; color: var(--muted, #666e7b); font-size: 12px; font-weight: 500; line-height: 18px; }}
.{c}__facts dd {{ margin: 0; font-weight: 500; }}
.{c}__facts .{c}__due {{ font-weight: 700; }}
.{c}__table {{ width: 100%; border-collapse: collapse; font-variant-numeric: tabular-nums; }}
.{c}__sub {{ padding-block-end: 4px; text-align: start; }}
.{c} thead th {{ padding: 0; }}
.{c} tbody th, .{c} tfoot th, .{c} td {{ padding: calc(5px * var(--_k)) 0; font-weight: 400; text-align: start; vertical-align: top; overflow-wrap: anywhere; }}
.{c} td {{ padding-inline-start: 12px; text-align: end; white-space: nowrap; }}
.{c} tfoot th {{ color: var(--muted, #666e7b); }}
.{c} .{c}__total > * {{ padding-block-start: calc(8px * var(--_k)); border-block-start: 1px solid var(--line, #e5e7eb); color: var(--fg, #111318); font-weight: 700; }}
/* the history: newest first, each event with its date in a <time> */
.{c}__log {{ display: grid; gap: calc(8px * var(--_k)); margin: calc(-14px * var(--_k)) 0 0; padding: 0; list-style: none; }}
.{c}__log > li {{ display: grid; grid-template-columns: 84px minmax(0, 1fr); gap: 0 12px; }}
.{c}__log time {{ color: var(--muted, #666e7b); font-variant-numeric: tabular-nums; white-space: nowrap; }}
.{c}__actions {{ display: flex; flex-wrap: wrap; gap: 8px; }}
.{c}__btn {{ {_BTN} flex: 1 1 auto; }}
.{c}__btn:hover {{ {_TINT} }}
.{c}__btn--primary {{ {_PRIMARY} }}
.{c}__btn--primary:hover {{ {_PRIMARY_HOVER} }}
.{c}__btn:active {{ translate: 0 1px; }}
.{c}__btn:focus-visible {{ {_RING} }}
.{c}__sr {{ {_HIDE} }}
@media (pointer: coarse) {{ .{c}__btn {{ min-height: 44px; }} }}
@media (prefers-reduced-motion: reduce) {{ .{c}__btn {{ transition: none; }} .{c}__btn:active {{ translate: none; }} }}
@media (forced-colors: active) {{ .{c}, .{c}__status {{ border: 1px solid CanvasText; }} .{c}__btn {{ border-color: ButtonText; }} .{c}__btn--primary {{ border-width: 3px; }} .{c}__btn:focus-visible {{ outline-color: Highlight; }} }}
@media print {{ .{c} {{ {_PRINT_INK} }} .{c}__actions {{ display: none; }} }}''',
    note="An invoice beside a list of invoices, for someone in finance or support. The number is the title, the status says Overdue and by how many days, and the amount due leads the facts. Lines are cut down to names and amounts, and the history lists what happened, newest first, each with a date. Put it in a drawer; the buttons are the next step for this status.",
)

# ------------------------------------------------------------------ 4. Statement
c = "inv-statement"
_ST = [("INV-2029", ("2026-04-03", "3 Apr 2026"), ("2026-05-03", "3 May 2026"), _tag(c, "paid", "Paid"), "$4,200.00", "$0.00"),
       ("INV-2041", ("2026-05-15", "15 May 2026"), ("2026-06-14", "14 Jun 2026"), _tag(c, "overdue", "Overdue", " by 12 days"), "$6,386.75", "$6,386.75"),
       ("INV-2046", ("2026-06-04", "4 Jun 2026"), ("2026-07-04", "4 Jul 2026"), _tag(c, "part", "Part paid"), "$5,050.00", "$3,550.00"),
       ("INV-2048", ("2026-06-12", "12 Jun 2026"), ("2026-07-12", "12 Jul 2026"), _tag(c, "unpaid", "Unpaid"), "$1,480.00", "$1,480.00")]


def _st_row(c, no, issued, due, tag, amount, balance):
    return (f'<tr><th scope="row">{no}</th><td><time datetime="{issued[0]}">{issued[1]}</time></td><td><time datetime="{due[0]}">{due[1]}</time></td>'
            f'<td>{tag}</td><td class="{c}__num">{amount}</td><td class="{c}__num">{balance}</td></tr>')


STATEMENT = dict(
    id="statement", name="Statement", family="Pattern", wide=True,
    tags=["statement", "several invoices", "balance", "table", "scroll"],
    html=f'''<section class="{c}" aria-label="Statement for Marlowe Dental Group">
  <header class="{c}__head">
    <div><h2 class="{c}__title">Statement</h2><p class="{c}__who">Marlowe Dental Group, <time datetime="2026-04-01">1 Apr</time> to <time datetime="2026-06-26">26 Jun 2026</time></p></div>
    <p class="{c}__due"><span class="{c}__label">Balance due</span> <span class="{c}__figure">$11,416.75 <span class="{c}__cur">USD</span></span></p>
  </header>
  <div class="{c}__scroll" role="region" aria-label="Invoices in this statement" tabindex="0">
    <table class="{c}__table"><caption class="{c}__sr">Invoices in this statement</caption>
      <thead><tr><th scope="col">Invoice</th><th scope="col">Issued</th><th scope="col">Due</th><th scope="col">Status</th><th class="{c}__num" scope="col">Amount</th><th class="{c}__num" scope="col">Balance</th></tr></thead>
      <tbody>
''' + "\n".join("        " + _st_row(c, *r) for r in _ST) + f'''
      </tbody>
      <tfoot><tr><th scope="row" colspan="4">Total</th><td class="{c}__num">$17,116.75</td><td class="{c}__num">$11,416.75</td></tr></tfoot>
    </table>
  </div>
  <div class="{c}__actions"><button class="{c}__btn {c}__btn--primary" type="button">Pay balance</button><button class="{c}__btn" type="button">{_DOWN}Download statement</button></div>
</section>''',
    css=f'''.{c} {{ --_k: var(--density, 1); display: grid; grid-template-columns: minmax(0, 1fr); gap: calc(16px * var(--_k)); box-sizing: border-box; width: 780px; max-width: 100%; color: var(--fg, #111318); font-size: 14px; line-height: 20px; text-align: start; }}
.{c}__head {{ display: flex; flex-wrap: wrap; align-items: flex-end; justify-content: space-between; gap: 12px 24px; }}
.{c}__title {{ margin: 0; font-size: 20px; font-weight: 600; line-height: 28px; letter-spacing: -.01em; }}
.{c}__who {{ margin: 0; color: var(--muted, #666e7b); font-size: 13px; }}
.{c}__due {{ display: grid; gap: 2px; margin: 0; }}
.{c}__label {{ color: var(--muted, #666e7b); font-size: 13px; }}
.{c}__figure {{ font-size: 24px; font-weight: 700; line-height: 1.2; letter-spacing: -.02em; font-variant-numeric: tabular-nums; }}
.{c}__cur {{ color: var(--muted, #666e7b); font-size: 12px; font-weight: 500; letter-spacing: .02em; }}
/* six columns don't fit a phone: the table scrolls inside its own named, focusable region and the invoice numbers stay put */
.{c}__scroll {{ position: relative; overflow-x: auto; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #ffffff); }}
.{c}__scroll:focus-visible {{ {_RING} }}
.{c}__table {{ width: 100%; min-width: 660px; border-collapse: separate; border-spacing: 0; font-variant-numeric: tabular-nums; }}
.{c} th, .{c} td {{ padding: calc(10px * var(--_k)) 12px; border-block-end: 1px solid var(--line, #e5e7eb); font-weight: 400; text-align: start; white-space: nowrap; }}
.{c} thead th {{ color: var(--muted, #666e7b); font-size: 12px; font-weight: 500; }}
.{c} tbody th {{ position: sticky; inset-inline-start: 0; background: var(--bg, #ffffff); font-weight: 600; }}
.{c} .{c}__num {{ text-align: end; }}
{_tag_css(c)}
.{c} tfoot > tr > * {{ border-block-end: 0; font-weight: 700; }}
.{c}__actions {{ display: flex; flex-wrap: wrap; gap: 8px; }}
.{c}__btn {{ {_BTN} }}
.{c}__btn:hover {{ {_TINT} }}
.{c}__btn--primary {{ {_PRIMARY} }}
.{c}__btn--primary:hover {{ {_PRIMARY_HOVER} }}
.{c}__btn:active {{ translate: 0 1px; }}
.{c}__btn:focus-visible {{ {_RING} }}
.{c}__sr {{ {_HIDE} }}
@media (pointer: coarse) {{ .{c}__btn {{ min-height: 44px; }} }}
@media (prefers-reduced-motion: reduce) {{ .{c}__btn {{ transition: none; }} .{c}__btn:active {{ translate: none; }} }}
@media (forced-colors: active) {{ .{c}__scroll {{ border-color: CanvasText; }} .{c}__status {{ border: 1px solid CanvasText; }} .{c}__btn {{ border-color: ButtonText; }} .{c}__btn--primary {{ border-width: 3px; }} .{c}__btn:focus-visible, .{c}__scroll:focus-visible {{ outline-color: Highlight; }} }}
@media print {{ .{c}__scroll {{ overflow: visible; {_PRINT_INK} }} .{c}__table {{ min-width: 0; }} .{c}__actions {{ display: none; }} .{c} tr {{ break-inside: avoid; }} }}''',
    note="Several invoices for one customer over a period, with what is still owed on each. A real table: the invoice number is the row header, every date is a time element, each status is a word with its icon, and the footer adds up both money columns. Six columns don't fit a phone, so the table scrolls inside its own named, focusable region with the numbers pinned, and the page never scrolls sideways.",
)
del c

PATTERNS = [PAY, RECEIPT, PANEL, STATEMENT]
STYLES = LOOK_STYLES + PATTERNS
