"""Phone inputs, covered end to end: one anatomy for a country code picker (a select-only combobox with a searchable
listbox) and the national number, six looks that sit next to the text input and select looks, three sizes, every
state and the edge cases real forms hit. Rendered by render() here and, in the browser, by
src/assets/js/render-phone.js (a line-for-line port; tools/check.py compares the two).

Anatomy:  <div class="phone-{look}[ --s|--l]" [dir] data-ug="phone" data-hint data-saved data-short data-long data-empty data-switched>
            <div __row>
              <div __main>
                <label __label for="{uid}">Mobile number[ <span __opt>(optional)</span>]</label>
                <div __anchor>
                  <div __control dir="ltr">
                    <button __cc role="combobox" aria-label="Country code" aria-haspopup="listbox" aria-expanded aria-controls>
                      <span __flag aria-hidden>🇬🇧</span><span __sr>United Kingdom</span><span __dial>+44</span><svg __caret>
                    </button>
                    <input __field type="tel" autocomplete="tel">[<span __spin>]
                  </div>
                  <div __pop [hidden]>
                    <div __search><svg __glass><input __find aria-label="Search countries" aria-controls></div>
                    <div __list role="listbox" aria-label="Country code" data-none>
                      <div __option role="option" aria-selected data-iso data-dial data-min data-max data-fmt[ data-trunk][ data-main] data-ex>
                        <svg __check><span __flag aria-hidden>🇬🇧</span><span __text>United Kingdom</span><span __meta dir="ltr">+44</span></div>
                    </div>
                    [<p __note role="status">No countries match “…”.</p>]
                  </div>
                </div>
              </div>
              [<div __extbox><label __label for="{uid}-ext">Ext.</label><div __control><input __field __ext inputmode="numeric"></div></div>]
            </div>
            [<p __msg id="{uid}-msg">hint<span __e164>Saved as <bdi __num>+442079460958</bdi></span> | error</p>]
            <span __live role="status"></span>
          </div>
The country button keeps focus while the list is open (aria-activedescendant), exactly like the gallery's select;
typing on it filters the list and shows the text in the search field, which pointer and touch users can tap into.
The code and the number always run left to right (dir="ltr" on the control), because that is how the digits are
written; the label, the list and the message follow the page. phone.js does the behaviour; every country's rules
(dialling code, trunk prefix, lengths, grouping) sit on its option, so copied markup carries its own data.
The country rules here are a simplified sample, not a numbering plan: use libphonenumber (or your server) to validate.
"""
import html as _h
import re as _re

META = "color-mix(in srgb, var(--muted, #666e7b) 75%, var(--fg, #111318))"
DANGER = "var(--danger, #b42318)"
SVG = '<svg class="{cls}" aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {"caret": '<path d="m6 9 6 6 6-6"/>',
         "check": '<path d="m5 12 4.5 4.5L19 7"/>',
         "glass": '<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>',
         "alert": '<circle cx="12" cy="12" r="9"/><path d="M12 8v4M12 16h.01"/>'}
DIGITS = "0123456789"


def icon(cls, size, name):
    return SVG.format(cls=cls, s=size, p=ICONS[name])


