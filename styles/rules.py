"""Rule builders, covered end to end. The anatomy, the six looks, every state and the edge cases live in
styles/_rules_model.py; tools/build.py renders them into the complete component page. STYLES keeps one rule per look
(for counts and styles.css) plus the patterns below: rules at work, each with its own drawing."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_rules_model", _P(__file__).with_name("_rules_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    roomy=True,
    slug="rules",
    name="Rule builders",
    short="Rule builder",
    prefix="rules",
    blurb="When this is true, do that: conditions in plain words, groups, and what the rule catches now.",
    families=MODEL.FAMILIES + ["Pattern"],
)

LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "rule", "condition", "automation", "if", "then", "logic"],
         html=MODEL.render(L, MODEL.compose(None, None, [p["id"] for p in MODEL.PARTS if p.get("on")]), L["id"]),
         css=MODEL.look_css(L), note=L["note"], look=True, wide=True)
    for L in MODEL.LOOKS
]

# ------------------------------------------------------------------ patterns
_BOX = "box-sizing: border-box; width: 100%; padding: 24px; border: 1px solid var(--line, #e5e7eb); border-radius: 20px; background: var(--bg, #ffffff); box-shadow: 0 1px 2px rgba(16, 24, 40, .04); color: var(--fg, #111318); font-size: 14px; line-height: 20px;"
_RING = "outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px;"
_EDGE = "color-mix(in srgb, var(--muted, #666e7b) 70%, var(--bg, #ffffff))"
_PICK = ("appearance: none; box-sizing: border-box; min-height: 40px; margin: 0; padding: 0 30px 0 12px; border: 1px solid " + _EDGE + "; border-radius: 10px; background: linear-gradient(45deg, transparent 50%, var(--muted, #666e7b) 50%) calc(100% - 17px) 52% / 5px 5px no-repeat, linear-gradient(135deg, var(--muted, #666e7b) 50%, transparent 50%) calc(100% - 12px) 52% / 5px 5px no-repeat, var(--bg, #ffffff); "
         "color: inherit; font: inherit; cursor: pointer; transition: border-color .15s;")

# 1. An alert in one sentence, with the days it would have spoken up
_DAYS = [62, 58, 66, 71, 64, 69, 73, 41, 60, 65, 70, 68, 38, 57]
c = "rules-alert"
_opt = lambda *x: "".join(f"<option>{o}</option>" for o in x)
PATTERNS = [dict(
    id="alert", name="Alert in a sentence", family="Pattern", wide=True, tags=["pattern", "alert", "threshold", "monitoring", "notification"],
    html=f'''<form class="{c}" aria-label="Alert">
  <p class="{c}__say">Tell me when <label class="{c}__pick"><span class="{c}__sr">What</span><select class="{c}__in">{_opt("sign-ups", "revenue", "errors")}</select></label> fall below <input class="{c}__in {c}__num" type="text" inputmode="decimal" value="50" aria-label="Limit" aria-describedby="{c}-note" autocomplete="off"> in <label class="{c}__pick"><span class="{c}__sr">How often</span><select class="{c}__in">{_opt("a day", "a week")}</select></label></p>
  <div class="{c}__plot" role="img" aria-label="Sign-ups in the last 14 days. Two days were below 50.">{"".join(f'<span class="{c}__day{f" {c}__day--low" if v < 50 else ""}" style="height: {v}%"></span>' for v in _DAYS)}<span class="{c}__limit" style="bottom: 50%"></span></div>
  <div class="{c}__foot"><p class="{c}__note" id="{c}-note">Twice in the last 14 days</p><button class="{c}__go" type="submit">Turn on</button></div>
</form>''',
    css="\n".join([
        f".{c} {{ {_BOX} max-width: 520px; margin-inline: auto; }}",
        f".{c}__pick {{ position: relative; }}  .{c}__sr {{ position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }}",
        f".{c}__say {{ margin: 0; font-size: 20px; font-weight: 550; line-height: 46px; letter-spacing: -.01em; }}",
        f".{c}__in {{ appearance: none; box-sizing: border-box; min-height: 36px; margin: 0; padding: 0 10px; border: 0; border-radius: 9px; background: color-mix(in srgb, var(--accent, #2f62e8) 11%, var(--bg, #ffffff)); color: color-mix(in srgb, var(--accent, #2f62e8) 82%, var(--fg, #111318)); font: inherit; line-height: 28px; cursor: pointer; transition: background-color .15s; }}  .{c}__num {{ width: 56px; text-align: center; cursor: text; }}",
        f".{c}__in:hover {{ background: color-mix(in srgb, var(--accent, #2f62e8) 18%, var(--bg, #ffffff)); }}",
        f".{c}__in:focus-visible {{ {_RING} }}",
        # the days, and the line that was asked for; a day under it is solid
        f".{c}__plot {{ position: relative; display: flex; align-items: end; gap: 6px; height: 120px; margin-block: 24px 16px; }}  .{c}__day {{ flex: 1; border-radius: 4px 4px 0 0; background: color-mix(in srgb, var(--fg, #111318) 13%, transparent); }}  .{c}__day--low {{ background: var(--danger, #b42318); }}  .{c}__limit {{ position: absolute; inset-inline: 0; border-block-start: 1.5px dashed var(--fg, #111318); }}",
        f".{c}__foot {{ display: flex; align-items: center; justify-content: space-between; gap: 16px; }}  .{c}__note {{ margin: 0; color: var(--muted, #666e7b); }}  .{c}__go {{ min-height: 40px; padding: 0 18px; border: 0; border-radius: 10px; background: var(--accent, #2f62e8); color: var(--on-accent, #ffffff); font: inherit; font-weight: 600; cursor: pointer; transition: background-color .15s; }}",
        f".{c}__go:hover {{ background: color-mix(in srgb, var(--accent, #2f62e8) 88%, var(--fg, #111318)); }}",
        f".{c}__go:focus-visible {{ {_RING} }}",
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__in, .{c}__go {{ transition: none; }} }}",
        f"@media (forced-colors: active) {{ .{c}__in, .{c}__go {{ border: 1px solid ButtonText; }} .{c}__day {{ background: GrayText; forced-color-adjust: none; }} .{c}__day--low {{ background: Highlight; }} }}",
    ]),
    note="The whole rule is one sentence. The bars show the days it would have spoken up, so the limit is easy to set.")]

# 2. An order: the first rule that fits decides, and everything else has somewhere to go
c = "rules-route"
_ROUTE = [("Amount is over £5,000", 0), ("Category is Software", 1), ("Team is Design or Sales", 2)]
_WHO = ["Jonas Weber", "Amara Okafor", "Mateo Ruiz", "Priya Nair"]
_id = lambda t: f"{c}-" + t.split()[0].lower()
_who = lambda i, t: f'<select class="{c}__in" aria-labelledby="{_id(t)}">' + "".join(f'<option{" selected" if j == i else ""}>{w}</option>' for j, w in enumerate(_WHO)) + "</select>"
PATTERNS.append(dict(
    id="route", name="First match wins", family="Pattern", wide=True, tags=["pattern", "routing", "assign", "priority", "order"],
    html=f'''<form class="{c}" aria-label="Who approves an expense">
  <h3 class="{c}__title">Who approves an expense</h3>
  <ol class="{c}__list">
''' + "\n".join(f'    <li class="{c}__row"><span class="{c}__text" id="{_id(t)}">{t}</span> {_who(i, t)}</li>' for t, i in _ROUTE) + f'''
    <li class="{c}__row {c}__row--else"><span class="{c}__text" id="{_id("Everything")}">Everything else</span> {_who(3, "Everything else")}</li>
  </ol>
</form>''',
    css="\n".join([
        f".{c} {{ {_BOX} max-width: 520px; margin-inline: auto; container-type: inline-size; }}  .{c}__title {{ margin: 0 0 12px; font-size: 18px; font-weight: 650; line-height: 26px; letter-spacing: -.015em; }}",
        f".{c}__list {{ margin: 0; padding: 0; list-style: none; counter-reset: r; }}",
        # the numbers stand on one line that is read from the top; the last stop is hollow
        f".{c}__row {{ position: relative; display: grid; grid-template-columns: minmax(0, 1fr) 168px; align-items: center; gap: 12px; padding-block: 8px; padding-inline-start: 40px; }}  .{c}__row::before {{ counter-increment: r; content: counter(r); position: absolute; inset-inline-start: 0; z-index: 1; display: grid; place-items: center; width: 26px; height: 26px; border-radius: 50%; background: var(--fg, #111318); color: var(--bg, #ffffff); font-size: 13px; font-weight: 600; }}  .{c}__row:not(:last-child)::after {{ content: \"\"; position: absolute; inset-block: 50% -50%; inset-inline-start: 12px; width: 2px; background: var(--line, #e5e7eb); }}",
        f".{c}__row--else {{ color: var(--muted, #666e7b); }}  .{c}__row--else::before {{ content: \"\"; box-sizing: border-box; border: 2px solid {_EDGE}; background: var(--bg, #ffffff); }}  .{c}__text {{ font-weight: 500; }}",
        f".{c}__in {{ {_PICK} width: 100%; }}",
        f".{c}__in:hover {{ border-color: var(--fg, #111318); }}",
        f".{c}__in:focus-visible {{ {_RING} }}",
        f"@container (max-width: 399px) {{ .{c}__row {{ grid-template-columns: minmax(0, 1fr); gap: 6px; }} .{c}__row::before {{ inset-block-start: 6px; }} .{c}__row:not(:last-child)::after {{ inset-block: 20px -10px; }} .{c}__in {{ min-height: 44px; }} }}",
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__in {{ transition: none; }} }}",
        f"@media (forced-colors: active) {{ .{c}__in {{ border: 1px solid ButtonText; }} .{c}__row::before {{ border: 1px solid CanvasText; }} .{c}__row:not(:last-child)::after {{ background: CanvasText; forced-color-adjust: none; }} }}",
    ]),
    note="Read from the top; the first line that fits decides. “Everything else” is always there, so nothing is left without a person."))

# 3. An audience: the same builder, with the number of people as the headline
_F, _r = MODEL._f, MODEL._r
_AUD = dict(title="Weekly tips", w_when="People where", w_empty="Everyone.", w_then="Send", add_group="Group", count="412 of 3,180 people", title_on=False,
            fields=[_F("plan", "Plan", "choice", "Free|Team|Business"), _F("seen", "Last seen", "date"), _F("invites", "Invites sent", "number"), _F("country", "Country", "choice", "India|Portugal|Japan")],
            rows=[_r("plan", "is", "Free"), _r("invites", "under", "3")], acts=[_F("mail", "The email", "choice", "Weekly tips|What’s new"), _F("tip", "A tip in the app", "")], do=[_r("mail", "", "Weekly tips")])
_look = dict(id="audience", rules=[
    ".{c} { display: flex; flex-direction: column; padding: 24px; border: 1px solid var(--line, #e5e7eb); border-radius: 20px; background: var(--bg, #ffffff); box-shadow: 0 1px 2px rgba(16, 24, 40, .04); }  .{c}__part--then { margin-block-start: 14px; padding-block-start: 14px; border-block-start: 1px solid var(--line, #e5e7eb); }",
    ".{c}__foot { order: -1; margin: 0 0 14px; }  .{c}__count { color: var(--_fg); font-size: 34px; font-weight: 650; line-height: 42px; letter-spacing: -.03em; }  .{c}__count--bad { color: var(--_bad); font-size: 20px; }"])
PATTERNS.append(dict(id="audience", name="Audience", family="Pattern", wide=True, tags=["pattern", "audience", "segment", "campaign", "email", "people"],
                     html=MODEL.render(_look, _AUD, "rules-audience"), css=MODEL.look_css(_look),
                     note="The same builder for choosing people. How many it reaches is the headline and changes with every condition."))
STYLES = LOOK_STYLES + PATTERNS

# Curation (styles/_retired.py): styles that are dated, repeat another style's idea or belong to another component
# are taken off the page here. Their definitions stay above, so removing one line from the list brings one back.
import importlib.util as _ru
from pathlib import Path as _RP
_rs = _ru.spec_from_file_location("_retired", _RP(__file__).with_name("_retired.py"))
_retired = _ru.module_from_spec(_rs)
_rs.loader.exec_module(_retired)
STYLES = _retired.keep(COMPONENT["slug"], STYLES, globals().get("MODEL"), COMPONENT)
