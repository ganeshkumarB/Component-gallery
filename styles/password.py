"""Password strength, covered end to end. The anatomy, the six looks, the two rule sets, every state and the edge
cases live in styles/_password_model.py; tools/build.py renders them into the complete component page. STYLES keeps
the default of each look (for counts and styles.css) plus the one-job patterns below, which are hand-built and copied
as they are. password.js ticks the rules as they are met, fills the meter, names the level once typing settles, shows
and hides the password and warns about Caps Lock. Without it each one is a labelled password field with its rules as
help text. The level only counts the listed rules: there is no scoring library and no entropy maths anywhere."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_password_model", _P(__file__).with_name("_password_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    slug="password",
    name="Password strength",
    short="Password strength",
    prefix="pw",
    blurb="A new-password field with honest feedback: rules that tick off as they are met, a meter that only counts them, and Show / Hide.",
    families=MODEL.FAMILIES + ["Pattern"],
)

_ON = [p["id"] for p in MODEL.PARTS if p.get("on")]
_SHOW = {"outline": MODEL.FAIR, "soft": MODEL.STRONG, "underline": MODEL.WEAK, "chips": MODEL.FAIR, "console": MODEL.STRONG, "brutalist": MODEL.FAIR}
LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "password", "strength", "meter"],
         html=MODEL.render(L, MODEL.compose(None, None, _ON), L["id"]),
         show=MODEL.render(L, {**MODEL.compose(None, None, _ON), "value": _SHOW[L["id"]]}, L["id"]),
         css=MODEL.look_css(L), note=L["note"], look=True)
    for L in MODEL.LOOKS
]

_icon = MODEL.icon
_T = MODEL.BASE
_STD = [("length", 12, "At least 12 characters"), ("mix", 0, "A letter and a number"), ("common", 0, "Not a common password")]
_PHR = [("length", 20, "At least 20 characters, spaces included"), ("common", 0, "Not a common phrase")]


def _block(c, uid, label, rules=_STD, name="new-password", confirm=""):
    """The password part of a pattern: the field with Show, the meter, the notices and the rules. The pattern's own
    root carries data-ug="password", so password.js finds these parts under the root's class."""
    described = f"{uid}-err {uid}-rules"
    lis = "\n".join(f'    <li class="{c}__rule" data-rule="{k}"' + (f' data-min="{n}"' if k == "length" else "") +
                    f'><span class="{c}__mark" aria-hidden="true"></span><span class="{c}__text">{t}</span><span class="{c}__sr"></span></li>' for k, n, t in rules)
    minlength = next(n for k, n, _ in rules if k == "length")
    segs = f'<span class="{c}__seg"></span>' * len(rules)
    out = f"""  <label class="{c}__label" for="{uid}">{label}</label>
  <div class="{c}__control">
    <input class="{c}__field" id="{uid}" name="{name}" type="password" autocomplete="new-password" minlength="{minlength}" required spellcheck="false" autocapitalize="none" aria-describedby="{described}" data-error="{_T["error_text"]}">
    <button class="{c}__toggle" type="button" aria-controls="{uid}" data-show="Show" data-hide="Hide" data-shown-text="{_T["shown_text"]}" data-hidden-text="{_T["hidden_text"]}"><span class="{c}__verb">Show</span><span class="{c}__sr"> password</span></button>
  </div>
  <div class="{c}__strength">
    <div class="{c}__meter" aria-hidden="true">{segs}</div>
    <p class="{c}__level" data-text="{_T["count_text"]}"><span class="{c}__cap">Strength:</span><span class="{c}__word"></span><span class="{c}__count">0 of {len(rules)} rules met</span></p>
  </div>
  <p class="{c}__err" id="{uid}-err" hidden>{_icon("alert")}<span></span></p>
  <p class="{c}__caps" hidden>{_icon("caps")}<span>{_T["caps_text"]}</span></p>
  <p class="{c}__space" hidden>{_icon("info")}<span>{_T["space_text"]}</span></p>
  <ul class="{c}__rules" id="{uid}-rules" data-met-text=", met" data-unmet-text=", not met yet" data-sep="; ">
{lis}
  </ul>"""
    if confirm:
        out += f"""
  <label class="{c}__label" for="{uid}-confirm">{confirm}</label>
  <div class="{c}__control">
    <input class="{c}__confirm" id="{uid}-confirm" name="confirm-password" type="password" autocomplete="new-password" required spellcheck="false" autocapitalize="none" aria-describedby="{uid}-match">
  </div>
  <p class="{c}__match" id="{uid}-match" data-match="{_T["match_text"]}" data-mismatch="{_T["mismatch_text"]}"><span></span></p>"""
    return out


