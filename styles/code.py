"""Code inputs, covered end to end. The anatomy, the seven looks, every state of the verify flow and the edge
cases live in styles/_code_model.py; tools/build.py renders them into the complete component page. STYLES keeps
the default of each look (for counts, the home tile and styles.css) plus one hand-built pattern, copied as it is."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_code_model", _P(__file__).with_name("_code_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    slug="code",
    name="Code inputs",
    short="Code inputs",
    prefix="otp",
    blurb="One-time codes as one field, even in boxes: paste, autofill, resend and lockout covered.",
    families=MODEL.FAMILIES + ["Pattern"],
)

LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "otp", "verification"],
         html=MODEL.render(L, {}), css=MODEL.look_css(L), note=L["note"], look=True)
    for L in MODEL.LOOKS
]

PATTERNS = [
    dict(
        id="verify-step",
        name="Verify step",
        family="Pattern",
        tags=["sign-in", "form", "two-step"],
        html='''<form class="otp-verify-step" method="post" data-ug="code">
  <p class="otp-verify-step__title">Check your email</p>
  <p class="otp-verify-step__text">We sent a 6-digit code to priya.nair@northwind.example. It expires in 10 minutes.</p>
  <label class="otp-verify-step__field">
    <span class="otp-verify-step__label">Verification code</span>
    <input class="otp-verify-step__input" name="code" type="text" inputmode="numeric" autocomplete="one-time-code" spellcheck="false" dir="ltr" data-length="6" required>
  </label>
  <button class="otp-verify-step__submit" type="submit">Verify and sign in</button>
  <p class="otp-verify-step__foot">Didn't get it? <button class="otp-verify-step__link" type="button">Resend code</button></p>
</form>''',
        css='''.otp-verify-step { --_k: var(--density, 1); display: grid; gap: calc(12px * var(--_k)); width: 300px; max-width: 100%; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }
.otp-verify-step__title { margin: 0; font-size: 18px; font-weight: 600; line-height: 24px; }
.otp-verify-step__text { margin: 0; color: var(--muted, #666e7b); overflow-wrap: anywhere; }
.otp-verify-step__field { display: grid; gap: 6px; }
.otp-verify-step__label { font-size: 13px; font-weight: 500; line-height: 18px; }
.otp-verify-step__input { box-sizing: border-box; width: 100%; height: calc(44px * var(--_k)); margin: 0; padding: 0 14px; border: 1px solid var(--muted, #666e7b); border-radius: 8px; background: var(--bg, #ffffff); color: var(--fg, #111318); font: 600 20px/1 ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; letter-spacing: .3em; caret-color: var(--accent, #2f62e8); transition: border-color .15s; }
.otp-verify-step__input:hover { border-color: var(--fg, #111318); }
.otp-verify-step__input:focus-visible { border-color: var(--accent, #2f62e8); outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }
.otp-verify-step__submit { height: calc(44px * var(--_k)); padding: 0 16px; border: 0; border-radius: 8px; background: var(--accent, #2f62e8); color: var(--on-accent, #ffffff); font: inherit; font-weight: 600; cursor: pointer; transition: background-color .15s; }
.otp-verify-step__submit:hover { background: color-mix(in srgb, var(--accent, #2f62e8) 86%, var(--fg, #111318)); }
.otp-verify-step__submit:active { transform: translateY(1px); }
.otp-verify-step__submit:focus-visible, .otp-verify-step__link:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }
.otp-verify-step__foot { margin: 0; color: var(--muted, #666e7b); font-size: 13px; }
.otp-verify-step__link { min-height: 32px; padding: 0 4px; border: 0; border-radius: 4px; background: transparent; color: var(--accent, #2f62e8); font: inherit; font-weight: 500; text-decoration: underline; text-underline-offset: 3px; cursor: pointer; }
.otp-verify-step__link:hover { text-decoration-thickness: 2px; }
.otp-verify-step__link:active { color: var(--fg, #111318); }
@media (prefers-reduced-motion: reduce) { .otp-verify-step__input, .otp-verify-step__submit { transition: none; } .otp-verify-step__submit:active { transform: none; } }
@media (forced-colors: active) { .otp-verify-step__input { border-color: CanvasText; } .otp-verify-step__submit { border: 1px solid ButtonText; } .otp-verify-step__input:focus-visible, .otp-verify-step__submit:focus-visible, .otp-verify-step__link:focus-visible { outline-color: Highlight; } }''',
        note="The whole sign-in step: where the code went, one field, a Verify button so Enter and slow typists both work, and Resend. Make the title your page's h1.",
    ),
]

STYLES = LOOK_STYLES + PATTERNS


# Creative set: styles/_creative.py and styles/_creative_*.py
import importlib.util as _cu
from pathlib import Path as _CP
_cs = _cu.spec_from_file_location("_creative", _CP(__file__).with_name("_creative.py"))
_creative = _cu.module_from_spec(_cs)
_cs.loader.exec_module(_creative)
if _creative.CREATIVE.get("code"):
    STYLES = list(STYLES) + _creative.CREATIVE["code"]
    COMPONENT["families"] = list(COMPONENT["families"]) + ["Creative"]

# Curation (styles/_retired.py): styles that are dated, repeat another style's idea or belong to another component
# are taken off the page here. Their definitions stay above, so removing one line from the list brings one back.
import importlib.util as _ru
from pathlib import Path as _RP
_rs = _ru.spec_from_file_location("_retired", _RP(__file__).with_name("_retired.py"))
_retired = _ru.module_from_spec(_rs)
_rs.loader.exec_module(_retired)
STYLES = _retired.keep(COMPONENT["slug"], STYLES, globals().get("MODEL"), COMPONENT)
