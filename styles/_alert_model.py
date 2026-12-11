"""Alerts, covered end to end: one anatomy, seven looks, four tones, two layouts, three sizes, live or static,
every state and the edge cases real products hit. Rendered by render() here and, in the browser, by
src/assets/js/render-alert.js (a line-for-line port; tools/check.py compares the two).

Anatomy:  <div class="alert-{look} --{tone}[ --inline][ --s|--l]" [role="status"|"alert"] [dir]>
            [<span __icon>svg</span>]
            <div __content>[<p __title>…</p>]<p __text>…</p>[<div __actions><button __action>…</button><a __link>…</a></div>]</div>
            [<button __close aria-label="Dismiss">]
          </div>
role="status" (or "alert" for a failure) only when the message is inserted after the page loads; a message that
arrives with the page has no role. The tone is said by the icon and the words, never by colour alone. No JavaScript.
"""
import html as _h
import re as _re

SVG = '<svg{cls} aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {"info": '<circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 8h.01"/>',
         "success": '<circle cx="12" cy="12" r="9"/><path d="m8 12.5 2.5 2.5L16 9.5"/>',
         "warning": '<path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0Z"/><path d="M12 9v4M12 17h.01"/>',
         "danger": '<circle cx="12" cy="12" r="9"/><path d="M12 8v5M12 16h.01"/>',
         "x": '<path d="M18 6 6 18M6 6l12 12"/>'}
TONES = ("info", "success", "warning", "danger")

# ------------------------------------------------------------------ looks (the skin over the anatomy)
LOOKS = [
    dict(id="soft", name="Soft", family="Tinted", rules=[
        ".{c} { border: 1px solid color-mix(in srgb, var(--_t) 28%, var(--bg, #fff)); border-radius: 10px; background: color-mix(in srgb, var(--_t) 8%, var(--bg, #fff)); }"],
     note="The reference alert: a light tint of the tone, a matching hairline and a coloured icon. Text stays in the page's colours."),
    dict(id="outline", name="Outline", family="Neutral", rules=[
        ".{c} { border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg, #fff); box-shadow: 0 1px 2px rgba(16, 24, 40, .05); }"],
     note="A neutral card where only the icon carries the tone: calm enough to sit in a busy screen without shouting."),
    dict(id="rail", name="Rail", family="Tinted", rules=[
        ".{c} { border-inline-start: 3px solid var(--_t); border-radius: 4px; background: color-mix(in srgb, var(--_t) 6%, var(--bg, #fff)); }"],
     note="A 3px rail in the tone on the start side: callouts inside documents, settings and forms."),
    dict(id="filled", name="Filled", family="Bold", rules=[
        ".{c} { border-radius: 10px; background: var(--_s); color: var(--_on); }",
        ".{c} :is(.{c}__title, .{c}__text, .{c}__icon, .{c}__link, .{c}__close) { color: var(--_on); }",
        ".{c}__action { border-color: color-mix(in srgb, var(--_on) 45%, transparent); background: transparent; color: var(--_on); }",
        ".{c}__action:hover:not(:disabled) { background: color-mix(in srgb, var(--_on) 14%, transparent); }",
        ".{c}__close:hover { background: color-mix(in srgb, var(--_on) 14%, transparent); }",
        ".{c} :is(.{c}__action, .{c}__close, .{c}__link):focus-visible { outline-color: var(--_on); }",
        ".{c}__action:first-child:focus-visible { outline-color: var(--_on); }"],
     note="The tone as a solid fill with text tuned to it (all above 4.5:1): for the one message that must not be missed."),
    dict(id="plain", name="Plain", family="Neutral", rules=[
        ".{c} { padding-inline: 0; }"],
     note="No box at all: the icon and the words. For quiet status lines under a heading or above a list."),
    dict(id="toast", name="Toast", family="Floating", rules=[
        ".{c} { --_fg: #e6e8ee; --_muted: #a4abb7; max-width: 380px; border-radius: 12px; background: #1b1d23; color: var(--_fg); box-shadow: 0 0 0 1px rgba(255, 255, 255, .08), 0 16px 40px -12px rgba(0, 0, 0, .45); }",
        ".{c} :is(.{c}__title, .{c}__close:hover) { color: var(--_fg); }",
        ".{c} :is(.{c}__text, .{c}__close) { color: var(--_muted); }",
        ".{c}__icon { color: var(--_tl); }",
        ".{c}__link { color: var(--_tl); }",
        ".{c}__action { border-color: rgba(255, 255, 255, .18); background: transparent; color: var(--_fg); }",
        ".{c}__action:hover:not(:disabled) { background: rgba(255, 255, 255, .1); }",
        ".{c}__close:hover { background: rgba(255, 255, 255, .1); }"],
     note="Always dark, so it floats over any page: for messages that confirm an action and then get out of the way."),
    dict(id="brutalist", name="Brutalist", family="Playful", rules=[
        '.{c} { border: 2px solid #111; background: var(--_p); color: #111; box-shadow: 4px 4px 0 #111; font-family: ui-monospace, "SF Mono", Menlo, monospace; }',
        ".{c} :is(.{c}__title, .{c}__text, .{c}__icon, .{c}__link, .{c}__close) { color: #111; }",
        ".{c}__action { border: 2px solid #111; border-radius: 0; background: #fffdf5; color: #111; }",
        ".{c}__action:hover:not(:disabled) { background: #111; color: #fffdf5; }",
        ".{c}__close { border-radius: 0; }",
        ".{c}__close:hover { background: rgba(0, 0, 0, .1); }"],
     note="A pastel panel per tone with a 2px frame and a hard shadow; the colours are fixed, so it reads the same on any page."),
]
FAMILIES = ["Tinted", "Neutral", "Bold", "Floating", "Playful"]

