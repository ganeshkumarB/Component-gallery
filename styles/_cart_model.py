"""Shopping carts, covered end to end: one anatomy (a real list of lines, each with a name, an option, a unit price, a
native number input between a minus and a plus button, a line total and Remove; a promo code behind a disclosure; a
summary that never hides a cost; one status line), six looks, every state and the edge cases of changing a cart.
Rendered by render() here and, in the browser, by src/assets/js/render-cart.js (a line-for-line port; tools/check.py
compares the two).

Anatomy:  <section class="cart-{look}[ --scroll]" [lang] [dir] data-ug="cart" data-currency="GBP" [data-state] aria-labelledby>
            <div __head> <h3 __title id> [<p __count data-one data-other>3 items</p>] </div>
            <div __fail hidden> <svg __warn> <p __error id> <button __button __retry aria-describedby>Try again</button> </div>
            <ul __lines data-gone data-undo data-undo-name>
              <li __line data-price="48.00" [data-state="updating" aria-busy] [hidden]>
                [<span __thumb aria-hidden> <svg> </span>]
                <div __info> <p __name> [<p __variant>] [<p __sku>] [<p __stock> <svg __flag> Out of stock… </p>] </div>
                <p __unit> <span __price>£48.00</span> <span __each>each</span> </p>
                <div __qty> <button __step data-step="-1" aria-label="Decrease quantity of Desk lamp" hidden>
                  <label __field> <span __sr>Quantity of Desk lamp</span> <input __input type="number" min="1" [max] form> </label>
                  <button __step data-step="1" aria-label="Increase quantity of Desk lamp" [disabled] hidden> </div>
                <p __total> <span __sr>Total: </span> <span __sum>£48.00</span> </p>
                <form __drop method="post"> <button __remove type="submit" name="remove" value aria-label="Remove Desk lamp"> <svg __x> <span __rm>Remove</span> </button> </form>
                [<p __hint id [hidden]>Limit of 5 per order.</p>]
              </li>
              [<li __undo> <p __gone>Linen notebook removed</p> <button __button __restore>Undo</button> <input type="hidden" name="remove"> </li>]
            </ul>
            <div __side>
              [<details __promo> <summary __toggle>Add a promo code <svg __chev></summary>
                 <form __entry method="post"> <label __sr for> <input __code id aria-describedby> <button __button __apply>Apply</button> <p __msg id data-empty hidden> </form> </details>]
              <form __summary id method="post">
                <dl __sums> <div __row> <dt __term>Subtotal</dt> <dd __amount __subtotal>£76.00</dd> </div> … <div __row __row--total> … <dd __amount __grand> </div> </dl>
                [<p __fine>Prices include VAT.</p>]
                <div __acts> <button __button __update type="submit">Update cart</button> [<a __button __view>] <button __checkout type="submit" name="checkout">Checkout</button> </div>
              </form>
            </div>
            <div __empty hidden> <p __none>Your cart is empty</p> <a __button __browse>Continue shopping</a> </div>
            <p __status role="status" data-subtotal data-removed data-restored>      cart.js speaks here, once per change
          </section>
The markup alone is a working cart with three kinds of form, so the Enter key always does the expected thing: the
quantities belong to the summary form (form="…"), whose first submit button is Update cart; each Remove is the only
button of its own small form; the promo code has its own. Checkout is a submit button of the summary form too, so the
quantities on screen always travel with it. The minus and plus buttons ship with hidden: cart.js shows them, hides
Update cart, keeps the totals right in the root's currency (data-currency, through Intl.NumberFormat), says the new
subtotal once and turns Remove into a line that can be undone. Every product, price and code here is invented.
"""
import html as _h
import re as _re

SVG = '<svg{c} aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {"minus": '<path d="M6 12h12"/>',
         "plus": '<path d="M12 6v12M6 12h12"/>',
         "x": '<path d="m6 6 12 12M18 6 6 18"/>',
         "chev": '<path d="m6 9 6 6 6-6"/>',
         "alert": '<circle cx="12" cy="12" r="9"/><path d="M12 8v4.5M12 16h.01"/>',
         "off": '<circle cx="12" cy="12" r="9"/><path d="m6 6 12 12"/>',
         # product pictures: small drawings, hidden from screen readers. Swap in your image with an empty alt.
         "lamp": '<path d="M9 3h6l3 8H6z"/><path d="M12 11v9M8 21h8"/>',
         "book": '<path d="M6 3h11a1 1 0 0 1 1 1v16a1 1 0 0 1-1 1H6z"/><path d="M6 3v18M10 8h4"/>',
         "mug": '<path d="M5 8h10v8a4 4 0 0 1-4 4H9a4 4 0 0 1-4-4z"/><path d="M15 10h2a2 2 0 0 1 0 5h-2"/>',
         "plant": '<path d="M7 14h10l-1 7H8z"/><path d="M12 14V6"/><path d="M12 9c0-3 2-5 5-5 0 3-2 5-5 5z"/>',
         "candle": '<path d="M8 11h8v10H8z"/><path d="M12 11V8"/><path d="M12 3c1.5 1.5 1.5 3 0 4-1.5-1-1.5-2.5 0-4z"/>',
         "bag": '<path d="M5 8h14l-1 13H6z"/><path d="M9 8a3 3 0 0 1 6 0"/>',
         "box": '<path d="m4 8 8-4 8 4v8l-8 4-8-4z"/><path d="m4 8 8 4 8-4M12 12v8"/>'}


def icon(name, cls="", size=18):
    return SVG.replace("{c}", f' class="{cls}"' if cls else "").replace("{s}", str(size)).replace("{p}", ICONS[name])


# ------------------------------------------------------------------ looks (the skin over the anatomy)
# narrow: the container width (px) under which a line stacks; it depends on the look's padding and picture.
# root: the look's variables and surface, written into the root rule (--_w width, --_th picture size, --_qw the
# quantity field's width, --_tile the picture's fill, --_cbg / --_cfg / --_chover Checkout's fill, ink and hover).
# rules: its own CSS, {c} = the look.
MONO = "font-family: ui-monospace, SFMono-Regular, Menlo, monospace;"
# Remove as an icon button: the name stays in aria-label
ICON_REMOVE = [".{c}__rm { display: none; } .{c}__x { display: block; } .{c}__remove { border-radius: 50%; color: var(--_fg); }",
               ".{c}__remove:hover { background: color-mix(in srgb, var(--_fg) 10%, transparent); }"]
# one row per line once the cart is 480px wide: name, unit price ×, quantity, = line total, Remove
ROW = ('@container (min-width: 480px) { .{c}__lines { grid-template-columns: auto minmax(0, 1fr) auto auto auto auto; } .{c}__undo { grid-column: 1 / -1; } '
       '.{c}__line { grid-column: 1 / -1; grid-template-columns: auto minmax(0, 1fr) auto auto minmax(76px, auto) auto; grid-template-columns: subgrid; '
       'grid-template-areas: "thumb info unit qty total drop" "thumb hint hint hint hint hint"; align-items: center; } '
       ".{c}__unit { margin-block-start: 0; padding-inline: 12px 10px; white-space: nowrap; } .{c}__each { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; } "
       '.{c}__price::after { content: " ×"; content: " ×" / ""; } .{c}__sum::before { content: "= "; content: "= " / ""; color: var(--_mut); font-weight: 400; } '
       ".{c}__qty, .{c}__drop { margin-block-start: 0; } .{c}__drop { margin-inline-start: 4px; } }")
