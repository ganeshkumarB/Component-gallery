"""Password strength, covered end to end: one anatomy (a labelled new-password field with a Show / Hide button, a
segmented meter with its level in words, and a checklist of rules that tick off as they are met), six looks, two rule
sets, every state and the edge cases real sign-up and reset screens hit. Rendered by render() here and, in the
browser, by src/assets/js/render-password.js (a line-for-line port; tools/check.py compares the two).

Anatomy:  <div class="pw-{look}" [dir] [lang] data-ug="password" data-levels="Weak|Fair|Strong">
            <label __label for>New password</label>
            [<p __hint id>Three or four unrelated words are long and easy to remember.</p>]
            <div __control>
              <input __field type="password" autocomplete="new-password" minlength required aria-describedby="err hint rules" data-error>
              [<button __toggle type="button" aria-controls data-show data-hide> <span __verb>Show</span><span __sr> password</span> </button>]
            </div>
            [<div __strength [data-level="weak|fair|strong"]>
               <div __meter aria-hidden="true"> <span __seg [data-on]> × one per rule </div>
               <p __level data-text> <span __cap>Strength:</span><span __word>Fair</span><span __count>2 of 3 rules met</span> </p>
             </div>]
            <p __err id [hidden]> icon <span>Choose a stronger password. Still needed: …</span> </p>
            [<p __caps hidden> icon <span>Caps Lock is on.</span> </p>]
            <p __space hidden> icon <span>This password starts or ends with a space. …</span> </p>
            <ul __rules id data-met-text data-unmet-text data-sep>
              <li __rule data-rule="length|mix|common" [data-min] [data-state="met|unmet"]>
                <span __mark aria-hidden="true"> <span __text>At least 12 characters</span> <span __sr>, met</span> </li> …
            </ul>
            [<label __label for>Confirm password</label> <div __control><input __confirm aria-describedby></div>
             <p __match id data-match data-mismatch [data-state]><span></span></p>]
            <p __live role="status" data-text data-need>      password.js says the level here, once typing settles
          </div>
The level is not a guess at how hard the password is to crack: it only counts the listed rules. All met is Strong,
one short is Fair, anything less is Weak. There is no scoring library and no entropy maths, here or in password.js.
Without the script the field, its hint and the rules (plain help text, linked with aria-describedby) are the whole
component; the look's CSS keeps the meter, the marks and the Show button out of the page until data-ug-ready.
The Show / Hide button changes its name ("Show password" / "Hide password") instead of carrying aria-pressed: the
visible word and the accessible name always agree, and a pressed "Show" would read ambiguously.
"""
import html as _h
import re as _re

SVG = '<svg aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {"alert": '<circle cx="12" cy="12" r="9"/><path d="M12 8v4M12 16h.01"/>',
         "caps": '<path d="M12 4 4.5 12H9v4h6v-4h4.5z"/><path d="M9 20h6"/>',
         "info": '<circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 8h.01"/>'}


def icon(name, size=14):
    return SVG.replace("{s}", str(size)).replace("{p}", ICONS[name])


# ------------------------------------------------------------------ the rules (the same three kinds password.js reads)
# A short list, kept in step with COMMON in password.js. It is a floor, not a breach check: say so in the docs.
COMMON = ["password", "password1", "password12", "password123", "password1234", "password12345", "passwordpassword",
          "passw0rd", "p@ssw0rd", "123456", "1234567", "12345678", "123456789", "1234567890", "123456789012",
          "111111", "000000", "qwerty", "qwerty123", "qwertyuiop", "qwertyuiop123", "abc123", "abcd1234", "letmein",
          "welcome", "welcome1", "welcome123", "iloveyou", "admin", "admin123", "changeme", "changeme123", "monkey",
          "dragon", "football", "sunshine", "princess", "trustno1", "correct horse battery staple"]
RULESETS = {"standard": [["length", 12], ["mix", 0], ["common", 0]],
            "phrase": [["length", 20], ["common", 0]]}


def met(kind, arg, v):
    if kind == "length":
        return len(v) >= arg                       # characters, not bytes: an emoji or an accented letter counts once
    if kind == "mix":
        return any(ch.isalpha() for ch in v) and any(ch.isdecimal() for ch in v)
    return v.strip().lower() not in COMMON         # "common"


def level(n, total):
    """0 Weak, 1 Fair, 2 Strong: only from how many of the listed rules are met."""
    return 2 if n == total else 1 if n and n == total - 1 else 0


