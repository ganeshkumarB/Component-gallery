"""Time pickers, covered end to end: one anatomy (a typed time field that is also a combobox, its time zone and a list
of suggested times), six looks that pair with the date picker looks of the same name, single times and start-end
ranges, 12- or 24-hour clocks, 15- or 30-minute steps, three sizes, every state and the edge cases scheduling
screens hit. Rendered by render() here and, in the browser, by src/assets/js/render-time.js (a line-for-line port;
tools/check.py compares the two).

Anatomy:  <div class="time-{look}[ --range][ --s|--l]" [dir] data-ug="time">
            <label __label for>Meeting start</label>   (a range: <span __label id> and a role="group" control)
            <div __control>
              [<svg __icon>] <input __field role="combobox" aria-autocomplete="list" aria-expanded aria-controls
                [aria-activedescendant] aria-describedby="{zone} {msg}">[ <span __dash> <input __field …>]
              [<span __zone id>UTC+5:30</span>]
            </div>
            [<p __msg>hint, or the error</p>]
            <div __pop [hidden]>
              <ul __list role="listbox" data-step data-clock [data-min data-max data-busy data-skip data-dur data-next]>
                <li __option[ --active] role="option" id data-time="09:30" aria-selected [aria-disabled]>
                  <svg __check> <span __time>9:30 AM</span>[ <span __dur>1 h</span>][ <span __meta>Priya busy</span>]
                </li>
              </ul>
            </div>
          </div>
The field always takes typing; the list is a shortcut. Focus never leaves the field: the highlighted time is
aria-activedescendant. time.js opens and closes the list, builds the whole day from data-step (the markup carries a
window of eight rows around the value so it stays small), moves the highlight with the arrow and Page keys, reads
typed times (9:30, 0930, 930pm, 21.30), writes them back in the locale's format and keeps a range's duration when the
start moves. The list is placed under the field; the gallery shows it in the flow so the page can measure it.
"""
import html as _h
import re as _re

SVG = '<svg class="{cls}" aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {"clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
         "check": '<path d="m5 12 4.5 4.5L19 7"/>',
         "alert": '<circle cx="12" cy="12" r="9"/><path d="M12 8v4M12 16h.01"/>'}


def icon(name, cls, size=16):
    return SVG.format(s=size, p=ICONS[name], cls=cls)


