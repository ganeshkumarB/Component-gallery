"""Steppers & progress steps, covered end to end. The anatomy, the looks, the panel controls, every state and the edge cases live in
styles/_stepper_model.py; tools/build.py renders them into the complete component page. STYLES keeps the default of
each look (for counts, the home tile and styles.css) plus the one-job patterns below, which are hand-built and
copied as they are."""
import importlib.util as _u
import re as _re
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_stepper_model", _P(__file__).with_name("_stepper_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    slug="stepper",
    name='Steppers & progress steps',
    short='Steppers',
    prefix="step",
    blurb='Steppers covered end to end: seven looks, horizontal and vertical, numbers or dots, errors and saving, and the edge cases multi-step flows hit.',
    families=MODEL.FAMILIES + (["Pattern"] if True else []),
)

SR = (
    "position: absolute; width: 1px; height: 1px; margin: -1px; padding: 0; overflow: hidden; "
    "clip: rect(0 0 0 0); clip-path: inset(50%); white-space: nowrap; border: 0;"
)
CHECKOUT = ["Account", "Plan", "Payment", "Review"]

def check(sid, size=14):
    """Check-mark for done steps; one path, sized by the style."""
    return (
        f'<svg class="step-{sid}__check" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
        'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
        '<path d="M5 12l5 5 9-10"/></svg>'
    )

def state(i, current):
    return "done" if i < current else "current" if i == current else "todo"

def steps(sid, inners, current=1, label="Progress"):
    """<ol class="step-sid"> with one <li> per inner html; `current` is the index of the active step."""
    rows = [f'<ol class="step-{sid}" aria-label="{label}">']
    for i, inner in enumerate(inners):
        st = state(i, current)
        cur = ' aria-current="step"' if st == "current" else ""
        rows.append(f'<li class="step-{sid}__item step-{sid}--{st}"{cur}>{inner}</li>')
    rows.append("</ol>")
    return "\n".join(rows)

def numbered(sid, labels, current=1, label="Progress", size=14, pad=False):
    """Numbered dot + label per step; done steps swap the number for a check."""
    inners = []
    for i, text in enumerate(labels):
        n = f"{i + 1:02d}" if pad else str(i + 1)
        mark = check(sid, size) if i < current else n
        inners.append(f'<span class="step-{sid}__dot">{mark}</span><span class="step-{sid}__label">{text}</span>')
    return steps(sid, inners, current, label)

def sr_steps(sid, labels, current=1, label="Progress"):
    """Dots or bars with no visible text: the step name stays for screen readers."""
    return steps(sid, [f'<span class="step-{sid}__sr">{t}</span>' for t in labels], current, label)


LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "stepper"],
         html=MODEL.render(L, {}), css=MODEL.look_css(L), note=L["note"], look=True)
    for L in MODEL.LOOKS
]