# ------------------------------------------------------------------ looks (the skin over the anatomy)
# h: control height at size M. r / pr / opt: radius of the control, the popup and the options.
# box / hover / focus / open / error: the control in each case. rules: the look's own extra CSS, {c} is its class.
POP = "border: 1px solid var(--line, #e5e7eb); background: var(--bg, #ffffff); box-shadow: 0 10px 30px -12px rgba(0, 0, 0, .25), 0 2px 6px -2px rgba(0, 0, 0, .08);"
RING = "outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px;"
LOOKS = [
    dict(id="outline", name="Outline", family="Outline", h=40, r="10px", pr="14px", opt="8px",
         box="border: 1px solid var(--muted, #666e7b); background: var(--bg, #ffffff); box-shadow: 0 1px 2px rgba(16, 24, 40, .04);",
         hover="border-color: var(--fg, #111318);",
         focus="border-color: var(--accent, #2f62e8); " + RING,
         open="border-color: var(--accent, #2f62e8);",
         error=f"border-color: {DANGER}; box-shadow: inset 0 0 0 1px {DANGER};",
         rules=[],
         note="The default, matching the Outline text input and select. A hairline divides the code from the number, and the resting border passes 3:1 on light and dark."),
    dict(id="soft", name="Soft fill", family="Filled", h=40, r="10px", pr="14px", opt="8px",
         box="border: 1px solid transparent; border-bottom-color: var(--muted, #666e7b); background: var(--bg-2, #f4f5f7);",
         hover="border-bottom-color: var(--fg, #111318);",
         focus="border-color: var(--accent, #2f62e8); background: var(--bg, #ffffff); " + RING,
         open="border-color: var(--accent, #2f62e8); background: var(--bg, #ffffff);",
         error=f"border-color: {DANGER}; background: color-mix(in srgb, {DANGER} 6%, var(--bg, #ffffff));",
         rules=[],
         note="Quieter, for profile and settings panels full of fields. The fill alone is under 3:1, so a --muted baseline marks the field."),
    dict(id="underline", name="Underline", family="Underline", h=40, r="0", pr="6px", opt="4px",
         box="border: 0; border-bottom: 1px solid var(--muted, #666e7b); background: transparent;",
         hover="border-bottom-color: var(--fg, #111318);",
         focus="border-bottom-color: var(--accent, #2f62e8); box-shadow: inset 0 -2px 0 var(--accent, #2f62e8);",
         open="border-bottom-color: var(--accent, #2f62e8); box-shadow: inset 0 -2px 0 var(--accent, #2f62e8);",
         error=f"border-bottom-color: {DANGER}; box-shadow: inset 0 -2px 0 {DANGER};", err_focus=f"outline: 2px solid {DANGER}; outline-offset: 2px;",
         rules=[".{c}__cc { padding-inline-start: 0; border-inline-end: 0; }",
                ".{c}__field { padding-inline: calc(8px * var(--_k)) 0; }",
                ".{c}__ext { padding-inline: 0; }",
                ".{c}__control:has(.{c}__field:disabled), .{c}__control:has(.{c}__field[readonly]) { background: transparent; border-bottom: 1px dotted var(--muted, #666e7b); }"],
         note="Light and editorial, next to Underline inputs in sign-up and contact forms. Focus thickens the line to 2px; the code and number share one line."),
    dict(id="addon", name="Code add-on", family="Add-on", h=40, r="10px", pr="14px", opt="8px",
         box="border: 1px solid var(--muted, #666e7b); background: var(--bg, #ffffff);",
         hover="border-color: var(--fg, #111318);",
         focus="border-color: var(--accent, #2f62e8); " + RING,
         open="border-color: var(--accent, #2f62e8);",
         error=f"border-color: {DANGER}; box-shadow: inset 0 0 0 1px {DANGER};",
         rules=[".{c}__cc { background: var(--bg-2, #f4f5f7); border-inline-end-color: var(--muted, #666e7b); }",
                ".{c}__cc:hover { background: color-mix(in srgb, var(--fg, #111318) 8%, var(--bg-2, #f4f5f7)); }",
                ".{c}__control:has(.{c}__cc[aria-expanded=\"true\"]) .{c}__cc { background: color-mix(in srgb, var(--accent, #2f62e8) 12%, var(--bg, #ffffff)); }"],
         note="The country sits in its own tinted segment, like an input add-on, so people notice it and check it: billing contacts, emergency contacts, identity checks."),
    dict(id="mono", name="Mono", family="Developer", h=36, r="8px", pr="10px", opt="6px",
         box="border: 1px solid var(--muted, #666e7b); background: var(--bg-2, #f4f5f7);",
         hover="border-color: var(--fg, #111318);",
         focus="border-color: var(--accent, #2f62e8); background: var(--bg, #ffffff); " + RING,
         open="border-color: var(--accent, #2f62e8); background: var(--bg, #ffffff);",
         error=f"border-color: {DANGER};",
         rules=[".{c}__field, .{c}__dial, .{c}__meta, .{c}__num { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 13px; }"],
         note="Monospace digits that line up and a denser 36px box, for support consoles and admin tools where agents read numbers back to callers."),
    dict(id="brutalist", name="Brutalist", family="Playful", h=40, r="0", pr="0", opt="0",
         box="border: 2px solid var(--fg, #111318); background: var(--bg, #ffffff); color: var(--fg, #111318); box-shadow: 3px 3px 0 var(--fg, #111318);",
         hover="box-shadow: 4px 4px 0 var(--fg, #111318);",
         focus=RING,
         open="box-shadow: 4px 4px 0 var(--fg, #111318);",
         error="border-color: var(--danger, #b42318); box-shadow: 3px 3px 0 var(--danger, #b42318);",
         rules=[".{c}__control, .{c}__pop {  --muted: color-mix(in srgb, var(--fg, #111318) 50%, #8597ae); --line: var(--fg, #111318); --bg-2: color-mix(in srgb, var(--bg, #ffffff) 91%, #858590); color: var(--fg, #111318); }",
                ".{c}__cc { background: #fde047; border-inline-end: 2px solid var(--fg, #111318); color: #111111; }",
                ".{c}__cc:hover { background: #facc15; color: #111111; }",
                ".{c}__pop { border: 2px solid var(--fg, #111318); box-shadow: 5px 5px 0 var(--fg, #111318); }",
                ".{c}__control:has(.{c}__field:disabled) .{c}__cc { background: color-mix(in srgb, var(--bg-2, #f4f5f7) 99%, #f4912f); color: color-mix(in srgb, var(--fg, #111318) 70%, #110c01); }"],
         note="A white box with a hard shadow and a yellow code block, for playful sign-up and event pages. Its own colours in light mode and the page's in dark mode."),
]
FAMILIES = ["Outline", "Filled", "Underline", "Add-on", "Developer", "Playful"]


