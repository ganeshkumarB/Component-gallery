"""Accordions, covered end to end: one anatomy, seven looks, two markers on either side, three sizes, every state
and the edge cases real product screens hit. Rendered by render() here and, in the browser, by
src/assets/js/render-accordion.js (a line-for-line port; tools/check.py compares the two).

Anatomy:  <div class="acc-{look}[ --plus][ --start][ --icons][ --s|--l]" [dir]>
            <details __item [open] [name]>
              <summary __head>[__icon]<span __title><span __label>Security</span>[__desc]</span>[__count]<span __marker></span></summary>
              <div __body><p __text>…</p></div>          (or __loading while the body loads)
            </details>
            <div __item __item--locked><div __head __head--locked>… <span __reason>why</span> … __lock</div></div>
          </div>
Built on <details> and <summary>, so the browser handles Enter and Space, the expanded state for screen readers
and find-in-page, with no JavaScript. The marker is drawn in CSS from [open]. A section people can't open is
not a <details> at all: a plain row that says why.
"""
import html as _h
import re as _re

SVG = '<svg{cls} aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {"bell": '<path d="M6 16V11a6 6 0 0 1 12 0v5l2 2H4zM10 20a2 2 0 0 0 4 0"/>',
         "shield": '<path d="M12 3 5 6v6c0 4 3 7 7 9 4-2 7-5 7-9V6z"/>',
         "card": '<rect x="3" y="6" width="18" height="13" rx="2"/><path d="M3 10h18"/>',
         "lock": '<rect x="5" y="11" width="14" height="9" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>'}


def icon(name, size=18, cls=""):
    return SVG.format(cls=f' class="{cls}"' if cls else "", s=size, p=ICONS[name])


