"""Accordions, covered end to end. The anatomy, the looks, the panel controls, every state and the edge cases live in
styles/_accordion_model.py; tools/build.py renders them into the complete component page. STYLES keeps the default of
each look (for counts, the home tile and styles.css) plus the one-job patterns below, which are hand-built and
copied as they are."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_accordion_model", _P(__file__).with_name("_accordion_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    slug="accordion",
    name='Accordions',
    short='Accordions',
    prefix="acc",
    blurb='Accordions covered end to end: native details and summary, seven looks, chevron or plus on either side, locked and loading sections, and the edge cases settings pages and FAQs hit.',
    families=MODEL.FAMILIES + (["Pattern"] if True else []),
)

DOWN = "M6 9l6 6 6-6"
RIGHT = "M9 6l6 6-6 6"

def svg(sid, inner, size=16, cls="icon"):
    """Inline stroke icon; `inner` is the path/shape markup (at most three)."""
    return (
        f'<svg class="acc-{sid}__{cls}" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
        'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
        f"{inner}</svg>"
    )

def chev(sid, size=16, d=DOWN):
    return svg(sid, f'<path d="{d}"/>', size)

def acc(sid, items, body="div"):
    """Root div + one <details> per (head_html, body_html); the first item is open. Three lines per item."""
    rows = [f'<div class="acc-{sid}">']
    for i, (head, inner) in enumerate(items):
        op = " open" if i == 0 else ""
        rows.append(f'<details class="acc-{sid}__item"{op}><summary class="acc-{sid}__head">{head}</summary>')
        rows.append(f'<{body} class="acc-{sid}__body">{inner}</{body}>')
        rows.append("</details>")
    rows.append("</div>")
    return "\n".join(rows)

def ic(sid, inner, size=16):
    """A summary whose label sits left and a chevron sits right."""
    return f"{inner}{chev(sid, size)}"
DISC = '<span class="acc-chevron-disc__disc">' + chev("chevron-disc") + "</span>"


LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "accordion"],
         html=MODEL.render(L, {}), css=MODEL.look_css(L), note=L["note"], look=True)
    for L in MODEL.LOOKS
]

PATTERNS = [
    dict(
        id="chevron-disc",
        name="Chevron disc",
        family="Pattern",
        tags=["chevron", "rotate", "circle"],
        html=acc("chevron-disc", [
            ("Shipping and delivery" + DISC, "Orders placed before 2 pm ship the same day. Tracking arrives by email."),
            ("Returns" + DISC, "Send unused items back within 30 days for a full refund."),
        ]),
        css='''.acc-chevron-disc { width: 252px; max-width: 100%; }
.acc-chevron-disc__item + .acc-chevron-disc__item { border-top: 1px solid var(--line, #e5e7eb); }
.acc-chevron-disc__head { display: flex; align-items: center; justify-content: space-between; gap: 12px; min-height: 52px; list-style: none; color: var(--fg, #111318); font-size: 14px; font-weight: 600; cursor: pointer; }
.acc-chevron-disc__head::-webkit-details-marker { display: none; }
.acc-chevron-disc__disc { flex: none; display: grid; place-items: center; width: 28px; height: 28px; box-sizing: border-box; border: 1px solid var(--line, #e5e7eb); border-radius: 50%; color: var(--fg, #111318); transition: background-color .15s, border-color .15s, color .15s; }
.acc-chevron-disc__icon { transition: transform .2s ease; }
.acc-chevron-disc__head:hover .acc-chevron-disc__disc { border-color: var(--fg, #111318); }
.acc-chevron-disc__item[open] > .acc-chevron-disc__head .acc-chevron-disc__disc { border-color: var(--fg, #111318); background: var(--fg, #111318); color: var(--bg, #fff); }
.acc-chevron-disc__item[open] > .acc-chevron-disc__head .acc-chevron-disc__icon { transform: rotate(180deg); }
.acc-chevron-disc__head:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; border-radius: 6px; }
.acc-chevron-disc__body { padding: 0 40px 16px 0; color: var(--muted, #666e7b); font-size: 13px; line-height: 1.5; }
@media (prefers-reduced-motion: reduce) { .acc-chevron-disc__icon { transition: none; } }''',
        note="The chevron rotates half a turn inside a 28px disc that fills with ink when open, so the state reads from across the room, not only from the arrow's direction.",
    ),
    dict(
        id="accent-bar",
        name="Accent bar",
        family="Pattern",
        tags=["accent", "indicator", "bordered"],
        html=acc("accent-bar", [
            (ic("accent-bar", "Data export"), "Download every project as CSV or JSON. Large exports arrive by email."),
            (ic("accent-bar", "Single sign-on"), "Connect a SAML identity provider on the Enterprise plan."),
        ]),
        css='''.acc-accent-bar { width: 252px; max-width: 100%; box-sizing: border-box; border: 1px solid var(--line, #e5e7eb); border-radius: 8px; background: var(--bg, #fff); overflow: hidden; }
.acc-accent-bar__item + .acc-accent-bar__item { border-top: 1px solid var(--line, #e5e7eb); }
.acc-accent-bar__head { display: flex; align-items: center; justify-content: space-between; gap: 12px; min-height: 44px; padding: 0 14px 0 16px; list-style: none; color: var(--fg, #111318); font-size: 14px; font-weight: 500; cursor: pointer; transition: background-color .15s, box-shadow .2s; }
.acc-accent-bar__head::-webkit-details-marker { display: none; }
.acc-accent-bar__head:hover { background: var(--bg-2, #f4f5f7); }
.acc-accent-bar__icon { flex: none; color: var(--muted, #666e7b); transition: transform .2s ease; }
.acc-accent-bar__item[open] > .acc-accent-bar__head { font-weight: 600; }
.acc-accent-bar__item[open] > .acc-accent-bar__head, .acc-accent-bar__item[open] > .acc-accent-bar__body { box-shadow: inset 3px 0 0 var(--accent, #2f62e8); }
.acc-accent-bar__item[open] > .acc-accent-bar__head .acc-accent-bar__icon { transform: rotate(180deg); color: var(--accent, #2f62e8); }
.acc-accent-bar__head:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }
.acc-accent-bar__body { padding: 0 14px 14px 16px; color: var(--muted, #666e7b); font-size: 13px; line-height: 1.5; }
@media (prefers-reduced-motion: reduce) { .acc-accent-bar__head, .acc-accent-bar__icon { transition: none; } }''',
        note="The 3px bar is an inset box-shadow on the head and the body, not a border, so it paints over the hover fill and never shifts the text.",
    ),
    dict(
        id="dark-glass",
        name="Dark glass",
        family="Pattern",
        tags=["glass", "dark", "blur"],
        html=acc("dark-glass", [
            (ic("dark-glass", "Storage"), "42 GB of 100 GB used. Old file versions count toward the limit."),
            (ic("dark-glass", "Backups"), "Snapshots run nightly and are kept for 30 days."),
        ]),
        css='''.acc-dark-glass { display: grid; gap: 8px; width: 252px; max-width: 100%; padding: 16px; box-sizing: border-box; border: 1px solid rgba(255, 255, 255, .1); border-radius: 16px; background: radial-gradient(120% 120% at 0% 0%, #2c3a9e 0%, #1c1648 55%, #0b0d1a 100%); }
.acc-dark-glass__item { border: 1px solid rgba(255, 255, 255, .16); border-radius: 12px; background: rgba(255, 255, 255, .08); backdrop-filter: blur(12px); -webkit-backdrop-filter: blur(12px); }
.acc-dark-glass__head { display: flex; align-items: center; justify-content: space-between; gap: 12px; min-height: 44px; padding: 0 14px; border-radius: 11px; list-style: none; color: #fff; font-size: 14px; font-weight: 500; cursor: pointer; transition: background-color .15s; }
.acc-dark-glass__head::-webkit-details-marker { display: none; }
.acc-dark-glass__head:hover { background: rgba(255, 255, 255, .08); }
.acc-dark-glass__icon { flex: none; color: rgba(255, 255, 255, .75); transition: transform .2s ease; }
.acc-dark-glass__item[open] > .acc-dark-glass__head .acc-dark-glass__icon { transform: rotate(180deg); color: #fff; }
.acc-dark-glass__head:focus-visible { outline: 2px solid #fff; outline-offset: 2px; }
.acc-dark-glass__body { padding: 0 14px 14px; color: rgba(255, 255, 255, .82); font-size: 13px; line-height: 1.5; }
@media (prefers-reduced-motion: reduce) { .acc-dark-glass__icon { transition: none; } }''',
        note="Brings its own deep-blue backdrop so the frosted panels have something to blur, and looks the same on both canvases. Body text at 82% white stays above 5.5:1 even at the brightest corner; the focus ring is white because the accent blue would vanish here.",
    ),
    dict(
        id="text-only",
        name="Text only",
        family="Pattern",
        tags=["minimal", "text", "show-hide"],
        html=acc("text-only", [
            ('<span class="acc-text-only__label">Who can see my drafts?</span>', "Only you, until you share or publish them."),
            ('<span class="acc-text-only__label">Can I restore a deleted file?</span>', "Yes, from Trash for 30 days after you delete it."),
        ]),
        css='''.acc-text-only { display: grid; gap: 2px; width: 240px; max-width: 100%; }
.acc-text-only__head { display: flex; align-items: baseline; justify-content: space-between; gap: 12px; min-height: 36px; padding: 8px 0; box-sizing: border-box; list-style: none; color: var(--fg, #111318); font-size: 14px; font-weight: 500; cursor: pointer; }
.acc-text-only__head::-webkit-details-marker { display: none; }
.acc-text-only__head::after { content: "Show"; content: "Show" / ""; flex: none; color: var(--muted, #666e7b); font-size: 12px; font-weight: 500; }
.acc-text-only__item[open] > .acc-text-only__head::after { content: "Hide"; content: "Hide" / ""; }
.acc-text-only__head:hover .acc-text-only__label { text-decoration: underline; text-underline-offset: 3px; }
.acc-text-only__head:hover::after { color: var(--fg, #111318); }
.acc-text-only__head:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; border-radius: 4px; }
.acc-text-only__body { padding: 0 0 12px; color: var(--muted, #666e7b); font-size: 13px; line-height: 1.5; }''',
        note="No lines, no icons: the words Show and Hide are the indicator. The second content declaration gives them empty alt text so screen readers hear only the question and the native expanded state.",
    ),
    dict(
        id="nested-indent",
        name="Nested indent",
        family="Pattern",
        tags=["nested", "tree", "indent"],
        html='''<div class="acc-nested-indent">
<details class="acc-nested-indent__item" open><summary class="acc-nested-indent__head">''' + chev("nested-indent", 16, RIGHT) + '''Workspace</summary>
<div class="acc-nested-indent__body"><details class="acc-nested-indent__item"><summary class="acc-nested-indent__head">''' + chev("nested-indent", 16, RIGHT) + '''Members</summary><div class="acc-nested-indent__body">12 people, 3 invites pending.</div></details>
<details class="acc-nested-indent__item"><summary class="acc-nested-indent__head">''' + chev("nested-indent", 16, RIGHT) + '''Roles</summary><div class="acc-nested-indent__body">Admin, Editor and Viewer.</div></details></div>
</details>
<details class="acc-nested-indent__item"><summary class="acc-nested-indent__head">''' + chev("nested-indent", 16, RIGHT) + '''Billing</summary>
<div class="acc-nested-indent__body">Team plan, renews on 1 January.</div>
</details>
</div>''',
        css='''.acc-nested-indent { display: grid; gap: 2px; width: 252px; max-width: 100%; }
.acc-nested-indent__head { display: flex; align-items: center; gap: 6px; min-height: 36px; padding: 0 8px 0 4px; border-radius: 6px; list-style: none; color: var(--fg, #111318); font-size: 14px; font-weight: 500; cursor: pointer; transition: background-color .15s; }
.acc-nested-indent__head::-webkit-details-marker { display: none; }
.acc-nested-indent__head:hover { background: var(--bg-2, #f4f5f7); }
.acc-nested-indent__icon { flex: none; color: var(--muted, #666e7b); transition: transform .2s ease; }
.acc-nested-indent__item[open] > .acc-nested-indent__head .acc-nested-indent__icon { transform: rotate(90deg); color: var(--fg, #111318); }
.acc-nested-indent__head:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }
.acc-nested-indent__body { display: grid; gap: 2px; margin: 2px 0 6px 11px; padding: 4px 0 4px 11px; border-left: 1px solid var(--line, #e5e7eb); color: var(--muted, #666e7b); font-size: 13px; line-height: 1.5; }
@media (prefers-reduced-motion: reduce) { .acc-nested-indent__icon { transition: none; } }''',
        note="Details inside details, with one set of classes for every level: each body indents 22px and draws a guide line under the parent's caret. The child selector (> __head) keeps a closed child's caret from turning with its open parent.",
    ),
    dict(
        id="sidebar-nav",
        name="Sidebar nav",
        family="Pattern",
        tags=["navigation", "sidebar", "sections"],
        html=acc("sidebar-nav", [
            (ic("sidebar-nav", "Projects", 14),
             '<button class="acc-sidebar-nav__link" type="button" aria-current="page">Roadmap</button><button class="acc-sidebar-nav__link" type="button">Q1 launch</button><button class="acc-sidebar-nav__link" type="button">Design system</button>'),
            (ic("sidebar-nav", "Reports", 14),
             '<button class="acc-sidebar-nav__link" type="button">Usage</button><button class="acc-sidebar-nav__link" type="button">Revenue</button>'),
        ]),
        css='''.acc-sidebar-nav { display: grid; gap: 2px; width: 220px; max-width: 100%; padding: 8px; box-sizing: border-box; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg, #fff); }
.acc-sidebar-nav__head { display: flex; align-items: center; justify-content: space-between; gap: 8px; min-height: 36px; padding: 0 8px; border-radius: 6px; list-style: none; color: var(--muted, #666e7b); font-size: 12px; font-weight: 600; letter-spacing: .06em; text-transform: uppercase; cursor: pointer; transition: background-color .15s, color .15s; }
.acc-sidebar-nav__head::-webkit-details-marker { display: none; }
.acc-sidebar-nav__head:hover { background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); }
.acc-sidebar-nav__icon { flex: none; transition: transform .2s ease; }
.acc-sidebar-nav__item[open] > .acc-sidebar-nav__head .acc-sidebar-nav__icon { transform: rotate(180deg); }
.acc-sidebar-nav__head:focus-visible, .acc-sidebar-nav__link:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }
.acc-sidebar-nav__body { display: grid; gap: 2px; padding: 2px 0 8px; }
.acc-sidebar-nav__link { display: flex; align-items: center; width: 100%; height: 36px; padding: 0 8px 0 16px; border: 0; border-radius: 6px; background: none; color: var(--fg, #111318); font: inherit; font-size: 14px; text-align: left; white-space: nowrap; cursor: pointer; transition: background-color .15s; }
.acc-sidebar-nav__link:hover { background: var(--bg-2, #f4f5f7); }
.acc-sidebar-nav__link:active { background: var(--line, #e5e7eb); }
.acc-sidebar-nav__link[aria-current="page"] { background: var(--bg-2, #f4f5f7); font-weight: 600; box-shadow: inset 2px 0 0 var(--accent, #2f62e8); }
@media (prefers-reduced-motion: reduce) { .acc-sidebar-nav__icon { transition: none; } }''',
        note="Section headers collapse groups of nav items. Shown with buttons so the specimen has no URLs; in a real app make them links and keep aria-current=\"page\" on the current one. The header text turns ink on hover so muted-on-grey never has to pass contrast.",
    ),
    dict(
        id="timeline-dots",
        name="Timeline dots",
        family="Pattern",
        tags=["timeline", "changelog", "dots"],
        html=acc("timeline-dots", [
            ('<span class="acc-timeline-dots__title">Bulk edit for invoices</span><span class="acc-timeline-dots__date">2 Dec</span>',
             "Select up to 200 invoices and change status, owner or due date at once."),
            ('<span class="acc-timeline-dots__title">Saved filters</span><span class="acc-timeline-dots__date">18 Nov</span>',
             "Pin a filter to the sidebar and share it with your team."),
        ]),
        css='''.acc-timeline-dots { position: relative; width: 252px; max-width: 100%; padding-left: 22px; box-sizing: border-box; }
.acc-timeline-dots::before { content: ""; position: absolute; left: 6px; top: 20px; bottom: 20px; width: 2px; border-radius: 1px; background: var(--line, #e5e7eb); }
.acc-timeline-dots__head { position: relative; display: flex; align-items: baseline; justify-content: space-between; gap: 8px; min-height: 40px; padding: 10px 0; box-sizing: border-box; list-style: none; color: var(--fg, #111318); font-size: 14px; font-weight: 600; line-height: 20px; cursor: pointer; transition: color .15s; }
.acc-timeline-dots__head::-webkit-details-marker { display: none; }
.acc-timeline-dots__head::before { content: ""; position: absolute; left: -20px; top: 15px; width: 10px; height: 10px; box-sizing: border-box; border: 2px solid var(--muted, #666e7b); border-radius: 50%; background: var(--bg, #fff); transition: background-color .15s, border-color .15s; }
.acc-timeline-dots__head:hover { color: var(--accent, #2f62e8); }
.acc-timeline-dots__head:hover::before { border-color: var(--accent, #2f62e8); }
.acc-timeline-dots__item[open] > .acc-timeline-dots__head::before { border-color: var(--accent, #2f62e8); background: var(--accent, #2f62e8); }
.acc-timeline-dots__date { flex: none; color: var(--muted, #666e7b); font-size: 12px; font-weight: 500; font-variant-numeric: tabular-nums; }
.acc-timeline-dots__head:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; border-radius: 4px; }
.acc-timeline-dots__body { padding: 0 0 12px; color: var(--muted, #666e7b); font-size: 13px; line-height: 1.5; }''',
        note="A changelog where each entry expands. The dot is the indicator: hollow when closed, filled with the accent when open. The rail runs from the first dot to the last whatever the content height.",
    ),
    dict(
        id="numbered-faq",
        name="Numbered FAQ",
        family="Pattern",
        tags=["numbered", "counter", "mono"],
        wide=True,
        html=acc("numbered-faq", [
            (ic("numbered-faq", "Is my data encrypted?", 18), "Yes. Data is encrypted in transit with TLS 1.3 and at rest with AES-256."),
            (ic("numbered-faq", "Where is my data stored?", 18), "In the region you pick when you create the workspace, the EU or the US. It never moves without your say."),
        ]),
        css='''.acc-numbered-faq { width: 560px; max-width: 100%; border-top: 1px solid var(--line, #e5e7eb); counter-reset: acc-numbered-faq; }
.acc-numbered-faq__item { border-bottom: 1px solid var(--line, #e5e7eb); counter-increment: acc-numbered-faq; }
.acc-numbered-faq__head { display: grid; grid-template-columns: 32px 1fr auto; align-items: center; gap: 12px; min-height: 56px; padding: 12px 4px; box-sizing: border-box; list-style: none; color: var(--fg, #111318); font-size: 16px; font-weight: 600; line-height: 1.4; cursor: pointer; transition: color .15s; }
.acc-numbered-faq__head::-webkit-details-marker { display: none; }
.acc-numbered-faq__head::before { content: counter(acc-numbered-faq, decimal-leading-zero); content: counter(acc-numbered-faq, decimal-leading-zero) / ""; color: var(--accent, #2f62e8); font: 500 13px/1 ui-monospace, "SF Mono", Menlo, Consolas, monospace; font-variant-numeric: tabular-nums; }
.acc-numbered-faq__head:hover { color: var(--accent, #2f62e8); }
.acc-numbered-faq__icon { color: var(--muted, #666e7b); transition: transform .2s ease; }
.acc-numbered-faq__item[open] > .acc-numbered-faq__head .acc-numbered-faq__icon { transform: rotate(180deg); }
.acc-numbered-faq__head:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; border-radius: 4px; }
.acc-numbered-faq__body { max-width: 60ch; padding: 0 34px 18px 48px; color: var(--muted, #666e7b); font-size: 14px; line-height: 1.6; }
@media (prefers-reduced-motion: reduce) { .acc-numbered-faq__icon { transition: none; } }''',
        note="Numbers come from a CSS counter, so reordering or adding questions renumbers them for free. The counter has empty alt text, so screen readers skip the 01, 02.",
    ),
]

STYLES = LOOK_STYLES + PATTERNS


# Creative set: styles/_creative.py and styles/_creative_*.py
import importlib.util as _cu
from pathlib import Path as _CP
_cs = _cu.spec_from_file_location("_creative", _CP(__file__).with_name("_creative.py"))
_creative = _cu.module_from_spec(_cs)
_cs.loader.exec_module(_creative)
if _creative.CREATIVE.get("accordion"):
    STYLES = list(STYLES) + _creative.CREATIVE["accordion"]
    COMPONENT["families"] = list(COMPONENT["families"]) + ["Creative"]

# Curation (styles/_retired.py): styles that are dated, repeat another style's idea or belong to another component
# are taken off the page here. Their definitions stay above, so removing one line from the list brings one back.
import importlib.util as _ru
from pathlib import Path as _RP
_rs = _ru.spec_from_file_location("_retired", _RP(__file__).with_name("_retired.py"))
_retired = _ru.module_from_spec(_rs)
_rs.loader.exec_module(_retired)
STYLES = _retired.keep(COMPONENT["slug"], STYLES, globals().get("MODEL"), COMPONENT)
