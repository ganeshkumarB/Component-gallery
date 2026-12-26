"""Approvals: ask, get told, decide, and say why when the answer is no."""
from .kit import btn, dialog, drawer, empty, events, facts, note, part, split_list, toasts


def body(look, layout, app):
    one = layout == "one"
    new = btn(look, "Ask for approval", "new", "outline" if one else "solid", ("icon",), icon="plus", **({} if one else dict(tone="accent")))
    show = look("segmented", "classic", (), legend="Show", checked="wait", options=[dict(value="wait", label="For you"), dict(value="sent", label="From you"), dict(value="done", label="Decided")])
    ready, row, loading, error = split_list(look, "Requests", time="{{amount}}")
    tag = lambda k, tone, word: part(f"badge-{k}", look("badge", "soft", (), tone=tone, labels={tone: word}))
    feed, parts = events(look, create="{actor} asked for approval", made=dict(type="create"), changed=dict(type="change", field="{{field}}", old="{{old}}", new="{{new}}"), said=dict(type="comment", text="{{text}}"))
    h = "h2" if one else "h1"   # one column: the page already has its title
    det = f"""<article class="tpl-record">
    <a class="tpl-crumb tpl-crumb--phone" href="#all"><span aria-hidden="true">←</span> Requests</a>
    <header class="tpl-head"><div><p class="tpl-kick"><span data-badge></span></p><{h} class="tpl-title">{{{{name}}}}</{h}><p class="tpl-sum">{{{{amount}}}}</p></div></header>
    <div data-notes></div>
    <p class="tpl-why">{{{{why}}}}</p>
    {facts(look, [("From", "{{from}}"), ("Supplier", "{{supplier}}"), ("Budget", "{{budget}}"), ("Needed by", "{{by}}")])}
    <div class="tpl-decide" data-decide>{btn(look, "Approve", "approve", "solid", tone="accent")}{btn(look, "Reject", "reject")}{btn(look, "Decide later", "skip", "ghost") if one else ""}</div>
    <div class="tpl-activity">{feed}</div>
  </article>"""
    form = drawer(look, "ask", "Ask for approval", [("name", "What do you need?", "text", 'maxlength="80"'), ("amount", "Amount in dollars", "text", 'inputmode="decimal" autocomplete="off"'), ("supplier", "Supplier", "text", ""), ("why", "Why now?", "area", 'maxlength="300"')], "Send request")
    no = drawer(look, "no", "Reject this request", [("why", "Tell them why", "area", 'maxlength="300"')], "Reject")
    head = f'<header class="tpl-head"><div><h1 class="tpl-title">Approvals</h1><p class="tpl-sub" data-sum></p></div><div class="tpl-actions">{new}</div></header>'
    clear = f'<div class="tpl-empty">{empty(look, "done", "Nothing is waiting for you", "New requests appear here, and you get an email.")}</div>'
    nothing = f'<div class="tpl-empty">{empty(look, "first", "You haven’t asked for anything", "Ask when a purchase is over your own limit.", "Ask for approval", "new")}</div>'
    states = f"""<div data-states="list" class="tpl-stack"><div class="tpl-find" data-when="ready loading error empty nothing">{show}</div>
      <div data-when="ready">{'<div data-detail></div>' if one else ready}</div><div data-when="loading">{loading}</div><div data-when="error">{error}</div><div data-when="empty">{clear}</div><div data-when="nothing">{nothing}</div></div>"""
    if one:
        main = f'<main class="tpl-main" id="main" tabindex="-1" data-layout="one"><div class="tpl-wrap tpl-one">{head}{states}</div></main>'
    else:
        main = f"""<main class="tpl-main tpl-split" id="main" tabindex="-1" data-layout="split"><section class="tpl-pane" aria-label="Requests">{head}{states}</section>
  <section class="tpl-open" data-detail aria-label="Open request"></section></main>"""
    return "\n".join([app(look, "approvals.html", main), form, no, toasts(look), part("row", row), part("detail", det), parts,
                      tag("wait", "warning", "Waiting for you"), tag("sent", "info", "Waiting for Lena Fischer"), tag("approved", "success", "Approved"), tag("rejected", "danger", "Rejected"),
                      part("why-decided", note(look, "decided", "info", "…").replace(" hidden", "")), part("why-over", note(look, "over", "warning", "…").replace(" hidden", ""))])


MODULE = dict(
    id="approvals", name="Approvals", group="People", blurb="Ask, get told, decide, and say why when it's a no.",
    layouts=[("split", "Split view"), ("one", "One at a time")],
    steps=[("ask", "Ask for approval"), ("sent", "Waiting for an answer"), ("list", "What needs you"), ("approve", "Approve"), ("reject", "Reject with a reason"), ("history", "Decided")],
    states=[("empty", "Nothing waiting"), ("reason", "Reason missing"), ("decided", "Already decided"), ("over", "Over your limit"), ("failed", "Couldn't send"), ("loading", "Loading"), ("error", "Couldn't load")],
    body=body)