# ------------------------------------------------------------------ looks (the skin over the anatomy)
# geo: head height, side padding, title size, radius (px).
# rules: the look's own CSS, with {c} for its class and {L} for the guard that keeps hover off locked rows.
LIVE = ":not(.{c}__head--locked)"
LOOKS = [
    dict(id="hairline", name="Hairline", family="Classic", geo=(48, 4, 14, 4), rules=[
        ".{c} { border-top: 1px solid var(--line, #e5e7eb); }",
        ".{c}__item { border-bottom: 1px solid var(--line, #e5e7eb); }",
        ".{c}__head:hover{L} { color: var(--accent, #2f62e8); }",
        ".{c}__head:hover{L} .{c}__marker { color: inherit; }",
        ".{c}__head:active{L} { opacity: .75; }"],
     note="The reference accordion: hairlines between sections, a 48px head and a chevron drawn in CSS. Hover takes the accent."),
    dict(id="boxes", name="Boxes", family="Bordered", geo=(52, 20, 14, 14), rules=[
        ".{c} { display: grid; gap: 8px; }",
        ".{c}__item { border: 1px solid var(--line, #e5e7eb); border-radius: 14px; background: var(--bg, #fff); box-shadow: 0 1px 2px rgba(16, 24, 40, .04); transition: border-color .15s; }",
        ".{c}__item[open] { border-color: color-mix(in srgb, var(--fg, #111318) 28%, var(--line, #e5e7eb)); }",
        ".{c}__head:hover{L} { background: var(--bg-2, #f4f5f7); }",
        ".{c}__item[open] > .{c}__head { border-radius: 14px 14px 0 0; }",
        ".{c}__head:active{L} { background: var(--line, #e5e7eb); }"],
     note="Each section is its own box with 8px between them; the open one's border darkens so it holds its body together."),
    dict(id="card", name="Card", family="Card", geo=(56, 20, 14, 16), rules=[
        ".{c} { overflow: hidden; border: 1px solid var(--line, #e5e7eb); border-radius: 16px; background: var(--bg, #fff); box-shadow: 0 1px 2px rgba(16, 24, 40, .04), 0 8px 24px -12px rgba(16, 24, 40, .12); }",
        ".{c}__item + .{c}__item { border-top: 1px solid var(--line, #e5e7eb); }",
        ".{c}__head { border-radius: 0; }",
        ".{c}__head:hover{L} { background: var(--bg-2, #f4f5f7); }",
        ".{c}__head:active{L} { background: var(--line, #e5e7eb); }"],
     note="One raised card holds the set, with hairlines between sections. For settings pages and side panels."),
    dict(id="filled", name="Filled", family="Card", geo=(52, 16, 14, 12), rules=[
        ".{c} { display: grid; gap: 6px; }",
        ".{c}__head { border-radius: 12px; background: var(--bg-2, #f4f5f7); }",
        ".{c}__item[open] > .{c}__head { background: color-mix(in srgb, var(--accent, #2f62e8) 10%, var(--bg, #fff)); }",
        ".{c}__item[open] > .{c}__head .{c}__marker { color: var(--accent, #2f62e8); }",
        ".{c}__head:hover{L} { background: color-mix(in srgb, var(--fg, #111318) 8%, var(--bg, #fff)); }",
        ".{c}__head:active{L} { background: color-mix(in srgb, var(--fg, #111318) 14%, var(--bg, #fff)); }",
        ".{c}__body { padding-top: 12px; }"],
     note="Filled heads on a soft surface; the open head takes an accent tint while its text stays ink, so contrast holds."),
    dict(id="minimal", name="Minimal", family="Minimal", geo=(44, 0, 14, 4), rules=[
        ".{c}__head:hover{L} .{c}__label { text-decoration: underline; text-underline-offset: 3px; }",
        ".{c}__head:active{L} { color: var(--fg, #111318); }",  # FG-34: press shows in full ink, not by fading
        ".{c}__item[open] > .{c}__head { color: var(--fg, #111318); }",
        ".{c}__item:not([open]) > .{c}__head { color: var(--muted, #666e7b); }"],
     note="No lines and no fills: closed sections in muted ink, the open one in full ink. For dense side panels and inspectors."),
    dict(id="faq", name="FAQ", family="FAQ", geo=(64, 4, 18, 4), rules=[
        ".{c} { max-width: 720px; border-top: 1px solid var(--line, #e5e7eb); }",
        ".{c}__item { border-bottom: 1px solid var(--line, #e5e7eb); }",
        ".{c}__head { font-weight: 600; letter-spacing: -.015em; }",
        ".{c}__body { padding-bottom: calc(24px * var(--_k)); font-size: calc(15px * var(--_fk)); line-height: 1.6; }",
        ".{c}__head:hover{L} { color: var(--accent, #2f62e8); }",
        ".{c}__head:hover{L} .{c}__marker { color: inherit; }",
        ".{c}__head:active{L} { opacity: .75; }"],
     note="18px questions, 64px heads and answers held to a readable measure, for help centres and pricing pages."),
    dict(id="brutalist", name="Brutalist", family="Playful", geo=(52, 16, 13, 0), rules=[
        '.{c} { display: grid; gap: 10px; font-family: ui-monospace, "SF Mono", Menlo, monospace; }',
        ".{c}__item { border: 2px solid var(--fg, #111318); background: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); color: var(--fg, #111318); box-shadow: 4px 4px 0 var(--fg, #111318); }",
        ".{c}__head { color: var(--fg, #111318); font-weight: 700; text-transform: uppercase; letter-spacing: .05em; }",
        ".{c}__item[open] > .{c}__head { background: #ffd23f; border-bottom: 2px solid var(--fg, #111318); color: #111111; }",
        ".{c}__head:hover{L} { background: #ffd23f; color: #111111; }",
        ".{c}__head:active{L} { background: var(--fg, #111318); color: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); }",
        ".{c} :is(.{c}__marker, .{c}__icon, .{c}__desc, .{c}__lock, .{c}__reason) { color: var(--fg, #111318); }",
        ".{c}__body { padding-top: 12px; color: color-mix(in srgb, var(--fg, #111318) 66%, #757167); }",
        ".{c}__count { background: var(--fg, #111318); color: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); }"],
     note="Its own cream boxes, 2px frames, a hard shadow and a yellow open head that always carries black text."),
]
FAMILIES = ["Classic", "Bordered", "Card", "Minimal", "FAQ", "Playful"]


