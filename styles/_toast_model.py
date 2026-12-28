"""Toasts, covered end to end: the toast region and the toasts it holds. One anatomy, six looks, five tones, three
placements, an action, a dismiss button, a timer that pauses, every state and the edge cases transient messages hit.
Alerts cover messages that stay on the page; this covers the ones that come and go. Rendered by render() here and,
in the browser, by src/assets/js/render-toast.js (a line-for-line port; tools/check.py compares the two).

Anatomy:  <section class="toast-{look}[ --top|--center]" aria-label="Notifications" [dir]>
            <div __stack aria-live="polite">
              [<div __toast __toast--neutral>…older…</div>]
              <div __toast __toast--{tone}>
                <span __icon>svg</span>
                <div __content><p __text>…</p>[<p __detail>…</p>]</div>
                [<button __action type="button">Undo</button>]  (aria-disabled + __spin while it runs)
                [<button __close type="button" aria-label="Dismiss">]
                [<span __timer aria-hidden="true">]
              </div>
            </div>
          </section>
The region is in the page from the start, empty; your code adds a toast to __stack and removes it after the timeout,
so screen readers announce it without moving focus. The timer bar pauses while the pointer or focus is on the toast;
pause your timeout the same way (mouseenter/focusin). Failures don't time out.
"""
import html as _h
import re as _re

SVG = '<svg{cls} aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {"neutral": '<rect x="3" y="4" width="18" height="5" rx="1"/><path d="M5 9v10h14V9M10 13h4"/>',
         "info": '<circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 8h.01"/>',
         "success": '<circle cx="12" cy="12" r="9"/><path d="m8 12.5 2.5 2.5L16 9.5"/>',
         "warning": '<path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0Z"/><path d="M12 9v4M12 17h.01"/>',
         "danger": '<circle cx="12" cy="12" r="9"/><path d="M12 8v5M12 16h.01"/>',
         "x": '<path d="M18 6 6 18M6 6l12 12"/>'}
TONES = ("neutral", "info", "success", "warning", "danger")
# tone: (colour on light surfaces, colour on the inverted toast); all hold 3:1 as icons and 4.5:1 as action text
TONE_VARS = {"neutral": ("#5d6679", "#c3c8d2"), "info": ("#2f62e8", "#8fb0ff"), "success": ("#067647", "#75e0a7"),
             "warning": ("#b54708", "#fec84b"), "danger": ("#b42318", "#fda29b")}


def icon(name, size=16, cls=""):
    return SVG.format(cls=f' class="{cls}"' if cls else "", s=size, p=ICONS[name])


