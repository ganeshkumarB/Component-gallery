"""Toggles and switches, covered end to end: one switch anatomy, seven looks, two layouts, three sizes, every
state (including the saving and failed states of a setting that saves itself) and the edge cases real settings
pages hit. Rendered by render() here and, in the browser, by src/assets/js/render-toggle.js (a line-for-line
port; tools/check.py compares the two).

Anatomy:  <div class="toggle-{look}[ --row][ --size]">
            <label __control>
              <input __input type="checkbox" role="switch">   visually hidden, still focusable
              <span __track><span __thumb>[icons]</span></span>
              <span __text> __label [__state] [__desc] </span>
            </label>
            [<p __msg>]  saving, or what went wrong, linked to the switch
          </div>
role="switch" makes screen readers say "switch, on / off" instead of "checkbox, checked".
Geometry is in custom properties (--_w track width, --_h height, --_t thumb, --_i thumb inset, --_b border,
--_r row height); sizes scale them all with --_k, and :dir(rtl) flips the thumb's travel.
"""
import html as _h
import re as _re

ERR = "#e5484d"
SVG = '<svg{cls} aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {"alert": '<circle cx="12" cy="12" r="9"/><path d="M12 8v4M12 16h.01"/>',
         "lock": '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>',
         "check": '<path d="m5 12 4 4L19 7"/>',
         "cross": '<path d="M18 6 6 18M6 6l12 12"/>'}


def icon(name, size=14, cls="", width=2):
    return SVG.format(cls=f' class="{cls}"' if cls else "", s=size, w=width, p=ICONS[name])