LOOKS = [
    dict(id="plain", name="Plain", family="Minimal", root="--_w: 420px;", rules=[],
         note="The reference cart: lines between hairlines, the quantity under the name, line totals down the end edge, and the summary underneath with one dark Checkout. For a cart page or a panel where the products should carry the page."),
    dict(id="cards", name="Line cards", family="Cards", narrow=308,
         root=("--_w: 420px; --_th: 64px; --_tile: var(--bg, #ffffff); --_cbg: var(--accent, #2f62e8); --_cfg: var(--on-accent, #ffffff); "
               "--_chover: color-mix(in srgb, var(--accent, #2f62e8) 86%, var(--fg, #111318));"),
         rules=[
             ".{c}__lines { gap: calc(8px * var(--_k)); border: 0; }",
             '.{c}__line { grid-template-areas: "thumb info drop" "thumb unit unit" "thumb qty total" "thumb hint hint"; padding: calc(16px * var(--_k)); border: 1px solid transparent; border-radius: 16px; background: var(--bg-2, #f4f5f7); }',
             '@container (max-width: 308px) { .{c}__line { grid-template-areas: "thumb info drop" "unit unit unit" "qty qty total" "hint hint hint"; } }',
             ".{c}__thumb { border-radius: 12px; } .{c}__qty, .{c}__step, .{c}__input { border-radius: 999px; } .{c}__total { align-self: center; margin-block-start: calc(8px * var(--_k)); font-size: 15px; } .{c}__drop { align-self: start; margin-block-start: 0; }",
             *ICON_REMOVE,
             ".{c}__undo { padding: calc(8px * var(--_k)) calc(12px * var(--_k)); border: 1px dashed var(--_edge); border-radius: 16px; }",
             ".{c}__row--total { padding: 0; border: 0; font-size: 22px; line-height: 28px; letter-spacing: -.02em; } .{c}__row--total .{c}__amount { letter-spacing: -.03em; } .{c}__checkout { border-radius: 999px; }"],
         note="Each line is its own soft card with a larger picture, a pill stepper and Remove as an icon in the corner; the summary has no box, only a large total and an accent pill. For shops where the picture sells the product."),
    dict(id="slip", name="Slip", family="Document", narrow=264,
         root=("--_w: 340px; --_th: 40px; --_bg: var(--bg-2, #f4f5f7); --_tile: transparent; --_rule: var(--muted, #666e7b); "
               "padding: calc(20px * var(--_k)) 20px; border: 1px solid transparent; border-radius: 6px; background: var(--_bg);"),
         rules=[
             ".{c}__head { flex-direction: column; align-items: center; text-align: center; } .{c}__title { font-size: 13px; line-height: 20px; letter-spacing: .14em; text-transform: uppercase; }",
             ".{c}__lines, .{c}__row--total { border-block-start-style: dashed; } .{c}__line, .{c}__undo { border-block-end-style: dashed; }",
             ".{c}__thumb { box-sizing: border-box; border: 1px dashed var(--_edge); border-radius: 4px; } .{c}__total, .{c}__unit, .{c}__amount, .{c}__input { " + MONO + " }",
             '.{c}__row { column-gap: 0; } .{c}__row:not(.{c}__row--total)::after { content: ""; order: 1; flex: 1 1 16px; align-self: flex-end; margin: 0 6px 5px; border-block-end: 1px dotted var(--_edge); } .{c}__amount { order: 2; margin-inline-start: 0; }',
             ".{c}__row--total { font-size: 20px; line-height: 28px; } .{c}__checkout, .{c}__button, .{c}__qty, .{c}__step, .{c}__input, .{c}__code { border-radius: 4px; }"],
         note="A narrow paper slip on a quiet fill: a centred title in capitals, dashed rules, figures in monospace and dotted leaders from each label to its amount. For an order summary beside a checkout form, or a cart in a narrow panel."),
    dict(id="ledger", name="Ledger", family="Dense",
         root="--_w: 560px; --_th: 32px; --_qw: 40px; gap: 0; border: 1px solid var(--line, #e5e7eb); border-radius: 14px; background: var(--_bg); box-shadow: 0 1px 2px rgba(16, 24, 40, .04); font-size: 13px;",
         rules=[
             ".{c}__head { padding: calc(12px * var(--_k)) 16px; border-block-end: 1px solid var(--_rule); border-radius: 13px 13px 0 0; background: var(--bg-2, #f4f5f7); } .{c}__title { font-size: 14px; line-height: 20px; letter-spacing: 0; }",
             ".{c}__lines { border: 0; } .{c}--scroll .{c}__lines { margin-inline: 0; padding-inline: 0; } .{c}__line, .{c}__undo { padding-inline: 16px; } .{c}__thumb { margin-inline-end: 12px; border-radius: 8px; } .{c}__fail, .{c}__empty { margin: calc(12px * var(--_k)) 16px; }",
             ".{c}__side { padding: calc(16px * var(--_k)) 16px; border-radius: 0 0 13px 13px; background: var(--bg-2, #f4f5f7); } .{c}__row--total { font-size: 15px; } .{c}__checkout { min-height: max(36px, calc(40px * var(--_k))); border-radius: 8px; font-size: 14px; }",
             *ICON_REMOVE, ROW,
             "@container (min-width: 480px) { .{c}__side { grid-template-columns: minmax(0, 1fr) minmax(0, 250px); column-gap: 24px; align-items: start; } .{c}__promo { grid-column: 1; } .{c}__summary { grid-column: 2; } }"],
         note="One framed sheet with a tinted head and foot. From 480px each line is a single row that reads as a sum: unit price × quantity = line total; the promo code and the totals share the foot. For admin screens, order editors and anywhere many lines must fit."),
    dict(id="ink", name="Ink total", family="Inverted", root="--_w: 400px;",
         rules=[
             ".{c}__thumb { border-radius: 50%; } .{c}__count { padding: 2px 10px; border-radius: 999px; background: var(--bg-2, #f4f5f7); color: var(--_fg); font-weight: 600; }",
             ".{c}__summary { --_fg: var(--bg, #ffffff); --_bg: var(--fg, #111318); --_mut: color-mix(in srgb, var(--bg, #ffffff) 90%, var(--fg, #111318)); --_rule: color-mix(in srgb, var(--bg, #ffffff) 40%, var(--fg, #111318)); "
             "--_edge: color-mix(in srgb, var(--bg, #ffffff) 80%, var(--fg, #111318)); --_ring: var(--bg, #ffffff); --_chover: color-mix(in srgb, var(--bg, #ffffff) 86%, var(--fg, #111318)); "
             "padding: calc(20px * var(--_k)); border: 1px solid transparent; border-radius: 16px; background: var(--_bg); color: var(--_fg); }",
             ".{c}__row--total { font-size: 24px; line-height: 32px; letter-spacing: -.02em; } .{c}__row--total .{c}__amount { letter-spacing: -.03em; } .{c}__checkout { border-radius: 12px; }",
             "@media (forced-colors: active) { .{c}__summary { --_fg: CanvasText; --_bg: Canvas; --_mut: CanvasText; --_rule: CanvasText; --_edge: CanvasText; --_ring: Highlight; border-color: CanvasText; } }"],
         note="Quiet lines with round pictures, then the summary as one block in the page's ink with the total in large figures and a light Checkout. Fill and ink both come from the tokens, so they flip together in dark mode. For a cart where the next step is the point."),
    dict(id="brutalist", name="Brutalist", family="Playful", narrow=284,
         root=("--_w: 420px; --_bg: color-mix(in srgb, var(--bg, #ffffff) 90%, #ffcd05); --_mut: var(--fg, #111318); --_rule: var(--fg, #111318); --_edge: var(--fg, #111318); --_tile: var(--bg, #ffffff); "
               "--_cbg: var(--accent, #2f62e8); --_cfg: var(--on-accent, #ffffff); --_chover: var(--accent, #2f62e8); "
               "padding: calc(16px * var(--_k)); border: 2px solid var(--_fg); background: var(--_bg); box-shadow: 4px 4px 0 var(--_fg); " + MONO),
         rules=[
             ".{c}__title { font-size: 16px; letter-spacing: .04em; text-transform: uppercase; } .{c}__lines, .{c}__line, .{c}__undo, .{c}__row--total { border-block-width: 2px; }",
             ".{c}__thumb, .{c}__qty, .{c}__step, .{c}__input, .{c}__button, .{c}__code, .{c}__checkout, .{c}__fail, .{c}__remove, .{c}__tag { border-radius: 0; } .{c}__tag { border: 2px solid var(--_fg); background: transparent; color: var(--_fg); } .{c}__thumb { box-sizing: border-box; border: 2px solid var(--_fg); } .{c}__qty, .{c}__button, .{c}__code, .{c}__fail { border-width: 2px; }",
             ".{c}__rm { font-size: 12px; font-weight: 600; text-transform: uppercase; } .{c}__checkout { border: 2px solid var(--_fg); box-shadow: 3px 3px 0 var(--_fg); letter-spacing: .04em; text-transform: uppercase; transition: translate .12s, box-shadow .12s; }",
             ".{c}__checkout:hover { translate: -1px -1px; box-shadow: 4px 4px 0 var(--_fg); }",
             ".{c}__checkout:active { translate: 2px 2px; box-shadow: 1px 1px 0 var(--_fg); }"],
         note="A hard frame and a hard shadow on a warm fill that follows the page's theme, in monospace: square steppers, heavy rules and an accent Checkout that lifts on hover and lands when pressed. For internal tools and shops with a personality."),
]
FAMILIES = ["Minimal", "Cards", "Document", "Dense", "Inverted", "Playful"]