# tone: (colour, text on the solid colour, light colour on the dark toast, pastel for brutalist)
TONE_VARS = {"info": ("#2f62e8", "#fff", "#8fb0ff", "#dbeafe"), "success": ("#067647", "#fff", "#6ce9a6", "#dcfce7"),
             "warning": ("#b54708", "#fff", "#fdb022", "#fef0c7"), "danger": ("#b42318", "#fff", "#fda29b", "#fee4e2")}
TONE_TOKENS = {"info": "--accent", "success": "--success", "warning": "--warning", "danger": "--danger"}


def look_css(L):
    c = f"alert-{L['id']}"
    lines = [
        f".{c} {{ --_k: 1; --_fk: 1; position: relative; display: flex; align-items: flex-start; gap: calc(12px * var(--_k)); box-sizing: border-box; width: 100%; max-width: 560px; padding: calc(14px * var(--_k)) calc(16px * var(--_k)); color: var(--fg, #111318); font-size: calc(14px * var(--_fk)); line-height: 1.45; overflow-wrap: break-word; }}",
    ]
    for t in TONES:
        col, on, light, pastel = TONE_VARS[t]
        lines.append(f".{c}--{t} {{ --_t: var({TONE_TOKENS[t]}, {col}); --_s: {col}; --_on: {on}; --_tl: {light}; --_p: {pastel}; }}")
    lines += [
        f".{c}__icon {{ display: grid; flex: none; place-items: center; height: calc(20px * var(--_fk)); color: color-mix(in srgb, var(--_t) 85%, var(--fg, #111318)); }}",
        f".{c}__content {{ display: grid; flex: 1; gap: 2px; min-width: 0; }}",
        f".{c}__title {{ margin: 0; color: var(--fg, #111318); font-weight: 600; }}",
        f".{c}__text {{ margin: 0; color: color-mix(in srgb, var(--fg, #111318) 78%, var(--bg, #fff)); }}",
        f".{c}__actions {{ display: flex; flex-wrap: wrap; align-items: center; gap: 8px 14px; margin-top: calc(8px * var(--_k)); }}",
        f".{c}__action {{ display: inline-flex; align-items: center; gap: 6px; box-sizing: border-box; min-height: calc(30px * var(--_k)); padding: 0 calc(10px * var(--_k)); border: 1px solid color-mix(in srgb, var(--_t) 35%, var(--line, #e5e7eb)); border-radius: 7px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; font-size: calc(13px * var(--_fk)); font-weight: 500; cursor: pointer; transition: background-color .15s; }}",
        f".{c}__action:hover:not(:disabled) {{ background: color-mix(in srgb, var(--_t) 10%, var(--bg, #fff)); }}",
        f".{c}__action:active:not(:disabled) {{ transform: translateY(1px); }}",
        f".{c}__action:disabled {{ cursor: progress; }}",
        f".{c}__link {{ color: color-mix(in srgb, var(--_t) 85%, var(--fg, #111318)); font-size: calc(13px * var(--_fk)); font-weight: 500; text-decoration: underline; text-underline-offset: 3px; text-decoration-thickness: 1px; }}",
        f".{c}__link:hover {{ text-decoration-thickness: 2px; }}",
        f".{c}__close {{ display: grid; flex: none; place-items: center; width: 28px; height: 28px; margin: -4px -6px -4px 0; margin-inline: 0 -6px; border: 0; border-radius: 6px; background: none; color: var(--muted, #6b7280); cursor: pointer; }}",
        f".{c}__close:hover {{ background: color-mix(in srgb, var(--fg, #111318) 8%, transparent); color: var(--fg, #111318); }}",
        f".{c} :is(.{c}__action, .{c}__close, .{c}__link):focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}",
        f".{c}__action:first-child:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}",
        f".{c}__spin {{ width: 12px; height: 12px; box-sizing: border-box; border: 2px solid currentColor; border-inline-end-color: transparent; border-radius: 50%; animation: {c}-spin .7s linear infinite; }}",
        f"@keyframes {c}-spin {{ to {{ transform: rotate(1turn); }} }}",
        # one line: title and text run together, the actions go to the end
        f".{c}--inline {{ align-items: center; max-width: none; }}",
        f".{c}--inline .{c}__content {{ display: flex; flex-wrap: wrap; align-items: center; gap: 4px 12px; }}",
        f".{c}--inline .{c}__text {{ flex: 1 1 220px; }}",
        f".{c}--inline .{c}__actions {{ margin: 0; }}",
        f".{c}--inline .{c}__icon {{ align-self: center; }}",
        f".{c}--s {{ --_k: .8; --_fk: .93; }}",
        f".{c}--l {{ --_k: 1.2; --_fk: 1.05; }}",
        f".{c}--l :is(.{c}__action, .{c}__close) {{ min-height: 44px; min-width: 44px; }}",
    ]
    lines += [x.replace("{c}", c) for x in L["rules"]]
    lines += [
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__action {{ transition: none; }} .{c}__action:active:not(:disabled) {{ transform: none; }} .{c}__spin {{ animation-duration: 2.4s; }} }}",
        f"@media (forced-colors: active) {{ .{c} {{ border: 1px solid CanvasText; }} .{c}__icon {{ color: CanvasText; }} :is(.{c}__action, .{c}__close, .{c}__link):focus-visible {{ outline-color: Highlight; }} }}",
    ]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
