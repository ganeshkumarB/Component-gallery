"""Dropdown menus, covered end to end: one anatomy (the button and the menu it opens), seven looks, two alignments,
three sizes, every state and the edge cases real product screens hit. Rendered by render() here and, in the
browser, by src/assets/js/render-menu.js (a line-for-line port; tools/check.py compares the two).

Anatomy:  <div class="menu-{look}[ --end][ --size]" [dir]>
            <button __trigger aria-haspopup="menu" aria-expanded aria-controls> label [__caret] </button>
            <div __menu role="menu" aria-labelledby data-ug="menu" [hidden]>
              [<div __group role="group"> <div __heading> ... </div>] [<div __sep role="separator">]
              <button __item role="menuitem" tabindex="-1"> [__icon] <span __text>__label [__desc]</span> [__kbd] [__chev] </button>
              [<div __has-sub role="none"> parent item + <div __menu __menu--sub role="menu" hidden> ... </div></div>]
              [__item--danger]
            </div>
          </div>
menu.js opens and closes it, moves focus with the arrow keys and type-ahead, opens submenus with → (← in
right-to-left) and returns focus to the button. The menu is absolutely placed under the button; the gallery
shows it in the flow so the page can measure it.
"""
import html as _h
import re as _re

SVG = '<svg{cls} aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {"pencil": '<path d="M4 20h4L19 9a2.8 2.8 0 0 0-4-4L4 16z"/><path d="m13.5 6.5 4 4"/>',
         "copy": '<rect x="8" y="8" width="12" height="12" rx="2"/><path d="M16 8V6a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v8a2 2 0 0 0 2 2h2"/>',
         "folder": '<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>',
         "archive": '<rect x="3" y="4" width="18" height="5" rx="1"/><path d="M5 9v10a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1V9M10 13h4"/>',
         "trash": '<path d="M4 7h16M10 11v6M14 11v6M6 7l1 12a2 2 0 0 0 2 2h6a2 2 0 0 0 2-2l1-12M9 7V5a1 1 0 0 1 1-1h4a1 1 0 0 1 1 1v2"/>',
         "chev": '<path d="m9 6 6 6-6 6"/>',
         "caret": '<path d="m6 9 6 6 6-6"/>'}


def icon(name, size=14, cls="", width=2):
    return SVG.format(cls=f' class="{cls}"' if cls else "", s=size, w=width, p=ICONS[name])


