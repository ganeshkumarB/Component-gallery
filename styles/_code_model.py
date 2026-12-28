"""Code inputs, complete: one-time verification codes (6 digits from an email or a text, or an 8-character
backup code). One markup structure, seven looks that skin it, every state of the verify flow and the edge
cases real sign-in screens hit. styles/code.py imports this; tools/build.py renders it; render-code.js is the
browser port (tools/check.py compares the two).

Anatomy (every look, single field or segmented, is ONE input):

  <div class="otp-{look}[ --backup][ --verifying| --success]"[ dir="rtl"] data-ug="code">
    <label class="otp-{look}__label" for="{id}">Verification code</label>
    <div class="otp-{look}__control">
      <input class="otp-{look}__field" id="{id}" name="code" type="text" inputmode="numeric|text"
             autocomplete="one-time-code" spellcheck="false" dir="ltr" data-length="6|8"
             aria-describedby="{id}-msg"[ aria-invalid="true"][ readonly][ disabled]>
      [<span class="otp-{look}__status">spinner or check</span>]
    </div>
    <p class="otp-{look}__msg" id="{id}-msg" aria-live="polite"[ data-hint]>[icon]where the code went, or the result</p>
    [<div class="otp-{look}__foot"><span __ask>Didn't get it?</span><button __resend data-action="resend"
       data-wait="Resend code in {t}" data-ready="Resend code"[ aria-disabled="true" data-cooldown="42"]>…</button>
       [<button __alt>Use a backup code</button>]</div>]
  </div>

Segmented looks draw the boxes BEHIND the one input: a monospace font, letter-spacing of one box pitch minus 1ch,
and repeating background gradients at the same pitch, so each character sits centred in its box. Paste, autofill,
password managers and screen readers see a single value. No maxlength: a pasted "123 456" would be cut to
"123 45"; code.js cleans the value instead. The message is always in the page (a polite live region), so the
async results (checking, accepted, wrong, expired, locked) are announced when they replace it.
"""
import html as _h
import re as _re

SVG = '<svg aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {
    "check": '<path d="m5 12 4 4L19 7"/>',
    "alert": '<circle cx="12" cy="12" r="9"/><path d="M12 8v4M12 16h.01"/>',
}


def icon(name, size=16):
    return SVG.format(s=size, p=ICONS[name])


# ------------------------------------------------------------------ segmented geometry
# --_p box pitch, --_w box width, --_r inset for the focus ring, --_s span of the boxes, --_sw span with the ring.
# The pitch follows the text size, and shrinks with the container (cqi) so 8 boxes fit a 320px phone.
SEG_VARS = ("--_p: min(calc(2.2em * var(--_k)), calc((100cqi - 32px) / var(--_n))); --_w: calc(var(--_p) * .84); --_r: 4px; "
            "--_s: calc(var(--_n) * var(--_p) - var(--_p) + var(--_w)); --_sw: calc(var(--_s) + 2 * var(--_r)); "
            "--_edge: var(--muted, #666e7b); --_fill: transparent; --_bw: 1px; --_ring: transparent;")
_PAD = "calc(var(--_r) + (var(--_w) - 1ch) / 2)"  # centres the first character in the first box
RING = ("linear-gradient(var(--_ring), var(--_ring)) 0 0 / var(--_sw) 2px no-repeat, "
        "linear-gradient(var(--_ring), var(--_ring)) 0 100% / var(--_sw) 2px no-repeat, "
        "linear-gradient(var(--_ring), var(--_ring)) 0 0 / 2px 100% no-repeat, "
        "linear-gradient(var(--_ring), var(--_ring)) calc(var(--_sw) - 2px) 0 / 2px 100% no-repeat")
LAYER = dict(
    fill="repeating-linear-gradient(90deg, transparent 0 var(--_bw), var(--_fill) 0 calc(var(--_w) - var(--_bw)), transparent 0 var(--_p)) var(--_r) calc(var(--_r) + var(--_bw)) / var(--_s) calc(100% - 2 * var(--_r) - 2 * var(--_bw)) no-repeat",
    edge="repeating-linear-gradient(90deg, var(--_edge) 0 var(--_w), transparent 0 var(--_p)) var(--_r) var(--_r) / var(--_s) calc(100% - 2 * var(--_r)) no-repeat",
    cell="repeating-linear-gradient(90deg, var(--_fill) 0 var(--_w), transparent 0 var(--_p)) var(--_r) var(--_r) / var(--_s) calc(100% - 2 * var(--_r)) no-repeat",
    line="repeating-linear-gradient(90deg, var(--_edge) 0 var(--_w), transparent 0 var(--_p)) var(--_r) calc(100% - var(--_r)) / var(--_s) var(--_bw) no-repeat",
    shadow="repeating-linear-gradient(90deg, var(--_shadow) 0 var(--_w), transparent 0 var(--_p)) calc(var(--_r) + 3px) calc(var(--_r) + 3px) / var(--_s) calc(100% - 2 * var(--_r)) no-repeat",
    card="linear-gradient(var(--_card), var(--_card)) 0 0 / var(--_sw) 100% no-repeat",
)