# ------------------------------------------------------------------ looks (the skin over the anatomy)
# vars: the look's sizes and selection colours. rules: its own CSS, with {c} for its class.
FOCUS = "outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px;"
LOOKS = [
    dict(id="outline", name="Outline", family="Outline", vars="", rules=[
        ".{c}__control { border: 1px solid var(--muted, #666e7b); background: var(--bg, #fff); }",
        ".{c}__control:hover { border-color: var(--fg, #111318); }",
        '.{c}:has(.{c}__field[aria-expanded="true"]) .{c}__control { border-color: var(--accent, #2f62e8); }',
        ".{c}:has(.{c}__field:focus-visible) .{c}__control { border-color: var(--accent, #2f62e8); " + FOCUS + " }",
        ".{c}__pop { padding: calc(6px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 14px; background: var(--bg, #fff); box-shadow: 0 12px 32px -8px rgba(16, 24, 40, .2), 0 2px 6px rgba(16, 24, 40, .06); }"],
     note="The reference picker: an outlined field that lines up with text inputs and the Outline date picker, and a list on a raised card with a tinted, ticked choice."),
    dict(id="soft", name="Soft", family="Filled", vars="--_or: 10px;", rules=[
        ".{c}__control { border: 1px solid transparent; border-bottom-color: var(--muted, #666e7b); background: var(--bg-2, #f4f5f7); }",
        ".{c}__control:hover { border-bottom-color: var(--fg, #111318); }",
        '.{c}:has(.{c}__field[aria-expanded="true"]) .{c}__control { border-bottom-color: var(--accent, #2f62e8); }',
        ".{c}:has(.{c}__field:focus-visible) .{c}__control { border-color: var(--accent, #2f62e8); background: var(--bg, #fff); " + FOCUS + " }",
        ".{c}__zone { background: var(--bg, #fff); }",
        ".{c}__pop { padding: calc(6px * var(--_k)); border-radius: 16px; background: var(--bg, #fff); box-shadow: 0 0 0 1px var(--line, #e5e7eb), 0 18px 40px -12px rgba(16, 24, 40, .25); }"],
     note="A filled field for settings panels and booking cards, with the zone on its own chip. The field keeps a --muted baseline so its edge passes 3:1."),
    dict(id="compact", name="Compact", family="Dense", vars="--_row: 30px; --_h: 32px; --_fr: 6px; --_or: 4px;", rules=[
        ".{c} { font-size: 13px; }",
        ".{c}__control { padding-inline: 8px; border: 1px solid var(--muted, #666e7b); background: var(--bg, #fff); }",
        ".{c}__control:hover { border-color: var(--fg, #111318); }",
        '.{c}:has(.{c}__field[aria-expanded="true"]) .{c}__control { border-color: var(--accent, #2f62e8); }',
        ".{c}:has(.{c}__field:focus-visible) .{c}__control { border-color: var(--accent, #2f62e8); " + FOCUS + " }",
        ".{c}__pop { padding: 2px; border: 1px solid var(--line, #e5e7eb); border-radius: 8px; background: var(--bg, #fff); box-shadow: 0 8px 20px -6px rgba(16, 24, 40, .18); }"],
     note="32px fields and 30px rows for shift rosters, table cells and filter bars, where the picker sits beside other compact controls. Rows stay above the 24px target size."),
    dict(id="underline", name="Underline", family="Editorial", vars="--_fr: 0px; --_or: 0px; --_sel: var(--fg, #111318); --_on: var(--bg, #fff);", rules=[
        ".{c}__control { padding-inline: 0; border-bottom: 1px solid var(--muted, #666e7b); }",
        ".{c}__control:hover { border-bottom-color: var(--fg, #111318); }",
        '.{c}:has(.{c}__field[aria-expanded="true"]) .{c}__control { border-bottom-color: var(--fg, #111318); }',
        ".{c}:has(.{c}__field:focus-visible) .{c}__control { border-bottom-color: var(--accent, #2f62e8); box-shadow: inset 0 -2px 0 var(--accent, #2f62e8); }",
        ".{c}:has(.{c}__field[aria-invalid=\"true\"]:focus-visible) .{c}__control { border-color: var(--danger, #b42318); box-shadow: inset 0 0 0 1px var(--danger, #b42318); outline: 2px solid var(--danger, #b42318); outline-offset: 2px; }",  # keep the error edge; focus adds a ring
        ".{c}:has(.{c}__field[readonly]) .{c}__control, .{c}:has(.{c}__field:disabled) .{c}__control { background: transparent; border-bottom: 1px dashed var(--muted, #666e7b); }",
        ".{c}__pop { border-top: 2px solid var(--fg, #111318); background: var(--bg, #fff); box-shadow: 0 14px 30px -10px rgba(16, 24, 40, .22); }"],
     note="A single-line field and an ink selection on square rows, for reports, forms set in prose and editorial screens. The chosen time is inverted, so it never reads as merely highlighted."),
    dict(id="mono", name="Mono", family="Developer", vars="--_h: 36px; --_fr: 6px; --_or: 4px;", rules=[
        ".{c}__field, .{c}__list, .{c}__zone { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 13px; }",
        ".{c}__time { min-width: 8ch; text-align: end; }",
        ".{c}__control { border: 1px solid var(--muted, #666e7b); background: var(--bg-2, #f4f5f7); }",
        ".{c}__control:hover { border-color: var(--fg, #111318); }",
        '.{c}:has(.{c}__field[aria-expanded="true"]) .{c}__control { border-color: var(--fg, #111318); }',
        ".{c}:has(.{c}__field:focus-visible) .{c}__control { border-color: var(--accent, #2f62e8); background: var(--bg, #fff); " + FOCUS + " }",
        ".{c}__pop { border: 1px solid var(--line, #e5e7eb); border-radius: 6px; background: var(--bg, #fff); box-shadow: 0 6px 16px -6px rgba(16, 24, 40, .2); }"],
     note="Monospace times aligned on the colon (9:30 sits under 10:30), for on-call rotas, maintenance windows and job schedules where times sit next to IDs and logs."),
    dict(id="brutalist", name="Brutalist", family="Playful", vars="--_fr: 0px; --_or: 0px; --_sel: #fde047; --_on: #111; --_ring: var(--fg, #111318);", rules=[
        ".{c}__control, .{c}__pop {  --muted: color-mix(in srgb, var(--fg, #111318) 50%, #8597ae); --line: var(--fg, #111318); --bg-2: color-mix(in srgb, var(--bg, #ffffff) 78%, #fac800); color: var(--fg, #111318); }",
        ".{c}__control { border: 2px solid var(--fg, #111318); background: var(--bg, #ffffff); box-shadow: 3px 3px 0 var(--fg, #111318); }",
        ".{c}__control:hover { box-shadow: 4px 4px 0 var(--fg, #111318); }",
        '.{c}:has(.{c}__field[aria-expanded="true"]) .{c}__control { box-shadow: 1px 1px 0 var(--fg, #111318); }',
        ".{c}:has(.{c}__field:focus-visible) .{c}__control { " + FOCUS + " }",
        ".{c}__pop { border: 2px solid var(--fg, #111318); background: var(--bg, #ffffff); box-shadow: 5px 5px 0 var(--fg, #111318); font-family: ui-monospace, monospace; }"],
     note="A white box with a frame and a hard shadow, and a yellow choice; its own colours in light mode and the page's in dark mode. Pairs with the Brutalist date picker."),
]
FAMILIES = ["Outline", "Filled", "Dense", "Editorial", "Developer", "Playful"]
META = "color-mix(in srgb, var(--muted, #666e7b) 75%, var(--fg, #111318))"
SELECTED = '.{c}__option[aria-selected="true"]'