# ------------------------------------------------------------------ looks (the skin over the anatomy)
# geo: row height, item side padding, font size, panel padding, panel radius, item radius, panel width (px).
# rules: the look's own CSS, with {c} for its class and {L} for the guard that keeps hover off unavailable items.
LIVE = ':not([aria-disabled="true"])'
LOOKS = [
    dict(id="classic", name="Classic", family="Classic", geo=(32, 12, 14, 6, 12, 8, 220), rules=[
        ".{c}__menu { border: 1px solid var(--line, #e5e7eb); background: var(--bg, #fff); box-shadow: 0 10px 30px -12px rgba(0, 0, 0, .25), 0 2px 6px -2px rgba(0, 0, 0, .08); }",
        ".{c}__item:hover{L} { background: var(--bg-2, #f4f5f7); }",
        ".{c}__item:active{L} { background: color-mix(in srgb, var(--fg, #111318) 10%, var(--bg, #fff)); }"],
     note="The reference menu: 32px rows, a 6px panel inset and a soft two-layer shadow. The focus ring sits inside the row, because rows touch."),
    dict(id="dense", name="Dense", family="Classic", geo=(28, 8, 13, 4, 10, 6, 200), rules=[
        ".{c}__menu { border: 1px solid var(--line, #e5e7eb); background: var(--bg, #fff); box-shadow: 0 6px 20px -10px rgba(0, 0, 0, .3); }",
        ".{c}__item:hover{L} { background: var(--bg-2, #f4f5f7); }",
        ".{c}__item:active{L} { background: color-mix(in srgb, var(--fg, #111318) 10%, var(--bg, #fff)); }"],
     note="28px rows and 13px text for tools people open dozens of times a day. Below 28px, pointer accuracy drops faster than density helps."),
    dict(id="elevated", name="Elevated", family="Classic", geo=(36, 14, 14, 8, 16, 10, 240), rules=[
        ".{c}__menu { border: 1px solid color-mix(in srgb, var(--line, #e5e7eb) 70%, transparent); background: var(--bg, #fff); box-shadow: 0 24px 48px -16px rgba(0, 0, 0, .28), 0 4px 12px -4px rgba(0, 0, 0, .1); }",
        ".{c}__item:hover{L} { background: var(--bg-2, #f4f5f7); }",
        ".{c}__item:active{L} { background: color-mix(in srgb, var(--fg, #111318) 9%, var(--bg, #fff)); }"],
     note="Roomier rows, a larger radius and a deeper shadow, for consumer products and menus opened from a card or avatar."),
    dict(id="ink", name="Ink", family="Classic", geo=(32, 10, 14, 4, 4, 2, 220), rules=[
        ".{c}__menu { border: 1px solid var(--fg, #111318); background: var(--bg, #fff); }",
        ".{c}__trigger { border-color: var(--fg, #111318); border-radius: 4px; }",
        ".{c}__item:hover{L} { background: var(--bg-2, #f4f5f7); }",
        ".{c}__item:active{L} { background: var(--line, #e5e7eb); }"],
     note="No shadow: a 1px ink border separates the menu from the page. For flat interfaces and printing-press dashboards."),
    dict(id="native", name="Native", family="Native", geo=(26, 8, 13, 4, 6, 3, 200), rules=[
        ".{c}__menu { border: 1px solid var(--line, #e5e7eb); background: var(--bg, #fff); box-shadow: 0 2px 8px -2px rgba(0, 0, 0, .18); }",
        ".{c}__item { cursor: default; }",
        ".{c}__item:hover{L} { background: var(--accent, #2f62e8); color: var(--on-accent, #fff); }",
        ".{c}__item:hover{L} :is(.{c}__desc, .{c}__kbd, .{c}__icon, .{c}__chev) { color: inherit; }",
        ".{c}__item--danger:hover{L} { background: var(--danger, #b42318); color: var(--on-danger, #fff); }",
        ".{c}__item:active{L} { filter: brightness(.92); }"],
     note="Like a desktop context menu: 26px rows, a tight radius and an accent highlight that carries the shortcut and icon with it."),
    dict(id="dark", name="Dark", family="Native", geo=(32, 12, 14, 6, 14, 8, 220), rules=[
        ".{c}__menu { --_fg: #e6e8ee; --_muted: #9aa1ad; --_line: rgba(255, 255, 255, .12); border: 1px solid var(--_line); background: rgba(20, 22, 28, .94); color: var(--_fg); box-shadow: 0 16px 40px -16px rgba(0, 0, 0, .6), inset 0 1px 0 rgba(255, 255, 255, .08); }",
        ".{c}__menu .{c}__item { color: var(--_fg); }",
        ".{c}__menu :is(.{c}__desc, .{c}__kbd, .{c}__icon, .{c}__chev, .{c}__heading) { color: var(--_muted); }",
        ".{c}__menu .{c}__sep { background: var(--_line); }",
        ".{c}__menu .{c}__item--danger { color: #ff8a80; }",
        ".{c}__item:hover{L} { background: rgba(255, 255, 255, .1); }",
        ".{c}__item:active{L} { background: rgba(255, 255, 255, .16); }",
        ".{c}__menu .{c}__item:focus-visible { outline-color: #8fb0ff; }"],
     note="Its own dark surface, so it reads the same on light and dark pages: media players, editors and canvases."),
    dict(id="brutalist", name="Brutalist", family="Playful", geo=(34, 12, 12, 0, 0, 0, 220), rules=[
        '.{c} { font-family: ui-monospace, "SF Mono", Menlo, monospace; }',
        ".{c}__trigger { border: 2px solid var(--fg, #111318); border-radius: 0; background: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); color: var(--fg, #111318); font-size: 12px; font-weight: 700; letter-spacing: .08em; text-transform: uppercase; box-shadow: 3px 3px 0 var(--fg, #111318); }",
        ".{c}__trigger:hover { background: #ffd23f; color: #111111; }",
        ".{c}__menu { gap: 0; border: 2px solid var(--fg, #111318); background: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); color: var(--fg, #111318); box-shadow: 5px 5px 0 var(--fg, #111318); }",
        ".{c}__menu .{c}__item { color: var(--fg, #111318); font-weight: 600; letter-spacing: .08em; text-transform: uppercase; }",
        ".{c}__item + .{c}__item, .{c}__has-sub + .{c}__item, .{c}__item + .{c}__has-sub { border-top: 2px solid var(--fg, #111318); }",
        ".{c}__menu .{c}__sep { height: 2px; margin: 0; background: var(--fg, #111318); color: var(--bg, #ffffff); }",
        ".{c}__menu :is(.{c}__desc, .{c}__kbd, .{c}__icon, .{c}__chev, .{c}__heading) { color: color-mix(in srgb, var(--fg, #111318) 51%, #9c9a94); }",
        ".{c}__item:hover{L} { background: var(--fg, #111318); color: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); }",
        ".{c}__item:hover{L} :is(.{c}__desc, .{c}__kbd, .{c}__icon, .{c}__chev) { color: inherit; }",
        ".{c}__item:active{L} { background: #ffd23f; color: #111; }",
        ".{c}__menu .{c}__item--danger { color: color-mix(in srgb, var(--fg, #111318) 31%, #fc2f21); }",
        ".{c}__menu .{c}__item:focus-visible { outline-offset: -4px; }"],
     note="Its own cream panel, 2px rules and a hard shadow; hover inverts. Loud on purpose, for campaigns and playful products."),
]
FAMILIES = ["Classic", "Native", "Playful"]