# ------------------------------------------------------------------ looks (the skin over the anatomy)
# seg: segmented boxes (layers, top first) or a single field. vars: the look's sizes. rules: its own CSS with {c}.
LOOKS = [
    dict(id="outline", name="Outline", family="Single", seg=False,
         vars="--_h: 44px; --_fs: 20px; --_ls: .3em; --_ps: 14px; --_pe: 40px; --_si: 12px;",
         rules=[".{c}__control { max-width: 240px; }",
                ".{c}__field { border-radius: 10px; }"],
         note="The default: one ordinary field with spaced monospace digits. Paste, autofill, password managers and screen readers can't get it wrong, and backup codes fit without a new layout."),
    dict(id="compact", name="Compact", family="Dense", seg=False,
         vars="--_h: 32px; --_fs: 16px; --_ls: .2em; --_ps: 10px; --_pe: 32px; --_si: 8px;",
         rules=[".{c} { gap: calc(6px * var(--_k)); }",
                ".{c}__control { max-width: 200px; }",
                ".{c}__field { border-radius: 6px; }",
                ".{c}__spin { width: 14px; height: 14px; }"],
         note="32px tall, for a step-up check inside a dialog or a settings row (confirm before deleting a workspace). 16px digits keep iOS from zooming; on phones, prefer a 44px look."),
    dict(id="large", name="Large centred", family="Touch", seg=False,
         vars="--_h: 56px; --_fs: 28px; --_ls: .35em; --_ps: calc(44px + .35em); --_pe: 44px; --_si: 14px;",
         rules=[".{c} { justify-items: center; text-align: center; }",
                ".{c}__control { justify-self: stretch; }",
                ".{c}__field { border-radius: 14px; text-align: center; }",
                ".{c}:dir(rtl) .{c}__field { padding: 0 var(--_pe) 0 var(--_ps); text-align: center; }",
                ".{c}__msg, .{c}__foot { justify-content: center; }",
                ".{c}__alt { flex-basis: 100%; margin-inline-start: 0; }"],
         note="Centred, 56px tall with 28px digits, for a phone sign-in screen where the code is the only task. The label, message and links centre with it."),
    dict(id="boxes", name="Boxes", family="Segmented", seg=("fill", "edge"),
         vars="", rules=[".{c}__field { --_fill: var(--bg, #ffffff); }"],
         note="Outlined boxes drawn behind one input, so people see how many characters are left, while paste, autofill and screen readers still get a single field."),
    dict(id="slots", name="Filled slots", family="Segmented", seg=("line", "cell"),
         vars="", rules=[".{c}__field { --_fill: var(--bg-2, #f4f5f7); --_bw: 2px; }"],
         note="Filled cells with a strong baseline, quieter than outlined boxes inside cards and sheets. A fill alone is under 3:1, so the 2px baseline marks each cell."),
    dict(id="underline", name="Underline", family="Segmented", seg=("line",),
         vars="", rules=[".{c}__field { --_bw: 2px; font-weight: 500; }"],
         note="A line under each character: the lightest segmented look, for branded sign-in pages with room to breathe. The 2px lines use --muted, so they keep 3:1 on the page."),
    dict(id="brutalist", name="Brutalist", family="Playful", seg=("fill", "edge", "shadow", "card"),
         vars="",
         rules=[".{c}__field { --_edge: var(--fg, #111318); --_fill: color-mix(in srgb, var(--bg, #ffffff) 78%, #fac800); --_shadow: var(--fg, #111318); --_card: var(--bg, #ffffff); --_bw: 2px; color: var(--fg, #111318); caret-color: var(--fg, #111318); }",
                ".{c}__field:hover { --_edge: var(--fg, #111318); --_fill: #fde68a; }",
                ".{c}__field:focus-visible { --_edge: var(--fg, #111318); --_fill: #fde047; }",
                ".{c}__field[aria-invalid=\"true\"] { --_edge: var(--danger, #b42318); --_shadow: var(--danger, #b42318); }",
                ".{c}--success .{c}__field { --_edge: var(--success, #067647); --_shadow: var(--success, #067647); }",
                ".{c}__field[readonly] { --_fill: color-mix(in srgb, var(--bg-2, #f4f5f7) 99%, #909193); }",
                ".{c}__field:disabled { --_edge: #6b7280; --_fill: var(--line, #e5e7eb); --_shadow: transparent; color: color-mix(in srgb, var(--fg, #111318) 50%, #8597ae); }"],
         note="Black-framed yellow cells with a hard shadow on a white card. Its own colours in light mode and the page's in dark mode; for playful products and internal tools."),
]
FAMILIES = ["Single", "Dense", "Touch", "Segmented", "Playful"]


