"""Files: put them in, look inside, share, delete, and get them back."""
import re

from .kit import btn, cut, dialog, drawer, empty, facts, keyed, note, part, toasts

KINDS = [("doc", "PDF"), ("image", "Photo"), ("sheet", "Spreadsheet"), ("video", "Video"), ("archive", "Archive")]


def body(look, layout, app):
    style = "tiles" if layout == "tiles" else "hairline"
    c = f"fm-{style}"
    draw = lambda icon, **m: look("files", style, ("icons", "when", "size"), title="All files", path=[], uid="fm", views_on=False, owner_on=layout != "tiles", owner_label="Added by", when="Changed", view="grid" if layout == "tiles" else "",
                                  actions=[dict(id="download", label="Download"), dict(id="delete", label="Delete", danger=True)],
                                  items=[dict(id="{{id}}", name="{{name}}", kind="file", icon=icon, type="{{type}}", modified="{{iso}}", date="{{date}}", bytes=1, size="{{size}}", owner="{{owner}}")], **m)
    tag, end = ("<li ", "</li>") if layout == "tiles" else (f'<tr class="{c}__item"', "</tr>")
    rows, base = [], draw("doc")
    for k, _ in KINDS:
        one = cut(draw(k), tag, end)
        rows.append(part(f"row-{k}", keyed(re.sub(r'href="/files/[^"]*"', 'href="#file/{{id}}"', one).replace('data-size="1"', 'data-size="{{bytes}}"'))))
    listing = base.replace(cut(base, tag, end), "")
    listing = listing.replace(f'<tbody class="{c}__body">', f'<tbody class="{c}__body" data-files>').replace(f'<ul class="{c}__tiles"', f'<ul data-files class="{c}__tiles"')
    U = look.model("upload")
    m = dict(U.BASE)
    zone = look("upload", "dashed", (), uid="up", label="Add files", hint="Up to 50 MB each", accept="", list_on=False)
    ups = [part(f"up-{st}", keyed(U.file_row("upload-dashed", dict(name="{{name}}", size="{{size}}", status=st, pct=0, error="{{why}}"), m))) for st in ("uploading", "done", "failed")]
    room = look("meter", "accent", (), uid="room", quota="storage", quotas=dict(look.model("meter").QUOTAS, storage=dict(look.model("meter").QUOTAS["storage"], unit="{n} GB", max=10, levels=dict(ok=8, near=9, full=10, over=11, zero=0))))
    room = re.sub(r'(aria-valuemax=")[^"]*', r"\g<1>10", room)
    search = look("input", "outline", (), label="Search files", placeholder="Search files", hint="", icon="search", type="search")
    up = btn(look, "Upload", "pick", "solid", ("icon",), tone="accent", icon="plus")
    bin_ = btn(look, "Deleted", "bin", "ghost")
    trash = '<li class="tpl-trash" data-key="{{id}}"><div><strong>{{name}}</strong><small>{{size}} · Gone for good on {{until}}</small></div>' + btn(look, "Restore", "restore", size="s", attrs='aria-label="Restore {{name}}"') + "</li>"
    detail = f"""<article class="tpl-record"><a class="tpl-crumb" href="#all"><span aria-hidden="true">←</span> Files</a>
      <header class="tpl-head"><h1 class="tpl-title">{{{{name}}}}</h1><div class="tpl-actions">{btn(look, "Share", "share", "solid", tone="accent")}{btn(look, "Download", "download")}{btn(look, "Delete", "delete", "ghost")}</div></header>
      <div class="tpl-view"><div class="tpl-view__stage" data-stage></div><div>{facts(look, [("Type", "{{type}}"), ("Size", "{{size}}"), ("Added by", "{{owner}}"), ("Changed", "{{date}}"), ("Who can open it", '<span data-who></span>')])}</div></div></article>"""
    share = drawer(look, "share", "Share", [("to", "Email", "email", 'autocomplete="off" placeholder="name@company.com"'), ("can", "They can", "select", [("view", "View"), ("edit", "View and replace")]), ("until", "Link works for", "select", [("7", "7 days"), ("30", "30 days"), ("0", "Until you stop it")])], "Send link")
    share = share.replace('</div>\n    <div class="drawer-classic__footer">', '<div class="tpl-shared" data-shared hidden><h3>Has access</h3><ul data-people></ul></div></div>\n    <div class="drawer-classic__footer">', 1)
    person = '<li><span>{{mail}}<small>{{can}}</small></span>' + btn(look, "Remove", "unshare", "ghost", size="s", attrs='aria-label="Remove {{mail}}"') + "</li>"
    same = dialog("same", look("modal", "classic", (), uid="same", title="This name is taken", text="…", primary="Keep both", cancel="Replace"))
    page = f"""<main class="tpl-main" id="main" tabindex="-1" data-layout="{layout}"><div class="tpl-wrap tpl-files">
  <section data-view="all"><header class="tpl-head"><h1 class="tpl-title">Files</h1><div class="tpl-actions">{bin_}{up}</div></header>
    {note(look, "full", "danger", "…", "See the biggest files", "biggest")}
    <div data-zone class="tpl-zone">{zone}</div><ul class="tpl-ups upload-dashed__list" data-ups aria-label="Uploads"></ul>
    <div data-states="files" class="tpl-stack"><div class="tpl-find" data-when="ready none">{search}<div class="tpl-room">{room}</div></div>
      <div data-when="ready">{listing}</div>
      <div data-when="empty" class="tpl-empty tpl-empty--short">{empty(look, "first", "No files yet", "Reports, photos and contracts for your visits go here.")}</div>
      <div data-when="none" class="tpl-empty">{empty(look, "search", "No file by that name", "Try fewer letters.", "Clear search", "clear")}</div>
      <div data-when="loading"><p class="tpl-sr" role="status">Loading files…</p><div class="tpl-wait" aria-hidden="true">{"<span></span>" * 6}</div></div></div></section>
  <section data-view="file" hidden data-file></section>
  <section data-view="bin" hidden><a class="tpl-crumb" href="#all"><span aria-hidden="true">←</span> Files</a><header class="tpl-head"><div><h1 class="tpl-title">Deleted</h1><p class="tpl-sub">Kept for 30 days.</p></div></header>
    <div data-states="bin"><ul class="tpl-bin" data-when="some" data-bin></ul><div data-when="none" class="tpl-empty">{empty(look, "done", "Nothing here", "Files you delete wait here for 30 days.")}</div></div></section>
</div></main>"""
    return "\n".join([app(look, "files.html", page), share, same, toasts(look), part("detail", detail), part("trash", trash), part("person", person), *rows, *ups])


MODULE = dict(
    id="files", name="Files", group="Work", blurb="Put them in, look inside, share, delete, and get them back.",
    layouts=[("list", "List"), ("tiles", "Tiles")],
    steps=[("empty", "No files yet"), ("upload", "Upload"), ("list", "Your files"), ("preview", "Look inside"), ("share", "Share"), ("delete", "Delete"), ("restore", "Get it back")],
    states=[("failed", "Upload failed"), ("same", "Name already taken"), ("big", "File too big"), ("full", "Storage full"), ("none", "Nothing found"), ("noview", "No preview"), ("loading", "Loading")],
    home="list", body=body)
