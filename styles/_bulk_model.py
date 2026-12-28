"""Bulk action bars, covered end to end: one anatomy, six looks, inline or floating, three sizes, the states a bulk
action goes through and the edge cases real selections hit. Rendered by render() here and, in the browser, by
src/assets/js/render-bulk.js (a line-for-line port; tools/check.py compares the two).

Anatomy:  <div class="bulk-{look}[ --floating][ --s|--l][ --all]" role="group" aria-label="Bulk actions" [dir]>
            <p __count role="status">12 selected</p>
            [<button __all>Select all 2,481 invoices</button>]
            <div __actions>
              <button __action>[svg]Export</button> … [<button __action __more>More</button>]
              [<span __sep></span><button __action __danger>Delete</button>]
            </div>
            [<span __why id>3 paid invoices can't be archived</span>]
            [<button __clear aria-label="Clear selection">✕</button>]
          </div>
Plain HTML and CSS. The table's script shows the bar when rows are selected, updates the count (announced by the
status role), runs the actions and returns focus to the table when the selection is cleared.
"""
import html as _h
import re as _re

SVG = '<svg class="{cls}" aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {"export": '<path d="M12 4v11"/><path d="m7 10 5 5 5-5"/><path d="M5 20h14"/>',
         "assign": '<circle cx="9" cy="8" r="4"/><path d="M2 21a7 7 0 0 1 14 0"/><path d="M19 8v6M16 11h6"/>',
         "archive": '<rect x="3" y="4" width="18" height="5" rx="1"/><path d="M5 9v10a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1V9"/><path d="M10 13h4"/>',
         "more": '<path d="m6 9 6 6 6-6"/>',
         "delete": '<path d="M4 7h16"/><path d="M10 11v6M14 11v6"/><path d="M6 7l1 13h10l1-13M9 7V4h6v3"/>',
         "x": '<path d="M17 7 7 17M7 7l10 10"/>'}

# ------------------------------------------------------------------ looks (the skin over the anatomy)
LOOKS = [
    dict(id="soft", name="Soft", family="Tinted", rules=[
        ".{c} { --_muted: color-mix(in srgb, var(--muted, #666e7b) 80%, var(--fg, #111318)); border: 1px solid color-mix(in srgb, var(--accent, #2f62e8) 30%, var(--line, #e5e7eb)); background: color-mix(in srgb, var(--accent, #2f62e8) 8%, var(--bg, #fff)); }"],
     note="The reference bar: a light tint of the accent, the same colour as the selected rows, so the bar reads as part of the selection."),
    dict(id="neutral", name="Neutral", family="Neutral", rules=[
        ".{c} { border: 1px solid var(--line, #e5e7eb); background: var(--bg, #fff); box-shadow: 0 1px 2px rgba(16, 24, 40, .06); }"],
     note="A plain bordered strip: calm enough for tables that already use the accent for links and status."),
    dict(id="dark", name="Dark", family="Dark", rules=[
        ".{c} { --_fg: #e6e8ee; --_muted: #a4abb7; --_btn: transparent; --_line: rgba(255, 255, 255, .2); --_hover: rgba(255, 255, 255, .1); --_danger: #fda29b; --_link: #a9bfff; background: #1b1d23; color: var(--_fg); box-shadow: 0 0 0 1px rgba(255, 255, 255, .08), 0 16px 40px -12px rgba(0, 0, 0, .45); }"],
     note="Always dark, so it floats over any table in either theme: the classic floating selection bar."),
    dict(id="accent", name="Accent", family="Bold", rules=[
        ".{c} { --_fg: #fff; --_muted: #fff; --_btn: transparent; --_line: rgba(255, 255, 255, .5); --_hover: rgba(0, 0, 0, .2); --_link: #fff; --_ring: #fff; background: #2f62e8; color: #fff; }",
        ".{c}__danger { border-color: #fff; background: #fff; color: #b42318; }",
        ".{c}__danger:hover:not(:disabled) { background: #fee4e2; }"],
     note="A solid accent bar with white text (5.2:1); the colours are fixed, so it stays loud in dark mode too."),
    dict(id="minimal", name="Minimal", family="Minimal", rules=[
        ".{c} { --_line: transparent; --_btn: transparent; padding-inline: 0; border-block: 1px solid var(--line, #e5e7eb); border-radius: 0; }"],
     note="No box: the count and text buttons between two hairlines, for dense screens where a panel would be too heavy."),
    dict(id="brutalist", name="Brutalist", family="Playful", rules=[
        '.{c} { --_fg: var(--fg, #111318); --_muted: color-mix(in srgb, var(--fg, #111318) 60%, #84818b); --_btn: var(--bg, #ffffff); --_line: var(--fg, #111318); --_hover: #fde68a; --_danger: var(--danger, #b42318); --_link: var(--fg, #111318); border: 2px solid var(--fg, #111318); border-radius: 0; background: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); color: var(--fg, #111318); box-shadow: 4px 4px 0 var(--fg, #111318); font-family: ui-monospace, "SF Mono", Menlo, monospace; }',
        ".{c} :is(.{c}__action, .{c}__clear) { border-width: 2px; border-radius: 0; }",
        ".{c}__all { text-decoration: underline; }",
        ".{c}__all:hover, .{c}__action:not(.{c}__danger):hover:not(:disabled), .{c}__clear:hover { color: #111318; }"],
     note="A cream bar with 2px frames and a hard shadow; its own colours in light mode and the page's in dark mode."),
]
FAMILIES = ["Tinted", "Neutral", "Dark", "Bold", "Minimal", "Playful"]