def look_css(L):
    c = f"otp-{L['id']}"
    seg = L["seg"]
    lines = [
        f".{c} {{ --_k: var(--density, 1); --_n: 6; {L['vars']} container-type: inline-size; display: grid; gap: calc(8px * var(--_k)); width: 320px; max-width: 100%; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}",
        f".{c}--backup {{ --_n: 8; }}",
        f".{c}__label {{ font-size: 13px; font-weight: 500; line-height: 18px; overflow-wrap: anywhere; }}",
        f".{c}__control {{ position: relative; display: flex; align-items: center; gap: calc(12px * var(--_k)); min-width: 0; }}",
        f".{c}__field {{ box-sizing: border-box; min-width: 0; margin: 0; color: var(--fg, #111318); font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-weight: 600; line-height: 1; font-variant-numeric: tabular-nums; caret-color: var(--accent, #2f62e8); transition: border-color .15s, background-color .15s, box-shadow .15s; }}",
        f".{c}__field:focus-visible {{ outline: none; }}",
        f".{c}__field:disabled {{ cursor: not-allowed; -webkit-text-fill-color: currentColor; }}",
        f".{c}__field[readonly] {{ cursor: default; }}",
        f".{c}--verifying .{c}__field {{ cursor: progress; }}",
        f".{c}__status {{ flex: none; display: grid; place-items: center; color: var(--muted, #666e7b); pointer-events: none; }}",
        f".{c}--success .{c}__status {{ color: var(--success, #067647); }}",
        f".{c}__spin {{ box-sizing: border-box; width: 16px; height: 16px; border: 2px solid var(--line, #e5e7eb); border-top-color: var(--accent, #2f62e8); border-radius: 50%; animation: {c}-spin .8s linear infinite; }}",
        f"@keyframes {c}-spin {{ to {{ transform: rotate(360deg); }} }}",
        # the message: where the code went, replaced by the result. Wrong, expired and locked carry an icon and words, never colour alone
        f".{c}__msg {{ display: flex; gap: 6px; margin: 0; color: var(--muted, #666e7b); font-size: 13px; line-height: 18px; overflow-wrap: anywhere; }}",
        f".{c}__msg:empty {{ display: none; }}",
        f".{c}__msg svg {{ flex: none; width: 14px; height: 14px; margin-top: 2px; }}",
        f'.{c}:has(.{c}__field[aria-invalid="true"]) .{c}__msg, .{c}:has(.{c}__field:disabled) .{c}__msg {{ color: var(--danger, #b42318); font-weight: 500; }}',
        f".{c}--success .{c}__msg {{ color: var(--success, #067647); font-weight: 500; }}",
        # Resend and the other way in: real buttons styled as links, 32px tall
        f".{c}__foot {{ display: flex; flex-wrap: wrap; align-items: center; column-gap: 8px; row-gap: 2px; color: var(--muted, #666e7b); font-size: 13px; line-height: 18px; }}",
        f".{c}__alt {{ margin-inline-start: auto; }}",
        f".{c}__resend, .{c}__alt {{ min-height: 32px; margin: 0 -4px; padding: 0 4px; border: 0; border-radius: 4px; background: transparent; color: var(--accent, #2f62e8); font: inherit; font-weight: 500; text-align: start; text-decoration: underline; text-decoration-thickness: 1px; text-underline-offset: 3px; cursor: pointer; }}",
        f".{c}__resend:hover, .{c}__alt:hover {{ text-decoration-thickness: 2px; }}",
        f".{c}__resend:focus-visible, .{c}__alt:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}",
        f".{c}__resend:active, .{c}__alt:active {{ color: var(--fg, #111318); }}",
        # waiting: still focusable (aria-disabled), so keyboard and screen reader users find it and hear how long is left
        f'.{c}__resend[aria-disabled="true"], .{c}__resend:disabled {{ color: var(--muted, #666e7b); font-variant-numeric: tabular-nums; text-decoration: none; cursor: not-allowed; }}',
    ]
    if not seg:
        lines += [
            f".{c}__field {{ flex: 1; width: 100%; height: calc(var(--_h) * var(--_k)); padding: 0 var(--_pe) 0 var(--_ps); border: 1px solid var(--muted, #666e7b); background: var(--bg, #ffffff); font-size: var(--_fs); letter-spacing: var(--_ls); }}",
            f".{c}:dir(rtl) .{c}__field {{ padding: 0 var(--_ps) 0 var(--_pe); text-align: right; }}",
            f".{c}__status {{ position: absolute; inset-inline-end: var(--_si); top: 50%; transform: translateY(-50%); }}",
            f".{c}__field:hover {{ border-color: var(--fg, #111318); }}",
            f".{c}__field:focus-visible {{ border-color: var(--accent, #2f62e8); outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}",
            f'.{c}__field[aria-invalid="true"] {{ border-color: var(--danger, #b42318); box-shadow: inset 0 0 0 1px var(--danger, #b42318); }}',
            f".{c}--success .{c}__field {{ border-color: var(--success, #067647); }}",
            f".{c}__field[readonly] {{ background: var(--bg-2, #f4f5f7); }}",
            f".{c}__field[readonly]:focus-visible {{ outline-color: var(--muted, #666e7b); }}",
            f".{c}__field:disabled {{ border-color: transparent; background: var(--bg-2, #f4f5f7); color: var(--muted, #666e7b); opacity: .7; }}",
        ]
    else:
        layers = ", ".join(LAYER[x] for x in seg)
        lines += [
            # one input, wider than its boxes so the caret after the last character never scrolls the text; the spare
            # width hangs past the control (negative end margin) and the control clips it
            f".{c}__control {{ overflow: hidden; }}",
            f".{c}__field {{ {SEG_VARS} flex: none; width: calc(var(--_r) + (var(--_w) - 1ch) / 2 + var(--_n) * var(--_p) + 2px); height: calc(max(36px, var(--_p)) + 2 * var(--_r)); margin-inline-end: calc(var(--_sw) - var(--_r) - (var(--_w) - 1ch) / 2 - var(--_n) * var(--_p) - 2px); padding: 0 0 0 {_PAD}; border: 0; border-radius: 0; background: {RING}, {layers}; font-size: 22px; letter-spacing: calc(var(--_p) - 1ch); }}",
            f".{c}__field:hover {{ --_edge: var(--fg, #111318); }}",
            f".{c}__field:focus-visible {{ --_edge: var(--accent, #2f62e8); --_ring: var(--accent, #2f62e8); }}",
            f'.{c}__field[aria-invalid="true"] {{ --_edge: var(--danger, #b42318); --_bw: 2px; }}',
            f".{c}--success .{c}__field {{ --_edge: var(--success, #067647); }}",
            f".{c}__field[readonly] {{ --_fill: var(--bg-2, #f4f5f7); }}",
            f".{c}__field[readonly]:focus-visible {{ --_edge: var(--muted, #666e7b); --_ring: var(--muted, #666e7b); }}",
            f".{c}__field:disabled {{ --_edge: var(--line, #e5e7eb); --_fill: var(--bg-2, #f4f5f7); color: var(--muted, #666e7b); }}",
        ]
    lines += [x.replace("{c}", c) for x in L["rules"]]
    lines.append(f"@media (prefers-reduced-motion: reduce) {{ .{c}__spin {{ animation: none; border-top-color: var(--muted, #666e7b); }} .{c}__field {{ transition: none; }} }}")
    if not seg:
        lines.append(f"@media (forced-colors: active) {{ .{c} .{c}__field {{ border: 1px solid CanvasText; }} .{c} .{c}__field:focus-visible {{ outline: 2px solid Highlight; }} .{c} .{c}__field:disabled {{ border-color: GrayText; color: GrayText; }} .{c}__resend[aria-disabled=\"true\"] {{ color: GrayText; }} }}")
    else:
        # forced colours drop background images, so the boxes would vanish: redraw them with system colours
        lines.append(f"@media (forced-colors: active) {{ .{c} .{c}__field {{ forced-color-adjust: none; --_edge: CanvasText; --_fill: Canvas; --_card: Canvas; --_shadow: transparent; background-color: Canvas; color: CanvasText; caret-color: CanvasText; }} "
                     f".{c} .{c}__field:focus-visible {{ --_ring: Highlight; --_edge: Highlight; }} .{c} .{c}__field[aria-invalid=\"true\"] {{ --_edge: CanvasText; }} "
                     f".{c} .{c}__field:disabled {{ --_edge: GrayText; color: GrayText; }} .{c}__resend[aria-disabled=\"true\"] {{ color: GrayText; }} }}")
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
BASE = dict(
    label="Verification code", backup_label="Backup code",
    hint="We emailed a 6-digit code to priya.nair@northwind.example.",
    backup_hint="Enter one of the 8-character backup codes you saved when you turned on two-step sign-in.",
    code="482913", wrong="482931", backup_code="7KQM4XRT", backup_wrong="7KQM4XRF",
    verifying="Checking the code…", success_msg="Code accepted. Signing you in…",
    error="That code doesn't match. 2 attempts left.",
    expired="This code has expired. Send a new one to continue.",
    locked="Too many wrong codes. Try again in 15 minutes.",
    sent="We sent a new code. It can take a minute to arrive.",
    ask="Didn't get it?", resend="Resend code", resend_in="Resend code in {t}",
    alt="Use a backup code", alt_backup="Get a code by email instead",
    resend_on=True,
)
BAD = ("error", "expired")


