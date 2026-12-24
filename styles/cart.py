"""Shopping carts, covered end to end. The anatomy, the six looks, every state and the edge cases live in
styles/_cart_model.py; tools/build.py renders them into the complete component page. STYLES keeps the default of each
look (for counts and styles.css) plus the one-job patterns below. The patterns are the same anatomy with their own
skin and their own content, so cart.js drives them without a line of extra script: a drawer, a mini cart for a header
popover, a full cart page and a reorder list for trade accounts.

Without cart.js every one of them is a working form: number fields, an Update cart button, Remove and Checkout all
post to the server. The script shows the minus and plus buttons, hides Update cart, keeps the totals right, says the
new subtotal once and turns Remove into a line that can be undone. Every product, price and code is invented."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_cart_model", _P(__file__).with_name("_cart_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    roomy=True,
    slug="cart",
    name="Shopping carts",
    short="Carts",
    prefix="cart",
    blurb="Carts that are real lists and real forms: a number field between named minus and plus buttons, Remove with Undo, one spoken subtotal, and a total that never hides a cost.",
    families=MODEL.FAMILIES + ["Pattern"],
)

_ON = [p["id"] for p in MODEL.PARTS if p.get("on")]
LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "cart", "basket", "checkout", "quantity"],
         html=MODEL.render(L, MODEL.compose(None, None, _ON), L["id"]),
         css=MODEL.look_css(L), note=L["note"], look=True)
    for L in MODEL.LOOKS
]

_FOCUS = MODEL.FOCUS
PATTERNS = []


def _pattern(pid, m, root, rules, narrow=272):
    """A pattern is the model's anatomy with its own skin: (html, css) for the pseudo-look pid."""
    L = dict(id=pid, root=root, rules=rules, narrow=narrow)
    return MODEL.render(L, {**MODEL.compose(None, None, _ON), **m}, pid), MODEL.look_css(L)


# ------------------------------------------------------------------ a cart drawer: a native <dialog> docked to the end edge, the lines scrolling between the title and the summary
c = "cart-drawer"
_html, _css = _pattern(
    "drawer", dict(scroll=True, items=[MODEL.LAMP, MODEL.BOOK, MODEL.MUG]),
    "--_w: 380px; padding: calc(20px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 14px; background: var(--_bg);",
    [".{c}:not([open]) { display: none; }",
     ".{c}::backdrop { background: rgba(15, 17, 21, .45); }",
     # opened with showModal(): docked to the end edge at full height, the list taking the space between the title and the summary
     ".{c}:modal { position: fixed; inset-block: 0; inset-inline: auto 0; display: flex; flex-direction: column; height: 100dvh; max-width: calc(100vw - 32px); max-height: none; margin: 0; border-start-end-radius: 0; border-end-end-radius: 0; }",
     ".{c}:modal .{c}__lines { flex: 1 1 auto; min-height: 0; max-height: none; }",
     ".{c}__head { align-items: center; } .{c}__title { flex: 1 1 6em; } .{c}__shut { margin: 0; }",
     ".{c}__close { display: grid; place-items: center; width: 36px; height: 36px; margin: 0; padding: 0; border: 0; border-radius: 8px; background: transparent; color: var(--_fg); cursor: pointer; transition: background-color .15s; }",
     ".{c}__close:hover { background: color-mix(in srgb, var(--_fg) 10%, transparent); }",
     ".{c}__close:focus-visible { " + _FOCUS + " }",
     "@media (pointer: coarse) { .{c}__close { width: 44px; height: 44px; } }",
     "@media (prefers-reduced-motion: reduce) { .{c}__close { transition: none; } }",
     "@media (forced-colors: active) { .{c} { border-color: CanvasText; } .{c}__close { border: 1px solid ButtonText; } }"])
_shut = (f'    <form class="{c}__shut" method="dialog"><button class="{c}__close" type="submit" aria-label="Close cart">{MODEL.icon("x", "", 18)}</button></form>\n')
_html = _html.replace("<section ", "<dialog ", 1).replace("</section>", "</dialog>").replace("  </div>\n", _shut + "  </div>\n", 1)
PATTERNS.append(dict(
    id="drawer", name="Cart drawer", family="Pattern", tags=["drawer", "side panel", "dialog", "cart", "basket"],
    html=_html, css=_css,
    note="The cart in a native <dialog>: open it with showModal() from your cart button and it docks to the end edge at full height, the lines scrolling between the title and the summary so Checkout never leaves the screen. Escape and the Close button close it; focus returns to the button that opened it.",
))

# ------------------------------------------------------------------ a mini cart: the panel a header's cart button opens, with the subtotal and two ways on
c = "cart-mini"
_html, _css = _pattern(
    "mini", dict(scroll=True, promo_on=False, items=[MODEL.LAMP, MODEL.BOOK, MODEL.MUG], delivery_row=False, total_row=False,
                 fine="Delivery and promo codes are added at checkout.", view="View cart"),
    "--_w: 320px; --_th: 40px; --_qw: 40px; gap: calc(12px * var(--_k)); padding: calc(14px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 14px; background: var(--_bg); font-size: 13px;",
    [".{c}__title { font-size: 15px; line-height: 20px; letter-spacing: 0; } .{c}__line { padding-block: calc(10px * var(--_k)); } .{c}__thumb { margin-inline-end: 10px; border-radius: 8px; }",
     ".{c}--scroll .{c}__lines { max-height: 236px; }",
     ".{c}__row { font-size: 15px; font-weight: 600; line-height: 22px; } .{c}__term { color: var(--_fg); }",
     ".{c}__acts > * { flex: 1 1 0; } .{c}__view, .{c}__checkout { min-height: max(36px, calc(40px * var(--_k))); padding-inline: 12px; font-size: 14px; }",
     "@media (forced-colors: active) { .{c} { border-color: CanvasText; } }"], narrow=260)
