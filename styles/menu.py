"""Dropdown menus: 20 open menu panels drawn in place. Items are real <button role="menuitem">
elements; menu.js (src/assets/js/patterns) adds the keyboard through data-ug="menu", which
tools/behaviour.py puts on every menu. Checkable and radio
items carry aria-checked; the CSS reads that attribute, nothing else."""

COMPONENT = dict(
    slug="menu",
    name="Dropdown menus",
    short="Menus",
    prefix="menu",
    blurb="Menu panels with real roles and hover, focus, checked and disabled states. Add menu.js for the keyboard.",
    families=["Classic", "Dense", "Icon", "Grouped", "Context", "Command"],
)

# Shared icon markup (inline SVG, aria-hidden, stroke currentColor, <= 3 paths, <= 20px).
_SVG = '<svg class="{c}" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{p}</svg>'
_CHEVRON = '<path d="M9 6l6 6-6 6"/>'
_CHECK = '<path d="M5 12l5 5 9-10"/>'
_SEARCH = '<circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/>'
_PENCIL = '<path d="M4 20l4-1L19 8l-3-3L5 16z"/><path d="M14 7l3 3"/>'
_COPY = '<rect x="9" y="9" width="11" height="11" rx="2"/><path d="M5 15V5h10"/>'
_FOLDER = '<path d="M3 7h6l2 2h10v10H3z"/>'
_TRASH = '<path d="M4 7h16"/><path d="M9 7V4h6v3"/><path d="M6 7l1 13h10l1-13"/>'


def ico(sid, paths, part="icon"):
    return _SVG.format(c=f"menu-{sid}__{part}", p=paths)


def item(sid, label, mod="", attrs="", pre="", post="", role="menuitem"):
    """One menu item: a button with role menuitem (or menuitemcheckbox / menuitemradio)."""
    cls = f"menu-{sid}__item" + (f" menu-{sid}__item--{mod}" if mod else "")
    return f'<button class="{cls}" role="{role}" type="button"{attrs}>{pre}{label}{post}</button>'


def menu(sid, rows, label="Actions"):
    return "\n".join([f'<div class="menu-{sid}" role="menu" aria-label="{label}">', *rows, "</div>"])


def sep(sid):
    return f'<div class="menu-{sid}__sep" role="separator"></div>'


