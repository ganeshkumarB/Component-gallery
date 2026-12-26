"""Messages: open a conversation, write, send, get an answer, and lose nothing when the line drops."""
import re

from .kit import btn, cut, drawer, empty, keyed, note, part, split_list, toasts


def body(look, layout, app):
    style, box = ("classic", "box") if layout == "bubbles" else ("flat", "pill")
    c, faces = f"chat-{style}", style == "flat"
    D = dict(look.model("chat").BASE["data"], label="{{who}}", them=("{{who}}", "{{initials}}"), typing="{{first}} is typing")
    base = dict(id="m", name="{{who}}", ini="{{initials}}", time="{{time}}", iso="{{time}}", text=["{{text}}"], file=dict(name="{{file}}", size="{{size}}", to="file"))
    draw = lambda msgs, **m: look("chat", style, ("files",), avatars=faces, msgs=msgs, data=D, **m)
    li = lambda html: re.sub(rf'\s*<div class="{c}__actions">.*?</div>', "", keyed(cut(html, "<li", "</li>")), flags=re.S)
    says = [part("say-theirs", li(draw([dict(base, side="theirs")])))]
    for st in ("sending", "sent", "read", "failed"):
        says.append(part(f"say-{st}", li(draw([dict(base, side="mine", name="You", ini="", status=st)]))))
    log = draw([dict(base, side="theirs")], typing=True)
    typing = log[log.index(f'<div class="{c}__typing">'):log.rindex("</div>")]
    log = log.replace(typing, "").replace(cut(log, "<li", "</li>"), "").replace("<ol ", "<ol data-log ", 1)
    write = look("composer", box, (), uid="write", label="Message", placeholder="Write a message…").replace("<form ", "<form data-write ", 1)
    write = re.sub(r'(<button class="[^"]*__tool") (type="button" aria-label="Attach files")', r'\1 data-act="attach" \2', write)
    files = look("composer", box, ("files",), uid="f", attachments=[dict(name="{{name}}", size="{{size}}")])
    chips = cut(files, '<ul class="', "</ul>")
    chip = cut(chips, "<li", "</li>")
    ready, row, loading, error = split_list(look, "Conversations", lead="avatar", href="#talk/{{id}}")
    face = look("avatar", "soft", ("status",), name="{{who}}", initials="{{initials}}", presence="online", hue=0)
    search = look("input", "outline", (), label="Search messages", placeholder="Search messages", hint="", icon="search", type="search")
    talk = f"""<div class="tpl-talk">
    <header class="tpl-talk__head"><a class="tpl-crumb tpl-crumb--phone" href="#all"><span aria-hidden="true">←</span><span>Messages</span></a>{face}<div><h2 class="tpl-talk__name" tabindex="-1" data-who>{{{{who}}}}</h2><p class="tpl-sub">{{{{about}}}}</p></div></header>
    <div class="tpl-talk__log" tabindex="0" role="region" aria-label="Messages with {{{{who}}}}">{log}<div data-typing hidden>{typing}</div></div>
    <div class="tpl-talk__write">{note(look, "offline", "warning", "You're offline. Messages wait here and go out when you're back.")}{note(look, "big", "danger", "…")}<div data-chips>{chips.replace(chip, "")}</div>{write}<input type="file" data-file tabindex="-1" aria-hidden="true" hidden></div>
  </div>"""
    form = drawer(look, "new", "New message", [("to", "To", "select", [("", "Choose a person"), ("sam", "Sam Ortiz, crew 3"), ("lena", "Lena Fischer, finance"), ("dana", "Dana Okafor, Northwind Traders"), ("marcus", "Marcus Lee, crew 2")]), ("text", "Message", "area", 'maxlength="500"')], "Send")
    new = btn(look, "New message", "new", "solid", ("icon",), tone="accent", icon="plus")
    first = f'<div class="tpl-empty">{empty(look, "first", "No messages yet", "Write to your crew or a customer. Answers land here.", "New message", "new")}</div>'
    none = f'<div class="tpl-empty">{empty(look, "search", "Nothing found", "Try a name or a word from the message.", "Clear search", "clear")}</div>'
    main = f"""<main class="tpl-main tpl-split" id="main" tabindex="-1" data-layout="{layout}"><h1 class="tpl-sr">Messages</h1><section class="tpl-pane" aria-label="Conversations">
    <header class="tpl-head"><h2 class="tpl-title">Messages</h2><div class="tpl-actions">{new}</div></header>
    <div data-states="list" class="tpl-stack"><div class="tpl-find" data-when="ready none">{search}</div><div data-when="ready">{ready}</div><div data-when="loading">{loading}</div><div data-when="error">{error}</div><div data-when="empty">{first}</div><div data-when="none">{none}</div></div></section>
  <section class="tpl-open" data-detail aria-label="Open conversation"></section></main>"""
    badge = look("badge", "soft", (), tone="info", dot=False, labels={"info": "{{n}}"})
    return "\n".join([app(look, "chat.html", main), form, toasts(look), part("row", row), part("talk", talk), part("chip", chip), part("new", badge), *says])


MODULE = dict(
    id="chat", name="Messages", group="People", blurb="Write, send, get an answer. Nothing is lost when the line drops.",
    layouts=[("bubbles", "Bubbles"), ("plain", "With faces")],
    steps=[("list", "The inbox"), ("open", "Open a conversation"), ("sending", "Send a message"), ("typing", "They're answering"), ("answer", "You get an answer"), ("file", "Send a file"), ("new", "Start a new one")],
    states=[("empty", "No messages yet"), ("failed", "Message not sent"), ("offline", "Offline"), ("big", "File too big"), ("none", "Nothing found"), ("loading", "Loading"), ("error", "Couldn't load")],
    body=body)