# ------------------------------------------------------------------ looks (the skin over the anatomy)
# geo: track width, height, thumb, thumb inset, border, row height (px). track/thumb: resting decls.
# on_track/on_thumb: when on. hover: the track (and thumb) under the pointer. ic/ic_on: icon colours on the thumb.
# extra: further rules, with {c} for the look's class.
LOOKS = [
    dict(id="pill", name="Pill", family="Pill", geo=(44, 26, 22, 2, 0, 26), radius="13px",
         track="background: var(--line, #e5e7eb); box-shadow: inset 0 0 0 1px var(--muted, #6b7280);",
         thumb="background: #fff; box-shadow: 0 1px 3px rgba(0, 0, 0, .3);",
         on_track="background: var(--accent, #2f62e8); box-shadow: inset 0 0 0 1px var(--accent, #2f62e8);",
         hover_thumb="box-shadow: 0 2px 6px rgba(0, 0, 0, .35);",
         note="The reference switch: 44 × 26, white thumb, accent when on. The 1px muted inset keeps the off track at 3:1 against the page."),
    dict(id="outlined", name="Outlined", family="Pill", geo=(44, 26, 14, 4, 2, 26), radius="13px",
         track="border: 2px solid var(--muted, #6b7280); background: transparent;",
         thumb="background: var(--muted, #6b7280);",
         on_track="border-color: var(--accent, #2f62e8);",
         on_thumb="background: var(--accent, #2f62e8);",
         hover_track="border-color: var(--fg, #111318);",
         ic="var(--bg, #fff)", ic_on="var(--on-accent, #fff)",
         note="No fill, so it sits quietly in dense settings lists; the border and the small thumb take the accent when on."),
    dict(id="material", name="Material", family="Classic", geo=(34, 14, 20, -3, 0, 20), radius="7px",
         track="background: var(--muted, #6b7280);",
         thumb="background: #fff; box-shadow: 0 1px 3px rgba(0, 0, 0, .4);",
         on_track="background: color-mix(in srgb, var(--accent, #2f62e8) 45%, var(--bg, #fff));",
         on_thumb="background: var(--accent, #2f62e8);",
         hover_thumb="box-shadow: 0 1px 3px rgba(0, 0, 0, .4), 0 0 0 8px color-mix(in srgb, var(--muted, #6b7280) 18%, transparent);",
         ic_on="var(--on-accent, #fff)",
         extra=[".{c}__track { margin-inline: calc(3px * var(--_k)); }",
                '.{c}__control:hover .{c}__input:checked:not(:disabled):not([aria-disabled="true"]) + .{c}__track .{c}__thumb { box-shadow: 0 1px 3px rgba(0, 0, 0, .4), 0 0 0 8px color-mix(in srgb, var(--accent, #2f62e8) 18%, transparent); }',
                ".{c}__input:focus-visible + .{c}__track { outline-offset: 6px; }"],
         note="A thin track under a bigger thumb with a hover halo, the Material 2 switch. The focus ring is offset to clear the overhanging thumb."),
    dict(id="ink", name="Ink", family="Classic", geo=(44, 24, 16, 3, 1, 24), radius="4px", thumb_radius="2px",
         track="border: 1px solid var(--muted, #6b7280); background: transparent;",
         thumb="background: var(--muted, #6b7280);",
         on_track="border-color: var(--fg, #111318); background: var(--fg, #111318);",
         on_thumb="background: var(--bg, #fff);",
         hover_track="border-color: var(--fg, #111318);",
         ic="var(--bg, #fff)", ic_on="var(--fg, #111318)",
         note="No accent at all: on is ink, off is an outline. For tools that keep the brand colour for primary actions."),
    dict(id="inset", name="Inset", family="Classic", geo=(46, 26, 20, 2, 1, 26), radius="13px",
         track="border: 1px solid var(--muted, #6b7280); background: var(--bg-2, #f4f5f7); box-shadow: inset 0 2px 4px rgba(0, 0, 0, .18);",
         thumb="background: linear-gradient(#fff, #e6e9ef); box-shadow: 0 1px 2px rgba(0, 0, 0, .35), inset 0 -1px 0 rgba(0, 0, 0, .08);",
         on_track="border-color: color-mix(in srgb, var(--accent, #2f62e8) 70%, #000); background: var(--accent, #2f62e8); box-shadow: inset 0 2px 4px rgba(0, 0, 0, .3);",
         hover_thumb="background: #fff;",
         note="A recessed track and a raised thumb: a little depth without going fully skeuomorphic."),
    dict(id="hairline", name="Hairline", family="Classic", geo=(40, 22, 10, 5, 1, 22), radius="11px",
         track="border: 1px solid var(--muted, #6b7280); background: transparent;",
         thumb="background: var(--muted, #6b7280);",
         on_track="border-color: var(--accent, #2f62e8); background: color-mix(in srgb, var(--accent, #2f62e8) 12%, transparent);",
         on_thumb="background: var(--accent, #2f62e8);",
         hover_track="background: var(--bg-2, #f4f5f7);",
         extra=[".{c}__thumb svg { display: none; }"],
         note="A 1px track and a 10px dot: the quietest switch here, for editor preferences. The thumb is too small for state icons, so pair it with the state word."),
    dict(id="brutalist", name="Brutalist", family="Playful", geo=(48, 26, 18, 2, 2, 26), radius="0", thumb_radius="0",
         track="border: 2px solid var(--fg, #111318); background: var(--bg, #fff); box-shadow: 2px 2px 0 var(--fg, #111318);",
         thumb="background: var(--fg, #111318);",
         on_track="background: #ffd60a;",
         on_thumb="background: #111318;",
         hover_track="box-shadow: 3px 3px 0 var(--fg, #111318);",
         ic="var(--bg, #fff)", ic_on="#ffd60a",
         note="Hard shadow, square thumb and a yellow track. Loud on purpose: campaigns and playful products, one or two per screen."),
]
FAMILIES = ["Pill", "Classic", "Playful"]

# the guard that keeps hover and press off a switch that can't change right now
LIVE = ':not(:disabled):not([aria-disabled="true"])'


