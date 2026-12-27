"""Workflow builder, covered end to end. The anatomy, the six looks, every state and the edge cases live in
styles/_flow_model.py; tools/build.py renders them into the complete component page. STYLES keeps the default of each
look (for counts and styles.css) plus the one-job patterns below. The patterns are the same anatomy with their own skin
and words, so flow.js selects, moves and removes their steps without a line of extra script: lead routing with three
branches, an approval with a wait, a run of onboarding emails and a support escalation with a branch that ends.

It is a structured flow, not a free node graph: steps run top to bottom from one trigger and a condition splits into
named branches. The lines are CSS and follow from the nested lists. Nothing is dragged. Without flow.js the whole flow
is there to read and every step title is a link. Every workflow, team and name in the samples is invented."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_flow_model", _P(__file__).with_name("_flow_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    roomy=True,  # the page shows two styles to a row: two branches side by side need about 400px
    slug="flow",
    name="Workflow builder",
    short="Workflow builder",
    prefix="flow",
    blurb="Steps of an automation joined by lines: real nested lists, branches side by side, reorder by keyboard.",
    families=MODEL.FAMILIES + ["Pattern"],
)

LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "workflow", "automation", "steps"],
         html=MODEL.render(L, {}), css=MODEL.look_css(L), note=L["note"], look=True)
    for L in MODEL.LOOKS
]

S, Br = MODEL.S, MODEL.Br
TINT = MODEL.TINT
PATTERNS = []


def _pattern(pid, name, tags, note, m, root, rules, late=()):
    """A pattern is the model's anatomy with its own skin and words."""
    L = dict(id=pid, root=root, rules=list(rules), late=list(late))
    PATTERNS.append(dict(id=pid, name=name, family="Pattern", tags=tags, html=MODEL.render(L, m), css=MODEL.look_css(L), note=note))


# ------------------------------------------------------------------ lead routing: three named branches under one condition, narrow cards, accent lines
_pattern(
    "routing", "Lead routing", ["leads", "routing", "branches", "sales"],
    "A new lead goes one of three ways by plan, then every path tells sales. Three branches need room, so the cards are narrower and the canvas is a region that scrolls sideways when it must. One step still needs its setup.",
    dict(name="Lead routing", base="/flows/leads/step-", scroll=True, marks={"Ask for the plan": "setup"},
         steps=[S("trigger", "Form submitted", "Contact form"),
                S("condition", "Plan", "Checks the plan field",
                  Br("Pro", S("action", "Assign an owner", "Team: Sales")),
                  Br("Free", S("action", "Add to list", "Newsletter")),
                  Br("Otherwise", S("action", "Ask for the plan", "No email chosen"))),
                S("action", "Notify sales", "Channel: New leads")]),
    "--_canvas: var(--bg, #ffffff); --_rule: var(--accent, #2f62e8); --_w: 148px; --_c: 12px; --_r: 10px; --_e: 10px; --_in: 12px; ",
    [".{c}__scroll { border: 1px solid var(--line, #e5e7eb); } .{c}__icon { color: var(--_acc); } .{c}__label { border-color: transparent; background: var(--accent, #2f62e8); color: var(--on-accent, #ffffff); }"])

# ------------------------------------------------------------------ an approval: a wait, then yes or no, read-only, on grey tiles
_pattern(
    "approval", "Approval with a wait", ["approval", "delay", "expenses", "read-only"],
    "An expense waits for a manager, then goes one of two ways and is filed. It is shown to read, so there are no add buttons and the lines run straight from step to step. The workflow is paused, which the state says in words and the dashed lines repeat.",
    dict(name="Expense approval", base="/flows/expenses/step-", on=False, adds_on=False,
         steps=[S("trigger", "Expense submitted", "Over 500"),
                S("delay", "Wait for the manager", "Up to 2 days"),
                S("condition", "Approved", "The manager's answer",
                  Br("Yes", S("action", "Pay on the next run", "Payroll · monthly")),
                  Br("No", S("action", "Tell the requester", "Email: with the reason"))),
                S("action", "File the request", "Folder: Expenses")]),
    "--_canvas: var(--bg, #ffffff); --_card: var(--bg-2, #f4f5f7); --_edge: transparent; --_rule: color-mix(in srgb, var(--muted, #666e7b) 84%, var(--bg, #ffffff)); --_g: max(24px, calc(24px * var(--_k))); --_r: 8px; --_e: 8px; --_in: 12px; ",
    [".{c}__kind { font-weight: 600; text-transform: uppercase; letter-spacing: .04em; } .{c}__label { border-color: var(--_rule); background: var(--_canvas); }"])

