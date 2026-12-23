"""Tables, covered end to end. The anatomy, the looks, the panel controls, every state and the edge cases live in
styles/_table_model.py; tools/build.py renders them into the complete component page. STYLES keeps the default of
each look (for counts, the home tile and styles.css) plus the one-job patterns below, which are hand-built and
copied as they are."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_table_model", _P(__file__).with_name("_table_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    slug="table",
    name='Tables',
    short='Tables',
    prefix="table",
    blurb='Tables covered end to end: seven looks, three densities, a sticky header, stacked rows on narrow screens, selection, sorting, row actions, totals, and loading, empty and failed tables.',
    families=MODEL.FAMILIES + (["Pattern"] if True else []),
)

SVG = '<svg aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
PATHS = dict(
    check='<path d="M20 6 9 17l-5-5"/>',
    up='<path d="m18 15-6-6-6 6"/>',
    pencil='<path d="M17 3a2.8 2.8 0 1 1 4 4L7.5 20.5 2 22l1.5-5.5Z"/>',
    trash='<path d="M3 6h18M8 6V4a1 1 0 0 1 1-1h6a1 1 0 0 1 1 1v2"/><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6"/>',
)

def ico(name, size=14):
    return SVG.format(s=size, p=PATHS[name])

def cell(b, tag, c):
    """c is a string, or (html, 'mod1 mod2', 'extra="attrs"')."""
    txt, mods, extra = (tuple(c) + ("", ""))[:3] if isinstance(c, tuple) else (c, "", "")
    cls = f"{b}__{tag}" + "".join(f" {b}__{tag}--{m}" for m in mods.split())
    scope = ' scope="col"' if tag == "th" else ""
    return f'<{tag} class="{cls}"{scope}{(" " + extra) if extra else ""}>{txt}</{tag}>'

def table(sid, head, rows, caption="", foot=None, attrs="", row_mods=None):
    """Markup for one table: head is a list of th cells, rows a list of td-cell lists, foot an optional td list."""
    b = f"table-{sid}"
    out = [f'<table class="{b}"{attrs}>']
    if caption:
        out.append(f'  <caption class="{b}__caption">{caption}</caption>')
    out.append(f'  <thead class="{b}__head"><tr class="{b}__hrow">{"".join(cell(b, "th", c) for c in head)}</tr></thead>')
    out.append(f'  <tbody class="{b}__body">')
    for i, r in enumerate(rows):
        mod = f" {b}__row--{row_mods[i]}" if row_mods and row_mods[i] else ""
        out.append(f'    <tr class="{b}__row{mod}">{"".join(cell(b, "td", c) for c in r)}</tr>')
    out.append("  </tbody>")
    if foot:
        out.append(f'  <tfoot class="{b}__foot"><tr class="{b}__frow">{"".join(cell(b, "td", c) for c in foot)}</tr></tfoot>')
    out.append("</table>")
    return "\n".join(out)


LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "table"],
         html=(MODEL.render(L, {}, L["id"]) if "uid" in MODEL.render.__code__.co_varnames else MODEL.render(L, {})), css=MODEL.look_css(L), note=L["note"], look=True, wide=True)
    for L in MODEL.LOOKS
]

PATTERNS = [
    dict(
        id="mono-log",
        name="Mono log",
        family="Pattern",
        tags=["terminal", "monospace", "logs"],
        wide=True,
        html=table("mono-log", ["Time", "Level", "Message"], [["09:41:02", ("INFO", "info"), "Worker 3 picked up job 8f2k1q"], ["09:41:05", ("WARN", "warn"), "Retrying webhook (attempt 2 of 5)"], ["09:41:09", ("ERROR", "error"), "Payment capture failed: card declined"]]),
        css='''.table-mono-log { width: min(100%, 560px); border-collapse: collapse; border: 1px solid #262b36; border-radius: 8px; overflow: hidden; background: #0b0e14; color: #d1d5db; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 12px; line-height: 16px; }
.table-mono-log__th { padding: 8px 12px; border-bottom: 1px solid #262b36; color: #8b93a3; font-weight: 500; text-align: left; }
.table-mono-log__td { padding: 6px 12px; white-space: nowrap; }
.table-mono-log__td:last-child { white-space: normal; overflow-wrap: anywhere; }
.table-mono-log__td--info { color: #60a5fa; }
.table-mono-log__td--warn { color: #fbbf24; }
.table-mono-log__td--error { color: #f87171; }
.table-mono-log__row:hover .table-mono-log__td { background: #141821; }''',
        note="A terminal palette that ignores the theme: level colours are tuned for the dark fill (all above 6:1) and the panel has its own border for the light canvas.",
    ),
    dict(
        id="card-rows",
        name="Card rows",
        family="Pattern",
        tags=["separated", "spacing", "projects"],
        wide=True,
        html=table("card-rows", ["Project", "Status", "Owner"], [["Billing redesign", "In review", "Amara Okafor"], ["Mobile onboarding", "In progress", "Jonas Lindqvist"], ["Reporting v2", "Planned", "Priya Raman"]]),
        css='''.table-card-rows { width: min(100%, 560px); border-collapse: separate; border-spacing: 0 8px; margin-top: -8px; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }
.table-card-rows__th { padding: 0 14px; color: var(--muted, #666e7b); font-size: 12px; font-weight: 500; text-align: left; }
.table-card-rows__td { padding: 12px 14px; border-top: 1px solid var(--line, #e5e7eb); border-bottom: 1px solid var(--line, #e5e7eb); background: var(--bg, #fff); }
.table-card-rows__td:first-child { border-left: 1px solid var(--line, #e5e7eb); border-radius: 10px 0 0 10px; font-weight: 500; }
.table-card-rows__td:last-child { border-right: 1px solid var(--line, #e5e7eb); border-radius: 0 10px 10px 0; color: var(--muted, #666e7b); }
.table-card-rows__row:hover .table-card-rows__td { background: var(--bg-2, #f4f5f7); }''',
        note="Still a table, so columns align and screen readers get headers, but each row is drawn as its own card via border-spacing and corner radii on the end cells.",
    ),
    dict(
        id="pricing-compare",
        name="Pricing compare",
        family="Pattern",
        tags=["comparison", "checks", "plans"],
        wide=True,
        html=table("pricing-compare", ["Feature", ("Starter", "mid"), ("Team", "mid hi")], [["Projects", ("3", "mid"), ("Unlimited", "mid hi")], ["Version history", ("7 days", "mid"), ("90 days", "mid hi")], ["Single sign-on", ("<span class=\"table-pricing-compare__dash\" aria-hidden=\"true\">—</span><span class=\"table-pricing-compare__sr\">Not included</span>", "mid"), (ico("check", 16) + "<span class=\"table-pricing-compare__sr\">Included</span>", "mid hi")]]),
        css='''.table-pricing-compare { width: min(100%, 540px); border-collapse: collapse; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }
.table-pricing-compare__th { padding: 10px 14px; border-bottom: 1px solid var(--line, #e5e7eb); font-size: 13px; font-weight: 600; text-align: left; }
.table-pricing-compare__td { padding: 10px 14px; border-bottom: 1px solid var(--line, #e5e7eb); }
.table-pricing-compare__th--mid, .table-pricing-compare__td--mid { width: 130px; text-align: center; }
.table-pricing-compare__th--hi, .table-pricing-compare__td--hi { background: color-mix(in srgb, var(--accent, #2f62e8) 8%, var(--bg, #fff)); font-weight: 600; }
.table-pricing-compare__th--hi { color: var(--accent, #2f62e8); }
.table-pricing-compare__td--hi svg { vertical-align: -3px; color: var(--accent, #2f62e8); }
.table-pricing-compare__sr { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }
.table-pricing-compare__dash { color: var(--muted, #666e7b); }''',
        note="The recommended column is tinted with 8% accent so the whole plan reads as one block. Dashes mark absence; checks get the accent and sit on the text baseline.",
    ),
    dict(
        id="status-pills",
        hero=True,
        name="Status pills",
        family="Pattern",
        tags=["status", "badges", "invoices"],
        wide=True,
        html=table("status-pills", ["Invoice", "Due", "Status"], [["INV-2041", "12 Nov 2026", '<span class="table-status-pills__pill table-status-pills__pill--paid">Paid</span>'], ["INV-2042", "28 Nov 2026", '<span class="table-status-pills__pill table-status-pills__pill--overdue">Overdue</span>'], ["INV-2043", "15 Dec 2026", '<span class="table-status-pills__pill table-status-pills__pill--pending">Pending</span>']]),
        css='''.table-status-pills { width: min(100%, 540px); border-collapse: collapse; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }
.table-status-pills__th { padding: 8px 12px; border-bottom: 1px solid var(--line, #e5e7eb); color: var(--muted, #666e7b); font-size: 12px; font-weight: 500; text-align: left; }
.table-status-pills__td { padding: 9px 12px; border-bottom: 1px solid var(--line, #e5e7eb); }
.table-status-pills__pill { display: inline-flex; align-items: center; gap: 6px; height: 22px; padding: 0 8px; border-radius: 11px; font-size: 12px; font-weight: 600; line-height: 1; }
.table-status-pills__pill::before { content: ""; width: 6px; height: 6px; border-radius: 50%; background: currentColor; }
.table-status-pills__pill--paid { background: #dcfce7; color: #166534; }
.table-status-pills__pill--overdue { background: #fee2e2; color: #991b1b; }
.table-status-pills__pill--pending { background: #fef3c7; color: #92400e; }''',
        note="Each pill is a hard-coded light tint with a dark text of the same hue (all above 6:1), so they read identically on both canvases. The dot repeats the colour for colour-blind users only if paired with the word, which it is.",
    ),
    dict(
        id="avatar-names",
        name="Avatar names",
        family="Pattern",
        tags=["people", "initials", "members"],
        wide=True,
        html=table("avatar-names", ["Member", "Role", "Last active"], [['<span class="table-avatar-names__person"><span class="table-avatar-names__avatar" aria-hidden="true">AO</span>Amara Okafor</span>', "Owner", "2 min ago"], ['<span class="table-avatar-names__person"><span class="table-avatar-names__avatar table-avatar-names__avatar--b" aria-hidden="true">JL</span>Jonas Lindqvist</span>', "Editor", "Yesterday"], ['<span class="table-avatar-names__person"><span class="table-avatar-names__avatar table-avatar-names__avatar--c" aria-hidden="true">PR</span>Priya Raman</span>', "Viewer", "3 days ago"]]),
        css='''.table-avatar-names { width: min(100%, 560px); border-collapse: collapse; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }
.table-avatar-names__th { padding: 8px 12px; border-bottom: 1px solid var(--line, #e5e7eb); color: var(--muted, #666e7b); font-size: 12px; font-weight: 500; text-align: left; }
.table-avatar-names__td { padding: 8px 12px; border-bottom: 1px solid var(--line, #e5e7eb); }
.table-avatar-names__person { display: flex; align-items: center; gap: 10px; font-weight: 500; }
.table-avatar-names__td:last-child { color: var(--muted, #666e7b); }
.table-avatar-names__avatar { display: grid; place-items: center; width: 28px; height: 28px; border-radius: 50%; background: #e0e7ff; color: #3730a3; font-size: 11px; font-weight: 700; letter-spacing: .02em; }
.table-avatar-names__avatar--b { background: #dcfce7; color: #166534; }
.table-avatar-names__avatar--c { background: #fef3c7; color: #92400e; }''',
        note="Initials are aria-hidden because the name follows them. The name cell wraps a flex span so avatar and text centre on one line; three tints are enough to tell rows apart.",
    ),
    dict(
        id="progress-bars",
        name="Progress bars",
        family="Pattern",
        tags=["progress", "campaigns", "inline"],
        wide=True,
        html=table("progress-bars", ["Campaign", ("Sent", "num"), "Progress"],
                   [["Spring launch", ("12,400", "num"), '<span class="table-progress-bars__meter"><span class="table-progress-bars__track" role="progressbar" aria-label="Spring launch progress" aria-valuenow="68" aria-valuemin="0" aria-valuemax="100"><span class="table-progress-bars__fill"></span></span><span class="table-progress-bars__pct">68%</span></span>'],
                    ["Renewal reminders", ("8,210", "num"), '<span class="table-progress-bars__meter"><span class="table-progress-bars__track" role="progressbar" aria-label="Renewal reminders progress" aria-valuenow="100" aria-valuemin="0" aria-valuemax="100"><span class="table-progress-bars__fill table-progress-bars__fill--full"></span></span><span class="table-progress-bars__pct">100%</span></span>'],
                    ["Beta invites", ("1,050", "num"), '<span class="table-progress-bars__meter"><span class="table-progress-bars__track" role="progressbar" aria-label="Beta invites progress" aria-valuenow="24" aria-valuemin="0" aria-valuemax="100"><span class="table-progress-bars__fill table-progress-bars__fill--low"></span></span><span class="table-progress-bars__pct">24%</span></span>']]),
        css='''.table-progress-bars { width: min(100%, 560px); border-collapse: collapse; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }
.table-progress-bars__th { padding: 8px 12px; border-bottom: 1px solid var(--line, #e5e7eb); color: var(--muted, #666e7b); font-size: 12px; font-weight: 500; text-align: left; }
.table-progress-bars__td { padding: 10px 12px; border-bottom: 1px solid var(--line, #e5e7eb); }
.table-progress-bars__th--num, .table-progress-bars__td--num { text-align: right; font-variant-numeric: tabular-nums; }
.table-progress-bars__td:last-child { width: 200px; }
.table-progress-bars__meter { display: flex; align-items: center; gap: 10px; }
.table-progress-bars__track { flex: 1; height: 6px; border-radius: 3px; background: var(--bg-2, #f4f5f7); overflow: hidden; }
.table-progress-bars__fill { display: block; width: 68%; height: 100%; border-radius: inherit; background: var(--accent, #2f62e8); }
.table-progress-bars__fill--full { width: 100%; background: #16a34a; }
.table-progress-bars__fill--low { width: 24%; }
.table-progress-bars__pct { width: 36px; font-size: 12px; font-weight: 500; text-align: right; font-variant-numeric: tabular-nums; color: var(--muted, #666e7b); }''',
        note="Each bar carries role=progressbar with its value, and the percentage is printed beside it so the number is readable without hovering. Set width and aria-valuenow together.",
    ),
]

STYLES = LOOK_STYLES + PATTERNS


# Creative set: styles/_creative.py and styles/_creative_*.py
import importlib.util as _cu
from pathlib import Path as _CP
_cs = _cu.spec_from_file_location("_creative", _CP(__file__).with_name("_creative.py"))
_creative = _cu.module_from_spec(_cs)
_cs.loader.exec_module(_creative)
if _creative.CREATIVE.get("table"):
    STYLES = list(STYLES) + _creative.CREATIVE["table"]
    COMPONENT["families"] = list(COMPONENT["families"]) + ["Creative"]

# Curation (styles/_retired.py): styles that are dated, repeat another style's idea or belong to another component
# are taken off the page here. Their definitions stay above, so removing one line from the list brings one back.
import importlib.util as _ru
from pathlib import Path as _RP
_rs = _ru.spec_from_file_location("_retired", _RP(__file__).with_name("_retired.py"))
_retired = _ru.module_from_spec(_rs)
_rs.loader.exec_module(_retired)
STYLES = _retired.keep(COMPONENT["slug"], STYLES, globals().get("MODEL"), COMPONENT)