def look_css(L):
    c = f"acc-{L['id']}"
    h, px, fs, r = L["geo"]
    H = f".{c}__head"
    M = f".{c}__marker"
    O = f".{c}__item[open] > {H}"
    lines = [
        f".{c} {{ --_k: var(--density, 1); --_fk: 1; --_in: 0px; --_in2: 0px; box-sizing: border-box; width: 100%; max-width: 560px; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}",
        f"{H} {{ display: flex; align-items: center; gap: 12px; box-sizing: border-box; min-height: calc({h}px * var(--_k)); padding: calc(8px * var(--_k)) calc({px}px * var(--_k)); border-radius: {r}px; list-style: none; color: var(--fg, #111318); font-size: calc({fs}px * var(--_fk)); font-weight: 600; line-height: 1.35; letter-spacing: -.01em; cursor: pointer; transition: background-color .12s, color .12s; }}",
        f"{H}::-webkit-details-marker {{ display: none; }}",
        f"{H}:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }}",
        f".{c}__icon {{ flex: none; color: var(--muted, #666e7b); }}",
        f".{c}__title {{ display: grid; flex: 1; gap: 2px; min-width: 0; overflow-wrap: break-word; }}",
        f".{c}__desc {{ color: var(--muted, #666e7b); font-size: calc(12px * var(--_fk)); font-weight: 400; line-height: 16px; letter-spacing: 0; text-transform: none; }}",
        f".{c}__count {{ display: inline-grid; flex: none; place-items: center; box-sizing: border-box; min-width: 24px; height: 22px; padding: 0 8px; border-radius: 999px; background: var(--bg-2, #f4f5f7); color: var(--muted, #666e7b); font-size: 12px; font-weight: 600; letter-spacing: 0; font-variant-numeric: tabular-nums; }}",
        # the marker: a chevron from two borders, or a plus from two bars; it turns from [open]
        f"{M} {{ position: relative; flex: none; width: 16px; height: 16px; color: var(--muted, #666e7b); }}",
        f'{M}::before {{ content: ""; position: absolute; inset: 3px 4px 5px; border: solid currentColor; border-width: 0 2px 2px 0; transform: rotate(45deg); transition: transform .2s ease; }}',
        f"{O} {M}::before {{ transform: translateY(3px) rotate(225deg); }}",
        f".{c}--start {M} {{ order: -1; }}",
        f".{c}--start:not(.{c}--plus) {M}::before {{ transform: translateX(-2px) rotate(-45deg); }}",
        f".{c}--start:not(.{c}--plus):dir(rtl) {M}::before {{ transform: translateX(2px) rotate(135deg); }}",
        f".{c}--start:not(.{c}--plus) {O} {M}::before {{ transform: translateY(-1px) rotate(45deg); }}",
        f'.{c}--plus {M}::before, .{c}--plus {M}::after {{ content: ""; position: absolute; inset: 7px 2px; border: 0; border-radius: 1px; background: currentColor; transform: none; transition: transform .2s ease; }}',
        f".{c}--plus {M}::after {{ transform: rotate(90deg); }}",
        f".{c}--plus {O} {M}::before {{ transform: none; }}",
        f".{c}--plus {O} {M}::after {{ transform: rotate(0deg); }}",
        f".{c}__body {{ padding: 0 calc({px}px * var(--_k)) calc(20px * var(--_k)) calc({px}px * var(--_k) + var(--_in) + var(--_in2)); color: var(--muted, #666e7b); font-size: calc(13px * var(--_fk)); line-height: 1.6; }}",
        f".{c}__text {{ max-width: 65ch; margin: 0; }}",
        f".{c}__sr {{ position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }}",
        f".{c}__loading {{ display: inline-flex; align-items: center; gap: 8px; }}",
        f".{c}__spinner {{ box-sizing: border-box; width: 14px; height: 14px; border: 2px solid currentColor; border-inline-end-color: transparent; border-radius: 50%; animation: {c}-spin .7s linear infinite; }}",
        f"@keyframes {c}-spin {{ to {{ transform: rotate(1turn); }} }}",
        # a section people can't open: a plain row, dimmed, with the reason under its label
        f"{H}--locked {{ cursor: default; }}",
        f"{H}--locked .{c}__label {{ color: var(--muted, #666e7b); }}",
        f".{c}__reason {{ display: flex; align-items: center; gap: 6px; color: var(--muted, #666e7b); font-size: calc(12px * var(--_fk)); font-weight: 400; line-height: 16px; letter-spacing: 0; text-transform: none; }}",
        f".{c}__lock {{ flex: none; color: var(--muted, #666e7b); }}",
        f".{c}--start {{ --_in: 28px; }}",
        f".{c}--icons {{ --_in2: 30px; }}",
        f".{c}--s {{ --_k: calc(.85 * var(--density, 1)); --_fk: .93; }}",
        f".{c}--l {{ --_k: calc(1.15 * var(--density, 1)); --_fk: 1.07; }}",
        f".{c}--l {H} {{ min-height: max(56px, calc({h}px * var(--_k))); }}",
    ]
    lines += [x.replace("{L}", LIVE).replace("{c}", c) for x in L["rules"]]
    lines += [
        f"@media (prefers-reduced-motion: reduce) {{ {M}::before, {M}::after, {H} {{ transition: none; }} .{c}__spinner {{ animation-duration: 2s; }} }}",
        f"@media (forced-colors: active) {{ {H}:focus-visible {{ outline-color: Highlight; }} {H}:hover{LIVE.replace('{c}', c)} {{ outline: 1px solid Highlight; outline-offset: -1px; }} .{c}__item {{ border-color: CanvasText; }} {H}--locked .{c}__label {{ color: GrayText; }} }}",
    ]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