PATTERNS = [
    dict(
        id="chevron-arrows",
        name="Chevron arrows",
        family="Pattern",
        tags=["arrows", "clip-path", "breadcrumb"],
        wide=True,
        html=numbered("chevron-arrows", CHECKOUT, 2, "Checkout progress", 12).replace("step-chevron-arrows__dot", "step-chevron-arrows__n"),
        css='''.step-chevron-arrows { display: flex; gap: 4px; width: 560px; max-width: 100%; margin: 0; padding: 0; list-style: none; font-size: 13px; }
.step-chevron-arrows__item { flex: 1; display: flex; align-items: center; gap: 8px; height: 36px; padding: 0 12px 0 26px; background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); font-weight: 500; white-space: nowrap; overflow: hidden; clip-path: polygon(0 0, calc(100% - 14px) 0, 100% 50%, calc(100% - 14px) 100%, 0 100%, 14px 50%); }
.step-chevron-arrows__item:first-child { padding-left: 16px; border-radius: 6px 0 0 6px; clip-path: polygon(0 0, calc(100% - 14px) 0, 100% 50%, calc(100% - 14px) 100%, 0 100%); }
.step-chevron-arrows__item:last-child { border-radius: 0 6px 6px 0; clip-path: polygon(0 0, 100% 0, 100% 100%, 0 100%, 14px 50%); }
.step-chevron-arrows__n { display: grid; flex: none; place-items: center; width: 18px; height: 18px; border-radius: 50%; background: var(--bg, #fff); color: var(--muted, #666e7b); font-size: 11px; font-weight: 600; line-height: 1; }
.step-chevron-arrows--done { background: color-mix(in srgb, var(--accent, #2f62e8) 14%, var(--bg, #fff)); }
.step-chevron-arrows--done .step-chevron-arrows__n { background: var(--accent, #2f62e8); color: var(--on-accent, #fff); }
.step-chevron-arrows--current { background: var(--accent, #2f62e8); color: var(--on-accent, #fff); }
.step-chevron-arrows--current .step-chevron-arrows__n { background: var(--on-accent, #fff); color: var(--accent, #2f62e8); }
.step-chevron-arrows__label { min-width: 0; overflow: hidden; text-overflow: ellipsis; }
@media (max-width: 480px) { .step-chevron-arrows__item { gap: 6px; padding: 0 8px 0 20px; } }''',
        note="Breadcrumb-style arrows cut with clip-path; the 4px gap lets the canvas show through the notch, which is what makes the arrows read. First and last keep a 6px radius on their flat side.",
    ),
    dict(
        id="wizard-header",
        name="Wizard header",
        family="Pattern",
        tags=["header", "step-of", "bar"],
        hero=True,
        html='''<div class="step-wizard-header">
<p class="step-wizard-header__meta">Step 2 of 4</p>
<p class="step-wizard-header__title">Choose a plan</p>
''' + sr_steps("wizard-header", CHECKOUT, 1, "Checkout progress").replace('class="step-wizard-header"', 'class="step-wizard-header__bar"') + '''
</div>''',
        css=f'''.step-wizard-header {{ display: grid; gap: 4px; width: 250px; max-width: 100%; }}
.step-wizard-header__meta {{ margin: 0; color: var(--muted, #666e7b); font-size: 12px; font-weight: 500; letter-spacing: .02em; }}
.step-wizard-header__title {{ margin: 0 0 10px; color: var(--fg, #111318); font-size: 18px; font-weight: 600; line-height: 1.2; }}
.step-wizard-header__bar {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 4px; margin: 0; padding: 0; list-style: none; }}
.step-wizard-header__item {{ height: 4px; border-radius: 2px; background: var(--line, #e5e7eb); }}
.step-wizard-header--done, .step-wizard-header--current {{ background: var(--accent, #2f62e8); }}
.step-wizard-header__sr {{ {SR} }}''',
        note="For dialogs and mobile wizards where there is no room for every label: the count and the current title do the talking, and the thin bar confirms position.",
    ),
    dict(
        id="icon-steps",
        name="Icon steps",
        family="Pattern",
        tags=["icons", "tiles", "labels-under"],
        wide=True,
        html='''<ol class="step-icon-steps" aria-label="Checkout progress">
<li class="step-icon-steps__item step-icon-steps--done"><span class="step-icon-steps__badge"><svg class="step-icon-steps__icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/></svg></span><span class="step-icon-steps__label">Account</span></li>
<li class="step-icon-steps__item step-icon-steps--current" aria-current="step"><span class="step-icon-steps__badge"><svg class="step-icon-steps__icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3l9 5-9 5-9-5z"/><path d="M3 13l9 5 9-5"/></svg></span><span class="step-icon-steps__label">Plan</span></li>
<li class="step-icon-steps__item step-icon-steps--todo"><span class="step-icon-steps__badge"><svg class="step-icon-steps__icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="2" y="5" width="20" height="14" rx="2"/><path d="M2 10h20"/></svg></span><span class="step-icon-steps__label">Payment</span></li>
<li class="step-icon-steps__item step-icon-steps--todo"><span class="step-icon-steps__badge"><svg class="step-icon-steps__icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M8 12l3 3 5-6"/></svg></span><span class="step-icon-steps__label">Review</span></li>
</ol>''',
        css='''.step-icon-steps { display: flex; width: 560px; max-width: 100%; margin: 0; padding: 0; list-style: none; font-size: 13px; }
.step-icon-steps__item { position: relative; flex: 1; display: flex; flex-direction: column; align-items: center; gap: 8px; color: var(--muted, #666e7b); text-align: center; }
.step-icon-steps__item:not(:last-child)::after { content: ""; position: absolute; top: 17px; left: calc(50% + 26px); right: calc(-50% + 26px); height: 2px; background: var(--line, #e5e7eb); }
.step-icon-steps--done:not(:last-child)::after { background: var(--accent, #2f62e8); }
.step-icon-steps__badge { display: grid; place-items: center; width: 36px; height: 36px; border-radius: 10px; background: var(--bg-2, #f4f5f7); color: var(--muted, #666e7b); }
.step-icon-steps__icon { width: 18px; height: 18px; }
.step-icon-steps--done .step-icon-steps__badge { background: color-mix(in srgb, var(--accent, #2f62e8) 14%, var(--bg, #fff)); color: var(--accent, #2f62e8); }
.step-icon-steps--current .step-icon-steps__badge { background: var(--accent, #2f62e8); color: var(--on-accent, #fff); box-shadow: 0 4px 12px color-mix(in srgb, var(--accent, #2f62e8) 35%, transparent); }
.step-icon-steps--done, .step-icon-steps--current { color: var(--fg, #111318); }
.step-icon-steps--current { font-weight: 600; }''',
        note="One icon per step in a 36px tile; the current tile is the only solid one and the only one with a shadow. Icons are decorative, so the label does the work.",
    ),
    dict(
        id="ring-percent",
        name="Percentage ring",
        family="Pattern",
        tags=["ring", "conic", "summary"],
        html='''<div class="step-ring-percent" role="group" aria-label="Checkout progress">
<span class="step-ring-percent__ring" role="img" aria-label="2 of 4 steps complete"><span class="step-ring-percent__num">2/4</span></span>
<span class="step-ring-percent__text"><span class="step-ring-percent__label">Current step</span><strong class="step-ring-percent__title">Payment details</strong></span>
</div>''',
        css='''.step-ring-percent { display: inline-flex; align-items: center; gap: 14px; }
.step-ring-percent__ring { position: relative; display: grid; place-items: center; width: 56px; height: 56px; color: var(--fg, #111318); font-size: 13px; font-weight: 600; font-variant-numeric: tabular-nums; }
.step-ring-percent__ring::before { content: ""; position: absolute; inset: 0; border-radius: 50%; background: conic-gradient(var(--accent, #2f62e8) 0 50%, var(--line, #e5e7eb) 50% 100%); -webkit-mask: radial-gradient(farthest-side, transparent calc(100% - 6px), #000 calc(100% - 5.5px)); mask: radial-gradient(farthest-side, transparent calc(100% - 6px), #000 calc(100% - 5.5px)); }
.step-ring-percent__text { display: grid; gap: 2px; }
.step-ring-percent__label { color: var(--muted, #666e7b); font-size: 12px; }
.step-ring-percent__title { color: var(--fg, #111318); font-size: 14px; font-weight: 600; }''',
        note="A conic gradient masked to a 6px ring; change the two 50% stops to move the fill. The ring is role=img with the count spelled out, so the number inside is not read twice.",
    ),
    dict(
        id="mobile-compact",
        name="Mobile compact",
        family="Pattern",
        tags=["mobile", "thin-bar", "count"],
        html='''<div class="step-mobile-compact" role="group" aria-label="Checkout, step 2 of 4: Plan">
<div class="step-mobile-compact__row"><span class="step-mobile-compact__title">Plan</span><span class="step-mobile-compact__count">2/4</span></div>
<div class="step-mobile-compact__bar"></div>
</div>''',
        css='''.step-mobile-compact { display: grid; gap: 8px; width: 240px; max-width: 100%; font-size: 14px; }
.step-mobile-compact__row { display: flex; align-items: baseline; justify-content: space-between; gap: 12px; }
.step-mobile-compact__title { color: var(--fg, #111318); font-weight: 600; }
.step-mobile-compact__count { color: var(--muted, #666e7b); font-size: 12px; font-variant-numeric: tabular-nums; }
.step-mobile-compact__bar { height: 3px; border-radius: 2px; background: linear-gradient(90deg, var(--accent, #2f62e8) 0 50%, var(--line, #e5e7eb) 50%); }''',
        note="Title, count and a 3px bar: the smallest stepper that still answers 'where am I'. Fits under a mobile app bar.",
    ),
    dict(
        id="rail-substeps",
        name="Rail with substeps",
        family="Pattern",
        tags=["vertical", "nested", "rail"],
        html='''<ol class="step-rail-substeps" aria-label="Setup progress">
<li class="step-rail-substeps__item step-rail-substeps--done">Workspace</li>
<li class="step-rail-substeps__item step-rail-substeps--current">Team
<ol class="step-rail-substeps__sub"><li class="step-rail-substeps__substep step-rail-substeps--done">Invite members</li><li class="step-rail-substeps__substep step-rail-substeps--current" aria-current="step">Assign roles</li><li class="step-rail-substeps__substep step-rail-substeps--todo">Set permissions</li></ol></li>
<li class="step-rail-substeps__item step-rail-substeps--todo">Billing</li>
</ol>''',
        css='''.step-rail-substeps { position: relative; width: 220px; max-width: 100%; margin: 0; padding: 0 0 0 22px; list-style: none; font-size: 13px; }
.step-rail-substeps::before { content: ""; position: absolute; left: 5px; top: 13px; bottom: 11px; width: 2px; background: var(--line, #e5e7eb); }
.step-rail-substeps__item { position: relative; padding: 3px 0; color: var(--fg, #111318); font-weight: 600; }
.step-rail-substeps__item::before { content: ""; position: absolute; left: -22px; top: 7px; width: 12px; height: 12px; box-sizing: border-box; border: 2px solid var(--line, #e5e7eb); border-radius: 50%; background: var(--bg, #fff); }
.step-rail-substeps__item.step-rail-substeps--done::before { border-color: var(--accent, #2f62e8); background: var(--accent, #2f62e8); }
.step-rail-substeps__item.step-rail-substeps--current::before { border-color: var(--accent, #2f62e8); }
.step-rail-substeps__item.step-rail-substeps--todo { color: var(--muted, #666e7b); font-weight: 500; }
.step-rail-substeps__sub { margin: 2px 0 0; padding: 0; list-style: none; font-size: 12px; font-weight: 400; }
.step-rail-substeps__substep { position: relative; padding: 2px 0 2px 14px; color: var(--muted, #666e7b); }
.step-rail-substeps__substep::before { content: ""; position: absolute; left: 0; top: 8px; width: 6px; height: 6px; border-radius: 50%; background: var(--line, #e5e7eb); }
.step-rail-substeps__substep.step-rail-substeps--done::before { background: var(--accent, #2f62e8); }
.step-rail-substeps__substep.step-rail-substeps--current { color: var(--fg, #111318); font-weight: 600; }
.step-rail-substeps__substep.step-rail-substeps--current::before { background: var(--fg, #111318); }''',
        note="One rail, two levels. Only the active substep carries aria-current; the parent step is marked current by class alone so assistive tech hears one current position, not two.",
    ),
    dict(
        id="status-badges",
        name="Status badges",
        family="Pattern",
        tags=["vertical", "badges", "list"],
        html='''<ol class="step-status-badges" aria-label="Onboarding progress">
<li class="step-status-badges__item step-status-badges--done"><span class="step-status-badges__label">Verify email</span><span class="step-status-badges__badge">Done</span></li>
<li class="step-status-badges__item step-status-badges--current" aria-current="step"><span class="step-status-badges__label">Connect bank</span><span class="step-status-badges__badge">In progress</span></li>
<li class="step-status-badges__item step-status-badges--todo"><span class="step-status-badges__label">Invite team</span><span class="step-status-badges__badge">Pending</span></li>
</ol>''',
        css='''.step-status-badges { width: 250px; max-width: 100%; margin: 0; padding: 0; list-style: none; font-size: 13px; }
.step-status-badges__item { display: flex; align-items: center; justify-content: space-between; gap: 12px; min-height: 40px; padding: 0 2px; border-bottom: 1px solid var(--line, #e5e7eb); color: var(--fg, #111318); font-weight: 500; }
.step-status-badges__item:last-child { border-bottom: 0; }
.step-status-badges__badge { padding: 3px 8px; border-radius: 999px; background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); font-size: 11px; font-weight: 600; letter-spacing: .02em; white-space: nowrap; }
.step-status-badges--done .step-status-badges__badge { background: #dcfce7; color: #166534; }
.step-status-badges--current .step-status-badges__badge { background: var(--accent, #2f62e8); color: var(--on-accent, #fff); }
.step-status-badges--todo { color: var(--muted, #666e7b); }''',
        note="A checklist rather than a path: each row names its state in words, which suits onboarding where steps can be done out of order. Done is a fixed green (5.9:1) so the accent stays reserved for the active row.",
    ),
    dict(
        id="timeline-dates",
        name="Timeline with dates",
        family="Pattern",
        tags=["vertical", "dates", "rail"],
        html=steps("timeline-dates", [
            f'<time class="step-timeline-dates__date">{d}</time><span class="step-timeline-dates__title">{t}</span>'
            for d, t in [("12 Jan", "Kickoff"), ("2 Feb", "Design review"), ("9 Mar", "Build"), ("1 Apr", "Launch")]
        ], 2, "Release timeline"),
        css='''.step-timeline-dates { display: grid; gap: 14px; width: 240px; max-width: 100%; margin: 0; padding: 0; list-style: none; font-size: 13px; }
.step-timeline-dates__item { position: relative; display: grid; grid-template-columns: 44px 12px 1fr; align-items: center; column-gap: 12px; color: var(--muted, #666e7b); }
.step-timeline-dates__date { grid-column: 1; font-size: 12px; font-variant-numeric: tabular-nums; text-align: right; white-space: nowrap; }
.step-timeline-dates__item::before { content: ""; grid-column: 2; justify-self: center; z-index: 1; width: 10px; height: 10px; box-sizing: border-box; border: 2px solid var(--muted, #666e7b); border-radius: 50%; background: var(--bg, #fff); }
.step-timeline-dates__item:not(:last-child)::after { content: ""; position: absolute; left: 61px; top: 50%; width: 2px; height: calc(100% + 14px); background: var(--line, #e5e7eb); }
.step-timeline-dates__title { grid-column: 3; }
.step-timeline-dates--done::before { border-color: var(--accent, #2f62e8); background: var(--accent, #2f62e8); }
.step-timeline-dates--done:not(:last-child)::after { background: var(--accent, #2f62e8); }
.step-timeline-dates--done .step-timeline-dates__title { color: var(--fg, #111318); }
.step-timeline-dates--current::before { border-color: var(--accent, #2f62e8); box-shadow: 0 0 0 3px color-mix(in srgb, var(--accent, #2f62e8) 20%, transparent); }
.step-timeline-dates--current { color: var(--fg, #111318); font-weight: 600; }''',
        note="Dates in a right-aligned 44px column with tabular figures, so the rail stays straight whatever the date length. The rail segment runs from one dot centre to the next.",
    ),
    dict(
        id="order-tracker",
        name="Order tracker",
        family="Pattern",
        tags=["tracker", "pulse", "dates"],
        wide=True,
        html=steps("order-tracker", [
            f'<span class="step-order-tracker__dot"></span><span class="step-order-tracker__label">{t}</span><span class="step-order-tracker__date">{d}</span>'
            for t, d in [("Ordered", "2 Mar"), ("Shipped", "4 Mar"), ("Delivered", "Expected 7 Mar")]
        ], 1, "Order status"),
        css='''.step-order-tracker { display: flex; width: 480px; max-width: 100%; margin: 0; padding: 0; list-style: none; font-size: 13px; }
.step-order-tracker__item { position: relative; flex: 1; display: flex; flex-direction: column; align-items: center; gap: 4px; color: var(--muted, #666e7b); text-align: center; }
.step-order-tracker__item:not(:last-child)::after { content: ""; position: absolute; top: 7px; left: calc(50% + 12px); right: calc(-50% + 12px); height: 2px; background: var(--line, #e5e7eb); }
.step-order-tracker--done:not(:last-child)::after { background: var(--accent, #2f62e8); }
.step-order-tracker__dot { position: relative; width: 16px; height: 16px; box-sizing: border-box; margin-bottom: 6px; border: 2px solid var(--line, #e5e7eb); border-radius: 50%; background: var(--bg, #fff); }
.step-order-tracker--done .step-order-tracker__dot { border-color: var(--accent, #2f62e8); background: var(--accent, #2f62e8); }
.step-order-tracker--current .step-order-tracker__dot { border-color: var(--accent, #2f62e8); background: var(--accent, #2f62e8); box-shadow: inset 0 0 0 3px var(--bg, #fff); }
.step-order-tracker--current .step-order-tracker__dot::after { content: ""; position: absolute; inset: -2px; border: 2px solid var(--accent, #2f62e8); border-radius: 50%; animation: step-order-tracker-pulse 1.6s ease-out infinite; }
.step-order-tracker__label { color: var(--fg, #111318); font-weight: 600; }
.step-order-tracker--todo .step-order-tracker__label { color: var(--muted, #666e7b); font-weight: 500; }
.step-order-tracker__date { font-size: 12px; }
@keyframes step-order-tracker-pulse { 0% { transform: scale(.8); opacity: 1; } 100% { transform: scale(1.9); opacity: 0; } }
@media (prefers-reduced-motion: reduce) { .step-order-tracker--current .step-order-tracker__dot::after { animation: none; inset: -5px; opacity: .4; } }''',
        note="Ordered, shipped, delivered. The current dot pulses a ring outward; with reduced motion the ring stays as a still halo, so the state is not lost when the animation is.",
    ),
    dict(
        id="milestone-line",
        name="Milestone line",
        family="Pattern",
        tags=["horizontal", "dates", "milestones"],
        wide=True,
        html=steps("milestone-line", [
            f'<time class="step-milestone-line__date">{d}</time><span class="step-milestone-line__label">{t}</span>'
            for d, t in [("12 Jan", "Kickoff"), ("2 Feb", "Design"), ("9 Mar", "Build"), ("1 Apr", "Launch")]
        ], 2, "Release timeline"),
        css='''.step-milestone-line { display: flex; width: 560px; max-width: 100%; margin: 0; padding: 0; list-style: none; font-size: 13px; }
.step-milestone-line__item { position: relative; flex: 1; display: flex; flex-direction: column; align-items: center; color: var(--muted, #666e7b); text-align: center; }
.step-milestone-line__date { margin-bottom: 8px; font-size: 11px; font-variant-numeric: tabular-nums; letter-spacing: .06em; line-height: 16px; text-transform: uppercase; }
.step-milestone-line__item::before { content: ""; order: 1; position: relative; z-index: 1; width: 12px; height: 12px; box-sizing: border-box; margin-bottom: 8px; border: 2px solid var(--muted, #666e7b); border-radius: 50%; background: var(--bg, #fff); }
.step-milestone-line__label { order: 2; color: var(--fg, #111318); font-weight: 500; }
.step-milestone-line__item:not(:last-child)::after { content: ""; position: absolute; top: 29px; left: 50%; width: 100%; height: 2px; background: var(--line, #e5e7eb); }
.step-milestone-line--done:not(:last-child)::after { background: var(--accent, #2f62e8); }
.step-milestone-line--done::before { border-color: var(--accent, #2f62e8); background: var(--accent, #2f62e8); }
.step-milestone-line--current::before { border-color: var(--accent, #2f62e8); background: var(--accent, #2f62e8); box-shadow: 0 0 0 4px color-mix(in srgb, var(--accent, #2f62e8) 20%, transparent); }
.step-milestone-line--current .step-milestone-line__label { color: var(--accent, #2f62e8); font-weight: 600; }
.step-milestone-line--todo .step-milestone-line__label { color: var(--muted, #666e7b); }''',
        note="Dates above, names below, dots on one line: a roadmap strip rather than a form stepper. The dot is the list item's ::before placed with flex order, so the markup is the same as every other stepper here.",
    ),
]