BASE = dict(tones=dict(
    info=dict(title="New version available", text="Reload to get the latest features and fixes.", action="Reload", busy="Reloading…", link="What’s new"),
    success=dict(title="Invoice sent", text="INV-2041 was emailed to billing@northwind.com.", action="Undo", busy="Undoing…", link="View invoice"),
    warning=dict(title="Your trial ends in 3 days", text="Add a payment method to keep your projects and data.", action="Add payment method", busy="Opening…", link="See plans"),
    danger=dict(title="Payment failed", text="We couldn’t charge the card ending 4242. Update it to keep access to your workspace.", action="Update card", busy="Opening…", link="Contact support")),
    close_label="Dismiss", href="#details")


def render(look, m, uid="notice"):
    """HTML for one look in one state. m is BASE updated with the tone, layout, size, arrival, state, content and parts."""
    m = {**BASE, **m}
    c = f"alert-{look['id']}"
    tone = m.get("tone") or "info"
    t = m["tones"][tone]
    mods = f" {c}--{tone}"
    if m.get("inline"):
        mods += f" {c}--inline"
    if m.get("size") and m["size"] != "m":
        mods += f" {c}--{m['size']}"
    attrs = [f'class="{c}{mods}"']
    if not m.get("static"):
        attrs.append('role="alert"' if tone == "danger" else 'role="status"')
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    out = [f'<div {" ".join(attrs)}>']
    if m.get("icon"):
        out.append(f'  <span class="{c}__icon">{SVG.format(cls="", s=20, p=ICONS[tone])}</span>')
    body = ""
    if m.get("title_on"):
        body += f'<p class="{c}__title">{_h.escape(t["title"])}</p>'
    body += f'<p class="{c}__text">{_h.escape(t["text"])}</p>'
    if m.get("actions"):
        if m.get("busy"):
            btn = f'<button class="{c}__action" type="button" disabled><span class="{c}__spin" aria-hidden="true"></span>{_h.escape(t["busy"])}</button>'
        else:
            btn = f'<button class="{c}__action" type="button">{_h.escape(t["action"])}</button>'
        body += f'<div class="{c}__actions">{btn}<a class="{c}__link" href="{m["href"]}">{_h.escape(t["link"])}</a></div>'
    out.append(f'  <div class="{c}__content">{body}</div>')
    if m.get("close"):
        out.append(f'  <button class="{c}__close" type="button" aria-label="{_h.escape(m["close_label"])}">{SVG.format(cls="", s=16, p=ICONS["x"])}</button>')
    out.append("</div>")
    return "\n".join(out)