STYLES = [
    # -------------------------------------------------------------- Classic
    dict(
        id="classic-list",
        name="Classic list",
        family="Classic",
        tags=["default", "hover", "shadow"],
        hero=True,
        html=menu("classic-list", [item("classic-list", t) for t in ("Rename", "Duplicate", "Move to…", "Delete")]),
        css='''.menu-classic-list { box-sizing: border-box; display: grid; gap: 2px; width: 220px; padding: 6px; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg, #fff); box-shadow: 0 10px 30px -12px rgba(0, 0, 0, .25), 0 2px 6px -2px rgba(0, 0, 0, .08); }
.menu-classic-list__item { display: flex; align-items: center; height: 32px; padding: 0 10px; border: 0; border-radius: 6px; background: none; color: var(--fg, #111318); font: inherit; font-size: 14px; line-height: 1; text-align: left; white-space: nowrap; cursor: pointer; transition: background-color .12s; }
.menu-classic-list__item:hover { background: var(--bg-2, #f4f5f7); }
.menu-classic-list__item:active { background: color-mix(in srgb, var(--fg, #111318) 10%, var(--bg, #fff)); }
.menu-classic-list__item:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }''',
        note="The baseline: 32px rows, 6px panel padding, a soft two-layer shadow. Inset focus ring because items touch the panel edge.",
    ),
    dict(
        id="danger-footer",
        name="Danger footer",
        family="Classic",
        tags=["danger", "separator", "destructive"],
        html=menu("danger-footer", [
            item("danger-footer", "Edit"), item("danger-footer", "Share"), item("danger-footer", "Archive"),
            sep("danger-footer"), item("danger-footer", "Delete project", "danger"),
        ], "Project"),
        css='''.menu-danger-footer { box-sizing: border-box; display: grid; gap: 2px; width: 220px; padding: 6px; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg, #fff); box-shadow: 0 10px 30px -12px rgba(0, 0, 0, .25); }
.menu-danger-footer__item { display: flex; align-items: center; height: 30px; padding: 0 10px; border: 0; border-radius: 6px; background: none; color: var(--fg, #111318); font: inherit; font-size: 14px; line-height: 1; text-align: left; white-space: nowrap; cursor: pointer; transition: background-color .12s; }
.menu-danger-footer__sep { height: 1px; margin: 3px -6px; background: var(--line, #e5e7eb); }
.menu-danger-footer__item:hover { background: var(--bg-2, #f4f5f7); }
.menu-danger-footer__item--danger { color: var(--danger, #d92d20); font-weight: 500; }
.menu-danger-footer__item--danger:hover { background: color-mix(in srgb, var(--danger, #d92d20) 10%, var(--bg, #fff)); }
.menu-danger-footer__item:active { opacity: .8; }
.menu-danger-footer__item:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }''',
        note="The separator runs edge to edge (negative margin) so the danger zone reads as a separate block. Set --danger per theme: the fallback red is 4.8:1 on white, only 3.9:1 on the dark canvas.",
    ),
    dict(
        id="submenu-chevron",
        name="Submenu chevron",
        family="Classic",
        tags=["submenu", "chevron", "nested"],
        html=menu("submenu-chevron", [
            item("submenu-chevron", "Open"),
            item("submenu-chevron", "Move to", "more", ' aria-haspopup="menu" aria-expanded="false"', post=ico("submenu-chevron", _CHEVRON, "chev")),
            item("submenu-chevron", "Share with", "more", ' aria-haspopup="menu" aria-expanded="false"', post=ico("submenu-chevron", _CHEVRON, "chev")),
            item("submenu-chevron", "Download"),
        ], "File"),
        css='''.menu-submenu-chevron { box-sizing: border-box; display: grid; gap: 2px; width: 220px; padding: 6px; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg, #fff); box-shadow: 0 10px 30px -12px rgba(0, 0, 0, .25); }
.menu-submenu-chevron__item { display: flex; align-items: center; justify-content: space-between; gap: 12px; height: 32px; padding: 0 8px 0 10px; border: 0; border-radius: 6px; background: none; color: var(--fg, #111318); font: inherit; font-size: 14px; line-height: 1; text-align: left; white-space: nowrap; cursor: pointer; transition: background-color .12s; }
.menu-submenu-chevron__chev { flex: 0 0 auto; color: var(--muted, #6b7280); transition: transform .15s; }
.menu-submenu-chevron__item:hover { background: var(--bg-2, #f4f5f7); }
.menu-submenu-chevron__item:hover .menu-submenu-chevron__chev { transform: translateX(2px); color: var(--fg, #111318); }
.menu-submenu-chevron__item[aria-expanded="true"] { background: var(--bg-2, #f4f5f7); }
.menu-submenu-chevron__item:active { opacity: .8; }
.menu-submenu-chevron__item:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }
@media (prefers-reduced-motion: reduce) { .menu-submenu-chevron__chev { transition: none; } }''',
        note="aria-haspopup and aria-expanded mark the parent items; the chevron nudges 2px on hover as a hint that something opens to the right.",
    ),
    dict(
        id="descriptions",
        name="With descriptions",
        family="Classic",
        tags=["description", "two-line", "publish"],
        html=menu("descriptions", [
            item("descriptions", '<span class="menu-descriptions__title">Publish now</span><span class="menu-descriptions__desc">Visible to everyone immediately</span>'),
            item("descriptions", '<span class="menu-descriptions__title">Schedule</span><span class="menu-descriptions__desc">Pick a date and time</span>'),
            item("descriptions", '<span class="menu-descriptions__title">Save as draft</span><span class="menu-descriptions__desc">Only you can see it</span>'),
        ], "Publish options"),
        css='''.menu-descriptions { box-sizing: border-box; display: grid; gap: 2px; width: 240px; padding: 6px; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg, #fff); box-shadow: 0 10px 30px -12px rgba(0, 0, 0, .25); }
.menu-descriptions__item { display: grid; gap: 2px; padding: 5px 10px; border: 0; border-radius: 6px; background: none; color: var(--fg, #111318); font: inherit; text-align: left; white-space: nowrap; cursor: pointer; transition: background-color .12s; }
.menu-descriptions__title { font-size: 14px; font-weight: 500; line-height: 1.1; }
.menu-descriptions__desc { font-size: 12px; line-height: 1.2; color: var(--muted, #6b7280); }
.menu-descriptions__item:hover { background: var(--bg-2, #f4f5f7); }
.menu-descriptions__item:active { opacity: .8; }
.menu-descriptions__item:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }''',
        note="Two-line items for choices with consequences. Keep descriptions to one short clause; three items is the comfortable maximum before this becomes a dialog.",
    ),
    # ---------------------------------------------------------------- Dense
    dict(
        id="dense-rows",
        name="Dense rows",
        family="Dense",
        tags=["compact", "28px", "editor"],
        html=menu("dense-rows", [item("dense-rows", t) for t in ("Cut", "Copy", "Paste", "Select all", "Clear formatting")], "Edit"),
        css='''.menu-dense-rows { box-sizing: border-box; display: grid; width: 200px; padding: 4px; border: 1px solid var(--line, #e5e7eb); border-radius: 8px; background: var(--bg, #fff); box-shadow: 0 6px 20px -10px rgba(0, 0, 0, .3); }
.menu-dense-rows__item { display: flex; align-items: center; height: 28px; padding: 0 8px; border: 0; border-radius: 4px; background: none; color: var(--fg, #111318); font: inherit; font-size: 13px; line-height: 1; text-align: left; white-space: nowrap; cursor: pointer; transition: background-color .1s; }
.menu-dense-rows__item:hover { background: var(--bg-2, #f4f5f7); }
.menu-dense-rows__item:active { background: color-mix(in srgb, var(--fg, #111318) 10%, var(--bg, #fff)); }
.menu-dense-rows__item:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }''',
        note="28px rows and 13px text for pro tools where the menu is used dozens of times a day. Below 28px, pointer accuracy drops faster than density gains.",
    ),
    dict(
        id="shortcut-hints",
        name="Shortcut hints",
        family="Dense",
        tags=["kbd", "shortcuts", "editor"],
        html=menu("shortcut-hints", [
            item("shortcut-hints", "Undo", post='<kbd class="menu-shortcut-hints__kbd">⌘Z</kbd>'),
            item("shortcut-hints", "Redo", post='<kbd class="menu-shortcut-hints__kbd">⇧⌘Z</kbd>'),
            item("shortcut-hints", "Cut", post='<kbd class="menu-shortcut-hints__kbd">⌘X</kbd>'),
            item("shortcut-hints", "Copy", post='<kbd class="menu-shortcut-hints__kbd">⌘C</kbd>'),
        ], "Edit"),
        css='''.menu-shortcut-hints { box-sizing: border-box; display: grid; gap: 1px; width: 220px; padding: 4px; border: 1px solid var(--line, #e5e7eb); border-radius: 8px; background: var(--bg, #fff); box-shadow: 0 6px 20px -10px rgba(0, 0, 0, .3); }
.menu-shortcut-hints__item { display: flex; align-items: center; justify-content: space-between; gap: 16px; height: 30px; padding: 0 8px 0 10px; border: 0; border-radius: 5px; background: none; color: var(--fg, #111318); font: inherit; font-size: 13px; line-height: 1; text-align: left; white-space: nowrap; cursor: pointer; transition: background-color .1s; }
.menu-shortcut-hints__kbd { font-family: ui-monospace, "SF Mono", Menlo, monospace; font-size: 11px; letter-spacing: .04em; color: var(--muted, #6b7280); }
.menu-shortcut-hints__item:hover { background: var(--bg-2, #f4f5f7); }
.menu-shortcut-hints__item:hover .menu-shortcut-hints__kbd { color: var(--fg, #111318); }
.menu-shortcut-hints__item:active { opacity: .8; }
.menu-shortcut-hints__item:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }''',
        note="Shortcuts are plain muted text, not boxed keys: boxes add visual weight to every row and the eye stops scanning labels. The kbd element keeps the semantics.",
    ),
    dict(
        id="count-badges",
        name="Count badges",
        family="Dense",
        tags=["count", "badge", "notification"],
        html=menu("count-badges", [
            item("count-badges", "Inbox", post='<span class="menu-count-badges__n">12</span>'),
            item("count-badges", "Mentions", post='<span class="menu-count-badges__n menu-count-badges__n--new">3</span>'),
            item("count-badges", "Assigned to me", post='<span class="menu-count-badges__n">7</span>'),
            item("count-badges", "Snoozed"),
        ], "Notifications"),
        css='''.menu-count-badges { box-sizing: border-box; display: grid; gap: 1px; width: 220px; padding: 4px; border: 1px solid var(--line, #e5e7eb); border-radius: 8px; background: var(--bg, #fff); box-shadow: 0 6px 20px -10px rgba(0, 0, 0, .3); }
.menu-count-badges__item { display: flex; align-items: center; justify-content: space-between; gap: 12px; height: 30px; padding: 0 6px 0 10px; border: 0; border-radius: 5px; background: none; color: var(--fg, #111318); font: inherit; font-size: 13px; line-height: 1; text-align: left; white-space: nowrap; cursor: pointer; transition: background-color .1s; }
.menu-count-badges__n { display: inline-grid; place-items: center; min-width: 20px; height: 18px; padding: 0 6px; border-radius: 999px; background: var(--bg-2, #f4f5f7); color: var(--muted, #6b7280); font-size: 11px; font-weight: 600; font-variant-numeric: tabular-nums; }
.menu-count-badges__n--new { background: var(--accent, #2f62e8); color: var(--on-accent, #fff); }
.menu-count-badges__item:hover { background: var(--bg-2, #f4f5f7); }
.menu-count-badges__item:hover .menu-count-badges__n { background: var(--bg, #fff); }
.menu-count-badges__item:hover .menu-count-badges__n--new { background: var(--accent, #2f62e8); }
.menu-count-badges__item:active { opacity: .8; }
.menu-count-badges__item:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }''',
        note="Counts sit in quiet grey pills; only the one that needs attention takes the accent. Rows without a count keep the same height so the list does not jitter when counts appear.",
    ),
    # ----------------------------------------------------------------- Icon
    dict(
        id="leading-icons",
        name="Leading icons",
        family="Icon",
        tags=["icons", "actions", "file"],
        html=menu("leading-icons", [
            item("leading-icons", "Rename", pre=ico("leading-icons", _PENCIL)),
            item("leading-icons", "Duplicate", pre=ico("leading-icons", _COPY)),
            item("leading-icons", "Move to…", pre=ico("leading-icons", _FOLDER)),
            item("leading-icons", "Delete", "danger", pre=ico("leading-icons", _TRASH)),
        ], "File"),
        css='''.menu-leading-icons { box-sizing: border-box; display: grid; gap: 2px; width: 220px; padding: 6px; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg, #fff); box-shadow: 0 10px 30px -12px rgba(0, 0, 0, .25); }
.menu-leading-icons__item { display: flex; align-items: center; gap: 10px; height: 32px; padding: 0 10px; border: 0; border-radius: 6px; background: none; color: var(--fg, #111318); font: inherit; font-size: 14px; line-height: 1; text-align: left; white-space: nowrap; cursor: pointer; transition: background-color .12s; }
.menu-leading-icons__icon { flex: 0 0 auto; color: var(--muted, #6b7280); transition: color .12s; }
.menu-leading-icons__item:hover { background: var(--bg-2, #f4f5f7); }
.menu-leading-icons__item:hover .menu-leading-icons__icon { color: var(--fg, #111318); }
.menu-leading-icons__item--danger { color: var(--danger, #d92d20); }
.menu-leading-icons__item--danger .menu-leading-icons__icon { color: inherit; }
.menu-leading-icons__item:active { opacity: .8; }
.menu-leading-icons__item:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }''',
        note="Icons are muted until hover so labels lead the scan; 16px at 10px gap keeps the label column aligned even when an item has no icon.",
    ),
    dict(
        id="account-header",
        name="Account header",
        family="Icon",
        tags=["account", "avatar", "user"],
        html=menu("account-header", [
            '<div class="menu-account-header__who"><span class="menu-account-header__avatar" aria-hidden="true">AK</span><span class="menu-account-header__id"><span class="menu-account-header__name">Asha Kapoor</span><span class="menu-account-header__mail">asha@northwind.co</span></span></div>',
            sep("account-header"),
            item("account-header", "Your profile"), item("account-header", "Preferences"), item("account-header", "Sign out"),
        ], "Account"),
        css='''.menu-account-header { box-sizing: border-box; display: grid; gap: 1px; width: 240px; padding: 6px; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #fff); box-shadow: 0 10px 30px -12px rgba(0, 0, 0, .25); }
.menu-account-header__who { display: flex; align-items: center; gap: 10px; padding: 2px 6px 4px; }
.menu-account-header__avatar { display: grid; place-items: center; width: 32px; height: 32px; border-radius: 50%; background: var(--accent, #2f62e8); color: var(--on-accent, #fff); font-size: 12px; font-weight: 600; letter-spacing: .02em; }
.menu-account-header__id { display: grid; gap: 2px; min-width: 0; }
.menu-account-header__name { font-size: 13px; font-weight: 600; line-height: 1.1; color: var(--fg, #111318); }
.menu-account-header__mail { font-size: 12px; line-height: 1.1; color: var(--muted, #6b7280); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.menu-account-header__sep { height: 1px; margin: 2px -6px 3px; background: var(--line, #e5e7eb); }
.menu-account-header__item { display: flex; align-items: center; height: 28px; padding: 0 8px; border: 0; border-radius: 6px; background: none; color: var(--fg, #111318); font: inherit; font-size: 13px; line-height: 1; text-align: left; white-space: nowrap; cursor: pointer; transition: background-color .12s; }
.menu-account-header__item:hover { background: var(--bg-2, #f4f5f7); }
.menu-account-header__item:active { opacity: .8; }
.menu-account-header__item:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }''',
        note="The header is not a menuitem: it is static identity, so it is a plain div outside the tab order. The email truncates with an ellipsis rather than widening the panel.",
    ),
    dict(
        id="workspace-check",
        name="Workspace check",
        family="Icon",
        tags=["switcher", "check", "selected"],
        html=menu("workspace-check", [
            item("workspace-check", "Northwind Design", attrs=' aria-checked="true"', role="menuitemradio", post=ico("workspace-check", _CHECK, "check")),
            item("workspace-check", "Acme Platform", attrs=' aria-checked="false"', role="menuitemradio", post=ico("workspace-check", _CHECK, "check")),
            item("workspace-check", "Personal", attrs=' aria-checked="false"', role="menuitemradio", post=ico("workspace-check", _CHECK, "check")),
            sep("workspace-check"), item("workspace-check", "Create workspace…", "new"),
        ], "Switch workspace"),
        css='''.menu-workspace-check { box-sizing: border-box; display: grid; gap: 1px; width: 230px; padding: 6px; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg, #fff); box-shadow: 0 10px 30px -12px rgba(0, 0, 0, .25); }
.menu-workspace-check__item { display: flex; align-items: center; justify-content: space-between; gap: 12px; height: 30px; padding: 0 8px 0 10px; border: 0; border-radius: 6px; background: none; color: var(--fg, #111318); font: inherit; font-size: 13px; line-height: 1; text-align: left; white-space: nowrap; cursor: pointer; transition: background-color .12s; }
.menu-workspace-check__check { flex: 0 0 auto; color: var(--accent, #2f62e8); opacity: 0; transform: scale(.8); transition: opacity .15s, transform .15s; }
.menu-workspace-check__item[aria-checked="true"] { font-weight: 600; }
.menu-workspace-check__item[aria-checked="true"] .menu-workspace-check__check { opacity: 1; transform: scale(1); }
.menu-workspace-check__sep { height: 1px; margin: 3px -6px; background: var(--line, #e5e7eb); }
.menu-workspace-check__item--new { color: var(--muted, #6b7280); }
.menu-workspace-check__item:hover { background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); }
.menu-workspace-check__item:active { opacity: .8; }
.menu-workspace-check__item:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }
@media (prefers-reduced-motion: reduce) { .menu-workspace-check__check { transition: none; } }''',
        note="One-of-many selection with a trailing check: menuitemradio plus aria-checked. The check is always in the DOM and only fades in, so the layout never shifts when the choice changes.",
    ),
    # -------------------------------------------------------------- Grouped
    dict(
        id="group-labels",
        name="Group labels",
        family="Grouped",
        tags=["groups", "labels", "separator"],
        html=menu("group-labels", [
            '<div class="menu-group-labels__label" role="presentation">Edit</div>',
            item("group-labels", "Rename"), item("group-labels", "Duplicate"),
            sep("group-labels"),
            '<div class="menu-group-labels__label" role="presentation">Danger zone</div>',
            item("group-labels", "Delete permanently", "danger"),
        ], "Item"),
        css='''.menu-group-labels { box-sizing: border-box; display: grid; width: 220px; padding: 4px; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg, #fff); box-shadow: 0 10px 30px -12px rgba(0, 0, 0, .25); }
.menu-group-labels__label { padding: 6px 10px 4px; color: var(--muted, #6b7280); font-size: 11px; font-weight: 600; letter-spacing: .06em; text-transform: uppercase; line-height: 1; }
.menu-group-labels__item { display: flex; align-items: center; height: 28px; padding: 0 10px; border: 0; border-radius: 6px; background: none; color: var(--fg, #111318); font: inherit; font-size: 13px; line-height: 1; text-align: left; white-space: nowrap; cursor: pointer; transition: background-color .12s; }
.menu-group-labels__sep { height: 1px; margin: 4px -4px; background: var(--line, #e5e7eb); }
.menu-group-labels__item--danger { color: var(--danger, #d92d20); }
.menu-group-labels__item:hover { background: var(--bg-2, #f4f5f7); }
.menu-group-labels__item--danger:hover { background: color-mix(in srgb, var(--danger, #d92d20) 10%, var(--bg, #fff)); }
.menu-group-labels__item:active { opacity: .8; }
.menu-group-labels__item:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }''',
        note="Labels are uppercase 11px with wide tracking so they never compete with items. Use a label only when the group name adds meaning; a separator alone is often enough.",
    ),
    dict(
        id="checkable-items",
        name="Checkable items",
        family="Grouped",
        tags=["checkbox", "toggle", "view"],
        html=menu("checkable-items", [
            item("checkable-items", "Show line numbers", attrs=' aria-checked="true"', role="menuitemcheckbox"),
            item("checkable-items", "Wrap long lines", attrs=' aria-checked="false"', role="menuitemcheckbox"),
            item("checkable-items", "Show minimap", attrs=' aria-checked="true"', role="menuitemcheckbox"),
            item("checkable-items", "Highlight changes", attrs=' aria-checked="false"', role="menuitemcheckbox"),
        ], "View"),
        css='''.menu-checkable-items { box-sizing: border-box; display: grid; gap: 1px; width: 230px; padding: 6px; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg, #fff); box-shadow: 0 10px 30px -12px rgba(0, 0, 0, .25); }
.menu-checkable-items__item { position: relative; display: flex; align-items: center; height: 30px; padding: 0 10px 0 34px; border: 0; border-radius: 6px; background: none; color: var(--fg, #111318); font: inherit; font-size: 13px; line-height: 1; text-align: left; white-space: nowrap; cursor: pointer; transition: background-color .12s; }
.menu-checkable-items__item::before { content: ""; position: absolute; left: 10px; top: 50%; width: 14px; height: 14px; margin-top: -8px; border: 1.5px solid var(--muted, #6b7280); border-radius: 4px; background: var(--bg, #fff); transition: background-color .12s, border-color .12s; }
.menu-checkable-items__item::after { content: ""; position: absolute; left: 15px; top: 50%; width: 5px; height: 9px; margin-top: -7px; border: solid var(--on-accent, #fff); border-width: 0 2px 2px 0; transform: rotate(45deg); opacity: 0; }
.menu-checkable-items__item[aria-checked="true"]::before { background: var(--accent, #2f62e8); border-color: var(--accent, #2f62e8); }
.menu-checkable-items__item[aria-checked="true"]::after { opacity: 1; }
.menu-checkable-items__item:hover { background: var(--bg-2, #f4f5f7); }
.menu-checkable-items__item:active { opacity: .8; }
.menu-checkable-items__item:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }''',
        note="The box is drawn with ::before and the tick with ::after, both driven by aria-checked, so the state lives in one attribute that assistive tech also reads.",
    ),
    dict(
        id="radio-sort",
        name="Radio sort",
        family="Grouped",
        tags=["radio", "sort", "one-of"],
        html=menu("radio-sort", [
            '<div class="menu-radio-sort__label" role="presentation">Sort by</div>',
            item("radio-sort", "Name", attrs=' aria-checked="false"', role="menuitemradio"),
            item("radio-sort", "Date modified", attrs=' aria-checked="true"', role="menuitemradio"),
            item("radio-sort", "File size", attrs=' aria-checked="false"', role="menuitemradio"),
        ], "Sort"),
        css='''.menu-radio-sort { box-sizing: border-box; display: grid; gap: 1px; width: 210px; padding: 4px; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg, #fff); box-shadow: 0 10px 30px -12px rgba(0, 0, 0, .25); }
.menu-radio-sort__label { padding: 8px 10px 6px; color: var(--muted, #6b7280); font-size: 12px; font-weight: 500; line-height: 1; }
.menu-radio-sort__item { position: relative; display: flex; align-items: center; height: 30px; padding: 0 10px 0 32px; border: 0; border-radius: 6px; background: none; color: var(--fg, #111318); font: inherit; font-size: 13px; line-height: 1; text-align: left; white-space: nowrap; cursor: pointer; transition: background-color .12s; }
.menu-radio-sort__item::before { content: ""; position: absolute; left: 10px; top: 50%; width: 14px; height: 14px; margin-top: -8px; border: 1.5px solid var(--muted, #6b7280); border-radius: 50%; transition: border-color .12s; }
.menu-radio-sort__item::after { content: ""; position: absolute; left: 14px; top: 50%; width: 8px; height: 8px; margin-top: -4px; border-radius: 50%; background: var(--accent, #2f62e8); transform: scale(0); transition: transform .15s; }
.menu-radio-sort__item[aria-checked="true"]::before { border-color: var(--accent, #2f62e8); }
.menu-radio-sort__item[aria-checked="true"]::after { transform: scale(1); }
.menu-radio-sort__item:hover { background: var(--bg-2, #f4f5f7); }
.menu-radio-sort__item:hover::before { border-color: var(--fg, #111318); }
.menu-radio-sort__item:active { opacity: .8; }
.menu-radio-sort__item:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }
@media (prefers-reduced-motion: reduce) { .menu-radio-sort__item::after { transition: none; } }''',
        note="Radio dots instead of a trailing check when the group is small and labelled: the dot column shows at a glance that exactly one option is on.",
    ),
    dict(
        id="sheet-blocks",
        name="Sheet blocks",
        family="Grouped",
        tags=["ios", "sheet", "mobile", "rounded"],
        html=menu("sheet-blocks", [
            '<div class="menu-sheet-blocks__block">', item("sheet-blocks", "Copy link"), item("sheet-blocks", "Share…"), item("sheet-blocks", "Delete", "danger"), "</div>",
            '<div class="menu-sheet-blocks__block">', item("sheet-blocks", "Cancel", "cancel"), "</div>",
        ], "Post actions"),
        css='''.menu-sheet-blocks { display: grid; gap: 8px; width: 240px; }
.menu-sheet-blocks__block { display: grid; overflow: hidden; border-radius: 14px; background: var(--bg-2, #f4f5f7); box-shadow: 0 1px 0 var(--line, #e5e7eb) inset, 0 8px 24px -12px rgba(0, 0, 0, .3); }
.menu-sheet-blocks__item { display: flex; align-items: center; justify-content: center; height: 34px; border: 0; background: none; color: var(--accent, #2f62e8); font: inherit; font-size: 14px; line-height: 1; white-space: nowrap; cursor: pointer; transition: background-color .1s; }
.menu-sheet-blocks__item + .menu-sheet-blocks__item { border-top: 1px solid var(--line, #e5e7eb); }
.menu-sheet-blocks__item--danger { color: var(--danger, #d92d20); }
.menu-sheet-blocks__item--cancel { font-weight: 600; }
.menu-sheet-blocks__item:hover { background: color-mix(in srgb, var(--fg, #111318) 6%, var(--bg-2, #f4f5f7)); }
.menu-sheet-blocks__item:active { background: color-mix(in srgb, var(--fg, #111318) 12%, var(--bg-2, #f4f5f7)); }
.menu-sheet-blocks__item:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -3px; border-radius: 12px; }''',
        note="Action-sheet pattern: centred labels, hairline dividers inside a 14px block, Cancel in its own block. Heights are 34px here to fit the card; use 44px on touch screens.",
    ),
    # -------------------------------------------------------------- Context
    dict(
        id="context-compact",
        name="Context compact",
        family="Context",
        tags=["context", "right-click", "small"],
        html=menu("context-compact", [
            item("context-compact", "Back", post='<kbd class="menu-context-compact__kbd">⌘[</kbd>'),
            item("context-compact", "Forward", post='<kbd class="menu-context-compact__kbd">⌘]</kbd>'),
            item("context-compact", "Reload", post='<kbd class="menu-context-compact__kbd">⌘R</kbd>'),
            sep("context-compact"), item("context-compact", "Inspect element"),
        ], "Page"),
        css='''.menu-context-compact { box-sizing: border-box; display: grid; width: 190px; padding: 4px; border: 1px solid var(--line, #e5e7eb); border-radius: 6px; background: var(--bg, #fff); box-shadow: 0 2px 8px -2px rgba(0, 0, 0, .18); }
.menu-context-compact__item { display: flex; align-items: center; justify-content: space-between; gap: 12px; height: 26px; padding: 0 8px; border: 0; border-radius: 3px; background: none; color: var(--fg, #111318); font: inherit; font-size: 13px; line-height: 1; text-align: left; white-space: nowrap; cursor: default; transition: none; }
.menu-context-compact__kbd { font: inherit; font-size: 11px; color: var(--muted, #6b7280); }
.menu-context-compact__sep { height: 1px; margin: 4px 0; background: var(--line, #e5e7eb); }
.menu-context-compact__item:hover { background: var(--accent, #2f62e8); color: var(--on-accent, #fff); }
.menu-context-compact__item:hover .menu-context-compact__kbd { color: inherit; }
.menu-context-compact__item:active { filter: brightness(.92); }
.menu-context-compact__item:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }''',
        note="Native-feeling context menu: 26px rows, tight radius, a short shadow, and an accent highlight with no transition (OS menus move instantly). cursor stays default, as in the OS.",
    ),
    dict(
        id="dark-glass",
        name="Dark glass",
        family="Context",
        tags=["dark", "glass", "blur"],
        html=menu("dark-glass", [item("dark-glass", t) for t in ("Add to playlist", "Go to artist", "Share", "Remove from queue")], "Track"),
        css='''.menu-dark-glass { box-sizing: border-box; display: grid; gap: 2px; width: 220px; padding: 6px; border: 1px solid rgba(255, 255, 255, .12); border-radius: 12px; background: rgba(20, 22, 28, .86); -webkit-backdrop-filter: blur(16px) saturate(1.4); backdrop-filter: blur(16px) saturate(1.4); box-shadow: 0 16px 40px -16px rgba(0, 0, 0, .6), inset 0 1px 0 rgba(255, 255, 255, .08); }
.menu-dark-glass__item { display: flex; align-items: center; height: 32px; padding: 0 10px; border: 0; border-radius: 7px; background: none; color: #e6e8ee; font: inherit; font-size: 14px; line-height: 1; text-align: left; white-space: nowrap; cursor: pointer; transition: background-color .12s, color .12s; }
.menu-dark-glass__item:hover { background: rgba(255, 255, 255, .1); color: #fff; }
.menu-dark-glass__item:active { background: rgba(255, 255, 255, .16); }
.menu-dark-glass__item:focus-visible { outline: 2px solid #8fb0ff; outline-offset: -2px; }''',
        note="Hard-coded dark surface so it reads the same on both canvases; the blur only shows over busy content (album art, maps). Text #e6e8ee on the panel is about 13:1.",
    ),
    dict(
        id="brutalist-shadow",
        name="Brutalist shadow",
        family="Context",
        tags=["brutalist", "mono", "hard-shadow"],
        html=menu("brutalist-shadow", [item("brutalist-shadow", t) for t in ("Open", "Rename", "Export", "Delete")], "File"),
        css='''.menu-brutalist-shadow { box-sizing: border-box; display: grid; width: 200px; border: 2px solid #111; background: #fffdf5; color: #111; box-shadow: 5px 5px 0 #111; font-family: ui-monospace, "SF Mono", Menlo, monospace; }
.menu-brutalist-shadow__item { display: flex; align-items: center; height: 32px; padding: 0 12px; border: 0; background: none; color: inherit; font: inherit; font-size: 12px; font-weight: 600; letter-spacing: .08em; text-transform: uppercase; line-height: 1; text-align: left; white-space: nowrap; cursor: pointer; transition: none; }
.menu-brutalist-shadow__item + .menu-brutalist-shadow__item { border-top: 2px solid #111; }
.menu-brutalist-shadow__item:hover { background: #111; color: #fffdf5; }
.menu-brutalist-shadow__item:active { background: #ffd23f; color: #111; }
.menu-brutalist-shadow__item:focus-visible { outline: 2px solid #2f62e8; outline-offset: -4px; }''',
        note="Its own cream panel and 2px rules, so the dark canvas does not matter. Hover is a full inversion with no transition; active flashes the one accent colour.",
    ),
    # -------------------------------------------------------------- Command
    dict(
        id="command-palette",
        name="Command palette",
        family="Command",
        tags=["command", "search", "kbd"],
        wide=True,
        html=menu("command-palette", [
            f'<label class="menu-command-palette__search">{ico("command-palette", _SEARCH, "search-icon")}<input class="menu-command-palette__input" type="search" placeholder="Type a command or search…" aria-label="Search commands"></label>',
            item("command-palette", "Create new issue", "active", post='<kbd class="menu-command-palette__kbd">C</kbd>'),
            item("command-palette", "Go to inbox", post='<kbd class="menu-command-palette__kbd">G I</kbd>'),
            item("command-palette", "Toggle dark mode", post='<kbd class="menu-command-palette__kbd">⌘⇧L</kbd>'),
        ], "Commands"),
        css='''.menu-command-palette { box-sizing: border-box; display: grid; gap: 1px; width: 420px; max-width: 100%; padding: 0 6px 6px; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #fff); box-shadow: 0 20px 50px -20px rgba(0, 0, 0, .35); }
.menu-command-palette__search { display: flex; align-items: center; gap: 10px; height: 38px; margin: 0 -6px 6px; padding: 0 14px; border-bottom: 1px solid var(--line, #e5e7eb); color: var(--muted, #6b7280); }
.menu-command-palette__input { flex: 1; min-width: 0; border: 0; background: none; color: var(--fg, #111318); font: inherit; font-size: 14px; outline: none; }
.menu-command-palette__input::placeholder { color: var(--muted, #6b7280); }
.menu-command-palette__search:focus-within { color: var(--fg, #111318); }
.menu-command-palette__item { display: flex; align-items: center; justify-content: space-between; gap: 16px; height: 30px; padding: 0 10px; border: 0; border-radius: 7px; background: none; color: var(--fg, #111318); font: inherit; font-size: 14px; line-height: 1; text-align: left; white-space: nowrap; cursor: pointer; transition: background-color .1s; }
.menu-command-palette__kbd { padding: 2px 6px; border: 1px solid var(--line, #e5e7eb); border-radius: 4px; background: var(--bg-2, #f4f5f7); color: var(--muted, #6b7280); font-family: ui-monospace, "SF Mono", Menlo, monospace; font-size: 11px; }
.menu-command-palette__item--active, .menu-command-palette__item:hover { background: var(--bg-2, #f4f5f7); }
.menu-command-palette__item:active { opacity: .8; }
.menu-command-palette__item:focus-visible, .menu-command-palette__input:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; border-radius: 6px; }''',
        note="The input has no own ring; the wrapper changes colour on focus-within and the input's own focus-visible rule is kept for keyboard users. The --active modifier marks the keyboard-highlighted row.",
    ),
    dict(
        id="slash-commands",
        name="Slash commands",
        family="Command",
        tags=["slash", "chat", "mono"],
        html=menu("slash-commands", [
            item("slash-commands", '<code class="menu-slash-commands__cmd">/remind</code><span class="menu-slash-commands__desc">Set a reminder for a message</span>', "active"),
            item("slash-commands", '<code class="menu-slash-commands__cmd">/poll</code><span class="menu-slash-commands__desc">Ask the channel a question</span>'),
            item("slash-commands", '<code class="menu-slash-commands__cmd">/status</code><span class="menu-slash-commands__desc">Update your status</span>'),
        ], "Slash commands"),
        css='''.menu-slash-commands { box-sizing: border-box; display: grid; gap: 1px; width: 250px; padding: 4px; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg, #fff); box-shadow: 0 -8px 30px -12px rgba(0, 0, 0, .25); }
.menu-slash-commands__item { display: grid; grid-template-columns: 72px 1fr; align-items: center; gap: 10px; height: 36px; padding: 0 8px; border: 0; border-radius: 6px; background: none; color: var(--fg, #111318); font: inherit; text-align: left; white-space: nowrap; cursor: pointer; transition: background-color .1s; }
.menu-slash-commands__cmd { font-family: ui-monospace, "SF Mono", Menlo, monospace; font-size: 13px; font-weight: 600; color: var(--accent, #2f62e8); }
.menu-slash-commands__desc { font-size: 12px; color: var(--muted, #6b7280); overflow: hidden; text-overflow: ellipsis; }
.menu-slash-commands__item--active, .menu-slash-commands__item:hover { background: var(--bg-2, #f4f5f7); }
.menu-slash-commands__item:hover .menu-slash-commands__desc { color: var(--fg, #111318); }
.menu-slash-commands__item:active { opacity: .8; }
.menu-slash-commands__item:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }''',
        note="Opens upward from a composer, so the shadow is cast upward. A fixed 72px command column keeps descriptions aligned however long the command is.",
    ),
    dict(
        id="assignee-picker",
        name="Assignee picker",
        family="Command",
        tags=["people", "filter", "avatar"],
        html=menu("assignee-picker", [
            '<label class="menu-assignee-picker__search"><input class="menu-assignee-picker__input" type="search" placeholder="Assign to…" aria-label="Filter people"></label>',
            item("assignee-picker", "Mei Lindqvist", attrs=' aria-checked="true"', role="menuitemradio", pre='<span class="menu-assignee-picker__avatar" aria-hidden="true">ML</span>', post=ico("assignee-picker", _CHECK, "check")),
            item("assignee-picker", "Tomás Herrera", attrs=' aria-checked="false"', role="menuitemradio", pre='<span class="menu-assignee-picker__avatar menu-assignee-picker__avatar--b" aria-hidden="true">TH</span>', post=ico("assignee-picker", _CHECK, "check")),
            item("assignee-picker", "Unassigned", attrs=' aria-checked="false"', role="menuitemradio", pre='<span class="menu-assignee-picker__avatar menu-assignee-picker__avatar--none" aria-hidden="true"></span>', post=ico("assignee-picker", _CHECK, "check")),
        ], "Assignee"),
        css='''.menu-assignee-picker { box-sizing: border-box; display: grid; gap: 1px; width: 240px; padding: 6px; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg, #fff); box-shadow: 0 10px 30px -12px rgba(0, 0, 0, .25); }
.menu-assignee-picker__search { display: block; margin-bottom: 4px; }
.menu-assignee-picker__input { box-sizing: border-box; width: 100%; height: 30px; padding: 0 8px; border: 1px solid var(--line, #e5e7eb); border-radius: 6px; background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); font: inherit; font-size: 13px; transition: border-color .15s; }
.menu-assignee-picker__input::placeholder { color: var(--muted, #6b7280); }
.menu-assignee-picker__item { display: flex; align-items: center; gap: 8px; height: 30px; padding: 0 6px; border: 0; border-radius: 6px; background: none; color: var(--fg, #111318); font: inherit; font-size: 13px; line-height: 1; text-align: left; white-space: nowrap; cursor: pointer; transition: background-color .12s; }
.menu-assignee-picker__avatar { display: grid; place-items: center; width: 20px; height: 20px; border-radius: 50%; background: #c7d7fe; color: #1e3a8a; font-size: 9px; font-weight: 700; letter-spacing: .02em; }
.menu-assignee-picker__avatar--b { background: #fde7c3; color: #7a3e00; }
.menu-assignee-picker__avatar--none { border: 1.5px dashed var(--muted, #6b7280); background: none; }
.menu-assignee-picker__check { flex: 0 0 auto; margin-left: auto; color: var(--accent, #2f62e8); opacity: 0; }
.menu-assignee-picker__item[aria-checked="true"] .menu-assignee-picker__check { opacity: 1; }
.menu-assignee-picker__item:hover { background: var(--bg-2, #f4f5f7); }
.menu-assignee-picker__item:active { opacity: .8; }
.menu-assignee-picker__item:focus-visible, .menu-assignee-picker__input:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }''',
        note="A filter field inside the panel for lists longer than seven or so. 'Unassigned' gets a dashed empty avatar so the option is scannable in the same column as people.",
    ),
]
