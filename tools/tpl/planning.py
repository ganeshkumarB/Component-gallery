"""Planning: a visit goes on the board or in the calendar, moves, meets a clash, and gets done."""
import re

from .kit import btn, cut, dialog, drawer, empty, keyed, note, part, toasts

COLS = [("todo", "To plan"), ("progress", "Planned"), ("review", "On site"), ("done", "Done")]


def board(look):
    M, c, uid = look.model("kanban"), "kb-lanes", "kb"
    words = dict(board="Visits",
                 cols=dict(COLS), prompts=dict(todo="Nothing to plan. New visits land here.", progress="Nothing planned yet. Move a visit here once it has a crew.", review="No one is on site.", done="Nothing done yet today."),
                 comments_sr="", late="Late", failed_text="Couldn't save the move, so the visit is back where it was.")
    m = dict(M.BASE, titles={"{{id}}": "{{title}}"}, dues={"{{id}}": "{{due}}"}, people={"who": "{{who}}"}, initials={"who": "{{initials}}"}, **words)
    out = []
    for prio in ("urgent", "high", "medium", "low"):
        for late in (False, True):
            for who in ("who", ""):
                card = "\n".join(M._card(c, m, dict(id="{{id}}", prio=prio, labels=[], who=who, comments=0, late=late), uid, 0)).replace("INV-", "")
                card = re.sub(r'(<h4 class="[^"]*" id="[^"]*">)(.*?)(</h4>)', r'\1<a class="tpl-card__link" href="#visit/{{id}}">\2</a>\3', card)
                out.append(part(f"card-{prio}{'-late' if late else ''}{'' if who else '-open'}", keyed(card)))
    draw = lambda **k: re.sub(rf'(<ol class="{c}__list"[^>]*>).*?(</ol>)', r"\1\2", look("kanban", "lanes", ("limits",), uid=uid, labels_on=False, **dict(words, **k)), flags=re.S) if not k else look("kanban", "lanes", (), uid=uid + "w", **dict(words, **k))
    return draw(), draw(loading=True), "\n".join(out)


def calendar(look):
    M, c = look.model("calendar"), "cal-ruled"
    m = dict(views_on=False, legend_on=False, add_on=False)
    html = look("calendar", "ruled", (), uid="cal", **m)
    head = html[:html.index("<tbody>")].replace("May 2024", "March 2026")
    nav = re.findall(r"<button.*?</button>", cut(head, f'<div class="{c}__nav">', "</div>"), re.S)
    for b, act in zip(nav, ("prev", "now", "next")):
        head = head.replace(b, b.replace("<button ", f'<button data-act="{act}" ', 1))
    day = f'<td class="{c}__day" role="gridcell"><button class="{c}__date" type="button" data-date="{{{{iso}}}}" tabindex="-1" aria-label="{{{{label}}}}"><span class="{c}__dow">{{{{dow}}}}</span><span class="{c}__num">{{{{n}}}}</span></button><ul class="{c}__events"></ul></td>'
    out = f'<td class="{c}__day {c}__day--out" role="gridcell"><span class="{c}__date {c}__date--out" aria-hidden="true">{{{{n}}}}</span></td>'
    ev = lambda cat, mark: f'<li class="{c}__item" data-key="{{{{id}}}}"><a class="{c}__event {c}__event--{cat}" href="#visit/{{{{id}}}}" aria-label="{{{{label}}}}"><span class="{c}__mark"></span><span class="{c}__time">{{{{time}}}}</span><span class="{c}__name">{{{{title}}}}</span></a></li>'
    more = f'<button class="{c}__more" type="button" aria-expanded="false">+{{{{n}}}} more<span class="{c}__sr"> on {{{{day}}}}</span></button>'
    row = lambda name, html: f'<template data-part="{name}">{html}</template>'
    wrap = lambda td: f"<table><tbody><tr>{td}</tr></tbody></table>"   # a cell can't stand alone in a template that is read as text
    return head + "<tbody data-days></tbody></table></div>", "\n".join([part("day", wrap(day)), part("day-out", wrap(out)), part("ev-planned", ev("meeting", 1)), part("ev-late", ev("deadline", 1)), part("ev-done", ev("focus", 1)), part("ev-open", ev("customer", 1)), row("more", more)])