def _live(c):
    return f'  <p class="{c}__live" role="status" data-text="{_T["live_text"]}" data-need="{_T["need_text"]}"></p>'


_FOCUS = "outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px;"


def _core(c, h=40, r=8):
    """The CSS every pattern shares for the password part; each pattern adds its own frame around it."""
    box = f".{c}__control, .{c}__input"
    off = f".{c}:not([data-ug-ready])"
    return [
        f".{c}__label {{ font-size: 13px; font-weight: 500; line-height: 18px; }}",
        f"{box} {{ box-sizing: border-box; min-height: calc({h}px * var(--_k)); border: 1px solid var(--muted, #666e7b); border-radius: {r}px; background: var(--bg, #fff); transition: border-color .15s; }}",
        f".{c}__control {{ display: flex; align-items: center; padding-inline-start: 12px; }}",
        f".{c}__input {{ width: 100%; margin: 0; padding: 0 12px; color: inherit; font: inherit; }}",
        f".{c}__control:hover, .{c}__input:hover {{ border-color: var(--fg, #111318); }}",
        f".{c}__field, .{c}__confirm {{ flex: 1; box-sizing: border-box; width: 100%; min-width: 0; height: calc({h - 4}px * var(--_k)); margin: 0; padding: 0; padding-inline-end: 8px; border: 0; background: transparent; color: inherit; font: inherit; }}",
        f".{c}__field:focus-visible, .{c}__confirm:focus-visible {{ outline: none; }}",
        f".{c}__control:has(.{c}__field:focus-visible), .{c}__control:has(.{c}__confirm:focus-visible), .{c}__input:focus-visible {{ border-color: var(--accent, #2f62e8); {_FOCUS} }}",
        f'.{c}__control:has(.{c}__field[aria-invalid="true"]), .{c}__control:has(.{c}__confirm[aria-invalid="true"]) {{ border-color: var(--danger, #b42318); box-shadow: inset 0 0 0 1px var(--danger, #b42318); }}',
        f".{c}__toggle {{ flex: none; align-self: stretch; box-sizing: border-box; min-width: 58px; min-height: 36px; margin: 0; padding: 0 12px; border: 0; border-inline-start: 1px solid var(--line, #e5e7eb); border-start-end-radius: {r}px; border-end-end-radius: {r}px; background: transparent; color: inherit; font: inherit; font-size: 13px; font-weight: 600; cursor: pointer; transition: background-color .15s; }}",
        f".{c}__toggle:hover {{ background: var(--bg-2, #f4f5f7); }}",
        f".{c}__toggle:active {{ background: var(--line, #e5e7eb); }}",
        f".{c}__toggle:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: -3px; }}",
        f".{c}__strength {{ display: grid; gap: 4px; --_lv: var(--muted, #666e7b); }}",
        f".{c}__meter {{ display: flex; gap: 4px; }}",
        f".{c}__seg {{ flex: 1; height: 4px; border-radius: 999px; box-shadow: inset 0 0 0 1px var(--muted, #666e7b); transition: background-color .2s; }}",
        f".{c}__seg[data-on] {{ background: var(--_lv); box-shadow: none; }}",
        f'.{c}__strength[data-level="weak"] {{ --_lv: var(--danger, #b42318); }}',
        f'.{c}__strength[data-level="fair"] {{ --_lv: var(--warning, #b54708); }}',
        f'.{c}__strength[data-level="strong"] {{ --_lv: var(--success, #067647); }}',
        f".{c}__level {{ display: flex; flex-wrap: wrap; gap: 0 6px; margin: 0; color: var(--muted, #666e7b); font-size: 12px; line-height: 16px; }}",
        f".{c}__word {{ color: var(--fg, #111318); font-weight: 600; }}",
        f".{c}__word:empty {{ display: none; }}",
        f".{c}__err, .{c}__caps, .{c}__space, .{c}__match {{ display: flex; gap: 6px; margin: 0; font-size: 12px; line-height: 16px; overflow-wrap: anywhere; }}",
        f".{c}__err svg, .{c}__caps svg, .{c}__space svg {{ flex: none; margin-top: 1px; }}",
        f".{c}__space, .{c}__match {{ color: var(--muted, #666e7b); }}",
        f'.{c}__err, .{c}__match[data-state="mismatch"] {{ color: var(--danger, #b42318); font-weight: 500; }}',
        f".{c}__err[hidden], .{c}__caps[hidden], .{c}__space[hidden], .{c}__match:not([data-state]) {{ display: none; }}",
        f".{c}__rules {{ display: grid; gap: calc(4px * var(--_k)); margin: 0; padding: 0; list-style: none; font-size: 13px; line-height: 18px; }}",
        f".{c}__rule {{ position: relative; display: flex; align-items: flex-start; gap: 8px; overflow-wrap: anywhere; }}",
        f'.{c}__rule[data-state="met"] {{ color: var(--muted, #666e7b); }}',
        f".{c}__mark {{ flex: none; display: grid; place-items: center; box-sizing: border-box; width: 16px; height: 16px; margin-top: 1px; border: 1.5px solid var(--muted, #666e7b); border-radius: 50%; transition: background-color .15s, border-color .15s; }}",
        f'.{c}__rule[data-state="met"] .{c}__mark {{ border-color: var(--success, #067647); background: var(--success, #067647); }}',
        f'.{c}__rule[data-state="met"] .{c}__mark::after {{ content: ""; box-sizing: border-box; width: 8px; height: 5px; margin-top: -2px; border: solid var(--bg, #fff); border-width: 0 0 2px 2px; rotate: -45deg; }}',
        f"{off} .{c}__toggle, {off} .{c}__strength, {off} .{c}__mark {{ display: none; }}",
        f"{off} .{c}__control {{ padding-inline-end: 12px; }}",
        f"{off} .{c}__rules {{ padding-inline-start: 18px; list-style: disc; color: var(--muted, #666e7b); }}",
        f"{off} .{c}__rule {{ display: list-item; }}",
        f".{c}__submit {{ box-sizing: border-box; min-height: calc(40px * var(--_k)); margin: 0; padding: 0 16px; border: 0; border-radius: {r}px; background: var(--accent, #2f62e8); color: var(--on-accent, #fff); font: inherit; font-weight: 600; cursor: pointer; transition: filter .15s; }}",
        f".{c}__submit:hover {{ filter: brightness(1.1); }}",
        f".{c}__submit:active {{ translate: 0 1px; }}",
        f".{c}__submit:focus-visible {{ {_FOCUS} }}",
        f".{c}__submit:disabled, .{c}__toggle:disabled {{ opacity: .5; cursor: not-allowed; }}",
        f".{c}__sr, .{c}__live {{ position: absolute; width: 1px; height: 1px; margin: 0; padding: 0; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }}",
        f".{c}__live {{ inset-block-start: 0; inset-inline-start: 0; }}",
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__control, .{c}__input, .{c}__toggle, .{c}__seg, .{c}__mark, .{c}__submit {{ transition: none; }} .{c}__submit:active {{ translate: none; }} }}",
        f"@media (forced-colors: active) {{ .{c}__seg {{ border: 1px solid CanvasText; box-shadow: none; }} .{c}__seg[data-on] {{ forced-color-adjust: none; background: CanvasText; }} "
        f'.{c}__rule[data-state="met"] .{c}__mark {{ forced-color-adjust: none; border-color: Highlight; background: Highlight; }} .{c}__rule[data-state="met"] .{c}__mark::after {{ border-color: HighlightText; }} '
        f'.{c}__control:has(.{c}__field[aria-invalid="true"]), .{c}__control:has(.{c}__confirm[aria-invalid="true"]) {{ border-width: 2px; box-shadow: none; }} '
        f".{c}__control:has(.{c}__field:focus-visible), .{c}__control:has(.{c}__confirm:focus-visible), .{c}__input:focus-visible, .{c}__toggle:focus-visible, .{c}__submit:focus-visible {{ outline-color: Highlight; }} "
        f".{c}__submit {{ border: 1px solid ButtonText; }} }}",
    ]