# ------------------------------------------------------------------ looks (the skin over the anatomy)
# vars: the look's sizes (field height, radius, segment and mark shapes). rules: its own CSS, {c} = the look.
FOCUS = "outline: 2px solid var(--_fc); outline-offset: 2px;"
_HAS_F = ".{c}__control:has(.{c}__field:focus-visible), .{c}__control:has(.{c}__confirm:focus-visible)"
LOOKS = [
    dict(id="outline", name="Outline", family="Outline", vars="", rules=[
        ".{c}__control { border: 1px solid var(--muted, #666e7b); background: var(--bg, #fff); box-shadow: 0 1px 2px rgba(16, 24, 40, .04); }",
        ".{c}__control:hover { border-color: var(--fg, #111318); }",
        _HAS_F + " { border-color: var(--accent, #2f62e8); " + FOCUS + " }"],
     note="The reference: an outlined field with Show as its end segment, three bars under it and a checklist whose rings fill with a tick. Use it wherever a new password is set."),
    dict(id="soft", name="Soft card", family="Filled", vars="--_r: 12px; --_sh: 6px; --_ms: 18px;", rules=[
        ".{c}__control { border: 1px solid transparent; border-bottom-color: var(--muted, #666e7b); background: var(--bg-2, #f4f5f7); }",
        ".{c}__control:hover { border-bottom-color: var(--fg, #111318); }",
        _HAS_F + " { border-color: var(--accent, #2f62e8); background: var(--bg, #fff); " + FOCUS + " }",
        ".{c}__toggle { border-inline-start-color: transparent; }",
        ".{c}[data-ug-ready] .{c}__rules { gap: calc(6px * var(--_k)); padding: calc(14px * var(--_k)) 16px; border: 1px solid var(--line, #e5e7eb); border-radius: 14px; background: var(--bg-2, #f4f5f7); }"],
     note="A filled field with the rules on a quiet card and thicker bars, for onboarding and settings pages with room. The field keeps a --muted baseline so its edge passes 3:1."),
    dict(id="underline", name="Underline", family="Editorial", vars="--_r: 0px; --_sh: 2px; --_sr: 0px; --_sg: 2px; --_ms: 14px;", rules=[
        ".{c} { gap: calc(8px * var(--_k)); }",
        ".{c}__control { padding-inline-start: 0; border-bottom: 1px solid var(--muted, #666e7b); }",
        ".{c}__control:hover { border-bottom-color: var(--fg, #111318); }",
        _HAS_F + " { border-bottom-color: var(--accent, #2f62e8); " + FOCUS + " }",
        ".{c}__toggle { border-inline-start: 0; text-decoration: underline; text-underline-offset: 3px; }",
        '.{c}__control:has(.{c}__field[aria-invalid="true"]), .{c}__control:has(.{c}__confirm[aria-invalid="true"]) { box-shadow: 0 1px 0 var(--danger, #b42318); }',
        ".{c}__strength { margin-block-start: calc(-8px * var(--_k)); }",
        '.{c}__rule[data-state="met"] .{c}__mark { border-color: transparent; background: transparent; }',
        '.{c}__rule[data-state="met"] .{c}__mark::after { width: 10px; height: 6px; border-color: var(--success, #067647); }'],
     note="One line, with the meter drawn on the field's own underline and bare ticks in the checklist. For editorial sign-up pages and forms that should stay quiet."),
    dict(id="chips", name="Rule chips", family="Rounded", vars="--_h: 48px; --_r: 999px; --_sh: 10px; --_sf: 0 0 10px; --_sg: 6px;", rules=[
        ".{c}__control { padding-inline-start: 18px; border: 1px solid var(--muted, #666e7b); background: var(--bg, #fff); }",
        ".{c}__control:hover { border-color: var(--fg, #111318); }",
        _HAS_F + " { border-color: var(--accent, #2f62e8); " + FOCUS + " }",
        ".{c}__toggle { padding-inline: 14px 18px; }",
        ".{c}__strength { grid-template-columns: auto minmax(0, 1fr); align-items: center; gap: 8px; }",
        ".{c}[data-ug-ready] .{c}__rules { display: flex; flex-wrap: wrap; gap: 6px; }",
        ".{c}[data-ug-ready] .{c}__rule { align-items: center; gap: 6px; min-height: 28px; padding-inline: 8px 12px; border: 1px solid var(--muted, #666e7b); border-radius: 999px; }",
        '.{c}[data-ug-ready] .{c}__rule[data-state="met"] { border-color: var(--success, #067647); background: color-mix(in srgb, var(--success, #067647) 10%, var(--bg, #fff)); color: var(--fg, #111318); }',
        ".{c}__mark { margin-top: 0; }"],
     note="A 48px pill with a 46px Show button, dots for the meter and the rules as chips that fill in as they are met. A touch-first field for consumer sign-up."),
    dict(id="console", name="Console", family="Dense", vars="--_h: 36px; --_r: 6px; --_sh: 10px; --_sf: 0 0 10px; --_sr: 1px; --_sg: 3px; --_ms: 14px; --_mr: 2px;", rules=[
        ".{c} { gap: calc(5px * var(--_k)); font-size: 13px; }",
        ".{c}__control { padding-inline-start: 10px; border: 1px solid var(--muted, #666e7b); background: var(--bg, #fff); }",
        ".{c}__control:hover { border-color: var(--fg, #111318); }",
        _HAS_F + " { border-color: var(--accent, #2f62e8); " + FOCUS + " }",
        ".{c}__field, .{c}__confirm, .{c}__toggle, .{c}__level { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; }",
        ".{c}__strength { grid-template-columns: auto minmax(0, 1fr); align-items: center; gap: 8px; }",
        ".{c}__word { text-transform: uppercase; letter-spacing: .04em; }",
        ".{c}__rules { gap: 2px; font-size: 12px; line-height: 18px; }",
        ".{c}__mark { margin-top: 2px; }"],
     note="A 36px field with a monospace value, square blocks beside the level and square ticks, for admin consoles and developer tools where forms are dense."),
    dict(id="brutalist", name="Brutalist", family="Playful", vars="--_r: 0px; --_sh: 10px; --_sr: 0px; --_sg: 4px; --_ms: 18px; --_mr: 0px;", rules=[
        ".{c} { gap: calc(8px * var(--_k)); }",
        ".{c}__control { border: 2px solid var(--fg, #111318); background: var(--bg, #fff); box-shadow: 3px 3px 0 var(--fg, #111318); }",
        ".{c}__control:hover { box-shadow: 4px 4px 0 var(--fg, #111318); }",
        _HAS_F + " { " + FOCUS + " }",
        ".{c}__toggle { border-inline-start: 2px solid var(--fg, #111318); background: color-mix(in srgb, var(--bg, #ffffff) 80%, #ffcd05); font-family: ui-monospace, monospace; text-transform: uppercase; }",
        ".{c}__toggle:hover { background: color-mix(in srgb, var(--bg, #ffffff) 60%, #ffcd05); }",
        ".{c}__seg { box-shadow: inset 0 0 0 2px var(--fg, #111318); }",
        ".{c}__seg[data-on] { box-shadow: inset 0 0 0 2px var(--fg, #111318); }",
        ".{c}__mark { border: 2px solid var(--fg, #111318); }",
        '.{c}__rule[data-state="met"] .{c}__mark { border-color: var(--fg, #111318); }',
        ".{c}__word { border-radius: 0; box-shadow: inset 0 0 0 1.5px var(--fg, #111318); font-family: ui-monospace, monospace; text-transform: uppercase; }"],
     note="Hard edges, a hard shadow and framed blocks that fill in, on a warm Show button that follows the page's theme. For internal tools with a personality."),
]
FAMILIES = ["Outline", "Filled", "Dense", "Editorial", "Rounded", "Playful"]