def look_css(L):
    c = f"menu-{L['id']}"
    rh, px, fs, pad, r, ir, w = L["geo"]
    I = f".{c}__item"
    lines = [
        f".{c} {{ --_rh: {rh}px; --_px: {px}px; --_fs: {fs}px; --_k: var(--density, 1); --_fk: 1; position: relative; display: inline-grid; justify-items: start; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}",
        # the button that opens it: a secondary button, pressed-looking while its menu is open
        f".{c}__trigger {{ display: inline-flex; align-items: center; gap: 6px; box-sizing: border-box; min-height: calc(36px * var(--_k)); padding: 0 calc(10px * var(--_k)) 0 calc(14px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; font-size: calc(14px * var(--_fk)); font-weight: 500; line-height: 1.2; white-space: nowrap; cursor: pointer; transition: background-color .12s, border-color .12s; }}",
        f".{c}__trigger:hover {{ background: var(--bg-2, #f4f5f7); }}",
        f'.{c}__trigger[aria-expanded="true"] {{ background: var(--bg-2, #f4f5f7); }}',
        f".{c}__trigger:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}",
        f".{c}__caret {{ flex: none; color: var(--muted, #666e7b); transition: transform .15s; }}",
        f'.{c}__trigger[aria-expanded="true"] .{c}__caret {{ transform: rotate(180deg); }}',
        # the menu: under the button, aligned to its start (or end), never wider than the screen
        f".{c}__menu {{ position: absolute; top: calc(100% + 4px); inset-inline-start: 0; z-index: 20; box-sizing: border-box; display: grid; gap: 1px; width: max-content; min-width: {w}px; max-width: min(320px, 100vw - 16px); padding: {pad}px; border-radius: {r}px; animation: {c}-in .12s ease-out; }}",
        f".{c}__menu[hidden] {{ display: none; }}",
        f"@keyframes {c}-in {{ from {{ opacity: 0; transform: translateY(-4px); }} }}",
        f"{I} {{ position: relative; display: flex; align-items: center; gap: 10px; box-sizing: border-box; width: 100%; min-height: calc(var(--_rh) * var(--_k)); margin: 0; padding: 0 calc(var(--_px) * var(--_k)); border: 0; border-radius: {ir}px; background: none; color: var(--fg, #111318); font: inherit; font-size: calc(var(--_fs) * var(--_fk)); line-height: 1.25; text-align: start; cursor: pointer; transition: background-color .1s, color .1s; }}",
        f"{I}:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }}",
        f'{I}[aria-disabled="true"] {{ opacity: .45; cursor: not-allowed; }}',
        f"{I}--danger {{ color: var(--danger, #b42318); }}",
        f"{I}--danger:hover{LIVE} {{ background: color-mix(in srgb, var(--danger, #b42318) 10%, transparent); }}",
        f".{c}__text {{ display: grid; flex: 1; gap: 1px; min-width: 0; padding-block: 5px; }}",
        f".{c}__desc {{ color: var(--muted, #666e7b); font-size: 12px; font-weight: 400; line-height: 16px; }}",
        f".{c}__icon {{ flex: none; color: var(--muted, #666e7b); }}",
        f".{c}__kbd {{ flex: none; margin-inline-start: 12px; color: var(--muted, #666e7b); font: inherit; font-size: 12px; font-weight: 500; letter-spacing: .02em; font-variant-numeric: tabular-nums; }}",
        f".{c}__chev {{ flex: none; margin-inline-start: 12px; color: var(--muted, #666e7b); }}",
        f".{c}:dir(rtl) .{c}__chev {{ transform: scaleX(-1); }}",
        f".{c}__group {{ display: grid; gap: 1px; }}",
        f".{c}__heading {{ padding: 6px calc(var(--_px) * var(--_k)) 4px; color: var(--muted, #666e7b); font-size: 11px; font-weight: 600; letter-spacing: .06em; line-height: 14px; text-transform: uppercase; }}",
        f".{c}__sep {{ height: 1px; margin: 4px -{pad}px; background: var(--line, #e5e7eb); }}",
        # submenus open beside their item: to the right, or to the left in right-to-left pages
        f".{c}__has-sub {{ position: relative; }}",
        f'.{c}__has-sub > {I}[aria-expanded="true"] {{ background: var(--bg-2, #f4f5f7); }}',
        f".{c}__menu--sub {{ top: -{pad}px; inset-inline-start: calc(100% + {pad + 4}px); min-width: 180px; }}",
        # alignment and sizes
        f".{c}--end {{ justify-items: end; }}",
        f".{c}--end > .{c}__menu {{ inset-inline: auto 0; }}",
        f".{c}--s {{ --_k: calc(.875 * var(--density, 1)); --_fk: .93; }}",
        f".{c}--l {{ --_k: calc(1.2 * var(--density, 1)); --_fk: 1.07; }}",
        f".{c}--l {I}, .{c}--l .{c}__trigger {{ min-height: max(44px, calc(var(--_rh) * var(--_k))); }}",
    ]
    lines += [x.replace("{c}", c).replace("{L}", LIVE) for x in L["rules"]]
    lines += [
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__menu {{ animation: none; }} .{c}__caret, {I} {{ transition: none; }} }}",
        # forced colours drop fills and shadows: outline the panel and the row under the pointer
        f'@media (forced-colors: active) {{ .{c}__menu {{ border: 1px solid CanvasText; }} {I}:hover{LIVE} {{ outline: 2px solid Highlight; outline-offset: -2px; }} {I}:focus-visible {{ outline-color: Highlight; }} {I}[aria-disabled="true"] {{ color: GrayText; }} .{c}__sep {{ background: CanvasText; }} }}',
    ]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
