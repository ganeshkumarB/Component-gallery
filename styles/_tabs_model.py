"""Tabs, covered end to end: one tabs anatomy, seven looks, two widths, three sizes, every state (including a
panel that is still loading) and the edge cases real product screens hit. Rendered by render() here and, in the
browser, by src/assets/js/render-tabs.js (a line-for-line port; tools/check.py compares the two).

Anatomy:  <div class="tabs-{look}[ --fill][ --size][ --many]" data-ug="tabs">
            <div __list role="tablist" aria-label>
              <button __tab role="tab" id aria-selected aria-controls [tabindex="-1"] [aria-disabled]>
                [__icon] __label [__count]
              </button> ...
            </div>
            [<p __why>]   why a tab is unavailable, linked to it
            <div __panel role="tabpanel" id aria-labelledby tabindex="0" [hidden]> ... </div> ...
          </div>
The markup is complete before any script runs: ids, aria-controls, one tab in the Tab order and one panel
showing. tabs.js only adds the arrow keys and switches panels on click.
Sizes scale --_h (tab height), --_px (side padding) and --_fs (font size) through --_k and --_fk.
"""
import html as _h
import re as _re

SVG = '<svg{cls} aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {"grid": '<rect x="4" y="4" width="6" height="6" rx="1"/><rect x="14" y="4" width="6" height="6" rx="1"/><rect x="4" y="14" width="6" height="6" rx="1"/><rect x="14" y="14" width="6" height="6" rx="1"/>',
         "pulse": '<path d="M3 12h4l3-7 4 14 3-7h4"/>',
         "users": '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0 1 13 0M16 4.6a3.5 3.5 0 0 1 0 6.8M18 14a6.5 6.5 0 0 1 3.5 6"/>',
         "sliders": '<path d="M4 6h9M17 6h3M4 12h3M11 12h9M4 18h11M19 18h1"/><circle cx="15" cy="6" r="2"/><circle cx="9" cy="12" r="2"/><circle cx="17" cy="18" r="2"/>',
         "file": '<path d="M14 3H6a1 1 0 0 0-1 1v16a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1V8z"/><path d="M14 3v5h5"/>',
         "flag": '<path d="M5 21V4h11l-2 4 2 4H5"/>',
         "chart": '<path d="M5 20V11M11 20V5M17 20v-6M3 20h18"/>',
         "plug": '<path d="M9 3v5M15 3v5M6 8h12v3a6 6 0 0 1-12 0zM12 17v4"/>',
         "lock": '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>'}


def icon(name, size=14, cls="", width=2):
    return SVG.format(cls=f' class="{cls}"' if cls else "", s=size, w=width, p=ICONS[name])