def _root(c, width, more=""):
    return (f".{c} {{ --_k: var(--density, 1); position: relative; box-sizing: border-box; display: grid; gap: calc(6px * var(--_k)); width: {width}px; max-width: 100%; margin: 0; "
            f"color: var(--fg, #111318); font-size: 14px; line-height: 20px; {more}}}")


PATTERNS = []

# ------------------------------------------------------------------ sign-up: email, a new password with its rules, one button
c = "pw-signup"
PATTERNS.append(dict(
    id="signup",
    name="Sign-up form",
    family="Pattern",
    tags=["sign-up", "register", "form", "account"],
    html=f"""<form class="{c}" method="post" data-ug="password" data-levels="Weak|Fair|Strong" aria-labelledby="{c}-title">
  <p class="{c}__title" id="{c}-title">Create your account</p>
  <label class="{c}__label" for="{c}-email">Work email</label>
  <input class="{c}__input" id="{c}-email" name="email" type="email" autocomplete="username" value="maya@northwind.example" required>
{_block(c, c + "-pass", "Password")}
  <button class="{c}__submit" type="submit">Create account</button>
{_live(c)}
</form>""",
    css="\n".join([
        _root(c, 340, "padding: calc(20px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #fff); "),
        *_core(c),
        f".{c}__title {{ margin: 0 0 calc(6px * var(--_k)); font-size: 18px; font-weight: 600; line-height: 24px; }}",
        f".{c}__input {{ margin-block-end: calc(8px * var(--_k)); }}",
        f".{c}__submit {{ margin-block-start: calc(10px * var(--_k)); }}",
    ]),
    note="Email and one password field on a card: the rules are listed before anything is typed, and pressing Create account with rules unmet names them next to the field. The email carries autocomplete=\"username\", so a password manager saves the pair.",
))