def look_css(L):
    c = f"time-{L['id']}"
    sel = SELECTED.replace("{c}", c)
    lines = [
        f".{c} {{ --_k: var(--density, 1); --_row: 36px; --_h: 40px; --_fr: 10px; --_or: 8px; {L['vars']} position: relative; display: inline-grid; gap: 8px; width: 232px; max-width: 100%; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}",
        f".{c}--range {{ width: 320px; max-width: 100%; }}",
        f".{c}__label {{ font-size: 13px; font-weight: 500; line-height: 18px; overflow-wrap: anywhere; }}",
        f".{c}__control {{ display: flex; align-items: center; gap: calc(8px * var(--_k)); box-sizing: border-box; min-height: calc(var(--_h) * var(--_k)); padding-inline: calc(12px * var(--_k)); border-radius: var(--_fr); cursor: text; transition: border-color .15s, background-color .15s, box-shadow .15s; }}",
        f".{c}__icon {{ flex: none; color: var(--muted, #666e7b); transition: color .15s; }}",
        f'.{c}:has(.{c}__field[aria-expanded="true"]) .{c}__icon {{ color: var(--accent, #2f62e8); }}',
        f".{c}__field {{ flex: 1 1 0; box-sizing: border-box; width: 100%; min-width: 0; height: calc((var(--_h) - 2px) * var(--_k)); margin: 0; padding: 0; border: 0; background: transparent; color: inherit; font: inherit; font-variant-numeric: tabular-nums; }}",
        f".{c}__field:focus-visible {{ outline: none; }}",
        f".{c}__field::placeholder {{ color: var(--muted, #666e7b); opacity: 1; }}",
        f".{c}__field:disabled {{ cursor: not-allowed; -webkit-text-fill-color: currentColor; }}",
        f".{c}__dash {{ flex: none; color: var(--muted, #666e7b); }}",
        # the zone is text, not decoration: the fields point at it with aria-describedby
        f".{c}__zone {{ flex: none; padding: 2px 8px; border-radius: 6px; color: {META}; font-size: 12px; font-weight: 500; line-height: 16px; white-space: nowrap; unicode-bidi: isolate; }}",
        f".{c}:dir(rtl) .{c}__zone {{ direction: ltr; }}",
        f".{c}__msg {{ display: flex; gap: 6px; margin: 0; color: var(--muted, #666e7b); font-size: 12px; line-height: 16px; overflow-wrap: anywhere; }}",
        f".{c}__msg svg {{ flex: none; width: 14px; height: 14px; margin-top: 1px; }}",
        # error: a border, an icon and a message that says how to fix it (never colour alone)
        f'.{c}:has(.{c}__field[aria-invalid="true"]) .{c}__control {{ border-color: var(--danger, #b42318); box-shadow: inset 0 0 0 1px var(--danger, #b42318); }}',
        f'.{c}:has(.{c}__field[aria-invalid="true"]) .{c}__msg {{ color: var(--danger, #b42318); font-weight: 500; }}',
        # disabled: unavailable for now; read-only: visible and copyable, with no list
        f".{c}:has(.{c}__field:disabled) {{ color: var(--muted, #666e7b); }}",
        f".{c}:has(.{c}__field:disabled) .{c}__control {{ border-color: transparent; background: var(--bg-2, #f4f5f7); box-shadow: none; opacity: .7; cursor: not-allowed; }}",
        f".{c}:has(.{c}__field[readonly]) .{c}__control {{ border-color: transparent; background: var(--bg-2, #f4f5f7); box-shadow: none; cursor: default; }}",
        f".{c}:has(.{c}__field[readonly]:focus-visible) .{c}__control {{ outline: 2px solid var(--muted, #666e7b); outline-offset: 2px; }}",
        # the list: under the field (under the end field when it belongs to the end), aligned to its start
        f".{c}__pop {{ position: absolute; top: calc(100% + 4px); inset-inline-start: 0; z-index: 20; box-sizing: border-box; min-width: 100%; width: max-content; max-width: calc(100vw - 16px); padding: calc(4px * var(--_k)); animation: {c}-in .12s ease-out; }}",
        f".{c}__pop[hidden] {{ display: none; }}",
        f"@keyframes {c}-in {{ from {{ opacity: 0; transform: translateY(-4px); }} }}",
        f".{c}--range .{c}__pop {{ min-width: 220px; }}",
        f'.{c}--range:has(.{c}__dash ~ .{c}__field[aria-expanded="true"]) .{c}__pop {{ inset-inline: auto 0; }}',
        f".{c}__list {{ position: relative; display: grid; gap: 1px; max-height: calc(var(--_row) * 6.5 * var(--_k)); margin: 0; padding: 0; list-style: none; overflow-y: auto; overscroll-behavior: contain; }}",
        f".{c}__option {{ display: flex; align-items: center; gap: calc(8px * var(--_k)); box-sizing: border-box; min-height: calc(var(--_row) * var(--_k)); padding-inline: calc(10px * var(--_k)) calc(12px * var(--_k)); border-radius: var(--_or); font-variant-numeric: tabular-nums; white-space: nowrap; cursor: pointer; }}",
        f".{c}__check {{ flex: none; visibility: hidden; }}",
        f'.{c}__option:not([aria-selected="true"]):not([aria-disabled="true"]):hover {{ background: var(--bg-2, #f4f5f7); }}',
        f'.{c}__option:not([aria-disabled="true"]):active {{ background: color-mix(in srgb, var(--fg, #111318) 10%, var(--bg, #fff)); }}',
        f".{c}__option--active {{ outline: 2px solid var(--_ring, var(--accent, #2f62e8)); outline-offset: -2px; }}",
        f"{sel} {{ background: var(--_sel, color-mix(in srgb, var(--accent, #2f62e8) 12%, var(--bg, #fff))); color: var(--_on, var(--fg, #111318)); font-weight: 600; }}",
        f"{sel} .{c}__check {{ visibility: visible; }}",
        f".{c}__dur, .{c}__meta {{ margin-inline-start: auto; padding-inline-start: 12px; color: {META}; font-size: 12px; font-weight: 400; }}",
        f".{c}__dur + .{c}__meta {{ margin-inline-start: 0; }}",
        f"{sel} :is(.{c}__dur, .{c}__meta) {{ color: inherit; }}",
        # unavailable: dimmed and struck through, still reachable with the arrow keys
        f'.{c}__option[aria-disabled="true"] {{ color: var(--muted, #666e7b); cursor: not-allowed; }}',
        f'.{c}__option[aria-disabled="true"] .{c}__time {{ text-decoration: line-through; }}',
        f".{c}--s {{ --_k: calc(.89 * var(--density, 1)); }}",
        f".{c}--l {{ --_k: calc(1.22 * var(--density, 1)); }}",
    ]
    lines += [x.replace("{c}", c) for x in L["rules"]]
    lines += [
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__pop {{ animation: none; }} .{c}__control, .{c}__icon {{ transition: none; }} }}",
        # forced colours drop fills and shadows: outline the field and the list, and mark the times with system colours
        f'@media (forced-colors: active) {{ .{c}__control, .{c}__pop {{ border: 1px solid CanvasText; }} .{c}:has(.{c}__field:focus-visible) .{c}__control {{ outline: 2px solid Highlight; }} .{c}__option--active {{ outline: 2px solid Highlight; }} {sel} {{ background: Highlight; color: HighlightText; forced-color-adjust: none; }} {sel}.{c}__option--active {{ outline-color: CanvasText; }} }}',
    ]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