# ------------------------------------------------------------------ looks (the skin over the anatomy)
# geo: tab height, side padding, font size (px) at size M. rules: the look's own CSS, with {c} for its class
# and {L} for the guard that keeps hover and press off the selected and unavailable tabs.
LIVE = ':not([aria-selected="true"]):not([aria-disabled="true"])'
LOOKS = [
    dict(id="underline", name="Underline", family="Underline", geo=(40, 12, 14), rules=[
        ".{c}__list { gap: 4px; box-shadow: inset 0 -1px 0 var(--line, #e5e7eb); }",
        '.{c}__tab::after { content: ""; position: absolute; inset-inline: calc(var(--_px) * var(--_k)); bottom: 0; height: 2px; background: var(--accent, #2f62e8); transform: scaleX(0); transition: transform .15s ease-out; }',
        '.{c}__tab[aria-selected="true"] { color: var(--fg, #111318); }',
        '.{c}__tab[aria-selected="true"]::after { transform: scaleX(1); }',
        ".{c}__tab:hover{L} { color: var(--fg, #111318); }",
        ".{c}__tab:active{L} { background: var(--bg-2, #f4f5f7); }"],
     note="The reference tabs: a 2px accent line over a 1px rule, drawn as an inset shadow so it never clips when the row scrolls."),
    dict(id="ink-bar", name="Ink bar", family="Underline", geo=(40, 10, 14), rules=[
        ".{c}__list { gap: 8px; box-shadow: inset 0 -1px 0 var(--line, #e5e7eb); }",
        '.{c}__tab::after { content: ""; position: absolute; inset-inline: calc(var(--_px) * var(--_k)); bottom: 0; height: 3px; border-radius: 3px 3px 0 0; background: var(--fg, #111318); opacity: 0; transition: opacity .15s; }',
        '.{c}__tab[aria-selected="true"] { color: var(--fg, #111318); }',
        '.{c}__tab[aria-selected="true"]::after { opacity: 1; }',
        ".{c}__tab:hover{L} { color: var(--fg, #111318); }",
        ".{c}__tab:hover{L}::after { opacity: .25; }",
        ".{c}__tab:active{L}::after { opacity: .5; }"],
     note="A 3px ink bar with rounded top corners and no accent. Hover previews the bar at 25%, so the target feels live before the click."),
    dict(id="mono", name="Mono", family="Underline", geo=(36, 12, 12), rules=[
        '.{c} { --_from: left; font-family: ui-monospace, "SF Mono", Menlo, Consolas, monospace; }',
        ".{c}:dir(rtl) { --_from: right; }",
        ".{c}__list { gap: 2px; box-shadow: inset 0 -1px 0 var(--line, #e5e7eb); }",
        ".{c}__tab { letter-spacing: .08em; text-transform: uppercase; }",
        '.{c}__tab::after { content: ""; position: absolute; inset-inline: 0; bottom: 0; height: 2px; background: var(--fg, #111318); transform: scaleX(0); transform-origin: var(--_from); transition: transform .15s ease-out; }',
        '.{c}__tab[aria-selected="true"] { color: var(--fg, #111318); }',
        '.{c}__tab[aria-selected="true"]::after { transform: scaleX(1); }',
        ".{c}__tab:hover{L} { color: var(--fg, #111318); background: var(--bg-2, #f4f5f7); }",
        ".{c}__tab:active{L} { background: var(--line, #e5e7eb); }",
        ".{c}__panel { font-family: inherit; font-size: 13px; }"],
     note="12px mono caps with .08em tracking, for developer tools and consoles. The line grows from the reading start, left or right."),
    dict(id="pill", name="Pill", family="Contained", geo=(32, 14, 14), rules=[
        ".{c}__list { display: inline-flex; max-width: 100%; box-sizing: border-box; gap: 2px; padding: 4px; border-radius: 999px; background: var(--bg-2, #f4f5f7); vertical-align: top; }",
        ".{c}__tab { border-radius: 999px; color: var(--fg, #111318); }",
        '.{c}__tab[aria-selected="true"] { background: var(--fg, #111318); color: var(--bg, #fff); }',
        ".{c}__tab:hover{L} { background: color-mix(in srgb, var(--fg, #111318) 7%, transparent); }",
        ".{c}__tab:active{L} { background: color-mix(in srgb, var(--fg, #111318) 13%, transparent); }",
        ".{c}__tab:focus-visible { outline-offset: 2px; border-radius: 999px; }"],
     note="An ink pill on a soft track. The track says the set is exclusive before anyone reads a label; unselected labels stay in ink, for contrast on the grey."),
    dict(id="segmented", name="Segmented", family="Contained", geo=(30, 12, 13), rules=[
        ".{c}__list { display: inline-flex; max-width: 100%; box-sizing: border-box; padding: 2px; border-radius: 9px; background: var(--bg-2, #f4f5f7); box-shadow: inset 0 0 0 1px var(--line, #e5e7eb); vertical-align: top; }",
        ".{c}__tab { min-width: 72px; border-radius: 7px; color: var(--fg, #111318); }",
        '.{c}__tab + .{c}__tab::before { content: ""; position: absolute; inset-inline-start: -.5px; top: 25%; bottom: 25%; width: 1px; background: var(--line, #e5e7eb); }',
        '.{c}__tab[aria-selected="true"] { background: var(--bg, #fff); box-shadow: 0 1px 2px rgba(0, 0, 0, .14), 0 0 0 .5px rgba(0, 0, 0, .08); }',
        '.{c}__tab[aria-selected="true"]::before, .{c}__tab[aria-selected="true"] + .{c}__tab::before { opacity: 0; }',
        ".{c}__tab:hover{L} { background: color-mix(in srgb, var(--fg, #111318) 5%, transparent); }",
        ".{c}__tab:active{L} { opacity: .7; }"],
     note="A raised segment on a recessed track. The dividers beside the selected segment disappear, the detail that makes it read as one control."),
    dict(id="boxed", name="Boxed", family="Contained", geo=(38, 14, 13), rules=[
        ".{c}__list { gap: 2px; padding-inline: 8px; box-shadow: inset 0 -1px 0 var(--line, #e5e7eb); }",
        ".{c}__tab { border: 1px solid transparent; border-bottom: 0; border-radius: 8px 8px 0 0; }",
        '.{c}__tab[aria-selected="true"] { border-color: var(--line, #e5e7eb); background: var(--bg, #fff); color: var(--fg, #111318); }',
        ".{c}__tab:hover{L} { color: var(--fg, #111318); background: var(--bg-2, #f4f5f7); }",
        ".{c}__tab:active{L} { background: var(--line, #e5e7eb); }",
        ".{c}__panel { padding: 16px; border: 1px solid var(--line, #e5e7eb); border-top: 0; border-radius: 0 0 8px 8px; background: var(--bg, #fff); }",
        ".{c}__why { margin: 0; padding: 12px 16px 0; border-inline: 1px solid var(--line, #e5e7eb); background: var(--bg, #fff); }"],
     note="The selected tab covers the row's rule and opens into the panel below, like a file folder. For editors and dense detail views."),
    dict(id="brutalist", name="Brutalist", family="Playful", geo=(38, 16, 13), rules=[
        ".{c}__list { display: inline-flex; max-width: 100%; box-sizing: border-box; gap: 2px; margin-block-end: 4px; border: 2px solid var(--fg, #111318); background: var(--fg, #111318); box-shadow: 4px 4px 0 var(--fg, #111318); vertical-align: top; }",
        ".{c}__tab { background: var(--bg, #fff); color: var(--fg, #111318); font-weight: 700; letter-spacing: .04em; text-transform: uppercase; }",
        '.{c}__tab[aria-selected="true"] { background: var(--fg, #111318); color: var(--bg, #fff); }',
        ".{c}__tab:hover{L} { background: var(--bg-2, #f4f5f7); }",
        ".{c}__tab:active{L} { background: var(--line, #e5e7eb); }",
        ".{c}__tab:focus-visible { outline-width: 3px; outline-offset: -3px; border-radius: 0; }"],
     note="A 2px ink frame, ink gaps and a hard shadow; the selected segment inverts. Loud on purpose, for campaigns and playful products."),
]
FAMILIES = ["Underline", "Contained", "Playful"]


