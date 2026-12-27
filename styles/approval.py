"""Approval chains, covered end to end. The anatomy, the six looks, every state and the edge cases live in
styles/_approval_model.py; tools/build.py renders them into the complete component page. STYLES keeps one chain per
look (for counts and styles.css) plus the patterns below: the same chain at work, each with its own drawing."""
import importlib.util as _u
import re as _re
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_approval_model", _P(__file__).with_name("_approval_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    roomy=True,
    slug="approval",
    name="Approval chains",
    short="Approval chain",
    prefix="approval",
    blurb="Who has signed, who has it now and who is next, with Approve and Send back in the same place.",
    families=MODEL.FAMILIES + ["Pattern"],
)

LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "approve", "approval", "sign-off", "workflow", "steps"],
         html=MODEL.render(L, MODEL.compose(None, None, [p["id"] for p in MODEL.PARTS if p.get("on")]), L["id"]),
         css=MODEL.look_css(L), note=L["note"], look=True, wide=True)
    for L in MODEL.LOOKS
]

# ------------------------------------------------------------------ patterns
_BYSCRIPT = {"ask", "field", "input", "pick", "bad", "note", "undo", "cancel", "when"}   # parts approval.js adds


def _trim(css, html):
    """Only the rules for parts this pattern has, or approval.js can add to it."""
    has = set(_re.findall(r"approval-[a-z]+__([a-z]+)", html)) | _BYSCRIPT
    out = []
    for line in css.split("\n"):
        kept = [r for r in _re.split(r"(?<=\})  (?=[.@])", line) if r.startswith("@") or set(_re.findall(r"approval-[a-z]+__([a-z]+)", r.split("{")[0])) <= has]
        if kept:
            out.append("  ".join(kept))
    return "\n".join(out)


def _pattern(id, name, m, rules, note, tags, edit=None):
    look = dict(id=id, rules=rules)
    c = f"approval-{id}"
    html = MODEL.render(look, m, c)
    if edit:
        html = edit(html, c)
    return dict(id=id, name=name, family="Pattern", wide=True, tags=["pattern"] + tags, html=html, css=_trim(MODEL.look_css(look), html), note=note)


_st = MODEL._st
_BOX = "border: 1px solid var(--line, #e5e7eb); border-radius: 20px; background: var(--bg, #ffffff);"

# 1. An expense claim: what it is for stands above the people who decide
_LINES = [("Train, return", "£186"), ("Hotel, 2 nights", "£264"), ("Dinner with Harbour & Co", "£92")]


def _claim(html, c):
    rows = "".join(f'<div class="{c}__line"><dt>{k}</dt><dd class="{c}__num">{v}</dd></div>' for k, v in _LINES)
    html = html.replace(f'  <ol class="{c}__steps">', f'  <p class="{c}__sum">£542</p>\n  <dl class="{c}__lines">{rows}</dl>\n  <ol class="{c}__steps">')
    return html


# 2. A contract: everyone signs in a box of their own
# 3. A queue: three requests, each with its chain as one short bar
_QUEUE = [("Laptop for Hana", "£1,420", ["approved", "waiting", "next"], ["Priya Nair", "Mateo Ruiz", "Jonas Weber"]),
          ("Figma seats, 5 more", "£900 a year", ["approved", "approved", "waiting"], ["Priya Nair", "Amara Okafor", "Mateo Ruiz"]),
          ("Conference in Porto", "£2,150", ["waiting", "next", "next"], ["Mateo Ruiz", "Amara Okafor", "Jonas Weber"])]
_W = dict(approved="Approved", waiting="Waiting", next="Next")


def _queue_html(c):
    out = [f'<div class="{c}">', f'  <h3 class="{c}__top">Waiting for you</h3>']
    for t, sub, st, who in _QUEUE:
        now = who[st.index("waiting")]
        li = "".join(f'<li class="{c}__step" data-is="{s}"' + (' aria-current="step"' if s == "waiting" else "") + f'><b class="{c}__name">{n}</b> <span class="{c}__is">{_W[s]}</span></li>' for s, n in zip(st, who))
        out.append(f'''  <section class="{c}__item" aria-label="{t}" data-ug="approval" data-state="open">
    <div class="{c}__what"><h4 class="{c}__title">{t}</h4><p class="{c}__sub">{sub}</p></div>
    <ol class="{c}__steps">{li}</ol>
    <p class="{c}__status" role="status">Waiting for {now}</p>
    <form class="{c}__form">
      <div class="{c}__acts"><button class="{c}__btn {c}__back" type="submit" name="decision" value="back" aria-label="Send back {t}">Send back</button><button class="{c}__btn {c}__approve" type="submit" name="decision" value="approve" aria-label="Approve {t}">Approve</button></div>
    </form>
  </section>''')
    return "\n".join(out + ["</div>"])


