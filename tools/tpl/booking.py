"""Booking: pick seats, check the order, pay, get the ticket, before the time runs out."""
import re

from .kit import btn, dialog, empty, field, note, part, toasts

STEPS = [("seats", "Seats"), ("order", "Your order"), ("ticket", "Ticket")]
ROWS = [("A", "ff_ffff_ff"), ("B", "ff_ffff_ff"), ("C", "ss_ssss_ss"), ("D", "ss_ssss_ss"), ("E", "ss_ssss_ss"), ("F", "ss_ssss_ss")]
SHOW = "Night Tide Orchestra"


def body(look, layout, app):
    side = layout == "side"
    seats = look("seats", "block", ("key", "picked"), uid="seat", title="Choose your seats", front="Stage", rows=[dict(row=r, cells=c) for r, c in ROWS], tiers=[dict(key="f", name="front", label="Front", price=3200), dict(key="s", name="standard", label="Standard", price=1800)],
                 taken=["A3", "A4", "B4", "B5", "D1", "D2", "D7", "E3", "E4", "F8"], access=["C1", "C8"], book="Continue", action="#", error="…", hint="Up to 4 seats.")
    draw = look("countdown", "plain", ("label",), uid="hold", units=look.model("countdown").BASE["units"][2:], show_seconds=True, show_pause=False, label="", show_label=False, name="Time left to pay", verb="Held until", verb_ended="Was held until", date="{{at}}", datetime="{{iso}}",
                milestones=[(60, "1 minute left to pay for your seats")], ended_text="Your seats are no longer held", flag_ending="Almost out of time", ending="1m")
    timer = f'<div class="tpl-hold"><div class="tpl-hold__box">{draw}</div>{btn(look, "I need more time", "extend", "ghost", size="s")}</div>'
    ticket = look("ticket", "side", ("holder", "actions", "zone"), uid="tkt", title=SHOW, datetime="2026-06-13T19:30+01:00", date="Sat 13 June 2026", time="19:30", zone="Doors open at 18:45", place="Harbour Hall, Port Linden", seat="{{seats}}", seat_label="Seats", holder="{{name}}", ref="{{ref}}")
    ticket = re.sub(r"<button ([^>]*>)Add to wallet", r'<button data-act="wallet" \1Add to wallet', ticket); ticket = re.sub(r"<button ([^>]*>)Download", r'<button data-act="download" \1Download', ticket)
    bar = lambda i: look("stepper", "bars" if side else "classic", (), current=i, aria="Booking progress", steps=[dict(id=k, label=n, desc="") for k, n in STEPS])
    bars = "".join(f'<div data-bar="{i}"{"" if i == 1 else " hidden"}>{bar(i)}</div>' for i in (1, 2, 4))
    order = f"""<div class="tpl-order"><h2>{SHOW}</h2><p class="tpl-sub">Sat 13 June, 19:30 · Harbour Hall</p><ul class="tpl-lines" data-lines></ul><p class="tpl-none" data-nolines>No seats yet</p><dl class="tpl-total"><div><dt>Total</dt><dd data-total></dd></div></dl></div>"""
    pay = f"""<form class="tpl-form" data-form method="post" novalidate>{note(look, "declined", "danger", "Your bank said no to this card. Nothing was charged and your seats are still held.")}
      {field(look, "bk-name", "Name", autocomplete="name")}{field(look, "bk-mail", "Email for the ticket", "email", autocomplete="email")}
      {field(look, "bk-card", "Card number", autocomplete="cc-number", placeholder="1234 1234 1234 1234", inputmode="numeric")}<div class="tpl-two">{field(look, "bk-exp", "Expires", autocomplete="cc-exp", placeholder="MM/YY", inputmode="numeric")}{field(look, "bk-cvc", "Security code", autocomplete="cc-csc", placeholder="3 digits", inputmode="numeric")}</div>
      {btn(look, "Pay", "", "solid", tone="accent", size="l").replace('type="button"', 'type="submit"')}</form>"""
    out = dialog("out", look("modal", "classic", (), uid="out", title="Your time ran out", text="The seats went back on sale and nothing was charged. They may still be free.", primary="Choose seats again", cancel="Close"))
    line = '<li data-key="{{id}}"><span>{{seat}}<small>{{tier}}</small></span><span class="tpl-num">{{price}}</span>' + btn(look, "Remove", "drop", "ghost", size="s", attrs='aria-label="Remove {{seat}}"') + "</li>"
    head = lambda title, sub="": f'<header class="tpl-bookhead"><h1 class="tpl-title">{title}</h1>{f"<p class=tpl-sub>{sub}</p>" if sub else ""}</header>'
    aside = lambda inside="": f'<aside class="tpl-cart" aria-label="Your order">{order}{inside}</aside>'
    main = f"""<header class="tpl-top"><div class="tpl-brand"><span class="tpl-mark" aria-hidden="true">HH</span>Harbour Hall</div></header>
<main class="tpl-book" id="main" tabindex="-1" data-layout="{layout}"><div class="tpl-bars">{bars}</div>
  <section data-view="seats">{head(SHOW, "Sat 13 June 2026, 19:30 · Harbour Hall, Port Linden")}
    <div data-states="seats"><div data-when="ready" class="tpl-pickseats"><div class="tpl-map" data-map>{seats}</div>{aside() if side else ""}</div>
      <div data-when="soldout" class="tpl-empty">{empty(look, "first", "Sold out", "Sometimes seats come back. We can tell you if they do.", "Tell me", "waitlist")}</div>
      <div data-when="loading"><p class="tpl-sr" role="status">Loading seats…</p><div class="tpl-wait" aria-hidden="true"></div></div>
      <div data-when="error" class="tpl-empty">{empty(look, "error", "Couldn’t load the seats", "Check your connection and try again.", "Try again", "retry")}</div></div></section>
  <section data-view="order" hidden><a class="tpl-crumb" href="#pick"><span aria-hidden="true">←</span> Change seats</a>{head("Pay for your seats")}{timer}
    <div class="tpl-pay">{pay}{aside()}</div></section>
  <section data-view="ticket" hidden>{head("You’re going", "We sent the ticket to <span data-mail></span>.")}<div class="tpl-ticket" data-ticket></div><div class="tpl-actions tpl-center">{btn(look, "Book more seats", "again", "ghost")}</div></section>
</main>"""
    return "\n".join([main, out, toasts(look), part("line", line), part("ticket", ticket)])


MODULE = dict(
    id="booking", name="Booking", group="Customers", blurb="Pick seats, pay before the time runs out, get the ticket.",
    layouts=[("steps", "One step at a time"), ("side", "Order beside the map")],
    steps=[("look", "See what's free"), ("chosen", "Pick seats"), ("pay", "Check and pay"), ("ticket", "Get the ticket")],
    states=[("gone", "Seat just taken"), ("limit", "Four seats at most"), ("lastminute", "One minute left"), ("timeout", "Time ran out"), ("declined", "Card declined"), ("soldout", "Sold out"), ("loading", "Loading"), ("error", "Couldn't load")],
    home="look", body=body)