# ------------------------------------------------------------------ looks (the skin over the anatomy)
LIFT = "0 12px 32px -12px rgba(16, 24, 40, .28), 0 2px 6px -2px rgba(16, 24, 40, .1)"
LOOKS = [
    dict(id="classic", name="Classic", family="Standard", rules=[
        ".{c}__toast { border: 1px solid var(--line, #e5e7eb); border-radius: 14px; background: var(--bg, #fff); box-shadow: " + LIFT + "; }",
        # the tone in a 32px tinted square, centred on the first line of text
        ".{c}__icon { width: 32px; height: 32px; margin-block: 2px; border-radius: 10px; background: color-mix(in srgb, var(--_t) 12%, transparent); }"],
     note="The reference toast: a raised card in the page's colours with the tone on the icon. Fits any product."),
    dict(id="accent", name="Accent bar", family="Standard", rules=[
        ".{c}__toast { border: 1px solid var(--line, #e5e7eb); border-inline-start: 4px solid var(--_t); border-radius: 12px; background: var(--bg, #fff); box-shadow: " + LIFT + "; }"],
     note="A thick edge in the tone, so a stack of toasts can be told apart at a glance; the icon and words still say it."),
    dict(id="soft", name="Soft", family="Tinted", rules=[
        ".{c}__toast { border: 1px solid color-mix(in srgb, var(--_t) 30%, var(--bg, #fff)); border-radius: 14px; background: color-mix(in srgb, var(--_t) 9%, var(--bg, #fff)); box-shadow: " + LIFT + "; }",
        ".{c}__detail { color: color-mix(in srgb, var(--muted, #666e7b) 75%, var(--fg, #111318)); }",
        ".{c}__action { color: color-mix(in srgb, var(--accent, #2f62e8) 80%, var(--fg, #111318)); }",
        ".{c}__action:hover { background: color-mix(in srgb, var(--_t) 14%, transparent); }"],
     note="A light tint of the tone with text in the page's colours: for products where every message carries a tone."),
    dict(id="inverted", name="Inverted", family="Inverted", rules=[
        ".{c}__toast { --_t: var(--_ti); border-radius: 14px; background: #1d2027; color: #f3f4f6; box-shadow: 0 12px 32px -12px rgba(0, 0, 0, .45), 0 0 0 1px rgba(255, 255, 255, .06); }",
        ".{c} :is(.{c}__detail, .{c}__close) { color: #b4bac6; }",
        ".{c}__icon { color: var(--_t); }",
        ".{c}__action { color: #8fb0ff; }",
        ".{c} :is(.{c}__action, .{c}__close):hover { background: rgba(255, 255, 255, .1); color: #fff; }",
        ".{c} :is(.{c}__action, .{c}__close):active { background: rgba(255, 255, 255, .16); }"],
     note="Its own near-black card that stands out over light and dark pages alike: the classic snackbar."),
    dict(id="pill", name="Pill", family="Minimal", rules=[
        ".{c}__toast { padding-inline: 18px 10px; border: 1px solid var(--line, #e5e7eb); border-radius: 28px; background: var(--bg, #fff); box-shadow: " + LIFT + "; }",
        ".{c} :is(.{c}__action, .{c}__close) { border-radius: 999px; }"],
     note="Fully rounded and compact: short confirmations in consumer and mobile-first products."),
    dict(id="brutalist", name="Brutalist", family="Playful", rules=[
        '.{c}__toast { border: 2px solid var(--fg, #111318); border-radius: 0; background: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); color: var(--fg, #111318); box-shadow: 4px 4px 0 var(--fg, #111318); font-family: ui-monospace, "SF Mono", Menlo, monospace; }',
        ".{c} :is(.{c}__detail, .{c}__close) { color: color-mix(in srgb, var(--fg, #111318) 66%, #757167); }",
        ".{c}__icon { color: var(--fg, #111318); }",
        ".{c}__action { border: 2px solid var(--fg, #111318); border-radius: 0; background: var(--fg, #111318); color: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); }",
        ".{c}__action:hover { background: #333; color: #fffdf5; }",
        ".{c}__action:active { transform: translate(2px, 2px); }",
        ".{c}__close { border-radius: 0; }",
        ".{c}__timer { background: var(--fg, #111318); color: var(--bg, #ffffff); }"],
     note="Its own cream card, 2px frame and hard shadow; its own colours in light mode and the page's in dark mode."),
]
FAMILIES = ["Standard", "Tinted", "Inverted", "Minimal", "Playful"]