def _items(labels, descs, groups, trigger, sub_label, subs, danger, reason, aria=None):
    ids = ("rename", "duplicate", "move", "archive")
    icons = ("pencil", "copy", "folder", "archive")
    kbd = (("F2", "F2"), ("⌘D", "Meta+D"), ("", ""), ("", ""))
    items = [dict(id=i, label=a, desc=d, icon=n, kbd=k[0], keys=k[1]) for i, a, d, n, k in zip(ids, labels, descs, icons, kbd)]
    return dict(trigger=trigger, items=items, group_names=groups, sub_label=sub_label, subs=subs,
                danger=dict(id="delete", label=danger[0], desc=danger[1], icon="trash", kbd="⌘⌫", keys="Meta+Backspace", danger=True), reason=reason)


BASE = _items(["Rename", "Duplicate", "Move to…", "Archive"],
              ["Change the project's name.", "Make a copy with the same members.", "Put it in another workspace.", "Hide it from the project list."],
              ["Edit", "Organise"], "Actions", "Move to", ["Design", "Marketing", "Engineering"],
              ("Delete", "Remove it for everyone. This can't be undone."), "Only project owners can archive.")


def _item(c, uid, it, m, sub=False, depth=4):
    off = m.get("disabled") and it["id"] == "archive"
    desc = m["reason"] if off else (it["desc"] if m.get("descs") else "")
    cls = f"{c}__item" + (f" {c}__item--danger" if it.get("danger") else "")
    a = [f'class="{cls}"', 'role="menuitem"', 'type="button"', 'tabindex="-1"']
    if sub:
        a += [f'id="{uid}-move"', 'aria-haspopup="menu"', f'aria-expanded="{"true" if m.get("sub_open") else "false"}"', f'aria-controls="{uid}-sub"']
    if off:
        a.append('aria-disabled="true"')
    if desc:
        a += [f'aria-labelledby="{uid}-{it["id"]}-label"', f'aria-describedby="{uid}-{it["id"]}-desc"']
    if m.get("kbd") and it["kbd"] and not sub:
        a.append(f'aria-keyshortcuts="{it["keys"]}"')
    inner = icon(it["icon"], 16, f"{c}__icon") if m.get("icons") else ""
    label_id = f' id="{uid}-{it["id"]}-label"' if desc else ""
    text = f'<span class="{c}__label"{label_id}>{_h.escape(m["sub_label"] if sub else it["label"])}</span>'
    if desc:
        text += f'<span class="{c}__desc" id="{uid}-{it["id"]}-desc">{_h.escape(desc)}</span>'
    inner += f'<span class="{c}__text">{text}</span>'
    if m.get("kbd") and it["kbd"] and not sub:
        inner += f'<kbd class="{c}__kbd" aria-hidden="true">{_h.escape(it["kbd"])}</kbd>'
    if sub:
        inner += icon("chev", 16, f"{c}__chev")
    pad = " " * depth
    if not sub:
        return [f'{pad}<button {" ".join(a)}>{inner}</button>']
    out = [f'{pad}<div class="{c}__has-sub" role="none">',
           f'{pad}  <button {" ".join(a)}>{inner}</button>',
           f'{pad}  <div class="{c}__menu {c}__menu--sub" role="menu" id="{uid}-sub" aria-labelledby="{uid}-move"{"" if m.get("sub_open") else " hidden"}>']
    for s in m["subs"]:
        out.append(f'{pad}    <button class="{c}__item" role="menuitem" type="button" tabindex="-1"><span class="{c}__text"><span class="{c}__label">{_h.escape(s)}</span></span></button>')
    out += [f"{pad}  </div>", f"{pad}</div>"]
    return out