def look_css(L):
    c = f"tabs-{L['id']}"
    h, px, fs = L["geo"]
    T = f".{c}__tab"
    lines = [
        f".{c} {{ --_h: {h}px; --_px: {px}px; --_fs: {fs}px; --_k: 1; --_fk: 1; --_fade: 48px; box-sizing: border-box; width: 100%; max-width: 640px; min-width: 0; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}",
        # one row that scrolls instead of wrapping, whatever the labels or the container do
        f".{c}__list {{ display: flex; overflow-x: auto; overscroll-behavior-x: contain; scrollbar-width: thin; }}",
        f"{T} {{ position: relative; display: inline-flex; flex: none; align-items: center; justify-content: center; gap: 8px; box-sizing: border-box; min-height: calc(var(--_h) * var(--_k)); margin: 0; padding: 0 calc(var(--_px) * var(--_k)); border: 0; background: none; color: var(--muted, #6b7280); font: inherit; font-size: calc(var(--_fs) * var(--_fk)); font-weight: 500; line-height: 1.2; white-space: nowrap; cursor: pointer; transition: color .15s, background-color .15s, box-shadow .15s; }}",
        f"{T}:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; border-radius: 4px; }}",
        f'{T}[aria-disabled="true"] {{ opacity: .45; cursor: not-allowed; }}',
        f".{c}__icon {{ flex: none; width: 16px; height: 16px; }}",
        f".{c}__count {{ box-sizing: border-box; min-width: 20px; padding: 2px 6px; border-radius: 999px; background: color-mix(in srgb, currentColor 12%, transparent); font-size: 12px; font-weight: 600; letter-spacing: 0; line-height: 16px; font-variant-numeric: tabular-nums; text-align: center; }}",
        # panels: reachable with Tab when they hold no focusable content, and truly gone when hidden
        f".{c}__panel {{ padding: 16px 2px 4px; color: var(--muted, #6b7280); font-size: 14px; line-height: 20px; }}",
        f".{c}__panel[hidden] {{ display: none; }}",
        f".{c}__panel:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; border-radius: 4px; }}",
        f".{c}__text {{ margin: 0; }}",
        f'.{c}__panel[aria-busy="true"] {{ cursor: progress; }}',
        f".{c}__loading {{ display: flex; align-items: center; gap: 8px; margin: 0; }}",
        f".{c}__spinner {{ flex: none; box-sizing: border-box; width: 14px; height: 14px; border: 2px solid currentColor; border-right-color: transparent; border-radius: 50%; animation: {c}-spin .8s linear infinite; }}",
        f"@keyframes {c}-spin {{ to {{ transform: rotate(1turn); }} }}",
        f".{c}__why {{ display: flex; gap: 6px; margin: 8px 0 0; color: var(--muted, #6b7280); font-size: 12px; line-height: 16px; }}",
        f".{c}__why svg {{ flex: none; margin-top: 2px; }}",
        # widths and sizes
        f".{c}--fill .{c}__list {{ display: flex; width: 100%; }}",
        f".{c}--fill {T} {{ flex: 1 1 0; min-width: max-content; }}",
        f".{c}--s {{ --_k: .8; --_fk: .93; }}",
        f".{c}--l {{ --_k: 1.15; --_fk: 1.07; }}",
        f".{c}--l {T} {{ min-height: max(44px, calc(var(--_h) * var(--_k))); }}",
        # many tabs: the far edge fades, and room after the last tab lets it scroll clear of the fade
        f".{c}--many .{c}__list {{ padding-inline-end: var(--_fade); -webkit-mask-image: linear-gradient(to right, #000 calc(100% - var(--_fade)), transparent); mask-image: linear-gradient(to right, #000 calc(100% - var(--_fade)), transparent); }}",
        f".{c}--many:dir(rtl) .{c}__list {{ -webkit-mask-image: linear-gradient(to left, #000 calc(100% - var(--_fade)), transparent); mask-image: linear-gradient(to left, #000 calc(100% - var(--_fade)), transparent); }}",
    ]
    lines += [r.replace("{c}", c).replace("{L}", LIVE) for r in L["rules"]]
    lines += [
        f"@media (prefers-reduced-motion: reduce) {{ {T}, {T}::after {{ transition: none; }} .{c}__spinner {{ animation: none; }} }}",
        # forced colours drop fills and shadows: mark the selected tab with Highlight and an underline
        f'@media (forced-colors: active) {{ {T}[aria-selected="true"] {{ color: Highlight; text-decoration: underline 2px; text-underline-offset: 6px; }} {T}[aria-selected="true"]::after {{ background: Highlight; }} {T}[aria-disabled="true"] {{ color: GrayText; }} {T}:focus-visible, .{c}__panel:focus-visible {{ outline-color: Highlight; }} }}',
    ]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