def look_css(L):
    c = f"toast-{L['id']}"
    A = "var(--accent, #2f62e8)"
    lines = [
        f".{c} {{ --_w: 360px; --_fy: 8px; position: fixed; z-index: 1000; inset-block: auto max(16px, env(safe-area-inset-bottom)); inset-inline: auto 16px; box-sizing: border-box; width: var(--_w); max-width: calc(100vw - 32px); margin: 0; color: var(--fg, #111318); font-size: 14px; line-height: 1.4; text-align: start; pointer-events: none; }}",
        f".{c}--top {{ --_fy: -8px; inset-block: max(16px, env(safe-area-inset-top)) auto; }}",
        f".{c}--center {{ inset-inline: 0; margin-inline: auto; }}",
        f".{c}__stack {{ display: flex; flex-direction: column; gap: 8px; }}",
        f".{c}--top .{c}__stack {{ flex-direction: column-reverse; }}",
        f".{c}__toast {{ --_t: var(--_tl); position: relative; display: flex; align-items: flex-start; gap: 8px; box-sizing: border-box; width: 100%; padding-block: 10px; padding-inline: 16px 10px; overflow: hidden; overflow-wrap: break-word; pointer-events: auto; animation: {c}-in .2s ease-out; }}",
        f"@keyframes {c}-in {{ from {{ opacity: 0; transform: translateY(var(--_fy)); }} }}",
    ]
    for t in TONES:
        light, dark = TONE_VARS[t]
        lines.append(f".{c}__toast--{t} {{ --_tl: {light}; --_ti: {dark}; }}")
    lines += [
        f".{c}__icon {{ display: grid; flex: none; place-items: center; width: 20px; height: 20px; margin-block: 8px; margin-inline-end: 4px; color: color-mix(in srgb, var(--_t) 75%, var(--fg, #111318)); }}",
        f".{c}__content {{ flex: 1; min-width: 0; padding-block: 8px; }}",
        f".{c}__text {{ margin: 0; font-weight: 600; letter-spacing: -.005em; }}",
        f".{c}__detail {{ margin: 4px 0 0; color: var(--muted, #666e7b); font-size: 13px; }}",
        f".{c}__action {{ display: inline-flex; flex: none; align-items: center; gap: 6px; min-height: 36px; padding: 0 10px; border: 0; border-radius: 8px; background: none; color: {A}; font: inherit; font-weight: 600; white-space: nowrap; cursor: pointer; transition: background-color .15s; }}",
        f".{c}__action:hover {{ background: var(--bg-2, #f4f5f7); }}",
        f".{c}__action:active {{ background: color-mix(in srgb, currentColor 16%, transparent); }}",
        f'.{c}__action[aria-disabled="true"] {{ cursor: progress; }}',
        f".{c}__close {{ display: grid; flex: none; place-items: center; width: 36px; height: 36px; padding: 0; border: 0; border-radius: 8px; background: none; color: var(--muted, #666e7b); cursor: pointer; transition: background-color .15s, color .15s; }}",
        f".{c}__close:hover {{ background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); }}",
        f".{c}__close:active {{ background: color-mix(in srgb, currentColor 16%, transparent); }}",
        f".{c} :is(.{c}__action, .{c}__close):focus-visible {{ outline: 2px solid {A}; outline-offset: 2px; }}",
        f".{c}__action:focus-visible {{ outline: 2px solid {A}; outline-offset: 2px; }}",
        f".{c}__spin {{ width: 12px; height: 12px; box-sizing: border-box; border: 2px solid currentColor; border-inline-end-color: transparent; border-radius: 50%; animation: {c}-spin .7s linear infinite; }}",
        f"@keyframes {c}-spin {{ to {{ transform: rotate(1turn); }} }}",
        # the timer drains over the time your code waits, and pauses with it while the toast has the pointer or focus
        f".{c}__timer {{ position: absolute; inset-inline: 0; bottom: 0; height: 3px; background: color-mix(in srgb, var(--_t) 70%, transparent); transform-origin: left; animation: {c}-drain 6s linear forwards; }}",
        f".{c}__timer:dir(rtl) {{ transform-origin: right; }}",
        f".{c}__toast:hover .{c}__timer, .{c}__toast:focus-within .{c}__timer {{ animation-play-state: paused; }}",
        f"@keyframes {c}-drain {{ to {{ transform: scaleX(0); }} }}",
        # phones: full width, docked to the bottom
        f"@media (max-width: 480px) {{ .{c} {{ inset-inline: 8px; width: auto; max-width: none; margin-inline: 0; }} }}",
    ]
    lines += [x.replace("{c}", c) for x in L["rules"]]
    lines += [
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__toast {{ animation: none; }} .{c}__timer {{ animation: none; }} .{c}__spin {{ animation-duration: 2.4s; }} .{c} :is(.{c}__action, .{c}__close) {{ transition: none; }} }}",
        f"@media (forced-colors: active) {{ .{c}__toast {{ border: 1px solid CanvasText; }} .{c}__icon {{ color: CanvasText; }} .{c} :is(.{c}__action, .{c}__close):focus-visible {{ outline-color: Highlight; }} .{c}__timer {{ background: CanvasText; forced-color-adjust: none; }} }}",
    ]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
