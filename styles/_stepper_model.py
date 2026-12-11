"""Steppers, covered end to end: one anatomy, seven looks, two orientations, two markers, three sizes, every
state and the edge cases real product screens hit. Rendered by render() here and, in the browser, by
src/assets/js/render-stepper.js (a line-for-line port; tools/check.py compares the two).

Anatomy:  <div class="step-{look}[ --vertical][ --dots][ --s|--l]" [dir]>
            [<p __count>Step 2 of 4</p>]
            <ol __list aria-label="Checkout progress">
              <li __item __item--done|--current|--todo [__item--error] [aria-current="step"]>
                <a __step __step--link href> | <span __step>
                  <span __marker aria-hidden="true">✓ | 2 | ! | spinner</span>
                  <span __text><span __label>Plan</span>[__optional][<span __sr>, completed</span>][__desc | __error]</span>
                </a> | </span>
              </li>
            </ol>
          </div>
The marker is decoration: the list gives position (“2 of 4”), aria-current marks the current step and hidden
text says which steps are completed or need attention. Each step draws the connector to the next one, so the
line follows the steps when they wrap or turn vertical. No JavaScript.
"""
import html as _h
import re as _re

SVG = '<svg{cls} aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {"check": '<path d="m5 12 5 5 9-10"/>', "alert": '<path d="M12 7v6M12 17h.01"/>'}


def icon(name, size=14, cls="", width=2.5):
    return SVG.format(cls=f' class="{cls}"' if cls else "", s=size, w=width, p=ICONS[name])


