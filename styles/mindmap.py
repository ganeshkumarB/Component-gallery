"""Mind maps, covered end to end. The anatomy, the six looks, every state and the edge cases live in
styles/_mindmap_model.py; tools/build.py renders them into the complete component page. STYLES keeps the default of each
look (for counts and styles.css) plus the one-job patterns below. The patterns are the same anatomy with their own skin,
layout and words, so mindmap.js folds their branches without a line of extra script: a launch plan on cards, meeting
notes in one direction, a chapter summary down a spine and the themes of a study.

A map here is for reading: nothing is dragged, added or zoomed. Without mindmap.js every map is open and every branch
name is text. Every plan, team, lesson and finding in the samples is invented."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_mindmap_model", _P(__file__).with_name("_mindmap_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    roomy=True,  # the page shows two styles to a row: a map with two sides needs about 400px
    slug="mindmap",
    name="Mind maps",
    short="Mind maps",
    prefix="mind",
    blurb="One topic and its branches at a glance: real nested lists joined by CSS lines, for reading, not editing.",
    families=MODEL.FAMILIES + ["Pattern"],
)

LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "mind map", "ideas", "branches"],
         html=MODEL.render(L, {}), css=MODEL.look_css(L), note=L["note"], look=True)
    for L in MODEL.LOOKS
]

B = MODEL.B
PATTERNS = []


def _pattern(pid, name, tags, note, m, sides, line, root, rules, room=()):
    """A pattern is the model's anatomy with its own layout, skin and words."""
    L = dict(id=pid, sides=sides, line=line, root=root, rules=rules, map=list(room))
    PATTERNS.append(dict(id=pid, name=name, family="Pattern", tags=tags, html=MODEL.render(L, m), css=MODEL.look_css(L), note=note))


# ------------------------------------------------------------------ a launch plan: workstreams as white cards on a grey panel, one task open
_pattern(
    "launch", "Launch plan", ["launch", "plan", "workstreams", "cards"],
    "The workstreams of a launch as cards on a soft panel, with the date under the topic. Five branches show how uneven sides stay centred. Each task links to its page and the one that is open is a solid block.",
    dict(topic="Mobile app launch", sub="Due 14 May", sub_on=True, base="/launch/", now="Press kit",
         branches=[B("Product", "Final test", "Store listing"), B("Support", "Help articles", "Reply templates"),
                   B("Marketing", "Press kit", "Launch email"), B("Sales", "Price sheet"), B("Legal", "Privacy notice")]),
    2, "mid", "--_in: 18px; --_x: 22px; ",
    [".{c}__scroll { border: 1px solid transparent; border-radius: 20px; background: var(--bg-2, #f4f5f7); }",
     ".{c}__topic { border: 1px solid transparent; border-radius: 14px; background: var(--fg, #111318); color: var(--bg, #ffffff); --_mut: color-mix(in srgb, var(--bg, #ffffff) 92%, var(--fg, #111318)); }",
     ".{c}__node { box-sizing: border-box; padding: 4px; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #ffffff); } .{c}__text { font-size: 13px; }",
     '.{c}__text[aria-current="true"] { background: var(--accent, #2f62e8); color: var(--on-accent, #ffffff); }'])

# ------------------------------------------------------------------ meeting notes: one direction, plain text, nothing to follow
_pattern(
    "notes", "Meeting notes", ["meeting", "notes", "actions", "one-sided"],
    "What a meeting covered, read from the topic outwards in one direction. The notes are plain text, not links, so only the branch buttons take focus. Three branches with fixed names make one meeting easy to compare with the next.",
    dict(topic="Weekly review", sub="Tue 9 March", sub_on=True, links=False,
         branches=[B("Decided", "Keep the free plan", "Move the beta to April"), B("To do", "Amira: draft the email", "Tom: book the room", "Lena: test the export"),
                   B("Still open", "Who answers weekend tickets?")]),
    1, "mid", "--_x: 40px; --_c: 112px; ",
    [".{c}__topic { padding: 0 0 4px; font-size: 18px; line-height: 24px; } .{c}__text { color: var(--_fg); min-height: 30px; }"],
    [".{c}__map .{c}__topic { padding: 0; }",
     ".{c}__node { padding-inline-start: 6px; border-inline-start: 3px solid var(--accent, #2f62e8); }"])

# ------------------------------------------------------------------ a chapter to revise: a quiet spine, longer ideas, one third level
_pattern(
    "study", "Study summary", ["study", "revision", "chapter", "spine"],
    "A chapter to revise, down a spine: left, right, left, right, in the order it was taught. Fold a branch, say what was in it, then open it to check. The part under one idea is a third level.",
    dict(topic="The water cycle", sub="Chapter 4", sub_on=True, links=False,
         branches=[B("Evaporation", "Heat lifts water as vapour", "Mostly from the sea"), B("Condensation", "Vapour cools into drops", "Drops gather as cloud"),
                   B("Rain and snow", dict(t="Falls when drops grow heavy", more=["Snow below 0°C"])), B("Collection", "Rivers, lakes, ground", "Then it starts again")]),
    0, "", "--_p: calc(18px * var(--_k)); --_x: 24px; ",
    [".{c}__topic { border: 1.5px solid var(--_rule); border-radius: 999px; padding-inline: 24px; text-align: center; }",
     ".{c}__head { font-size: 15px; } .{c}__text { min-height: 28px; }"])

# ------------------------------------------------------------------ the themes of a study: a branch per theme, a line to every finding, one theme folded
_pattern(
    "research", "Research themes", ["research", "themes", "findings", "folded"],
    "Findings grouped into themes, with a line to each one that links to its evidence. The theme that matters least starts folded (data-folded) and says how many findings it hides. The study and its findings are invented.",
    dict(topic="Why people leave setup", sub="12 interviews", sub_on=True, base="/study/", folded=[3], hidden=[["one", "{n} finding hidden"], ["other", "{n} findings hidden"]],
         branches=[B("Too many fields", "Asked for a tax ID", "No way to skip"), B("Unsure what is next", "No list of steps", "Looks finished"),
                   B("Waiting on others", "Needs an admin", "Invite never came"), B("Wrong device", "Started on a phone", "Files on a laptop")]),
    2, "top", "--_c: 108px; --_x: 24px; ",
    [".{c}__topic { border: 1.5px solid var(--accent, #2f62e8); border-radius: 12px; }",
     ".{c}__head { padding-inline: 10px; border: 1.5px solid var(--_rule); } .{c}__text { font-size: 13px; }"] + MODEL.RAILS,
    MODEL.ELBOW + MODEL.RAILS_MAP)

STYLES = LOOK_STYLES + PATTERNS

# Curation (styles/_retired.py): styles that are dated, repeat another style's idea or belong to another component
# are taken off the page here. Their definitions stay above, so removing one line from the list brings one back.
import importlib.util as _ru
from pathlib import Path as _RP
_rs = _ru.spec_from_file_location("_retired", _RP(__file__).with_name("_retired.py"))
_retired = _ru.module_from_spec(_rs)
_rs.loader.exec_module(_retired)
STYLES = _retired.keep(COMPONENT["slug"], STYLES, globals().get("MODEL"), COMPONENT)