def _items(labels, descs, bodies, counts=("4", "2", "3")):
    ids = ("notifications", "security", "billing")
    icons = ("bell", "shield", "card")
    return [dict(id=i, label=a, desc=d, body=b, count=n, icon=k) for i, a, d, b, n, k in zip(ids, labels, descs, bodies, counts, icons)]


BASE = dict(items=_items(["Notifications", "Security", "Billing"], ["Email and digests", "Sign-in and sessions", "Plan and invoices"],
                         ["Choose which events send an email, and how often digests arrive.",
                          "Require two-step sign-in, and set how long sessions last before people sign in again.",
                          "Change the plan, the billing contact and where invoices are sent."]),
            count_sr="settings", loading_text="Loading settings…", reason="Only workspace owners can change billing.")


def render(look, m, uid="settings"):
    """HTML for one look in one state. m is BASE updated with the marker, side, size, state, content and parts."""
    m = {**BASE, **m}
    c = f"acc-{look['id']}"
    mods = ""
    if m.get("marker") == "plus":
        mods += f" {c}--plus"
    if m.get("side") == "start":
        mods += f" {c}--start"
    if m.get("icons"):
        mods += f" {c}--icons"
    if m.get("size") and m["size"] != "m":
        mods += f" {c}--{m['size']}"
    d = f' dir="{m["dir"]}"' if m.get("dir") else ""
    out = [f'<div class="{c}{mods}"{d}>']
    for i, it in enumerate(m["items"]):
        title = f'<span class="{c}__label">{_h.escape(it["label"])}</span>'
        lead = icon(it["icon"], 18, f"{c}__icon") if m.get("icons") else ""
        count = f'<span class="{c}__count">{_h.escape(it["count"])}<span class="{c}__sr"> {_h.escape(m["count_sr"])}</span></span>' if m.get("counts") else ""
        if m.get("disabled") and i == 2:
            title += f'<span class="{c}__reason">{_h.escape(m["reason"])}</span>'
            out += [f'  <div class="{c}__item {c}__item--locked">',
                    f'    <div class="{c}__head {c}__head--locked">{lead}<span class="{c}__title">{title}</span>{count}{icon("lock", 16, c + "__lock")}</div>',
                    "  </div>"]
            continue
        if m.get("descs"):
            title += f'<span class="{c}__desc">{_h.escape(it["desc"])}</span>'
        is_open = m.get("all_open") or (i == 0 and not m.get("closed"))
        attrs = f'class="{c}__item"' + (" open" if is_open else "") + (f' name="{uid}"' if m.get("exclusive") else "")
        if m.get("loading") and i == 0:
            body = f'<div class="{c}__body"><span class="{c}__loading" role="status"><span class="{c}__spinner" aria-hidden="true"></span>{_h.escape(m["loading_text"])}</span></div>'
        else:
            body = f'<div class="{c}__body"><p class="{c}__text">{_h.escape(it["body"])}</p></div>'
        out += [f"  <details {attrs}>",
                f'    <summary class="{c}__head">{lead}<span class="{c}__title">{title}</span>{count}<span class="{c}__marker" aria-hidden="true"></span></summary>',
                f"    {body}",
                "  </details>"]
    out.append("</div>")
    return "\n".join(out)