# ------------------------------------------------------------------ looks (the skin over the anatomy)
# geo: marker size, marker radius (px; 999 for round), connector thickness.
# rules: the look's own CSS, with {c} for its class.
LOOKS = [
    dict(id="classic", name="Classic", family="Line", geo=(28, 999, 2), rules=[
        ".{c}__marker { border: 2px solid var(--line, #e5e7eb); background: var(--bg, #fff); color: var(--muted, #6b7280); }",
        ".{c}__item--current .{c}__marker { border-color: var(--accent, #2f62e8); color: var(--accent, #2f62e8); }",
        ".{c}__item--done .{c}__marker { border-color: var(--accent, #2f62e8); background: var(--accent, #2f62e8); color: var(--on-accent, #fff); }",
        ".{c}__item--done::after { background: var(--accent, #2f62e8); }"],
     note="The reference stepper: round markers, a 2px line that fills as steps are done, and the current step in bold."),
    dict(id="ink", name="Ink", family="Line", geo=(28, 999, 1), rules=[
        ".{c}__marker { border: 1px solid var(--line, #e5e7eb); background: var(--bg, #fff); color: var(--muted, #6b7280); }",
        ".{c}__item--current .{c}__marker { border: 2px solid var(--fg, #111318); color: var(--fg, #111318); }",
        ".{c}__item--done .{c}__marker { border-color: var(--fg, #111318); background: var(--fg, #111318); color: var(--bg, #fff); }",
        ".{c}__item--done::after { background: var(--fg, #111318); }"],
     note="Monochrome: done steps filled in ink, the current one ringed. For products where the accent is kept for actions."),
    dict(id="soft", name="Soft", family="Line", geo=(28, 999, 2), rules=[
        ".{c}__marker { background: var(--bg-2, #f4f5f7); color: var(--muted, #6b7280); }",
        ".{c}__item--done .{c}__marker { background: color-mix(in srgb, var(--accent, #2f62e8) 14%, var(--bg, #fff)); color: var(--accent, #2f62e8); }",
        ".{c}__item--current .{c}__marker { background: var(--accent, #2f62e8); color: var(--on-accent, #fff); box-shadow: 0 0 0 4px color-mix(in srgb, var(--accent, #2f62e8) 18%, transparent); }",
        ".{c}__item--done::after { background: color-mix(in srgb, var(--accent, #2f62e8) 45%, var(--line, #e5e7eb)); }"],
     note="Tinted markers with no borders; only the current step is solid, with a soft halo. Calm enough for long onboarding."),
    dict(id="tiles", name="Tiles", family="Line", geo=(32, 8, 2), rules=[
        ".{c}__marker { border: 1px solid var(--line, #e5e7eb); background: var(--bg-2, #f4f5f7); color: var(--muted, #6b7280); }",
        ".{c}__item--current .{c}__marker { border-color: var(--accent, #2f62e8); background: var(--accent, #2f62e8); color: var(--on-accent, #fff); }",
        ".{c}__item--done .{c}__marker { border-color: var(--accent, #2f62e8); background: var(--bg, #fff); color: var(--accent, #2f62e8); }",
        ".{c}__item:not(:last-child)::after { height: 0; background: none; border: 0 dashed var(--line, #e5e7eb); border-block-start-width: 2px; }",
        ".{c}--vertical .{c}__item:not(:last-child)::after { width: 0; height: auto; border-block-start-width: 0; border-inline-start-width: 2px; }",
        ".{c}__item--done::after { border-style: solid; border-color: var(--accent, #2f62e8); }"],
     note="Square tiles and a dashed line that turns solid as steps are done, so the path ahead reads as not yet walked."),
    dict(id="bars", name="Bars", family="Bar", geo=(4, 2, 0), rules=[
        ".{c}__item:not(:last-child)::after { display: none; }",
        ".{c}__list { gap: 4px; }",
        ".{c}__step { grid-template-columns: minmax(0, 1fr); }",
        ".{c}__marker { width: 100%; height: 4px; background: var(--line, #e5e7eb); color: transparent; font-size: 0; }",
        ".{c}__marker > * { display: none; }",
        ".{c}__item--done .{c}__marker { background: var(--accent, #2f62e8); }",
        ".{c}__item--current .{c}__marker { background: linear-gradient(to right, var(--accent, #2f62e8) 50%, var(--line, #e5e7eb) 0); }",
        ".{c}:dir(rtl) .{c}__item--current .{c}__marker { background: linear-gradient(to left, var(--accent, #2f62e8) 50%, var(--line, #e5e7eb) 0); }",
        ".{c}__item--error .{c}__marker { background: var(--danger, #d92d20); }",
        ".{c}__text { grid-column: 1; }",
        ".{c}--vertical .{c}__step { grid-template-columns: 4px minmax(0, 1fr); }",
        ".{c}--vertical .{c}__marker { width: 4px; height: auto; align-self: stretch; }",
        ".{c}--vertical .{c}__item--current .{c}__marker { background: linear-gradient(to bottom, var(--accent, #2f62e8) 50%, var(--line, #e5e7eb) 0); }",
        ".{c}--vertical .{c}__text { grid-column: 2; padding-block: 0 4px; }"],
     note="No markers: one bar per step, the current one half filled so “in progress” shows before the label is read."),
    dict(id="editorial", name="Editorial", family="Minimal", geo=(20, 0, 1), rules=[
        '.{c}__marker { justify-items: start; font-family: ui-monospace, "SF Mono", Menlo, monospace; font-size: 11px; font-weight: 500; letter-spacing: .04em; color: var(--muted, #6b7280); }',
        ".{c}__item--current .{c}__marker, .{c}__item--done .{c}__marker { color: var(--fg, #111318); }",
        ".{c}__item--done::after { background: var(--fg, #111318); }",
        '.{c}__label { font-family: ui-serif, Georgia, serif; font-size: calc(15px * var(--_fk)); }'],
     note="Mono counters and a hairline, with serif labels: a stepper for long-form, editorial flows like applications."),
    dict(id="brutalist", name="Brutalist", family="Playful", geo=(30, 0, 2), rules=[
        '.{c} { font-family: ui-monospace, "SF Mono", Menlo, monospace; }',
        ".{c}__marker { border: 2px solid #111; background: #fffdf5; color: #111; box-shadow: 2px 2px 0 #111; }",
        ".{c}__item--current .{c}__marker { background: #ffd23f; }",
        ".{c}__item--done .{c}__marker { background: #111; color: #fffdf5; }",
        ".{c}__item::after { background: #111; }",
        ".{c}__label { text-transform: uppercase; letter-spacing: .06em; font-size: calc(12px * var(--_fk)); }"],
     note="Its own cream squares, a hard shadow and a black rail. The current step is the yellow one."),
]
FAMILIES = ["Line", "Bar", "Minimal", "Playful"]