# Times are minutes after midnight. at: the single time; rs and re: a range's start and end.
BASE = dict(label="Meeting start", range_label="Shift", start_label="Start time", end_label="End time",
            hint="Type a time like 9:30 or 2pm.", ph12="h:mm AM", ph24="hh:mm", clock="12", t12="{h}:{mm} {ap}",
            am="AM", pm="PM", zone="UTC+5:30", icon=True, dur_h="{h} h", dur_m="{m} min", dur_hm="{h} h {m} min",
            next_day="Next day", busy_text="Priya busy", skip_text="Skipped", durations=True,
            open=True, step=30, rows=8, at=570, rs=570, re=630)


def _hm(t):
    t %= 1440
    return f"{t // 60:02d}:{t % 60:02d}"


def _fmt(m, t):
    t %= 1440
    h, mi = t // 60, t % 60
    if m.get("clock") == "24":
        return f"{h:02d}:{mi:02d}"
    return m["t12"].replace("{h}", str(h % 12 or 12)).replace("{mm}", f"{mi:02d}").replace("{ap}", m["pm"] if h >= 12 else m["am"])


def _dur(m, d):
    h, mi = d // 60, d % 60
    t = m["dur_hm"] if h and mi else m["dur_h"] if h else m["dur_m"]
    return t.replace("{h}", str(h)).replace("{m}", str(mi))


def render(look, m, uid="meet"):
    """HTML for one look in one state. m is BASE updated with the mode, clock, step, size, state, content and parts."""
    m = {**BASE, **m}
    c = f"time-{look['id']}"
    esc = _h.escape
    rng = bool(m.get("range"))
    ro, off = bool(m.get("readonly")), bool(m.get("disabled"))
    opened = bool(m.get("open")) and not ro and not off
    filled = not m.get("empty")
    typed = m.get("typed") or ""
    owner = "end" if rng and filled else "start"  # whose list is on screen: a filled range shows the end list, with durations
    err = m.get("error") or ""
    msg = err or m.get("hint") or ""
    zone = m.get("zone") or ""
    h24 = m.get("clock") == "24"
    rows = _window(m, rng, owner, filled, typed)
    active = m["active"] if m.get("active") else next((r["a"] for r in rows if r["sel"]), None)
    mods = f" {c}--range" if rng else ""
    if m.get("size") and m["size"] != "m":
        mods += f" {c}--{m['size']}"
    attrs = [f'class="{c}{mods}"']
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    attrs.append('data-ug="time"')
    out = [f'<div {" ".join(attrs)}>']
    if rng:
        out.append(f'  <span class="{c}__label" id="{uid}-label">{esc(m["range_label"])}</span>')
        out.append(f'  <div class="{c}__control" role="group" aria-labelledby="{uid}-label">')
    else:
        out.append(f'  <label class="{c}__label" id="{uid}-label" for="{uid}">{esc(m["label"])}</label>')
        out.append(f'  <div class="{c}__control">')
    if m.get("icon"):
        out.append(f"    {icon('clock', f'{c}__icon')}")
    desc = " ".join(x for x in (f"{uid}-zone" if zone else "", f"{uid}-msg" if msg else "") if x)

    def field(fid, value, name, own):
        a = [f'class="{c}__field"', f'id="{fid}"', 'type="text"', 'autocomplete="off"', f'placeholder="{esc(m["ph24"] if h24 else m["ph12"])}"']
        if not ro:
            a += ['role="combobox"', 'aria-autocomplete="list"', f'aria-expanded="{"true" if opened and own else "false"}"', f'aria-controls="{uid}-list"']
            if opened and own and active is not None:
                a.append(f'aria-activedescendant="{uid}-o{active % 1440}"')
        if value:
            a.append(f'value="{esc(value)}"')
        if name:
            a.append(f'aria-label="{esc(name)}"')
        if err and (fid == uid or not typed):
            a.append('aria-invalid="true"')
        if desc:
            a.append(f'aria-describedby="{desc}"')
        if off:
            a.append("disabled")
        if ro:
            a.append("readonly")
        return f'    <input {" ".join(a)}>'
    if rng:
        out.append(field(uid, typed or (_fmt(m, m["rs"]) if filled else ""), m["start_label"], owner == "start"))
        out.append(f'    <span class="{c}__dash" aria-hidden="true">–</span>')
        out.append(field(f"{uid}-end", _fmt(m, m["re"]) if filled else "", m["end_label"], owner == "end"))
    else:
        out.append(field(uid, typed or (_fmt(m, m["at"]) if filled else ""), "", True))
    if zone:
        out.append(f'    <span class="{c}__zone" id="{uid}-zone">{esc(zone)}</span>')
    out.append("  </div>")
    if msg:
        out.append(f'  <p class="{c}__msg" id="{uid}-msg">{icon("alert", f"{c}__alert", 14) if err else ""}{esc(msg)}</p>')
    if not ro:
        out += _list(c, m, uid, rng, owner, opened, rows, active)
    out.append("</div>")
    return "\n".join(out)