def look_css(L):
    c = f"bulk-{L['id']}"
    ring = "outline: 2px solid var(--_ring); outline-offset: 2px;"
    lines = [
        f".{c} {{ --_k: var(--density, 1); --_fk: 1; --_r: 8px; --_fg: var(--fg, #111318); --_muted: var(--muted, #666e7b); --_btn: var(--bg, #fff); --_line: var(--line, #e5e7eb); --_hover: color-mix(in srgb, var(--fg, #111318) 7%, transparent); --_danger: color-mix(in srgb, #d92d20 75%, var(--fg, #111318)); --_link: color-mix(in srgb, var(--accent, #2f62e8) 82%, var(--fg, #111318)); --_ring: var(--accent, #2f62e8); display: flex; flex-wrap: wrap; align-items: center; gap: 8px 12px; box-sizing: border-box; width: 100%; padding: calc(10px * var(--_k)) calc(12px * var(--_k)) calc(10px * var(--_k)) calc(16px * var(--_k)); border-radius: 14px; color: var(--_fg); font-size: calc(14px * var(--_fk)); line-height: 1.4; }}",
        f".{c}__count {{ margin: 0; font-weight: 650; letter-spacing: -.01em; font-variant-numeric: tabular-nums; white-space: nowrap; }}",
        f".{c}__all {{ box-sizing: border-box; min-height: calc(32px * var(--_k)); padding: 0 8px; border: 0; border-radius: 8px; background: none; color: var(--_link); font: inherit; font-weight: 500; cursor: pointer; }}",
        f".{c}__all:hover {{ background: var(--_hover); }}",
        f".{c}__actions {{ display: flex; flex-wrap: wrap; align-items: center; gap: 8px; min-width: 0; }}",
        f".{c}__action {{ display: inline-flex; align-items: center; gap: 6px; box-sizing: border-box; height: calc(32px * var(--_k)); padding: 0 calc(10px * var(--_k)); border: 1px solid var(--_line); border-radius: var(--_r); background: var(--_btn); color: var(--_fg); font: inherit; font-size: calc(13px * var(--_fk)); font-weight: 500; white-space: nowrap; cursor: pointer; transition: background-color .15s, transform .15s; }}",
        f".{c}__action:hover:not(:disabled) {{ background: var(--_hover); }}",
        f".{c}__action:active:not(:disabled) {{ transform: translateY(1px); }}",
        f".{c}__action:focus-visible {{ {ring} }}",
        f".{c}__action:disabled {{ cursor: progress; opacity: .75; }}",
        f'.{c}__action[aria-disabled="true"] {{ opacity: .55; cursor: not-allowed; }}',
        f".{c}__icon {{ flex: none; width: 16px; height: 16px; }}",
        f".{c}__danger {{ color: var(--_danger); }}",
        f".{c}__danger:hover:not(:disabled) {{ background: color-mix(in srgb, #d92d20 12%, transparent); }}",
        f".{c}__sep {{ width: 1px; height: 20px; margin-inline: 4px; background: var(--_line); }}",
        f".{c}__why {{ flex-basis: 100%; color: var(--_muted); font-size: calc(12.5px * var(--_fk)); }}",
        f".{c}__clear {{ display: grid; flex: none; place-items: center; width: calc(32px * var(--_k)); height: calc(32px * var(--_k)); margin-inline-start: auto; padding: 0; border: 1px solid transparent; border-radius: var(--_r); background: none; color: var(--_muted); cursor: pointer; }}",
        f".{c}__clear:hover {{ background: var(--_hover); color: var(--_fg); }}",
        f".{c} :is(.{c}__all, .{c}__clear):focus-visible {{ {ring} }}",
        f".{c}__spin {{ width: 12px; height: 12px; box-sizing: border-box; border: 2px solid currentColor; border-inline-end-color: transparent; border-radius: 50%; animation: {c}-spin .7s linear infinite; }}",
        f"@keyframes {c}-spin {{ to {{ transform: rotate(1turn); }} }}",
        f".{c}--floating {{ position: sticky; bottom: 16px; z-index: 2; width: fit-content; max-width: 100%; margin-inline: auto; border-radius: 16px; box-shadow: 0 12px 32px -12px rgba(16, 24, 40, .35); }}",
        f".{c}--s {{ --_k: calc(.88 * var(--density, 1)); --_fk: .93; }}",
        f".{c}--l {{ --_k: calc(1.375 * var(--density, 1)); --_fk: 1.07; }}",
    ]
    lines += [x.replace("{c}", c) for x in L["rules"]]
    lines += [
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__action {{ transition: none; }} .{c}__action:active:not(:disabled) {{ transform: none; }} .{c}__spin {{ animation-duration: 2.4s; }} }}",
        f"@media (forced-colors: active) {{ .{c} {{ border: 1px solid CanvasText; }} .{c} :is(.{c}__action, .{c}__clear) {{ border: 1px solid ButtonText; }} .{c}__sep {{ background: CanvasText; }} .{c} :is(.{c}__action, .{c}__all, .{c}__clear):focus-visible {{ outline-color: Highlight; }} }}",
    ]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
