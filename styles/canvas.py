"""Node canvas, covered end to end. The anatomy, the six looks, every state and the edge cases live in
styles/_canvas_model.py; tools/build.py renders them into the complete component page. STYLES keeps the default of each
look (for counts and styles.css) plus the one-job patterns below. The patterns are the same anatomy with their own skin
and words, so canvas.js moves and connects their steps without a line of extra script: a data pipeline with two
sources, an approval map shown read-only, support routing with three teams and an onboarding journey with a loop.

It is the free counterpart of Workflow builder (styles/flow.py): steps sit anywhere on a surface and lines are drawn
between them, so it can show a graph that is not top to bottom. The drawing is one SVG worked out from the positions,
so the whole diagram is there without canvas.js, and every step says its connections in words. Every pipeline, team and
name in the samples is invented."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_canvas_model", _P(__file__).with_name("_canvas_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    xl=True,  # four columns of steps need most of a page's width
    slug="canvas",
    name="Node canvas",
    short="Node canvas",
    prefix="canvas",
    blurb="Steps placed anywhere and joined by drawn lines: drag or use the keys to move and connect, read it as a list.",
    families=MODEL.FAMILIES + ["Pattern"],
)

LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "nodes", "diagram", "graph"],
         html=MODEL.render(L, {}, f"canvas-{L['id']}"), css=MODEL.look_css(L), note=L["note"], look=True)
    for L in MODEL.LOOKS
]

N, E = MODEL.N, MODEL.E
TINT = MODEL.TINT
PATTERNS = []


def _pattern(pid, name, tags, note, m, root, rules, late=(), **more):
    """A pattern is the model's anatomy with its own skin and words."""
    L = dict(id=pid, root=root, rules=list(rules), late=list(late), **more)
    PATTERNS.append(dict(id=pid, name=name, family="Pattern", tags=tags, html=MODEL.render(L, m, f"canvas-{pid}"), css=MODEL.look_css(L), note=note))


# ------------------------------------------------------------------ a data pipeline: two ways in, one way out, accent lines, kinds renamed
_pattern(
    "pipeline", "Data pipeline", ["data", "pipeline", "etl", "sources"],
    "Two sources feed one clean-up step, which is joined with a second table and loaded. Two ways into one step is the shape a top-to-bottom flow can't draw. The kinds are renamed for data work, and the join failed on its last run and says so.",
    dict(name="Nightly sales load", base="/pipelines/sales/", marks={"p4": "error"},
         kinds=dict(trigger="Source", condition="Check", action="Transform", delay="Schedule", end="Destination"),
         nodes=[N("p1", "trigger", "Orders table", "Shop database", 0, 0), N("p2", "trigger", "Refunds file", "CSV · daily at 02:00", 0, 144),
                N("p3", "action", "Clean and merge", "Drop test orders", 216, 72), N("p4", "action", "Join with customers", "Key: customer ID", 432, 72),
                N("p5", "end", "Sales warehouse", "Table: daily_sales", 648, 72)],
         edges=[E("p1", "p3"), E("p2", "p3"), E("p3", "p4"), E("p4", "p5")]),
    "--_canvas: var(--bg, #ffffff); --_rule: var(--accent, #2f62e8); --_sel: var(--fg, #111318); --_l: 2px; --_r: 8px; ",
    [".{c}__scroll { border: 1px solid var(--line, #e5e7eb); border-radius: 12px; } .{c}__icon { color: var(--_acc); } .{c}__kind { font-weight: 600; text-transform: uppercase; letter-spacing: .04em; } .{c}__port::before { border-color: var(--_acc); }"],
    w=160)