def render(look, m, uid="actions"):
    """HTML for one look in one state. m is BASE updated with the alignment, size, state, content and parts."""
    m = {**BASE, **m}
    c = f"menu-{look['id']}"
    mods = ""
    if m.get("align") == "end":
        mods += f" {c}--end"
    if m.get("size") and m["size"] != "m":
        mods += f" {c}--{m['size']}"
    attrs = [f'class="{c}{mods}"']
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    shut = m.get("closed")
    out = [f'<div {" ".join(attrs)}>',
           f'  <button class="{c}__trigger" type="button" id="{uid}-trigger" aria-haspopup="menu" aria-expanded="{"false" if shut else "true"}" aria-controls="{uid}-menu">'
           f'{_h.escape(m["trigger"])}{icon("caret", 16, c + "__caret")}</button>',
           f'  <div class="{c}__menu" role="menu" id="{uid}-menu" aria-labelledby="{uid}-trigger" data-ug="menu"{" hidden" if shut else ""}>']
    items = m["items"]

    def add(it, depth):
        out.extend(_item(c, uid, it, m, m.get("sub") and it["id"] == "move", depth))
    if m.get("groups"):
        for g, part in enumerate((items[:2], items[2:])):
            if g:
                out.append(f'    <div class="{c}__sep" role="separator"></div>')
            out.append(f'    <div class="{c}__group" role="group" aria-labelledby="{uid}-g{g + 1}">')
            out.append(f'      <div class="{c}__heading" id="{uid}-g{g + 1}" role="presentation">{_h.escape(m["group_names"][g])}</div>')
            for it in part:
                add(it, 6)
            out.append("    </div>")
    else:
        for it in items:
            add(it, 4)
    if m.get("danger_zone"):
        out.append(f'    <div class="{c}__sep" role="separator"></div>')
        add(m["danger"], 4)
    out += ["  </div>", "</div>"]
    return "\n".join(out)