def render(look, m, uid="otp"):
    """HTML for one look in one state. m is BASE updated with the code type, state, content and parts."""
    m = {**BASE, **m}
    c = f"otp-{look['id']}"
    esc = _h.escape
    bk = bool(m.get("backup"))
    st = m.get("status") or ""
    n = 8 if bk else 6
    if m.get("value") is not None:
        value = m["value"]
    else:
        full = m["backup_code"] if bk else m["code"]
        value = {"partial": full[: n // 2], "full": full, "wrong": m["backup_wrong"] if bk else m["wrong"]}.get(m.get("fill") or "", "")
    label = m["backup_label"] if bk else m["label"]
    hint = (m["backup_hint"] if bk else m["hint"]) or ""
    bad = st in BAD
    said = {"verifying": m["verifying"], "success": m["success_msg"], "error": m["error"], "expired": m["expired"],
            "locked": m["locked"], "sent": m["sent"]}
    msg = m.get("msg") or said.get(st) or hint
    msg_icon = icon("alert") if bad or st == "locked" else icon("check") if st == "success" else ""
    mods = f" {c}--backup" if bk else ""
    if st in ("verifying", "success"):
        mods += f" {c}--{st}"
    dir_ = f' dir="{m["dir"]}"' if m.get("dir") else ""
    a = [f'class="{c}__field"', f'id="{uid}"', 'name="code"', 'type="text"', f'inputmode="{"text" if bk else "numeric"}"',
         'autocomplete="one-time-code"']
    if bk:
        a.append('autocapitalize="characters"')
    a += ['spellcheck="false"', 'dir="ltr"', f'data-length="{n}"']
    if value:
        a.append(f'value="{esc(value)}"')
    if bad:
        a.append('aria-invalid="true"')
    a.append(f'aria-describedby="{uid}-msg"')
    if st in ("verifying", "success"):
        a.append("readonly")
    if st == "locked":
        a.append("disabled")
    out = [f'<div class="{c}{mods}"{dir_} data-ug="code">',
           f'  <label class="{c}__label" for="{uid}">{esc(label)}</label>',
           f'  <div class="{c}__control">',
           f'    <input {" ".join(a)}>']
    if st == "verifying":
        out.append(f'    <span class="{c}__status"><span class="{c}__spin" aria-hidden="true"></span></span>')
    elif st == "success":
        out.append(f'    <span class="{c}__status">{icon("check")}</span>')
    out.append("  </div>")
    keep = f' data-hint="{esc(hint)}"' if bad else ""  # code.js puts the helper text back once the code changes
    out.append(f'  <p class="{c}__msg" id="{uid}-msg" aria-live="polite"{keep}>{msg_icon}{esc(msg)}</p>')
    resend = bool(m.get("resend_on")) and not bk and st not in ("locked", "success")
    alt = bool(m.get("alt_on")) and st != "success"
    if resend or alt:
        foot = [f'<div class="{c}__foot">']
        if resend:
            cd = int(m.get("cooldown") or 0)
            b = [f'class="{c}__resend"', 'type="button"', 'data-action="resend"', f'data-wait="{esc(m["resend_in"])}"', f'data-ready="{esc(m["resend"])}"']
            if cd:
                b += ['aria-disabled="true"', f'data-cooldown="{cd}"']
            if m.get("resend_disabled"):
                b.append("disabled")
            text = m["resend_in"].replace("{t}", f"{cd // 60}:{cd % 60:02d}") if cd else m["resend"]
            foot.append(f'<span class="{c}__ask">{esc(m["ask"])}</span><button {" ".join(b)}>{esc(text)}</button>')
        if alt:
            foot.append(f'<button class="{c}__alt" type="button">{esc(m["alt_backup"] if bk else m["alt"])}</button>')
        foot.append("</div>")
        out.append("  " + "".join(foot))
    out.append("</div>")
    return "\n".join(out)


def named(html):
    """The field has a label, and every button has text or an aria-label."""
    fors = set(_re.findall(r'\sfor="([^"]+)"', html))
    for tag in _re.findall(r"<input [^>]*>", html):
        if "aria-label=" not in tag and not any(f'id="{f}"' in tag for f in fors):
            return False
    return all("aria-label=" in b or _re.search(r">[^<\s]", b) for b in _re.findall(r"<button [^>]*>[^<]*", html))


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = (":disabled", "[readonly]", 'aria-invalid="true"', "--success", "--verifying", "--backup", "__spin", 'aria-disabled="true"',
                "focus-visible", ":hover", ":active", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ states (the switcher on every card, and the matrix)
VERIFYING = dict(fill="full", status="verifying")
SUCCESS = dict(fill="full", status="success")
ERROR = dict(fill="wrong", status="error")
EXPIRED = dict(fill="full", status="expired")
COUNTDOWN = dict(status="sent", cooldown=42)
LOCKOUT = dict(status="locked", alt_on=True)
STATES = [
    dict(id="default", name="Empty", m={}),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m=dict(fill="partial"), force="focus"),
    dict(id="partial", name="Partly filled", m=dict(fill="partial")),
    dict(id="complete", name="Complete", m=dict(fill="full")),
    dict(id="verifying", name="Verifying", m=VERIFYING),
    dict(id="success", name="Accepted", m=SUCCESS),
    dict(id="error", name="Wrong code", m=ERROR),
    dict(id="expired", name="Expired", m=EXPIRED),
    dict(id="countdown", name="Resend countdown", m=COUNTDOWN),
    dict(id="locked", name="Locked", m=LOCKOUT),
]
PARITY_STATES = ("default", "countdown", "error")

SMS = dict(label="Code from your text message", hint="We texted a 6-digit code to •••• ••• 789. It can take up to a minute.")
CONTENT = [
    dict(id="long", name="Long text", m=dict(
        label="Verification code for signing in to the Field Operations workspace on a new device",
        backup_label="Backup code for signing in to the Field Operations workspace without your phone",
        hint="We emailed a 6-digit code to priya.nair.procurement-and-finance@northwind-traders.example. It expires in 10 minutes; check your spam folder if it hasn't arrived.",
        backup_hint="Enter one of the 8-character backup codes you saved when you turned on two-step sign-in. Each code works once; ask Marcus Lee in IT if you've used them all.",
        error="That code doesn't match the one we sent most recently. 2 attempts left before sign-in is paused for 15 minutes.",
        alt="Use a backup code or another sign-in method")),
    dict(id="translated", name="Translated (+30%)", m=dict(
        label="Bestätigungscode", backup_label="Sicherungscode",
        hint="Wir haben einen 6-stelligen Code an priya.nair@northwind.example gesendet.",
        backup_hint="Geben Sie einen der 8-stelligen Sicherungscodes ein, die Sie bei der Einrichtung der Zwei-Schritt-Anmeldung gespeichert haben.",
        verifying="Code wird geprüft …", success_msg="Code akzeptiert. Sie werden angemeldet …",
        error="Der Code stimmt nicht. Noch 2 Versuche.", expired="Dieser Code ist abgelaufen. Fordern Sie einen neuen an.",
        locked="Zu viele falsche Codes. Versuchen Sie es in 15 Minuten erneut.",
        sent="Wir haben einen neuen Code gesendet. Das kann eine Minute dauern.",
        ask="Keinen Code erhalten?", resend="Code erneut senden", resend_in="Erneut senden in {t}",
        alt="Sicherungscode verwenden", alt_backup="Stattdessen Code per E-Mail erhalten")),
    dict(id="rtl", name="Right to left", m=dict(
        dir="rtl", label="رمز التحقق", backup_label="الرمز الاحتياطي",
        hint="أرسلنا رمزًا من 6 أرقام إلى priya.nair@northwind.example عبر البريد الإلكتروني.",
        backup_hint="أدخل أحد الرموز الاحتياطية المكوّنة من 8 أحرف التي حفظتها عند تفعيل التحقق بخطوتين.",
        verifying="جارٍ التحقق من الرمز…", success_msg="تم قبول الرمز. جارٍ تسجيل دخولك…",
        error="الرمز غير صحيح. تبقّت محاولتان.", expired="انتهت صلاحية هذا الرمز. اطلب رمزًا جديدًا للمتابعة.",
        locked="محاولات خاطئة كثيرة. حاول مرة أخرى بعد 15 دقيقة.",
        sent="أرسلنا رمزًا جديدًا. قد يستغرق وصوله دقيقة.",
        ask="لم يصلك الرمز؟", resend="إعادة إرسال الرمز", resend_in="إعادة الإرسال بعد {t}",
        alt="استخدام رمز احتياطي", alt_backup="الحصول على رمز بالبريد الإلكتروني بدلًا من ذلك")),
    dict(id="sms", name="Text message", m=SMS),
    dict(id="authenticator", name="Authenticator app", m=dict(
        label="Authenticator code", hint="Open your authenticator app and enter the current 6-digit code for Field Operations.",
        resend_on=False)),
]

# The panel choice: which code people enter
CONTROLS = [
    dict(id="code", name="Code", default="digits", options=[
        dict(id="digits", name="6 digits", m={}),
        dict(id="backup", name="Backup code", m=dict(backup=True))]),
]

# Parts the Inspector switches on and off (Label is always on)
PARTS = [
    dict(id="hint", name="Helper text", on=True, off=dict(hint="", backup_hint="")),
    dict(id="resend", name="Resend", on=True, off=dict(resend_on=False), js=True),
    dict(id="alt", name="Other way in", m=dict(alt_on=True)),
]

# Page settings read by tools/complete.py and tools/build.py
INSPECT_CONTENT = ["long", "translated", "rtl", "sms", "authenticator"]
LOCKED = ("Label", "names the code")
WIDTH_LABEL = "Container width"
ANATOMY_DEMO = dict(fill="full", status="verifying", cooldown=42, alt_on=True)
ANATOMY_BOX = "__control"
ANATOMY_SIDES = {"__label": "left", "__field": "left", "__status": "right", "__msg": "left", "__resend": "left", "__alt": "right"}
FORCE_FIRST = ("__field", "__field", "")  # hover and focus show on the field, not on Resend
JS = dict(file="code.js", parts=["*"], note="Paste clean-up and the Resend countdown need",
          facts="cleans pasted and autofilled codes, keeps the field to digits and counts down Resend")


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-code.js composes the same way; tools/check.py compares the two."""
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
    """What render-code.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
EDGES = [
    dict(id="paste", title="Pasted with spaces, dashes or other digits",
         why="Emails and texts often show codes as 123 456 or 123-456. With maxlength=\"6\" the browser cuts the paste to “123 45”, and people can't see why a correct code fails. Persian and Arabic keyboards type ۴۸۲, Japanese input types full-width digits.",
         rule="Don't set maxlength. code.js removes spaces, dashes and dots, turns Arabic-Indic, Persian and full-width digits into 0–9 and keeps the first 6 characters, with the caret where it was. Strip the same characters on the server.",
         ms=[dict(value="123456")]),
    dict(id="autofill", title="Autofill from a text or an email",
         why="Phones offer a texted code above the keyboard only to a field that asks for it, and with six separate boxes the whole code often lands in the first one.",
         rule="One input with autocomplete=\"one-time-code\" and inputmode=\"numeric\". For the WebOTP API on Android, end the text with a line like “@app.northwind.example #482913”.",
         ms=[dict(SMS, fill="full")]),
    dict(id="one-field", title="One field, even when it looks like boxes",
         why="Six inputs are six tab stops and six unnamed edit fields to a screen reader, Backspace has to jump back between boxes, and a paste needs a script to spread it.",
         rule="Every look here is one input. Segmented looks draw the boxes behind the characters with background gradients and letter-spacing, so typing, paste, autofill and screen readers all see a single value.",
         ms=[dict(fill="partial")]),
    dict(id="backup", title="Backup codes",
         why="People without their phone fall back to saved 8-character codes with letters, which a number pad can't type.",
         rule="Switch to inputmode=\"text\" with autocapitalize=\"characters\" and 8 slots, accept lower case and a dash (7kqm-4xrt), and leave out 0/O and 1/I when you generate the codes. Backup codes aren't sent, so there's no Resend.",
         ms=[dict(backup=True, fill="full", alt_on=True)]),
    dict(id="wrong-code", title="Wrong code, with attempts left",
         why="“Invalid code” alone gets the same code typed again, and people burn their attempts without knowing there's a limit.",
         rule="Say it doesn't match and how many attempts are left. Keep the code visible to compare with the message, select it on focus so typing replaces it, and clear the error as soon as the code changes.",
         ms=[ERROR]),
    dict(id="expired", title="Expired code",
         why="Codes last 5 to 10 minutes. People come back from their inbox to a code that can never work, and “wrong code” makes them doubt what they typed.",
         rule="Say the code has expired, not that it's wrong, put Resend right under the message, and don't count an expired code as a failed attempt.",
         ms=[EXPIRED]),
    dict(id="cooldown", title="Resend countdown",
         why="A new code usually cancels the last one, so tapping Resend three times means the first code to arrive is already dead. Texts also cost money.",
         rule="After a send, Resend waits 30 to 60 seconds with the time in its label. It keeps focus with aria-disabled, so keyboard users find it and hear why, and the countdown isn't a live region, so it isn't read every second.",
         ms=[COUNTDOWN]),
    dict(id="locked", title="Locked after too many attempts",
         why="Rate limits stop guessing, but a greyed-out field with no reason looks broken and sends people to support.",
         rule="Disable the field, say how long the lock lasts in the live region so it's announced, hide Resend, and keep another way in that still works.",
         ms=[LOCKOUT]),
    dict(id="verifying", title="Checking the code",
         why="Between the last character and the server's answer, a field that does nothing gets the code typed again or the page reloaded.",
         rule="Make the field read-only, not disabled, so focus stays in it. Show a spinner and “Checking the code…” in the polite live region, then the result. On failure the field is editable again.",
         ms=[VERIFYING, SUCCESS]),
    dict(id="auto-submit", title="Submitting on the last character",
         why="Submitting by itself saves a tap, but it surprises people who pasted the wrong code or are still checking the digits with a screen reader (WCAG 3.2.2 On Input).",
         rule="code.js fires a codecomplete event and never submits on its own. If you submit on it, say so in the helper text, keep Enter and a Verify button working, and never submit a partial code.",
         ms=[dict(fill="full")]),
    dict(id="sent-to", title="Where the code went",
         why="People with two inboxes or two phones don't know where to look, and a full phone number on a shared screen is a privacy leak.",
         rule="Name the channel and enough of the address to recognise it (•••• ••• 789, or the email they just typed), and give a way back to change it.",
         ms=[dict(SMS, hint="We texted a 6-digit code to •••• ••• 789. Wrong number? Go back to change it.")]),
    dict(id="translation", title="30% longer when translated",
         why="German runs longer: “Erneut senden in 0:42” and the lock message wrap where the English fits on one line.",
         rule="Let the label, message and Resend row wrap, and translate the countdown as a whole phrase with a {t} slot (data-wait), because word order changes between languages.",
         ms=[dict(CONTENT[1]["m"], status="sent", cooldown=42)]),
    dict(id="rtl", title="Right-to-left",
         why="In Arabic and Hebrew the label and links run right to left, but codes are still read and typed left to right.",
         rule="The field carries dir=\"ltr\", so the code keeps its order and the boxes don't reverse, while the label, message and Resend row mirror with the page.",
         ms=[dict(CONTENT[2]["m"], fill="partial")]),
    dict(id="narrow", title="Narrow screens",
         why="Eight 48px boxes need about 380px, more than a 320px phone has, and fixed boxes push the page sideways.",
         rule="Segmented looks size the boxes from the container (cqi units), so 6 or 8 always fit. Digits stay at 16px or more, so iOS doesn't zoom on focus, and the field stays at least 44px tall.",
         ms=[dict(backup=True, fill="full", width=200)]),
    dict(id="forced-colors", title="Windows high contrast",
         why="Forced colours remove background gradients, and the segmented looks draw their boxes with them, so the boxes would vanish.",
         rule="Under forced-colors: active, segmented looks opt out with forced-color-adjust: none and redraw the boxes in CanvasText on Canvas, with a Highlight focus ring. Single fields keep a system border.",
         ms=[dict(fill="partial")]),
]

SPEC = dict(
    use=["Two-step sign-in and new-device checks: a 6-digit code sent by email or text.",
         "Confirming a risky action, like changing the billing email or exporting every record, with an authenticator code.",
         "Recovery with an 8-character backup code when the phone isn't at hand."],
    avoid=[("Passwords and PINs people remember", "a password field with autocomplete=\"current-password\""),
           ("Licence keys, invite tokens and API keys", "a monospace text input that takes the whole pasted value"),
           ("Email sign-in where a link would do", "a sign-in link in the email, with the code as a fallback"),
           ("Quantities and amounts", "a number field with its unit")],
    anatomy=[("Label", "__label", "Required", "Names the code: Verification code, Backup code, Authenticator code."),
             ("Field", "__field", "Required", "One real <input> with autocomplete=\"one-time-code\" and dir=\"ltr\". Segmented looks draw their boxes behind it."),
             ("Status", "__status", "Optional", "A spinner while checking, then a check. Decorative: the message says it in words."),
             ("Message", "__msg", "Required", "Where the code went, replaced by the result. A polite live region, always in the page."),
             ("Resend", "__resend", "Optional", "A real button. Counts down after each send and stays focusable with aria-disabled."),
             ("Other way in", "__alt", "Optional", "A backup code, or a code by email: the way out when the code won't come.")],
    keys=[("Tab / Shift+Tab", "Into the code field, then Resend, then the other way in."),
          ("Typing, ← →, Backspace", "Native editing in one field. Focus never jumps between boxes."),
          ("Paste or autofill", "The whole code lands at once; code.js removes spaces and dashes."),
          ("Enter", "Submits the form, so the code can be sent without the pointer."),
          ("Space or Enter on Resend", "Sends a new code. While it counts down, it does nothing and says how long is left.")],
    sr=[("Empty", "“Verification code, edit text. We emailed a 6-digit code to priya.nair@northwind.example.”"),
        ("Typing", "Characters are echoed as in any text field, and the code is read as one value, not box by box."),
        ("Checking", "“Checking the code…” from the polite live region; the field stays focused and reads as read-only."),
        ("Wrong code", "The message is announced, then the field reads “invalid entry. That code doesn't match. 2 attempts left.”"),
        ("Resend countdown", "“Resend code in 0:42, button, dimmed”: aria-disabled keeps it in the tab order."),
        ("Locked", "The message is announced when it appears; the field is disabled and “Use a backup code” stays available.")],
    responsive=[("Under 480px", "Segmented boxes shrink with the container, so 8 fit on a 320px phone without scrolling."),
                ("Touch", "Digits are 16px or larger, so iOS Safari doesn't zoom on focus, and the 44px looks give a thumb-sized field."),
                ("Phone keyboards", "inputmode=\"numeric\" opens the number pad; backup codes switch to the letter keyboard in capitals."),
                ("Zoom 200%", "The box pitch follows the text size and the container, so the boxes grow with the digits and reflow without sideways scrolling."),
                ("High contrast", "Segmented looks redraw their boxes in system colours (forced-color-adjust: none); the focus ring uses Highlight.")],
    dos=[(dict(ERROR, msg="Invalid code."), "Don't say only “Invalid code”. People type the same code again.",
          ERROR, "Do say it doesn't match and how many attempts are left."),
         (dict(fill="full", status="error"), "Don't call an expired code wrong.",
          EXPIRED, "Do say it expired and put Resend right under it."),
         (dict(status="sent", resend_disabled=True), "Don't disable Resend without saying when it comes back.",
          COUNTDOWN, "Do count down in its label and keep it focusable."),
         (dict(status="locked", locked="Something went wrong."), "Don't lock the field without a reason or a way out.",
          LOCKOUT, "Do say how long, and offer another way in.")],
)