_HIDE = "position: absolute; inset-block-start: 0; inset-inline-start: 0; width: 1px; height: 1px; margin: 0; padding: 0; overflow: hidden; clip-path: inset(50%); white-space: nowrap;"
FOCUS = "outline: 2px solid var(--_ring); outline-offset: 2px;"
# every look and every pattern starts from these rules; {c} = the block, {root} = the look's own root declarations
BASE_CSS = [
    ".{c} { --_k: var(--density, 1); --_bg: var(--bg, #ffffff); --_fg: var(--fg, #111318); --_mut: var(--muted, #666e7b); --_rule: var(--line, #e5e7eb); --_edge: var(--muted, #666e7b); --_ring: var(--accent, #2f62e8); "
    "container-type: inline-size; position: relative; box-sizing: border-box; display: grid; grid-template-columns: minmax(0, 1fr); gap: calc(16px * var(--_k)); width: var(--_w, 420px); max-width: 100%; margin: 0; "
    "color: var(--_fg); font-size: 14px; line-height: 20px; text-align: start; {root} }",
    ".{c}__head { display: flex; flex-wrap: wrap; align-items: baseline; justify-content: space-between; gap: 2px 12px; } .{c}__title { margin: 0; font-size: 18px; font-weight: 600; line-height: 24px; letter-spacing: -.01em; overflow-wrap: anywhere; } "
    ".{c}__count { margin: 0; color: var(--_mut); font-size: 13px; line-height: 18px; }",
    # the lines: a real list. A long one can scroll between the head and the summary (--scroll)
    ".{c}__lines { display: grid; grid-template-columns: minmax(0, 1fr); margin: 0; padding: 0; border-block-start: 1px solid var(--_rule); list-style: none; } "
    ".{c}--scroll .{c}__lines { max-height: 264px; margin-inline: -4px; padding-inline: 4px; overflow-y: auto; overscroll-behavior: contain; }",
    '.{c}__line { position: relative; display: grid; grid-template-columns: auto minmax(0, 1fr) auto; grid-template-areas: "thumb info total" "thumb unit unit" "thumb qty drop" "thumb hint hint"; align-items: start; '
    "padding-block: calc(14px * var(--_k)); border-block-end: 1px solid var(--_rule); }",
    # a narrow container: the picture stays beside the name only, so the stepper and Remove get the full width
    '@container (max-width: {narrow}px) { .{c}__line { grid-template-areas: "thumb info total" "unit unit unit" "qty qty drop" "hint hint hint"; } .{c}__thumb { max-width: 40px; max-height: 40px; } }',
    ".{c}__thumb { grid-area: thumb; display: grid; place-items: center; width: var(--_th, 48px); height: var(--_th, 48px); margin-inline-end: 12px; border-radius: 10px; background: var(--_tile, var(--bg-2, #f4f5f7)); color: var(--_fg); }",
    ".{c}__info { grid-area: info; display: grid; gap: 2px; min-width: 0; } .{c}__name { margin: 0; font-weight: 600; letter-spacing: -.01em; overflow-wrap: anywhere; } "
    ".{c}__variant, .{c}__sku, .{c}__unit { margin: 0; color: var(--_mut); font-size: 13px; line-height: 18px; overflow-wrap: anywhere; } .{c}__unit { grid-area: unit; margin-block-start: 2px; }",
    # out of stock: said in words with an icon, the picture drawn as an outline, no quantity and no line total
    ".{c}__stock { display: flex; align-items: flex-start; gap: 6px; margin: 2px 0 0; font-size: 13px; font-weight: 500; line-height: 18px; } .{c}__flag { flex: none; margin-block-start: 2px; } "
    ".{c}__line--out .{c}__thumb { box-sizing: border-box; border: 1px dashed var(--_edge); background: transparent; }",
    # money: tabular figures, aligned to the end
    ".{c}__total { grid-area: total; margin: 0; padding-inline-start: 12px; font-weight: 600; text-align: end; white-space: nowrap; } .{c}__total, .{c}__unit, .{c}__amount { font-variant-numeric: tabular-nums; }",
    # quantity: a native number input between minus and plus. The buttons ship hidden; cart.js shows them
    ".{c}__qty { grid-area: qty; justify-self: start; display: inline-flex; margin-block-start: calc(8px * var(--_k)); border: 1px solid var(--_edge); border-radius: 8px; background: var(--_bg); } .{c}__field { display: flex; }",
    ".{c}__step { flex: none; display: grid; place-items: center; width: 36px; min-height: 36px; margin: 0; padding: 0; border: 0; border-radius: 7px; background: transparent; color: inherit; cursor: pointer; transition: background-color .15s; }",
    ".{c}__step:hover { background: color-mix(in srgb, var(--_fg) 10%, transparent); }",
    ".{c}__step:active { background: color-mix(in srgb, var(--_fg) 20%, transparent); }",
    ".{c}__step:disabled { background: transparent; opacity: .4; cursor: not-allowed; }",
    ".{c}__input { box-sizing: border-box; width: var(--_qw, 44px); min-height: 36px; margin: 0; padding: 0 2px; border: 0; border-radius: 7px; background: transparent; color: inherit; font: inherit; font-weight: 600; text-align: center; font-variant-numeric: tabular-nums; }",
    ".{c}__step:not([hidden]) + .{c}__field .{c}__input { -moz-appearance: textfield; appearance: textfield; } .{c}__step:not([hidden]) + .{c}__field .{c}__input::-webkit-inner-spin-button { -webkit-appearance: none; margin: 0; }",
    # Remove: its own small form, so Enter in a quantity never removes a line
    ".{c}__drop { grid-area: drop; justify-self: end; margin: calc(8px * var(--_k)) 0 0; margin-inline-start: 12px; } "
    ".{c}__remove { display: inline-flex; align-items: center; justify-content: center; box-sizing: border-box; min-width: 36px; min-height: 36px; margin: 0; padding: 0 4px; border: 0; border-radius: 6px; background: transparent; color: var(--_mut); "
    "font: inherit; font-size: 13px; text-decoration: underline transparent; text-underline-offset: 3px; cursor: pointer; transition: color .15s, text-decoration-color .15s, background-color .15s; }",
    ".{c}__remove:hover { color: var(--_fg); text-decoration-color: currentColor; }",
    ".{c}__remove:active, .{c}__button:active, .{c}__checkout:active { translate: 0 1px; }",
    ".{c}__x { display: none; }",
    ".{c}__hint { grid-area: hint; margin: calc(6px * var(--_k)) 0 0; font-size: 13px; line-height: 18px; }",
    # updating: the line total waits in the quiet ink beside a small ring; aria-busy on the line says it to assistive technology
    '.{c}__line[data-state="updating"] .{c}__total { color: var(--_mut); } .{c}__line[data-state="updating"] .{c}__total::before { content: ""; display: inline-block; box-sizing: border-box; width: 12px; height: 12px; margin-inline-end: 6px; '
    "border: 2px solid currentColor; border-block-start-color: transparent; border-radius: 50%; vertical-align: -1px; animation: {c}-spin .8s linear infinite; } @keyframes {c}-spin { to { rotate: 1turn; } }",
    ".{c}__step:focus-visible, .{c}__input:focus-visible, .{c}__remove:focus-visible, .{c}__button:focus-visible, .{c}__checkout:focus-visible, .{c}__code:focus-visible, .{c}__toggle:focus-visible { " + FOCUS + " }",
    # removed: an Undo row in the line's place
    ".{c}__undo { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 4px 12px; padding-block: calc(10px * var(--_k)); border-block-end: 1px solid var(--_rule); } "
    ".{c}__gone { flex: 1 1 8em; min-width: 0; margin: 0; color: var(--_mut); overflow-wrap: anywhere; }",
    ".{c}__button { display: inline-flex; align-items: center; justify-content: center; box-sizing: border-box; min-height: 36px; margin: 0; padding: 0 14px; border: 1px solid var(--_edge); border-radius: 8px; background: transparent; color: var(--_fg); "
    "font: inherit; font-size: 13px; font-weight: 600; text-decoration: none; white-space: nowrap; cursor: pointer; transition: background-color .15s, border-color .15s; }",
    ".{c}__button:hover { border-color: var(--_fg); background: color-mix(in srgb, var(--_fg) 8%, transparent); }",
    # promo code: a native <details>, so the field is there when wanted and out of the way when not
    ".{c}__side { display: grid; grid-template-columns: minmax(0, 1fr); gap: calc(12px * var(--_k)); } .{c}__toggle { display: inline-flex; align-items: center; gap: 6px; min-height: 36px; border-radius: 6px; font-size: 13px; font-weight: 600; cursor: pointer; list-style: none; } "
    ".{c}__toggle::-webkit-details-marker { display: none; } .{c}__chev { transition: rotate .15s; } .{c}__promo[open] .{c}__chev { rotate: 180deg; }",
    ".{c}__toggle:hover { text-decoration: underline; text-underline-offset: 3px; }",
    ".{c}__entry { display: grid; grid-template-columns: minmax(0, 1fr) auto; gap: 6px 8px; margin: 2px 0 0; } "
    ".{c}__code { box-sizing: border-box; min-width: 0; min-height: 36px; margin: 0; padding: 0 10px; border: 1px solid var(--_edge); border-radius: 8px; background: var(--_bg); color: var(--_fg); font: inherit; }",
    '.{c}__code[aria-invalid="true"] { border-color: var(--danger, #b42318); box-shadow: inset 0 0 0 1px var(--danger, #b42318); } .{c}__msg { grid-column: 1 / -1; margin: 0; font-size: 13px; line-height: 18px; } '
    '.{c}__code[aria-invalid="true"] ~ .{c}__msg { color: var(--danger, #b42318); font-weight: 500; }',
    # the summary: every row a term and an amount; what is still to come is said in words
    ".{c}__summary { display: grid; grid-template-columns: minmax(0, 1fr); gap: calc(12px * var(--_k)); margin: 0; } .{c}__sums { display: grid; gap: calc(6px * var(--_k)); margin: 0; } "
    ".{c}__row { display: flex; flex-wrap: wrap; align-items: baseline; justify-content: space-between; gap: 2px 16px; } .{c}__term { color: var(--_mut); } .{c}__amount { margin: 0; margin-inline-start: auto; text-align: end; }",
    ".{c}__row--total { padding-block-start: calc(12px * var(--_k)); border-block-start: 1px solid var(--_rule); font-size: 16px; font-weight: 650; line-height: 24px; letter-spacing: -.01em; } .{c}__row--total .{c}__term { color: var(--_fg); } "
    ".{c}__tag { padding: 2px 8px; border: 1px solid transparent; border-radius: 999px; background: color-mix(in srgb, var(--success, #067647) 12%, var(--_bg)); color: color-mix(in srgb, var(--success, #067647) 50%, var(--_fg)); font-size: 12px; font-weight: 600; } .{c}__fine { margin: 0; color: var(--_mut); font-size: 13px; line-height: 18px; }",
    ".{c}__acts { display: flex; flex-wrap: wrap; gap: 8px; } .{c}__checkout { flex: 1 1 auto; display: inline-flex; align-items: center; justify-content: center; box-sizing: border-box; min-height: calc(44px * var(--_k)); margin: 0; padding: 0 20px; "
    "border: 0; border-radius: 10px; background: var(--_cbg, var(--_fg)); color: var(--_cfg, var(--_bg)); font: inherit; font-size: 15px; font-weight: 600; white-space: nowrap; cursor: pointer; transition: background-color .15s; }",
    ".{c}__checkout:hover { background: var(--_chover, var(--fg-hover, #2a2d36)); }",
    # a failed update, an empty cart and a cart still loading
    ".{c}__fail { display: flex; flex-wrap: wrap; align-items: center; gap: 8px 10px; padding: calc(12px * var(--_k)) 16px; border: 1px solid var(--danger, #b42318); border-radius: 12px; } .{c}__warn { flex: none; color: var(--danger, #b42318); } "
    ".{c}__error { flex: 1 1 12em; min-width: 0; margin: 0; font-size: 13px; line-height: 18px; }",
    ".{c}__empty { display: grid; justify-items: start; gap: calc(10px * var(--_k)); } .{c}__none { margin: 0; color: var(--_mut); } "
    ".{c}__bone { display: block; width: 100%; height: 12px; margin-block: 4px; border-radius: 4px; background: color-mix(in srgb, var(--_fg) 14%, transparent); } .{c}__bone--short { width: 55%; } .{c}__bone--sum { width: 56px; }",
    '.{c}[data-state="empty"] .{c}__side, .{c}[data-state="empty"] .{c}__count { display: none; }',
    ".{c}__step[hidden], .{c}__line[hidden], .{c}__button[hidden], .{c}__fail[hidden], .{c}__empty[hidden] { display: none; }",
    ".{c}__status, .{c}__sr { " + _HIDE + " }",
]
TAIL_CSS = [
    "@media (pointer: coarse) { .{c}__step { width: 44px; } .{c}__step, .{c}__input, .{c}__remove, .{c}__button, .{c}__code, .{c}__toggle, .{c}__checkout { min-height: 44px; } .{c}__remove { min-width: 44px; } }",
    '@media (prefers-reduced-motion: reduce) { .{c}__step, .{c}__remove, .{c}__button, .{c}__checkout, .{c}__chev { transition: none; } .{c}__remove:active, .{c}__button:active, .{c}__checkout:active { translate: none; } '
    '.{c}__line[data-state="updating"] .{c}__total::before { animation: none; } }',
    "@media (forced-colors: active) { .{c} { --_fg: CanvasText; --_bg: Canvas; --_mut: CanvasText; --_rule: CanvasText; --_edge: CanvasText; --_ring: Highlight; } .{c}__thumb, .{c}__fail { border: 1px solid CanvasText; } "
    '.{c}__checkout, .{c}__step { border: 1px solid ButtonText; } .{c}__step:disabled { border-color: GrayText; color: GrayText; opacity: 1; } .{c}__code[aria-invalid="true"] { border-width: 2px; box-shadow: none; } .{c}__bone { background: GrayText; } }',
]