def look_css(L):
    c = f"step-{L['id']}"
    mk, r, line = L["geo"]
    I = f".{c}__item"
    lines = [
        f".{c} {{ --_m: {mk}px; --_k: 1; --_fk: 1; box-sizing: border-box; width: 100%; max-width: 640px; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}",
        f".{c}__count {{ margin: 0 0 12px; color: var(--muted, #6b7280); font-size: calc(12px * var(--_fk)); font-weight: 600; letter-spacing: .02em; }}",
        f".{c}__list {{ display: flex; margin: 0; padding: 0; list-style: none; }}",
        f"{I} {{ position: relative; flex: 1 1 0; min-width: 0; color: var(--muted, #6b7280); }}",
        # each step draws the connector to the next one, from the end of its marker to the end of the step
        f"{I}:not(:last-child)::after {{ content: \"\"; position: absolute; top: calc(var(--_m) * var(--_k) / 2 - {line / 2}px); inset-inline: calc(var(--_m) * var(--_k) + 8px) 8px; height: {line}px; background: var(--line, #e5e7eb); }}",
        f".{c}__step {{ display: grid; grid-template-columns: calc(var(--_m) * var(--_k)) minmax(0, 1fr); row-gap: 8px; align-content: start; color: inherit; text-decoration: none; }}",
        f".{c}__step--link {{ border-radius: 6px; cursor: pointer; }}",
        f".{c}__step--link:hover .{c}__label {{ text-decoration: underline; text-underline-offset: 3px; }}",
        f".{c}__step--link:active {{ opacity: .75; }}",
        f".{c}__step--link:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 4px; }}",
        f".{c}__marker {{ display: grid; place-items: center; box-sizing: border-box; width: calc(var(--_m) * var(--_k)); height: calc(var(--_m) * var(--_k)); border-radius: {r}px; font-size: calc(12px * var(--_fk)); font-weight: 600; line-height: 1; font-variant-numeric: tabular-nums; }}",
        f".{c}__text {{ display: flex; flex-wrap: wrap; align-items: baseline; column-gap: 6px; grid-column: 1 / -1; min-width: 0; padding-inline-end: 12px; overflow-wrap: break-word; }}",
        f".{c}__label {{ font-size: calc(14px * var(--_fk)); font-weight: 500; }}",
        f"{I}--current, {I}--done {{ color: var(--fg, #111318); }}",
        f"{I}--current .{c}__label {{ font-weight: 600; }}",
        f".{c}__optional {{ color: var(--muted, #6b7280); font-size: calc(12px * var(--_fk)); }}",
        f".{c}__desc, .{c}__error {{ flex-basis: 100%; color: var(--muted, #6b7280); font-size: calc(12px * var(--_fk)); line-height: 16px; }}",
        f".{c}__error {{ color: var(--danger, #d92d20); }}",
        f".{c}__sr {{ position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }}",
        f".{c}__spinner {{ box-sizing: border-box; width: 12px; height: 12px; border: 2px solid currentColor; border-inline-end-color: transparent; border-radius: 50%; animation: {c}-spin .7s linear infinite; }}",
        f"@keyframes {c}-spin {{ to {{ transform: rotate(1turn); }} }}",
        # vertical: the marker sits beside the text and the connector runs down from it
        f".{c}--vertical .{c}__list {{ flex-direction: column; }}",
        f".{c}--vertical {I}:not(:last-child) {{ padding-bottom: 20px; }}",
        f".{c}--vertical {I}:not(:last-child)::after {{ top: calc(var(--_m) * var(--_k) + 4px); bottom: 4px; inset-inline: calc(var(--_m) * var(--_k) / 2 - {line / 2}px) auto; width: {line}px; height: auto; }}",
        f".{c}--vertical .{c}__step {{ column-gap: 12px; }}",
        f".{c}--vertical .{c}__text {{ grid-column: 2; padding-block-start: max(0px, (var(--_m) * var(--_k) - 20px) / 2); }}",
        # dots: small markers with nothing in them
        f".{c}--dots {{ --_m: 12px; }}",
        f".{c}--dots .{c}__marker > * {{ display: none; }}",
        f".{c}--s {{ --_k: .85; --_fk: .93; }}",
        f".{c}--l {{ --_k: 1.15; --_fk: 1.07; }}",
        f".{c}--l .{c}__step--link {{ min-height: 44px; }}",
    ]
    lines += [x.replace("{c}", c) for x in L["rules"]]
    lines += [
        # after the look, so an error always wins over the current step's colours
        f"{I}--error .{c}__marker {{ border-color: var(--danger, #d92d20); background: var(--danger, #d92d20); color: #fff; box-shadow: none; }}",
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__spinner {{ animation-duration: 2s; }} }}",
        f"@media (forced-colors: active) {{ .{c}__marker {{ border: 1px solid CanvasText; }} {I}--current .{c}__marker {{ background: Highlight; color: HighlightText; forced-color-adjust: none; }} {I}--done::after {{ background: CanvasText; }} .{c}__step--link:focus-visible {{ outline-color: Highlight; }} }}",
    ]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