def look_css(L):
    c = f"pw-{L['id']}"
    note = f".{c}__err, .{c}__caps, .{c}__space, .{c}__match"
    off = f".{c}:not([data-ug-ready])"
    lines = [
        f".{c} {{ --_k: var(--density, 1); --_h: 40px; --_r: 10px; --_sh: 4px; --_sf: 1; --_sr: 999px; --_sg: 4px; --_ms: 16px; --_mr: 50%; --_fc: var(--accent, #2f62e8); --_lv: var(--muted, #666e7b); {L['vars']} "
        f"position: relative; display: grid; gap: calc(6px * var(--_k)); box-sizing: border-box; width: 300px; max-width: 100%; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}",
        f".{c}__label {{ font-size: 13px; font-weight: 500; line-height: 18px; overflow-wrap: anywhere; }}",
        f".{c}__hint {{ margin: 0; color: var(--muted, #666e7b); font-size: 12px; line-height: 16px; overflow-wrap: anywhere; }}",
        f".{c}__control {{ display: flex; align-items: center; box-sizing: border-box; min-height: calc(var(--_h) * var(--_k)); padding-inline-start: 14px; border-radius: var(--_r); transition: border-color .15s, background-color .15s, box-shadow .15s; }}",
        # the field: no length cap, paste allowed, and its text never styled away
        f".{c}__field, .{c}__confirm {{ flex: 1; box-sizing: border-box; width: 100%; min-width: 0; height: calc((var(--_h) - 4px) * var(--_k)); margin: 0; padding: 0; padding-inline-end: 8px; border: 0; background: transparent; color: inherit; font: inherit; }}",
        f".{c}__field:focus-visible, .{c}__confirm:focus-visible {{ outline: none; }}",
        # Show / Hide: the field's end segment, a real button that keeps its place
        f".{c}__toggle {{ flex: none; align-self: stretch; display: inline-flex; align-items: center; justify-content: center; box-sizing: border-box; min-width: 58px; min-height: 36px; margin: 0; padding: 0 12px; border: 0; border-inline-start: 1px solid var(--line, #e5e7eb); border-start-end-radius: var(--_r); border-end-end-radius: var(--_r); background: transparent; color: inherit; font: inherit; font-size: 13px; font-weight: 600; white-space: nowrap; cursor: pointer; transition: background-color .15s; }}",
        f".{c}__toggle:hover {{ background: var(--bg-2, #f4f5f7); }}",
        f".{c}__toggle:active {{ background: var(--line, #e5e7eb); }}",
        f".{c}__toggle:focus-visible {{ outline: 2px solid var(--_fc); outline-offset: -3px; }}",
        f".{c}__toggle:disabled {{ cursor: not-allowed; }}",
        # the meter: one segment per rule, filled or hollow (never colour alone), and the level in words beside it
        f".{c}__strength {{ display: grid; gap: 4px; }}",
        f".{c}__meter {{ display: flex; gap: var(--_sg); }}",
        f".{c}__seg {{ flex: var(--_sf); box-sizing: border-box; height: var(--_sh); border-radius: var(--_sr); box-shadow: inset 0 0 0 1px var(--muted, #666e7b); transition: background-color .2s; }}",
        f".{c}__seg[data-on] {{ background: var(--_lv); box-shadow: none; }}",
        f'.{c}__strength[data-level="weak"] {{ --_lv: var(--danger, #b42318); }}',
        f'.{c}__strength[data-level="fair"] {{ --_lv: var(--warning, #b54708); }}',
        f'.{c}__strength[data-level="strong"] {{ --_lv: var(--success, #067647); }}',
        f".{c}__level {{ display: flex; flex-wrap: wrap; gap: 0 6px; margin: 0; color: var(--muted, #666e7b); font-size: 12px; line-height: 16px; overflow-wrap: anywhere; }}",
        # the level word is a tinted pill in its own tone: a 12% wash behind text mixed from the tone and the page ink
        f".{c}__word {{ padding: 0 8px; border-radius: 999px; background: color-mix(in srgb, var(--_lv) 12%, transparent); color: color-mix(in srgb, var(--_lv) 58%, var(--fg, #111318)); font-weight: 600; }}",
        f".{c}__word:empty {{ display: none; }}",
        # notices: the error (names what is still needed), Caps Lock, a space at either end, the confirm field's match
        f"{note} {{ display: flex; gap: 6px; margin: 0; font-size: 12px; line-height: 16px; overflow-wrap: anywhere; }}",
        f".{c}__err svg, .{c}__caps svg, .{c}__space svg {{ flex: none; margin-top: 1px; }}",
        f".{c}__space, .{c}__match {{ color: var(--muted, #666e7b); }}",
        f'.{c}__err, .{c}__match[data-state="mismatch"] {{ color: var(--danger, #b42318); font-weight: 500; }}',
        f".{c}__err[hidden], .{c}__caps[hidden], .{c}__space[hidden], .{c}__match:not([data-state]) {{ display: none; }}",
        f'.{c}__control:has(.{c}__field[aria-invalid="true"]), .{c}__control:has(.{c}__confirm[aria-invalid="true"]) {{ border-color: var(--danger, #b42318); box-shadow: inset 0 0 0 1px var(--danger, #b42318); }}',
        # the checklist: what is still to do stays in the main ink, what is met steps back with a tick
        f".{c}__rules {{ display: grid; gap: calc(4px * var(--_k)); margin: 0; padding: 0; list-style: none; font-size: 13px; line-height: 18px; }}",
        f".{c}__rule {{ position: relative; display: flex; align-items: flex-start; gap: 8px; overflow-wrap: anywhere; }}",
        f'.{c}__rule[data-state="met"] {{ color: var(--muted, #666e7b); }}',
        f".{c}__mark {{ flex: none; display: grid; place-items: center; box-sizing: border-box; width: var(--_ms); height: var(--_ms); margin-top: 1px; border: 1.5px solid var(--muted, #666e7b); border-radius: var(--_mr); transition: background-color .15s, border-color .15s; }}",
        f'.{c}__rule[data-state="met"] .{c}__mark {{ border-color: var(--success, #067647); background: var(--success, #067647); }}',
        f'.{c}__rule[data-state="met"] .{c}__mark::after {{ content: ""; box-sizing: border-box; width: 8px; height: 5px; margin-top: -2px; border: solid var(--bg, #fff); border-width: 0 0 2px 2px; rotate: -45deg; }}',
        # without password.js: a plain field with its rules as help text
        f"{off} .{c}__toggle, {off} .{c}__strength, {off} .{c}__mark {{ display: none; }}",
        f"{off} .{c}__control {{ padding-inline-end: 12px; }}",
        f"{off} .{c}__rules {{ padding-inline-start: 18px; list-style: disc; color: var(--muted, #666e7b); }}",
        f"{off} .{c}__rule {{ display: list-item; }}",
        # disabled: the field, the button and the rules step back together
        f".{c}:has(.{c}__field:disabled) {{ color: var(--muted, #666e7b); }}",
        f".{c}:has(.{c}__field:disabled) .{c}__control {{ border-color: color-mix(in srgb, var(--muted, #666e7b) 45%, transparent); background: var(--bg-2, #f4f5f7); box-shadow: none; cursor: not-allowed; }}",
        f".{c}:has(.{c}__field:disabled) .{c}__strength {{ display: none; }}",
        f".{c}__sr, .{c}__live {{ position: absolute; width: 1px; height: 1px; margin: 0; padding: 0; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }}",
        f".{c}__live {{ inset-block-start: 0; inset-inline-start: 0; }}",
    ]
    lines += [x.replace("{c}", c) for x in L["rules"]]
    lines += [
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__control, .{c}__toggle, .{c}__seg, .{c}__mark {{ transition: none; }} }}",
        # forced colours: filled segments and ticks are solid system colours, hollow ones keep a CanvasText edge
        f"@media (forced-colors: active) {{ .{c}__control {{ border: 1px solid CanvasText; box-shadow: none; }} .{c}__word {{ border: 1px solid CanvasText; }} .{c}__seg {{ border: 1px solid CanvasText; box-shadow: none; }} .{c}__seg[data-on] {{ forced-color-adjust: none; background: CanvasText; }} "
        f'.{c}__rule[data-state="met"] .{c}__mark {{ forced-color-adjust: none; border-color: Highlight; background: Highlight; }} .{c}__rule[data-state="met"] .{c}__mark::after {{ border-color: HighlightText; }} '
        f'.{c}__control:has(.{c}__field[aria-invalid="true"]), .{c}__control:has(.{c}__confirm[aria-invalid="true"]) {{ border-width: 2px; }} '
        f".{c}__control:has(.{c}__field:focus-visible), .{c}__control:has(.{c}__confirm:focus-visible), .{c}__toggle:focus-visible {{ outline-color: Highlight; }} }}",
    ]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