def look_css(L):
    c = f"toggle-{L['id']}"
    w, h, t, i, b, r = L["geo"]
    T, H = f".{c}__track", f".{c}__thumb"
    ON = f".{c}__input:checked + .{c}__track"
    HOV = f".{c}__control:hover .{c}__input{LIVE} + .{c}__track"
    HOV_OFF = f".{c}__control:hover .{c}__input:not(:checked){LIVE} + .{c}__track"   # the track's hover never hides the on colour
    lines = [
        f".{c} {{ --_w: {w}px; --_h: {h}px; --_t: {t}px; --_i: {i}px; --_b: {b}px; --_r: {r}px; --_k: 1; --_lh: 20px; --_gap: 10px; --_dir: 1; color: var(--fg, #111318); font-size: 14px; line-height: var(--_lh); }}",
        f".{c}:dir(rtl) {{ --_dir: -1; }}",
        # the whole row is the label: no dead gap between switch and text
        f".{c}__control {{ position: relative; display: inline-flex; align-items: flex-start; gap: var(--_gap); max-width: 100%; padding-block: 6px; cursor: pointer; user-select: none; }}",
        f".{c}__input {{ position: absolute; opacity: 0; width: 1px; height: 1px; margin: 0; pointer-events: none; }}",
        f"{T} {{ position: relative; flex: none; box-sizing: border-box; width: calc(var(--_w) * var(--_k)); height: calc(var(--_h) * var(--_k)); margin-block-start: calc((var(--_r) - var(--_h)) * var(--_k) / 2); border-radius: {L['radius']}; transition: background-color .2s, border-color .2s, box-shadow .2s, opacity .2s; {L['track']} }}",
        f"{H} {{ position: absolute; top: 50%; inset-inline-start: calc(var(--_i) * var(--_k)); display: grid; place-items: center; width: calc(var(--_t) * var(--_k)); height: calc(var(--_t) * var(--_k)); margin-top: calc(var(--_t) * var(--_k) / -2); border-radius: {L.get('thumb_radius', '50%')}; color: {L.get('ic', 'var(--muted, #6b7280)')}; transform: translateX(calc(var(--_x, 0px) * var(--_dir))); transition: transform .2s, background-color .2s, box-shadow .15s, scale .12s; {L['thumb']} }}",
        f"{ON} {{ {L['on_track']} }}",
        f"{ON} {H} {{ --_x: calc((var(--_w) - 2 * var(--_b) - var(--_t) - 2 * var(--_i)) * var(--_k)); color: {L.get('ic_on', 'var(--accent, #2f62e8)')}; {L.get('on_thumb', '')} }}",
        # state icons on the thumb: a cross when off, a tick when on
        f"{H} svg {{ width: calc(var(--_t) * var(--_k) * .62); height: calc(var(--_t) * var(--_k) * .62); }}",
        f".{c}__on {{ display: none; }}",
        f"{ON} .{c}__on {{ display: block; }}",
        f"{ON} .{c}__off {{ display: none; }}",
        f"{HOV_OFF} {{ {L.get('hover_track', '')} }}",
        f"{HOV} {H} {{ {L.get('hover_thumb', '')} }}",
        f".{c}__control:active .{c}__input{LIVE} + .{c}__track {H} {{ scale: .88; }}",
        f".{c}__input:focus-visible + .{c}__track {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}",
        # text: the first line sits level with the track
        f".{c}__text {{ display: grid; gap: 2px; min-width: 0; padding-block-start: max(0px, calc((var(--_r) * var(--_k) - var(--_lh)) / 2)); overflow-wrap: anywhere; }}",
        f".{c}__label {{ font-weight: 500; }}",
        f".{c}__state {{ color: var(--muted, #6b7280); font-size: 12px; line-height: 16px; }}",
        f".{c}__state-on {{ display: none; color: var(--fg, #111318); }}",
        f".{c}__input:checked ~ .{c}__text .{c}__state-on {{ display: inline; }}",
        f".{c}__input:checked ~ .{c}__text .{c}__state-off {{ display: none; }}",
        f".{c}__desc {{ color: var(--muted, #6b7280); font-size: 12px; line-height: 16px; }}",
        f".{c}__desc svg {{ margin-inline-end: 4px; vertical-align: -2px; }}",
        # layouts and sizes
        f".{c}--row .{c}__control {{ display: flex; flex-direction: row-reverse; justify-content: space-between; gap: 16px; width: 100%; }}",
        f".{c}--s {{ --_k: .75; --_lh: 18px; --_gap: 8px; font-size: 13px; }}",
        f".{c}--s .{c}__control {{ padding-block: 8px; }}",
        f".{c}--l {{ --_k: 1.2; --_lh: 24px; --_gap: 12px; font-size: 16px; }}",
        f".{c}--l .{c}__control {{ min-height: 44px; box-sizing: border-box; padding-block: 8px; }}",
        # disabled and locked: the value still shows (the thumb keeps its side); only the control is off
        f".{c}__control:has(.{c}__input:disabled) {{ color: var(--muted, #6b7280); cursor: not-allowed; }}",
        f".{c}__input:disabled + .{c}__track {{ opacity: .5; }}",
        # saving: the switch shows the new value, can't be changed again until the save settles, and says so
        f".{c}__control:has(.{c}__input[aria-busy=\"true\"]) {{ cursor: progress; }}",
        f".{c}__input[aria-busy=\"true\"] + .{c}__track {{ opacity: .7; }}",
        f".{c}__msg {{ display: flex; gap: 6px; margin: 2px 0 0; color: var(--muted, #6b7280); font-size: 12px; font-weight: 500; line-height: 16px; }}",
        f".{c}:not(.{c}--row) .{c}__msg {{ padding-inline-start: calc(var(--_w) * var(--_k) + var(--_gap)); }}",
        f".{c}__msg svg {{ flex: none; width: 14px; height: 14px; margin-top: 1px; }}",
        f".{c}__msg--error {{ color: color-mix(in srgb, {ERR} 72%, var(--fg, #111318)); }}",
        f".{c}__spinner {{ flex: none; box-sizing: border-box; width: 12px; height: 12px; margin-top: 2px; border: 2px solid currentColor; border-right-color: transparent; border-radius: 50%; animation: {c}-spin .8s linear infinite; }}",
        f"@keyframes {c}-spin {{ to {{ transform: rotate(1turn); }} }}",
        f"@media (prefers-reduced-motion: reduce) {{ {T}, {H} {{ transition: none; }} .{c}__control:active .{c}__input{LIVE} + .{c}__track {H} {{ scale: none; }} .{c}__spinner {{ animation: none; }} }}",
        # forced colours: draw the track and thumb in system colours, which would otherwise disappear
        f"@media (forced-colors: active) {{ {T} {{ forced-color-adjust: none; border-color: ButtonText; background: Canvas; box-shadow: inset 0 0 0 1px ButtonText; }} {H} {{ forced-color-adjust: none; background: ButtonText; color: Canvas; }} {ON} {{ border-color: Highlight; background: Highlight; box-shadow: none; }} {ON} {H} {{ background: HighlightText; color: Highlight; }} .{c}__input:disabled + .{c}__track {{ border-color: GrayText; box-shadow: inset 0 0 0 1px GrayText; }} .{c}__input:focus-visible + .{c}__track {{ outline-color: Highlight; }} }}",
    ]
    lines += [x.replace("{c}", c) for x in L.get("extra", [])]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