PATTERNS.append(dict(
    id="mini", name="Mini cart", family="Pattern", tags=["mini cart", "popover", "header", "basket"],
    html=_html, css=_css,
    note="The panel a header's cart button opens: compact lines that scroll after two or three, the subtotal only, and two ways on, View cart and Checkout. It says in words that delivery and codes come later instead of calling the subtotal a total. Put it inside your popover; it brings no trigger of its own.",
))

# ------------------------------------------------------------------ a cart page: the lines in the wide column, the order summary in a panel beside them
c = "cart-page"
_html, _css = _pattern(
    "page", dict(title="Your cart", items=[MODEL.LAMP, MODEL.BOOK, MODEL.MUG], delivery=450),
    "--_w: 760px; --_th: 72px; display: flex; flex-wrap: wrap; align-items: flex-start; gap: calc(20px * var(--_k)) 32px;",
    [".{c}__head, .{c}__fail, .{c}__empty { flex: 1 1 100%; } .{c}__title { font-size: 24px; line-height: 32px; letter-spacing: -.02em; }",
     ".{c}__lines { flex: 999 1 360px; min-width: 0; } .{c}__line { padding-block: calc(18px * var(--_k)); } .{c}__thumb { margin-inline-end: 16px; border-radius: 12px; } .{c}__name { font-size: 15px; line-height: 22px; }",
     # the summary: a panel that stays in view while the lines scroll past it; under the lines when the two don't fit side by side
     ".{c}__side { box-sizing: border-box; flex: 1 1 250px; min-width: 0; position: sticky; inset-block-start: 16px; padding: calc(18px * var(--_k)); border: 1px solid transparent; border-radius: 14px; background: var(--bg-2, #f4f5f7); }",
     ".{c}__code { background: var(--bg, #ffffff); } .{c}__row--total { font-size: 18px; line-height: 26px; }",
     "@media (forced-colors: active) { .{c}__side { border-color: CanvasText; } }"], narrow=296)
_html = _html.replace("<h3 ", "<h2 ").replace("</h3>", "</h2>")
PATTERNS.append(dict(
    id="page", name="Cart page", family="Pattern", tags=["cart page", "order summary", "two columns", "checkout"], wide=True,
    html=_html, css=_css,
    note="The full page before checkout: the lines in the wide column with larger pictures, and the order summary in a panel beside them that stays in view as the list scrolls. Delivery is known here, so it is a figure and the last row is the total. The panel drops under the lines when the two no longer fit side by side.",
))

# ------------------------------------------------------------------ a reorder list for trade accounts: many lines, case quantities, product codes, VAT as its own row
c = "cart-reorder"
_CASES = [
    dict(sku="ppr-a4", name="Copier paper A4, 80 gsm", variant="Case of 5 reams", code="PPR-A4-80", price=1850, qty=12),
    dict(sku="pen-bk", name="Ballpoint pens, black", variant="Case of 50", code="PEN-BK-50", price=950, qty=6),
    dict(sku="stk-76", name="Sticky notes, 76 mm", variant="Case of 12 pads", code="STK-76-12", price=720, qty=10),
    dict(sku="laf-a4", name="Lever arch files, A4", variant="Case of 10", code="LAF-A4-10", price=2140, qty=4),
    dict(sku="wbm-as", name="Whiteboard markers, assorted", variant="Case of 8", code="WBM-AS-08", price=680, qty=5),
]
_html, _css = _pattern(
    "reorder", dict(title="Reorder list", count=[["one", "{n} case"], ["other", "{n} cases"]], items=_CASES, thumbs_on=False, promo_on=False,
                    each="per case", subtotal="Subtotal, before VAT", tax=20, delivery_text="Included in case prices", total_before="Total", fine="",
                    update="Update quantities", checkout="Review order"),
    "--_w: 680px; --_qw: 56px;",
    [".{c}__title { font-size: 20px; line-height: 28px; } .{c}__line { padding-block: calc(8px * var(--_k)); }",
     ".{c}__sku { letter-spacing: .02em; " + MODEL.MONO + " font-size: 12px; }",
     MODEL.ROW,
     "@container (min-width: 480px) { .{c}__info { grid-template-columns: auto minmax(0, 1fr); column-gap: 12px; } .{c}__name { grid-column: 1 / -1; } .{c}__side { justify-self: end; width: 300px; max-width: 100%; } }"])
PATTERNS.append(dict(
    id="reorder", name="Reorder list", family="Pattern", tags=["b2b", "reorder", "bulk", "trade", "wholesale"], wide=True,
    html=_html, css=_css,
    note="A repeat order for a trade account: no pictures, a product code under each name, wider fields for case quantities, and each line read across as price × quantity = total. VAT is its own row under a subtotal that says it is before VAT, and the button reads Review order because nothing is placed yet.",
))

STYLES = LOOK_STYLES + PATTERNS

# Curation (styles/_retired.py): styles that are dated, repeat another style's idea or belong to another component
# are taken off the page here. Their definitions stay above, so removing one line from the list brings one back.
import importlib.util as _ru
from pathlib import Path as _RP
_rs = _ru.spec_from_file_location("_retired", _RP(__file__).with_name("_retired.py"))
_retired = _ru.module_from_spec(_rs)
_rs.loader.exec_module(_retired)
STYLES = _retired.keep(COMPONENT["slug"], STYLES, globals().get("MODEL"), COMPONENT)
