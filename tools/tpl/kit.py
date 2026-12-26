"""Helpers for the template modules (one .py, .js and .css per module in this folder).

A module draws every state with the gallery's own looks. What repeats or changes while the page runs is kept
in <template data-part="name"> with {{key}} where the data goes; flow.js fills it in. So the script never
writes a look's markup, and a look can be swapped without touching the script."""

import pathlib
import re

HERE = pathlib.Path(__file__).parent


def text(name):
    return (HERE / name).read_text(encoding="utf8")


def part(name, html):
    return f'<template data-part="{name}">{html.strip()}</template>'


def cut(html, start, end):
    """The piece of a drawn look from `start` up to and including the next `end`."""
    i = html.index(start)
    return html[i:html.index(end, i) + len(end)]


def inner(html, tag="tbody"):
    """What is inside the first <tag …>…</tag>."""
    m = re.search(rf"<{tag}\b[^>]*>(.*)</{tag}>", html, re.S)
    return m.group(1).strip()


def keyed(html, key="{{id}}"):
    """Names a repeated row, so it can glide to its new place."""
    return re.sub(r"^<(\w+)", rf'<\1 data-key="{key}"', html.strip(), count=1)


def toasts(look):
    """The corner messages: the place they appear in, and one of each tone to copy."""
    one = {t: look("toast", "classic", ("action", "close"), tone=t, texts={k: "{{text}}" for k in ("neutral", "info", "success", "warning", "danger")}) for t in ("neutral", "success", "danger")}
    m = re.search(r'^(.*?<div class="[^"]*__stack"[^>]*>)(.*)(</div>\s*</section>)$', one["neutral"].strip(), re.S)
    toast = lambda h: re.search(r'<div class="[^"]*__stack"[^>]*>(.*)</div>\s*</section>$', h.strip(), re.S).group(1)
    return (f'<div data-toasts>{m.group(1)}{m.group(3)}</div>\n<p class="tpl-sr" role="status" data-say></p>\n'
            + "\n".join(part(f"toast-{t}", toast(h)) for t, h in one.items()))


def dialog(name, html):
    return f'<div data-dialog="{name}">{html}</div>'


def drawer(look, name, title, fields, primary, note="", uid=None, **m):
    """A drawer with this module's own fields: [(id, label, kind, attributes)], in the look's own field style."""
    html = look("drawer", "classic", (), title=title, primary=primary, **m)
    c = "drawer-classic"
    rows = ""
    for fid, label, kind, attrs in fields:
        if kind == "area":
            box = f'<textarea class="{c}__input {c}__input--area" id="{name}-{fid}" name="{fid}" rows="3" {attrs}></textarea>'
        elif kind == "select":
            box = f'<select class="{c}__input" id="{name}-{fid}" name="{fid}">' + "".join(f'<option value="{v}">{t}</option>' for v, t in attrs) + "</select>"
        else:
            box = f'<input class="{c}__input" id="{name}-{fid}" name="{fid}" type="{kind}" {attrs}>'
        rows += f'<div class="{c}__field" data-field><label class="{c}__label" for="{name}-{fid}">{label}</label>{box}</div>'
    head, rest = re.split(rf'(?<=<div class="{c}__body">)', html, maxsplit=1)
    foot = rest[rest.index(f'<div class="{c}__footer">'):]
    html = head + '<p class="' + c + '__alert" role="alert" data-failed hidden></p>' + rows + "</div>\n    " + foot
    return dialog(name, html.replace('<form class="' + c + '__form" method="dialog"', '<form class="' + c + '__form" method="dialog" novalidate'))


def facts(look, pairs, style="plain", layout="columns"):
    """A description list with this module's own rows: [(term, value html)]."""
    html = look("description", style, (), title_on=False, copy_on=False, layout=layout)
    c = f"desc-{style}"
    rows = "".join(f'<div class="{c}__pair"><dt class="{c}__term">{t}</dt><dd class="{c}__value"><span class="{c}__text">{v}</span></dd></div>' for t, v in pairs)
    html = re.sub(rf'(<dl class="{c}__list">).*(</dl>)', lambda m: m.group(1) + rows + m.group(2), html, flags=re.S)
    return re.sub(rf'\s*<span class="{c}__status".*?</span>', "", html)


def btn(look, label, act="", kind="outline", parts=(), attrs="", **m):
    """A button that does something: flow code listens for its data-act."""
    html = look("button", kind, parts, label=label, **m)
    return html.replace("<button ", f'<button data-act="{act}" {attrs} ', 1) if act or attrs else html


def field(look, fid, label, kind="text", style="outline", **m):
    """One input with a known id, in a box its error message can stand in."""
    m = dict(dict(value="", placeholder="", hint=""), **m)
    return f'<div data-field>{look("input", style, (), uid=fid, label=label, type=kind, **m)}</div>'