def named(html):
    """The button names the menu, the menu is labelled by it, and every item has a visible label."""
    items = len(_re.findall(r'role="menuitem"', html))
    return ('aria-haspopup="menu"' in html and 'aria-labelledby="' in html and items > 0
            and items == len(_re.findall(r'__label"[^>]*>[^<]+<', html)))


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = ('aria-expanded="true"', 'aria-disabled="true"', "[hidden]", "focus-visible", ":hover", ":active", ":dir(rtl)",
                "--end", "--s ", "--l ", "__icon", "__kbd", "__desc", "__heading", "__sep", "__item--danger", "__menu--sub",
                "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Open", m={}),
    dict(id="closed", name="Closed", m=dict(closed=True)),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="pressed", name="Pressed", m={}, force="active"),
    dict(id="disabled", name="Disabled item", m=dict(disabled=True)),
]
PARITY_STATES = ("default", "closed", "disabled")

CONTENT = [
    dict(id="long", name="Long labels", m=_items(
        ["Rename this project", "Duplicate with members and settings", "Move to another workspace…", "Archive and hide from everyone"],
        ["Change the name everyone in the workspace sees.", "Make a copy that keeps members, labels and automations.",
         "Put it in another workspace you're a member of.", "Hide it from the project list; you can restore it later."],
        ["Edit this project", "Organise and share"], "Project actions", "Move to workspace", ["Design and brand", "Marketing operations", "Platform engineering"],
        ("Delete permanently", "Remove it and its files for everyone. This can't be undone."), "Only project owners can archive a project.")),
    dict(id="translated", name="Translated (+30%)", m=_items(
        ["Umbenennen", "Duplizieren", "Verschieben nach…", "Archivieren"],
        ["Namen des Projekts ändern.", "Kopie mit denselben Mitgliedern erstellen.", "In einen anderen Arbeitsbereich verschieben.", "Aus der Projektliste ausblenden."],
        ["Bearbeiten", "Organisieren"], "Aktionen", "Verschieben nach", ["Gestaltung", "Marketing", "Entwicklung"],
        ("Löschen", "Für alle entfernen. Das lässt sich nicht rückgängig machen."), "Nur Projektinhaber können archivieren.")),
    dict(id="rtl", name="Right to left", m=dict(dir="rtl", **_items(
        ["إعادة التسمية", "تكرار", "نقل إلى…", "أرشفة"],
        ["تغيير اسم المشروع.", "إنشاء نسخة بالأعضاء أنفسهم.", "نقله إلى مساحة عمل أخرى.", "إخفاؤه من قائمة المشاريع."],
        ["تحرير", "تنظيم"], "إجراءات", "نقل إلى", ["التصميم", "التسويق", "الهندسة"],
        ("حذف", "إزالته للجميع. لا يمكن التراجع عن ذلك."), "يمكن لمالكي المشروع فقط الأرشفة."))),
]

CONTROLS = [
    dict(id="align", name="Align", default="start", options=[
        dict(id="start", name="Start", m={}),
        dict(id="end", name="End", m=dict(align="end"))]),
    dict(id="size", name="Size", default="m", options=[
        dict(id="s", name="S", m=dict(size="s")),
        dict(id="m", name="M", m={}),
        dict(id="l", name="L", m=dict(size="l"))]),
]