# ------------------------------------------------------------------ an approval map: read-only, grey tiles, labelled lines
_pattern(
    "approval", "Approval map", ["approval", "expenses", "read-only", "labels"],
    "Who signs off an expense, shown to read: no ports, no handles, and the state says Read only. The lines out of each decision carry their answer as a label, and the same words are in each step's connections for a screen reader.",
    dict(name="Expense approval", base="/maps/expenses/", readonly=True,
         nodes=[N("a1", "trigger", "Expense submitted", "Over 500", 0, 80), N("a2", "condition", "Manager approves", "Within 2 days", 216, 80),
                N("a3", "condition", "Finance approves", "Over 5,000 only", 432, 0), N("a4", "action", "Tell the requester", "Email: with the reason", 432, 168),
                N("a5", "end", "Pay on the next run", "Payroll · monthly", 648, 0)],
         edges=[E("a1", "a2"), E("a2", "a3", "Yes"), E("a2", "a4", "No"), E("a3", "a5", "Yes"), E("a3", "a4", "No")]),
    "--_canvas: var(--bg, #ffffff); --_card: var(--bg-2, #f4f5f7); --_edge: transparent; --_rule: color-mix(in srgb, var(--muted, #666e7b) 84%, var(--bg, #ffffff)); --_r: 8px; ",
    [".{c}__scroll { border: 1px solid var(--line, #e5e7eb); border-radius: 12px; } .{c}__label { border-color: var(--_rule); background: var(--_canvas); }"],
    w=160)

# ------------------------------------------------------------------ support routing: one step fans out to three teams, on a dark surface
_pattern(
    "support", "Support routing", ["support", "routing", "teams", "dark"],
    "A new ticket is sorted, then goes to one of three teams, and every team closes it the same way. Three lines leave one port and three arrive at another. One team's step still needs its setup, which the card says in words.",
    dict(name="Ticket routing", base="/maps/tickets/", marks={"s4": "setup"},
         nodes=[N("s1", "trigger", "Ticket opened", "Any channel", 0, 136), N("s2", "condition", "Topic", "Read from the form", 216, 136),
                N("s3", "action", "Billing team", "Queue: Accounts", 480, 0), N("s4", "action", "Technical team", "No queue chosen", 480, 136),
                N("s5", "action", "Onboarding team", "Queue: Setup", 480, 280), N("s6", "end", "Close the ticket", "After the reply", 696, 136)],
         edges=[E("s1", "s2"), E("s2", "s3", "Billing"), E("s2", "s4", "Technical"), E("s2", "s5", "Setup"), E("s3", "s6"), E("s4", "s6"), E("s5", "s6")]),
    "--_fg: #f2f4f5; --_mut: #b3bbc4; --_canvas: #1b1f2a; --_card: #262b38; --_edge: #6b7590; --_rule: #8b93a7; --_ring: #ffffff; --_sel: #ffd166; --_acc: #ffd166; --_warn: #ffc56b; --_err: #ff9a8f; --_r: 8px; ",
    [".{c}__scroll { border-radius: 12px; } .{c}__icon { color: var(--_acc); } .{c}__label { border-radius: 6px; }"],
    w=160)

# ------------------------------------------------------------------ an onboarding journey: a loop back to an earlier step, round cards, dashed lines
_pattern(
    "journey", "Onboarding journey", ["onboarding", "journey", "loop", "email"],
    "A new account gets a welcome, a wait and a check. If they have not signed in, a reminder goes out and the line swings back to the wait: a loop, which only a free canvas can draw. The lines are dashed and the cards are round.",
    dict(name="First week", base="/maps/first-week/",
         nodes=[N("j1", "trigger", "Account created", "Any plan", 0, 0), N("j2", "delay", "Wait 2 days", "Skips weekends", 216, 0),
                N("j3", "condition", "Has signed in", "In the last 2 days", 432, 0), N("j4", "action", "Send a reminder", "Template: Come back", 432, 168),
                N("j5", "end", "Send setup tips", "Template: First project", 648, 0)],
         edges=[E("j1", "j2"), E("j2", "j3"), E("j3", "j5", "Yes"), E("j3", "j4", "No"), E("j4", "j2")]),
    "--_l: 2px; --_dash: 6 6; --_r: 22px; ",
    [".{c}__node { padding-inline: 16px; } .{c}__icon { color: var(--_acc); }"],
    w=160)

STYLES = LOOK_STYLES + PATTERNS

# Curation (styles/_retired.py): styles that are dated, repeat another style's idea or belong to another component
# are taken off the page here. Their definitions stay above, so removing one line from the list brings one back.
import importlib.util as _ru
from pathlib import Path as _RP
_rs = _ru.spec_from_file_location("_retired", _RP(__file__).with_name("_retired.py"))
_retired = _ru.module_from_spec(_rs)
_rs.loader.exec_module(_retired)
STYLES = _retired.keep(COMPONENT["slug"], STYLES, globals().get("MODEL"), COMPONENT)