BASE = dict(texts=dict(neutral="3 invoices archived.", info="A new version is available.", success="Invoice INV-2041 sent to Acme Corp.",
                       warning="You’re offline. Changes will sync when you reconnect.", danger="Couldn’t send invoice INV-2041."),
            details=dict(neutral="They stay in Archived for 30 days.", info="Version 4.2 fixes the CSV export.", success="A copy went to billing@acme.example.",
                         warning="Last synced 2 minutes ago.", danger="The mail server didn’t respond."),
            actions=dict(neutral="Undo", info="Reload", success="View", warning="Retry", danger="Retry"),
            busy=dict(neutral="Restoring…", info="Reloading…", success="Opening…", warning="Retrying…", danger="Retrying…"),
            older=["Export ready: invoices-march.csv", "Filter saved as “Overdue this month”."],
            region="Notifications", close_label="Dismiss")


def render(look, m, uid="toast"):
    """HTML for the region with one toast (or a stack) in one state. m is BASE updated with the tone, placement,
    state, content and parts."""
    m = {**BASE, **m}
    c = f"toast-{look['id']}"
    tone = m.get("tone") or "neutral"
    busy = bool(m.get("working"))
    mods = ""
    if m.get("place") in ("top", "center"):
        mods += f" {c}--{m['place']}"
    attrs = [f'class="{c}{mods}"', f'aria-label="{_h.escape(m["region"])}"']
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    close = (f'<button class="{c}__close" type="button" aria-label="{_h.escape(m["close_label"])}">{icon("x", 16)}</button>'
             if m.get("close_on") else "")
    out = [f'<section {" ".join(attrs)}>', f'  <div class="{c}__stack" aria-live="polite">']
    if m.get("stack"):
        for text in m["older"]:
            out.append(f'    <div class="{c}__toast {c}__toast--neutral"><span class="{c}__icon">{icon("neutral", 18)}</span>'
                       f'<div class="{c}__content"><p class="{c}__text">{_h.escape(text)}</p></div>{close}</div>')
    body = f'<span class="{c}__icon">{icon(tone, 18)}</span><div class="{c}__content"><p class="{c}__text">{_h.escape(m["texts"][tone])}</p>'
    if m.get("detail_on"):
        body += f'<p class="{c}__detail">{_h.escape(m["details"][tone])}</p>'
    body += "</div>"
    if m.get("action_on"):
        if busy:
            body += f'<button class="{c}__action" type="button" aria-disabled="true"><span class="{c}__spin" aria-hidden="true"></span>{_h.escape(m["busy"][tone])}</button>'
        else:
            body += f'<button class="{c}__action" type="button">{_h.escape(m["actions"][tone])}</button>'
    body += close
    if m.get("timer_on") and tone != "danger" and not busy:
        body += f'<span class="{c}__timer" aria-hidden="true"></span>'
    out.append(f'    <div class="{c}__toast {c}__toast--{tone}">{body}</div>')
    out += ["  </div>", "</section>"]
    return "\n".join(out)


def named(html):
    """The region is named, and every button has a name."""
    top = _re.search(r"<section [^>]*>", html)
    if not top or not _re.search(r'aria-label="[^"]+"', top.group(0)):
        return False
    buttons = _re.findall(r"<button [^>]*>.*?</button>", html)
    return all('aria-label="' in b.split(">")[0] or _re.sub(r"<[^>]+>", "", b).strip() for b in buttons)


REQUIRED_CSS = ("__toast--neutral", "__toast--info", "__toast--success", "__toast--warning", "__toast--danger", "__action", "__close",
                "__timer", "__detail", "__spin", "--top", "--center", "focus-within", "focus-visible", ":hover", ":active",
                "aria-disabled", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="pressed", name="Pressed", m={}, force="active"),
    dict(id="working", name="Working", m=dict(working=True)),
    dict(id="stacked", name="Stacked", m=dict(stack=True)),
]
PARITY_STATES = ("default", "working", "stacked")


def _tones(**kw):
    return {t: kw[t] for t in TONES}