def _window(m, rng, owner, filled, typed):
    """The rows the markup carries: eight around the value (time.js builds the whole day when the list opens).
    a: minutes from the start of the start's day (past 1440 is the next day); d: the duration, in an end list."""
    step, n = m["step"], m["rows"]
    out = []
    if owner == "end":
        rs = m["rs"]
        d = (m["re"] - rs) % 1440 or step
        first = max(step, d - 2 * step)
        for i in range(n):
            a = rs + first + i * step
            out.append(dict(a=a, d=a - rs, sel=a == rs + d and not typed))
    else:
        center = m["rs"] if rng else m["at"]
        first = max(0, min(center - 2 * step, 1440 - n * step))
        first -= first % step
        pick = filled and not typed and not rng
        for i in range(n):
            a = first + i * step
            out.append(dict(a=a, d=None, sel=pick and a == m["at"]))
    return out


def _list(c, m, uid, rng, owner, opened, rows, active):
    esc = _h.escape
    la = [f'class="{c}__list"', 'role="listbox"', f'id="{uid}-list"']
    if rng:
        la.append(f'aria-label="{esc(m["end_label"] if owner == "end" else m["start_label"])}"')
    else:
        la.append(f'aria-labelledby="{uid}-label"')
    la.append(f'data-step="{m["step"]}"')
    la.append(f'data-clock="{24 if m.get("clock") == "24" else 12}"')
    if m.get("min"):
        la.append(f'data-min="{_hm(m["min"])}"')
    if m.get("max"):
        la.append(f'data-max="{_hm(m["max"])}"')
    if m.get("busy"):
        la.append(f'data-busy="{" ".join(_hm(t) for t in m["busy"])}" data-busy-text="{esc(m["busy_text"])}"')
    if m.get("skip"):
        la.append(f'data-skip="{" ".join(_hm(t) for t in m["skip"])}" data-skip-text="{esc(m["skip_text"])}"')
    if rng:
        if m.get("durations"):
            la.append(f'data-dur="{esc(m["dur_h"])}|{esc(m["dur_m"])}|{esc(m["dur_hm"])}"')
        la.append(f'data-next="{esc(m["next_day"])}"')
    out = [f'  <div class="{c}__pop"{"" if opened else " hidden"}>', f'    <ul {" ".join(la)}>']
    limits = bool(m.get("min") or m.get("max"))
    for r in rows:
        a = r["a"]
        t, nxt = a % 1440, a >= 1440
        skip = t in (m.get("skip") or [])
        dis = (m.get("min") and t < m["min"]) or (m.get("max") and t > m["max"]) or (nxt and limits) or skip
        cls = f"{c}__option" + (f" {c}__option--active" if active is not None and a == active else "")
        o = [f'class="{cls}"', 'role="option"', f'id="{uid}-o{t}"', f'data-time="{_hm(t)}"', f'aria-selected="{"true" if r["sel"] else "false"}"']
        if dis:
            o.append('aria-disabled="true"')
        body = icon("check", f"{c}__check", 14) + f'<span class="{c}__time">{esc(_fmt(m, t))}</span>'
        # each extra starts with a space: flex hides it, and the option's name reads “10:30 AM 1 h”, not “10:30 AM1 h”
        if r["d"] is not None and m.get("durations"):
            body += f'<span class="{c}__dur"> {esc(_dur(m, r["d"]))}</span>'
        note = m["skip_text"] if skip else m["busy_text"] if t in (m.get("busy") or []) else m["next_day"] if nxt else ""
        if note:
            body += f'<span class="{c}__meta"> {esc(note)}</span>'
        out.append(f'      <li {" ".join(o)}>{body}</li>')
    out += ["    </ul>", "  </div>"]
    return out