BASE = dict(
    label="Bulk actions", n="12", total="2,481",
    selected="{n} selected", all_selected="All {total} invoices selected", select_all="Select all {total} invoices",
    working="Exporting {n} invoices…", busy_label="Exporting…",
    actions=[["export", "Export"], ["assign", "Assign"], ["archive", "Archive"]],
    more="More", delete="Delete", clear="Clear selection", why="3 paid invoices can't be archived",
)


def _sub(s, m):
    return s.replace("{n}", m["n"]).replace("{total}", m["total"])


def render(look, m, uid="bulk"):
    """HTML for one bar in one state. m is BASE updated with the placement, size, state, content and parts."""
    m = {**BASE, **m}
    c = f"bulk-{look['id']}"
    mods = ""
    if m.get("floating"):
        mods += f" {c}--floating"
    if m.get("size") and m["size"] != "m":
        mods += f" {c}--{m['size']}"
    if m.get("all"):
        mods += f" {c}--all"
    attrs = [f'class="{c}{mods}"', 'role="group"', f'aria-label="{_h.escape(m["label"])}"']
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    out = [f'<div {" ".join(attrs)}>']
    if m.get("busy"):
        count = _sub(m["working"], m)
    elif m.get("all"):
        count = _sub(m["all_selected"], m)
    else:
        count = _sub(m["selected"], m)
    out.append(f'  <p class="{c}__count" role="status">{_h.escape(count)}</p>')
    if m.get("all_on") and not m.get("all"):
        out.append(f'  <button class="{c}__all" type="button">{_h.escape(_sub(m["select_all"], m))}</button>')
    out.append(f'  <div class="{c}__actions">')
    for i, (aid, label) in enumerate(m["actions"]):
        icon = SVG.format(cls=c + "__icon", s=16, p=ICONS[aid]) if m.get("icons") else ""
        if i == 0 and m.get("busy"):
            out.append(f'    <button class="{c}__action" type="button" disabled><span class="{c}__spin" aria-hidden="true"></span>{_h.escape(m["busy_label"])}</button>')
        elif aid == "archive" and m.get("archive_off"):
            why = f' aria-describedby="{uid}-why"' if m.get("why_on") else ""
            out.append(f'    <button class="{c}__action" type="button" aria-disabled="true"{why}>{icon}{_h.escape(label)}</button>')
        else:
            out.append(f'    <button class="{c}__action" type="button">{icon}{_h.escape(label)}</button>')
    if m.get("more_on"):
        out.append(f'    <button class="{c}__action {c}__more" type="button">{_h.escape(m["more"])}{SVG.format(cls=c + "__icon", s=16, p=ICONS["more"])}</button>')
    if m.get("delete_on"):
        icon = SVG.format(cls=c + "__icon", s=16, p=ICONS["delete"]) if m.get("icons") else ""
        out.append(f'    <span class="{c}__sep" aria-hidden="true"></span><button class="{c}__action {c}__danger" type="button">{icon}{_h.escape(m["delete"])}</button>')
    out.append("  </div>")
    if m.get("archive_off") and m.get("why_on"):
        out.append(f'  <span class="{c}__why" id="{uid}-why">{_h.escape(m["why"])}</span>')
    if m.get("clear_on"):
        out.append(f'  <button class="{c}__clear" type="button" aria-label="{_h.escape(m["clear"])}">{SVG.format(cls=c + "__icon", s=16, p=ICONS["x"])}</button>')
    out.append("</div>")
    return "\n".join(out)


