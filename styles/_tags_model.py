"""Tag inputs, covered end to end: free entry of several values into one field (email recipients, labels,
keywords). One anatomy, seven looks, three sizes, every state and the edge cases real recipient fields hit:
pasted lists, duplicates, bad addresses, a limit, overflow, locked values and text left in the field.
Rendered by render() here and, in the browser, by src/assets/js/render-tags.js (a line-for-line port;
tools/check.py compares the two).

Anatomy:  <div class="tags-{look}[ --s|--l]" [dir] data-ug="tags" data-max data-kind data-remove …>
            <label __label id="{uid}-label" for="{uid}">Recipients[ <span __opt>(optional)</span>]</label>
            <div __control>
              <ul __list role="list" aria-labelledby="{uid}-label"[ hidden]>
                <li __tag[ --invalid| --locked][ --dup][ hidden]>[<svg __icon>]<span __text dir="auto">…</span>[<span __sr> (not a valid email address)</span>]
                  [<button __x aria-label="Remove marcus.lee@acmelogistics.com">]</li>
                [<li __fold><button __more>+3 more</button></li>]
              </ul>
              <input __field type="text" id="{uid}" aria-describedby="{uid}-msg {uid}-count"[ aria-invalid][ aria-required]>
            </div>
            [<div __foot>[<p __msg[ --notice] id="{uid}-msg">hint, notice or error</p>][<span __count[ --full] id="{uid}-count">3 of 10</span>]</div>]
            <p __live role="status">Added marcus.lee@acmelogistics.com.</p>   (visually hidden, always in the page)
          </div>
The input is a native text field named by the label; the tags are a list named by the same label, and each tag's
remove button says which value it removes. tags.js adds tags on Enter, comma, semicolon and paste, refuses
duplicates and values past the limit, marks bad addresses, removes with Backspace and announces every change in
the status region. It listens on the document, so markup added later works without setup.
"""
import html as _h
import re as _re

SVG = '<svg class="{cls}" aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {"x": '<path d="M18 6 6 18M6 6l12 12"/>',
         "alert": '<circle cx="12" cy="12" r="9"/><path d="M12 8v4M12 16h.01"/>',
         "lock": '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>'}


def icon(cls, size, name):
    return SVG.format(cls=cls, s=size, p=ICONS[name])