def named(html):
    """Every button has a name, and the tone is in words: a title or text is always there."""
    buttons = _re.findall(r"<button [^>]*>.*?</button>", html)
    return ('__text">' in html and _re.search(r'__text">[^<]+', html) is not None
            and all('aria-label="' in b.split(">")[0] or _re.sub(r"<[^>]+>", "", b).strip() for b in buttons))


REQUIRED_CSS = ("--info", "--success", "--warning", "--danger", "__icon", "__title", "__actions", "__close", "__link", ":hover",
                "focus-visible", ":active", "--inline", "--s ", "--l ", "__spin", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover", m=dict(actions=True), force="hover"),
    dict(id="focus", name="Focus", m=dict(actions=True), force="focus"),
    dict(id="pressed", name="Pressed", m=dict(actions=True), force="active"),
    dict(id="working", name="Working", m=dict(actions=True, busy=True)),
]
PARITY_STATES = ("default", "working")


def _tones(**kw):
    return {t: dict(zip(("title", "text", "action", "busy", "link"), kw[t])) for t in TONES}


CONTENT = [
    dict(id="long", name="Long text", m=dict(tones=_tones(
        info=("A new version of the workspace is available with changes to billing and reporting",
              "Reload to get the latest features and fixes. Anything you haven't saved in open forms will be kept, but filters on the Reports page will reset to their defaults.",
              "Reload now", "Reloading…", "Read the release notes"),
        success=("Invoice INV-2041 sent to Northwind Traders International Holdings",
                 "It was emailed to billing@northwind-traders-international.com and accounts-payable@northwind-traders-international.com with the PDF attached.",
                 "Undo", "Undoing…", "View invoice and delivery status"),
        warning=("Your trial of the Business plan ends in 3 days, on Friday 14 March",
                 "Add a payment method to keep your 12 projects, 318 files and the integrations with Stripe, NetSuite and Salesforce running after the trial.",
                 "Add payment method", "Opening…", "Compare plans and pricing"),
        danger=("Payment failed for the Business plan (annual, 24 seats)",
                "We couldn’t charge the Visa card ending 4242 for $5,760.00. Update the card within 7 days to keep access to your workspace and its data.",
                "Update card", "Opening…", "Contact billing support")))),
    dict(id="translated", name="Translated (+30%)", m=dict(close_label="Schließen", tones=_tones(
        info=("Neue Version verfügbar", "Laden Sie neu, um die neuesten Funktionen und Korrekturen zu erhalten.", "Neu laden", "Wird neu geladen…", "Neuigkeiten"),
        success=("Rechnung gesendet", "INV-2041 wurde an billing@northwind.com gesendet.", "Rückgängig machen", "Wird rückgängig gemacht…", "Rechnung anzeigen"),
        warning=("Ihr Testzeitraum endet in 3 Tagen", "Fügen Sie eine Zahlungsmethode hinzu, um Ihre Projekte und Daten zu behalten.", "Zahlungsmethode hinzufügen", "Wird geöffnet…", "Tarife ansehen"),
        danger=("Zahlung fehlgeschlagen", "Die Karte mit der Endung 4242 konnte nicht belastet werden. Aktualisieren Sie sie, um den Zugriff zu behalten.", "Karte aktualisieren", "Wird geöffnet…", "Support kontaktieren")))),
    dict(id="rtl", name="Right to left", m=dict(dir="rtl", close_label="إغلاق", tones=_tones(
        info=("يتوفر إصدار جديد", "أعد التحميل للحصول على أحدث الميزات والإصلاحات.", "إعادة التحميل", "جارٍ إعادة التحميل…", "ما الجديد"),
        success=("تم إرسال الفاتورة", "تم إرسال INV-2041 إلى billing@northwind.com.", "تراجع", "جارٍ التراجع…", "عرض الفاتورة"),
        warning=("تنتهي فترتك التجريبية خلال 3 أيام", "أضف طريقة دفع للاحتفاظ بمشاريعك وبياناتك.", "إضافة طريقة دفع", "جارٍ الفتح…", "عرض الخطط"),
        danger=("فشل الدفع", "تعذر تحصيل المبلغ من البطاقة المنتهية بـ 4242. حدّثها للاحتفاظ بالوصول.", "تحديث البطاقة", "جارٍ الفتح…", "التواصل مع الدعم")))),
]