def named(html):
    """Every field has a label or an aria-label, every listbox and option a name, and every button text or an aria-label."""
    fors = set(_re.findall(r'\sfor="([^"]+)"', html))
    for tag in _re.findall(r"<input [^>]*>", html):
        if "aria-label=" not in tag and not any(f'id="{f}"' in tag for f in fors):
            return False
    if any("aria-label" not in t for t in _re.findall(r'<ul [^>]*role="listbox"[^>]*>', html)):
        return False
    return all("aria-label=" in b or _re.search(r">[^<\s]", b) for b in _re.findall(r"<button [^>]*>[^<]*", html))


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = (":disabled", "[readonly]", 'aria-invalid="true"', 'aria-expanded="true"', "[hidden]", 'aria-selected="true"', 'aria-disabled="true"',
                "__option--active", "__dur", "__meta", "__zone", "--range", "--s ", "--l ", ":dir(rtl)",
                "focus-visible", ":hover", ":active", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
ERROR = dict(open=False, typed="9:75", error="There's no 9:75. Enter a time like 9:30 AM or 14:30.")
STATES = [
    dict(id="default", name="Open", m={}),
    dict(id="empty", name="Empty", m=dict(open=False, empty=True)),
    dict(id="filled", name="Filled", m=dict(open=False)),
    dict(id="hover", name="Hover", m=dict(open=False), force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="disabled", name="Disabled", m=dict(open=False, disabled=True, hint="Locked once the roster is published. Ask Priya Nair to reopen it.")),
    dict(id="readonly", name="Read-only", m=dict(open=False, readonly=True, hint="Set by the Northwind Traders support contract.")),
    dict(id="error", name="Error", m=ERROR),
]
PARITY_STATES = ("default", "empty", "error")

CONTENT = [
    dict(id="long", name="Long text", m=dict(label="Start time for the quarterly business review with Northwind Traders",
         range_label="Support coverage window for the Acme Logistics warehouse night shift",
         hint="Type a time like 9:30 or 2pm. Invitees in other time zones see it in their own time.")),
    dict(id="translated", name="Translated (+30%)", m=dict(label="Besprechungsbeginn", range_label="Schichtzeit", start_label="Beginn", end_label="Ende",
         hint="Uhrzeit eingeben, z. B. 9:30 oder 1430.", clock="24", dur_h="{h} Std.", dur_m="{m} Min.", dur_hm="{h} Std. {m} Min.",
         next_day="Folgetag", busy_text="Priya belegt", skip_text="Entfällt")),
    dict(id="rtl", name="Right to left", m=dict(dir="rtl", label="وقت بدء الاجتماع", range_label="الوردية", start_label="وقت البداية", end_label="وقت النهاية",
         hint="اكتب وقتًا مثل 9:30 أو 2م.", am="ص", pm="م", dur_h="{h} س", dur_m="{m} د", dur_hm="{h} س {m} د",
         next_day="اليوم التالي", busy_text="بريا مشغولة", skip_text="غير موجود")),
]

CONTROLS = [
    dict(id="mode", name="Mode", default="single", options=[
        dict(id="single", name="Single", m={}),
        dict(id="range", name="Range", m=dict(range=True))]),
    dict(id="clock", name="Clock", default="locale", options=[
        dict(id="locale", name="Locale", m={}),
        dict(id="12", name="12-hour", m=dict(clock="12")),
        dict(id="24", name="24-hour", m=dict(clock="24"))]),
    dict(id="step", name="Step", default="30", options=[
        dict(id="15", name="15 min", m=dict(step=15)),
        dict(id="30", name="30 min", m={})]),
    dict(id="size", name="Size", default="m", options=[
        dict(id="s", name="S", m=dict(size="s")),
        dict(id="m", name="M", m={}),
        dict(id="l", name="L", m=dict(size="l"))]),
]

PARTS = [
    dict(id="hint", name="Format hint", on=True, off=dict(hint="")),
    dict(id="zone", name="Time zone", on=True, off=dict(zone="")),
    dict(id="icon", name="Clock icon", on=True, off=dict(icon=False)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Label", "names the field and its list")
WIDTH_LABEL = "Container width"
ANATOMY_DEMO = dict(range=True, busy=[660])
ANATOMY_BOX = "__control"
ANATOMY_SIDES = {"__label": "left", "__icon": "left", "__field": "left", "__zone": "right", "__msg": "left", "__list": "left",
                 "__option": "left", "__dur": "right", "__meta": "right"}
ANATOMY_PICK = {}
INLINE = True  # the field and its list size to their content: centre them on the canvas
JS = dict(file="time.js", parts=["*"], required=True, note="Opening the list, the arrow keys and reading typed times need",
          facts="opens the list, moves through it, reads typed times and keeps a range's length when the start moves")


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-time.js composes the same way; tools/check.py compares the two."""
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
    """What render-time.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
EDGES = [
    dict(id="typing", title="Typing or picking", why="People who know the time type it faster than they scroll a list of 48, and they type it every way: 9:30, 0930, 930pm, 21.30.",
         rule="The field always takes typing and reads all of these. When it loses focus it writes the time back in the locale's format (9:30 PM), so people see how it was read.",
         ms=[dict(open=False, typed="930pm", hint="Reads as 9:30 PM when you leave the field."), dict(open=False, at=1290)]),
    dict(id="clock", title="12-hour or 24-hour", why="Teams in the US and India read 2:00 PM; most of Europe reads 14:00. A product that picks one clock for everyone makes half its users convert in their heads.",
         rule="Take the clock from the user's locale (Intl's hourCycle), not from the design file, and accept both when typing: 14:00 and 2pm work either way.",
         ms=[dict(open=False, at=840), dict(open=False, at=840, clock="24")]),
    dict(id="ambiguous", title="AM or PM", why="In a 12-hour field, 2:00 could be two at night or two in the afternoon, and a review booked at 2 AM lands in nobody's day.",
         rule="Without AM or PM, read the hour inside the allowed hours (2:00 is 2:00 PM when the day runs 9 to 6), otherwise as a 24-hour time. Write back the full time so the reading is visible and easy to fix.",
         ms=[dict(open=False, at=840, hint="You typed 2:00. Read as 2:00 PM, inside business hours.")]),
    dict(id="time-zones", title="Time zones", why="A 9:30 stand-up in Bengaluru is 4:00 in London. A time saved without its zone moves by hours when someone in another office opens the record.",
         rule="Show the zone beside the time and point the field at it with aria-describedby. Save the time with an IANA zone (Asia/Kolkata), not a fixed offset, and when invitees span zones say what the time is for them.",
         ms=[dict(open=False, hint="Asia/Kolkata. Marcus Lee in London sees 4:00 AM.")]),
    dict(id="dst", title="Clock changes", why="On the night clocks go forward, 2:00 to 2:59 AM doesn't exist; when they go back, 1:30 AM happens twice. Night shifts and scheduled jobs land on exactly these hours.",
         rule="Resolve times with the zone's rules on the server. On those dates mark the missing times unavailable and say why in words, and label the repeated hour with its offset.",
         ms=[dict(zone="UTC−5", at=60, skip=[120, 150], hint="9 March 2025, New York: clocks jump from 2:00 to 3:00 AM.")]),
    dict(id="min-max", title="Business hours", why="Support calls and deliveries can only be booked inside opening hours, but a list of identical times doesn't say which ones are closed.",
         rule="Mark times outside the hours with aria-disabled and a strike-through, keep them in the list so the arrow keys don't jump, say the hours in the hint, and reject typed times outside them.",
         ms=[dict(min=540, max=1080, at=540, hint="9:00 AM to 6:00 PM, Northwind Traders' support hours.")]),
    dict(id="steps", title="15 or 30 minutes", why="A list of every minute has 1,440 rows and every 5 minutes 288. Nobody scrolls that, and most meetings start on the quarter hour.",
         rule="Suggest every 15 or 30 minutes, matching the calendar grid. Typing still takes any minute (9:40); the list highlights the nearest suggestion without changing what was typed.",
         ms=[dict(step=15, typed="9:40 AM", active=585, hint="Any minute works. 9:45 AM is the nearest suggestion.")]),
    dict(id="range", title="Start and end", why="Meetings and shifts are booked by length, but two plain time lists make people work out the end time in their heads, and moving the start leaves the end behind.",
         rule="One control with two fields. The end list starts after the start and shows each time's duration (10:30 AM, 1 h). Moving the start moves the end with it, keeping the duration.",
         ms=[dict(range=True)]),
    dict(id="overnight", title="Past midnight", why="Night shifts at Acme Logistics run from 10 PM to 6 AM. An end “before” the start gets rejected as an error, or saved as a negative duration.",
         rule="An end earlier than the start means the next day. The end list keeps counting past midnight, marks those times “Next day” in words, and the hint says so.",
         ms=[dict(range=True, rs=1320, re=360, range_label="Night shift", hint="Ends 6:00 AM the next day, after 8 h.")]),
    dict(id="conflicts", title="Busy times", why="Booking a review at a time Priya Nair is already in a meeting means a reschedule later, but the list shows every time as equal.",
         rule="Mark times when invitees are busy in words (“Priya busy”), never with colour alone, and keep them selectable: people sometimes book over a conflict on purpose.",
         ms=[dict(busy=[600, 630])]),
    dict(id="keyboard", title="Keyboard", why="A list of 48 times is unusable if Tab stops on each one, and a picker that only opens with a mouse locks keyboard users out.",
         rule="Focus stays in the field and the list never takes a tab stop. ↓ opens it, ↑ ↓ move the highlight (aria-activedescendant), Page Up and Page Down move an hour, Enter picks, Esc closes and keeps the typed text.",
         ms=[dict()]),
    dict(id="translation", title="30% longer when translated", why="German labels run longer, durations change words (1 Std. 30 Min.) and German readers expect 24-hour times.",
         rule="Let the label wrap, keep each time on one line, and translate durations and notes and take the clock from the locale.",
         ms=[dict(CONTENT[1]["m"], range=True)]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the field and the list run right to left, but offsets like UTC+5:30 are still read left to right and break when mirrored.",
         rule="The control and the list mirror under dir=\"rtl\" with logical properties; the zone is isolated and set left to right so it keeps its order, and durations sit on the left.",
         ms=[dict(CONTENT[2]["m"], range=True)]),
    dict(id="invalid", title="Impossible times", why="Lenient date libraries roll 9:75 over to 10:15 and save it without a word.",
         rule="Mark an unreadable time invalid when the field loses focus, with a message that gives a valid example. Never roll the minutes over silently.",
         ms=[ERROR]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours drop fills, so the chosen time and the highlighted one look like every other row.",
         rule="Under forced-colors: active the chosen time uses Highlight, the highlighted one gets a Highlight outline, the tick stays, and unavailable times keep their strike-through.",
         ms=[dict(min=540, max=1080, at=540, hint="")]),
]

SPEC = dict(
    use=["A time on its own or next to a date picker: a meeting start, a shift, a cut-off for a deadline.",
         "A start and an end where the length matters: meetings, shifts, maintenance windows.",
         "Times limited to business or service hours, or to when invitees are free."],
    avoid=[("A length on its own (“how long”)", "a number field with a unit, or a select of durations"),
           ("A precise timestamp with seconds", "a text field with the format and the zone shown"),
           ("Relative times like “in 2 hours”", "a select with presets"),
           ("A few fixed slots to book", "radio buttons, one per slot")],
    anatomy=[("Label", "__label", "Required", "Names the field; the list is labelled by it too."),
             ("Clock icon", "__icon", "Optional", "Says this is a time at a glance; hidden from screen readers."),
             ("Field", "__field", "Required", "A combobox that takes typing; the list is a shortcut."),
             ("Time zone", "__zone", "Optional", "The zone the time is in; required when people work across zones."),
             ("Message", "__msg", "Optional", "How to type a time, replaced by the error when it can't be read."),
             ("List", "__list", "Required", "A listbox under the field, every 15 or 30 minutes."),
             ("Option", "__option", "Required", "One time; the chosen one is ticked and tinted, the highlighted one ringed."),
             ("Duration", "__dur", "Optional", "In a range's end list, the length up to that time."),
             ("Note", "__meta", "Optional", "Busy, skipped or next day, in words.")],
    keys=[("Tab", "Moves to the field (to each field of a range). The list never takes a tab stop."),
          ("↓ or Alt+↓", "Opens the list with the chosen time, or the nearest one, highlighted."),
          ("↑ ↓", "Move the highlight. Focus stays in the field; the highlighted time is its aria-activedescendant."),
          ("Page Up / Page Down", "Move the highlight an hour back or forward."),
          ("Typing", "Edits the time; the list highlights the nearest suggestion. Leaving the field writes it back in the locale's format."),
          ("Enter", "Picks the highlighted time and closes the list."),
          ("Esc", "Closes the list and keeps what was typed."),
          ("Home / End", "Move the caret in the field, as in any text field.")],
    sr=[("Field", "“Meeting start, combo box, 9:30 AM, collapsed. UTC+5:30. Type a time like 9:30 or 2pm.”"),
        ("Opening", "“Expanded. 9:30 AM, selected.” Most screen readers add the position, such as “20 of 48”."),
        ("End of a range", "“End time, combo box … 10:30 AM 1 h, selected.”"),
        ("Unavailable time", "“8:30 AM, dimmed.” The strike-through is visual; aria-disabled is what's read."),
        ("Busy time", "“11:00 AM Priya busy.” The note is text in the option, so it's read, not only shown."),
        ("Error", "“Meeting start, combo box, invalid entry, 9:75. There's no 9:75. Enter a time like 9:30 AM or 14:30.”")],
    responsive=[("Placement", "Under the field, aligned to its start; in a range, the end list sits under the end field. Above the field when there's no room below."),
                ("Under 480px", "The list spans the screen and rows grow to 44px (size L)."),
                ("Touch", "Use the native time input on phones when you need neither suggestions, durations nor busy times; keep typing available either way."),
                ("Zoom 200%", "The list scrolls inside itself and the field stays typeable."),
                ("Reduced motion", "The list appears without the fade and slide."),
                ("High contrast", "Highlight marks the chosen time, the highlighted one keeps an outline, unavailable times keep the strike-through.")],
    dos=[(dict(open=False, zone=""), "Don't leave out the zone when people work across zones.",
          dict(open=False), "Do show it beside the time."),
         (dict(range=True, durations=False), "Don't make people work out how long it is.",
          dict(range=True), "Do show each end time's duration."),
         (dict(min=540, max=1080, at=540, hint=""), "Don't grey out times without saying why.",
          dict(min=540, max=1080, at=540, hint="9:00 AM to 6:00 PM, our support hours."), "Do say the hours in the hint."),
         (dict(range=True, rs=1320, re=360, range_label="Night shift", next_day="", hint=""), "Don't leave people guessing which day the end is on.",
          dict(range=True, rs=1320, re=360, range_label="Night shift", hint="Ends 6:00 AM the next day, after 8 h."), "Do say “Next day” in the list and the hint."),
    ],
)