# ------------------------------------------------------------------ onboarding emails: one straight run, slim rows, one step running
_pattern(
    "sequence", "Onboarding emails", ["onboarding", "email", "sequence", "delays"],
    "A straight run with no branches: an email, a wait, an email, a wait. The rows are slim so six steps stay in view, and the wait that is counting down says Running with a turning icon that holds still under reduced motion.",
    dict(name="Welcome emails", base="/flows/welcome/step-", marks={"Wait 5 days": "run"},
         steps=[S("trigger", "Account created", "Any plan"), S("action", "Send welcome email", "Template: Welcome"), S("delay", "Wait 2 days", "Skips weekends"),
                S("action", "Send setup tips", "Template: First project"), S("delay", "Wait 5 days", "Skips weekends"), S("action", "Ask for feedback", "Survey: 3 questions")]),
    "--_w: 248px; --_g: max(32px, calc(32px * var(--_k))); --_r: 22px; --_in: 16px; ",
    [".{c}__step { grid-template-columns: auto auto minmax(0, 1fr); padding: calc(7px * var(--_k)) 18px; } .{c}__icon { color: var(--_acc); }",
     ".{c}__sum { grid-column: 3; grid-row: 1; justify-self: end; text-align: end; } .{c}__title { grid-row: 2; }"])

# ------------------------------------------------------------------ a support escalation: one branch ends, one carries on, on a dark surface
_pattern(
    "escalation", "Ticket escalation", ["support", "escalation", "end", "dark"],
    "An urgent ticket waits half an hour. If someone answered, the flow stops at an End step and its line stops with it. If not, it pages the lead and carries on, so the lower bracket only reaches the branch that joins. The page step failed on its last run and says so.",
    dict(name="Urgent ticket escalation", base="/flows/support/step-", marks={"Page the on-call lead": "error"},
         steps=[S("trigger", "Ticket opened", "Priority: urgent"),
                S("delay", "Wait 30 minutes", "Office hours only"),
                S("condition", "Still unanswered", "No reply from the team",
                  Br("Yes", S("action", "Page the on-call lead", "Rota: Support")),
                  Br("No", S("end", "Stop here", "Nothing more to do"))),
                S("action", "Post in the team channel", "Channel: Support")]),
    "--_fg: #f2f4f5; --_mut: #b3bbc4; --_canvas: #1b1f2a; --_card: #262b38; --_edge: #454c5e; --_rule: #8b93a7; --_ring: #ffffff; --_sel: #ffd166; --_acc: #ffd166; --_warn: #ffc56b; --_err: #ff9a8f; --_r: 8px; --_e: 6px; ",
    [".{c}__scroll { border-radius: 12px; } .{c}__icon { color: var(--_acc); } .{c}__label { border-radius: 6px; }"])

STYLES = LOOK_STYLES + PATTERNS

# Curation (styles/_retired.py): styles that are dated, repeat another style's idea or belong to another component
# are taken off the page here. Their definitions stay above, so removing one line from the list brings one back.
import importlib.util as _ru
from pathlib import Path as _RP
_rs = _ru.spec_from_file_location("_retired", _RP(__file__).with_name("_retired.py"))
_retired = _ru.module_from_spec(_rs)
_rs.loader.exec_module(_retired)
STYLES = _retired.keep(COMPONENT["slug"], STYLES, globals().get("MODEL"), COMPONENT)