BASE = dict(
    label="New password",
    hints=dict(standard="Three or four unrelated words are long and easy to remember.",
               phrase="Use four or more unrelated words. Spaces are fine."),
    hint=None,                                     # a hint for this field only (the disabled reason, a translation)
    show="Show", hide="Hide", toggle_sr=" password", shown_text="Password shown.", hidden_text="Password hidden.",
    rule_texts=dict(length="At least {n} characters", mix="A letter and a number", common="Not a common password"),
    met_text=", met", unmet_text=", not met yet", sep="; ",
    strength_label="Strength:", levels=["Weak", "Fair", "Strong"], count_text="{n} of {total} rules met",
    live_text="{level} password. {n} of {total} rules met.", need_text="Still needed: {rules}.",
    error_text="Choose a stronger password. Still needed: {rules}.",
    caps_text="Caps Lock is on.", space_text="This password starts or ends with a space. It is kept exactly as typed.",
    confirm_label="Confirm password", match_text="Both passwords match.", mismatch_text="The two passwords don't match yet.",
    ruleset="standard", value="", confirm_value=None, shown=False, error=False, caps=False, confirm_error=False,
    show_hint=True, show_meter=True, show_toggle=True, show_caps=True, show_confirm=False,
)


def esc(s):
    return _h.escape(str(s))