def _tabs(labels, texts, counts=("", "12", "8", "", "24", "", "", "3")):
    ids = ("overview", "activity", "members", "settings", "files", "milestones", "reports", "integrations")
    icons = ("grid", "pulse", "users", "sliders", "file", "flag", "chart", "plug")
    rows = [dict(id=i, label=a, text=b, icon=n, count=k) for i, a, b, n, k in zip(ids, labels, texts, icons, counts)]
    return dict(tabs=rows[:4], more=rows[4:])


BASE = dict(
    aria="Project",
    **_tabs(["Overview", "Activity", "Members", "Settings", "Files", "Milestones", "Reports", "Integrations"],
            ["Status, owner and key dates for Website redesign.", "Comments, file changes and status updates from the last 30 days.",
             "Eight people can see this project; three can edit it.", "Name, visibility and who can join.",
             "24 files shared in this project.", "Two milestones due this month.", "Weekly progress and time reports.",
             "Slack, GitHub and Figma are connected."]),
    loading_text="Loading overview…",
    reason="Only project admins can open Settings.",
)


def render(look, m, uid="project"):
    """HTML for one look in one state. m is BASE updated with the width, size, state, content and parts."""
    m = {**BASE, **m}
    c = f"tabs-{look['id']}"
    mods = ""
    if m.get("fill"):
        mods += f" {c}--fill"
    if m.get("size") and m["size"] != "m":
        mods += f" {c}--{m['size']}"
    if m.get("many"):
        mods += f" {c}--many"
    attrs = [f'class="{c}{mods}"', 'data-ug="tabs"']
    if m.get("manual"):
        attrs.append('data-activation="manual"')
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    tabs = m["tabs"][:3] + m["more"] + m["tabs"][3:] if m.get("many") else m["tabs"]
    out = [f'<div {" ".join(attrs)}>',
           f'  <div class="{c}__list" role="tablist" aria-label="{_h.escape(m["aria"])}">']
    for i, t in enumerate(tabs):
        a = [f'class="{c}__tab"', 'role="tab"', 'type="button"', f'id="{uid}-tab-{t["id"]}"',
             f'aria-selected="{"true" if i == 0 else "false"}"', f'aria-controls="{uid}-panel-{t["id"]}"']
        if i:
            a.append('tabindex="-1"')
        if m.get("disabled") and t["id"] == "settings":
            a += ['aria-disabled="true"', f'aria-describedby="{uid}-why"']
        inner = icon(t["icon"], 16, f"{c}__icon") if m.get("icons") else ""
        inner += f'<span class="{c}__label">{_h.escape(t["label"])}</span>'
        if m.get("counts") and t["count"]:
            inner += f'<span class="{c}__count">{_h.escape(t["count"])}</span>'
        out.append(f'    <button {" ".join(a)}>{inner}</button>')
    out.append("  </div>")
    if m.get("disabled"):
        out.append(f'  <p class="{c}__why" id="{uid}-why">{icon("lock", 12)}{_h.escape(m["reason"])}</p>')
    for i, t in enumerate(tabs):
        a = [f'class="{c}__panel"', 'role="tabpanel"', f'id="{uid}-panel-{t["id"]}"', f'aria-labelledby="{uid}-tab-{t["id"]}"', 'tabindex="0"']
        if i:
            a.append("hidden")
        if i == 0 and m.get("loading"):
            a.append('aria-busy="true"')
            body = f'<p class="{c}__loading" role="status"><span class="{c}__spinner" aria-hidden="true"></span>{_h.escape(m["loading_text"])}</p>'
        else:
            body = f'<p class="{c}__text">{_h.escape(t["text"])}</p>'
        out.append(f'  <div {" ".join(a)}>{body}</div>')
    out.append("</div>")
    return "\n".join(out)