# Done steps say so in words (the model's done-sr rule): a check, a fill or a coloured rail alone reads as four plain
# items to a screen reader. Hidden text goes at the end of each done step: "Account, completed".
def _done_sr(p):
    sid = p["id"]
    p["html"] = _re.sub(r'(<li class="[^"]*step-' + sid + r'--done"[^>]*>.*?)(</li>)',
                        lambda m: m.group(1) + f'<span class="step-{sid}__sr">, completed</span>' + m.group(2), p["html"], flags=_re.S)
    if f".step-{sid}__sr" not in p["css"]:
        p["css"] = p["css"].rstrip() + f"\n.step-{sid}__sr {{ {SR} }}"


for _p in PATTERNS:
    if _p["id"] in ("chevron-arrows", "wizard-header", "icon-steps", "rail-substeps", "timeline-dates", "order-tracker", "milestone-line"):
        _done_sr(_p)

STYLES = LOOK_STYLES + PATTERNS


# Creative set: styles/_creative.py and styles/_creative_*.py
import importlib.util as _cu
from pathlib import Path as _CP
_cs = _cu.spec_from_file_location("_creative", _CP(__file__).with_name("_creative.py"))
_creative = _cu.module_from_spec(_cs)
_cs.loader.exec_module(_creative)
if _creative.CREATIVE.get("stepper"):
    STYLES = list(STYLES) + _creative.CREATIVE["stepper"]
    COMPONENT["families"] = list(COMPONENT["families"]) + ["Creative"]

# Curation (styles/_retired.py): styles that are dated, repeat another style's idea or belong to another component
# are taken off the page here. Their definitions stay above, so removing one line from the list brings one back.
import importlib.util as _ru
from pathlib import Path as _RP
_rs = _ru.spec_from_file_location("_retired", _RP(__file__).with_name("_retired.py"))
_retired = _ru.module_from_spec(_rs)
_rs.loader.exec_module(_retired)
STYLES = _retired.keep(COMPONENT["slug"], STYLES, globals().get("MODEL"), COMPONENT)