def render(look, m, uid="new-password"):
    """HTML for one look in one state. m is BASE updated with the content, the rule set, the state and the parts."""
    m = {**BASE, **m}
    c = f"pw-{look['id']}"
    off, nojs, shown = bool(m.get("disabled")), bool(m.get("nojs")), bool(m.get("shown"))
    v = m.get("value") or ""
    rules = RULESETS[m.get("ruleset") or "standard"]
    texts = [m["rule_texts"][k].replace("{n}", str(a)) for k, a in rules]
    rated = bool(v) and not nojs                   # without the script the rules are help text, with no state
    oks = [rated and met(k, a, v) for k, a in rules]
    n, total = sum(oks), len(rules)
    lv = level(n, total) if rated else -1
    unmet = [t for t, ok in zip(texts, oks) if not ok]
    err = m["error_text"].replace("{rules}", m["sep"].join(unmet)) if m.get("error") and rated and unmet else ""
    hint = (m["hint"] if m.get("hint") is not None else m["hints"][m.get("ruleset") or "standard"]) if m.get("show_hint") else ""
    kind = "text" if shown else "password"
    dis = " disabled" if off else ""
    attrs = [f'class="{c}"']
    if m.get("lang"):
        attrs.append(f'lang="{m["lang"]}"')
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    if not nojs:
        attrs.append('data-ug="password"')
    attrs.append(f'data-levels="{esc("|".join(m["levels"]))}"')
    out = [f'<div {" ".join(attrs)}>',
           f'  <label class="{c}__label" for="{uid}">{esc(m["label"])}</label>']
    if hint:
        out.append(f'  <p class="{c}__hint" id="{uid}-hint">{esc(hint)}</p>')
    f = [f'class="{c}__field"', f'id="{uid}"', 'name="new-password"', f'type="{kind}"']
    if v:
        f.append(f'value="{esc(v)}"')
    f.append('autocomplete="new-password"')
    f += [f'minlength="{a}"' for k, a in rules if k == "length"]
    f += ['required', 'spellcheck="false"', 'autocapitalize="none"',
          f'aria-describedby="{uid}-err{" " + uid + "-hint" if hint else ""} {uid}-rules"', f'data-error="{esc(m["error_text"])}"']
    if err:
        f.append('aria-invalid="true"')
    if off:
        f.append("disabled")
    out.append(f'  <div class="{c}__control">')
    out.append(f'    <input {" ".join(f)}>')
    if m.get("show_toggle"):
        out.append(f'    <button class="{c}__toggle" type="button" aria-controls="{uid}" data-show="{esc(m["show"])}" data-hide="{esc(m["hide"])}" '
                   f'data-shown-text="{esc(m["shown_text"])}" data-hidden-text="{esc(m["hidden_text"])}"{dis}>'
                   f'<span class="{c}__verb">{esc(m["hide"] if shown else m["show"])}</span><span class="{c}__sr">{esc(m["toggle_sr"])}</span></button>')
    out.append("  </div>")
    if m.get("show_meter"):
        segs = "".join(f'<span class="{c}__seg"{" data-on" if i < n else ""}></span>' for i in range(total))
        word = m["levels"][lv] if lv >= 0 else ""
        count = m["count_text"].replace("{n}", str(n)).replace("{total}", str(total))
        out += [f'  <div class="{c}__strength"' + (f' data-level="{("weak", "fair", "strong")[lv]}"' if lv >= 0 else "") + ">",
                f'    <div class="{c}__meter" aria-hidden="true">{segs}</div>',
                f'    <p class="{c}__level" data-text="{esc(m["count_text"])}"><span class="{c}__cap">{esc(m["strength_label"])}</span>'
                f'<span class="{c}__word">{esc(word)}</span><span class="{c}__count">{esc(count)}</span></p>',
                "  </div>"]
    out.append(f'  <p class="{c}__err" id="{uid}-err"{"" if err else " hidden"}>{icon("alert")}<span>{esc(err)}</span></p>')
    if m.get("show_caps"):
        out.append(f'  <p class="{c}__caps"{"" if m.get("caps") and not nojs else " hidden"}>{icon("caps")}<span>{esc(m["caps_text"])}</span></p>')
    out.append(f'  <p class="{c}__space"{"" if rated and v != v.strip() else " hidden"}>{icon("info")}<span>{esc(m["space_text"])}</span></p>')
    out.append(f'  <ul class="{c}__rules" id="{uid}-rules" data-met-text="{esc(m["met_text"])}" data-unmet-text="{esc(m["unmet_text"])}" data-sep="{esc(m["sep"])}">')
    for (k, a), t, ok in zip(rules, texts, oks):
        state = f' data-state="{"met" if ok else "unmet"}"' if rated else ""
        said = (m["met_text"] if ok else m["unmet_text"]) if rated else ""
        out.append(f'    <li class="{c}__rule" data-rule="{k}"' + (f' data-min="{a}"' if k == "length" else "") + state + ">"
                   f'<span class="{c}__mark" aria-hidden="true"></span><span class="{c}__text">{esc(t)}</span><span class="{c}__sr">{esc(said)}</span></li>')
    out.append("  </ul>")
    if m.get("show_confirm"):
        cv = m["confirm_value"] if m.get("confirm_value") is not None else v
        same = bool(cv) and cv == v
        bad = bool(cv) and not same and bool(m.get("confirm_error")) and not nojs
        g = [f'class="{c}__confirm"', f'id="{uid}-confirm"', 'name="confirm-password"', f'type="{kind}"']
        if cv:
            g.append(f'value="{esc(cv)}"')
        g += ['autocomplete="new-password"', 'spellcheck="false"', 'autocapitalize="none"', f'aria-describedby="{uid}-match"']
        if bad:
            g.append('aria-invalid="true"')
        if off:
            g.append("disabled")
        state = "match" if same and not nojs else "mismatch" if bad else ""
        out += [f'  <label class="{c}__label" for="{uid}-confirm">{esc(m["confirm_label"])}</label>',
                f'  <div class="{c}__control">',
                f'    <input {" ".join(g)}>',
                "  </div>",
                f'  <p class="{c}__match" id="{uid}-match" data-match="{esc(m["match_text"])}" data-mismatch="{esc(m["mismatch_text"])}"'
                + (f' data-state="{state}"' if state else "") + f'><span>{esc(m["match_text"] if state == "match" else m["mismatch_text"] if state else "")}</span></p>']
    out.append(f'  <p class="{c}__live" role="status" data-text="{esc(m["live_text"])}" data-need="{esc(m["need_text"])}"></p>')
    out.append("</div>")
    return "\n".join(out)


