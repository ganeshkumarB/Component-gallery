"""Version compare, covered end to end. The anatomy, the six looks, every state and the edge cases live in
styles/_diff_model.py; tools/build.py renders them into the complete component page. STYLES keeps the default of each
look (for counts and styles.css) plus the one-job patterns below. The patterns are the same anatomy with their own skin
and words, so diff.js folds their unchanged lines without a line of extra script: a contract clause as a redline, a
settings file, a price list and a change with one reviewer's comment on a line.

A compare here is for reading a change: nothing is edited, accepted or merged. Without diff.js every line is shown.
Every document, name, price and date in the samples is invented.

Not to be confused with styles/compare.py, which is feature comparison tables for plans and products."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_diff_model", _P(__file__).with_name("_diff_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    xl=True,  # two versions sit side by side from 560px of container, so a card needs more than half a page
    slug="diff",
    name="Version compare",
    short="Version compare",
    prefix="diff",
    blurb="Two versions of a text, line by line: what was added and removed, in signs and words, not colour alone.",
    families=MODEL.FAMILIES + ["Pattern"],
)

LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "diff", "versions", "changes"],
         html=MODEL.render(L, {}, f"diff-{L['id']}"), css=MODEL.look_css(L), note=L["note"], look=True)
    for L in MODEL.LOOKS
]

S, R, A, C = MODEL.S, MODEL.R, MODEL.A, MODEL.C
PATTERNS = []


def _pattern(pid, name, tags, note, m, vars_, extra, **more):
    """A pattern is the model's anatomy with its own skin and words."""
    L = dict(id=pid, vars=vars_, extra=list(extra), **more)
    PATTERNS.append(dict(id=pid, name=name, family="Pattern", tags=tags, html=MODEL.render(L, m, f"diff-{pid}"), css=MODEL.look_css(L), note=note))


# ------------------------------------------------------------------ a contract clause: a page in a serif, one column, struck through and underlined
_pattern(
    "clause", "Contract clause", ["contract", "legal", "redline", "serif"],
    "One clause of a contract as a redline, on a page of its own. It starts in one column, the way a marked-up draft is read, and has no line numbers because clauses carry their own. Struck through is what went and underlined is what came.",
    dict(old=dict(name="Draft 2", date="3 June"), new=dict(name="Draft 3", date="9 June"), numbers=False, view="unified",
         rows=[S("7. Ending the agreement"),
               C("Either side may end this agreement with [[30 days']] written notice.", "Either side may end this agreement with [[60 days']] written notice."),
               C("Notice is sent by [[post]] to the address in clause 12.", "Notice is sent by [[email and post]] to the address in clause 12."),
               R("The supplier may end the agreement at once if a payment is late."),
               A("Fees paid for any time after the end date are refunded within 14 days.")]),
    "--_r: 4px; --_sh: var(--shadow-sm, 0 1px 2px rgba(16, 24, 40, 0.06)); --_add: transparent; --_del: transparent; --_py: 6px; --_px: 20px; "
    "--_addw: color-mix(in srgb, var(--success, #067647) 14%, var(--bg, #ffffff)); --_delw: color-mix(in srgb, var(--danger, #b42318) 12%, var(--bg, #ffffff));",
    [".{c}__table { border-block: calc(10px * var(--_k)) solid transparent; }  .{c}__text { " + MODEL.SERIF + " font-size: 15px; line-height: 24px; }  .{c}__tag { font-family: system-ui, sans-serif; }",
     ".{c}__del, .{c}__row--del .{c}__text { color: var(--_minus); text-decoration: line-through; }",
     ".{c}__ins, .{c}__row--add .{c}__text { color: var(--_plus); text-decoration: underline; text-decoration-thickness: 2px; text-underline-offset: 3px; }"])