def named(html):
    """The bar is a named group, it says how many are selected, and every button says what it does."""
    buttons = _re.findall(r"<button [^>]*>.*?</button>", html)
    return ('role="group" aria-label="' in html and _re.search(r'__count" role="status">[^<]+', html) is not None
            and all('aria-label="' in b.split(">")[0] or _re.sub(r"<[^>]+>", "", b).strip() for b in buttons))


REQUIRED_CSS = ("__count", "__all", "__action", "__danger", "__sep", "__why", "__clear", ":hover", "focus-visible", ":active", ":disabled",
                'aria-disabled="true"', "--floating", "--s ", "--l ", "__spin", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="pressed", name="Pressed", m={}, force="active"),
    dict(id="working", name="Working", m=dict(busy=True)),
    dict(id="all", name="All selected", m=dict(all=True)),
]
PARITY_STATES = ("default", "working", "all")

CONTENT = [
    dict(id="long", name="Long labels", m=dict(n="1,248", total="1,284,903", selected="{n} invoices selected on this page",
         all_selected="All {total} invoices in this view selected", select_all="Select all {total} invoices in this view",
         working="Exporting {n} invoices to CSV…", busy_label="Exporting 1,248 rows…",
         actions=[["export", "Export to CSV"], ["assign", "Assign to account owner"], ["archive", "Archive and hide from reports"]],
         delete="Delete permanently", why="312 paid invoices can't be archived until the quarter closes on 31 March")),
    dict(id="translated", name="Translated (+30%)", m=dict(label="Massenaktionen", total="2.481",
         selected="{n} ausgewählt", all_selected="Alle {total} Rechnungen ausgewählt", select_all="Alle {total} Rechnungen auswählen",
         working="{n} Rechnungen werden exportiert…", busy_label="Wird exportiert…",
         actions=[["export", "Exportieren"], ["assign", "Zuweisen"], ["archive", "Archivieren"]],
         more="Weitere", delete="Löschen", clear="Auswahl aufheben", why="3 bezahlte Rechnungen können nicht archiviert werden")),
    dict(id="rtl", name="Right to left", m=dict(dir="rtl", label="إجراءات جماعية",
         selected="تم تحديد {n}", all_selected="تم تحديد كل الفواتير ({total})", select_all="تحديد كل الفواتير ({total})",
         working="جارٍ تصدير {n} فاتورة…", busy_label="جارٍ التصدير…",
         actions=[["export", "تصدير"], ["assign", "تعيين"], ["archive", "أرشفة"]],
         more="المزيد", delete="حذف", clear="إلغاء التحديد", why="لا يمكن أرشفة 3 فواتير مدفوعة")),
]