def named(html):
    """Every field has a label pointing at it, and every button has text of its own."""
    fors = set(_re.findall(r'\sfor="([^"]+)"', html))
    for tag in _re.findall(r"<input [^>]*>", html):
        if "aria-label=" not in tag and not any(f'id="{f}"' in tag for f in fors):
            return False
    return all(_re.search(r"__verb\">[^<\s]", b) for b in _re.findall(r"<button [^>]*>.*?</button>", html, flags=_re.S))


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = (":disabled", 'aria-invalid="true"', '[data-state="met"]', '[data-state="mismatch"]', "[data-on]", 'data-level="weak"',
                'data-level="fair"', 'data-level="strong"', "[hidden]", "[data-ug-ready]", "focus-visible", ":hover", ":active",
                "prefers-reduced-motion", "forced-colors", "forced-color-adjust: none")

# ------------------------------------------------------------------ the Inspector
WEAK, FAIR, STRONG = "password1", "harbour-lamp", "harbour-lamp-42"
PHRASE = "maple orbit candle river"
STATES = [
    dict(id="default", name="Default", m=dict()),
    dict(id="hover", name="Hover", m=dict(), force="hover"),
    dict(id="focus", name="Focus", m=dict(), force="focus"),
    dict(id="weak", name="Weak", m=dict(value=WEAK)),
    dict(id="fair", name="Fair", m=dict(value=FAIR)),
    dict(id="strong", name="Strong", m=dict(value=STRONG)),
    dict(id="shown", name="Shown", m=dict(value=STRONG, shown=True)),
    dict(id="error", name="Error", m=dict(value=WEAK, error=True)),
    dict(id="disabled", name="Disabled", m=dict(disabled=True, hint="Managed by single sign-on. Ask an admin to change it.")),
]
PARITY_STATES = ("default", "fair", "shown", "error")

CONTENT = [
    dict(id="long", name="Long text", m=dict(
        label="New password for the Northwind customer portal and its mobile apps",
        hint="Three or four unrelated words are long and easy to remember. Your password manager can also suggest one and save it for you.",
        rule_texts=dict(length="At least {n} characters, counting spaces and symbols", mix="At least one letter and at least one number",
                        common="Not a password that many people use, such as password1 or qwerty123"))),
    dict(id="translated", name="Translated (+30%)", m=dict(
        lang="de", label="Neues Passwort", hints=dict(standard="Drei oder vier zusammenhanglose Wörter sind lang und leicht zu merken.",
                                                     phrase="Verwenden Sie vier oder mehr zusammenhanglose Wörter. Leerzeichen sind erlaubt."),
        show="Anzeigen", hide="Verbergen", toggle_sr=" (Passwort)", shown_text="Passwort wird angezeigt.", hidden_text="Passwort ist verborgen.",
        rule_texts=dict(length="Mindestens {n} Zeichen", mix="Ein Buchstabe und eine Zahl", common="Kein häufig verwendetes Passwort"),
        met_text=", erfüllt", unmet_text=", noch nicht erfüllt",
        strength_label="Stärke:", levels=["Schwach", "Mittel", "Stark"], count_text="{n} von {total} Regeln erfüllt",
        live_text="Passwort: {level}. {n} von {total} Regeln erfüllt.", need_text="Es fehlt noch: {rules}.",
        error_text="Wählen Sie ein stärkeres Passwort. Es fehlt noch: {rules}.",
        caps_text="Die Feststelltaste ist aktiv.", space_text="Dieses Passwort beginnt oder endet mit einem Leerzeichen. Es wird genau so gespeichert.",
        confirm_label="Passwort bestätigen", match_text="Beide Passwörter stimmen überein.", mismatch_text="Die beiden Passwörter stimmen noch nicht überein.")),
    dict(id="rtl", name="Right to left", m=dict(
        lang="ar", dir="rtl", label="كلمة المرور الجديدة", hints=dict(standard="ثلاث أو أربع كلمات غير مترابطة تكون طويلة وسهلة التذكّر.",
                                                                    phrase="استخدم أربع كلمات غير مترابطة أو أكثر. المسافات مسموحة."),
        show="إظهار", hide="إخفاء", toggle_sr=" كلمة المرور", shown_text="كلمة المرور ظاهرة.", hidden_text="كلمة المرور مخفية.",
        rule_texts=dict(length="{n} حرفًا على الأقل", mix="حرف واحد ورقم واحد", common="ليست كلمة مرور شائعة"),
        met_text="، مستوفى", unmet_text="، غير مستوفى بعد", sep="؛ ",
        strength_label="القوة:", levels=["ضعيفة", "متوسطة", "قوية"], count_text="{n} من {total} شروط مستوفاة",
        live_text="كلمة المرور {level}. {n} من {total} شروط مستوفاة.", need_text="ما زال مطلوبًا: {rules}.",
        error_text="اختر كلمة مرور أقوى. ما زال مطلوبًا: {rules}.",
        caps_text="مفتاح Caps Lock مفعّل.", space_text="تبدأ كلمة المرور أو تنتهي بمسافة. ستُحفظ كما كُتبت تمامًا.",
        confirm_label="تأكيد كلمة المرور", match_text="كلمتا المرور متطابقتان.", mismatch_text="كلمتا المرور غير متطابقتين بعد.")),
]

CONTROLS = [
    dict(id="rules", name="Rules", default="standard", options=[
        dict(id="standard", name="Standard (3 rules)", m={}),
        dict(id="phrase", name="Passphrase (2 rules)", m=dict(ruleset="phrase"))]),
]