# ------------------------------------------------------------------ a settings file: code on a dark surface, scrolls sideways, the unchanged run folded
_pattern(
    "config", "Settings file", ["config", "code", "monospace", "folded"],
    "A change to a settings file. Lines keep their spaces and scroll sideways inside a named frame, and the run of settings that did not change starts folded with its count. On its own dark surface with fixed inks, like the editor it came from.",
    dict(code=True, folded=True, old=dict(name="mail.conf, 10 May", date=""), new=dict(name="mail.conf, 16 May", date=""),
         rows=[S("# Outgoing mail"), C("send_limit_per_hour = [[200]]", "send_limit_per_hour = [[500]]"),
               S('from_name = "Support"'), S('reply_to = "help@example.test"'), S("retry_after_seconds = 90"), S("max_retries = 4"), S('footer = "templates/footer.txt"'),
               R("track_opens = true"), A("track_opens = false"), A('bounce_address = "bounces@mail.example.test"')]),
    MODEL.LOOKS[4]["vars"] + " --_r: 10px; --_py: 2px;",
    [".{c}__table { " + MODEL.MONO + " font-size: 13px; line-height: 20px; }"])

# ------------------------------------------------------------------ a price list: no fills, a bar and a sign beside each changed line
_pattern(
    "prices", "Price list", ["prices", "plans", "bars", "minimal"],
    "A price list before and after a change. No fills at all: a changed line has its sign and a bar beside it and the old and new price as struck-through and underlined words, so it still reads in greyscale. A rule under every line keeps the two sides level.",
    dict(old=dict(name="Prices until 30 June", date=""), new=dict(name="Prices from 1 July", date=""), numbers=False,
         rows=[S("Monthly plans"), C("Starter: [[$9]] a month", "Starter: [[$12]] a month"), S("Team: $29 a month"), C("Business: [[$79]] a month", "Business: [[$89]] a month"),
               R("Setup fee: $50, charged once"), A("Yearly plans: two months free")]),
    "--_bw: 0px; --_r: 0; --_add: transparent; --_del: transparent; --_py: 7px; --_px: 8px; --_sw: 28px;",
    [".{c}__scroll { border-block: 1px solid var(--_bd); }  .{c}__sign, .{c}__text, .{c}__void { border-block-end: 1px solid var(--_bd); }  .{c}__text { font-size: 15px; }",
     ".{c}__row--del .{c}__text.{c}__a, .{c}__row--chg .{c}__text.{c}__a { padding-inline-start: 10px; border-inline-start: 3px solid var(--_minus); }",
     ".{c}__row--add .{c}__text.{c}__b, .{c}__row--chg .{c}__text.{c}__b { padding-inline-start: 10px; border-inline-start: 3px solid var(--_plus); }"])

# ------------------------------------------------------------------ a change under review: one line selected, the reviewer's comment under it
_pattern(
    "review", "Review comment", ["review", "comment", "selected", "approval"],
    "A change waiting for approval, with one reviewer's comment on the line it is about. That line is the selected one (aria-current), with a rule above and below it across both versions, and the comment is a row of its own right under it.",
    dict(old=dict(name="Published", date="2 April"), new=dict(name="Your draft", date="today"), sel=2,
         comment=dict(at=2, who="Mina, support lead", text="Say which days count. People will ask if weekends do."),
         rows=[S("Delivery times"), S("Orders placed before 14:00 leave the same day."), C("Standard delivery takes [[3 to 5 days]].", "Standard delivery takes [[2 to 4 days]]."),
               S("Express delivery arrives the next working day."), A("We email a tracking link when the parcel leaves.")]),
    "--_gut: var(--bg-2, #f4f5f7); --_r: 10px;",
    [".{c}__remark { border-inline-start: 3px solid var(--accent, #2f62e8); background: color-mix(in srgb, var(--accent, #2f62e8) 7%, var(--bg, #ffffff)); }"])

STYLES = LOOK_STYLES + PATTERNS

# Curation (styles/_retired.py): styles that are dated, repeat another style's idea or belong to another component
# are taken off the page here. Their definitions stay above, so removing one line from the list brings one back.
import importlib.util as _ru
from pathlib import Path as _RP
_rs = _ru.spec_from_file_location("_retired", _RP(__file__).with_name("_retired.py"))
_retired = _ru.module_from_spec(_rs)
_rs.loader.exec_module(_retired)
STYLES = _retired.keep(COMPONENT["slug"], STYLES, globals().get("MODEL"), COMPONENT)