def named(html):
    """Every section's head has a visible label."""
    items = len(_re.findall(r'<(?:details|div) class="[^"]*__item[ "]', html))
    return items > 1 and items == len(_re.findall(r'__label">[^<]+<', html))


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = ("__item[open]", "::-webkit-details-marker", "focus-visible", ":hover", ":active", ":dir(rtl)", "--plus", "--start",
                "--icons", "--s ", "--l ", "__desc", "__count", "__head--locked", "__reason", "__spinner",
                "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="First open", m={}),
    dict(id="closed", name="All closed", m=dict(closed=True)),
    dict(id="all-open", name="All open", m=dict(all_open=True)),
    dict(id="hover", name="Hover", m=dict(closed=True), force="hover"),
    dict(id="focus", name="Focus", m=dict(closed=True), force="focus"),
    dict(id="pressed", name="Pressed", m=dict(closed=True), force="active"),
    dict(id="disabled", name="Locked section", m=dict(disabled=True)),
    dict(id="loading", name="Loading", m=dict(loading=True)),
]
PARITY_STATES = ("default", "closed", "disabled")

CONTENT = [
    dict(id="long", name="Long labels", m=dict(items=_items(
        ["Email notifications and weekly digests", "Security, two-step sign-in and session length", "Billing, invoices and the billing contact"],
        ["Which events send an email, and how often digests arrive", "Who must use two-step sign-in, and when people sign in again", "Plan, seats, billing contact and invoice delivery"],
        ["Choose which events send an email to you and to the people you manage, and whether digests arrive daily, weekly or never. Changes apply from the next event.",
         "Require two-step sign-in for everyone or for admins only, and set how long a session lasts before people have to sign in again. Shorter sessions are safer on shared computers.",
         "Change the plan and the number of seats, choose who receives invoices and how they're delivered, and download past invoices as PDF files."]))),
    dict(id="translated", name="Translated (+30%)", m=dict(count_sr="Einstellungen", loading_text="Einstellungen werden geladen…",
         reason="Nur Inhaber des Arbeitsbereichs können die Abrechnung ändern.", items=_items(
             ["Benachrichtigungen", "Sicherheit", "Abrechnung"], ["E-Mails und Zusammenfassungen", "Anmeldung und Sitzungen", "Tarif und Rechnungen"],
             ["Legen Sie fest, welche Ereignisse eine E-Mail auslösen und wie oft Zusammenfassungen kommen.",
              "Verlangen Sie die Anmeldung in zwei Schritten und legen Sie fest, wie lange Sitzungen dauern.",
              "Ändern Sie den Tarif, den Rechnungskontakt und wohin Rechnungen gesendet werden."]))),
    dict(id="rtl", name="Right to left", m=dict(dir="rtl", count_sr="إعدادات", loading_text="جارٍ تحميل الإعدادات…",
         reason="يمكن لمالكي مساحة العمل فقط تغيير الفوترة.", items=_items(
             ["الإشعارات", "الأمان", "الفوترة"], ["البريد والملخصات", "تسجيل الدخول والجلسات", "الخطة والفواتير"],
             ["اختر الأحداث التي ترسل بريدًا إلكترونيًا، وعدد مرات وصول الملخصات.",
              "اطلب تسجيل الدخول بخطوتين، وحدد مدة الجلسات قبل أن يسجل الأشخاص الدخول مرة أخرى.",
              "غيّر الخطة وجهة اتصال الفوترة والمكان الذي تُرسل إليه الفواتير."]))),
]