def body(look, layout, app):
    new = btn(look, "Add visit", "add", "solid", ("icon",), tone="accent", icon="plus")
    crew = look("segmented", "classic", (), legend="Crew", checked="all", options=[dict(value="all", label="Everyone"), dict(value="Marcus Lee", label="Marcus"), dict(value="Aiko Tanaka", label="Aiko"), dict(value="Sam Ortiz", label="Sam")])
    if layout == "calendar":
        main, parts = calendar(look)
        wait = '<div class="tpl-wait" aria-hidden="true"></div>'
    else:
        main, wait, parts = board(look)
    form = drawer(look, "task", "Visit", [("title", "Customer or job", "text", 'maxlength="80" autocomplete="off"'), ("who", "Crew", "select", [("", "No crew yet"), ("Marcus Lee", "Marcus Lee"), ("Aiko Tanaka", "Aiko Tanaka"), ("Sam Ortiz", "Sam Ortiz")]),
                                          ("date", "Date", "date", ""), ("time", "Start", "time", 'step="900"'), ("prio", "Priority", "select", [("medium", "Normal"), ("low", "Low"), ("high", "High"), ("urgent", "Urgent")])], "Save")
    clash = f"""<div class="tpl-clash" data-clash hidden><p role="alert" data-clash-text></p><div class="tpl-actions">{btn(look, "Use a free time", "free", size="s")}{btn(look, "Keep both", "both", "ghost", size="s")}</div></div>"""
    form = form.replace('<p class="drawer-classic__alert"', clash + '<p class="drawer-classic__alert"', 1)
    more = f'<div class="tpl-taskacts tpl-actions" data-taskacts>{btn(look, "Mark as done", "done", size="s")}{btn(look, "Delete", "delete", "ghost", size="s")}</div>'
    form = form.replace('</div>\n    <div class="drawer-classic__footer">', more + '</div>\n    <div class="drawer-classic__footer">', 1)
    page = f"""<main class="tpl-main" id="main" tabindex="-1" data-layout="{layout}"><div class="tpl-wrap tpl-plan">
  <header class="tpl-head"><div><h1 class="tpl-title">Planning</h1><p class="tpl-sub" data-sum></p></div><div class="tpl-actions">{new}</div></header>
  {note(look, "over", "warning", "…")}
  <div data-states="page" class="tpl-stack"><div class="tpl-find" data-when="ready none">{crew}</div>
    <div data-when="ready none" class="tpl-plan__area">{main}</div>
    <div data-when="empty" class="tpl-empty">{empty(look, "first", "No visits yet", "Add the first one. You can give it a crew and a time now or later.", "Add visit", "add")}</div>
    <div data-when="loading"><p class="tpl-sr" role="status">Loading visits…</p>{wait}</div>
    <div data-when="error" class="tpl-empty">{empty(look, "error", "Couldn’t load visits", "Nothing has changed. Check your connection and try again.", "Try again", "retry")}</div></div>
</div></main>"""
    return "\n".join([app(look, "planning.html", page), form, toasts(look), parts])


MODULE = dict(
    id="planning", name="Planning", group="Work", blurb="Add a visit, move it, catch a clash, get it done.",
    layouts=[("board", "Board"), ("calendar", "Calendar")],
    steps=[("empty", "Nothing planned"), ("add", "Add a visit"), ("added", "It's on the plan"), ("move", "Move it"), ("task", "Open and change it"), ("done", "Mark as done")],
    states=[("clash", "Two at the same time"), ("over", "Too much for one crew"), ("unsaved", "Move not saved"), ("late", "Late"), ("loading", "Loading"), ("error", "Couldn't load")],
    home="view", body=body)