def _queue_css(c):
    base = MODEL.look_css(dict(id="queue", rules=[])).split("\n")
    keep = [x for x in base if x.startswith((f".{c} {{", f".{c}__form", f".{c}__field", f".{c}__pick", f".{c}__bad", f".{c}__btn", f".{c}__approve"))]
    return "\n".join(keep + [
        f".{c} {{ {_BOX} overflow: hidden; }}  .{c}__top {{ margin: 0; padding: 20px 24px 12px; font-size: 17px; line-height: 24px; }}",
        f".{c}__item {{ display: grid; grid-template-columns: minmax(0, 1fr) auto; align-items: center; gap: 8px 24px; padding: 16px 24px; border-block-start: 1px solid var(--_line); }}",
        f".{c}__title, .{c}__sub, .{c}__status {{ margin: 0; font-size: 14px; font-weight: 400; }}  .{c}__title {{ font-weight: 600; }}  .{c}__sub, .{c}__status {{ color: var(--_muted); font-size: 13px; }}  .{c}__what {{ display: flex; flex-wrap: wrap; gap: 0 10px; }}",
        # the whole chain in one bar: a part for each person; the words stay for screen readers, and the line below says who
        f".{c}__steps {{ display: flex; gap: 3px; margin: 0; padding: 0; list-style: none; align-self: end; }}  .{c}__step {{ position: relative; flex: 1; height: 6px; overflow: hidden; border-radius: 3px; background: var(--_line); font-size: 0; transition: background-color .25s; }}  .{c}__note {{ display: none; }}",
        f".{c}__step[data-is=\"approved\"] {{ background: var(--_good); }}  .{c}__step[data-is=\"waiting\"] {{ background: linear-gradient(90deg, var(--_press) 50%, color-mix(in srgb, var(--_press) 30%, var(--_paper)) 50%); }}  .{c}__step[data-is=\"returned\"] {{ background: var(--_bad); }}",
        f".{c}__form {{ grid-column: 2; grid-row: 1 / span 3; margin: 0; }}  .{c}__item:has(.{c}__ask:not([hidden])) .{c}__form {{ grid-column: 1 / -1; grid-row: auto; padding-block-start: 10px; }}",
        f".{c}__acts {{ display: flex; justify-content: end; gap: 6px; }}  .{c}__btn {{ min-height: 36px; padding-inline: 14px; border-color: var(--_line); border-radius: 999px; }}",
        f"@container (max-width: 519px) {{ .{c}__item {{ grid-template-columns: minmax(0, 1fr); gap: 8px; padding-inline: 20px; }} .{c}__what, .{c}__status, .{c}__form {{ grid-area: auto; }} .{c}__steps {{ align-self: auto; }} .{c}__form {{ margin-block-start: 6px; }} .{c}__btn {{ flex: 1; min-height: 44px; }} }}",
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__step, .{c}__btn {{ transition: none; transform: none; }} }}",
        f"@media (forced-colors: active) {{ .{c}__step {{ border: 1px solid CanvasText; }} .{c}__step[data-is=\"approved\"] {{ background: CanvasText; forced-color-adjust: none; }} .{c}__btn {{ border: 1px solid ButtonText; }} .{c}__step[aria-current] {{ border-color: Highlight; }} }}",
    ])