CONTROLS = [
    dict(id="marker", name="Marker", default="chevron", options=[
        dict(id="chevron", name="Chevron", m={}),
        dict(id="plus", name="Plus", m=dict(marker="plus"))]),
    dict(id="side", name="Marker side", default="end", options=[
        dict(id="end", name="End", m={}),
        dict(id="start", name="Start", m=dict(side="start"))]),
    dict(id="size", name="Size", default="m", options=[
        dict(id="s", name="S", m=dict(size="s")),
        dict(id="m", name="M", m={}),
        dict(id="l", name="L", m=dict(size="l"))]),
]

PARTS = [
    dict(id="icons", name="Icons", m=dict(icons=True)),
    dict(id="descs", name="Descriptions", m=dict(descs=True)),
    dict(id="counts", name="Counts", m=dict(counts=True)),
    dict(id="exclusive", name="One open at a time", m=dict(exclusive=True)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Labels", "name each section")
WIDTH_LABEL = "Container width"
FORCE_FIRST = ("__item", "__head", {"hover": ":nth-child(2)", "active": ":nth-child(2)", "focus": ":first-child"})
ANATOMY_DEMO = dict(icons=True, descs=True, counts=True)
ANATOMY_BOX = "__item"
ANATOMY_SIDES = {"__item": "left", "__head": "left", "__icon": "top", "__label": "top", "__desc": "bottom", "__count": "top", "__marker": "right", "__body": "bottom"}
ANATOMY_PICK = {"__item": 0, "__head": 0, "__icon": 0, "__label": 0, "__desc": 0, "__count": 0, "__marker": 0, "__body": 0}


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-accordion.js composes the same way; tools/check.py compares the two."""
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
    """What render-accordion.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
EDGES = [
    dict(id="long-label", title="Long labels", why="Section names and answers grow with the product; a head that truncates hides what's inside.",
         rule="Let the label wrap and keep the marker top-aligned with its first line. Hold the body to about 65 characters a line.",
         ms=[dict(CONTENT[0]["m"], descs=True)]),
    dict(id="translation", title="30% longer when translated", why="German labels run 30–40% longer, so a head sized for English pushes the marker off the row.",
         rule="Give the label the remaining width and let it wrap; keep the marker and count at their own size.",
         ms=[dict(CONTENT[1]["m"], descs=True, counts=True)]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the marker sits on the left, and a start-side chevron points left when closed.",
         rule="Lay the head out with flex in the page's direction and turn the start-side chevron under :dir(rtl).",
         ms=[dict(CONTENT[2]["m"], side="start")]),
    dict(id="headings", title="Headings and page structure", why="Inside <summary> a heading loses its role in some screen readers, so sections drop out of the heading list.",
         rule="For short sets, <details> is enough. When sections must appear in the page's outline, use a heading that contains a <button aria-expanded> instead.",
         ms=[{}]),
    dict(id="exclusive", title="One open at a time", why="Closing one section when another opens surprises people comparing two answers.",
         rule="Allow several open by default. Use the name attribute for one at a time only where sections are steps or alternatives.",
         ms=[dict(exclusive=True)]),
    dict(id="find-in-page", title="Find in page", why="Text hidden in a closed section can't be found with Ctrl+F if it's hidden with display: none.",
         rule="Keep the content in <details>: browsers search it and open the section on a match. Don't remove closed bodies from the page.",
         ms=[dict(closed=True)]),
    dict(id="deep-link", title="Linking to a section", why="Support teams send links to one answer; a link that lands on a closed section hides it.",
         rule="Give each <details> an id, and open the one that matches location.hash on load with one line of script.",
         ms=[{}]),
    dict(id="locked", title="Sections people can't open", why="A section that won't open with no reason looks broken, and people keep clicking it.",
         rule="Don't render it as <details>. Show a plain row with a lock and say who can use it.",
         ms=[dict(disabled=True)]),
    dict(id="loading", title="Bodies that load on demand", why="Opening a section onto blank space looks broken while its content is fetched.",
         rule="Open at once and show a spinner with a status message in the body until the content arrives. Don't mark the body aria-busy: a status inside a busy element isn't announced.",
         ms=[dict(loading=True)]),
    dict(id="nested", title="Nested accordions", why="Sections inside sections hide content two clicks deep and make the indent unreadable on phones.",
         rule="Keep to one level. If a section needs its own sections, it needs its own page.",
         ms=[{}]),
    dict(id="accordion-or-tabs", title="Accordion or tabs", why="Tabs show one panel and hide the rest; accordions let people open several and compare.",
         rule="A few sections people read one at a time, side by side: tabs. Many sections, read in any number, or on a phone: an accordion.",
         ms=[{}]),
    dict(id="counts", title="What's inside", why="People open every section looking for one setting when nothing says what each holds.",
         rule="Add a one-line description or a count to each head. Keep counts honest: update them when the content changes.",
         ms=[dict(descs=True, counts=True, closed=True)]),
    dict(id="print", title="Printing", why="Closed sections don't print, so a printed FAQ or policy comes out as a list of questions.",
         rule="Open every <details> on the beforeprint event and restore them on afterprint.",
         ms=[dict(all_open=True)]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove fills and soft borders, so open and closed sections look the same.",
         rule="Under forced-colors: active, outline the hovered head in Highlight and keep borders in CanvasText. The marker uses currentColor.",
         ms=[{}]),
    dict(id="reduced-motion", title="Reduced motion", why="The marker's turn is small, but on every toggle it adds motion people asked not to see.",
         rule="Under prefers-reduced-motion the marker changes without turning and the head's colour changes at once.",
         ms=[{}]),
]

SPEC = dict(
    use=["Several sections people read in any order, where most are needed by few: settings, FAQs, filters.",
         "Long pages on small screens, where showing every section at once means a lot of scrolling.",
         "Detail that supports a summary already on screen."],
    avoid=[("Content everyone needs", "show it: don't hide it behind a click"),
           ("Two or three sections read one at a time", "tabs"),
           ("Steps in order", "a stepper"),
           ("A single show more", "a disclosure button")],
    anatomy=[("Section", "__item", "Required", "A <details> element; [open] is its state."),
             ("Head", "__head", "Required", "The <summary>: the browser makes it a button that opens and closes the section."),
             ("Icon", "__icon", "Optional", "18px, hidden from screen readers. The body indents to line up with the label."),
             ("Label", "__label", "Required", "Names the section in a few words."),
             ("Description", "__desc", "Optional", "One line on what's inside."),
             ("Count", "__count", "Optional", "How many things are inside, with hidden words for screen readers."),
             ("Marker", "__marker", "Required", "A chevron or plus drawn in CSS from [open]; hidden from screen readers."),
             ("Body", "__body", "Required", "The section's content.")],
    keys=[("Tab", "Moves between section heads, and into an open section's content."),
          ("Enter / Space", "Opens or closes the focused section.")],
    sr=[("A closed section", "“Security, collapsed, button.” (VoiceOver: “summary”)"),
        ("Opening it", "“Expanded.”"),
        ("With a count", "“Notifications, 4 settings, collapsed.”"),
        ("A locked section", "“Billing. Only workspace owners can change billing.”"),
        ("Loading", "“Loading settings…”")],
    responsive=[("Narrow screens", "Heads wrap their labels; the marker stays at its size."),
                ("Touch", "Heads are at least 48px tall; size L makes them 56px."),
                ("Zoom 200%", "Heads grow with the text; nothing is clipped at 320px wide."),
                ("High contrast", "Borders keep CanvasText and the hovered head a Highlight outline."),
                ("Print", "Open every section before printing.")],
    dos=[(dict(CONTENT[0]["m"]), "Don't write the whole answer in the head.",
          dict(descs=True), "Do keep labels short and add a one-line description."),
         (dict(all_open=True, exclusive=True), "Don't force one open at a time on sections people compare.",
          dict(all_open=True), "Do let several stay open."),
         (dict(disabled=True, reason="Unavailable."), "Don't lock a section without saying why.",
          dict(disabled=True), "Do say who can open it."),
         (dict(size="s", icons=True, descs=True, counts=True), "Don't crowd small heads with every part.",
          dict(descs=True), "Do add only what helps people find the section.")],
)