CONTROLS = [
    dict(id="tone", name="Tone", default="info", options=[
        dict(id="info", name="Info", m={}),
        dict(id="success", name="Success", m=dict(tone="success")),
        dict(id="warning", name="Warning", m=dict(tone="warning")),
        dict(id="danger", name="Error", m=dict(tone="danger"))]),
    dict(id="layout", name="Layout", default="stacked", options=[
        dict(id="stacked", name="Stacked", m={}),
        dict(id="inline", name="One line", m=dict(inline=True))]),
    dict(id="size", name="Size", default="m", options=[
        dict(id="s", name="S", m=dict(size="s")),
        dict(id="m", name="M", m={}),
        dict(id="l", name="L", m=dict(size="l"))]),
    dict(id="arrival", name="Arrives", default="live", options=[
        dict(id="live", name="After an action", m={}),
        dict(id="static", name="With the page", m=dict(static=True))]),
]

PARTS = [
    dict(id="icon", name="Icon", m=dict(icon=True), on=True),
    dict(id="title", name="Title", m=dict(title_on=True), on=True),
    dict(id="actions", name="Actions", m=dict(actions=True)),
    dict(id="close", name="Dismiss button", m=dict(close=True)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Text", "says what happened")
WIDTH_LABEL = "Container width"
ANATOMY_DEMO = dict(icon=True, title_on=True, actions=True, close=True, tone="warning")
ANATOMY_BOX = ""
ANATOMY_SIDES = {"__icon": "left", "__title": "top", "__text": "left", "__action": "bottom", "__link": "bottom", "__close": "right"}
ANATOMY_PICK = {}
FORCE_FIRST = ("__action", "__action", ":first-child")


def tile(L):
    """The look tile: an icon dot and two grey bars in the info tone, drawn inert."""
    c = f"alert-{L['id']}"
    bar = '<span class="lk__bar"></span>'
    return (f'<span class="{c} {c}--info {c}--s"><span class="{c}__icon">{SVG.format(cls="", s=14, p=ICONS["info"])}</span>'
            f'<span class="{c}__content">{bar}{bar}</span></span>')


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-alert.js composes the same way; tools/check.py compares the two."""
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
    """What render-alert.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
_FULL = dict(icon=True, title_on=True)
EDGES = [
    dict(id="long-text", title="Long titles and text", why="Real messages name the invoice, the customer and the amount; an alert sized for “Saved” overflows.",
         rule="Let the title and text wrap; keep the icon at the top and the dismiss button in its corner.",
         ms=[dict(CONTENT[0]["m"], tone="danger", actions=True, close=True, **_FULL)], wide=True),
    dict(id="translation", title="30% longer when translated", why="German actions run 30–40% longer, and a row of actions sized for English overflows.",
         rule="Let the actions wrap onto a second line; never truncate an action.",
         ms=[dict(CONTENT[1]["m"], tone="warning", actions=True, **_FULL)]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the icon, the dismiss button and the action order all mirror.",
         rule="Lay it out with flex and logical properties so it mirrors itself.",
         ms=[dict(CONTENT[2]["m"], tone="success", actions=True, close=True, **_FULL)]),
    dict(id="not-colour", title="Not colour alone", why="Red and green look the same to about 1 in 12 men, and forced colours remove the tint entirely.",
         rule="Every tone has its own icon shape and words that say it: “Payment failed”, not a red box saying “Card ending 4242”.",
         ms=[dict(tone="success", **_FULL), dict(tone="danger", **_FULL)]),
    dict(id="live-region", title="Announcing it", why="An alert that appears without a role is never heard; one with role=\"alert\" on page load interrupts people on arrival.",
         rule="role=\"status\" for news, role=\"alert\" for failures, and only when the message is inserted after an action. Messages that come with the page get no role.",
         ms=[dict(tone="info", static=True, **_FULL)]),
    dict(id="placement", title="Near what it's about", why="A message at the top of a long page about a field at the bottom is never connected to it.",
         rule="Put the alert next to the thing it describes: above the form it blocks, under the table it's about. Page-wide news goes in a banner.",
         ms=[dict(tone="warning", inline=True, icon=True)], wide=True),
    dict(id="banner", title="Page-wide banners", why="A boxed alert in the middle of a page reads like part of the content, not news about the whole app.",
         rule="Use the one-line layout at full width, docked under the app header, with one action and a dismiss button.",
         ms=[dict(tone="info", inline=True, icon=True, actions=True, close=True)], wide=True),
    dict(id="dismiss", title="Dismissing", why="An unnamed ✕ is read as “button”, and failures people can dismiss unread come back as support tickets.",
         rule="Name it “Dismiss”. Let people dismiss news; keep failures until the problem is fixed.",
         ms=[dict(tone="success", close=True, icon=True)]),
    dict(id="timing", title="Toasts that disappear", why="A toast with an Undo that vanishes after 4 seconds is gone before a screen reader user reaches it.",
         rule="Don't time out messages with actions. If a toast must disappear, give it at least 6 seconds, pause it on hover and focus, and keep the action elsewhere too.",
         ms=[dict(tone="success", actions=True, close=True, icon=True)]),
    dict(id="focus", title="Leave focus alone", why="Moving focus to a success message pulls people out of what they were doing.",
         rule="Don't move focus to a status. Move it only for a failure that blocks the task, and then to the first thing to fix.",
         ms=[dict(tone="info", icon=True)]),
    dict(id="stacking", title="Several at once", why="Five alerts stacked at the top of a form push the form off the screen, and the most important one gets lost.",
         rule="Show the most severe one, or group them in one alert with a list. Order failures before warnings before news.",
         ms=[dict(tone="danger", icon=True, title_on=True), dict(tone="warning", icon=True)]),
    dict(id="narrow", title="Narrow screens", why="A one-line alert with an action squeezes its text into a sliver on a phone.",
         rule="Let the one-line layout wrap: the text takes the line and the actions drop below it.",
         ms=[dict(tone="warning", inline=True, icon=True, actions=True, width="narrow")]),
    dict(id="working", title="While an action works", why="An action that gives no feedback gets pressed again and again.",
         rule="Disable it, show a spinner and say what's happening (“Undoing…”); the live region announces the change.",
         ms=[dict(tone="success", actions=True, busy=True, icon=True)]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove the tint and the coloured icon, so tones look alike.",
         rule="Under forced-colors: active give every alert a CanvasText border; the icon shape and the words still tell the tones apart.",
         ms=[dict(tone="danger", icon=True, title_on=True)]),
    dict(id="reduced-motion", title="Reduced motion", why="Toasts that slide and spinners that whirl are motion people may have asked not to see.",
         rule="Under prefers-reduced-motion show alerts without sliding and slow the spinner right down.",
         ms=[dict(tone="info", actions=True, busy=True, icon=True)]),
]

SPEC = dict(
    use=["Telling people what just happened: saved, sent, failed.",
         "Warning about something that will happen: a trial ending, a limit close.",
         "News about the whole app: maintenance, a new version."],
    avoid=[("An error on one field", "the field's own error message"),
           ("A decision that must be made first", "a dialog"),
           ("Permanent help text", "a hint or a callout in the page"),
           ("Marketing", "a card or a banner people can ignore")],
    anatomy=[("Icon", "__icon", "Optional", "A different shape per tone, so the tone never rests on colour."),
             ("Title", "__title", "Optional", "What happened, in a few words: “Payment failed”."),
             ("Text", "__text", "Required", "The detail and what to do next."),
             ("Action", "__action", "Optional", "One button that fixes or undoes it."),
             ("Link", "__link", "Optional", "Where to read more."),
             ("Dismiss", "__close", "Optional", "A ✕ named “Dismiss”.")],
    keys=[("Tab", "Reaches the action, the link, then Dismiss, in reading order."),
          ("Enter / Space", "Press the focused button.")],
    sr=[("Status", "Read when it appears, after the current sentence: “Invoice sent. INV-2041 was emailed…”"),
        ("Alert", "Read at once, interrupting: “Payment failed. We couldn't charge…”"),
        ("With the page", "Read in order with the content, with no announcement."),
        ("Dismiss", "“Dismiss, button.”")],
    responsive=[("Width", "Full width up to 560px; banners take the whole row."),
                ("Narrow screens", "The one-line layout wraps: actions drop under the text."),
                ("Touch", "Size L gives 44px actions and a 44px dismiss button."),
                ("Zoom 200%", "Everything wraps; nothing is truncated."),
                ("High contrast", "Every alert keeps a CanvasText border and its icon.")],
    dos=[(dict(tone="danger", tones=dict(BASE["tones"], danger=dict(BASE["tones"]["danger"], title="Error", text="Something went wrong."))),
          "Don't say “Something went wrong”.", dict(tone="danger", title_on=True), "Do say what failed and what to do."),
         (dict(tone="success"), "Don't rely on the colour to say it worked.",
          dict(tone="success", icon=True, title_on=True), "Do add the icon and the words."),
         (dict(tone="info", actions=True, close=True, title_on=True, icon=True, size="s", inline=True), "Don't cram everything into one line.",
          dict(tone="info", actions=True, title_on=True, icon=True), "Do let it stack when it has an action."),
         (dict(tone="danger", close=True, icon=True, title_on=True), "Don't let people dismiss a failure they haven't fixed.",
          dict(tone="danger", actions=True, icon=True, title_on=True), "Do offer the fix instead.")],
)