BASE = dict(
    label="Email notifications", desc="Weekly digest and mentions.", on_word="On", off_word="Off",
    reason="Only workspace admins can change this.", saving_text="Saving…",
    error_text="Couldn't turn on email notifications. Check your connection and try again.",
    checked=True,
)


def render(look, m, uid="email-alerts"):
    """HTML for one look in one state. m is BASE updated with the layout, size, state, content and parts."""
    m = {**BASE, **m}
    c = f"toggle-{look['id']}"
    mods = ""
    if m.get("layout") == "row":
        mods += f" {c}--row"
    if m.get("size") and m["size"] != "m":
        mods += f" {c}--{m['size']}"
    attrs = [f'class="{c}{mods}"']
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    locked = m.get("locked")
    desc = m["reason"] if locked else (m["desc"] if m.get("descs") else "")
    msg = m.get("saving") or m.get("failed")
    a = [f'class="{c}__input"', 'type="checkbox"', 'role="switch"']
    if m.get("checked"):
        a.append("checked")
    if m.get("disabled") or locked:
        a.append("disabled")
    if m.get("saving"):
        a += ['aria-busy="true"', 'aria-disabled="true"']
    described = " ".join(x for x in (f"{uid}-desc" if desc else "", f"{uid}-msg" if msg else "") if x)
    if described:
        a.append(f'aria-describedby="{described}"')
    thumb = (icon("check", 12, f"{c}__on", 3) + icon("cross", 12, f"{c}__off", 3)) if m.get("icons") else ""
    text = f'<span class="{c}__label">{_h.escape(m["label"])}</span>'
    if m.get("word"):
        text += (f'<span class="{c}__state" aria-hidden="true"><span class="{c}__state-on">{_h.escape(m["on_word"])}</span>'
                 f'<span class="{c}__state-off">{_h.escape(m["off_word"])}</span></span>')
    if desc:
        text += f'<span class="{c}__desc" id="{uid}-desc">{icon("lock", 12) if locked else ""}{_h.escape(desc)}</span>'
    out = [f'<div {" ".join(attrs)}>',
           f'  <label class="{c}__control">',
           f'    <input {" ".join(a)}>',
           f'    <span class="{c}__track"><span class="{c}__thumb">{thumb}</span></span>',
           f'    <span class="{c}__text">{text}</span>',
           "  </label>"]
    if m.get("saving"):
        out.append(f'  <p class="{c}__msg" id="{uid}-msg" role="status"><span class="{c}__spinner" aria-hidden="true"></span>{_h.escape(m["saving_text"])}</p>')
    elif m.get("failed"):
        out.append(f'  <p class="{c}__msg {c}__msg--error" id="{uid}-msg" role="alert">{icon("alert")}{_h.escape(m["error_text"])}</p>')
    out.append("</div>")
    return "\n".join(out)