def named(html):
    """The tablist has a name, every tab has a visible label, and every tab has its panel."""
    tabs = html.count('role="tab"')
    return ('role="tablist" aria-label="' in html and tabs == len(_re.findall(r'__label">[^<]+<', html))
            == html.count('role="tabpanel"') and tabs > 0)


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = ('aria-selected="true"', 'aria-disabled="true"', 'aria-busy="true"', "focus-visible", ":hover", ":active", ":dir(rtl)",
                "--fill", "--s ", "--l ", "--many", "__icon", "__count", "__why", "[hidden]", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="pressed", name="Pressed", m={}, force="active"),
    dict(id="disabled", name="Disabled", m=dict(disabled=True)),
    dict(id="loading", name="Loading panel", m=dict(loading=True)),
]
PARITY_STATES = ("default", "disabled", "loading")

CONTENT = [
    dict(id="long", name="Long labels", m=dict(**_tabs(
        ["Project overview", "Recent activity and comments", "Members and permissions", "Project settings",
         "Shared files", "Milestones and deadlines", "Reports and exports", "Connected integrations"],
        ["Status, owner and key dates for Website redesign, with the latest decisions pinned at the top.",
         "Comments, file changes and status updates from everyone on the project in the last 30 days.",
         "Eight people can see this project; three can edit it, and one is waiting for an invite to be accepted.",
         "Name, visibility, who can join and what happens to the project when it's archived.",
         "24 files shared in this project, newest first.", "Two milestones due this month and one overdue.",
         "Weekly progress, time and budget reports, ready to export.", "Slack, GitHub and Figma are connected to this project."]))),
    dict(id="translated", name="Translated (+30%)", m=dict(aria="Projekt", loading_text="Übersicht wird geladen…",
         reason="Nur Projektadministratoren können die Einstellungen öffnen.", **_tabs(
        ["Übersicht", "Aktivitäten", "Mitglieder", "Einstellungen", "Dateien", "Meilensteine", "Berichte", "Integrationen"],
        ["Status, Verantwortliche und wichtige Termine für das Website-Redesign.", "Kommentare, Dateiänderungen und Statusmeldungen der letzten 30 Tage.",
         "Acht Personen sehen dieses Projekt; drei können es bearbeiten.", "Name, Sichtbarkeit und wer beitreten darf.",
         "24 Dateien in diesem Projekt.", "Zwei Meilensteine sind diesen Monat fällig.", "Wöchentliche Fortschritts- und Zeitberichte.",
         "Slack, GitHub und Figma sind verbunden."]))),
    dict(id="rtl", name="Right to left", m=dict(dir="rtl", aria="المشروع", loading_text="جارٍ تحميل النظرة العامة…",
         reason="يمكن لمسؤولي المشروع فقط فتح الإعدادات.", **_tabs(
        ["نظرة عامة", "النشاط", "الأعضاء", "الإعدادات", "الملفات", "المراحل", "التقارير", "التكاملات"],
        ["الحالة والمسؤول والتواريخ المهمة لإعادة تصميم الموقع.", "التعليقات وتغييرات الملفات وتحديثات الحالة خلال آخر 30 يومًا.",
         "يرى هذا المشروع ثمانية أشخاص، ويمكن لثلاثة منهم تعديله.", "الاسم والظهور ومن يمكنه الانضمام.",
         "24 ملفًا في هذا المشروع.", "مرحلتان مستحقتان هذا الشهر.", "تقارير أسبوعية عن التقدم والوقت.",
         "Slack وGitHub وFigma متصلة."]))),
]