# ------------------------------------------------------------------ looks (the skin over the anatomy)
# Every look sets the private properties the shared rules read (--_field, --_edge, --_tag …) and adds a few rules
# of its own. "{c}" is the look's root class.
MONO = "ui-monospace, SFMono-Regular, Menlo, monospace"
LOOKS = [
    dict(id="outline", name="Outline", family="Outline", rules=[],
         note="The default, next to Outline text inputs: grey tags in a bordered box. The --muted edge passes 3:1 on light and dark."),
    dict(id="soft", name="Soft fill", family="Filled", rules=[
        ".{c} { --_field: var(--bg-2, #f4f5f7); --_tag: var(--bg, #ffffff); }",
        ".{c}__control { border-color: transparent; border-bottom-color: var(--_edge); }",
        ".{c}__control:hover { border-color: transparent; border-bottom-color: var(--_ink); }"],
     note="A filled well with white tags, for settings panels and cards. The fill alone is under 3:1, so a --muted baseline marks the field."),
    dict(id="inline", name="Compose line", family="Inline", rules=[
        ".{c} { grid-template-columns: fit-content(40%) minmax(0, 1fr); align-items: start; column-gap: 10px; --_r: 0px; --_tr: 4px; --_tag: transparent; }",
        ".{c}__label { padding-top: calc(11px * var(--_k)); color: var(--muted, #666e7b); }",
        ".{c}__control { padding-inline: 0; border-width: 0 0 1px; }",
        ".{c}:has(.{c}__field:focus-visible) .{c}__control { outline: 0; box-shadow: inset 0 -2px 0 var(--_ring); }",
        ".{c}:has(.{c}__field[aria-invalid=\"true\"]) .{c}__control { box-shadow: inset 0 -2px 0 var(--_danger); }",
        ".{c}:has(.{c}__field[aria-invalid=\"true\"]:focus-visible) .{c}__control { outline: 2px solid var(--_danger); outline-offset: 2px; }",  # the red line is already there: focus adds a ring
        ".{c}:has(.{c}__field[readonly]) .{c}__control { border-width: 0 0 1px; }",
        ".{c}__foot { grid-column: 2; }"],
     note="The label sits beside the field on one ruled line, like To and Cc in a message. For compose and share forms, not for long settings forms."),
    dict(id="pill", name="Solid pills", family="Rounded", rules=[
        ".{c} { --_r: 20px; --_tr: 999px; --_tag: var(--accent, #2f62e8); --_tagline: var(--accent, #2f62e8); --_tagfg: var(--on-accent, #ffffff); }",
        ".{c}__control { padding-inline: calc(8px * var(--_k)); }",
        ".{c}__x:focus-visible { outline-color: var(--on-accent, #ffffff); outline-offset: -3px; }",
        ".{c}__tag--invalid .{c}__x:focus-visible { outline-color: var(--_ring); }"],
     note="Round, solid accent tags that read as chosen values at a glance: for labels and keywords on a record. Too loud for long recipient lists."),
    dict(id="stacked", name="Stacked list", family="List", rules=[
        ".{c}__control { flex-direction: column; flex-wrap: nowrap; align-items: stretch; gap: 0; padding: calc(4px * var(--_k)); }",
        ".{c}__list { flex-direction: column; gap: 2px; }",
        ".{c}__tag { --_tag: transparent; --_tagline: transparent; width: 100%; min-height: calc(32px * var(--_k)); padding-inline: calc(8px * var(--_k)) 2px; }",
        ".{c}__text { flex: 1; }",
        ".{c}__fold { align-self: flex-start; }",
        ".{c}__list:not([hidden]) + .{c}__field { margin-top: 4px; border-top: 1px solid var(--line, #e5e7eb); }",
        ".{c}__field { flex: none; width: 100%; height: calc(34px * var(--_k)); padding-inline: calc(8px * var(--_k)); }",
        ".{c}__field[readonly] { height: 0; margin: 0; border: 0; }"],
     note="One value per row with the field underneath, for long values people check line by line: IP allowlists, domains, audited recipient lists. Costs height."),
    dict(id="mono", name="Mono", family="Developer", rules=[
        f".{{c}} {{ --_h: 36px; --_r: 4px; --_tr: 2px; --_field: var(--bg-2, #f4f5f7); --_tag: var(--bg, #ffffff); font-family: {MONO}; font-size: 13px; }}",
        ".{c}__tag { font-size: 12px; }",
        ".{c}:has(.{c}__field:focus-visible) .{c}__control { background: var(--bg, #ffffff); }"],
     note="Monospace, square and a little denser (36px), for values that are code: environment keys, IP ranges, webhook events."),
    dict(id="brutalist", name="Brutalist", family="Playful", rules=[
        ".{c} { --_field: var(--bg, #ffffff); --_edge: var(--fg, #111318); --_ink: var(--fg, #111318); --_muted: color-mix(in srgb, var(--fg, #111318) 60%, #84818b); --_tag: #fde68a; --_tagline: var(--fg, #111318); --_tagfg: #111111; --_danger: var(--danger, #b42318); --_off: color-mix(in srgb, var(--bg-2, #f4f5f7) 92%, #512d09); --_offfg: color-mix(in srgb, var(--fg, #111318) 52%, #a39888); --_ro: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); --_r: 0px; --_tr: 0px; }",
        ".{c}__control { border-width: 2px; box-shadow: 3px 3px 0 var(--fg, #111318); }",
        ".{c}__control:hover { border-color: var(--fg, #111318); box-shadow: 5px 5px 0 var(--fg, #111318); }",
        ".{c}__tag { border-width: 2px; font-weight: 600; }",
        ".{c}__x:hover { background: #111111; color: #fde68a; }",
        ".{c}__more { border-width: 2px; background: var(--bg, #ffffff); }"],
     note="A white box with a 2px frame, a hard shadow and yellow tags. Its own colours in light mode and the page's in dark mode; for internal tools with a loud brand."),
]
FAMILIES = ["Outline", "Filled", "Inline", "Rounded", "List", "Developer", "Playful"]