def look_css(L):
    c = f"cart-{L['id']}"
    lines = BASE_CSS + L["rules"] + TAIL_CSS
    return "\n".join(x.replace("{root}", L["root"]).replace("{narrow}", str(L.get("narrow", 272))).replace("{c}", c) for x in lines)


# ------------------------------------------------------------------ the content model and its renderer
# Every product, price, option and code here is invented. Prices are in the currency's smallest unit (pence).
LAMP = dict(sku="lamp", name="Desk lamp", variant="Matte black · Warm white", price=4800, qty=1, icon="lamp")
BOOK = dict(sku="notebook", name="Linen notebook", variant="A5 · Dotted", price=1400, qty=2, icon="book")
MUG = dict(sku="mug", name="Stoneware mug", variant="Sand · 350 ml", price=1800, qty=2, icon="mug")
PLANTER = dict(sku="planter", name="Ceramic planter", variant="Chalk · 18 cm", price=3200, qty=1, icon="plant")
CANDLE = dict(sku="candle", name="Beeswax candle", variant="Unscented · 40 hours", price=1200, qty=3, icon="candle")
TOTE = dict(sku="tote", name="Cotton tote", variant="Natural", price=900, qty=1, icon="bag")
BASE = dict(
    title="Your cart", count=[["one", "{n} item"], ["other", "{n} items"]],
    currency="GBP", money=dict(pre="£", neg="-£", post="", group=",", dec="."),
    items=[LAMP, BOOK], each="each",
    qty_label="Quantity of {name}", dec="Decrease quantity of {name}", inc="Increase quantity of {name}",
    remove="Remove", remove_name="Remove {name}", line_total="Total:",
    limit="Limit of {max} per order.", stock="Out of stock. Not counted in the total.",
    gone="{name} removed", undo="Undo", undo_name="Undo removing {name}",
    promo_toggle="Add a promo code", promo_label="Promo code", apply="Apply", promo_empty="Enter a code first.",
    promo="", promo_error="", promo_ok="", discount=0, discount_label="Discount",
    subtotal="Subtotal", delivery_label="Delivery", delivery=None, delivery_text="Added at the next step",
    tax=0, tax_label="VAT (20%)", total="Total", total_before="Total before delivery", fine="Prices include VAT.",
    update="Update cart", view="", view_href="/cart", checkout="Checkout",
    action="/cart", remove_action="/cart/remove", promo_action="/cart/promo", shop_href="/shop",
    s_subtotal="Subtotal {total}", s_removed="{name} removed. Subtotal {total}.", s_restored="{name} is back in your cart. Subtotal {total}.",
    s_loading="Loading your cart",
    error="We couldn't update your cart. Your quantities are unchanged.", retry="Try again",
    empty_title="Your cart is empty", empty_link="Continue shopping",
    state="", busy="", removed=[], scroll=False, nojs=False, undo_on=True, delivery_row=True, total_row=True,
    thumbs_on=True, count_on=True, promo_on=True,
)