CONTROLS = [
    dict(id="placement", name="Placement", default="inline", options=[
        dict(id="inline", name="Above the table", m={}),
        dict(id="floating", name="Floating", m=dict(floating=True))]),
    dict(id="size", name="Size", default="m", options=[
        dict(id="s", name="S", m=dict(size="s")),
        dict(id="m", name="M", m={}),
        dict(id="l", name="L", m=dict(size="l"))]),
]

PARTS = [
    dict(id="icons", name="Icons", m=dict(icons=True), on=True),
    dict(id="all", name="Select all", m=dict(all_on=True), on=True),
    dict(id="more", name="More", m=dict(more_on=True)),
    dict(id="delete", name="Delete", m=dict(delete_on=True), on=True),
    dict(id="clear", name="Clear selection", m=dict(clear_on=True), on=True),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Count and actions", "say what's selected and what to do")
WIDTH_LABEL = "Container width"
ANATOMY_DEMO = dict(icons=True, all_on=True, more_on=True, delete_on=True, clear_on=True)
ANATOMY_BOX = ""
ANATOMY_SIDES = {"__count": "top", "__all": "top", "__action": "bottom", "__more": "bottom", "__danger": "bottom", "__clear": "right"}
ANATOMY_PICK = {}
FORCE_FIRST = ("__action", "__action", ":first-child")   # hover, focus and pressed are shown on the first action


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-bulk.js composes the same way; tools/check.py compares the two."""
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
    """What render-bulk.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
_ON = dict(icons=True, all_on=True, delete_on=True, clear_on=True)
EDGES = [
    dict(id="count-format", title="Counts that format", why="“1248 selected” is hard to read, and “1 selected invoices” is wrong.",
         rule="Format the number for the locale and pick the singular or plural sentence from the count, not by adding an “s”.",
         ms=[dict(_ON, n="1,248"), dict(_ON, n="1", selected="{n} selected")], wide=True),
    dict(id="select-all", title="Select all, across pages", why="Ticking the header checkbox selects one page of 25; people think they have exported all 2,481.",
         rule="After a page is selected, offer “Select all 2,481 invoices”; once chosen, the count says so in words.",
         ms=[dict(_ON), dict(_ON, all=True)], wide=True),
    dict(id="destructive", title="Destructive actions", why="Delete sitting between Export and Assign gets pressed by accident, on hundreds of rows at once.",
         rule="Put Delete last, after a divider, in the danger colour, and confirm it in a dialog that says how many records go.",
         ms=[dict(_ON)], wide=True),
    dict(id="disabled-why", title="Unavailable actions", why="A greyed Archive with no reason makes people deselect rows one by one to find the culprit.",
         rule="Keep it focusable with aria-disabled, and say why in text tied to it with aria-describedby.",
         ms=[dict(_ON, archive_off=True, why_on=True)], wide=True),
    dict(id="many-actions", title="Many actions", why="Eight buttons in a bar wrap onto three lines and push the table down every time a row is ticked.",
         rule="Show the three most used actions and put the rest under More, a menu button.",
         ms=[dict(_ON, more_on=True)], wide=True),
    dict(id="narrow", title="Narrow screens", why="A floating bar wider than a phone covers the rows people are trying to select.",
         rule="Let the actions wrap under the count; keep the labels, and move extra actions under More.",
         ms=[dict(_ON, more_on=True, width="narrow")]),
    dict(id="sticky", title="Never cover the rows", why="A floating bar stuck to the bottom of the screen hides the last rows of the table, which can't then be selected.",
         rule="Stick it 16px above the bottom edge and pad the end of the table by the bar's height.",
         ms=[dict(_ON, floating=True)]),
    dict(id="keyboard", title="Keyboard reach", why="A bar that appears at the bottom of the page is ten Tab stops away from the checkbox that summoned it.",
         rule="Put the bar in the DOM right after the table header (it can still float), so it comes next in Tab order; never move focus into it on select.",
         ms=[dict(_ON)], wide=True),
    dict(id="announce", title="Announcing the selection", why="Ticking a checkbox changes the bar silently; screen reader users don't know it appeared.",
         rule="Make the count a role=\"status\" line, so “12 selected” is read after each change.",
         ms=[dict(_ON)], wide=True),
    dict(id="working", title="While an action runs", why="An export of 2,000 rows with no feedback gets pressed again, and starts a second export.",
         rule="Disable the running action, show a spinner and say what's happening in the count: “Exporting 12 invoices…”.",
         ms=[dict(_ON, busy=True)], wide=True),
    dict(id="clear", title="Clearing the selection", why="An unnamed ✕ reads as “button”, and clearing leaves focus nowhere.",
         rule="Name it “Clear selection”, and return focus to the table's select-all checkbox after it.",
         ms=[dict(_ON)], wide=True),
    dict(id="translation", title="30% longer when translated", why="German action labels run 30–40% longer, and a bar sized for English wraps mid-label.",
         rule="Let whole buttons wrap to a new line; never truncate an action.",
         ms=[dict(CONTENT[1]["m"], **_ON)], wide=True),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the count, the actions and the clear button all mirror.",
         rule="Lay it out with flex and logical properties so it mirrors itself; Clear selection moves to the left end.",
         ms=[dict(CONTENT[2]["m"], **_ON)], wide=True),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove the bar's tint and the ghost buttons' fills, so the actions turn into loose words.",
         rule="Under forced-colors: active give the bar a CanvasText border and every action a ButtonText border.",
         ms=[dict(_ON)], wide=True),
    dict(id="reduced-motion", title="Reduced motion", why="Bars that slide up and spinners that whirl are motion people may have asked not to see.",
         rule="Under prefers-reduced-motion show the bar without sliding, drop the press shift and slow the spinner right down.",
         ms=[dict(_ON, busy=True)], wide=True),
]