CONTROLS = [
    dict(id="width", name="Width", default="fit", options=[
        dict(id="fit", name="Fit", m={}),
        dict(id="fill", name="Fill", m=dict(fill=True))]),
    dict(id="size", name="Size", default="m", options=[
        dict(id="s", name="S", m=dict(size="s")),
        dict(id="m", name="M", m={}),
        dict(id="l", name="L", m=dict(size="l"))]),
]

PARTS = [
    dict(id="icons", name="Icons", m=dict(icons=True)),
    dict(id="counts", name="Counts", m=dict(counts=True)),
    dict(id="many", name="Many tabs", m=dict(many=True)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Label", "names the section")
WIDTH_LABEL = "Container width"
JS = dict(file="tabs.js", parts=["*"], required=True, note="The arrow keys and switching panels need", facts="adds the arrow keys and switches panels")
# hover and pressed show on the second tab (the selected one doesn't react); focus shows on the selected tab
FORCE_FIRST = ("__tab", "__tab", {"hover": ":nth-child(2)", "active": ":nth-child(2)", "focus": ":first-child"})
ANATOMY_DEMO = dict(icons=True, counts=True, disabled=True)
ANATOMY_BOX = "__list"
ANATOMY_SIDES = {"__list": "left", "__tab": "top", "__icon": "top", "__label": "top", "__count": "top", "__why": "left", "__panel": "left"}
ANATOMY_PICK = {"__tab": 2, "__icon": 0, "__label": 1, "__count": 0}   # spread the pins over the row: icon on Overview, label and count on Activity, tab on Members


def tile(L):
    """The look tile: three tabs, the first selected, drawn inert, with grey bars for labels."""
    c = f"tabs-{L['id']}"
    tab = '<span class="{c}__tab" aria-selected="{s}"><span class="lk__bar"></span></span>'
    return (f'<span class="{c} {c}--s"><span class="{c}__list">' + tab.format(c=c, s="true") + tab.format(c=c, s="false")
            + tab.format(c=c, s="false") + "</span></span>")


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-tabs.js composes the same way; tools/check.py compares the two."""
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
    """What render-tabs.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
EDGES = [
    dict(id="long-label", title="Long labels", why="Section names grow, and a tab label that wraps to two lines breaks the row's rhythm and the indicator.",
         rule="Keep labels to one or two words. Tabs never wrap: the row scrolls instead. Put the detail in the panel, not the tab.",
         ms=[CONTENT[0]["m"]]),
    dict(id="translation", title="30% longer when translated", why="German and Finnish run 30–40% longer, so a row that fits in English overflows in German.",
         rule="Let the row scroll sideways rather than squeeze or truncate labels. Test the widest language at the narrowest width.",
         ms=[dict(CONTENT[1]["m"], width="narrow")]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the first tab is on the right, and the arrow keys must follow what's on screen.",
         rule="Lay tabs out with flex and logical properties. tabs.js reads the direction, so → moves to the tab on the right in both.",
         ms=[CONTENT[2]["m"]]),
    dict(id="many-tabs", title="Too many tabs", why="Past five or six tabs the row overflows, and a second row of tabs moves under people's pointers when they switch.",
         rule="Keep one row that scrolls, with a fade at the far edge to show there's more. Past about eight, use a side navigation or a menu instead.",
         ms=[dict(many=True, width="narrow")]),
    dict(id="keyboard", title="One tab stop, arrow keys inside", why="If every tab is a Tab stop, keyboard users press Tab through all of them before reaching the panel.",
         rule="Only the selected tab has tabindex=\"0\"; the rest have -1. ← → move between tabs, Home and End jump, and Tab goes into the panel.",
         ms=[{}]),
    dict(id="activation", title="Automatic or manual activation", why="Moving with the arrow keys selects each tab. If every panel loads data, arrowing past three tabs starts three requests.",
         rule="Panels that show at once: select on arrow (automatic). Panels that load: arrows only move focus and Enter or Space selects. Add data-activation=\"manual\".",
         ms=[dict(manual=True)]),
    dict(id="tabs-or-links", title="Tabs or links", why="Tabs that load a new page aren't tabs: screen readers announce “tab, 1 of 4” and then the whole page changes.",
         rule="If each item has its own URL and a full page load, use a <nav> of links with aria-current=\"page\", styled like tabs. Tabs switch panels on the same page.",
         ms=[{}]),
    dict(id="tabs-or-segmented", title="Tabs or segmented control", why="A control that picks a value (a unit, a filter, a view) isn't a set of panels, and announcing it as tabs promises content that isn't there.",
         rule="Choosing a value: a radio group styled as segments (see the patterns below). Switching between sections of content: tabs.",
         ms=[{}]),
    dict(id="disabled-tab", title="An unavailable tab", why="A dimmed tab with no explanation looks broken, and people click it again and again.",
         rule="Prefer hiding a tab the person can never use. If it's temporary or permission-based, mark it aria-disabled=\"true\" and say why, linked with aria-describedby.",
         ms=[dict(disabled=True)]),
    dict(id="loading", title="A panel that's still loading", why="If switching tabs shows an empty panel, people think the section has no data.",
         rule="Switch the tab at once, mark the panel aria-busy=\"true\", and show a loading line in a role=\"status\" element. Never block switching back.",
         ms=[dict(loading=True)]),
    dict(id="deep-link", title="Keep the tab in the URL", why="People share links and press Back. If the URL doesn't hold the tab, both land on the first tab.",
         rule="Write the selected tab to the URL (#activity or ?tab=activity) with history.replaceState, and select it on load. Don't add a history entry per tab.",
         ms=[{}]),
    dict(id="not-colour", title="Not colour alone", why="A selected tab that differs only in text colour fails for many colour-blind people and in bright light.",
         rule="Mark the selected tab with a shape as well: a bar, a fill or a raised segment. Every look here does.",
         ms=[{}]),
    dict(id="touch", title="Touch targets", why="A 32px tab row is fine with a mouse and easy to mis-tap on a phone.",
         rule="Use size L on touch screens for 44px tabs, and Fill on narrow screens so each tab is as wide as it can be.",
         ms=[dict(size="l", fill=True)]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove fills and shadows, so a selected pill or raised segment looks like every other tab.",
         rule="Under forced-colors: active, colour the selected tab Highlight and underline it, so the selection survives without fills.",
         ms=[{}]),
    dict(id="reduced-motion", title="Reduced motion", why="Sliding indicators and spinners can bother people with vestibular disorders.",
         rule="Under prefers-reduced-motion the indicator appears without moving and the spinner stops; the loading text still says what's happening.",
         ms=[dict(loading=True)]),
]

SPEC = dict(
    use=["Switching between sections of one object: a project's overview, activity and settings.",
         "Two to about seven peer sections, where people move between them often.",
         "Content that doesn't need to be compared side by side."],
    avoid=[("Moving between pages that have their own URL", "a nav of links with aria-current"),
           ("Picking a value, filter or view", "a segmented radio group"),
           ("Steps that must be done in order", "a stepper"),
           ("More than about eight sections", "a side navigation")],
    anatomy=[("Tab list", "__list", "Required", "role=\"tablist\" with an aria-label. One row that scrolls instead of wrapping."),
             ("Tab", "__tab", "Required", "A <button> with role=\"tab\", aria-selected and aria-controls. Only the selected one is in the Tab order."),
             ("Icon", "__icon", "Optional", "16px, hidden from screen readers. Helps scanning; never replaces the label."),
             ("Label", "__label", "Required", "One or two words that name the section."),
             ("Count", "__count", "Optional", "How many items the panel holds, in tabular figures so the tab doesn't change width."),
             ("Reason", "__why", "Optional", "Why a tab is unavailable, linked to it with aria-describedby."),
             ("Panel", "__panel", "Required", "role=\"tabpanel\", labelled by its tab, tabindex=\"0\" so it can be reached. Hidden when not selected.")],
    keys=[("Tab", "Moves to the selected tab, then into its panel. The other tabs are skipped."),
          ("← →", "Move to the previous or next tab and select it, following the reading direction. ↑ ↓ on vertical tabs."),
          ("Home / End", "Jump to the first or last tab."),
          ("Enter / Space", "Select the focused tab when activation is manual.")],
    sr=[("Selected tab", "“Overview, tab, selected, 1 of 4.”"),
        ("Another tab", "“Activity 12, tab, 2 of 4.” The count is read with the label, so keep it a plain number."),
        ("Unavailable", "“Settings, tab, dimmed, 4 of 4. Only project admins can open Settings.”"),
        ("Into the panel", "“Overview, tab panel,” then its content."),
        ("Loading", "“Loading overview…” is read from the status line while the panel is busy.")],
    responsive=[("Narrow screens", "The row scrolls sideways; it never wraps to a second row. The far edge fades when there's more."),
                ("Touch", "Size L gives 44px tabs; Fill makes each tab as wide as it can be."),
                ("Labels", "Never truncated. Shorten the wording instead."),
                ("Zoom 200%", "Tabs keep their height and the row scrolls."),
                ("High contrast", "The selected tab turns Highlight and is underlined under forced colours.")],
    dos=[(dict(CONTENT[0]["m"]), "Don't write labels that need a second line.",
          {}, "Do name each section in one or two words."),
         (dict(many=True), "Don't add tabs until the row overflows.",
          {}, "Do keep to a handful; group or move the rest."),
         (dict(disabled=True, reason="Unavailable."), "Don't disable a tab without saying why.",
          dict(disabled=True), "Do say who can open it."),
         (dict(icons=True, counts=True, size="s"), "Don't crowd small tabs with icons and counts.",
          dict(counts=True), "Do add only what helps people choose a tab.")],
)