PATTERNS = [
    _pattern("claim", "Expense claim", dict(title="Harbour visit", status="Waiting for Mateo Ruiz", steps=[
            _st("Priya Nair", "Team lead", "PN", "approved", "Approved", "Mon 09:12"), _st("Mateo Ruiz", "Manager", "MR", "waiting", "Waiting", "Since Mon"), _st("Jonas Weber", "Finance, pays it out", "JW", "next", "Next")]), [
        ".{c} { max-width: 420px; margin-inline: auto; padding: 24px; " + _BOX + " }  .{c}__head { margin-block-end: 6px; }",
        ".{c}__sum { margin: 0; font-size: 40px; font-weight: 600; line-height: 48px; letter-spacing: -.03em; }",
        ".{c}__lines { display: grid; gap: 8px; margin: 14px 0 22px; padding-block-end: 20px; border-block-end: 1px dashed var(--_line); color: var(--_muted); }  .{c}__line { display: flex; justify-content: space-between; gap: 16px; }  .{c}__num { margin: 0; color: var(--_fg); font-variant-numeric: tabular-nums; }",
        ".{c}__acts { display: grid; grid-auto-flow: column; grid-auto-columns: 1fr; }  .{c}__btn { min-height: 44px; border-radius: 12px; }"],
        "The amount and what it was spent on, then the people. Everything needed to decide is on one card.", ["expense", "claim", "finance", "receipt"], _claim),
    _pattern("contract", "Contract signatures", dict(title="Supply agreement, Harbour & Co", status="Waiting for Mateo Ruiz", approve="Sign", steps=[
            _st("Aiko Tanaka", "Prepared by", "AT", "approved", "Signed", "3 June"), _st("Priya Nair", "Legal", "PN", "approved", "Signed", "4 June"),
            _st("Mateo Ruiz", "Director", "MR", "waiting", "Waiting", "Since 4 June"), _st("Lena Fischer", "Harbour & Co", "LF", "next", "Next")]), [
        ".{c} { padding: 28px; " + _BOX + " border-radius: 6px; }  .{c}__title { font-size: 19px; }",
        ".{c}__steps { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 24px 28px; }  .{c}__step { grid-template-columns: minmax(0, 1fr) auto; padding: 0; }  .{c}__step::before { display: none; }  .{c}__face { display: none; }",
        # the line people sign on: a name in ink once it is signed, empty until then
        ".{c}__who { grid-column: 1 / -1; display: flex; flex-direction: column-reverse; }  .{c}__name { display: flex; align-items: end; min-height: 52px; padding-block-end: 6px; border-block-end: 1px solid var(--_edge); font-weight: 500; }  .{c}__role { padding-block-start: 6px; }",
        ".{c}__who .{c}__role { order: -1; }  .{c}__step[data-is=\"approved\"] .{c}__name { font-family: \"Snell Roundhand\", \"Segoe Script\", \"Apple Chancery\", \"URW Chancery L\", cursive; font-size: 25px; font-weight: 400; line-height: 30px; }  .{c}__step[data-is=\"next\"] .{c}__name { border-block-end-style: dashed; color: var(--_muted); }  .{c}__step[data-is=\"waiting\"] .{c}__name { border-block-end: 2px solid var(--_run); }",
        ".{c}__said { grid-column: 1 / -1; display: flex; gap: 6px; justify-content: start; font-size: 13px; }  .{c}__note { grid-column: 1 / -1; }",
        "@container (max-width: 419px) { .{c}__steps { grid-template-columns: minmax(0, 1fr); gap: 18px; } }"],
        "A line for each signature, in the order they sign. A signed name turns into handwriting.", ["contract", "signature", "legal", "agreement"], lambda h, c: h),
    dict(id="queue", name="Approval queue", family="Pattern", wide=True, tags=["pattern", "queue", "inbox", "requests", "list"], html=_queue_html("approval-queue"), css=_queue_css("approval-queue"),
         note="Several requests in one list. Each chain is one short bar with the name of the person it waits on, and each has its own Undo."),
]
STYLES = LOOK_STYLES + PATTERNS

# Curation (styles/_retired.py): styles that are dated, repeat another style's idea or belong to another component
# are taken off the page here. Their definitions stay above, so removing one line from the list brings one back.
import importlib.util as _ru
from pathlib import Path as _RP
_rs = _ru.spec_from_file_location("_retired", _RP(__file__).with_name("_retired.py"))
_retired = _ru.module_from_spec(_rs)
_rs.loader.exec_module(_retired)
STYLES = _retired.keep(COMPONENT["slug"], STYLES, globals().get("MODEL"), COMPONENT)
