"""Billing: see the plan, change it, find an invoice, fix a card, cancel and come back."""
import re

from .kit import btn, dialog, drawer, empty, facts, grid, note, part, toasts

PEOPLE = 8


def plans(look, style, current):
    M = look.model("pricing")
    feats = {"free": ("Starter", "For trying it out.", ["Up to 3 people", "50 visits a month"]), "team": ("Team", "For crews that work every day.", ["Unlimited people", "Unlimited visits", "Calendar and approvals"]),
             "business": ("Business", "For several sites.", ["Everything in Team", "Single sign-on", "Audit log", "Phone support"])}
    data = [dict(p, name=feats[p["id"]][0], who=feats[p["id"]][1], feats=feats[p["id"]][2], miss=[], cta="Choose " + feats[p["id"]][0], bill_m="Billed monthly" if p["id"] != "free" else "No card needed") for p in M.BASE["plans"] if p["id"] in feats]
    html = look("pricing", style, ("billing",), uid=f"plan-{current}", plans=data, current=current, said_month="", said_year="")
    html = re.sub(r'<p class="[\w-]*__said".*?</p>', "", html, flags=re.S)
    return re.sub(r'<a (class="[\w-]*__cta") href="#(\w+)">(.*?)</a>', r'<button \1 type="button" data-plan="\2">\3</button>', html)


def paper(look, status):
    M = look.model("invoice")
    html = look("invoice", "paper", ("mark", "parties", "facts"), uid=f"bill-{status}", mark="FO", status=status, number="{{id}}", seller=dict(label="From", name="Field Operations", lines=["2 Quay Street", "Port Linden"]),
                buyer=dict(label="Billed to", name="Harbour Crew", lines=["Priya Nair", "14 Dock Road", "Port Linden"]), lines=[dict(name="{{what}}", desc="", qty=97, unit=1301)])
    issued, due, paid = (t["text"] for t in (M.BASE["issued"], M.BASE["due"], M.BASE["paid_on"] if "paid_on" in M.BASE else dict(text="9 Jun 2026")))
    for a, b in ((issued, "{{date}}"), (due, "{{date}}"), (paid, "{{date}}"), ("Bank transfer", "{{card}}"), ("$1,261.97", "{{amount}}"), ("$13.01", "{{unit}}"), (">97<", ">{{qty}}<"), ("Qty 97", "{{qty}} people"), ("Description", "Plan"), (">Qty<", ">People<")):
        html = html.replace(a, b)
    return re.sub(r' datetime="[^"]*"', "", html)