# ------------------------------------------------------------------ change password: the account, the current password, then the new one
c = "pw-change"
PATTERNS.append(dict(
    id="change",
    name="Change password",
    family="Pattern",
    tags=["settings", "change", "current", "security"],
    html=f"""<form class="{c}" method="post" data-ug="password" data-levels="Weak|Fair|Strong" aria-labelledby="{c}-title">
  <p class="{c}__title" id="{c}-title">Change password</p>
  <p class="{c}__lead">You stay signed in on this device. Other devices are signed out.</p>
  <label class="{c}__label" for="{c}-user">Account</label>
  <input class="{c}__input {c}__input--fixed" id="{c}-user" name="username" type="text" autocomplete="username" value="maya@northwind.example" readonly>
  <label class="{c}__label" for="{c}-current">Current password</label>
  <input class="{c}__input" id="{c}-current" name="current-password" type="password" autocomplete="current-password" required>
{_block(c, c + "-new", "New password")}
  <div class="{c}__actions"><button class="{c}__submit" type="submit">Update password</button><button class="{c}__link" type="button">Forgot your current password?</button></div>
{_live(c)}
</form>""",
    css="\n".join([
        _root(c, 380),
        *_core(c),
        f".{c}__title {{ margin: 0; font-size: 16px; font-weight: 600; line-height: 22px; }}",
        f".{c}__lead {{ margin: 0 0 calc(8px * var(--_k)); padding-block-end: calc(12px * var(--_k)); border-bottom: 1px solid var(--line, #e5e7eb); color: var(--muted, #666e7b); font-size: 13px; line-height: 18px; }}",
        f".{c}__input {{ margin-block-end: calc(8px * var(--_k)); }}",
        f".{c}__input--fixed {{ border-style: dashed; background: var(--bg-2, #f4f5f7); }}",
        f".{c}__actions {{ display: flex; flex-wrap: wrap; align-items: center; gap: 8px 16px; margin-block-start: calc(10px * var(--_k)); }}",
        f".{c}__link {{ min-height: 36px; margin: 0; padding: 0; border: 0; background: transparent; color: var(--accent, #2f62e8); font: inherit; font-size: 13px; font-weight: 500; text-decoration: underline; text-underline-offset: 3px; cursor: pointer; }}",
        f".{c}__link:hover {{ text-decoration-thickness: 2px; }}",
        f".{c}__link:focus-visible {{ {_FOCUS} border-radius: 2px; }}",
    ]),
    note="A settings section: the account as a read-only username field (for password managers), the current password with autocomplete=\"current-password\", and only the new password rated. It says up front what happens to other devices.",
))