def named(html):
    """Every switch has role="switch" and a visible label inside its <label>."""
    labels = len(_re.findall(r'__label">[^<]+<', html))
    return labels == html.count("<input") == html.count('role="switch"')


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = (":checked", ":disabled", 'aria-busy="true"', "__msg--error", "focus-visible", ":hover", ":active", ":dir(rtl)",
                "--row", "--s ", "--l ", "__on", "__state-on", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="On", m={}),
    dict(id="off", name="Off", m=dict(checked=False)),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="pressed", name="Pressed", m={}, force="active"),
    dict(id="disabled", name="Disabled", m=dict(disabled=True)),
    dict(id="saving", name="Saving", m=dict(saving=True)),
    dict(id="error", name="Couldn't save", m=dict(failed=True, checked=False)),
]
PARITY_STATES = ("default", "saving", "error")

CONTENT = [
    dict(id="long", name="Long labels", m=dict(label="Email notifications for mentions, comments and the weekly digest",
         desc="Sent to the address your workspace admin set up. Turn off to see them in the app only.")),
    dict(id="translated", name="Translated (+30%)", m=dict(label="E-Mail-Benachrichtigungen", desc="Wöchentliche Zusammenfassung und Erwähnungen.",
         on_word="Ein", off_word="Aus", reason="Nur Administratoren des Arbeitsbereichs können das ändern.", saving_text="Wird gespeichert…",
         error_text="E-Mail-Benachrichtigungen konnten nicht aktiviert werden. Prüfen Sie Ihre Verbindung und versuchen Sie es erneut.")),
    dict(id="rtl", name="Right to left", m=dict(dir="rtl", label="إشعارات البريد الإلكتروني", desc="ملخص أسبوعي وإشارات.",
         on_word="مفعّل", off_word="متوقف", reason="يمكن لمسؤولي مساحة العمل فقط تغيير هذا الإعداد.", saving_text="جارٍ الحفظ…",
         error_text="تعذّر تفعيل إشعارات البريد. تحقّق من الاتصال وحاول مرة أخرى.")),
]

CONTROLS = [
    dict(id="layout", name="Layout", default="inline", options=[
        dict(id="inline", name="Inline", m={}),
        dict(id="row", name="Setting row", m=dict(layout="row"))]),
    dict(id="size", name="Size", default="m", options=[
        dict(id="s", name="S", m=dict(size="s")),
        dict(id="m", name="M", m={}),
        dict(id="l", name="L", m=dict(size="l"))]),
]

PARTS = [
    dict(id="descs", name="Description", m=dict(descs=True)),
    dict(id="icons", name="State icon", m=dict(icons=True)),
    dict(id="word", name="State word", m=dict(word=True)),
    dict(id="locked", name="Locked, with reason", m=dict(locked=True)),
]

# Page settings read by tools/complete.py
LOCKED = ("Label", "names the setting")
WIDTH_LABEL = "Container width"
ANATOMY_DEMO = dict(descs=True, word=True, saving=True)
ANATOMY_BOX = "__track"
ANATOMY_SIDES = {"__input": "top", "__track": "left", "__thumb": "top", "__label": "right", "__state": "right", "__desc": "right", "__msg": "left"}