def look_css(L):
    c = f"phone-{L['id']}"
    h = L["h"]
    k = "var(--_k)"
    lines = [
        f".{c} {{ --_k: var(--density, 1); --_h: {h}px; --_r: {L['r']}; position: relative; display: grid; gap: calc(6px * {k}); width: 320px; max-width: 100%; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}",
        f".{c}--s {{ --_h: {h - 8}px; }}",
        f".{c}--l {{ --_h: {h + 8}px; }}",
        f".{c}__row {{ display: flex; flex-wrap: wrap; align-items: flex-end; gap: calc(6px * {k}) calc(8px * {k}); }}",
        f".{c}__main {{ flex: 1 1 200px; display: grid; gap: calc(6px * {k}); min-width: 0; }}",
        f".{c}__extbox {{ flex: 0 1 96px; display: grid; gap: calc(6px * {k}); min-width: 80px; }}",
        f".{c}__label {{ font-size: 13px; font-weight: 500; line-height: 18px; overflow-wrap: anywhere; }}",
        f".{c}__opt {{ font-weight: 400; color: var(--muted, #666e7b); }}",
        f".{c}__anchor {{ position: relative; }}",
        f".{c}__control {{ box-sizing: border-box; display: flex; align-items: stretch; min-height: calc(var(--_h) * {k}); border-radius: var(--_r); {L['box']} transition: border-color .15s, background-color .15s, box-shadow .15s; }}",
        f".{c}__control:hover {{ {L['hover']} }}",
        f".{c}__control:has(.{c}__cc[aria-expanded=\"true\"]) {{ {L['open']} }}",
        f".{c}__control:has(.{c}__field:focus-visible) {{ {L['focus']} }}",
        # the country button: a select-only combobox; it keeps its width because it shows codes, not names
        f".{c}__cc {{ flex: none; display: inline-flex; align-items: center; gap: calc(6px * {k}); box-sizing: border-box; margin: 0; padding: 0 calc(6px * {k}) 0 calc(12px * {k}); border: 0; border-inline-end: 1px solid var(--line, #e5e7eb); border-radius: var(--_r) 0 0 var(--_r); background: transparent; color: inherit; font: inherit; font-variant-numeric: tabular-nums; white-space: nowrap; cursor: pointer; transition: background-color .15s; }}",
        f".{c}__cc:hover {{ background: color-mix(in srgb, var(--fg, #111318) 6%, transparent); }}",
        f".{c}__cc:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }}",
        # the flag is an emoji made from the country's two letters; where a system has no flag glyphs (Windows) it shows those letters
        f".{c}__flag {{ flex: none; font-family: 'Apple Color Emoji', 'Segoe UI Emoji', 'Noto Color Emoji', sans-serif; font-size: 16px; font-weight: 400; line-height: 1; letter-spacing: 0; }}",
        f".{c}__dial {{ font-weight: 500; }}",
        f".{c}__caret {{ flex: none; color: var(--muted, #666e7b); transition: transform .15s; }}",
        f".{c}__cc[aria-expanded=\"true\"] .{c}__caret {{ transform: rotate(180deg); }}",
        f".{c}__sr, .{c}__live {{ position: absolute; width: 1px; height: 1px; margin: -1px; padding: 0; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; border: 0; }}",
        f".{c}__field {{ flex: 1; box-sizing: border-box; width: 100%; min-width: 0; margin: 0; padding: 0 calc(14px * {k}); border: 0; background: transparent; color: inherit; font: inherit; font-variant-numeric: tabular-nums; }}",
        f".{c}__field:focus-visible {{ outline: none; }}",
        f".{c}__field::placeholder {{ color: var(--muted, #666e7b); opacity: 1; }}",
        f".{c}__spin {{ flex: none; align-self: center; box-sizing: border-box; width: 14px; height: 14px; margin-inline: 4px calc(12px * {k}); border: 2px solid var(--line, #e5e7eb); border-top-color: var(--accent, #2f62e8); border-radius: 50%; animation: {c}-spin .8s linear infinite; }}",
        f"@keyframes {c}-spin {{ to {{ transform: rotate(360deg); }} }}",
        # the list: under the field, at least 280px wide so names and codes fit
        f".{c}__pop {{ position: absolute; top: calc(100% + 4px); inset-inline-start: 0; z-index: 20; box-sizing: border-box; display: grid; gap: 4px; width: max(100%, 280px); max-width: calc(100vw - 16px); padding: 6px; border-radius: {L['pr']}; {POP} }}",
        f".{c}__pop[hidden] {{ display: none; }}",
        f".{c}__search {{ display: flex; align-items: center; gap: 8px; padding-inline: 10px; border-bottom: 1px solid var(--line, #e5e7eb); color: var(--muted, #666e7b); }}",
        f".{c}__search:has(.{c}__find:focus-visible) {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; border-radius: {L['opt']}; }}",
        f".{c}__glass {{ flex: none; }}",
        f".{c}__find {{ flex: 1; box-sizing: border-box; min-width: 0; height: 36px; margin: 0; padding: 0; border: 0; background: transparent; color: var(--fg, #111318); font: inherit; }}",
        f".{c}__find:focus-visible {{ outline: none; }}",
        f".{c}__find::placeholder {{ color: var(--muted, #666e7b); opacity: 1; }}",
        f".{c}__list {{ max-height: 252px; overflow-y: auto; overscroll-behavior: contain; }}",
        f".{c}__option {{ display: flex; align-items: center; gap: 8px; box-sizing: border-box; min-height: 36px; padding: 8px 10px; border-radius: {L['opt']}; cursor: pointer; }}",
        f".{c}__option[hidden] {{ display: none; }}",
        f".{c}__option:hover, .{c}__option--active {{ background: color-mix(in srgb, var(--accent, #2f62e8) 10%, var(--bg, #ffffff)); }}",
        f".{c}__option[aria-selected=\"true\"] {{ font-weight: 600; }}",
        f".{c}__check {{ flex: none; color: var(--accent, #2f62e8); visibility: hidden; }}",
        f".{c}__option[aria-selected=\"true\"] .{c}__check {{ visibility: visible; }}",
        f".{c}__text {{ flex: 1; min-width: 0; overflow-wrap: anywhere; }}",
        f".{c}__meta {{ flex: none; color: {META}; font-size: 12px; font-weight: 400; font-variant-numeric: tabular-nums; }}",
        f".{c}__note {{ margin: 0; padding: 10px 8px; color: {META}; font-size: 13px; }}",
        # the message: helper text, the saved E.164 number on its own line, or the error
        f".{c}__msg {{ margin: 0; color: var(--muted, #666e7b); font-size: 12px; line-height: 16px; overflow-wrap: anywhere; }}",
        f".{c}__msg svg {{ width: 14px; height: 14px; margin-inline-end: 6px; vertical-align: -3px; }}",
        f".{c}__e164 {{ display: block; }}",
        f".{c}__num {{ color: var(--fg, #111318); font-weight: 500; font-variant-numeric: tabular-nums; white-space: nowrap; }}",
        # the extension: a separate digits-only box in the same look
        f".{c}__ext {{ padding-inline: calc(10px * {k}); }}",
        # error: border, icon and a message that names the country and the length (never colour alone)
        f".{c}__control:has(.{c}__field[aria-invalid=\"true\"]) {{ {L['error']} }}",
        f".{c}__control:has(.{c}__field[aria-invalid=\"true\"]:focus-visible) {{ {L.get('err_focus', f'outline-color: {DANGER};')} }}",
        f".{c}:has(.{c}__field[aria-invalid=\"true\"]) .{c}__msg {{ color: {DANGER}; font-weight: 500; }}",
        # disabled: unavailable for now; read-only: readable and copyable, no list
        f".{c}:has(.{c}__field:disabled) .{c}__label {{ color: var(--muted, #666e7b); }}",
        f".{c}__control:has(.{c}__field:disabled) {{ border-color: transparent; background: var(--bg-2, #f4f5f7); box-shadow: none; opacity: .7; }}",
        f".{c}__field:disabled, .{c}__cc:disabled {{ cursor: not-allowed; -webkit-text-fill-color: currentColor; }}",
        f".{c}__control:has(.{c}__field[readonly]) {{ border-color: transparent; background: var(--bg-2, #f4f5f7); box-shadow: none; }}",
        f".{c}__control:has(.{c}__field[readonly]:focus-visible) {{ outline: 2px solid var(--muted, #666e7b); outline-offset: 2px; }}",
        f".{c}__cc[aria-readonly=\"true\"] {{ cursor: default; }}",
        f".{c}__cc[aria-readonly=\"true\"] .{c}__caret {{ display: none; }}",
        f".{c}__cc:disabled:hover, .{c}__cc[aria-readonly=\"true\"]:hover {{ background: transparent; }}",
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__spin {{ animation: none; border-top-color: var(--muted, #666e7b); }} .{c}__control, .{c}__cc, .{c}__caret {{ transition: none; }} }}",
        f"@media (forced-colors: active) {{ .{c}__control, .{c}__pop {{ border: 1px solid CanvasText; }} .{c}__control:has(.{c}__field:focus-visible), .{c}__cc:focus-visible, .{c}__search:has(.{c}__find:focus-visible) {{ outline: 2px solid Highlight; }} .{c}__option--active {{ outline: 2px solid Highlight; outline-offset: -2px; }} .{c}__option[aria-selected=\"true\"] .{c}__check {{ color: Highlight; }} }}",
    ]
    lines += [r.replace("{c}", c) for r in L["rules"]]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
# A simplified sample of numbering rules: the national number's length (min-max, without the trunk prefix),
# the trunk prefix people dial at home, a grouping pattern, an example and, for a code several countries share,
# which one a pasted number defaults to (main). Not a numbering plan.
def _cty(iso, name, dial, mn, mx, fmt, ex, trunk="", main=False):
    return dict(iso=iso, name=name, dial=dial, min=mn, max=mx, fmt=fmt, ex=ex, trunk=trunk, main=main)


RULES = dict(
    CA=("1", 10, 10, "(###) ###-####", "(416) 555-0199", ""),
    CD=("243", 9, 9, "### ### ###", "991 234 567", "0"),
    FR=("33", 9, 9, "# ## ## ## ##", "1 23 45 67 89", "0"),
    DE=("49", 7, 11, "## ########", "30 1234567", "0"),
    IN=("91", 10, 10, "##### #####", "98765 43210", "0"),
    SG=("65", 8, 8, "#### ####", "6123 4567", ""),
    AE=("971", 8, 9, "## ### ####", "50 123 4567", "0"),
    GB=("44", 9, 10, "## #### ####", "20 7946 0958", "0"),
    US=("1", 10, 10, "(###) ###-####", "(201) 555-0123", "", True),
)


def _list(names):
    """Countries in the order given (each locale sorts its own names)."""
    out = []
    for iso, name in names:
        out.append(_cty(iso, name, *RULES[iso]))
    return out


COUNTRIES = _list([("CA", "Canada"), ("FR", "France"), ("DE", "Germany"), ("IN", "India"), ("SG", "Singapore"),
                   ("AE", "United Arab Emirates"), ("GB", "United Kingdom"), ("US", "United States")])
BASE = dict(label="Mobile number", country_label="Country code", countries=COUNTRIES, country="GB", number="",
            hint="Field Operations texts sign-in codes to this number.", saved="Saved as {n}", show_e164=True,
            ext_label="Ext.", ext_value="", search_label="Search countries", search_placeholder="Name or code",
            none="No countries match", short="Too short for {country}. Numbers there have {len} digits after {code}.",
            long="Too long for {country}. Numbers there have {len} digits after {code}; check the country.",
            empty="Enter a mobile number so we can text sign-in codes.", switched="Country set to {country}.",
            loading_text="Checking this number can receive texts…", optional_text="(optional)")


def _digits(s):
    return "".join(ch for ch in s if ch in DIGITS)


def _cut(s, n):
    """The number with its last n digits removed (an example of a number that is too short)."""
    out = s
    while n > 0 and out:
        if out[-1] in DIGITS:
            n -= 1
        out = out[:-1]
    return out.rstrip(" -()")


def _match(x, q):
    """Search by name, ISO code or dialling code (with or without +)."""
    q = q.strip().lower()
    if not q:
        return True
    d = q[1:] if q.startswith("+") else q
    if d and _digits(d) == d:
        return x["dial"].startswith(d)
    return q in x["name"].lower() or q == x["iso"].lower()


def _lens(x):
    return str(x["max"]) if x["min"] == x["max"] else f"{x['min']}–{x['max']}"


def _flag(iso):
    """The country's flag as an emoji: its two letters as regional indicator symbols."""
    return "".join(chr(0x1F1E6 + ord(ch) - 65) for ch in iso.upper())


def _option(c, uid, x, sel, active):
    a = [f'class="{c}__option' + (f" {c}__option--active" if x["iso"] == active else "") + '"', 'role="option"',
         f'id="{uid}-{x["iso"].lower()}"', 'aria-selected="' + ("true" if x["iso"] == sel else "false") + '"',
         f'data-iso="{x["iso"]}" data-dial="{x["dial"]}" data-min="{x["min"]}" data-max="{x["max"]}" data-fmt="{_h.escape(x["fmt"])}"']
    if x["trunk"]:
        a.append(f'data-trunk="{x["trunk"]}"')
    if x["main"]:
        a.append("data-main")
    a.append(f'data-ex="{_h.escape(x["ex"])}"')
    return (f'          <div {" ".join(a)}>' + icon(f"{c}__check", 16, "check") + f'<span class="{c}__flag" aria-hidden="true">{_flag(x["iso"])}</span><span class="{c}__text">{_h.escape(x["name"])}</span>'
            + f'<span class="{c}__meta" dir="ltr">+{x["dial"]}</span></div>')


def render(look, m, uid="mobile"):
    """HTML for one look in one state. m is BASE updated with the size, country, state, content and parts."""
    m = {**BASE, **m}
    c = f"phone-{look['id']}"
    cs = m["countries"]
    cty = next((x for x in cs if x["iso"] == m["country"]), cs[0])
    off = bool(m.get("disabled"))
    ro = bool(m.get("readonly"))
    shut = not m.get("open") or off or ro
    q = m.get("query") or ""
    num = m.get("number") or ""
    if not num and (m.get("filled") or m.get("too_short")):
        num = cty["ex"]
    if m.get("too_short"):
        num = _cut(num, 2)
    nsn = _digits(num)
    if cty["trunk"] and nsn.startswith(cty["trunk"]):
        nsn = nsn[len(cty["trunk"]):]
    e164 = "+" + cty["dial"] + nsn if nsn else ""
    code = f'<bdi dir="ltr">+{cty["dial"]}</bdi>'
    if m.get("error"):
        err = _h.escape(m["error"])
    elif m.get("too_short"):
        err = _h.escape(m["short"]).replace("{country}", _h.escape(cty["name"])).replace("{len}", f'<bdi dir="ltr">{_lens(cty)}</bdi>').replace("{code}", code)
    else:
        err = ""
    busy = bool(m.get("loading")) and not err
    hint = m.get("hint") or ""
    saved = ""
    if m.get("show_e164") and e164:
        saved = f'<span class="{c}__e164">' + _h.escape(m["saved"]).replace("{n}", f'<bdi class="{c}__num" dir="ltr">{e164}</bdi>') + "</span>"
    has_msg = bool(err or busy or hint or saved)
    shown = [x for x in cs if _match(x, q)]
    active = ""
    if not shut:
        active = cty["iso"] if cty in shown else (shown[0]["iso"] if shown else "")
    mods = f" {c}--{m['size']}" if m.get("size") and m["size"] != "m" else ""
    attrs = [f'class="{c}{mods}"']
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    attrs.append('data-ug="phone"')
    if hint:
        attrs.append(f'data-hint="{_h.escape(hint)}"')
    if m.get("show_e164"):
        attrs.append(f'data-saved="{_h.escape(m["saved"])}"')
    attrs.append(f'data-short="{_h.escape(m["short"])}" data-long="{_h.escape(m["long"])}" data-empty="{_h.escape(m["empty"])}" data-switched="{_h.escape(m["switched"])}"')
    opt_html = f' <span class="{c}__opt">{_h.escape(m["optional_text"])}</span>' if m.get("optional") else ""
    out = [f'<div {" ".join(attrs)}>',
           f'  <div class="{c}__row">',
           f'    <div class="{c}__main">',
           f'      <label class="{c}__label" for="{uid}">{_h.escape(m["label"])}{opt_html}</label>',
           f'      <div class="{c}__anchor">',
           f'        <div class="{c}__control" dir="ltr">']
    ca = [f'class="{c}__cc"', 'type="button"', 'role="combobox"', f'id="{uid}-cc"', f'aria-label="{_h.escape(m["country_label"])}"',
          'aria-haspopup="listbox"', 'aria-expanded="' + ("false" if shut else "true") + '"', f'aria-controls="{uid}-list"']
    if active:
        ca.append(f'aria-activedescendant="{uid}-{active.lower()}"')
    if ro:
        ca.append('aria-readonly="true"')
    if off:
        ca.append("disabled")
    out.append(f'          <button {" ".join(ca)}><span class="{c}__flag" aria-hidden="true">{_flag(cty["iso"])}</span>'
               f'<span class="{c}__sr">{_h.escape(cty["name"])} </span><span class="{c}__dial">+{cty["dial"]}</span>'
               + icon(f"{c}__caret", 16, "caret") + "</button>")
    fa = [f'class="{c}__field"', 'type="tel"', f'id="{uid}"', 'autocomplete="tel"']
    if num:
        fa.append(f'value="{_h.escape(num)}"')
    fa.append(f'placeholder="{_h.escape(cty["ex"])}"')
    if has_msg:
        fa.append(f'aria-describedby="{uid}-msg"')
    if err or m.get("invalid"):
        fa.append('aria-invalid="true"')
    if m.get("required"):
        fa.append("required")
    if ro:
        fa.append("readonly")
    if off:
        fa.append("disabled")
    out.append(f'          <input {" ".join(fa)}>')
    if busy:
        out.append(f'          <span class="{c}__spin" aria-hidden="true"></span>')
    out.append("        </div>")
    out.append(f'        <div class="{c}__pop"' + (" hidden" if shut else "") + ">")
    out.append(f'          <div class="{c}__search">' + icon(f"{c}__glass", 16, "glass")
               + f'<input class="{c}__find" type="text" role="combobox" aria-label="{_h.escape(m["search_label"])}" aria-autocomplete="list" aria-expanded="true" aria-controls="{uid}-list"'
               + (f' value="{_h.escape(q)}"' if q else "") + f' placeholder="{_h.escape(m["search_placeholder"])}" autocomplete="off"></div>')
    out.append(f'          <div class="{c}__list" role="listbox" id="{uid}-list" aria-label="{_h.escape(m["country_label"])}" data-none="{_h.escape(m["none"])}">')
    for x in shown:
        out.append("  " + _option(c, uid, x, cty["iso"], active))
    out.append("          </div>")
    if q and not shown:
        out.append(f'          <p class="{c}__note" role="status">{_h.escape(m["none"])} “{_h.escape(q)}”.</p>')
    out.append("        </div>")
    out.append("      </div>")
    out.append("    </div>")
    if m.get("extension"):
        ea = [f'class="{c}__field {c}__ext"', 'type="text"', f'id="{uid}-ext"', 'inputmode="numeric"', 'maxlength="6"', 'autocomplete="off"']
        if m.get("ext_value"):
            ea.append(f'value="{_h.escape(m["ext_value"])}"')
        if ro:
            ea.append("readonly")
        if off:
            ea.append("disabled")
        out.append(f'    <div class="{c}__extbox">')
        out.append(f'      <label class="{c}__label" for="{uid}-ext">{_h.escape(m["ext_label"])}</label>')
        out.append(f'      <div class="{c}__control"><input {" ".join(ea)}></div>')
        out.append("    </div>")
    out.append("  </div>")
    if has_msg:
        if err:
            body = icon(f"{c}__alert", 14, "alert") + err
        elif busy:
            body = _h.escape(m["loading_text"])
        else:
            body = _h.escape(hint) + (" " + saved if hint and saved else saved)
        out.append(f'  <p class="{c}__msg" id="{uid}-msg"' + (' role="status"' if busy else "") + f">{body}</p>")
    out.append(f'  <span class="{c}__live" role="status"></span>')
    out.append("</div>")
    return "\n".join(out)


def named(html):
    """A visible label names the number, the country button and its list are labelled, and every country says its name."""
    opts = len(_re.findall(r'role="option"', html))
    return ("<label" in html and 'role="combobox"' in html and 'role="listbox"' in html and html.count('aria-label="') >= 3
            and opts == len(_re.findall(r'__text">[^<]+<', html)))


REQUIRED_CSS = ("focus-visible", ":hover", 'aria-expanded="true"', 'aria-selected="true"', ":disabled", "[readonly]",
                'aria-readonly="true"', 'aria-invalid="true"', "__option--active", "__option[hidden]", "__note", "__spin",
                "__e164", "__ext", "__sr", "--s ", "--l ", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
ERROR = dict(too_short=True)
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="open", name="Open", m=dict(open=True, filled=True)),
    dict(id="filled", name="Filled", m=dict(filled=True)),
    dict(id="disabled", name="Disabled", m=dict(filled=True, disabled=True, hint="Turn on text alerts to change this number.")),
    dict(id="readonly", name="Read-only", m=dict(filled=True, readonly=True, hint="Synced from the Northwind Traders directory. Change it there.")),
    dict(id="error", name="Error", m=ERROR),
    dict(id="loading", name="Loading", m=dict(filled=True, loading=True)),
]
PARITY_STATES = ("default", "open", "filled", "error")

_LONG = _list([("CA", "Canada"), ("CD", "Democratic Republic of the Congo"), ("FR", "France"), ("DE", "Germany"), ("IN", "India"),
               ("SG", "Singapore"), ("AE", "United Arab Emirates"), ("GB", "United Kingdom"), ("US", "United States")])
_DE = _list([("DE", "Deutschland"), ("FR", "Frankreich"), ("IN", "Indien"), ("CA", "Kanada"), ("SG", "Singapur"),
             ("AE", "Vereinigte Arabische Emirate"), ("US", "Vereinigte Staaten"), ("GB", "Vereinigtes Königreich")])
_AR = _list([("AE", "الإمارات العربية المتحدة"), ("DE", "ألمانيا"), ("GB", "المملكة المتحدة"), ("IN", "الهند"),
             ("US", "الولايات المتحدة"), ("SG", "سنغافورة"), ("FR", "فرنسا"), ("CA", "كندا")])
CONTENT = [
    dict(id="long", name="Long text", m=dict(label="Mobile number for sign-in codes, shift alerts and Acme Logistics escalations",
         countries=_LONG, hint="Field Operations texts sign-in codes and urgent shift changes to this number, day or night, including weekends.")),
    dict(id="translated", name="Translated (+30%)", m=dict(label="Mobilnummer", country_label="Landesvorwahl", countries=_DE,
         hint="Field Operations sendet Anmeldecodes per SMS an diese Nummer.", saved="Gespeichert als {n}", ext_label="Durchwahl",
         search_label="Länder durchsuchen", search_placeholder="Name oder Vorwahl", none="Keine Länder gefunden für",
         short="Zu kurz für {country}. Nummern dort haben {len} Ziffern nach {code}.",
         long="Zu lang für {country}. Nummern dort haben {len} Ziffern nach {code}; prüfen Sie das Land.",
         empty="Geben Sie eine Mobilnummer ein, damit wir Anmeldecodes senden können.", switched="Land auf {country} gesetzt.",
         loading_text="Wir prüfen, ob diese Nummer SMS empfangen kann…", optional_text="(optional)")),
    dict(id="rtl", name="Right to left", m=dict(dir="rtl", label="رقم الجوال", country_label="رمز الدولة", countries=_AR,
         hint="نرسل رموز الدخول إلى هذا الرقم برسالة نصية.", saved="يُحفظ بالصيغة {n}", ext_label="تحويلة",
         search_label="ابحث عن دولة", search_placeholder="الاسم أو الرمز", none="لا توجد دول تطابق",
         short="الرقم قصير بالنسبة إلى {country}: الأرقام هناك {len} خانات بعد {code}.",
         long="الرقم طويل بالنسبة إلى {country}: الأرقام هناك {len} خانات بعد {code}. تحقّق من الدولة.",
         empty="أدخل رقم الجوال لنرسل لك رموز الدخول.", switched="تم اختيار {country}.",
         loading_text="نتحقق من أن هذا الرقم يستقبل الرسائل…", optional_text="(اختياري)")),
]

CONTROLS = [
    dict(id="country", name="Country", default="gb", options=[
        dict(id="gb", name="UK +44", m={}),
        dict(id="us", name="US +1", m=dict(country="US")),
        dict(id="de", name="DE +49", m=dict(country="DE"))]),
    dict(id="size", name="Size", default="m", options=[
        dict(id="s", name="S", m=dict(size="s")),
        dict(id="m", name="M", m={}),
        dict(id="l", name="L", m=dict(size="l"))]),
]

PARTS = [
    dict(id="hint", name="Helper text", on=True, off=dict(hint="")),
    dict(id="e164", name="Saved format (E.164)", on=True, off=dict(show_e164=False)),
    dict(id="ext", name="Extension", m=dict(extension=True)),
    dict(id="optional", name="Optional marker", m=dict(optional=True)),
    dict(id="required", name="Required", m=dict(required=True)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Label", "names the number field")
WIDTH_LABEL = "Field width"
ANATOMY_DEMO = dict(filled=True, open=True, extension=True, ext_value="214")
ANATOMY_BOX = "__control"
ANATOMY_SIDES = {"__label": "left", "__cc": "left", "__field": "right", "__ext": "right", "__find": "right",
                 "__option": "left", "__check": "left", "__msg": "left", "__e164": "left"}
ANATOMY_PICK = {}
JS = dict(file="phone.js", parts=["*"], required=True, note="The country list, formatting and paste need",
          facts="opens and searches the country list, formats as people type, sets the country from a pasted number, checks the length and keeps the E.164 hint current")


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-phone.js composes the same way; tools/check.py compares the two."""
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
    """What render-phone.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


def preview(L):
    """What a look's grid card shows: a number typed, with its saved format."""
    return render(L, dict(filled=True))


# ------------------------------------------------------------------ edge cases (shown once, in any look)
EDGES = [
    dict(id="paste", title="Pasting a full international number", why="People copy “+44 20 7946 0958” from an email signature or a CRM; pasted after a +1 that was already chosen, it becomes +1 44 20…, which reaches nobody.",
         rule="A number that starts with + or 00 sets the country from its code, keeps the rest as the number and says “Country set to United Kingdom” in a status message. Browser autofill (autocomplete=\"tel\") goes the same way.",
         ms=[dict(filled=True)]),
    dict(id="trunk-zero", title="The 0 people dial at home", why="In the UK, Germany and India people type the 0 they dial nationally; saved as +44 020…, the number doesn't connect.",
         rule="Accept the 0 and keep it on screen, but leave it out of the saved number: 020 7946 0958 is stored as +442079460958. From a pasted +44 (0)20… the 0 goes too.",
         ms=[dict(number="020 7946 0958")]),
    dict(id="shared-code", title="Codes shared by several countries", why="+1 covers the United States, Canada and much of the Caribbean, so the code alone can't say which country the number is in.",
         rule="A pasted +1 number keeps the country already chosen when it has the same code, otherwise takes the code's main country (data-main: the United States for +1). The area code decides the real country, so keep it easy to change, or let libphonenumber decide.",
         ms=[dict(country="CA", filled=True)]),
    dict(id="formatting", title="Formatting as people type", why="A long run of digits is hard to check, but reformatting under the cursor throws it to the end and makes people retype.",
         rule="Group the digits in the country's pattern while people type at the end; edits in the middle are left alone until they leave the field. Spaces and brackets are shown, never stored.",
         ms=[dict(country="US", filled=True), dict(country="FR", filled=True)]),
    dict(id="length", title="Too short or too long", why="A missing digit only shows up when the sign-in code never arrives, long after the form was sent.",
         rule="Check the length when people leave the field, name the country and the length it expects, and clear the error as soon as the number fits. Lengths catch typos, not wrong numbers: validate on the server too.",
         ms=[ERROR]),
    dict(id="e164", title="One saved format", why="Saved as typed, one person turns up as “020 7946 0958”, “+44 (0)20 7946 0958” and “0044 20…”: texts fail and duplicates slip through.",
         rule="Store E.164 (+, country code, number, no spaces) and show it in the hint as “Saved as +442079460958”, so people can check what will be used.",
         ms=[dict(filled=True)]),
    dict(id="extension", title="Office extensions", why="Desk phones need an extension; typed into the number as “x214”, it breaks the length check and the dialling.",
         rule="Offer an optional Ext. field beside the number, digits only, stored apart from the E.164 number (or as ;ext=214 in a tel: link).",
         ms=[dict(filled=True, extension=True, ext_value="214")]),
    dict(id="many-countries", title="Over 200 countries", why="Scrolling a list of 240 countries to find the right +44 is slow, and people often know the code but not the English name.",
         rule="Type to filter by name, ISO code (GB) or dialling code (44 or +44). In your product, pin the countries your workspace uses most above the full list.",
         ms=[dict(open=True, query="un")]),
    dict(id="no-results", title="No countries match", why="An empty list looks broken; people clear the field and scroll instead.",
         rule="Say what found nothing (“No countries match ‘Atlantis’”) in a status message and keep the text so they can fix it.",
         ms=[dict(open=True, query="Atlantis")]),
    dict(id="translation", title="30% longer when translated", why="German labels and hints run 30–40% longer, and country names like “Vereinigte Arabische Emirate” outgrow a list sized for English.",
         rule="Let the label, hint and country names wrap; the country button shows codes, not names, so its width never changes.",
         ms=[dict(CONTENT[1]["m"], filled=True), dict(CONTENT[1]["m"], open=True, filled=True)]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew a mirrored phone field shows the digits after the code, or flips +44 into 44+.",
         rule="The label, the list and the message follow dir=\"rtl\"; the code and the number stay left to right (dir=\"ltr\" on the control), because that is how the digits are written.",
         ms=[dict(CONTENT[2]["m"], filled=True), dict(CONTENT[2]["m"], too_short=True)]),
    dict(id="keyboard", title="Keyboard", why="A country picker that only works with a pointer blocks keyboard and screen reader users from finishing sign-up.",
         rule="The country button works like a select: ↓, Enter or Space opens the list, ↑ ↓ Home End move, typing filters, Enter chooses, Esc closes. Focus stays on the button, then Tab goes to the number.",
         ms=[dict(open=True, filled=True)]),
    dict(id="readonly-disabled", title="Read-only and disabled", why="A number synced from a directory looks editable, people change it, and the next sync overwrites it without a word.",
         rule="Read-only when someone else owns the number: still readable and copyable, no list, and the hint says where to change it. Disabled only when it's unavailable for now, with the reason.",
         ms=[STATES[6]["m"], STATES[5]["m"]]),
    dict(id="mobile", title="On phones", why="A text keyboard for a phone number means switching layouts for every digit, and retyping a number the phone already knows.",
         rule="Use type=\"tel\" so phones show the dial pad and autocomplete=\"tel\" so they offer the saved number. At size L the field and the country button are 48px tall.",
         ms=[dict(size="l", filled=True)]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove fills and tints, so the box, the divider and the highlighted country vanish.",
         rule="Under forced-colors: active, the box and the list get a CanvasText border, and focus and the highlighted country an outline in Highlight.",
         ms=[dict(open=True, filled=True)]),
]

SPEC = dict(
    use=["Collecting a number you will call or text: sign-in codes, shift alerts, customer contacts.",
         "Forms used across countries, where the dialling code can't be assumed.",
         "Contact records that must be stored in one format (E.164) for texts and deduplication."],
    avoid=[("Numbers from one country only", "a type=\"tel\" text input with the format in the hint"),
           ("Showing a saved number", "plain text with a tel: link"),
           ("Choosing a country for an address or tax", "a select of countries"),
           ("Internal extensions or short codes on their own", "a numeric text input")],
    anatomy=[("Label", "__label", "Required", "Names the number field. Always visible."),
             ("Control", "__control", "Required", "The box that holds the code and the number and shows every state; always left to right."),
             ("Country", "__cc", "Required", "A select-only combobox showing the ISO code and dialling code; the country name is in the markup for screen readers."),
             ("Number", "__field", "Required", "type=\"tel\" with autocomplete=\"tel\": the dial pad on phones, and autofill."),
             ("Search", "__find", "Required", "Filters the list by name, ISO code or dialling code; typing on the country button fills it too."),
             ("Option", "__option", "Required", "One country: role=\"option\" with aria-selected, its name, its code and its rules as data attributes."),
             ("Check", "__check", "Required", "Marks the chosen country, so the choice isn't shown by colour alone."),
             ("Extension", "__ext", "Optional", "A separate digits-only field for office lines."),
             ("Saved format", "__e164", "Optional", "The number as it will be stored, in E.164, so people can check it."),
             ("Message", "__msg", "Optional", "Helper text, replaced by the error.")],
    keys=[("Tab", "Country button, then the number, then the extension. An open list closes on Tab."),
          ("↓ / ↑ / Enter / Space", "On the country button: opens the list on the chosen country."),
          ("↑ ↓ / Home / End", "Move through the countries; Home and End jump to the ends."),
          ("Typing", "On the country button: filters by name, ISO code or dialling code and shows the text in the search field. Backspace removes a letter; Space adds one once you've started typing."),
          ("Enter", "Chooses the highlighted country and closes the list; focus stays on the country button."),
          ("Esc", "Closes the list without changing the country."),
          ("Paste", "In the number: a number starting with + or 00 sets the country from its code.")],
    sr=[("Country", "“Country code, combo box, United Kingdom +44, collapsed” (the order varies by screen reader; the ISO code is hidden)."),
        ("Open list", "“Expanded”, then each country as the highlight moves: “India +91”; the chosen one is “selected”."),
        ("Number", "“Mobile number, edit text, 20 7946 0958. Field Operations texts sign-in codes to this number. Saved as +442079460958.”"),
        ("Pasted number", "The status message is read: “Country set to United Kingdom.”"),
        ("No results", "The status message is read when it appears: “No countries match ‘Atlantis’”."),
        ("Error", "“Mobile number, invalid entry. Too short for United Kingdom. Numbers there have 9–10 digits after +44.”"),
        ("Read-only", "“Country code, combo box, read only” and “Mobile number, read only”, then where to change it.")],
    responsive=[("Width", "Full width of the form column; the extension drops under the number when there's no room."),
                ("Touch", "type=\"tel\" opens the dial pad; at size L the field and the country button are 48px tall."),
                ("List", "At least 280px wide, capped at about seven rows with scrolling; open it upward when there's no room below."),
                ("Zoom 200%", "The label, the hint and country names wrap; the country button keeps its width because it shows codes."),
                ("High contrast", "The box and the list get a CanvasText border; focus and the highlighted country an outline in Highlight.")],
    dos=[(dict(filled=True, show_e164=False), "Don't hide the format you will store.",
          dict(filled=True), "Do show the E.164 number it will save."),
         (dict(number="20 7946 09", invalid=True, hint=""), "Don't mark it red without saying what's wrong.",
          ERROR, "Do name the country and the length it expects."),
         (dict(number="20 7946 0958 x214"), "Don't make people type the extension into the number.",
          dict(filled=True, extension=True, ext_value="214"), "Do give the extension its own field."),
         (dict(open=True, filled=True), "Don't make people scroll the whole list.",
          dict(open=True, filled=True, query="ind"), "Do let them type a name or a code to filter it.")],
)