# ------------------------------------------------------------------ reset password: from an emailed link, with the confirm field a product may insist on
c = "pw-reset"
PATTERNS.append(dict(
    id="reset",
    name="Reset password",
    family="Pattern",
    tags=["reset", "forgot", "confirm", "recovery"],
    html=f"""<form class="{c}" method="post" data-ug="password" data-levels="Weak|Fair|Strong" aria-labelledby="{c}-title">
  <p class="{c}__title" id="{c}-title">Choose a new password</p>
  <p class="{c}__lead">For <input class="{c}__user" name="username" type="text" autocomplete="username" value="maya@northwind.example" size="24" readonly aria-label="Account">. This link works once.</p>
{_block(c, c + "-new", "New password", confirm="Type it again")}
  <button class="{c}__submit" type="submit">Save and sign in</button>
{_live(c)}
</form>""",
    css="\n".join([
        _root(c, 340, "padding: calc(24px * var(--_k)) calc(20px * var(--_k)); border-top: 3px solid var(--fg, #111318); border-radius: 0 0 12px 12px; background: var(--bg-2, #f4f5f7); "),
        *_core(c),
        f".{c}__title {{ margin: 0; font-size: 18px; font-weight: 600; line-height: 24px; }}",
        f".{c}__lead {{ margin: 0 0 calc(8px * var(--_k)); color: var(--muted, #666e7b); font-size: 13px; line-height: 20px; overflow-wrap: anywhere; }}",
        f".{c}__user {{ field-sizing: content; box-sizing: border-box; max-width: 100%; min-height: 24px; margin: 0; padding: 0; border: 0; background: transparent; color: var(--fg, #111318); font: inherit; font-weight: 500; }}",
        f".{c}__user:focus-visible {{ {_FOCUS} border-radius: 2px; }}",
        f".{c}__rules {{ margin-block-end: calc(8px * var(--_k)); }}",
        f".{c}__submit {{ margin-block-start: calc(10px * var(--_k)); }}",
    ]),
    note="The page behind a reset link, with the confirm field some products insist on: both fields take paste, one Show button reveals both, and the mismatch message waits until the second field is left. The account sits in the form as a read-only username.",
))

# ------------------------------------------------------------------ passphrase: the two-rule set, with what makes a good one
c = "pw-phrase"
PATTERNS.append(dict(
    id="phrase",
    name="Passphrase hint",
    family="Pattern",
    tags=["passphrase", "words", "hint", "long"],
    html=f"""<div class="{c}" data-ug="password" data-levels="Weak|Fair|Strong">
{_block(c, c + "-field", "Passphrase", rules=_PHR)}
  <div class="{c}__tip" role="group" aria-label="What makes a good passphrase">
    <p class="{c}__good"><span class="{c}__tag">Works well</span>Four or more unrelated words, with spaces or dashes between them.</p>
    <p class="{c}__bad"><span class="{c}__tag">Avoid</span>Song lyrics, quotes, names and dates: they are long but easy to guess.</p>
  </div>
{_live(c)}
</div>""",
    css="\n".join([
        _root(c, 380),
        *_core(c, 44),
        f".{c}__tip {{ display: grid; gap: calc(6px * var(--_k)); margin-block-start: calc(6px * var(--_k)); padding: calc(12px * var(--_k)); border-inline-start: 3px solid var(--muted, #666e7b); background: var(--bg-2, #f4f5f7); font-size: 13px; line-height: 18px; }}",
        f".{c}__good, .{c}__bad {{ display: grid; gap: 2px; margin: 0; }}",
        f".{c}__tag {{ color: var(--muted, #666e7b); font-size: 11px; font-weight: 600; letter-spacing: .06em; line-height: 16px; text-transform: uppercase; }}",
    ]),
    note="The passphrase rule set: 20 characters and not a common phrase, with no demand for numbers or symbols, and two lines on what makes a good one. A 44px field, since passphrases are long and often typed on a phone.",
))

STYLES = LOOK_STYLES + PATTERNS

# Curation (styles/_retired.py): styles that are dated, repeat another style's idea or belong to another component
# are taken off the page here. Their definitions stay above, so removing one line from the list brings one back.
import importlib.util as _ru
from pathlib import Path as _RP
_rs = _ru.spec_from_file_location("_retired", _RP(__file__).with_name("_retired.py"))
_retired = _ru.module_from_spec(_rs)
_rs.loader.exec_module(_retired)
STYLES = _retired.keep(COMPONENT["slug"], STYLES, globals().get("MODEL"), COMPONENT)
