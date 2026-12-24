"""Org charts, covered end to end. The anatomy, the six looks, every state and the edge cases live in
styles/_orgchart_model.py; tools/build.py renders them into the complete component page. STYLES keeps the default of
each look (for counts and styles.css) plus the one-job patterns below: the same anatomy with its own skin, its own
people and its own words. Every person, team and company is invented.

Without orgchart.js every one of them is the whole chart: nested lists with every branch open, names as links and
counts as text. The script only makes the counts fold their branches. Two patterns have nothing to fold and need no
script."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_orgchart_model", _P(__file__).with_name("_orgchart_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    roomy=True,  # the page shows two styles to a row: a chart needs room for three people side by side
    slug="orgchart",
    name="Org charts",
    short="Org charts",
    prefix="org",
    blurb="Who reports to whom, as real nested lists: each person a card, a count that folds the team, open roles in words.",
    families=MODEL.FAMILIES + ["Pattern"],
)

_ON = [p["id"] for p in MODEL.PARTS if p.get("on")]
LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "org chart", "team", "people"],
         html=MODEL.render(L, MODEL.compose(None, None, _ON), f"org-{L['id']}"), css=MODEL.look_css(L), note=L["note"], look=True)
    for L in MODEL.LOOKS
]

PATTERNS = []
_p = MODEL._p


def _pattern(pid, m, **look):
    """A pattern is the model's anatomy with its own skin: (html, css) for the pseudo-look pid."""
    L = dict(id=pid, **look)
    return MODEL.render(L, {**MODEL.compose(None, None, _ON), **m}, f"org-{pid}"), MODEL.look_css(L)


# ------------------------------------------------------------------ one person's place: the people above in a straight line, then their own reports
_html, _css = _pattern(
    "line", dict(title="Reporting line", sub="Priya Nair", count_on=False, nojs=True, current="priya", nodes=[
        _p("asha", "Asha Kumar", "Head of product", _p("dara", "Dara Obi", "Engineering lead", _p("priya", "Priya Nair", "Backend",
           _p("nia", "Nia Cole", "Backend, junior"), _p("sam", "Sam Reed", "Placement"))))]),
    lines=True,
    root="--_max: 360px; --_sel: transparent; --_gap: 8px; --_av: 32px; --_mid: 27px; --_cp: 6px 10px; --_cr: 12px; padding: calc(18px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 16px; background: var(--_bg);",
    rules=[".{c}__reports { padding: 0; } .{c}__card:not(:has(> .{c}__person[aria-current=\"true\"])) + .{c}__reports > .{c}__node:only-child::before { inset-block-start: calc(var(--_gap) * var(--_k) * -1 - 8px); inset-inline-start: 25px; inline-size: 0; block-size: calc(var(--_gap) * var(--_k) + 19px); border-block-end-width: 0; border-radius: 0; }",
           ".{c}__card:has(> .{c}__person[aria-current=\"true\"]) { --_fg: var(--bg, #ffffff); --_mut: " + MODEL._INV + "; --_ln: var(--bg, #ffffff); --_ring: var(--bg, #ffffff); background: var(--fg, #111318); color: var(--bg, #ffffff); }",
           ".{c}__card:has(> .{c}__person[aria-current=\"true\"]) + .{c}__reports { --_in: 40px; --_x: 25px; padding-inline-start: var(--_in); }"],
    print=".{c} { border: 0; } .{c}__card:has(> .{c}__person[aria-current=\"true\"]) { --_fg: #000000; --_mut: #444444; --_ln: #666666; background: none; color: #000000; outline: 2px solid #000000; }",
    forced=".{c}__card:has(> .{c}__person[aria-current=\"true\"]) { --_fg: CanvasText; --_mut: CanvasText; --_ln: CanvasText; --_ring: Highlight; background: Canvas; color: CanvasText; }")
PATTERNS.append(dict(
    id="line", name="Reporting line", family="Pattern", tags=["profile", "manager", "reports", "side panel"], html=_html, css=_css, js=False,
    note="One person's place, for a profile page or a side panel: the managers above in one straight line, the person in solid ink with aria-current, and their own reports below. The people beside them are left out, so there are no counts to get wrong and nothing to fold. No script.",
))

# ------------------------------------------------------------------ the whole company as six figures: teams, who leads them and how big they are
_TILE = ".{c}__reports > .{c}__node > .{c}__card"
_html, _css = _pattern(
    "company", dict(title="Who leads what", sub="118 people in 6 teams", avatars=False, nojs=True, nodes=[
        _p("runa", "Runa Vale", "Managing director",
           _p("engineering", "Engineering", "Dara Obi", size="42 people"), _p("support", "Support", "Elif Sahin", size="23 people"), _p("sales", "Sales", "Paul Renner", size="18 people"),
           _p("design", "Design", "Tomas Lind", size="14 people"), _p("product", "Product", "Asha Kumar", size="11 people"), _p("finance", "Finance", "Grace Adeyemi", size="9 people"))]),
    root="",
    rules=[".{c}__tree > .{c}__node > .{c}__card > .{c}__person > .{c}__who > .{c}__name { font-size: 22px; line-height: 28px; letter-spacing: -.02em; }",
           ".{c}__reports { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: calc(22px * var(--_k)) 20px; margin-block-start: calc(20px * var(--_k)); padding: 0; }",
           _TILE + " { grid-template: \"person\" \"also\" \"count\" / minmax(0, 1fr); padding-block-start: 8px; border-block-start: 1px solid var(--_fg); border-radius: 0; }",
           _TILE + " > .{c}__count { justify-content: flex-start; padding: 0; color: var(--_fg); font-size: 20px; font-weight: 600; line-height: 28px; letter-spacing: -.02em; text-align: start; }"],
    chart=[".{c}__reports { grid-template-columns: repeat(3, minmax(0, 1fr)); }"])