CONTENT = [
    dict(id="long", name="Long text", m=dict(
        texts=_tones(neutral="3 invoices archived: INV-2041, INV-2042 and INV-2057 for Acme Corporation (EMEA holding).",
                     info="A new version of the billing workspace is available with changes to exports and reports.",
                     success="Invoice INV-2041 for the Q3 platform subscription was sent to Acme Corporation’s finance team.",
                     warning="You’re offline. 14 changes to invoices and customers will sync as soon as you reconnect.",
                     danger="Couldn’t send invoice INV-2041 to Acme Corporation’s finance team at billing@acme.example."),
        details=_tones(neutral="They stay in Archived for 30 days, then they’re deleted for everyone on the team.",
                       info="Version 4.2 fixes the CSV export, adds VAT reports and changes how credit notes are numbered.",
                       success="A copy went to billing@acme.example and to the account manager, Priya Nair.",
                       warning="Last synced 2 minutes ago. Don’t close this tab until the changes are saved.",
                       danger="The mail server didn’t respond after three attempts. Nothing was sent.") )),
    dict(id="translated", name="Translated (+30%)", m=dict(
        texts=_tones(neutral="3 Rechnungen archiviert.", info="Eine neue Version ist verfügbar.", success="Rechnung INV-2041 an Acme GmbH gesendet.",
                     warning="Sie sind offline. Änderungen werden synchronisiert, sobald Sie wieder verbunden sind.", danger="Rechnung INV-2041 konnte nicht gesendet werden."),
        details=_tones(neutral="Sie bleiben 30 Tage im Archiv.", info="Version 4.2 behebt den CSV-Export.", success="Eine Kopie ging an billing@acme.example.",
                       warning="Zuletzt vor 2 Minuten synchronisiert.", danger="Der Mailserver hat nicht geantwortet."),
        actions=_tones(neutral="Rückgängig", info="Neu laden", success="Anzeigen", warning="Wiederholen", danger="Wiederholen"),
        busy=_tones(neutral="Wird wiederhergestellt…", info="Wird geladen…", success="Wird geöffnet…", warning="Wird wiederholt…", danger="Wird wiederholt…"),
        older=["Export bereit: rechnungen-maerz.csv", "Filter als „Diesen Monat überfällig“ gespeichert."],
        region="Benachrichtigungen", close_label="Schließen")),
    dict(id="rtl", name="Right to left", m=dict(dir="rtl",
        texts=_tones(neutral="تمت أرشفة 3 فواتير.", info="يتوفر إصدار جديد.", success="أُرسلت الفاتورة INV-2041 إلى شركة أكمي.",
                     warning="أنت غير متصل. ستتم مزامنة التغييرات عند إعادة الاتصال.", danger="تعذر إرسال الفاتورة INV-2041."),
        details=_tones(neutral="تبقى في الأرشيف لمدة 30 يومًا.", info="يصلح الإصدار 4.2 تصدير CSV.", success="أُرسلت نسخة إلى billing@acme.example.",
                       warning="آخر مزامنة قبل دقيقتين.", danger="لم يستجب خادم البريد."),
        actions=_tones(neutral="تراجع", info="إعادة التحميل", success="عرض", warning="إعادة المحاولة", danger="إعادة المحاولة"),
        busy=_tones(neutral="جارٍ الاستعادة…", info="جارٍ التحميل…", success="جارٍ الفتح…", warning="جارٍ إعادة المحاولة…", danger="جارٍ إعادة المحاولة…"),
        older=["التصدير جاهز: invoices-march.csv", "تم حفظ عامل التصفية باسم «متأخرة هذا الشهر»."],
        region="الإشعارات", close_label="إغلاق")),
]

CONTROLS = [
    dict(id="tone", name="Tone", default="neutral", options=[
        dict(id="neutral", name="Neutral", m={}),
        dict(id="info", name="Info", m=dict(tone="info")),
        dict(id="success", name="Success", m=dict(tone="success")),
        dict(id="warning", name="Warning", m=dict(tone="warning")),
        dict(id="danger", name="Error", m=dict(tone="danger"))]),
    dict(id="place", name="Placement", default="end", options=[
        dict(id="end", name="Bottom end", m={}),
        dict(id="center", name="Bottom centre", m=dict(place="center")),
        dict(id="top", name="Top end", m=dict(place="top"))]),
]