def _steps(labels, descs):
    ids = ("account", "plan", "payment", "review", "team", "domain", "launch")
    return [dict(id=i, label=a, desc=d) for i, a, d in zip(ids, labels, descs)]


BASE = dict(current=2, aria="Checkout progress",
            steps=_steps(["Account", "Plan", "Payment", "Review"], ["Email and password", "Seats and billing cycle", "Card or invoice", "Check and confirm"]),
            count_tpl="Step {n} of {t}", all_done="All steps done", done_sr="completed", error_sr="needs attention", saving_sr="saving",
            optional_text="Optional", optional_at=3, error_text="Choose how many seats you need.")


def fill(tpl, **kw):
    for k, v in kw.items():
        tpl = tpl.replace("{" + k + "}", v)
    return tpl


def render(look, m, uid=None):
    """HTML for one look in one state. m is BASE updated with the orientation, marker, size, state, content and parts."""
    m = {**BASE, **m}
    c = f"step-{look['id']}"
    steps = m["steps"]
    t = len(steps)
    cur = t + 1 if m.get("complete") else 1 if m.get("at_start") else m["current"]
    mods = ""
    if m.get("orientation") == "vertical":
        mods += f" {c}--vertical"
    if m.get("marker") == "dots":
        mods += f" {c}--dots"
    if m.get("size") and m["size"] != "m":
        mods += f" {c}--{m['size']}"
    d = f' dir="{m["dir"]}"' if m.get("dir") else ""
    out = [f'<div class="{c}{mods}"{d}>']
    if m.get("count"):
        text = m["all_done"] if cur > t else fill(m["count_tpl"], n=str(cur), t=str(t))
        out.append(f'  <p class="{c}__count">{_h.escape(text)}</p>')
    out.append(f'  <ol class="{c}__list" aria-label="{_h.escape(m["aria"])}">')
    for i, s in enumerate(steps, 1):
        state = "done" if i < cur else "current" if i == cur else "todo"
        err = bool(m.get("error")) and i == cur
        busy = bool(m.get("loading")) and i == cur
        cls = f"{c}__item {c}__item--{state}" + (f" {c}__item--error" if err else "")
        aria = ' aria-current="step"' if state == "current" else ""
        if m.get("marker") == "dots":
            inner = ""
        elif busy:
            inner = f'<span class="{c}__spinner"></span>'
        elif err:
            inner = icon("alert", 14)
        elif state == "done":
            inner = icon("check", 14)
        else:
            inner = str(i)
        text = f'<span class="{c}__label">{_h.escape(s["label"])}</span>'
        if m.get("optional") and i == m["optional_at"]:
            text += f'<span class="{c}__optional">{_h.escape(m["optional_text"])}</span>'
        sr = m["error_sr"] if err else m["saving_sr"] if busy else m["done_sr"] if state == "done" else ""
        if sr:
            text += f'<span class="{c}__sr">, {_h.escape(sr)}</span>'
        if err:
            text += f'<span class="{c}__error">{_h.escape(m["error_text"])}</span>'
        elif m.get("descs"):
            text += f'<span class="{c}__desc">{_h.escape(s["desc"])}</span>'
        body = f'<span class="{c}__marker" aria-hidden="true">{inner}</span><span class="{c}__text">{text}</span>'
        if m.get("links") and state == "done":
            step = f'<a class="{c}__step {c}__step--link" href="#{s["id"]}">{body}</a>'
        else:
            step = f'<span class="{c}__step">{body}</span>'
        out.append(f'    <li class="{cls}"{aria}>{step}</li>')
    out += ["  </ol>", "</div>"]
    return "\n".join(out)