PATTERNS.append(dict(
    id="company", name="Company at a glance", family="Pattern", tags=["company", "departments", "headcount", "about"], html=_html, css=_css, js=False,
    note="A company too big to draw person by person: one level only, each team by name with its lead and its size as the largest figure. Each name links to that team's own chart. The sizes are written by you (size in the model) and should add up to the total beside the title. No script.",
))

# ------------------------------------------------------------------ a hiring plan: the people in place are quiet, the open roles stand out and link to the job
_ROWS = ":is(.{c}__tree, .{c}__reports--row) > .{c}__node > .{c}__card"
_html, _css = _pattern(
    "roles", dict(title="Platform hiring", avatars=False, nodes=[
        _p("nils", "Nils Berg", "Platform manager",
           _p("sana", "Sana Aziz", "Services lead", _p("leo", "Leo Hartmann", "Backend"), _p("backend", "Backend engineer", vac=True, when="from May", href="#")),
           _p("mobile", "Mobile lead", "", _p("hana", "Hana Mori", "Android"), _p("rui", "Rui Costa", "iOS"), vac=True, when="from April", href="#"),
           _p("vera", "Vera Novak", "Security lead", _p("security", "Security analyst", vac=True, when="from June", href="#")))]),
    region=True, lines=True, bp=440,
    root="--_in: 28px; --_x: 14px; --_mid: 17px; --_cp: 4px 8px; --_sel: transparent; --_cw: clamp(132px, " + MODEL._THIRD + ", 172px);",
    rules=[".{c}__card { border: 1px solid transparent; } .{c}__name { font-size: 13px; } .{c}__role { font-size: 12px; line-height: 16px; }",
           ".{c}__card--vacant { border: 1px dashed var(--accent, #2f62e8); background: color-mix(in srgb, var(--accent, #2f62e8) 9%, var(--bg, #ffffff)); } .{c}__card--vacant .{c}__role, .{c}__card--vacant .{c}__count { color: var(--_fg); }"],
    chart=MODEL.TOP_DOWN + [
        _ROWS + " { padding: 6px 4px 2px; } " + _ROWS + " > .{c}__person { padding-inline: 6px; } " + _ROWS + " > .{c}__count { justify-content: space-between; padding-inline: 6px; text-align: start; }",
        _ROWS + ":not(.{c}__card--vacant) { --_mut: " + MODEL._ON2 + "; background: var(--bg-2, #f4f5f7); }",
        ".{c}__reports:not(.{c}__reports--row) { --_in: 15px; --_x: 9px; --_cp: 4px 6px; }"],
    print=".{c}__card--vacant { border-color: #000000; background: none; }",
    forced=".{c}__card--vacant { border-color: Highlight; }")
PATTERNS.append(dict(
    id="roles", name="Open roles", family="Pattern", tags=["hiring", "vacancies", "planning", "headcount"], html=_html, css=_css,
    note="A hiring plan: the people in place are quiet grey cards and the open roles are the ones that stand out, with a dashed accent edge, the words “Open role” and when the job starts. Here an open role is a link, to the job. A vacant lead keeps the team below in place, and each count says how many of its places are open.",
))

# ------------------------------------------------------------------ a project across departments: one lead, and each member's own manager in words
_LEAD = ".{c}__tree > .{c}__node > .{c}__card"
_html, _css = _pattern(
    "project", dict(title="Checkout redesign", sub="6 people, March to June", also_on=True, s_reports=[["one", "{n} member"], ["other", "{n} members"]], nodes=[
        _p("grace", "Grace Adeyemi", "Project lead",
           _p("mina", "Mina Park", "Design, 3 days a week", also="Tomas Lind"), _p("jonas", "Jonas Weil", "Frontend", also="Dara Obi"), _p("priya", "Priya Nair", "Backend", also="Dara Obi"),
           _p("marco", "Marco Silva", "Support, 1 day a week", also="Elif Sahin"), _p("vera", "Vera Novak", "Security review", also="Nils Berg"))]),
    root="--_max: 520px; --_sel: transparent; --_av: 32px;",
    rules=[_LEAD + " { --_fg: var(--bg, #ffffff); --_mut: " + MODEL._INV + "; --_ln: var(--bg, #ffffff); --_ring: var(--bg, #ffffff); padding-block: 10px; padding-inline: 14px 8px; border: 1px solid transparent; border-radius: 12px; background: var(--fg, #111318); color: var(--bg, #ffffff); }",
           ".{c}__reports { column-gap: 24px; padding: 0 14px; } .{c}__reports > .{c}__node { padding-block: calc(8px * var(--_k)); border-block-end: 1px solid var(--line, #e5e7eb); } .{c}__reports .{c}__also { padding-block-end: 2px; }"],
    chart=[".{c}__reports { grid-template-columns: repeat(2, minmax(0, 1fr)); }"],
    print=_LEAD + " { --_fg: #000000; --_mut: #444444; --_ln: #666666; border-color: #000000; background: none; color: #000000; }",
    forced=_LEAD + " { --_fg: CanvasText; --_mut: CanvasText; --_ln: CanvasText; --_ring: Highlight; border-color: CanvasText; background: Canvas; color: CanvasText; }")
PATTERNS.append(dict(
    id="project", name="Project team", family="Pattern", tags=["project", "matrix", "second manager", "part time"], html=_html, css=_css,
    note="People borrowed from several departments for one piece of work: the project lead in a solid bar, the members in two columns, and on each card the manager they also report to, in words. A matrix without a single dotted line. The count in the bar folds the list.",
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