def tile(L):
    """The look tile: one switch, on, drawn inert, with a grey bar for its label."""
    c = f"toggle-{L['id']}"
    return (f'<span class="{c}"><span class="{c}__control"><input class="{c}__input" type="checkbox" role="switch" checked tabindex="-1">'
            f'<span class="{c}__track"><span class="{c}__thumb"></span></span><span class="lk__bar"></span></span></span>')


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-toggle.js composes the same way; tools/check.py compares the two."""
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
    """What render-toggle.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
EDGES = [
    dict(id="long-label", title="Long labels", why="Setting names get long, and a switch centred on a two-line label looks detached from it.",
         rule="Align the switch with the first line and let the label wrap. Never truncate a setting's name.",
         ms=[dict(CONTENT[0]["m"], descs=True)]),
    dict(id="translation", title="30% longer when translated", why="German and Finnish run 30–40% longer; a label squeezed beside a switch breaks first, and so does a state word.",
         rule="Give the text the remaining width and let it wrap. Translate the state words and messages with the label.",
         ms=[dict(CONTENT[1]["m"], descs=True, word=True)]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew, on is the thumb at the left. A switch that still slides right reads as off.",
         rule="Position the thumb with inset-inline-start and flip its travel under :dir(rtl). Icons on the thumb never mirror.",
         ms=[dict(CONTENT[2]["m"], word=True)]),
    dict(id="switch-or-checkbox", title="Switch or checkbox", why="A switch promises the change happens now. Inside a form that waits for Save, it misleads.",
         rule="Settings that apply at once: a switch. Choices sent with a form: a checkbox. If a page has a Save button, use checkboxes on it.",
         ms=[dict(layout="row", descs=True)]),
    dict(id="announce", title="Announced as a switch", why="A styled checkbox is read as “checkbox, checked”, which sounds like a form answer, not a live setting.",
         rule="Add role=\"switch\" to the input. Screen readers then say “switch, on” and “switch, off”, and Space still toggles it.",
         ms=[{}]),
    dict(id="not-colour", title="Not colour alone", why="Green or blue for on and grey for off is invisible to many colour-blind people, and the thumb's side is a weak cue at a glance.",
         rule="The thumb's side always changes. Where state matters, add the state icon on the thumb or the On / Off word.",
         ms=[dict(icons=True, word=True), dict(icons=True, word=True, checked=False)]),
    dict(id="autosave", title="Saving on change", why="A switch that saves to a server takes time. Without feedback people flip it again, or leave thinking it saved.",
         rule="Show the new value at once, mark the input aria-busy, ignore further changes until the save settles, and say “Saving…” in a role=\"status\" message.",
         ms=[STATES[6]["m"]]),
    dict(id="save-failed", title="When the save fails", why="If the request fails and the switch stays on, the screen lies about the setting.",
         rule="Put the switch back to its old value, keep focus on it, and say what failed and what to do in a role=\"alert\" message linked with aria-describedby.",
         ms=[STATES[7]["m"]]),
    dict(id="locked", title="Locked by permissions", why="In a shared workspace many settings belong to admins. A greyed-out switch with no reason looks broken.",
         rule="Keep showing the current value, disable the switch, and say who can change it, linked with aria-describedby. Hide it only if the value is irrelevant to this person.",
         ms=[dict(locked=True)]),
    dict(id="hit-area", title="The whole row is clickable", why="A switch only clickable on its 44px track leaves the label and description as dead space.",
         rule="Wrap the input, track, label and description in one <label>. In a settings list, use the Setting row layout so every row is a full-width target.",
         ms=[dict(layout="row", descs=True)]),
    dict(id="dense", title="Dense tables and filter bars", why="A full-size switch in every table row dominates the data it controls.",
         rule="Use size S, with a 36px row so the hit area stays usable. Keep size L for touch screens.",
         ms=[dict(size="s"), dict(size="s", checked=False)]),
    dict(id="high-impact", title="Settings with big consequences", why="One flip can sign out a whole company or delete data. A switch makes that as easy as muting a notification.",
         rule="Say the consequence in the description and ask for confirmation in a dialog before applying it. If it can't be undone, use a button, not a switch.",
         ms=[dict(layout="row", descs=True, checked=False, label="Require SSO for everyone", desc="Signs out everyone who isn't using SSO. You'll be asked to confirm.")]),
    dict(id="label-wording", title="Name the setting, not the action", why="“Turn on email notifications” reads wrong when it's already on, and “Disable…” makes off mean on.",
         rule="Label the thing being switched, in positive words: “Email notifications”. The switch says on or off.",
         ms=[{}]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove backgrounds and shadows, so a track drawn with them disappears.",
         rule="Under forced-colors: active, set forced-color-adjust: none on the track and thumb and draw them in ButtonText, Canvas, Highlight and HighlightText.",
         ms=[{}]),
    dict(id="reduced-motion", title="Reduced motion", why="A sliding thumb and a spinning indicator can bother people with vestibular disorders.",
         rule="Under prefers-reduced-motion the thumb jumps and the spinner stops; the side of the thumb and the “Saving…” text still say what's happening.",
         ms=[{}]),
]