PARTS = [
    dict(id="action", name="Action", m=dict(action_on=True), on=True),
    dict(id="close", name="Dismiss button", m=dict(close_on=True), on=True),
    dict(id="timer", name="Timer", m=dict(timer_on=True), on=True),
    dict(id="detail", name="Second line", m=dict(detail_on=True)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Icon and text", "say what happened")
WIDTH_LABEL = "Container width"
ANATOMY_DEMO = dict(action_on=True, close_on=True, timer_on=True, detail_on=True)
ANATOMY_BOX = "__toast"
ANATOMY_SIDES = {"__icon": "left", "__text": "top", "__detail": "bottom", "__action": "top", "__close": "right", "__timer": "bottom"}
ANATOMY_PICK = {}
INLINE = True  # the region keeps its own width: centre it on the canvas
FORCE_FIRST = ("__action", "__action", "")


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-toast.js composes the same way; tools/check.py compares the two."""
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
    """What render-toast.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


ON = dict(action_on=True, close_on=True, timer_on=True)

# ------------------------------------------------------------------ edge cases (shown once, in any look)
EDGES = [
    dict(id="long-text", title="Long messages", why="Record names and counts make toasts long, and a toast that truncates hides the one word that mattered.",
         rule="Keep it to one sentence and let it wrap; never cut it off with an ellipsis. Put anything longer on the page, not in a toast.",
         ms=[dict(CONTENT[0]["m"], **ON, detail_on=True)]),
    dict(id="translation", title="30% longer when translated", why="“Undo” becomes “Rückgängig”: an action sized for English pushes the text into a narrow column.",
         rule="Keep the action to one word; the text wraps and the action never does.",
         ms=[dict(CONTENT[1]["m"], **ON)]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the region moves to the other corner and the toast mirrors.",
         rule="Place the region with inset-inline and lay the toast out with logical properties; the timer drains towards the start.",
         ms=[dict(CONTENT[2]["m"], **ON)]),
    dict(id="live-region", title="Announced without moving focus", why="A toast added to a new element isn't read at all; one that grabs focus throws keyboard users out of their work.",
         rule="Put the empty region in the page when it loads and add toasts to its aria-live=\"polite\" stack. Never move focus to a toast.",
         ms=[dict(ON)]),
    dict(id="timing", title="Time to read and act", why="A toast that disappears after 3 seconds is gone before a slow reader, a magnifier user or a screen reader user gets to it (WCAG 2.2.1).",
         rule="Wait at least 6 seconds, plus a second for every 10 words; pause while the pointer or focus is on the toast, and resume when it leaves.",
         ms=[dict(ON, detail_on=True)]),
    dict(id="undo", title="Undo instead of “Are you sure?”", why="A confirmation dialog for every archive slows down the 99% who meant it.",
         rule="Do the reversible action at once and offer Undo in the toast. Keep a second way back (Archived) for people who miss it.",
         ms=[dict(ON)]),
    dict(id="failures", title="Failures don't time out", why="An error that vanishes after 6 seconds leaves people unsure whether anything was sent.",
         rule="Error toasts have no timer and stay until dismissed or retried. If the failure blocks the work, use an inline alert or a dialog instead.",
         ms=[dict(ON, tone="danger", detail_on=True)]),
    dict(id="dismiss", title="Dismissing", why="A toast that can't be closed covers the buttons under it until it times out.",
         rule="Give every toast a Dismiss button of at least 36px; Esc dismisses the toast that has focus.",
         ms=[dict(close_on=True, tone="success")]),
    dict(id="stacking", title="Several at once", why="Ten toasts from a bulk action pile up over the page and push each other off the screen.",
         rule="Show three at most, newest nearest the edge, and queue the rest. Collapse repeats into one message: “3 invoices archived”, not three toasts.",
         ms=[dict(ON, stack=True)]),
    dict(id="placement", title="Placement", why="Toasts that pop up over the main action, the chat launcher or the browser's own prompts get missed or get in the way.",
         rule="Bottom end on desktop, away from primary buttons; top end when the bottom holds a chat launcher or an action bar. Keep one placement across the product.",
         ms=[dict(ON, place="top"), dict(ON, place="center")]),
    dict(id="narrow", title="Phones", why="A 360px toast on a 360px phone touches both edges and sits under the home indicator.",
         rule="Under 480px the region spans the screen with 8px margins and keeps clear of the safe area at the bottom.",
         ms=[dict(ON, width="narrow")]),
    dict(id="working", title="When the action takes a moment", why="An Undo that does nothing visible for two seconds gets pressed again and again.",
         rule="Keep the toast, stop the timer, show progress on the action (“Restoring…”) with aria-disabled so focus stays, then replace it with the result.",
         ms=[dict(ON, working=True)]),
    dict(id="not-colour", title="Not colour alone", why="Green and red toasts look the same to about 1 in 12 men.",
         rule="Each tone has its own icon, and the words say what happened.",
         ms=[dict(tone=t) for t in ("success", "warning", "danger")]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove the shadow and the card's fill, so a toast floats as bare text over the page.",
         rule="Under forced-colors: active, give each toast a CanvasText border and keep the timer visible.",
         ms=[dict(ON)]),
    dict(id="reduced-motion", title="Reduced motion", why="Toasts that slide in and a bar that keeps draining are motion people may have asked not to see.",
         rule="Under prefers-reduced-motion toasts appear without sliding and the timer bar stays full; keep the timeout the same, or longer.",
         ms=[dict(ON)]),
]

SPEC = dict(
    use=["Confirming something people just did, away from where they did it: sent, archived, saved.",
         "Offering a quick way back: Undo after a delete or an archive.",
         "Background events people may want to act on: an export is ready, a new version."],
    avoid=[("Errors in a form", "inline field errors"),
           ("Messages that must stay on the page", "an alert"),
           ("A decision people must make", "a dialog"),
           ("The only path to a feature", "a link or a button on the page")],
    anatomy=[("Region", "__stack", "Required", "In the page from the start, with aria-live=\"polite\"; toasts are added to it."),
             ("Icon", "__icon", "Required", "Says the tone with a shape; hidden from screen readers."),
             ("Text", "__text", "Required", "What happened, in one sentence."),
             ("Second line", "__detail", "Optional", "One line of context."),
             ("Action", "__action", "Optional", "One verb: Undo, View, Retry. A real button."),
             ("Dismiss", "__close", "Optional", "A ✕ named “Dismiss”."),
             ("Timer", "__timer", "Optional", "Drains over the timeout and pauses with it; none on errors.")],
    keys=[("Tab", "Reaches the action and Dismiss in the order the toasts arrived; focus never jumps to a toast."),
          ("Enter / Space", "Press the action or Dismiss."),
          ("Esc", "Dismisses the toast that has focus (your code listens for it).")],
    sr=[("A toast arrives", "“3 invoices archived.”, read once without moving focus."),
        ("The action", "“Undo, button.”"),
        ("Working", "“Restoring…”, read from the live region."),
        ("Dismiss", "“Dismiss, button.”")],
    responsive=[("Width", "360px, never wider than the viewport minus 32px."),
                ("Phones", "Under 480px it spans the screen with 8px margins, above the safe area."),
                ("Stack", "Three at most; newest nearest the edge."),
                ("Touch", "The action and Dismiss are 36px tall."),
                ("High contrast", "A CanvasText border replaces the shadow.")],
    dos=[(dict(tone="success", texts=dict(BASE["texts"], success="Success!")), "Don't say only “Success!”.",
          dict(tone="success"), "Do say what happened to what."),
         (dict(tone="danger", texts=dict(BASE["texts"], danger="Error")), "Don't show a bare “Error” with no way out.",
          dict(tone="danger", action_on=True, close_on=True), "Do keep it until it's dismissed, with a Retry."),
         (dict(action_on=True, actions=dict(BASE["actions"], neutral="Click here to undo")), "Don't write a sentence on the action.",
          dict(action_on=True), "Do use one verb."),
         (dict(stack=True, close_on=True), "Don't stack the same news three times.",
          dict(close_on=True), "Do collapse repeats into one count.")],
)