def body(look, layout, app):
    side = layout == "side"
    table, row = grid(look, "Invoices", ["Invoice", "Date", "Status", "Amount"], ['<a class="tpl-rowlink" href="#inv/{{id}}">{{id}}</a>', "{{date}}", "<span data-status></span>", '<span class="tpl-num">{{amount}}</span>'])
    tags = [part(f"tag-{k}", look("badge", "soft", (), tone=t, labels={t: w})) for k, t, w in (("paid", "success", "Paid"), ("failed", "danger", "Not paid"))]
    style = "rows" if side else "classic"
    chooser = "".join(f'<div data-when="{p}">{plans(look, style, p)}</div>' for p in ("free", "team", "business"))
    summary = f"""<section class="tpl-panel" aria-labelledby="h-plan"><div class="tpl-panel__top"><div><h2 id="h-plan" data-plan-name></h2><p class="tpl-price"><strong data-price></strong> <span data-per></span></p></div>
        <div class="tpl-actions">{btn(look, "Change plan", "plans", "solid", tone="accent")}</div></div>
      <p class="tpl-sub" data-next></p>
      <div class="tpl-actions tpl-quiet" data-paid>{btn(look, "Pay yearly, save $384", "yearly", size="s")}{btn(look, "Cancel plan", "cancel", "ghost", size="s")}</div></section>"""
    card = f"""<section class="tpl-panel tpl-panel--row" data-paid aria-labelledby="h-card"><div><h2 id="h-card">Card</h2><p class="tpl-sub"><span data-card></span></p></div>{btn(look, "Change card", "card", size="s")}</section>"""
    bills = f"""<section class="tpl-bills" aria-labelledby="h-bills"><h2 id="h-bills">Invoices</h2><div data-states="bills"><div data-when="some">{table}</div>
      <div data-when="none" class="tpl-empty tpl-empty--short">{empty(look, "first", "No invoices yet", "Your first one comes with a paid plan.")}</div></div></section>"""
    pay = drawer(look, "card", "Change card", [("name", "Name on card", "text", 'autocomplete="cc-name"'), ("number", "Card number", "text", 'inputmode="numeric" autocomplete="cc-number" maxlength="23" placeholder="1234 1234 1234 1234"'),
                                              ("exp", "Expires", "text", 'inputmode="numeric" autocomplete="cc-exp" maxlength="5" placeholder="MM/YY"'), ("cvc", "Security code", "text", 'inputmode="numeric" autocomplete="cc-csc" maxlength="4" placeholder="3 digits"')], "Save card")
    stop = dialog("stop", look("modal", "classic", (), tone="danger", uid="stop", d_title="Cancel your plan?", d_text="…", d_primary="Cancel plan", cancel="Keep it"))
    small = dialog("small", look("modal", "classic", (), uid="small", title="Starter is for up to 3 people", text=f"You have {PEOPLE}. Remove {PEOPLE - 3} people first, then come back here.", primary="See your team", cancel="Close"))
    crumb = lambda label, to: f'<a class="tpl-crumb" href="#{to}"><span aria-hidden="true">←</span> {label}</a>'
    page = f"""<main class="tpl-main" id="main" tabindex="-1" data-layout="{layout}"><div class="tpl-wrap tpl-billing">
  <section data-view="home"><header class="tpl-head"><h1 class="tpl-title">Billing</h1></header>
    {note(look, "due", "danger", "The payment on 1 March didn’t go through. Pay by 24 March to keep your plan.", "Pay $192.00", "paynow")}{note(look, "ends", "info", "…", "Keep my plan", "resume")}
    <div data-states="home"><div data-when="ready" class="tpl-money"><div class="tpl-money__plan">{summary}{card}</div>{bills}</div>
      <div data-when="loading" class="tpl-wait"><p class="tpl-sr" role="status">Loading billing…</p><span></span><span></span></div></div></section>
  <section data-view="plans" hidden>{crumb("Billing", "all")}<header class="tpl-head"><h1 class="tpl-title">Choose a plan</h1></header><div data-states="plans" class="tpl-plans">{chooser}</div></section>
  <section data-view="check" hidden>{crumb("Plans", "pick")}<div class="tpl-check"><header><h1 class="tpl-title" data-check-title></h1></header>
    {note(look, "declined", "danger", "Your bank said no to this card. Nothing was charged and your plan hasn’t changed.", "Use another card", "card")}
    <div class="tpl-sums"><dl data-sums></dl></div><div class="tpl-paywith"><span data-card></span>{btn(look, "Change card", "card", "ghost", size="s")}</div>
    <div class="tpl-actions">{btn(look, "Pay", "confirm", "solid", tone="accent", size="l")}</div></div></section>
  <section data-view="inv" hidden><div class="tpl-billtop">{crumb("Billing", "all")}<div class="tpl-actions">{btn(look, "Download PDF", "pdf", size="s")}</div></div><h1 class="tpl-sr" data-inv-title></h1><div data-paper></div></section>
</div></main>"""
    return "\n".join([app(look, "billing.html", page), pay, stop, small, toasts(look), part("row", row), part("sum", '<div><dt>{{name}}<small>{{why}}</small></dt><dd>{{amount}}</dd></div>'), *tags, part("paper-paid", paper(look, "paid")), part("paper-failed", paper(look, "overdue"))])


MODULE = dict(
    id="billing", name="Billing", group="Account", blurb="Choose a plan, change it, find an invoice, fix a card.",
    layouts=[("page", "One column"), ("side", "Plan beside invoices")],
    steps=[("free", "On the free plan"), ("choose", "Choose a plan"), ("review", "Check before paying"), ("changed", "Plan changed"), ("invoice", "Open an invoice"), ("newcard", "Change the card")],
    states=[("declined", "Card declined"), ("overdue", "Payment overdue"), ("toosmall", "Can't move down yet"), ("cancel", "Cancel"), ("ending", "Cancelled, still running"), ("loading", "Loading")],
    home="home", body=body)