PARTS = [
    dict(id="hint", name="Hint", on=True, m=dict(show_hint=True), off=dict(show_hint=False)),
    dict(id="meter", name="Strength meter", on=True, js=True, m=dict(show_meter=True), off=dict(show_meter=False)),
    dict(id="toggle", name="Show / Hide button", on=True, js=True, m=dict(show_toggle=True), off=dict(show_toggle=False)),
    dict(id="caps", name="Caps Lock hint", on=True, js=True, m=dict(show_caps=True), off=dict(show_caps=False)),
    dict(id="confirm", name="Confirm field", m=dict(show_confirm=True), off=dict(show_confirm=False)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Label, field and rules", "the field works without the script")
WIDTH_LABEL = "Container width"
ANATOMY_DEMO = dict(value=FAIR)
ANATOMY_BOX = "__control"
ANATOMY_SIDES = {"__label": "left", "__hint": "right", "__field": "left", "__toggle": "right", "__meter": "left",
                 "__level": "right", "__rules": "left", "__mark": "left"}
ANATOMY_PICK = {}
INLINE = True  # the field sizes to its content: centre it on the canvas
FORCE_FIRST = ("__control", "__control", ":first-of-type")   # hover and focus show on the password field's box only
JS = dict(file="password.js", parts=["*"], required=True, note="The live meter, the ticking checklist, Show / Hide and the Caps Lock hint need",
          facts="ticks the rules as they are met, fills the meter, names the level once typing settles, shows and hides the password and warns about Caps Lock")


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the rule set, then state, then the parts switched on.
    The page's render-password.js composes the same way; tools/check.py compares the two."""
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
    """What render-password.js needs to render exactly as render() does."""
    return dict(base=BASE, rulesets=RULESETS, common=COMMON, icons={k: icon(k) for k in ICONS},
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
EDGES = [
    dict(id="rules-checklist", title="Rules, not a score", why="A bar that says “Weak” without saying why leaves people guessing, and a score from a library can't be explained to them or to an auditor.",
         rule="Every requirement is a line of text that is in the page before anything is typed. password.js ticks each one as it is met; the level only counts them: all met is Strong, one short is Fair, anything less is Weak. No scoring library, no entropy maths.",
         ms=[dict(value=FAIR)]),
    dict(id="announce", title="Announced once typing settles", why="A live region that speaks on every key reads “Weak, Weak, Fair, Fair” over the screen reader's own echo of each character.",
         rule="The level and what is still needed go to one polite role=\"status\" line a second after the last key, and only when they changed: “Fair password. 2 of 3 rules met. Still needed: A letter and a number.” The meter itself is hidden from screen readers; the checklist is the field's description.",
         ms=[dict(value=FAIR)]),
    dict(id="not-colour", title="Never colour alone", why="Red, amber and green bars look the same to many people, and a green tick next to a grey ring can be told apart only by colour in some themes.",
         rule="The level is a word beside the meter and a count (“1 of 3 rules met”); segments are filled or hollow; a met rule has a tick in a filled mark, an unmet one an empty ring, and each carries hidden text (“, met”, “, not met yet”).",
         ms=[dict(value=WEAK), dict(value=STRONG)]),
    dict(id="show-hide", title="Show and Hide", why="Masked typing causes mistakes people can't see, most of all on phones and with long passphrases.",
         rule="Show is a real button at the field's end. It swaps the field between type=\"password\" and type=\"text\", changes its own name to “Hide password”, says “Password shown.” in the status line and keeps focus where it was. The field is masked again when the form is submitted.",
         ms=[dict(value=STRONG, shown=True)]),
    dict(id="paste", title="Paste is never blocked", why="Blocking paste breaks password managers and pushes people to shorter passwords they can type. Pasted text often carries a space at one end.",
         rule="Nothing listens for paste, and the value is never trimmed or changed. If it starts or ends with a space, a line says so and says it will be kept exactly as typed, so the person can remove it or keep it knowingly.",
         ms=[dict(value=" " + STRONG, shown=True)]),
    dict(id="password-manager", title="Password managers", why="A manager can only offer to create and save a password when it can tell this is a new-password field for a known account.",
         rule="The field carries autocomplete=\"new-password\" and a name, and stays one input: no characters split across boxes, no re-typing of selected characters. A filled-in suggestion is rated like typing. Keep a username or email field (autocomplete=\"username\") in the same form, even if it is read-only.",
         ms=[dict(value=STRONG)]),
    dict(id="long-password", title="Long passwords", why="Managers create 20 to 64 character passwords; a silent maxlength cuts them and the saved password then never matches.",
         rule="There is no maxlength. If the server has a limit, make it 64 characters or more, state it as a rule and reject longer values with a message: never cut them. The field scrolls; Show lets people check the whole value.",
         ms=[dict(value="Vx7#qLm2-Rt9!pWz4@Ks8-Hd3$Nf6^Bg1&Jc5*Ty0-Uo7%Ea2+Qi9=Zw4~Mp6-Xr8", shown=True)]),
    dict(id="passphrase", title="Passphrases", why="Four unrelated words are long and easy to remember, but a rule that demands a number or a symbol marks them as weak.",
         rule="Spaces are allowed anywhere and every character counts once. For a passphrase policy use the second rule set: at least 20 characters and not a common phrase, with no demand for numbers.",
         ms=[dict(ruleset="phrase", value=PHRASE, shown=True)]),
    dict(id="caps-lock", title="Caps Lock", why="With masked typing, Caps Lock makes a password that looks right and never works.",
         rule="While the field has focus and Caps Lock is on, a line with an icon says “Caps Lock is on.” and the status line says it once. It goes when Caps Lock is switched off or focus leaves; it never blocks typing.",
         ms=[dict(value="HARBOUR-LAMP", caps=True)]),
    dict(id="confirm-field", title="No second field by default", why="A confirm field exists to catch typos in masked text. It doubles the typing, fails on paste-blocking sites and gives nothing a Show button doesn't.",
         rule="With Show, people check what they typed, so the default has one field. If a product insists, switch on the Confirm field part: both fields take paste, the one Show button reveals both, and “The two passwords don't match yet.” appears only after leaving the second field.",
         ms=[dict(value=STRONG, shown=True), dict(show_confirm=True, value=STRONG, confirm_value="harbour-lamp-24", confirm_error=True)]),
    dict(id="no-script", title="Without the script", why="If password.js fails to load, a meter that never moves and a Show button that does nothing look broken.",
         rule="The markup is a labelled password field with minlength, autocomplete=\"new-password\" and the rules as plain help text linked by aria-describedby. The meter, the marks and Show stay out of the page until password.js sets data-ug-ready; the server checks the same rules either way.",
         ms=[dict(nojs=True)]),
    dict(id="translation", title="30% longer when translated", why="German rules and levels run longer, and the announcement is a sentence, not three words.",
         rule="Rules and the level line wrap, the Show button grows with its word, and every text the script writes comes from the markup (data-levels, data-text, data-need, data-error, data-show, data-hide), so it speaks the page's language.",
         ms=[dict(CONTENT[1]["m"], value=FAIR)]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the button, the marks and the meter must mirror, or the form reads backwards.",
         rule="Logical properties put Show at the field's end and the marks at each rule's start; the meter fills from the start side. The field follows the page's direction, and the browser shows Latin characters left to right inside it.",
         ms=[dict(CONTENT[2]["m"], value=FAIR)]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove the red, amber and green fills, so every segment and mark would look the same.",
         rule="Filled segments are solid CanvasText and hollow ones keep a CanvasText edge; a met rule's mark is Highlight with a HighlightText tick; the field keeps a CanvasText border, 2px when invalid.",
         ms=[dict(value=FAIR)]),
    dict(id="reduced-motion", title="Reduced motion", why="Bars that slide and ticks that pop on every keystroke distract people who are sensitive to motion.",
         rule="Under prefers-reduced-motion the segments and marks change at once, with no fade, and nothing else in the component moves.",
         ms=[dict(value=FAIR)]),
]

SPEC = dict(
    use=["Setting a new password: sign-up, change password and reset password.",
         "Anywhere the rules a password must meet are known up front and can be shown before typing."],
    avoid=[("Signing in with an existing password", "a plain password field with Show (Text inputs): never rate a password someone already has"),
           ("A one-time code or a PIN", "the one-time code component"),
           ("Showing how much of a quota is used", "a usage meter (Meters)"),
           ("Sign-in without passwords (passkeys, single sign-on)", "the provider's own button; don't ask for a password at all")],
    anatomy=[("Label", "__label", "Required", "Names the field. Say “New password”, so it isn't mistaken for the current one."),
             ("Hint", "__hint", "Optional", "One line of advice before typing; part of the field's description."),
             ("Field", "__field", "Required", "One password input: autocomplete=\"new-password\", minlength, no maxlength, paste allowed."),
             ("Show / Hide", "__toggle", "Optional", "A button that reveals the password and renames itself; added by the script."),
             ("Meter", "__meter", "Optional", "One segment per rule, filled as rules are met. Hidden from screen readers: it repeats the level."),
             ("Level", "__level", "Optional", "The level in words and the count of rules met."),
             ("Rules", "__rules", "Required", "The checklist: plain help text first, ticked by the script. It is the field's description."),
             ("Mark", "__mark", "Optional", "A ring that fills with a tick when its rule is met, with hidden text beside it.")],
    keys=[("Tab", "The field, then Show. With a confirm field: the field, Show, then the second field."),
          ("Typing and paste", "Rated as you go; the level is spoken once, a second after the last key. Paste and autofill are never blocked."),
          ("Enter or Space on Show", "Shows or hides the password. Focus stays on the button, and the field keeps its text."),
          ("Enter in the field", "Submits the form. If rules are unmet, the error names them and focus returns to the field.")],
    sr=[("Field", "“New password, secure edit text. Three or four unrelated words are long and easy to remember. At least 12 characters, not met yet. A letter and a number, met…”"),
        ("Settled", "Politely, once: “Fair password. 2 of 3 rules met. Still needed: A letter and a number.”"),
        ("Show", "“Show password, button.” After pressing: “Password shown.”, and the button is now “Hide password”."),
        ("Caps Lock", "Politely, once: “Caps Lock is on.”"),
        ("Error", "“New password, invalid entry. Choose a stronger password. Still needed: At least 12 characters; Not a common password.”")],
    responsive=[("Width", "300px by default and never wider than its container; rules and the level line wrap."),
                ("Touch", "Show is 36px tall or more in every look and 46px in Rule chips; the whole field is the typing target."),
                ("Phone keyboards", "autocapitalize=\"none\" and spellcheck=\"false\" keep the keyboard from changing or sending what is typed."),
                ("Zoom 200%", "Everything is in the flow, so the field, the meter and the rules stack and wrap without overlap."),
                ("High contrast", "Segments and marks use system colours; filled and hollow still tell met from unmet.")],
    dos=[(dict(disabled=True, show_hint=False), "Don't lock the field without saying why.",
          dict(disabled=True, hint="Managed by single sign-on. Ask an admin to change it."), "Do say who sets the password and who can change it."),
         (dict(value=STRONG, show_toggle=False, show_confirm=True, confirm_value="harbour-lamp-24", confirm_error=True), "Don't make people type it twice to catch typos they can't see.",
          dict(value=STRONG, shown=True), "Do let them show the password and check it once."),
         (dict(value=WEAK), "Don't wait for the submit to say the password won't do, with the rules unmarked.",
          dict(value=WEAK, error=True), "Do name the unmet rules in the error, next to the field."),
         (dict(value=PHRASE, shown=True), "Don't mark a long passphrase down for having no number.",
          dict(ruleset="phrase", value=PHRASE, shown=True), "Do use the passphrase rules where words are the policy.")],
)