SPEC = dict(
    use=["Acting on many rows at once: export, assign, archive.",
         "Saying how many rows are selected, across pages too.",
         "Keeping a destructive bulk action apart from the safe ones."],
    avoid=[("One row's actions", "the row's own menu"),
           ("Actions that don't need a selection", "the page's toolbar"),
           ("Confirming a delete", "a dialog after the button"),
           ("Selecting rows", "the table's checkboxes")],
    anatomy=[("Count", "__count", "Required", "How many are selected, in a role=\"status\" line."),
             ("Select all", "__all", "Optional", "Extends the selection from the page to every match."),
             ("Action", "__action", "Required", "A real button with a verb: Export, Assign, Archive."),
             ("More", "__more", "Optional", "Opens your menu of the less-used actions. The copy ships the button only: when you attach the menu, add aria-haspopup=\"menu\", aria-expanded and aria-controls (menu.js wires one)."),
             ("Delete", "__danger", "Optional", "The destructive action, last and set apart."),
             ("Clear", "__clear", "Optional", "A ✕ named “Clear selection”.")],
    keys=[("Tab", "Select all, each action, More, Delete, then Clear selection; the count is skipped."),
          ("Enter / Space", "Press the focused action; More opens your menu once you attach one."),
          ("Esc", "Wire it in the table: clear the selection and return focus to the table.")],
    sr=[("Selecting a row", "Announced politely: “12 selected.”"),
        ("Select all", "“Select all 2,481 invoices, button.”"),
        ("A running action", "“Exporting 12 invoices…”, then the result."),
        ("An unavailable action", "“Archive, dimmed, button. 3 paid invoices can't be archived.”")],
    responsive=[("Width", "Above the table it spans the table; floating, it fits its content and centres over the rows."),
                ("Narrow screens", "Actions wrap under the count and keep their labels; extra ones go under More."),
                ("Placement", "Floating bars stick 16px above the bottom edge; pad the table so the last row stays reachable."),
                ("Touch", "Size L gives 44px actions and a 44px clear button."),
                ("High contrast", "The bar and every action keep a visible border.")],
    dos=[(dict(icons=True, delete_on=True, actions=[["delete", "Delete"], ["export", "Export"], ["assign", "Assign"]]), "Don't put Delete among the safe actions.",
          dict(icons=True, delete_on=True), "Do set it apart, last."),
         (dict(selected="{n}"), "Don't show a bare number.",
          dict(), "Do say what it counts."),
         (dict(icons=True, archive_off=True), "Don't grey out an action without a reason.",
          dict(icons=True, archive_off=True, why_on=True), "Do say why it's unavailable."),
         (dict(icons=True), "Don't stop at the page.",
          dict(icons=True, all_on=True), "Do offer to select every match.")],
)