def note(look, name, tone, text="", action="", act=""):
    """A message on the page, hidden until Flow.note(name, text) shows it."""
    html = look("alert", "soft", ("icon",) + (("actions",) if action else ()), tone=tone, title_on=False,
                tones={tone: dict(title="", text=text or "…", action=action, busy="", link="")})
    if act:
        html = html.replace('type="button">' + action, f'type="button" data-act="{act}">{action}')
    html = re.sub(r'<a [^>]*__link"[^>]*>\s*</a>', "", html)   # no link was asked for
    return f'<div class="tpl-notice" data-note="{name}" hidden>{html}</div>'


def empty(look, kind, title, help, action="", act="", attrs="", style="plain"):
    """An empty, done, nothing-found, no-access or error screen with one way on."""
    html = look("empty", style, ("icon",) + (("action",) if action else ()), kind=kind, kinds={kind: dict(title=title, help=help, action=action, working="", link="")})
    return html.replace("<button ", f'<button data-act="{act}" {attrs} ', 1) if act else html


def grid(look, caption, cols, cells, style="hairline", **m):
    """A table with this module's own columns: cols are headings ("" for the actions), cells are HTML. Returns (table, row)."""
    html = look("table", style, (), caption=caption, caption_on=False, stack=True, rows=[["x", "x", "due", "x", "x"]], **m)
    c = f"table-{style}"
    head = "<tr>" + "".join(f'<th class="{c}__th" scope="col">{h}</th>' if h else f'<th class="{c}__th" scope="col"><span class="{c}__sr">Actions</span></th>' for h in cols) + "</tr>"
    row = f'<tr class="{c}__row">' + "".join(f'<td class="{c}__td"{f" data-label={chr(34)}{h}{chr(34)}" if h else ""}>{x}</td>' for h, x in zip(cols, cells)) + "</tr>"
    html = re.sub(r"<thead>.*</thead>", lambda _: f"<thead>{head}</thead>", html, flags=re.S)
    return html.replace(inner(html), "").replace("<tbody>", "<tbody data-rows>"), row


def split_head(html):
    """The head of a split view: (the page's own title, for screen readers, and the head with a level-two title). Beside
    each other a list and an open record are two parts of one page; on a phone only one shows, and the page keeps its title."""
    title = re.search(r'<h1 class="tpl-title">(.*?)</h1>', html).group(1)
    return f'<h1 class="tpl-sr">{title}</h1>', html.replace(f'<h1 class="tpl-title">{title}</h1>', f'<h2 class="tpl-title">{title}</h2>')


def split_list(look, title, name="{{name}}", text="{{text}}", time="{{time}}", href="#item/{{id}}", lead="none", initials="{{initials}}"):
    """A list to stand at the left of a split view. Returns (list, row, loading, error)."""
    draw = lambda **m: look("list", "inset", ("secondary", "meta"), title=title, menu=False, lead=lead, loading_text=f"Loading {title.lower()}…", error_title=f"Couldn't load {title.lower()}", error_text="Check your connection and try again.", **m)
    one = draw(uid="{{id}}", rows=[dict(name=name, text=text, time=time, dt="", status="", count="", initials=initials, icon="file", href=href)])
    row = keyed(cut(one, "<li", "</li>")).replace("<time ", "<span ").replace("</time>", "</span>").replace(' datetime=""', "")
    ready = one.replace(inner(one, "ul"), "").replace("<ul ", "<ul data-rows ", 1)
    error = draw(rows=[], error=True).replace('type="button">Try again', 'type="button" data-act="retry">Try again')
    return ready, row, draw(rows=[], loading=True), error


def events(look, create="{actor} created this", **kinds):
    """An activity feed that fills in later: (feed, one part for each kind). A kind is a timeline event without its date."""
    M = look.model("timeline")
    ui = dict(M.BASE["ui"], tpl=dict(M.BASE["ui"]["tpl"], create=create))
    ev = [dict(dict(id="{{key}}", actor="{{who}}", iso="", time="", rel="{{when}}", exact="{{when}}"), **k) for k in kinds.values()]
    feed = look("timeline", "rail", (), filter_ui=False, load=False, ui=ui, uid="a", days=[dict(iso="2026-03", label="March 2026", events=ev)])
    inside = inner(cut(feed, '<ol class="tl-rail__list">', "</ol>"), "ol")
    parts = [part(f"event-{k}", keyed(e.strip() + "</li>", "{{key}}")) for k, e in zip(kinds, inside.split("</li>"))]
    return feed.replace(inside, "").replace('<ol class="tl-rail__list">', '<ol class="tl-rail__list" data-events>'), "\n".join(parts)
