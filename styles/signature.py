"""Signature pads, covered end to end. The anatomy, the six looks, every state and the edge cases live in
styles/_signature_model.py; tools/build.py renders them into the complete component page. STYLES keeps the default of
each look (for counts and styles.css) plus the one-job patterns below. The patterns are the same anatomy with their
own skin and their own content, so signature.js drives them without a line of extra script: accepting a contract,
signing for a delivery on a phone, initialling each page, and a typed signature for a low-risk form.

Without signature.js every one of them is a working form that takes a typed name. The script enables Draw (strokes
from a mouse, a finger or a pen become SVG paths), adds Undo and Clear, and on Adopt fires ug:sign with the mode, the
typed name, the strokes as path data and the time. It stores and sends nothing. Every person, company and document
is invented."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_signature_model", _P(__file__).with_name("_signature_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    roomy=True,
    slug="signature",
    name="Signature pads",
    short="Signature",
    prefix="sig",
    blurb="Signature pads that are real forms: draw with a mouse, a finger or a pen, or type your name. Undo and Clear, the sentence being agreed to, and the name and date as text.",
    families=MODEL.FAMILIES + ["Pattern"],
)

_ON = [p["id"] for p in MODEL.PARTS if p.get("on")]
# What the page shows for some looks: the same markup, already signed. The code to copy stays the empty default.
_SIGNED = dict(mode="draw", state="signed", strokes=MODEL.SIGN, value=MODEL.WHO)
_SHOW = {"clause": _SIGNED, "ink": _SIGNED, "brutalist": _SIGNED, "field": dict(mode="type", value=MODEL.WHO)}
LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "signature", "sign", "e-signature", "draw"],
         html=MODEL.render(L, MODEL.compose(None, None, _ON), L["id"]),
         show=MODEL.render(L, {**MODEL.compose(None, None, _ON), **_SHOW.get(L["id"], {})}, L["id"]),
         css=MODEL.look_css(L), note=L["note"], look=True)
    for L in MODEL.LOOKS
]

PATTERNS = []


def _pattern(pid, m, root, rules, uid=None):
    """A pattern is the model's anatomy with its own skin: (html, css) for the pseudo-look pid."""
    L = dict(id=pid, root=root, rules=rules)
    return MODEL.render(L, {**MODEL.compose(None, None, _ON), **m}, uid or pid), MODEL.look_css(L)


# ------------------------------------------------------------------ accepting a contract: the sentence is the largest thing after the title, and the button says what signing does
_html, _css = _pattern(
    "contract", dict(title="Sign to accept", terms="By signing, I accept the Master services agreement between Harbour & Finch Ltd and Lindqvist Studio, version 4, dated 3 March 2026.",
                     adopt="Sign and accept"),
    "--_w: 480px; --_well: var(--_bg); " + MODEL.ACCENT + " padding: calc(24px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 14px; background: var(--_bg);",
    [".{c}__title { font-size: 18px; } .{c}__terms { padding: calc(12px * var(--_k)) 14px; border-inline-start: 3px solid var(--_fg); background: var(--bg-2, #f4f5f7); color: var(--_fg); font-size: 15px; line-height: 24px; }",
     ".{c}__pad { border-color: var(--_edge); }",
     "@media (forced-colors: active) { .{c} { border-color: CanvasText; } }"])
PATTERNS.append(dict(
    id="contract", name="Contract acceptance", family="Pattern", tags=["contract", "agreement", "accept terms", "consent", "sign"],
    html=_html, css=_css,
    note="Accepting an agreement: the sentence that names the document and both parties is the largest thing after the title, set off by a rule, and it is the form's description. The pad is outlined instead of filled, so the sentence keeps the only tinted surface, and the button says what signing does: Sign and accept.",
))

# ------------------------------------------------------------------ signing for a delivery on a phone: what was received, a tall pad for a finger, one wide button
_html, _css = _pattern(
    "receipt", dict(title="Sign for your delivery", terms="I have received 3 parcels for order 48213.", box="600 400",
                    cue="Sign with a finger", name="Daniel Okoye", date="3 March 2026, 14:20", datetime="2026-03-03T14:20",
                    hint_draw="Sign with a finger or a pen, or choose Type.", adopt="Confirm delivery", s_added="Signed for by Daniel Okoye"),
    "--_w: 340px; --_h: 48px; --_gap: calc(14px * var(--_k)); " + MODEL.ACCENT + " padding: calc(18px * var(--_k)) 18px; border: 1px solid var(--line, #e5e7eb); border-radius: 20px; background: var(--_bg); font-size: 15px;",
    [MODEL.STACK + " .{c}__title { font-size: 18px; } .{c}__terms { padding-block: calc(12px * var(--_k)); border-block: 1px dashed var(--_edge); color: var(--_fg); font-weight: 500; }",
     ".{c}__mode { flex: 1 1 0; min-height: 44px; font-size: 15px; } .{c}__pad { --_base: 26%; aspect-ratio: 3 / 2; min-height: 180px; }",
     ".{c}__input { height: 56px; font-size: 34px; line-height: 56px; } .{c}__cue, .{c}__label { font-size: 13px; }",
     ".{c}__undo, .{c}__clear { flex: 1 1 0; font-size: 15px; } .{c}__adopt { flex: 1 1 100%; margin: 0; font-size: 16px; }",
     "@media (forced-colors: active) { .{c} { border-color: CanvasText; } }"])