def esc(s):
    return _h.escape(str(s))


def money(f, minor):
    """An amount in the smallest unit as text, the way Intl.NumberFormat writes it for the same currency and language:
    cart.js formats with Intl, so the server's text and the script's agree."""
    n = abs(int(minor))
    whole, cents = str(n // 100), n % 100
    groups = []
    while len(whole) > 3:
        groups.insert(0, whole[-3:])
        whole = whole[:-3]
    groups.insert(0, whole)
    return (f["neg"] if minor < 0 else f["pre"]) + f["group"].join(groups) + f["dec"] + ("0" if cents < 10 else "") + str(cents) + f["post"]


def plain(minor):
    """An amount for a data attribute: 48.00"""
    return str(minor // 100) + "." + ("0" if minor % 100 < 10 else "") + str(minor % 100)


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


def render(look, m, uid="cart"):
    """HTML for one look in one state. m is BASE updated with the content, the Delivery choice, the state and the
    parts. uid starts every id the markup has (the title, the summary form, the promo field and its message, the
    error text, each limit message): two carts on a page need two uids."""
    m = {**BASE, **m}
    c = f"cart-{look['id']}"
    f = m["money"]
    state = m["state"] or ""
    name = lambda k, it: esc(str(m[k]).replace("{name}", str(it["name"])))
    counted = [it for it in m["items"] if not it.get("out") and it["sku"] not in m["removed"]]
    subtotal = sum(it["price"] * it["qty"] for it in counted)
    n = sum(it["qty"] for it in counted)
    discount = (subtotal * m["discount"] + 50) // 100 if m["discount"] else 0
    tax = ((subtotal - discount) * m["tax"] + 50) // 100 if m["tax"] else 0
    total = subtotal - discount + tax + (m["delivery"] or 0)
    attrs = [f'class="{c}{" " + c + "--scroll" if m["scroll"] else ""}"']
    if m.get("lang"):
        attrs.append(f'lang="{m["lang"]}"')
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    if not m["nojs"]:
        attrs.append('data-ug="cart"')
    attrs.append(f'data-currency="{esc(m["currency"])}"')
    if state in ("empty", "loading"):
        attrs.append(f'data-state="{state}"')
    attrs.append(f'aria-labelledby="{uid}-title"')
    out = [f'<section {" ".join(attrs)}>']
    out.append(f'  <div class="{c}__head">')
    out.append(f'    <h3 class="{c}__title" id="{uid}-title">{esc(m["title"])}</h3>')
    if m["count_on"] and state not in ("empty", "loading"):
        form, said = plural(n, m.get("lang")), ""
        for k, v in m["count"]:
            if k == form or k == "other":
                said = v
                if k == form:
                    break
        forms = "".join(f' data-{k}="{esc(v)}"' for k, v in m["count"])
        out.append(f'    <p class="{c}__count"{forms}>{esc(said.replace("{n}", str(n)))}</p>')
    out.append("  </div>")
    out.append(f'  <div class="{c}__fail"{"" if state == "error" else " hidden"}>{icon("alert", c + "__warn")}<p class="{c}__error" id="{uid}-error">{esc(m["error"])}</p>'
               f'<button class="{c}__button {c}__retry" type="button" aria-describedby="{uid}-error">{esc(m["retry"])}</button></div>')
    if state == "loading":
        out.append(f'  <ul class="{c}__lines" aria-busy="true">')
        thumb = f'<span class="{c}__thumb"></span>' if m["thumbs_on"] else ""
        for _ in range(2):
            out.append(f'    <li class="{c}__line" aria-hidden="true">{thumb}<span class="{c}__info"><span class="{c}__bone"></span><span class="{c}__bone {c}__bone--short"></span></span>'
                       f'<span class="{c}__total"><span class="{c}__bone {c}__bone--sum"></span></span></li>')
        out.append("  </ul>")
    elif state != "empty":
        out.append(f'  <ul class="{c}__lines" data-gone="{esc(m["gone"])}" data-undo="{esc(m["undo"])}" data-undo-name="{esc(m["undo_name"])}">')
        for it in m["items"]:
            sku, qty, top = it["sku"], it["qty"], it.get("max")
            gone, sold = sku in m["removed"], bool(it.get("out"))
            la = [f'class="{c}__line{" " + c + "__line--out" if sold else ""}"', f'data-price="{plain(it["price"])}"']
            if m["busy"] == sku:
                la += ['data-state="updating"', 'aria-busy="true"']
            if gone:
                la.append("hidden")
            out.append(f'    <li {" ".join(la)}>')
            if m["thumbs_on"]:
                out.append(f'      <span class="{c}__thumb" aria-hidden="true">{icon(it.get("icon") or "box", "", 20)}</span>')
            out.append(f'      <div class="{c}__info">')
            out.append(f'        <p class="{c}__name">{esc(it["name"])}</p>')
            if it.get("variant"):
                out.append(f'        <p class="{c}__variant">{esc(it["variant"])}</p>')
            if it.get("code"):
                out.append(f'        <p class="{c}__sku">{esc(it["code"])}</p>')
            if sold:
                out.append(f'        <p class="{c}__stock">{icon("off", c + "__flag", 14)}{esc(m["stock"])}</p>')
            out.append("      </div>")
            out.append(f'      <p class="{c}__unit"><span class="{c}__price">{money(f, it["price"])}</span> <span class="{c}__each">{esc(m["each"])}</span></p>')
            if not sold:
                hint = f"{uid}-{sku}-hint"
                desc = f' aria-describedby="{hint}"' if top else ""
                out.append(f'      <div class="{c}__qty">')
                out.append(f'        <button class="{c}__step" type="button" data-step="-1" aria-label="{name("dec", it)}"{" disabled" if qty <= 1 else ""} hidden>{icon("minus", "", 16)}</button>')
                out.append(f'        <label class="{c}__field"><span class="{c}__sr">{name("qty_label", it)}</span><input class="{c}__input" type="number" name="qty[{esc(sku)}]" form="{uid}-form" '
                           f'min="1"{f" max=\"{top}\"" if top else ""} value="{qty}" inputmode="numeric"{desc}{" disabled" if gone else ""}></label>')
                out.append(f'        <button class="{c}__step" type="button" data-step="1" aria-label="{name("inc", it)}"{desc}{" disabled" if top and qty >= top else ""} hidden>{icon("plus", "", 16)}</button>')
                out.append("      </div>")
                out.append(f'      <p class="{c}__total"><span class="{c}__sr">{esc(m["line_total"])} </span><span class="{c}__sum">{money(f, it["price"] * qty)}</span></p>')
            out.append(f'      <form class="{c}__drop" action="{esc(m["remove_action"])}" method="post"><button class="{c}__remove" type="submit" name="remove" value="{esc(sku)}" aria-label="{name("remove_name", it)}">'
                       f'{icon("x", c + "__x", 16)}<span class="{c}__rm">{esc(m["remove"])}</span></button></form>')
            if top and not sold:
                out.append(f'      <p class="{c}__hint" id="{hint}"{"" if qty >= top else " hidden"}>{esc(str(m["limit"]).replace("{max}", str(top)))}</p>')
            out.append("    </li>")
            if gone and m["undo_on"]:
                out.append(f'    <li class="{c}__undo"><p class="{c}__gone">{name("gone", it)}</p><button class="{c}__button {c}__restore" type="button" aria-label="{name("undo_name", it)}">{esc(m["undo"])}</button>'
                           f'<input type="hidden" form="{uid}-form" name="remove" value="{esc(sku)}"></li>')
        out.append("  </ul>")
    if state not in ("empty", "loading"):
        out.append(f'  <div class="{c}__side">')
        if m["promo_on"]:
            msg = m["promo_error"] or m["promo_ok"]
            out.append(f'    <details class="{c}__promo"{" open" if m["promo"] or msg else ""}>')
            out.append(f'      <summary class="{c}__toggle">{esc(m["promo_toggle"])}{icon("chev", c + "__chev", 16)}</summary>')
            out.append(f'      <form class="{c}__entry" action="{esc(m["promo_action"])}" method="post">')
            out.append(f'        <label class="{c}__sr" for="{uid}-promo">{esc(m["promo_label"])}</label>')
            out.append(f'        <input class="{c}__code" id="{uid}-promo" type="text" name="code" autocomplete="off" autocapitalize="characters" spellcheck="false"'
                       f'{f" value=\"{esc(m["promo"])}\"" if m["promo"] else ""}{" aria-invalid=\"true\"" if m["promo_error"] else ""} aria-describedby="{uid}-promo-msg">')
            out.append(f'        <button class="{c}__button {c}__apply" type="submit">{esc(m["apply"])}</button>')
            out.append(f'        <p class="{c}__msg" id="{uid}-promo-msg" data-empty="{esc(m["promo_empty"])}"{"" if msg else " hidden"}>{esc(msg)}</p>')
            out.append("      </form>")
            out.append("    </details>")
        out.append(f'    <form class="{c}__summary" id="{uid}-form" action="{esc(m["action"])}" method="post">')
        out.append(f'      <dl class="{c}__sums">')

        def row(term, part, value, extra="", last=False):
            return (f'        <div class="{c}__row{" " + c + "__row--total" if last else ""}"><dt class="{c}__term">{term}</dt>'
                    f'<dd class="{c}__amount {c}__{part}"{extra}>{value}</dd></div>')
        out.append(row(esc(m["subtotal"]), "subtotal", money(f, subtotal)))
        if m["discount"]:
            tag = f' <span class="{c}__tag">{esc(m["promo"])}</span>' if m["promo"] else ""
            out.append(row(esc(m["discount_label"]) + tag, "discount", money(f, -discount), f' data-percent="{m["discount"]}"'))
        if m["delivery_row"]:
            if m["delivery"]:
                out.append(row(esc(m["delivery_label"]), "delivery", money(f, m["delivery"]), f' data-amount="{plain(m["delivery"])}"'))
            else:
                out.append(row(esc(m["delivery_label"]), "delivery", esc(m["delivery_text"])))
        if m["tax"]:
            out.append(row(esc(m["tax_label"]), "tax", money(f, tax), f' data-percent="{m["tax"]}"'))
        if m["total_row"]:
            out.append(row(esc(m["total"] if m["delivery"] else m["total_before"]), "grand", money(f, total), "", True))
        out.append("      </dl>")
        if m["fine"]:
            out.append(f'      <p class="{c}__fine">{esc(m["fine"])}</p>')
        out.append(f'      <div class="{c}__acts">')
        out.append(f'        <button class="{c}__button {c}__update" type="submit">{esc(m["update"])}</button>')
        if m["view"]:
            out.append(f'        <a class="{c}__button {c}__view" href="{esc(m["view_href"])}">{esc(m["view"])}</a>')
        out.append(f'        <button class="{c}__checkout" type="submit" name="checkout" value="1">{esc(m["checkout"])}</button>')
        out.append("      </div>")
        out.append("    </form>")
        out.append("  </div>")
    out.append(f'  <div class="{c}__empty"{"" if state == "empty" else " hidden"}><p class="{c}__none">{esc(m["empty_title"])}</p>'
               f'<a class="{c}__button {c}__browse" href="{esc(m["shop_href"])}">{esc(m["empty_link"])}</a></div>')
    out.append(f'  <p class="{c}__status" role="status" data-subtotal="{esc(m["s_subtotal"])}" data-removed="{esc(m["s_removed"])}" data-restored="{esc(m["s_restored"])}">'
               f'{esc(m["s_loading"]) if state == "loading" else ""}</p>')
    out.append("</section>")
    return "\n".join(out)


def named(html):
    """The cart is a region named by its title and says its currency; every line has a name; every quantity is a
    number input with min="1" inside a label that names the product; every button has a name or text; the promo
    field has a label and its message; and there is one status line."""
    if not _re.search(r'<section [^>]*data-currency="[A-Z]{3}"[^>]*aria-labelledby="[^"]+"', html):
        return False
    if not _re.search(r'__title" id="[^"]+">[^<\s]', html):
        return False
    if html.count("data-price=") != len(_re.findall(r'__name">[^<\s]', html)):
        return False
    numbers = _re.findall(r'<input\b[^>]*type="number"[^>]*>', html)
    if any(' min="1"' not in x or " name=" not in x or " form=" not in x for x in numbers):
        return False
    if len(numbers) != len(_re.findall(r'<label class="[^"]*__field"><span class="[^"]*__sr">[^<\s][^<]*</span><input\b[^>]*type="number"', html)):
        return False
    for b in _re.findall(r"<button\b[^>]*>.*?</button>", html, flags=_re.S):
        if not _re.search(r'aria-label="[^"]*[^"\s][^"]*"', b) and not _re.sub(r"<[^>]+>", "", b).strip():
            return False
    for code in _re.findall(r'<input\b[^>]*type="text"[^>]*>', html):
        cid = _re.search(r'\sid="([^"]+)"', code)
        if not cid or f'for="{cid.group(1)}"' not in html or "aria-describedby=" not in code:
            return False
    return html.count('role="status"') == 1


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = ("[hidden]", '[data-state="updating"]', '[data-state="empty"]', 'aria-invalid="true"', "__line--out", "__undo", "__promo[open]", "tabular-nums", "text-align: end",
                "container-type", ":hover", ":active", ":disabled", "focus-visible", "pointer: coarse", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="updating", name="Updating", m=dict(busy="lamp", items=[dict(LAMP, qty=2), BOOK])),
    dict(id="removed", name="Removed", m=dict(removed=["notebook"])),
    dict(id="empty", name="Empty", m=dict(state="empty")),
    dict(id="error", name="Error", m=dict(state="error")),
    dict(id="loading", name="Loading", m=dict(state="loading")),
]
PARITY_STATES = ("default", "removed", "empty", "error")
# Hover and Focus are drawn on one control: the first line's plus button
FORCE_FIRST = ("__step", "__step", '[data-step="1"]:not([data-force] li + li *)')

CONTENT = [
    dict(id="long", name="Long text", m=dict(
        title="Your cart for collection from the Harbour Street shop",
        items=[dict(LAMP, name="Adjustable desk lamp with a weighted base, a dimmer and a replaceable warm-white bulb", variant="Matte black powder coat · Warm white, 2700 K · UK plug"),
               dict(BOOK, name="Linen-bound notebook with 192 dotted pages and a lay-flat binding", variant="A5 · Dotted · Oat")],
        delivery_text="Worked out at the next step, once you choose collection or delivery")),
    dict(id="translated", name="Translated (German)", m=dict(
        lang="de", title="Warenkorb", count=[["one", "{n} Artikel"], ["other", "{n} Artikel"]],
        currency="EUR", money=dict(pre="", neg="-", post="\u00a0€", group=".", dec=","),
        items=[dict(LAMP, name="Schreibtischlampe", variant="Mattschwarz · Warmweiß", price=5400), dict(BOOK, name="Leinen-Notizbuch", variant="A5 · Punktraster", price=1600)],
        each="pro Stück", qty_label="Menge: {name}", dec="Menge von {name} verringern", inc="Menge von {name} erhöhen",
        remove="Entfernen", remove_name="{name} entfernen", line_total="Summe:",
        limit="Höchstens {max} pro Bestellung.", stock="Nicht vorrätig. Wird nicht mitberechnet.",
        gone="{name} entfernt", undo="Rückgängig", undo_name="Entfernen von {name} rückgängig machen",
        promo_toggle="Gutscheincode hinzufügen", promo_label="Gutscheincode", apply="Einlösen", promo_empty="Geben Sie zuerst einen Code ein.",
        discount_label="Rabatt", subtotal="Zwischensumme", delivery_label="Versand", delivery_text="Wird im nächsten Schritt berechnet",
        tax_label="MwSt. (19 %)", total="Gesamtsumme", total_before="Summe ohne Versand", fine="Alle Preise inkl. MwSt.",
        update="Warenkorb aktualisieren", checkout="Zur Kasse",
        s_subtotal="Zwischensumme {total}", s_removed="{name} entfernt. Zwischensumme {total}.", s_restored="{name} ist wieder im Warenkorb. Zwischensumme {total}.",
        s_loading="Warenkorb wird geladen",
        error="Der Warenkorb konnte nicht aktualisiert werden. Ihre Mengen sind unverändert.", retry="Erneut versuchen",
        empty_title="Ihr Warenkorb ist leer", empty_link="Weiter einkaufen")),
    dict(id="rtl", name="Right to left (Arabic)", m=dict(
        lang="ar", dir="rtl", title="سلة التسوق",
        count=[["zero", "لا توجد منتجات"], ["one", "منتج واحد"], ["two", "منتجان"], ["few", "{n} منتجات"], ["many", "{n} منتجًا"], ["other", "{n} منتج"]],
        currency="AED", money=dict(pre="\u200f", neg="\u200f\u200e-", post="\u00a0د.إ.\u200f", group=",", dec="."),
        items=[dict(LAMP, name="مصباح مكتب", variant="أسود مطفي · ضوء دافئ", price=18000), dict(BOOK, name="دفتر كتّان", variant="A5 · منقّط", price=5500)],
        each="للقطعة", qty_label="كمية {name}", dec="إنقاص كمية {name}", inc="زيادة كمية {name}",
        remove="إزالة", remove_name="إزالة {name}", line_total="الإجمالي:",
        limit="الحد الأقصى {max} لكل طلب.", stock="غير متوفر حاليًا. لا يُحتسب في الإجمالي.",
        gone="تمت إزالة {name}", undo="تراجع", undo_name="تراجع عن إزالة {name}",
        promo_toggle="إضافة رمز ترويجي", promo_label="الرمز الترويجي", apply="تطبيق", promo_empty="أدخل الرمز أولًا.",
        discount_label="الخصم", subtotal="المجموع الفرعي", delivery_label="التوصيل", delivery_text="يُضاف في الخطوة التالية",
        tax_label="ضريبة القيمة المضافة (5%)", total="الإجمالي", total_before="الإجمالي قبل التوصيل", fine="الأسعار تشمل ضريبة القيمة المضافة.",
        update="تحديث السلة", checkout="إتمام الشراء",
        s_subtotal="المجموع الفرعي {total}", s_removed="تمت إزالة {name}. المجموع الفرعي {total}.", s_restored="عاد {name} إلى سلتك. المجموع الفرعي {total}.",
        s_loading="جارٍ تحميل سلتك",
        error="تعذّر تحديث سلتك. لم تتغير الكميات.", retry="إعادة المحاولة",
        empty_title="سلتك فارغة", empty_link="متابعة التسوق")),
]

CONTROLS = [
    dict(id="delivery", name="Delivery", default="later", options=[
        dict(id="later", name="Added at the next step", m={}),
        dict(id="known", name="Known (£4.50)", m=dict(delivery=450))]),
]

PARTS = [
    dict(id="thumbs", name="Product pictures", on=True, m=dict(thumbs_on=True), off=dict(thumbs_on=False)),
    dict(id="count", name="Item count", on=True, m=dict(count_on=True), off=dict(count_on=False)),
    dict(id="promo", name="Promo code", on=True, m=dict(promo_on=True), off=dict(promo_on=False)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Lines and summary", "what is in the cart and what it costs")
WIDTH_LABEL = "Container width"
AT_LIMIT = dict(items=[dict(LAMP, qty=5, max=5), BOOK])
ANATOMY_DEMO = AT_LIMIT   # the first line at its limit, so the limit message is on screen with every other part
ANATOMY_BOX = "__line"
ANATOMY_SIDES = {"__title": "left", "__count": "right", "__thumb": "left", "__info": "top", "__unit": "right", "__qty": "left", "__total": "right",
                 "__remove": "right", "__hint": "right", "__promo": "left", "__sums": "left", "__checkout": "left"}
ANATOMY_PICK = {"__thumb": 0, "__info": 0, "__unit": 0, "__qty": 0, "__total": 0, "__remove": 0}   # the first line's parts, not both lines'
JS = dict(file="cart.js", parts=["*"], required=True,
          note="Without the script this is already a working form: type a quantity and press Update cart. The minus and plus buttons, live totals, Undo and the spoken subtotal need",
          facts="shows the minus and plus buttons and hides Update cart, keeps line totals, the subtotal and the total right in the cart's currency, says the new subtotal once per change, and turns Remove into a line that can be undone")


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the Delivery choice, then state, then the parts switched on.
    The page's render-cart.js composes the same way; tools/check.py compares the two."""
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
    """What render-cart.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
_DE, _AR = CONTENT[1]["m"], CONTENT[2]["m"]
BAD_CODE = dict(promo="SPRNG10", promo_error="That code isn't recognised. Check it and try again.")
EDGES = [
    dict(id="quantity", title="A real number field", why="A quantity drawn from two buttons and a span can't be typed into, and changing 1 to 24 takes twenty-three presses.",
         rule="The quantity is a native <input type=\"number\" min=\"1\"> with a hidden label that names the product, between a minus and a plus button that are each named too (“Decrease quantity of Desk lamp”). Type a number, use the arrow keys or press the buttons; at 1 the minus button is off, because Remove is the way to take a line out.",
         ms=[{}]),
    dict(id="remove-undo", title="Remove can be undone", why="Remove sits next to the quantity and is easy to hit by mistake, and finding the product again can take minutes.",
         rule="Remove takes the line out and leaves an Undo row in its place, with focus on Undo. Undo puts the line back as it was, quantity included, and returns focus to its Remove button. The row stays until the page is left, so nothing is deleted without a way back.",
         ms=[dict(removed=["notebook"])]),
    dict(id="announce-total", title="The new subtotal, said once", why="When a quantity changes, the figures that follow change somewhere else on the page, and a screen reader user hears nothing.",
         rule="One role=\"status\" line says the result after each change, once, when the typing or pressing stops: “Subtotal £90.00”, “Linen notebook removed. Subtotal £48.00.” The sentences are in the markup (data-subtotal, data-removed, data-restored), so they are yours to translate.",
         ms=[{}]),
    dict(id="money-format", title="One money format", why="Totals written by hand in a script drift from the server's: £1240 next to £1,240.00, or a dot where the language uses a comma.",
         rule="The server writes every amount, so the page is right before the script runs. cart.js then formats with Intl.NumberFormat in the cart's currency (data-currency) and the page's language, the same way everywhere: grouped thousands, the currency's own decimals. Figures are tabular and aligned to the end, so they line up.",
         ms=[dict(items=[dict(sku="chair", name="Oak desk chair", variant="Natural · Wool seat", price=124900, qty=2, icon="box"), BOOK])]),
    dict(id="out-of-stock", title="Out of stock, said calmly", why="A line that vanishes looks like a bug, and one that stays in the total charges for something that can't be sent.",
         rule="The item stays in the list with one factual line, “Out of stock. Not counted in the total.”, an icon and an outlined picture. It has no quantity and no line total, the subtotal leaves it out, and Remove still works. No countdown, no “only 2 left”.",
         ms=[dict(items=[LAMP, BOOK, dict(MUG, out=True)])]),
    dict(id="max-quantity", title="A limit, with its reason", why="A plus button that silently stops working reads as broken, and a typed 12 that snaps back to 5 without a word is worse.",
         rule="The field carries max. At the limit the plus button is disabled and a message under the line says why (“Limit of 5 per order.”); it is linked to the field and the button with aria-describedby, so it is read with them. If focus was on the button, it moves to the field.",
         ms=[AT_LIMIT]),
    dict(id="long-name", title="Long product names", why="Real names run to a sentence, and a name cut with an ellipsis can't be told from the one next to it.",
         rule="Names and options wrap onto as many lines as they need; nothing is truncated. The line total keeps its place at the end and never wraps, and the stepper keeps its size under the text.",
         ms=[CONTENT[0]["m"]]),
    dict(id="many-items", title="Many lines", why="With ten lines the total and Checkout drop below the screen, and people scroll back and forth to check the figures.",
         rule="In a panel, add the --scroll class: the list scrolls by itself between the title and the summary, which stay in view. The list holds real controls, so the keyboard scrolls it as focus moves. On a full page, leave the class off and let the page scroll.",
         ms=[dict(scroll=True, items=[LAMP, BOOK, MUG, PLANTER, CANDLE, TOTE])]),
    dict(id="promo-code", title="A promo code that keeps what you typed", why="A code field that empties itself on an error makes people type the code again to find the one wrong letter.",
         rule="The field sits behind “Add a promo code” (a native <details>), with its own form and Apply button. An error is words under the field, linked with aria-describedby and marked with aria-invalid, and the code stays as typed. Applied, the code shows beside a Discount row.",
         ms=[BAD_CODE, dict(promo="SPRING10", promo_ok="SPRING10 applied: 10% off.", discount=10)]),
    dict(id="honest-total", title="A total that hides nothing", why="A “Total” that leaves out delivery or tax is the first figure people remember and the reason they abandon the next step.",
         rule="Every cost is a row. What isn't known yet is said in words in the amount's place (“Added at the next step”) and the last row is then named “Total before delivery”. Once delivery is known it is a figure and the row is named “Total”. Nothing is pre-added to the cart.",
         ms=[{}, dict(delivery=450)]),
    dict(id="no-script", title="Without the script", why="If the script is blocked or fails, plus and minus buttons that do nothing leave people with a cart they can't change.",
         rule="The markup alone works: number fields, an Update cart button, Remove and Checkout all post to your server. The minus and plus buttons ship with the hidden attribute. Enter in a quantity presses Update cart, never Remove or Apply, because each of those has its own form.",
         ms=[dict(nojs=True)]),
    dict(id="touch-size", title="Touch targets", why="Minus, the number and plus sit side by side; at 24px each a thumb hits the wrong one.",
         rule="The stepper's buttons and field, Remove and every other control are at least 36px tall, and 44px tall where the pointer is coarse; the step buttons are 44px wide there too. Checkout is 44px in every case.",
         ms=[{}]),
    dict(id="translation", title="30% longer when translated", why="German labels run long, the currency moves behind the figure, and a script that writes English into the page breaks the translation.",
         rule="Buttons grow with their text and wrap to a new row when they must. Every word the script uses comes from the markup, and amounts follow the page's language: 54,00 € in German. The item count takes its plural form from data-one, data-other and the other forms a language needs.",
         ms=[_DE]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the picture moves to the right and amounts to the left; anything placed with left and right ends up on the wrong side.",
         rule="The layout uses logical properties throughout: the picture sits at the start, totals align to the end, and the stepper keeps minus before plus in reading order. Amounts come from Intl in the page's language.",
         ms=[_AR]),
    dict(id="narrow", title="Narrow columns", why="A picture, a name, a stepper, a total and Remove don't fit across a 240px panel.",
         rule="Each line is already three short rows: name and total, unit price, then stepper and Remove. Names wrap, and the summary's amounts drop under their labels when they must. Nothing scrolls sideways.",
         ms=[dict(width="narrow")]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove fills, so a filled Checkout, a tinted picture and a red error border all lose their shape.",
         rule="Checkout and the step buttons get ButtonText borders, pictures and the error panel CanvasText ones, and focus rings use Highlight. A disabled plus button turns GrayText. An invalid code gets a thicker border, and its message is words in every case.",
         ms=[dict(BAD_CODE, items=[dict(LAMP, qty=5, max=5), dict(MUG, out=True)])]),
]

SPEC = dict(
    use=["Things someone is about to buy or order, where they still need to change quantities or take lines out.",
         "A side panel or popover that shows the cart without leaving the page, and a full cart page before checkout."],
    avoid=[("An order that has already been placed", "an invoice or an order summary: read-only lines, no steppers"),
           ("Choosing between plans", "pricing cards or a comparison table"),
           ("One product's quantity on its own page", "a number input next to Add to cart"),
           ("Rows of data to edit in bulk", "a table with inline editing")],
    anatomy=[("Title", "__title", "Required", "Names the region, so a screen reader can jump to the cart."),
             ("Item count", "__count", "Optional", "The number of items, with its plural forms in data-one and data-other."),
             ("Product picture", "__thumb", "Optional", "Decorative and hidden from screen readers: the name beside it says what it is."),
             ("Name and option", "__info", "Required", "The product and the option chosen. An out-of-stock line says so here."),
             ("Unit price", "__unit", "Required", "The price of one, so the line total can be checked."),
             ("Quantity", "__qty", "Required", "A native number input between a minus and a plus button, each named with the product."),
             ("Line total", "__total", "Required", "Unit price times quantity, in tabular figures at the end edge."),
             ("Remove", "__remove", "Required", "The only button of its own form; with cart.js it leaves an Undo row."),
             ("Limit message", "__hint", "Optional", "Why the plus button is off, linked to the field and the button."),
             ("Promo code", "__promo", "Optional", "A <details> holding a labelled field, Apply and a linked message."),
             ("Summary", "__sums", "Required", "A description list: subtotal, discount, delivery, total. What is not known yet is said in words."),
             ("Checkout", "__checkout", "Required", "A submit button of the summary form, so the quantities on screen go with it.")],
    keys=[("Tab / Shift+Tab", "Moves through each line's minus button, quantity, plus button and Remove, then the promo code, then Checkout."),
          ("↑ ↓", "In a quantity: one more or one less, within the limits."),
          ("Enter", "In a quantity: updates the cart. On Remove: takes the line out and moves focus to Undo. In the promo field: applies the code."),
          ("Enter or Space", "Presses the focused button: minus, plus, Remove, Undo, Apply, Try again, Checkout. On “Add a promo code” it opens and closes the field.")],
    sr=[("The cart", "“Your cart, region.” The count follows: “3 items”."),
        ("A quantity", "“Quantity of Desk lamp, stepper, 1.” At the limit it adds “Limit of 5 per order.”"),
        ("The buttons", "“Decrease quantity of Desk lamp, button.” “Remove Desk lamp, button.”"),
        ("After a change", "Politely, once: “Subtotal £90.00”."),
        ("After Remove", "“Linen notebook removed. Subtotal £48.00.” Focus is on “Undo removing Linen notebook, button”."),
        ("A code that fails", "“Promo code, invalid data, edit text, SPRNG10. That code isn't recognised. Check it and try again.”"),
        ("An out-of-stock line", "“Stoneware mug. Sand · 350 ml. Out of stock. Not counted in the total.”")],
    responsive=[("Width", "Each look has its own width, from 340 to 560px, and never exceeds its container."),
                ("Narrow", "A line is three short rows, so it fits 240px. The Ledger look turns each line into one row from 480px."),
                ("Long lists", "With --scroll the list scrolls between the title and the summary; without it the page scrolls."),
                ("Touch", "Controls are 36px tall, 44px where the pointer is coarse; step buttons are 44px wide there."),
                ("Zoom 200%", "Names wrap, amounts stay whole, and summary rows stack label over amount."),
                ("High contrast", "System colours for borders and focus; every state is also a word or a shape.")],
    dos=[(dict(delivery_row=False, total_before="Total"), "Don't call a figure the total while delivery is still to come.",
          {}, "Do say what is left to add, in words, where its amount will be."),
         (dict(removed=["notebook"], undo_on=False), "Don't delete a line the moment Remove is pressed.",
          dict(removed=["notebook"]), "Do leave an Undo row in its place."),
         (dict(items=[dict(LAMP, variant="Only 2 left. 14 people have this in their cart"), BOOK]), "Don't add scarcity or pressure lines to hurry people.",
          {}, "Do keep each line to facts: the option chosen and its price.")],
)