SPEC = dict(
    use=["A setting that takes effect the moment it's switched: notifications, features, visibility.",
         "One on/off setting in a settings list, with a line of explanation.",
         "Turning something on for yourself or the workspace when it can be turned back off."],
    avoid=[("A choice that only applies when a form is sent", "a checkbox"),
           ("Two named options that aren't on and off", "a segmented control or radios"),
           ("An action, such as Publish or Delete", "a button"),
           ("A change that can't be undone", "a button with a confirmation")],
    anatomy=[("Switch", "__input", "Required", "A real checkbox with role=\"switch\", visually hidden; the track draws it."),
             ("Track", "__track", "Required", "Shows on or off by fill and colour."),
             ("Thumb", "__thumb", "Required", "Its side is the state; it can carry a tick or cross."),
             ("Label", "__label", "Required", "Names the setting. Inside the <label>, so the whole row is clickable."),
             ("State word", "__state", "Optional", "On or Off in words, hidden from screen readers (the switch role says it)."),
             ("Description", "__desc", "Optional", "One line of detail, or why it's locked, linked with aria-describedby."),
             ("Message", "__msg", "Optional", "Saving, or what went wrong, linked to the switch.")],
    keys=[("Tab / Shift+Tab", "Moves to and from the switch. Each switch is one tab stop."),
          ("Space", "Turns it on or off."),
          ("Enter", "Nothing on its own; in a form it submits. Don't make Enter toggle."),
          ("While saving", "Focus stays on the switch; further presses are ignored until it settles.")],
    sr=[("On", "“Email notifications, switch, on. Weekly digest and mentions.”"),
        ("Off", "“Email notifications, switch, off.”"),
        ("Without role=switch", "“Email notifications, checkbox, checked.” It works, but it sounds like a form answer, not a live setting."),
        ("Saving", "“Saving…” is read from the status message; the switch reports busy until the save settles."),
        ("Couldn't save", "The alert is read at once, and the switch is back to off."),
        ("Locked", "“Email notifications, switch, on, dimmed. Only workspace admins can change this.”")],
    responsive=[("Touch", "Size L gives a 44px row, and the whole row is the hit area."),
                ("Settings lists", "Use the Setting row layout: text on the left, switch at the far right, so switches line up down the list."),
                ("Labels", "Wrap, with the switch level with the first line."),
                ("Zoom 200%", "Text wraps instead of clipping; the switch grows with the page."),
                ("High contrast", "Track and thumb draw in ButtonText, and in Highlight when on, under forced colours.")],
    dos=[(dict(checked=False, label="Disable email notifications"), "Don't name the setting in the negative: off would mean on.",
          dict(checked=False), "Do name what's being switched, in positive words."),
         (dict(label="Email notifications for mentions, comments and the weekly digest"), "Don't pack the explanation into the label.",
          dict(descs=True), "Do keep the label short and explain underneath."),
         (dict(disabled=True), "Don't lock a setting without saying why.",
          dict(locked=True), "Do say who can change it."),
         (dict(failed=True, checked=False, error_text="Error."), "Don't show an error that doesn't say what happened.",
          STATES[7]["m"], "Do say what failed and what to do next.")],
)