PATTERNS.append(dict(
    id="receipt", name="Delivery receipt", family="Pattern", tags=["delivery", "proof of delivery", "courier", "mobile", "touch"],
    html=_html, css=_css,
    note="Signing for a delivery on the courier's phone: what was received in one sentence between two dashed rules, Draw and Type as two wide halves, a pad tall enough for a finger, and controls at 48px with Confirm delivery across the full width. The receiver's name and the time are printed under the line.",
))

# ------------------------------------------------------------------ initials on every page: a small box per page, each with its own names, ids and radio pair
_PAGE = dict(modes_label="Initial by", cue="Initial here", field_label="Type your initials", autocomplete="off", caps="characters", who_on=False, box="300 200",
             hint_off="Type your initials. Drawing needs JavaScript.", hint_draw="Draw your initials, or choose Type.", hint_type="Your typed initials are shown as written.",
             error_draw="Draw your initials first, or choose Type.", error_type="Type your initials first.",
             s_cleared="Initials cleared.", s_restored="Initials restored.")
_ROOT = "--_w: 220px; --_well: var(--_bg); --_gap: calc(8px * var(--_k)); font-size: 13px;"
_RULES = [".{c}__set { display: flex; flex-wrap: wrap; align-items: flex-start; gap: 20px 24px; }",
          ".{c}__title { font-size: 14px; line-height: 20px; letter-spacing: 0; } .{c}__mode { min-width: 48px; padding: 0 10px; }",
          ".{c}__pad { aspect-ratio: 3 / 2; min-height: 96px; border-color: var(--_edge); border-radius: 8px; } .{c}__input { font-size: 28px; }"]
_pages = []
for _n in (1, 2):
    _h, _css = _pattern("initials", dict(_PAGE, title=f"Page {_n} of 2", terms=f"I have read page {_n}.", pad_empty=f"Your initials for page {_n}: empty", pad_drawn=f"Your initials for page {_n}: drawn",
                                         adopt=f"Initial page {_n}", s_added=f"Page {_n} initialled"), _ROOT, _RULES, uid=f"initials-p{_n}")
    _pages.append("\n".join("  " + x for x in _h.split("\n")))
PATTERNS.append(dict(
    id="initials", name="Initials per page", family="Pattern", tags=["initials", "per page", "multi-page", "contract", "compact"],
    html='<div class="sig-initials__set">\n' + "\n".join(_pages) + "\n</div>", css=_css,
    note="A small box to initial each page of a long document. Every box is its own form with its own title, ids and radio pair, so two on one page never meet, and its button names the page: Initial page 1. Typed initials are a full alternative here too. Put one at the foot of each page; the wrapper only sets two side by side.",
))

# ------------------------------------------------------------------ a typed signature only: a low-risk form where a name on a line is enough
_html, _css = _pattern(
    "typed", dict(ways="type", title="Confirm your timesheet", terms="I confirm that the hours above are correct for the week ending 6 March 2026.",
                  field_label="Type your full name to sign", name="", date="Friday 6 March 2026", datetime="2026-03-06", adopt="Sign timesheet", s_added="Timesheet signed"),
    "--_w: 380px; --_well: transparent; --_rule: var(--_fg);",
    [".{c}__pad { --_base: 12px; aspect-ratio: auto; min-height: 0; height: 84px; border: 0; border-radius: 0; } .{c}__line, .{c}__label { inset-inline: 0; } .{c}__label { inset-block-start: 0; } .{c}__input { inset-inline: 0; width: 100%; }",
     MODEL.BARE])
PATTERNS.append(dict(
    id="typed", name="Typed signature", family="Pattern", tags=["typed", "type your name", "timesheet", "low risk", "keyboard"],
    html=_html, css=_css,
    note="For a form where a name on a line is enough, such as a weekly timesheet: no drawing at all, so it needs no script to work. The name is typed on a ruled line and shown in a script face, with the date printed under it. With signature.js an empty line gets a linked message and Clear appears; without it the browser's own required check does the same job.",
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