def named(html):
    """The list is labelled, and every step has a visible label."""
    items = len(_re.findall(r"<li ", html))
    return 'aria-label="' in html and items > 1 and items == len(_re.findall(r'__label">[^<]+<', html))


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = ("__item--current", "__item--done", "__item--error", "__step--link:hover", "focus-visible", ":active",
                "--vertical", "--dots", "--s ", "--l ", "__desc", "__error", "__optional", "__count", "__sr", "__spinner",
                "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="In progress", m={}),
    dict(id="first", name="First step", m=dict(at_start=True)),
    dict(id="complete", name="Complete", m=dict(complete=True)),
    dict(id="error", name="Error", m=dict(error=True)),
    dict(id="loading", name="Saving", m=dict(loading=True)),
    dict(id="hover", name="Hover link", m=dict(links=True), force="hover"),
    dict(id="focus", name="Focus link", m=dict(links=True), force="focus"),
]
PARITY_STATES = ("default", "complete", "error")

CONTENT = [
    dict(id="long", name="Long labels", m=dict(steps=_steps(
        ["Create your account", "Choose a plan and seats", "Payment details", "Review and confirm the order"],
        ["Work email, name and a password", "How many people will use it, billed monthly or yearly", "Card, invoice or purchase order", "Check everything before you're charged"]))),
    dict(id="translated", name="Translated (+30%)", m=dict(
        aria="Fortschritt der Bestellung", count_tpl="Schritt {n} von {t}", all_done="Alle Schritte erledigt", done_sr="erledigt",
        error_sr="erfordert Aufmerksamkeit", saving_sr="wird gespeichert", optional_text="Optional", error_text="Wählen Sie die Anzahl der Plätze.",
        steps=_steps(["Konto", "Tarif", "Zahlung", "Überprüfung"], ["E-Mail und Passwort", "Plätze und Abrechnungszeitraum", "Karte oder Rechnung", "Prüfen und bestätigen"]))),
    dict(id="rtl", name="Right to left", m=dict(
        dir="rtl", aria="تقدم الطلب", count_tpl="الخطوة {n} من {t}", all_done="اكتملت كل الخطوات", done_sr="مكتملة",
        error_sr="تحتاج إلى انتباه", saving_sr="جارٍ الحفظ", optional_text="اختياري", error_text="اختر عدد المقاعد التي تحتاجها.",
        steps=_steps(["الحساب", "الخطة", "الدفع", "المراجعة"], ["البريد وكلمة المرور", "المقاعد ودورة الفوترة", "بطاقة أو فاتورة", "تحقق وأكد"]))),
]

CONTROLS = [
    dict(id="orientation", name="Orientation", default="horizontal", options=[
        dict(id="horizontal", name="Horizontal", m={}),
        dict(id="vertical", name="Vertical", m=dict(orientation="vertical"))]),
    dict(id="marker", name="Marker", default="numbers", options=[
        dict(id="numbers", name="Numbers", m={}),
        dict(id="dots", name="Dots", m=dict(marker="dots"))]),
    dict(id="size", name="Size", default="m", options=[
        dict(id="s", name="S", m=dict(size="s")),
        dict(id="m", name="M", m={}),
        dict(id="l", name="L", m=dict(size="l"))]),
]