def look_css(L):
    c = f"tags-{L['id']}"
    ring = "outline: 2px solid var(--_ring); outline-offset: 2px;"
    lines = [
        f".{c} {{ --_k: var(--density, 1); --_h: 40px; --_r: 10px; --_tr: 8px; --_field: var(--bg, #ffffff); --_edge: var(--muted, #666e7b); --_ink: var(--fg, #111318); --_muted: var(--muted, #666e7b); --_tag: var(--bg-2, #f4f5f7); --_tagline: var(--line, #e5e7eb); --_tagfg: var(--fg, #111318); --_danger: var(--danger, #b42318); --_ring: var(--accent, #2f62e8); --_off: var(--bg-2, #f4f5f7); --_offfg: var(--muted, #666e7b); --_ro: transparent; position: relative; display: grid; gap: 8px; box-sizing: border-box; width: 100%; max-width: 360px; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}",
        f".{c}--s {{ --_k: calc(.85 * var(--density, 1)); }}",
        f".{c}--l {{ --_k: calc(1.2 * var(--density, 1)); }}",
        f".{c}__label {{ font-size: 13px; font-weight: 500; line-height: 18px; overflow-wrap: anywhere; }}",
        f".{c}__opt {{ font-weight: 400; color: var(--muted, #666e7b); }}",
        f".{c}__control {{ box-sizing: border-box; display: flex; flex-wrap: wrap; align-items: center; gap: calc(4px * var(--_k)) calc(6px * var(--_k)); min-width: 0; min-height: calc(var(--_h) * var(--_k)); padding: calc(5px * var(--_k)) calc(6px * var(--_k)); border: 1px solid var(--_edge); border-radius: var(--_r); background: var(--_field); color: var(--_ink); cursor: text; transition: border-color .15s, background-color .15s, box-shadow .15s; }}",
        f".{c}__control:hover {{ border-color: var(--_ink); }}",
        f".{c}:has(.{c}__field:focus-visible) .{c}__control {{ border-color: var(--_ring); {ring} }}",
        f".{c}__list {{ display: flex; flex-wrap: wrap; gap: calc(4px * var(--_k)); min-width: 0; max-width: 100%; margin: 0; padding: 0; list-style: none; }}",
        f".{c}__list[hidden], .{c}__tag[hidden], .{c}__msg[hidden] {{ display: none; }}",
        f".{c}__tag {{ display: inline-flex; align-items: center; gap: 4px; box-sizing: border-box; max-width: 100%; min-width: 0; min-height: calc(28px * var(--_k)); padding-block: 1px; padding-inline: calc(10px * var(--_k)) 2px; border: 1px solid var(--_tagline); border-radius: var(--_tr); background: var(--_tag); color: var(--_tagfg); font-size: 13px; font-weight: 500; line-height: 18px; }}",
        f".{c}__tag:not(:has(.{c}__x)) {{ padding-inline-end: calc(10px * var(--_k)); }}",
        f".{c}__text {{ min-width: 0; overflow-wrap: anywhere; }}",
        f".{c}__icon {{ flex: none; }}",
        f".{c}__x {{ flex: none; display: grid; place-items: center; width: 24px; height: 24px; padding: 0; border: 0; border-radius: max(2px, calc(var(--_tr) - 2px)); background: transparent; color: inherit; cursor: pointer; transition: background-color .15s; }}",
        f".{c}__x:hover {{ background: color-mix(in srgb, currentColor 14%, transparent); }}",
        f".{c}__x:active {{ background: color-mix(in srgb, currentColor 26%, transparent); }}",
        f".{c}__x:focus-visible {{ outline: 2px solid var(--_ring); outline-offset: 1px; }}",
        # a value that is kept but wrong: dashed edge, an icon, a wavy underline and hidden text, never colour alone
        f".{c}__tag--invalid {{ --_tag: color-mix(in srgb, var(--_danger) 8%, var(--_field)); --_tagline: var(--_danger); --_tagfg: var(--_ink); border-style: dashed; }}",
        f".{c}__tag--invalid .{c}__icon {{ color: var(--_danger); }}",
        f".{c}__tag--invalid .{c}__text {{ text-decoration: underline wavy var(--_danger) 1px; text-underline-offset: 3px; }}",
        f".{c}__tag--locked .{c}__icon {{ opacity: .8; }}",
        f".{c}__tag--dup {{ outline: 2px solid var(--warning, #b54708); outline-offset: 1px; }}",
        f".{c}__fold {{ display: flex; }}",
        f".{c}__more {{ box-sizing: border-box; min-height: calc(28px * var(--_k)); padding: 0 calc(10px * var(--_k)); border: 1px dashed var(--_edge); border-radius: var(--_tr); background: transparent; color: var(--_ink); font: inherit; font-size: 13px; font-weight: 500; white-space: nowrap; cursor: pointer; transition: background-color .15s; }}",
        f".{c}__more:hover {{ background: color-mix(in srgb, var(--_ink) 8%, transparent); }}",
        f".{c}__more:active {{ background: color-mix(in srgb, var(--_ink) 16%, transparent); }}",
        f".{c}__more:focus-visible {{ {ring} }}",
        f".{c}__field {{ flex: 1 1 8ch; box-sizing: border-box; min-width: 8ch; height: calc(28px * var(--_k)); margin: 0; padding: 0 calc(4px * var(--_k)); border: 0; background: transparent; color: inherit; font: inherit; }}",
        f".{c}__field:focus-visible {{ outline: none; }}",
        f".{c}__field::placeholder {{ color: color-mix(in srgb, var(--_muted) 82%, var(--_ink)); opacity: 1; }}",
        f".{c}__foot {{ display: flex; flex-wrap: wrap; align-items: flex-start; gap: 2px 12px; }}",
        f".{c}__msg {{ display: flex; flex: 1 1 180px; gap: 6px; margin: 0; color: var(--muted, #666e7b); font-size: 12px; line-height: 16px; overflow-wrap: anywhere; }}",
        f".{c}__msg svg {{ flex: none; width: 14px; height: 14px; margin-top: 1px; }}",
        f".{c}__msg--notice {{ color: var(--fg, #111318); }}",
        f".{c}__msg--notice svg {{ color: var(--warning, #b54708); }}",
        f".{c}__count {{ margin-inline-start: auto; color: var(--muted, #666e7b); font-size: 12px; line-height: 16px; font-variant-numeric: tabular-nums; white-space: nowrap; }}",
        f".{c}__count--full {{ color: var(--fg, #111318); font-weight: 600; }}",
        f".{c}__spin {{ flex: none; box-sizing: border-box; width: 12px; height: 12px; margin-top: 2px; border: 2px solid var(--line, #e5e7eb); border-top-color: var(--accent, #2f62e8); border-radius: 50%; animation: {c}-spin .8s linear infinite; }}",
        f"@keyframes {c}-spin {{ to {{ transform: rotate(360deg); }} }}",
        f".{c}__sr, .{c}__live {{ position: absolute; width: 1px; height: 1px; margin: 0; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }}",
        f".{c}--l .{c}__x {{ width: 32px; height: 32px; }}",
        f"@media (pointer: coarse) {{ .{c}__x {{ width: 32px; height: 32px; }} }}",
    ]
    lines += [
        # error: the field holds a bad value or nothing where something is needed; the message says what to do
        f".{c}:has(.{c}__field[aria-invalid=\"true\"]) .{c}__control {{ border-color: var(--_danger); box-shadow: inset 0 0 0 1px var(--_danger); }}",
        f".{c}:has(.{c}__field[aria-invalid=\"true\"]:focus-visible) .{c}__control {{ outline-color: var(--_danger); }}",
        f".{c}:has(.{c}__field[aria-invalid=\"true\"]) .{c}__msg {{ color: var(--danger, #b42318); font-weight: 500; }}",
        # read-only: the values can be read and copied, not changed; no remove buttons
        f".{c}:has(.{c}__field[readonly]) .{c}__control {{ border-style: dashed; border-color: var(--_edge); background: var(--_ro); box-shadow: none; cursor: default; }}",
        f".{c}__field[readonly] {{ flex: 0 1 0; min-width: 0; }}",
        # disabled: unavailable for now; the message says why
        f".{c}:has(.{c}__field:disabled) {{ color: var(--muted, #666e7b); }}",
        f".{c}:has(.{c}__field:disabled) .{c}__control {{ border-color: transparent; background: var(--_off); color: var(--_offfg); box-shadow: none; cursor: not-allowed; }}",
        f".{c}:has(.{c}__field:disabled) .{c}__tag {{ border-color: color-mix(in srgb, var(--_offfg) 45%, transparent); background: transparent; color: var(--_offfg); }}",
        f".{c}__field:disabled {{ cursor: not-allowed; -webkit-text-fill-color: currentColor; }}",
    ]
    lines += [x.replace("{c}", c) for x in L["rules"]]  # after the shared states, so a look can restyle them
    lines += [
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__spin {{ animation: none; border-top-color: var(--muted, #666e7b); }} .{c}__control, .{c}__x, .{c}__more {{ transition: none; }} }}",
        f"@media (forced-colors: active) {{ .{c}__control, .{c}__tag, .{c}__more {{ border: 1px solid CanvasText; }} .{c}__tag--invalid {{ border-style: dashed; }} .{c}:has(.{c}__field:focus-visible) .{c}__control, .{c}__x:focus-visible, .{c}__more:focus-visible {{ outline: 2px solid Highlight; }} .{c}__tag--dup {{ outline: 2px solid Highlight; }} .{c}__spin {{ border-color: CanvasText; border-top-color: Highlight; }} }}",
    ]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
TAGS = [dict(text="priya.nair@northwindtraders.com"), dict(text="marcus.lee@acmelogistics.com"),
        dict(text="dispatch@fieldoperations.io"), dict(text="aiko.tanaka@northwindtraders.com"),
        dict(text="daniel.okafor@acmelogistics.com"), dict(text="marcus@acme", invalid=True),
        dict(text="audit@fieldoperations.io", locked=True), dict(text="sofia.reyes@northwindtraders.com")]
BASE = dict(label="Recipients", placeholder="Add an email address", hint="Press Enter or a comma after each address, or paste a list.",
            tags=TAGS, value=[], max=10, chips=3, kind="email",
            remove="Remove {name}", more="+{n} more", count_text="{n} of {max}",
            invalid_sr=" (not a valid email address)", locked_sr=" (always included)",
            bad="“{name}” isn’t a complete email address. Fix it or remove it.",
            added="Added {name}.", added_n="Added {n} recipients.", removed="Removed {name}.",
            dup="{name} is already in the list.", full="You can add up to {max}. Remove one to add another.",
            loading_text="Checking addresses against the directory…", optional_text="(optional)")


def _fill(t, **kw):
    for k, v in kw.items():
        t = t.replace("{" + k + "}", str(v))
    return t


def _tag(c, m, t, hide, dup, off):
    cls = f"{c}__tag" + (f" {c}__tag--invalid" if t.get("invalid") else "") + (f" {c}__tag--locked" if t.get("locked") else "") + (f" {c}__tag--dup" if dup else "")
    s = f'      <li class="{cls}"' + (" hidden" if hide else "") + ">"
    if t.get("invalid"):
        s += icon(f"{c}__icon", 14, "alert")
    elif t.get("locked"):
        s += icon(f"{c}__icon", 14, "lock")
    s += f'<span class="{c}__text" dir="auto">{_h.escape(t["text"])}</span>'
    if t.get("invalid"):
        s += f'<span class="{c}__sr">{_h.escape(m["invalid_sr"])}</span>'
    elif t.get("locked"):
        s += f'<span class="{c}__sr">{_h.escape(m["locked_sr"])}</span>'
    if not t.get("locked") and not off:
        s += f'<button class="{c}__x" type="button" aria-label="{_h.escape(_fill(m["remove"], name=t["text"]))}">' + icon(f"{c}__xi", 12, "x") + "</button>"
    return s + "</li>"


def render(look, m, uid="recipients"):
    """HTML for one look in one state. m is BASE updated with the size, state, content and parts."""
    m = {**BASE, **m}
    c = f"tags-{look['id']}"
    tags = m["tags"]
    sel = list(m.get("value") or [])
    off = bool(m.get("disabled"))
    ro = bool(m.get("readonly")) and not off
    busy = bool(m.get("loading"))
    dup = m.get("dup_at")
    if dup is None:
        dup = -1
    fold = bool(m.get("collapse")) and len(sel) > m["chips"]
    count = bool(m.get("count"))
    notice = m.get("notice") or ""
    msg = m.get("error") or notice or (m["loading_text"] if busy else "") or m.get("hint") or ""
    mods = ""
    if m.get("size") and m["size"] != "m":
        mods += f" {c}--{m['size']}"
    attrs = [f'class="{c}{mods}"']
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    attrs += ['data-ug="tags"', f'data-max="{m["max"]}"', f'data-kind="{m["kind"]}"',
              f'data-remove="{_h.escape(m["remove"])}"', f'data-more="{_h.escape(m["more"])}"']
    if count:
        attrs.append(f'data-count="{_h.escape(m["count_text"])}"')
    attrs += [f'data-invalid="{_h.escape(m["invalid_sr"])}"', f'data-bad="{_h.escape(m["bad"])}"',
              f'data-added="{_h.escape(m["added"])}"', f'data-added-n="{_h.escape(m["added_n"])}"',
              f'data-removed="{_h.escape(m["removed"])}"', f'data-dup="{_h.escape(m["dup"])}"', f'data-full="{_h.escape(m["full"])}"']
    opt_html = f' <span class="{c}__opt">{_h.escape(m["optional_text"])}</span>' if m.get("optional") else ""
    out = [f'<div {" ".join(attrs)}>',
           f'  <label class="{c}__label" id="{uid}-label" for="{uid}">{_h.escape(m["label"])}{opt_html}</label>',
           f'  <div class="{c}__control">']
    la = [f'class="{c}__list"', 'role="list"', f'aria-labelledby="{uid}-label"']
    if busy:
        la.append('aria-busy="true"')
    out.append(f'    <ul {" ".join(la)}' + ("" if sel else " hidden") + ">")
    for n, i in enumerate(sel):
        out.append(_tag(c, m, tags[i], fold and n >= m["chips"], i == dup, off or ro))
    if fold:
        out.append(f'      <li class="{c}__fold"><button class="{c}__more" type="button">{_h.escape(_fill(m["more"], n=len(sel) - m["chips"]))}</button></li>')
    out.append("    </ul>")
    fa = [f'class="{c}__field"', 'type="text"', f'id="{uid}"']
    desc = []
    if msg:
        desc.append(f"{uid}-msg")
    if count:
        desc.append(f"{uid}-count")
    if desc:
        fa.append(f'aria-describedby="{" ".join(desc)}"')
    if m.get("error") or m.get("invalid"):
        fa.append('aria-invalid="true"')
    if m.get("required"):
        fa.append('aria-required="true"')
    if off:
        fa.append("disabled")
    if ro:
        fa.append("readonly")
    if m.get("query"):
        fa.append(f'value="{_h.escape(m["query"])}"')
    if not sel and not ro:
        fa.append(f'placeholder="{_h.escape(m["placeholder"])}"')
    fa += ['autocomplete="off"', 'spellcheck="false"']
    out.append(f'    <input {" ".join(fa)}>')
    out.append("  </div>")
    if msg or count:
        out.append(f'  <div class="{c}__foot">')
        if msg:
            lead = ""
            if m.get("error") or notice:
                lead = icon(f"{c}__alert", 14, "alert")
            elif busy:
                lead = f'<span class="{c}__spin" aria-hidden="true"></span>'
            kind = f" {c}__msg--notice" if notice and not m.get("error") else ""
            out.append(f'    <p class="{c}__msg{kind}" id="{uid}-msg">{lead}{_h.escape(msg)}</p>')
        if count:
            full = f" {c}__count--full" if len(sel) >= m["max"] else ""
            out.append(f'    <span class="{c}__count{full}" id="{uid}-count">{_h.escape(_fill(m["count_text"], n=len(sel), max=m["max"]))}</span>')
        out.append("  </div>")
    out.append(f'  <p class="{c}__live" role="status">{_h.escape(m.get("announce") or "")}</p>')
    out.append("</div>")
    return "\n".join(out)


def named(html):
    """A visible label names the field and the list, and every remove button says which value it removes."""
    xs = _re.findall(r'<button class="[^"]*__x"[^>]*>', html)
    return ("<label" in html and 'for="' in html and 'role="list"' in html and 'aria-labelledby="' in html
            and all('aria-label="' in b for b in xs))


REQUIRED_CSS = ("focus-visible", ":hover", ":active", ":disabled", "[readonly]", 'aria-invalid="true"', "__tag--invalid", "__tag--locked",
                "__tag--dup", "__more", "__count--full", "__msg--notice", "__spin", "__live", "--s ", "--l ",
                "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="filled", name="Filled", m=dict(value=[0, 1, 2])),
    dict(id="disabled", name="Disabled", m=dict(value=[0, 1], disabled=True, hint="Recipients are fixed while the report is scheduled. Pause it to change them.")),
    dict(id="readonly", name="Read-only", m=dict(value=[0, 1], readonly=True, hint="Only workspace admins can change who gets this report.")),
    dict(id="error", name="Error", m=dict(value=[0, 5], error="“marcus@acme” isn’t a complete email address. Fix it or remove it.")),
    dict(id="loading", name="Loading", m=dict(value=[0, 1, 3], loading=True)),
    dict(id="full", name="Limit reached", m=dict(value=[0, 1, 2, 3], max=4, count=True, hint="That’s the limit of 4 recipients. Remove one to add another.")),
]
PARITY_STATES = ("default", "filled", "error", "full")

_DE = dict(label="Empfängerinnen und Empfänger", placeholder="E-Mail-Adresse hinzufügen",
           hint="Drücken Sie nach jeder Adresse die Eingabetaste oder ein Komma, oder fügen Sie eine Liste ein.",
           remove="{name} entfernen", more="+{n} weitere", count_text="{n} von {max}",
           invalid_sr=" (keine gültige E-Mail-Adresse)", locked_sr=" (immer enthalten)",
           bad="„{name}“ ist keine vollständige E-Mail-Adresse. Korrigieren oder entfernen Sie sie.",
           added="{name} hinzugefügt.", added_n="{n} Empfänger hinzugefügt.", removed="{name} entfernt.",
           dup="{name} ist bereits in der Liste.", full="Sie können bis zu {max} hinzufügen. Entfernen Sie eine Adresse, um eine weitere hinzuzufügen.",
           loading_text="Adressen werden im Verzeichnis geprüft…", optional_text="(optional)")
_AR = dict(dir="rtl", label="المستلمون", placeholder="أضف عنوان بريد إلكتروني",
           hint="اضغط Enter أو فاصلة بعد كل عنوان، أو الصق قائمة.",
           remove="إزالة {name}", more="+{n} آخرين", count_text="{n} من {max}",
           invalid_sr=" (عنوان بريد غير صالح)", locked_sr=" (مضمَّن دائمًا)",
           bad="«{name}» ليس عنوان بريد إلكتروني كاملًا. صحّحه أو أزله.",
           added="تمت إضافة {name}.", added_n="تمت إضافة {n} مستلمين.", removed="تمت إزالة {name}.",
           dup="{name} موجود في القائمة بالفعل.", full="يمكنك إضافة {max} كحد أقصى. أزل عنوانًا لإضافة آخر.",
           loading_text="جارٍ التحقق من العناوين في الدليل…", optional_text="(اختياري)")
CONTENT = [
    dict(id="long", name="Long text", m=dict(label="Recipients of the weekly Field Operations escalation and SLA breach report",
         tags=[dict(text="priya.nair-venkataraman.design-systems@northwindtraders-emea.com"), *TAGS[1:]],
         hint="Everyone here gets the report each Monday at 08:00 in their own time zone, plus an alert when an SLA is breached.")),
    dict(id="translated", name="Translated (+30%)", m=_DE),
    dict(id="rtl", name="Right to left", m=_AR),
]

CONTROLS = [
    dict(id="size", name="Size", default="m", options=[
        dict(id="s", name="S", m=dict(size="s")),
        dict(id="m", name="M", m={}),
        dict(id="l", name="L", m=dict(size="l"))]),
]

PARTS = [
    dict(id="hint", name="Helper text", on=True, off=dict(hint="")),
    dict(id="count", name="Counter", m=dict(count=True)),
    dict(id="collapse", name="Collapse to +n more", m=dict(collapse=True), js=True),
    dict(id="optional", name="Optional marker", m=dict(optional=True)),
    dict(id="required", name="Required", m=dict(required=True)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Label", "names the field and its list of tags")
WIDTH_LABEL = "Field width"
ANATOMY_DEMO = dict(value=[6, 0, 5, 1, 3], collapse=True, count=True, error="“marcus@acme” isn’t a complete email address. Fix it or remove it.")
ANATOMY_BOX = "__control"
ANATOMY_SIDES = {"__label": "left", "__icon": "left", "__tag": "left", "__x": "right", "__more": "right", "__field": "right",
                 "__msg": "left", "__count": "right"}
ANATOMY_PICK = {}
JS = dict(file="tags.js", parts=["*"], required=True, note="Adding, removing and the keyboard need",
          facts="adds tags on Enter, comma and paste, refuses duplicates, marks bad addresses, removes with Backspace and announces each change")


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-tags.js composes the same way; tools/check.py compares the two."""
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
    """What render-tags.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


def preview(L):
    """What a look's grid card shows: three recipients and the helper text."""
    return render(L, dict(value=[0, 1, 2]))


# ------------------------------------------------------------------ edge cases (shown once, in any look)
EDGES = [
    dict(id="long-value", title="Long values", why="Addresses like priya.nair-venkataraman@northwindtraders-emea.com outgrow a tag, and a tag that cuts them off makes two people on the same domain look the same.",
         rule="Tags never truncate: a long value wraps inside its tag, and the tag never grows wider than the field. The remove button keeps its full name.",
         ms=[dict(CONTENT[0]["m"], value=[0, 1, 2])]),
    dict(id="translation", title="30% longer when translated", why="German labels, hints and messages run 30–40% longer, and a field sized for “Recipients” clips them or pushes the counter off the line.",
         rule="Let the label and the message wrap; the counter drops under the message when they don't fit side by side. Translate the remove name, the counter and every announcement too.",
         ms=[dict(CONTENT[1]["m"], value=[0, 1, 3], count=True)]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the tags, their remove buttons and the counter move to the other side, but email addresses still read left to right.",
         rule="Build it with flex and logical properties so dir=\"rtl\" mirrors the layout, and give each tag's text dir=\"auto\" so an address keeps its own direction.",
         ms=[dict(CONTENT[2]["m"], value=[0, 1, 5], count=True)]),
    dict(id="paste", title="Pasting a list", why="People paste twenty addresses from a spreadsheet or an Outlook “To” line, separated by commas, semicolons or new lines. A field that takes them as one long tag makes them retype every one.",
         rule="Split pasted text on commas, semicolons, tabs and new lines, trim each value, add them all at once and announce one summary (“Added 3 recipients”), not one message per tag.",
         ms=[dict(value=[0, 1, 3, 4], notice="Added 3 recipients. priya.nair@northwindtraders.com was already in the list.", announce="Added 3 recipients.")]),
    dict(id="duplicate", title="Duplicates", why="Adding the same person twice sends them two emails, and in a long list nobody notices the second tag.",
         rule="Compare without case, refuse the copy, keep the typed text so they can see what happened, outline the tag that's already there and say so in words.",
         ms=[dict(value=[0, 1], query="Priya.Nair@northwindtraders.com", dup_at=0, notice="priya.nair@northwindtraders.com is already in the list.", announce="priya.nair@northwindtraders.com is already in the list.")]),
    dict(id="invalid", title="A value that isn't valid", why="Throwing away “marcus@acme” makes people retype it from memory; accepting it silently bounces the report a week later.",
         rule="Keep it as a tag, but mark it: a dashed edge, an icon, a wavy underline and hidden text “(not a valid email address)”. The field turns invalid and the message names the value. Block sending, not typing.",
         ms=[dict(value=[0, 5, 1], error="“marcus@acme” isn’t a complete email address. Fix it or remove it.")]),
    dict(id="max", title="A maximum", why="People find a limit by hitting it, after pasting a list of 30, and don't know which values were dropped.",
         rule="Show the count against the limit (“4 of 4”) before it's reached. At the limit, refuse more with a message that says how many fit, leave the refused values in the field, and keep it enabled so tags can still be removed.",
         ms=[dict(value=[0, 1, 2, 3], max=4, count=True, notice="You can add up to 4. Remove one to add another.")]),
    dict(id="overflow", title="Many tags", why="Thirty recipients wrap the field into eight rows and push the Send button off the screen.",
         rule="Past a few tags, show the first three and “+3 more”; the button shows them all and returns focus to the field. Never scroll inside the field, where tags hide without a trace.",
         ms=[dict(value=[0, 1, 2, 3, 4, 7], collapse=True, count=True)]),
    dict(id="keyboard", title="Keyboard", why="A tag field that only works with a mouse locks keyboard users out of every share, invite and filter form built on it.",
         rule="Enter, comma or semicolon adds the typed value. Backspace in the empty field moves to the last tag's Remove button; Backspace or Delete there removes it. ← → move between tags and back to the field, Esc returns to the field.",
         ms=[dict(value=[0, 1, 3], query="daniel.okafor@")]),
    dict(id="announce", title="Announcing changes", why="A tag appearing or vanishing is silent to a screen reader, so people don't know their Enter worked or what Backspace removed.",
         rule="Keep one role=\"status\" region in the page from the start and write “Added …” or “Removed …” into it. After a removal, move focus to the next tag's Remove button, or the field, never to the top of the page.",
         ms=[dict(value=[0, 3], announce="Removed marcus.lee@acmelogistics.com.")]),
    dict(id="pending", title="Text left in the field", why="People type the last address and press Send without Enter; the address is lost and the report goes to one person fewer.",
         rule="When focus leaves the field with text in it, turn the text into a tag (checked like any other). On submit, count pending text too, never drop it silently.",
         ms=[dict(value=[0], query="daniel.okafor@acmelogistics.com")]),
    dict(id="required", title="Required, and empty", why="An empty recipient field only fails when the report is scheduled, and the native required attribute on the input would fail whenever the text box is empty, even with tags in the list.",
         rule="Put aria-required on the input and check the number of tags, not the input's text. On error keep the label, add an icon and say what to add.",
         ms=[dict(required=True, error="Add at least one recipient before scheduling the report.")]),
    dict(id="locked", title="Values that can't be removed", why="Some values are set by policy: the audit inbox is always copied. A remove button that fails, or a value that silently comes back, looks like a bug.",
         rule="Locked tags have no remove button, a lock icon and hidden text “(always included)”; say why in the helper text. Backspace skips them.",
         ms=[dict(value=[6, 0, 1], hint="audit@fieldoperations.io is always copied: it keeps the record for compliance.")]),
    dict(id="readonly-disabled", title="Read-only or disabled", why="A viewer who can't edit still needs to read and copy who gets the report; a greyed-out field hides it from them.",
         rule="Read-only when people may see but not change the values: the tags stay readable, with no remove buttons. Disabled only while it's unavailable, and say why.",
         ms=[dict(value=[0, 1], readonly=True, hint="Only workspace admins can change who gets this report."),
             dict(value=[0, 1], disabled=True, hint="Recipients are fixed while the report is scheduled. Pause it to change them.")]),
    dict(id="narrow", title="Narrow widths", why="In a side panel or on a phone the field is 280px wide, and a fixed-width input or a long tag overflows the panel.",
         rule="Tags wrap their text, the input keeps at least 8 characters and drops to its own row, and the counter falls under the message.",
         ms=[dict(value=[0, 1, 3], count=True, width="narrow")]),
]

SPEC = dict(
    use=["Typing several free values into one field: email recipients, labels, keywords, allowed domains.",
         "Values people often paste as a list from somewhere else.",
         "When each value needs checking on its own (a bad address among good ones)."],
    avoid=[("Choosing from a fixed list people can't add to", "a multiple select with chips"),
           ("One value", "a text input"),
           ("Values with commas in them, such as addresses or company names", "a list of text inputs with Add another"),
           ("Filters on a table", "a filter bar")],
    anatomy=[("Label", "__label", "Required", "Names the field and the list of tags. Always visible."),
             ("Control", "__control", "Required", "The visible box around the tags and the input: border, fill, focus ring and every state."),
             ("Tag", "__tag", "Required", "One per value, in a list. Long values wrap; they never truncate."),
             ("Status icon", "__icon", "Optional", "A warning on an invalid value, a lock on one that can't be removed. Text says the same to screen readers."),
             ("Remove", "__x", "Required", "A real button named with its value: “Remove marcus.lee@acmelogistics.com”."),
             ("More", "__more", "Optional", "“+3 more” when tags are collapsed; shows them all."),
             ("Field", "__field", "Required", "A native text input. Enter, comma and paste add tags."),
             ("Message", "__msg", "Optional", "Helper text, replaced by a notice (duplicate, limit) or an error."),
             ("Counter", "__count", "Optional", "How many against the limit: “3 of 10”."),
             ("Status region", "__live", "Required", "Visually hidden role=\"status\": announces each tag added or removed.")],
    keys=[("Enter / , / ;", "Adds what's typed as a tag. Enter in an empty field isn't caught, so the form can still submit."),
          ("Paste", "Splits on commas, semicolons, tabs and new lines and adds every value."),
          ("Backspace", "In the empty field: moves focus to the last tag's Remove button. On that button: removes the tag."),
          ("Delete", "On a Remove button: removes that tag; focus moves to the next tag or the field."),
          ("← →", "From the start of an empty field, and between Remove buttons (mirrored in right-to-left)."),
          ("Esc", "From a Remove button: back to the field."),
          ("Tab", "Each Remove button and +n more is a stop; leaving the field adds the text that's left in it.")],
    sr=[("Field", "“Recipients, edit text. Press Enter or a comma after each address, or paste a list.”"),
        ("Tags", "“Recipients, list, 3 items”; then each value and its button: “Remove priya.nair@northwindtraders.com, button”."),
        ("Added", "The status region says “Added marcus.lee@acmelogistics.com.” (or “Added 3 recipients.” after a paste)."),
        ("Removed", "“Removed marcus.lee@acmelogistics.com.”, then the button or field that now has focus."),
        ("Invalid value", "“marcus@acme (not a valid email address)”; the field says “invalid entry” and reads the error."),
        ("Duplicate", "“priya.nair@northwindtraders.com is already in the list.” The typed text stays."),
        ("Locked value", "“audit@fieldoperations.io (always included)”, with no button after it.")],
    responsive=[("Width", "Full width of the form column under 480px; the input keeps 8 characters and wraps under the tags."),
                ("Many values", "Collapse to the first three and “+n more” instead of letting the field grow without end."),
                ("Touch", "Remove buttons grow to 32px on coarse pointers and at size L; the field is at least 44px tall at size L."),
                ("Zoom 200%", "Tags, label and message wrap; nothing is clipped at 320px wide."),
                ("High contrast", "The box, tags and More get a CanvasText border; focus and the duplicate outline use Highlight; invalid tags stay dashed.")],
    dos=[(dict(value=[0, 1, 2, 3, 4, 7]), "Don't let tags push the form down row after row.",
          dict(value=[0, 1, 2, 3, 4, 7], collapse=True), "Do show three and “+3 more”."),
         (dict(value=[0, 5], invalid=True, hint=""), "Don't flag a bad value with a red edge and nothing else.",
          dict(value=[0, 5], error="“marcus@acme” isn’t a complete email address. Fix it or remove it."), "Do name the value and say what to do."),
         (dict(hint="", placeholder="Type, then press Enter or comma"), "Don't hide how it works in the placeholder.",
          dict(), "Do say it in helper text that stays."),
         (dict(value=[0, 1, 2], max=4, hint=""), "Don't keep the limit secret until it's hit.",
          dict(value=[0, 1, 2], max=4, count=True), "Do show the count against it.")],
)
