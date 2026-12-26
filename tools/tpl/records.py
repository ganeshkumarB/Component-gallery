"""Records list: from nothing yet to a full list, one record, and back out again."""
import re

from .kit import cut, dialog, drawer, facts, inner, keyed, part, split_head, toasts

STATUS = dict(paid=("Paid", "success"), due=("Due", "warning"), overdue=("Overdue", "danger"))


def body(look, layout, app):
    split = layout == "split"
    can = 'data-can="edit"'
    btn = lambda label, act, kind="outline", parts=(), **m: look("button", kind, parts, label=label, **m).replace("<button ", f'<button data-act="{act}" ', 1)
    new = f'<span {can} data-some>' + btn("New invoice", "new", "solid", ("icon",), tone="accent", icon="plus") + "</span>"
    export = btn("Export", "export")
    search = look("input", "outline", (), label="Search invoices", placeholder="Search by customer or number", hint="", icon="search", type="search")
    show = look("segmented", "classic", (), legend="Show", checked="all", options=[dict(value="all", label="All"), dict(value="due", label="Due"), dict(value="overdue", label="Overdue"), dict(value="paid", label="Paid")])
    empty = lambda kind, **k: look("empty", "plain", ("icon", "action"), kind=kind, kinds={kind: dict(dict(action="", working="", link=""), **k)})
    first = empty("first", title="No invoices yet", help="Invoices you send appear here, with what is due and what is late.", action="New invoice").replace("<button ", f'<button data-act="new" {can} ', 1)
    none = empty("search", title="Nothing matches", help="Check the spelling, or clear the search to see every invoice.", action="Clear search").replace("<button ", '<button data-act="clear" ', 1)
    gone = empty("error", title="This invoice is gone", help="Someone on your team deleted it. The rest of the list is up to date.", action="Back to invoices").replace("<button ", '<button data-act="back" ', 1)

    out = []
    if split:
        rows = lambda **m: look("list", "inset", ("secondary", "meta"), title="Invoices", menu=False, lead="none", loading_text="Loading invoices…", error_title="Couldn't load invoices", error_text="Check your connection and try again.", **m)
        for s, (word, tone) in STATUS.items():
            one = look("list", "inset", ("secondary", "meta"), title="Invoices", menu=False, lead="none", uid="{{id}}", rows=[dict(name="{{customer}}", text="{{id}} · {{dueWords}}", time="{{amount}}", dt="", status="", count="", initials="{{initials}}", icon="file", href="#invoice/{{id}}")])
            out.append(part(f"row-{s}", keyed(cut(one, "<li", "</li>")).replace('<time ', '<span ').replace("</time>", "</span>").replace(' datetime=""', "")))
        whole = look("list", "inset", ("secondary", "meta"), title="Invoices", menu=False, lead="none", rows=[dict(name="x", text="x", time="x", dt="", status="", count="", initials="x", icon="file", href="#x")])
        ready = whole.replace(inner(whole, "ul"), "").replace("<ul ", "<ul data-rows ", 1)
        loading, error = rows(rows=[], loading=True), rows(rows=[], error=True)
    else:
        table = lambda **m: look("table", "hairline", ("select", "sort"), caption="Invoices", caption_on=False, stack=True, **m)
        for s in STATUS:
            one = table(rows=[["{{id}}", "{{customer}}", s, "{{due}}", "{{amount}}"]], select_row="Select {id}")
            row = keyed(inner(one)).replace('">{{id}}</span>', '"><a class="tpl-id" href="#invoice/{{id}}">{{id}}</a></span>')
            out.append(part(f"row-{s}", row))
        whole = table(rows=[["x", "x", "due", "x", "x"]])
        ready = whole.replace(inner(whole), "").replace("<tbody>", "<tbody data-rows>")
        loading, error = table(rows=[["x"] * 5], loading=True), table(rows=[["x", "x", "due", "x", "x"]], error=True)
    error = error.replace('type="button">Try again', 'type="button" data-act="retry">Try again')

    pager = f"""<nav class="tpl-pager" aria-label="Pages"><p data-range></p><span class="tpl-actions">{btn("Previous", "prev")}{btn("Next", "next")}</span></nav>"""
    bulk = "" if split else look("bulk", "dark", ("delete", "clear"), floating=True, actions=[["paid", "Mark as paid"], ["export", "Export"]])
    for word, act in (("Mark as paid", "bulk-paid"), ("Export", "bulk-export"), ("Delete", "bulk-delete")):
        bulk = bulk.replace(f'type="button">{word}', f'type="button" data-act="{act}">{word}')
    bulk = bulk.replace('aria-label="Clear selection"', 'aria-label="Clear selection" data-act="bulk-clear"')

    for s, (word, tone) in STATUS.items():
        out.append(part(f"badge-{s}", look("badge", "soft", (), tone=tone, labels={tone: word})))
    details = facts(look, [("Invoice", "{{id}}"), ("Due", "{{due}}"), ("Contact", "{{contact}}"), ("Purchase order", "{{po}}")])
    M = look.model("timeline")
    ui = dict(M.BASE["ui"], tpl=dict(M.BASE["ui"]["tpl"], create="{actor} created this invoice"))
    ev = lambda **k: dict(dict(id="{{key}}", actor="{{who}}", iso="", time="", rel="{{when}}", exact="{{when}}"), **k)
    feed = look("timeline", "rail", (), filter_ui=False, load=False, ui=ui, uid="a", days=[dict(iso="2026-03", label="March 2026", events=[ev(type="create"), ev(type="change", field="{{field}}", old="{{old}}", new="{{new}}"), ev(type="comment", text="{{text}}")])])
    entries = [e + "</li>" for e in inner(cut(feed, '<ol class="tl-rail__list">', "</ol>"), "ol").split("</li>")[:3]]
    for name, e in zip(("made", "changed", "said"), entries):
        out.append(part(f"event-{name}", keyed(e, "{{key}}")))
    feed = feed.replace(inner(cut(feed, '<ol class="tl-rail__list">', "</ol>"), "ol"), "").replace('<ol class="tl-rail__list">', '<ol class="tl-rail__list" data-events>')
    write = look("composer", "bar", (), label="Add a note", placeholder="Add a note…", uid="note")
    back = "" if split else '<a class="tpl-crumb" href="#all"><span aria-hidden="true">←</span> Invoices</a>'
    if split:
        back = '<a class="tpl-crumb tpl-crumb--phone" href="#all"><span aria-hidden="true">←</span> Invoices</a>'
    h = "h2" if split else "h1"
    out.append(part("detail", f"""<article class="tpl-record">
    {back}
    <header class="tpl-head"><div><p class="tpl-kick"><span data-badge></span></p><{h} class="tpl-title">{{{{customer}}}}</{h}><p class="tpl-sum">{{{{amount}}}}</p></div>
      <div class="tpl-actions" {can}>{btn("Delete", "delete", "ghost")}{btn("Edit", "edit")}{btn("Mark as paid", "paid", "solid", tone="accent")}</div></header>
    {details}
    <div class="tpl-activity">{feed}<div {can}>{write}</div></div>
  </article>"""))

    form = drawer(look, "invoice", "New invoice", [
        ("customer", "Customer", "text", 'autocomplete="organization" maxlength="80"'),
        ("amount", "Amount in dollars", "text", 'inputmode="decimal" autocomplete="off"'),
        ("due", "Due date", "date", ""),
        ("contact", "Send to", "email", 'autocomplete="email" placeholder="name@company.com"'),
    ], "Save invoice")
    drop = dialog("discard", look("modal", "classic", (), title="Discard what you typed?", text="This invoice isn't saved yet.", primary="Discard", cancel="Keep editing"))
    only = f'<div class="tpl-notice" data-only hidden>{look("alert", "soft", ("icon",), tone="info", title_on=False, tones=dict(info=dict(title="", text="You can look at invoices here. Ask Priya Nair if you need to change them.", action="", busy="", link="")))}</div>'

    tools = f'<div class="tpl-find" data-when="ready loading error none">{search}{show}</div>'
    lists = f"""<div data-states="list" class="tpl-stack">
    {tools}
    <div data-when="ready" class="tpl-stack">{ready}{pager}</div>
    <div data-when="loading">{loading}</div>
    <div data-when="error">{error}</div>
    <div data-when="none" class="tpl-empty">{none}</div>
    <div data-when="empty" class="tpl-empty">{first}</div>
  </div>"""
    head = f'<header class="tpl-head"><div><h1 class="tpl-title">Invoices</h1><p class="tpl-sub" data-sum></p></div><div class="tpl-actions"><span data-some>{export}</span>{new}</div></header>'
    if split:
        title, head = split_head(head)
        page = f"""<main class="tpl-main tpl-split" id="main" tabindex="-1" data-layout="split">{title}
  <section class="tpl-pane" aria-label="Invoices">{head.replace(f'<span data-some>{export}</span>', "")}{only}{lists}</section>
  <section class="tpl-open" data-detail aria-label="Open invoice"></section>
</main>"""
    else:
        page = f"""<main class="tpl-main" id="main" tabindex="-1" data-layout="table"><div class="tpl-wrap">
  <section data-view="list">{head}{only}{lists}<div class="tpl-bulk" data-bulk hidden>{bulk}</div></section>
  <section data-view="detail" data-detail hidden></section>
</div></main>"""
    if not split:   # here it is the whole page
        gone = re.sub(r'<(\w+)( class="[\w-]*__title".*?)</\1>', r'<h1\2</h1>', gone, count=1)
    out.append(part("gone", f'<div class="tpl-empty">{gone}</div>'))
    return app(look, "records.html", page) + "\n" + form + "\n" + drop + "\n" + toasts(look) + "\n" + "\n".join(out)


MODULE = dict(
    id="records", name="Records list", group="Work", blurb="Find, open, add, change and remove records.",
    layouts=[("table", "Table"), ("split", "Split view")],
    steps=[("empty", "Nothing yet"), ("new", "Add one"), ("list", "The list"), ("detail", "Open one"), ("edit", "Change it"), ("select", "Pick several"), ("delete", "Delete and undo")],
    states=[("loading", "Loading"), ("failed", "Couldn't load"), ("none", "Nothing matches"), ("unsaved", "Couldn't save"), ("discard", "Leaving without saving"), ("viewer", "View only"), ("long", "Long names"), ("gone", "Deleted by someone else")],
    skip=dict(split=["select"]), body=body)