PARTS = [
    dict(id="descs", name="Descriptions", m=dict(descs=True)),
    dict(id="optional", name="Optional step", m=dict(optional=True)),
    dict(id="count", name="Step count", m=dict(count=True)),
    dict(id="links", name="Links to done steps", m=dict(links=True)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Labels", "name each step")
WIDTH_LABEL = "Container width"
FORCE_FIRST = ("__item", "__step--link", ":first-child")
ANATOMY_DEMO = dict(descs=True, optional=True, count=True, links=True)
ANATOMY_BOX = "__list"
ANATOMY_SIDES = {"__count": "top", "__marker": "top", "__label": "bottom", "__desc": "bottom", "__optional": "top", "__list": "left"}
ANATOMY_PICK = {"__marker": 1, "__label": 1, "__desc": 1, "__optional": 0}


def tile(L):
    """The look tile: three markers on a line, the middle one current, drawn inert."""
    c = f"step-{L['id']}"
    item = f'<span class="{c}__item {c}__item--{{s}}"><span class="{c}__step"><span class="{c}__marker">{{n}}</span></span></span>'
    row = item.format(s="done", n=icon("check", 12)) + item.format(s="current", n="2") + item.format(s="todo", n="3")
    return f'<span class="{c} {c}--s"><span class="{c}__list">{row}</span></span>'


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-stepper.js composes the same way; tools/check.py compares the two."""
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
    """What render-stepper.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


SEVEN = _steps(["Account", "Plan", "Team", "Domain", "Payment", "Review", "Launch"], ["", "", "", "", "", "", ""])

# ------------------------------------------------------------------ edge cases (shown once, in any look)
EDGES = [
    dict(id="long-label", title="Long labels", why="Step names grow with the product; centred labels under each marker collide when they do.",
         rule="Align labels to the start of their step and let them wrap. Keep step names to two or three words and put the rest in a description.",
         ms=[dict(CONTENT[0]["m"], descs=True)], wide=True),
    dict(id="translation", title="30% longer when translated", why="“Payment details” becomes “Zahlungsinformationen”; a stepper sized for English labels overflows.",
         rule="Let labels wrap inside their step and break long words. Translate the hidden status words with the labels.",
         ms=[dict(CONTENT[1]["m"], descs=True, count=True)], wide=True),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the path runs from right to left, so the first step is on the right.",
         rule="Lay steps out with flex in the page's direction and draw connectors with inset-inline. Don't mirror the check mark.",
         ms=[dict(CONTENT[2]["m"], descs=True)], wide=True),
    dict(id="many-steps", title="Too many steps", why="Past five steps, a horizontal row gives each label too little room and the path stops reading at a glance.",
         rule="Keep it to five steps or fewer. With more, go vertical, or show the count and only the current title.",
         ms=[dict(steps=SEVEN, current=3, orientation="vertical", count=True)]),
    dict(id="narrow", title="Narrow screens", why="Four labelled steps need about 480px; on a phone the labels squeeze to a word each.",
         rule="Below about 480px switch to vertical, or show “Step 2 of 4” and the current title above a bar.",
         ms=[dict(orientation="vertical", width="narrow", descs=True)]),
    dict(id="current-step", title="The current step", why="A current step shown only in the accent colour is lost on colour-blind people and in high contrast.",
         rule="Mark it with aria-current=\"step\" and show it with weight and a different marker, not hue alone.",
         ms=[{}]),
    dict(id="done-sr", title="Completed steps for screen readers", why="The check mark is decoration; without words, a screen reader hears four plain items and can't tell which are done.",
         rule="Hide the marker and add hidden text after each done step's label: “Account, completed”.",
         ms=[dict(current=3)]),
    dict(id="error", title="A step with an error", why="A red marker alone doesn't say what's wrong, and colour alone fails colour-blind people.",
         rule="Change the marker to an alert icon, say what's wrong under the label in words, and add “needs attention” for screen readers.",
         ms=[dict(error=True)]),
    dict(id="optional", title="Optional steps", why="People spend time on steps they could skip when nothing says they can.",
         rule="Write “Optional” next to the label. Keep it in the count, so step numbers don't change when it's skipped.",
         ms=[dict(optional=True, descs=True)]),
    dict(id="links-back", title="Going back to a step", why="People who spot a mistake on the review step want to jump back to it, not press Back three times.",
         rule="Make done steps links back to their page. Keep future steps as plain text: they can't be reached yet.",
         ms=[dict(links=True, current=3)]),
    dict(id="saving", title="Saving between steps", why="Moving on while the step is still saving loses work if the save fails.",
         rule="Show a spinner in the current marker and say “saving” for screen readers; move on only once the save succeeds.",
         ms=[dict(loading=True)]),
    dict(id="complete", title="When every step is done", why="A stepper that stays on the last step after submitting leaves people unsure whether it worked.",
         rule="Mark every step done and say so in words (“All steps done”), then move on to a confirmation page.",
         ms=[dict(complete=True, count=True)]),
    dict(id="stepper-or-progress", title="Stepper or progress bar", why="A stepper promises steps people take; a background job has no steps to take.",
         rule="Steps people complete in order: a stepper. Waiting for something to finish: a progress bar with a percentage.",
         ms=[{}]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove fills, so done, current and to-do markers look the same.",
         rule="Under forced-colors: active, outline every marker in CanvasText and fill the current one with Highlight.",
         ms=[{}]),
    dict(id="reduced-motion", title="Reduced motion", why="A spinning marker is constant motion for people with vestibular disorders.",
         rule="Under prefers-reduced-motion the saving spinner turns slowly. Nothing else in a stepper moves.",
         ms=[dict(loading=True)]),
]

SPEC = dict(
    use=["A task split into a few ordered steps: checkout, onboarding, setting up an integration.",
         "Places where people need to know how much is left before they start.",
         "Flows where people may need to go back to an earlier step."],
    avoid=[("A process people wait for", "a progress bar"),
           ("Sections people visit in any order", "tabs"),
           ("Pages of a list", "pagination"),
           ("One or two steps", "no stepper: a clear title is enough")],
    anatomy=[("Count", "__count", "Optional", "“Step 2 of 4”, for compact layouts and screen magnifier users."),
             ("List", "__list", "Required", "An <ol> with an aria-label that names the task."),
             ("Marker", "__marker", "Required", "A number, a check, an alert or a dot. Hidden from screen readers."),
             ("Label", "__label", "Required", "Names the step in two or three words."),
             ("Optional tag", "__optional", "Optional", "Says the step can be skipped."),
             ("Description", "__desc", "Optional", "One line on what the step asks for; replaced by the error when there is one.")],
    keys=[("Tab", "Moves to the links of done steps; current and future steps are not stops."),
          ("Enter", "Follows a done step's link back to it.")],
    sr=[("The list", "“Checkout progress, list, 4 items.”"),
        ("A done step", "“Account, completed.”"),
        ("The current step", "“Current step, Plan.”"),
        ("An error", "“Plan, needs attention. Choose how many seats you need.”"),
        ("A future step", "“Payment.”")],
    responsive=[("Narrow screens", "Switch to vertical below about 480px."),
                ("Wrapping", "Labels wrap inside their step; the row of markers never wraps."),
                ("Touch", "Size L gives links a 44px target."),
                ("Zoom 200%", "Markers and labels grow together; connectors follow."),
                ("High contrast", "Markers keep a CanvasText outline and the current one a Highlight fill.")],
    dos=[(dict(steps=SEVEN, current=3), "Don't squeeze many steps into a row.",
          dict(steps=SEVEN, current=3, orientation="vertical"), "Do go vertical, or show a count."),
         (dict(CONTENT[0]["m"]), "Don't write sentences as step names.",
          dict(descs=True), "Do keep names short and add a description."),
         (dict(error=True, error_text="Error."), "Don't mark an error without saying what's wrong.",
          dict(error=True), "Do say what to fix, in words."),
         (dict(links=True, marker="dots", size="s"), "Don't make links back to steps tiny.",
          dict(links=True), "Do give them the whole step as a target.")],
)