PARTS = [
    dict(id="icons", name="Icons", m=dict(icons=True)),
    dict(id="kbd", name="Shortcuts", m=dict(kbd=True)),
    dict(id="descs", name="Descriptions", m=dict(descs=True)),
    dict(id="groups", name="Groups", m=dict(groups=True)),
    dict(id="danger", name="Danger zone", m=dict(danger_zone=True)),
    dict(id="sub", name="Submenu", m=dict(sub=True)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Label", "names each action")
WIDTH_LABEL = "Container width"
JS = dict(file="menu.js", parts=["*"], required=True, note="Opening, closing and the arrow keys need", facts="opens, closes and adds the arrow keys")
# hover and pressed show on the second item, focus on the first (where focus lands when the menu opens)
FORCE_FIRST = ("__item", "__item", {"hover": ':nth-child(2 of [role^="menuitem"])', "active": ':nth-child(2 of [role^="menuitem"])',
                                    "focus": ':nth-child(1 of [role^="menuitem"])'})
ANATOMY_DEMO = dict(icons=True, kbd=True, groups=True, danger_zone=True, sub=True)
ANATOMY_BOX = "__menu"
ANATOMY_SIDES = {"__trigger": "left", "__menu": "left", "__heading": "right", "__item": "right", "__icon": "left", "__kbd": "right", "__chev": "right", "__sep": "left"}
ANATOMY_PICK = {"__menu": 0, "__heading": 0, "__item": 1, "__icon": 0, "__kbd": 0, "__chev": 0, "__sep": 0}


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-menu.js composes the same way; tools/check.py compares the two."""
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
    """What render-menu.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
EDGES = [
    dict(id="long-label", title="Long labels", why="Action names grow with the product, and a menu that stretches to fit one long label covers the page beneath it.",
         rule="Let the menu grow to 320px at most, then wrap labels onto a second line. Never truncate an action's name: people can't choose what they can't read.",
         ms=[dict(CONTENT[0]["m"], descs=True)]),
    dict(id="translation", title="30% longer when translated", why="German and Finnish run 30–40% longer, so a menu sized for English labels clips or overflows.",
         rule="Size the menu to its content between a minimum and 320px, and translate shortcuts' modifier names with the labels.",
         ms=[dict(CONTENT[1]["m"], kbd=True)]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the menu aligns to the button's right edge, and submenus open to the left.",
         rule="Place the menu and submenus with inset-inline, mirror the submenu arrow, and let menu.js swap → and ←.",
         ms=[dict(CONTENT[2]["m"], sub=True, sub_open=True)], wide=True),
    dict(id="keyboard", title="Keyboard", why="A menu that only works with a pointer locks out keyboard and switch users from every action inside it.",
         rule="↓ or Enter on the button opens it and focuses the first item. ↑ ↓ move, Home and End jump, typing jumps to a label, Enter chooses. Only one item is a Tab stop.",
         ms=[{}]),
    dict(id="focus-return", title="Focus goes back to the button", why="If focus is lost when the menu closes, keyboard users land at the top of the page and start again.",
         rule="After choosing an item or pressing Esc, close the menu and move focus back to the button that opened it.",
         ms=[dict(closed=True)]),
    dict(id="closing", title="Closing it", why="A menu that only closes by choosing something traps people who opened it by mistake.",
         rule="Close on Esc, on a click outside and when focus leaves with Tab. Don't close on mouse-out: people overshoot.",
         ms=[{}]),
    dict(id="menu-or-select", title="Menu or select", why="A menu runs actions. Used to pick a value for a form, it doesn't keep the choice or submit it with the form.",
         rule="Choosing a value (a status, a country, a sort order in a form): a <select> or a listbox. Running an action (rename, export, delete): a menu.",
         ms=[{}]),
    dict(id="menu-or-nav", title="Menu or navigation", why="role=\"menu\" makes screen readers treat links like app commands and disables their usual link shortcuts.",
         rule="A list of links to pages is navigation: a disclosure button that shows a list of links, without menu roles. Keep role=\"menu\" for actions.",
         ms=[{}]),
    dict(id="destructive", title="Destructive actions", why="Delete sitting between Rename and Duplicate is one slip of the pointer away from losing work.",
         rule="Put destructive actions last, after a separator, in the danger colour. Ask for confirmation, or offer Undo, after choosing them.",
         ms=[dict(danger_zone=True)]),
    dict(id="disabled-item", title="Unavailable items", why="An item that vanishes when it can't be used makes people hunt for it; one dimmed with no reason looks broken.",
         rule="Keep it in place with aria-disabled=\"true\" so it stays focusable, and say why underneath. Hide it only if this person can never use it.",
         ms=[dict(disabled=True)]),
    dict(id="submenu", title="Submenus", why="A submenu that opens and closes the moment the pointer crosses it is hard to reach, and one level deep is already a lot.",
         rule="→ opens it, ← or Esc closes it. Open on hover after a short delay and keep it open while the pointer travels to it. Never nest more than one level.",
         ms=[dict(sub=True, sub_open=True)], wide=True),
    dict(id="clipping", title="Clipping and screen edges", why="Inside a scrolling table or a card with overflow: hidden, an absolutely placed menu is cut off.",
         rule="Align to the end for buttons near the right edge. In clipping containers, render the menu in the top layer (the popover attribute) or at the end of the body.",
         ms=[dict(align="end")]),
    dict(id="many-items", title="Too many items", why="Past about ten items people stop reading and start scanning, and a long flat list hides the action they need.",
         rule="Group related items under short labels and separators. Past about fifteen, offer a searchable command menu instead.",
         ms=[dict(groups=True, danger_zone=True, icons=True)]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove shadows and fills, so the panel's edge and the highlighted row disappear.",
         rule="Under forced-colors: active, give the panel a CanvasText border and outline the row under the pointer in Highlight.",
         ms=[{}]),
    dict(id="reduced-motion", title="Reduced motion", why="Even a small slide on every open adds up for people with vestibular disorders.",
         rule="Under prefers-reduced-motion the menu appears without moving and the button's caret turns without animating.",
         ms=[{}]),
]

SPEC = dict(
    use=["A short list of actions on one object: a row's ⋯ button, a toolbar overflow, an account button.",
         "Actions people need sometimes, but not often enough to earn their own button.",
         "Choices that run at once, like Rename, Duplicate or Export."],
    avoid=[("Picking a value for a form field", "a select or a listbox"),
           ("Links to other pages", "a disclosure with a list of links"),
           ("Searching a long list of commands", "a command menu (combobox)"),
           ("The one action people take most", "its own button")],
    anatomy=[("Button", "__trigger", "Required", "A <button> with aria-haspopup=\"menu\", aria-expanded and aria-controls. Its text names the menu."),
             ("Menu", "__menu", "Required", "role=\"menu\", labelled by the button. Hidden until opened."),
             ("Group label", "__heading", "Optional", "Names a group of items; the group has role=\"group\" and is labelled by it."),
             ("Item", "__item", "Required", "A <button> with role=\"menuitem\" and tabindex=\"-1\"; menu.js moves focus between items."),
             ("Icon", "__icon", "Optional", "16px, hidden from screen readers. Helps scanning; never replaces the label."),
             ("Shortcut", "__kbd", "Optional", "Shown, hidden from screen readers; the item carries aria-keyshortcuts instead."),
             ("Submenu arrow", "__chev", "Optional", "On an item with aria-haspopup=\"menu\"; mirrored in right-to-left."),
             ("Separator", "__sep", "Optional", "role=\"separator\" between groups, and before destructive actions.")],
    keys=[("Enter / Space / ↓", "On the button: open the menu and focus the first item. ↑ focuses the last."),
          ("↑ ↓", "Move between items. Home and End jump to the first and last."),
          ("A letter", "Jump to the next item that starts with it; type quickly to match more letters."),
          ("→ / ←", "Open a submenu and close it again (the other way round in right-to-left)."),
          ("Enter", "Choose the item; the menu closes and focus returns to the button."),
          ("Esc / Tab", "Close the menu. Esc returns focus to the button.")],
    sr=[("Button", "“Actions, menu button, collapsed.” Opening it says “expanded”."),
        ("Item", "“Rename, menu item, 1 of 4.”"),
        ("With a description", "“Rename, menu item. Change the project's name.”"),
        ("Unavailable", "“Archive, menu item, dimmed. Only project owners can archive.”"),
        ("Submenu", "“Move to, menu item, submenu, collapsed.”"),
        ("Group", "“Edit, group,” then its items.")],
    responsive=[("Narrow screens", "The menu is never wider than the screen minus 16px; labels wrap inside it."),
                ("Touch", "Size L gives 44px rows. On phones, consider an action sheet from the bottom of the screen (see the patterns)."),
                ("Near the edge", "Align to the end so the menu opens inwards."),
                ("Zoom 200%", "Rows grow with the text; nothing is clipped at 320px wide."),
                ("High contrast", "The panel gets a CanvasText border and the pointed row a Highlight outline.")],
    dos=[(dict(CONTENT[0]["m"]), "Don't write labels that explain the action.",
          dict(descs=True), "Do keep labels short and add a description where the result isn't obvious."),
         (dict(items=[dict(BASE["items"][0]), dict(BASE["danger"], id="delete"), dict(BASE["items"][1]), dict(BASE["items"][3])]), "Don't mix destructive actions in with safe ones.",
          dict(danger_zone=True), "Do put them last, after a separator."),
         (dict(disabled=True, reason="Unavailable."), "Don't dim an item without saying why.",
          dict(disabled=True), "Do say who can use it."),
         (dict(icons=True, kbd=True, descs=True, size="s"), "Don't crowd small menus with every part.",
          dict(icons=True), "Do add only what helps people find the action.")],
)
