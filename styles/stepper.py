"""Steppers & progress steps: static ordered lists. Each step is an <li> that carries its state as a
modifier (--done / --current / --todo); the current one also carries aria-current="step". Wiring real
state later means moving one class and one attribute, not touching the CSS. Connectors are pseudo-elements."""

COMPONENT = dict(
    slug="stepper",
    name="Steppers & progress steps",
    short="Steppers",
    prefix="step",
    blurb="Numbered, dotted and timeline steps with one clear current step and aria-current set.",
    families=["Horizontal", "Vertical", "Dots", "Numbered", "Timeline"],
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


STYLES = [
    # --------------------------------------------------------------- Numbered
    dict(
        id="numbered-line",
        name="Numbered line",
        family="Numbered",
        tags=["default", "connector", "labels-under"],
        wide=True,
        html=numbered("numbered-line", CHECKOUT, 1, "Checkout progress"),
        css='''.step-numbered-line { display: flex; width: 560px; max-width: 100%; margin: 0; padding: 0; list-style: none; font-size: 13px; }
.step-numbered-line__item { position: relative; flex: 1; display: flex; flex-direction: column; align-items: center; gap: 8px; color: var(--muted, #6b7280); text-align: center; }
.step-numbered-line__item:not(:last-child)::after { content: ""; position: absolute; top: 13px; left: calc(50% + 22px); right: calc(-50% + 22px); height: 2px; background: var(--line, #e5e7eb); }
.step-numbered-line--done:not(:last-child)::after { background: var(--accent, #2f62e8); }
.step-numbered-line__dot { display: grid; place-items: center; width: 28px; height: 28px; box-sizing: border-box; border: 2px solid var(--line, #e5e7eb); border-radius: 50%; background: var(--bg, #fff); color: var(--muted, #6b7280); font-size: 12px; font-weight: 600; line-height: 1; }
.step-numbered-line--done .step-numbered-line__dot { border-color: var(--accent, #2f62e8); background: var(--accent, #2f62e8); color: var(--on-accent, #fff); }
.step-numbered-line--current .step-numbered-line__dot { border-color: var(--accent, #2f62e8); color: var(--accent, #2f62e8); }
.step-numbered-line--done { color: var(--fg, #111318); }
.step-numbered-line--current { color: var(--fg, #111318); font-weight: 600; }''',
        note="The default stepper. The connector is drawn by each step from its own centre to the next, so the list needs no wrapper and any step count works.",
    ),
    dict(
        id="pill-steps",
        name="Pill steps",
        family="Numbered",
        tags=["pill", "soft", "connector"],
        wide=True,
        html='''<ol class="step-pill-steps" aria-label="Checkout progress">
<li class="step-pill-steps__item step-pill-steps--done"><span class="step-pill-steps__pill"><span class="step-pill-steps__n">''' + check("pill-steps", 12) + '''</span>Account</span></li>
<li class="step-pill-steps__item step-pill-steps--current" aria-current="step"><span class="step-pill-steps__pill"><span class="step-pill-steps__n">2</span>Plan</span></li>
<li class="step-pill-steps__item step-pill-steps--todo"><span class="step-pill-steps__pill"><span class="step-pill-steps__n">3</span>Payment</span></li>
<li class="step-pill-steps__item step-pill-steps--todo"><span class="step-pill-steps__pill"><span class="step-pill-steps__n">4</span>Review</span></li>
</ol>''',
        css='''.step-pill-steps { display: flex; align-items: center; margin: 0; padding: 0; list-style: none; font-size: 13px; }
.step-pill-steps__item { display: flex; align-items: center; }
.step-pill-steps__item + .step-pill-steps__item::before { content: ""; width: 20px; height: 2px; margin: 0 6px; background: var(--line, #e5e7eb); }
.step-pill-steps--done + .step-pill-steps__item::before { background: var(--accent, #2f62e8); }
.step-pill-steps__pill { display: inline-flex; align-items: center; gap: 8px; height: 32px; padding: 0 12px 0 6px; box-sizing: border-box; border: 1px solid var(--line, #e5e7eb); border-radius: 999px; color: var(--muted, #6b7280); font-weight: 500; white-space: nowrap; }
.step-pill-steps__n { display: grid; place-items: center; width: 20px; height: 20px; border-radius: 50%; background: var(--bg-2, #f4f5f7); color: var(--muted, #6b7280); font-size: 11px; font-weight: 600; line-height: 1; }
.step-pill-steps--done .step-pill-steps__pill { border-color: transparent; background: color-mix(in srgb, var(--accent, #2f62e8) 12%, var(--bg, #fff)); color: var(--fg, #111318); }
.step-pill-steps--done .step-pill-steps__n { background: var(--accent, #2f62e8); color: var(--on-accent, #fff); }
.step-pill-steps--current .step-pill-steps__pill { border-color: var(--accent, #2f62e8); color: var(--fg, #111318); font-weight: 600; }
.step-pill-steps--current .step-pill-steps__n { background: var(--accent, #2f62e8); color: var(--on-accent, #fff); }''',
        note="The connector between two pills takes the accent only when the step before it is done, so the line reads as progress, not decoration.",
    ),
    dict(
        id="brutalist",
        name="Brutalist squares",
        family="Numbered",
        tags=["brutalist", "mono", "hard-shadow"],
        wide=True,
        html=numbered("brutalist", CHECKOUT, 2, "Checkout progress", 14, pad=True).replace("step-brutalist__dot", "step-brutalist__n"),
        css='''.step-brutalist { display: flex; align-items: center; margin: 0; padding: 14px 16px; list-style: none; border: 2px solid #111; background: #fff; color: #111; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 12px; letter-spacing: .06em; text-transform: uppercase; }
.step-brutalist__item { display: flex; align-items: center; gap: 8px; white-space: nowrap; }
.step-brutalist__item + .step-brutalist__item::before { content: ""; width: 22px; height: 2px; margin: 0 8px; background: #111; }
.step-brutalist__n { display: grid; place-items: center; width: 30px; height: 30px; box-sizing: border-box; border: 2px solid #111; background: #fff; font-weight: 700; line-height: 1; }
.step-brutalist--done .step-brutalist__n { background: #111; color: #fff; }
.step-brutalist--current .step-brutalist__n { background: #ffd84d; box-shadow: 3px 3px 0 #111; }
.step-brutalist--current { font-weight: 700; }
.step-brutalist--todo { color: #5c5c5c; }
.step-brutalist--todo .step-brutalist__n { border-style: dashed; }''',
        note="Carries its own white panel and 2px frame so the black connectors survive the dark canvas. Done inverts, current goes yellow with a hard shadow, to-do is dashed.",
    ),
    dict(
        id="text-minimal",
        name="Text only",
        family="Numbered",
        tags=["minimal", "text", "compact"],
        html=steps("text-minimal", [f'{i + 1}<span class="step-text-minimal__sr">{t}</span>' for i, t in enumerate(CHECKOUT)], 1, "Checkout progress"),
        css=f'''.step-text-minimal {{ display: flex; align-items: center; margin: 0; padding: 0; list-style: none; color: var(--muted, #6b7280); font-size: 15px; font-variant-numeric: tabular-nums; }}
.step-text-minimal__item {{ padding: 4px 2px; }}
.step-text-minimal__item + .step-text-minimal__item::before {{ content: "\\2014"; display: inline-block; margin: 0 14px; color: var(--muted, #6b7280); font-weight: 400; }}
.step-text-minimal--done {{ color: var(--fg, #111318); }}
.step-text-minimal--current {{ color: var(--fg, #111318); font-weight: 700; text-decoration: underline; text-decoration-color: var(--accent, #2f62e8); text-decoration-thickness: 2px; text-underline-offset: 5px; }}
.step-text-minimal__sr {{ {SR} }}''',
        note="1 — 2 — 3 — 4 and nothing else. The dashes are inline-block so the current step's accent underline does not run under its separator; step names stay in the DOM for screen readers.",
    ),
    # ------------------------------------------------------------- Horizontal
    dict(
        id="inline-labels",
        name="Inline labels",
        family="Horizontal",
        tags=["labels-beside", "hairline", "compact"],
        wide=True,
        html=numbered("inline-labels", CHECKOUT, 2, "Checkout progress", 12),
        css='''.step-inline-labels { display: flex; align-items: center; width: 560px; max-width: 100%; margin: 0; padding: 0; list-style: none; font-size: 13px; }
.step-inline-labels__item { display: flex; align-items: center; gap: 8px; color: var(--muted, #6b7280); white-space: nowrap; }
.step-inline-labels__item:not(:last-child) { flex: 1; }
.step-inline-labels__item:not(:last-child)::after { content: ""; flex: 1; height: 1px; margin: 0 8px; background: var(--line, #e5e7eb); }
.step-inline-labels--done:not(:last-child)::after { background: var(--accent, #2f62e8); }
.step-inline-labels__dot { display: grid; place-items: center; width: 24px; height: 24px; box-sizing: border-box; border: 1.5px solid var(--muted, #6b7280); border-radius: 50%; color: var(--muted, #6b7280); font-size: 11px; font-weight: 600; line-height: 1; }
.step-inline-labels--done .step-inline-labels__dot { border-color: var(--accent, #2f62e8); background: var(--accent, #2f62e8); color: var(--on-accent, #fff); }
.step-inline-labels--current .step-inline-labels__dot { border-color: var(--accent, #2f62e8); color: var(--accent, #2f62e8); box-shadow: 0 0 0 4px color-mix(in srgb, var(--accent, #2f62e8) 18%, transparent); }
.step-inline-labels--done { color: var(--fg, #111318); }
.step-inline-labels--current { color: var(--fg, #111318); font-weight: 600; }''',
        note="Labels sit beside the dots and the connector is a flexible hairline, so it fits a toolbar or a dialog header at 24px tall.",
    ),
    dict(
        id="segmented-bar",
        name="Segmented bar",
        family="Horizontal",
        tags=["bar", "segments", "labels-under"],
        html=steps("segmented-bar", CHECKOUT, 1, "Checkout progress"),
        css='''.step-segmented-bar { display: grid; grid-template-columns: repeat(4, 1fr); gap: 6px; width: 250px; max-width: 100%; margin: 0; padding: 0; list-style: none; font-size: 11px; }
.step-segmented-bar__item { display: grid; gap: 8px; color: var(--muted, #6b7280); overflow: hidden; white-space: nowrap; text-overflow: ellipsis; }
.step-segmented-bar__item::before { content: ""; display: block; height: 6px; border-radius: 3px; background: var(--line, #e5e7eb); }
.step-segmented-bar--done::before { background: var(--accent, #2f62e8); }
.step-segmented-bar--current::before { background: linear-gradient(90deg, var(--accent, #2f62e8) 0 50%, var(--line, #e5e7eb) 50%); }
.step-segmented-bar--current { color: var(--fg, #111318); font-weight: 600; }''',
        note="Four equal segments; the current one is half filled so 'in progress' is visible even before the label is read.",
    ),
    dict(
        id="chevron-arrows",
        name="Chevron arrows",
        family="Horizontal",
        tags=["arrows", "clip-path", "breadcrumb"],
        wide=True,
        html=numbered("chevron-arrows", CHECKOUT, 2, "Checkout progress", 12).replace("step-chevron-arrows__dot", "step-chevron-arrows__n"),
        css='''.step-chevron-arrows { display: flex; gap: 4px; width: 560px; max-width: 100%; margin: 0; padding: 0; list-style: none; font-size: 13px; }
.step-chevron-arrows__item { flex: 1; display: flex; align-items: center; gap: 8px; height: 36px; padding: 0 12px 0 26px; background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); font-weight: 500; white-space: nowrap; overflow: hidden; clip-path: polygon(0 0, calc(100% - 14px) 0, 100% 50%, calc(100% - 14px) 100%, 0 100%, 14px 50%); }
.step-chevron-arrows__item:first-child { padding-left: 16px; border-radius: 6px 0 0 6px; clip-path: polygon(0 0, calc(100% - 14px) 0, 100% 50%, calc(100% - 14px) 100%, 0 100%); }
.step-chevron-arrows__item:last-child { border-radius: 0 6px 6px 0; clip-path: polygon(0 0, 100% 0, 100% 100%, 0 100%, 14px 50%); }
.step-chevron-arrows__n { display: grid; place-items: center; width: 18px; height: 18px; border-radius: 50%; background: var(--bg, #fff); color: var(--muted, #6b7280); font-size: 11px; font-weight: 600; line-height: 1; }
.step-chevron-arrows--done { background: color-mix(in srgb, var(--accent, #2f62e8) 14%, var(--bg, #fff)); }
.step-chevron-arrows--done .step-chevron-arrows__n { background: var(--accent, #2f62e8); color: var(--on-accent, #fff); }
.step-chevron-arrows--current { background: var(--accent, #2f62e8); color: var(--on-accent, #fff); }
.step-chevron-arrows--current .step-chevron-arrows__n { background: var(--on-accent, #fff); color: var(--accent, #2f62e8); }''',
        note="Breadcrumb-style arrows cut with clip-path; the 4px gap lets the canvas show through the notch, which is what makes the arrows read. First and last keep a 6px radius on their flat side.",
    ),
    dict(
        id="editorial-bars",
        name="Editorial bars",
        family="Horizontal",
        tags=["underline", "mono", "typographic"],
        wide=True,
        html=steps("editorial-bars", [f'<span class="step-editorial-bars__n">{i + 1:02d}</span><span class="step-editorial-bars__label">{t}</span>' for i, t in enumerate(CHECKOUT)], 1, "Checkout progress"),
        css='''.step-editorial-bars { display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; width: 560px; max-width: 100%; margin: 0; padding: 0; list-style: none; }
.step-editorial-bars__item { display: grid; gap: 4px; padding-bottom: 10px; border-bottom: 3px solid var(--line, #e5e7eb); color: var(--muted, #6b7280); }
.step-editorial-bars__n { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 11px; letter-spacing: .08em; }
.step-editorial-bars__label { font-size: 14px; font-weight: 500; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.step-editorial-bars--done { border-color: var(--accent, #2f62e8); color: var(--fg, #111318); }
.step-editorial-bars--current { border-color: var(--fg, #111318); color: var(--fg, #111318); }
.step-editorial-bars--current .step-editorial-bars__n { color: var(--accent, #2f62e8); font-weight: 700; }
.step-editorial-bars--current .step-editorial-bars__label { font-weight: 600; }''',
        note="A continuous 3px rule broken into steps, with mono counters above. Done bars take the accent and the current bar goes ink, so the eye lands on the darkest segment.",
    ),
    dict(
        id="wizard-header",
        name="Wizard header",
        family="Horizontal",
        tags=["header", "step-of", "bar"],
        hero=True,
        html='''<div class="step-wizard-header">
<p class="step-wizard-header__meta">Step 2 of 4</p>
<p class="step-wizard-header__title">Choose a plan</p>
''' + sr_steps("wizard-header", CHECKOUT, 1, "Checkout progress").replace('class="step-wizard-header"', 'class="step-wizard-header__bar"') + '''
</div>''',
        css=f'''.step-wizard-header {{ display: grid; gap: 4px; width: 250px; max-width: 100%; }}
.step-wizard-header__meta {{ margin: 0; color: var(--muted, #6b7280); font-size: 12px; font-weight: 500; letter-spacing: .02em; }}
.step-wizard-header__title {{ margin: 0 0 10px; color: var(--fg, #111318); font-size: 18px; font-weight: 600; line-height: 1.2; }}
.step-wizard-header__bar {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 4px; margin: 0; padding: 0; list-style: none; }}
.step-wizard-header__item {{ height: 4px; border-radius: 2px; background: var(--line, #e5e7eb); }}
.step-wizard-header--done, .step-wizard-header--current {{ background: var(--accent, #2f62e8); }}
.step-wizard-header__sr {{ {SR} }}''',
        note="For dialogs and mobile wizards where there is no room for every label: the count and the current title do the talking, and the thin bar confirms position.",
    ),
    dict(
        id="dark-glass",
        name="Dark glass",
        family="Horizontal",
        tags=["glass", "dark", "gradient"],
        wide=True,
        html=numbered("dark-glass", CHECKOUT, 1, "Checkout progress", 12),
        css='''.step-dark-glass { display: flex; align-items: center; width: 560px; max-width: 100%; margin: 0; padding: 18px 20px; box-sizing: border-box; list-style: none; border-radius: 14px; background: radial-gradient(120% 160% at 0% 0%, #2a3566 0%, #141a33 60%, #0b0e1c 100%); font-size: 13px; }
.step-dark-glass__item { display: flex; align-items: center; gap: 8px; color: rgba(255, 255, 255, .62); white-space: nowrap; }
.step-dark-glass__item:not(:last-child) { flex: 1; }
.step-dark-glass__item:not(:last-child)::after { content: ""; flex: 1; height: 1px; margin: 0 10px; background: rgba(255, 255, 255, .18); }
.step-dark-glass--done:not(:last-child)::after { background: rgba(255, 255, 255, .5); }
.step-dark-glass__dot { display: grid; place-items: center; width: 26px; height: 26px; box-sizing: border-box; border: 1px solid rgba(255, 255, 255, .28); border-radius: 50%; background: rgba(255, 255, 255, .1); backdrop-filter: blur(8px); -webkit-backdrop-filter: blur(8px); color: #fff; font-size: 11px; font-weight: 600; line-height: 1; }
.step-dark-glass--done .step-dark-glass__dot { background: #fff; color: #141a33; }
.step-dark-glass--current .step-dark-glass__dot { border-color: #fff; box-shadow: 0 0 0 3px rgba(255, 255, 255, .18); }
.step-dark-glass--done { color: rgba(255, 255, 255, .85); }
.step-dark-glass--current { color: #fff; font-weight: 600; }''',
        note="Brings its own navy backdrop so the frosted dots have something to blur. To-do labels are white at 62%, which is about 6.5:1 on the panel.",
    ),
    dict(
        id="icon-steps",
        name="Icon steps",
        family="Horizontal",
        tags=["icons", "tiles", "labels-under"],
        wide=True,
        html='''<ol class="step-icon-steps" aria-label="Checkout progress">
<li class="step-icon-steps__item step-icon-steps--done"><span class="step-icon-steps__badge"><svg class="step-icon-steps__icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/></svg></span><span class="step-icon-steps__label">Account</span></li>
<li class="step-icon-steps__item step-icon-steps--current" aria-current="step"><span class="step-icon-steps__badge"><svg class="step-icon-steps__icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3l9 5-9 5-9-5z"/><path d="M3 13l9 5 9-5"/></svg></span><span class="step-icon-steps__label">Plan</span></li>
<li class="step-icon-steps__item step-icon-steps--todo"><span class="step-icon-steps__badge"><svg class="step-icon-steps__icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="2" y="5" width="20" height="14" rx="2"/><path d="M2 10h20"/></svg></span><span class="step-icon-steps__label">Payment</span></li>
<li class="step-icon-steps__item step-icon-steps--todo"><span class="step-icon-steps__badge"><svg class="step-icon-steps__icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M8 12l3 3 5-6"/></svg></span><span class="step-icon-steps__label">Review</span></li>
</ol>''',
        css='''.step-icon-steps { display: flex; width: 560px; max-width: 100%; margin: 0; padding: 0; list-style: none; font-size: 13px; }
.step-icon-steps__item { position: relative; flex: 1; display: flex; flex-direction: column; align-items: center; gap: 8px; color: var(--muted, #6b7280); text-align: center; }
.step-icon-steps__item:not(:last-child)::after { content: ""; position: absolute; top: 17px; left: calc(50% + 26px); right: calc(-50% + 26px); height: 2px; background: var(--line, #e5e7eb); }
.step-icon-steps--done:not(:last-child)::after { background: var(--accent, #2f62e8); }
.step-icon-steps__badge { display: grid; place-items: center; width: 36px; height: 36px; border-radius: 10px; background: var(--bg-2, #f4f5f7); color: var(--muted, #6b7280); }
.step-icon-steps__icon { width: 18px; height: 18px; }
.step-icon-steps--done .step-icon-steps__badge { background: color-mix(in srgb, var(--accent, #2f62e8) 14%, var(--bg, #fff)); color: var(--accent, #2f62e8); }
.step-icon-steps--current .step-icon-steps__badge { background: var(--accent, #2f62e8); color: var(--on-accent, #fff); box-shadow: 0 4px 12px color-mix(in srgb, var(--accent, #2f62e8) 35%, transparent); }
.step-icon-steps--done, .step-icon-steps--current { color: var(--fg, #111318); }
.step-icon-steps--current { font-weight: 600; }''',
        note="One icon per step in a 36px tile; the current tile is the only solid one and the only one with a shadow. Icons are decorative, so the label does the work.",
    ),
    # ------------------------------------------------------------------- Dots
    dict(
        id="dot-progress",
        name="Dot progress",
        family="Dots",
        tags=["dots", "compact", "carousel"],
        html=sr_steps("dot-progress", CHECKOUT, 1, "Checkout progress"),
        css=f'''.step-dot-progress {{ display: inline-flex; align-items: center; gap: 8px; margin: 0; padding: 0; list-style: none; }}
.step-dot-progress__item {{ width: 8px; height: 8px; box-sizing: border-box; border: 2px solid var(--muted, #6b7280); border-radius: 4px; transition: width .2s, background-color .2s; }}
.step-dot-progress--done {{ border-color: var(--accent, #2f62e8); background: var(--accent, #2f62e8); }}
.step-dot-progress--current {{ width: 24px; border-color: var(--accent, #2f62e8); background: var(--accent, #2f62e8); }}
.step-dot-progress__sr {{ {SR} }}''',
        note="The current dot stretches into a 24px pill, so shape, not only colour, tells done from current. Step names stay in the DOM for screen readers.",
    ),
    dict(
        id="ring-percent",
        name="Percentage ring",
        family="Dots",
        tags=["ring", "conic", "summary"],
        html='''<div class="step-ring-percent" role="group" aria-label="Checkout progress">
<span class="step-ring-percent__ring" role="img" aria-label="2 of 4 steps complete"><span class="step-ring-percent__num">2/4</span></span>
<span class="step-ring-percent__text"><span class="step-ring-percent__label">Current step</span><strong class="step-ring-percent__title">Payment details</strong></span>
</div>''',
        css='''.step-ring-percent { display: inline-flex; align-items: center; gap: 14px; }
.step-ring-percent__ring { position: relative; display: grid; place-items: center; width: 56px; height: 56px; color: var(--fg, #111318); font-size: 13px; font-weight: 600; font-variant-numeric: tabular-nums; }
.step-ring-percent__ring::before { content: ""; position: absolute; inset: 0; border-radius: 50%; background: conic-gradient(var(--accent, #2f62e8) 0 50%, var(--line, #e5e7eb) 50% 100%); -webkit-mask: radial-gradient(farthest-side, transparent calc(100% - 6px), #000 calc(100% - 5.5px)); mask: radial-gradient(farthest-side, transparent calc(100% - 6px), #000 calc(100% - 5.5px)); }
.step-ring-percent__text { display: grid; gap: 2px; }
.step-ring-percent__label { color: var(--muted, #6b7280); font-size: 12px; }
.step-ring-percent__title { color: var(--fg, #111318); font-size: 14px; font-weight: 600; }''',
        note="A conic gradient masked to a 6px ring; change the two 50% stops to move the fill. The ring is role=img with the count spelled out, so the number inside is not read twice.",
    ),
    dict(
        id="mobile-compact",
        name="Mobile compact",
        family="Dots",
        tags=["mobile", "thin-bar", "count"],
        html='''<div class="step-mobile-compact" role="group" aria-label="Checkout, step 2 of 4: Plan">
<div class="step-mobile-compact__row"><span class="step-mobile-compact__title">Plan</span><span class="step-mobile-compact__count">2/4</span></div>
<div class="step-mobile-compact__bar"></div>
</div>''',
        css='''.step-mobile-compact { display: grid; gap: 8px; width: 240px; max-width: 100%; font-size: 14px; }
.step-mobile-compact__row { display: flex; align-items: baseline; justify-content: space-between; gap: 12px; }
.step-mobile-compact__title { color: var(--fg, #111318); font-weight: 600; }
.step-mobile-compact__count { color: var(--muted, #6b7280); font-size: 12px; font-variant-numeric: tabular-nums; }
.step-mobile-compact__bar { height: 3px; border-radius: 2px; background: linear-gradient(90deg, var(--accent, #2f62e8) 0 50%, var(--line, #e5e7eb) 50%); }''',
        note="Title, count and a 3px bar: the smallest stepper that still answers 'where am I'. Fits under a mobile app bar.",
    ),
    # --------------------------------------------------------------- Vertical
    dict(
        id="vertical-desc",
        name="Vertical descriptions",
        family="Vertical",
        tags=["vertical", "descriptions", "connector"],
        html='''<ol class="step-vertical-desc" aria-label="Setup progress">
<li class="step-vertical-desc__item step-vertical-desc--done"><span class="step-vertical-desc__dot">''' + check("vertical-desc", 12) + '''</span><span class="step-vertical-desc__title">Create account</span><span class="step-vertical-desc__desc">Email and password</span></li>
<li class="step-vertical-desc__item step-vertical-desc--current" aria-current="step"><span class="step-vertical-desc__dot">2</span><span class="step-vertical-desc__title">Choose a plan</span><span class="step-vertical-desc__desc">Team or Business</span></li>
<li class="step-vertical-desc__item step-vertical-desc--todo"><span class="step-vertical-desc__dot">3</span><span class="step-vertical-desc__title">Add payment</span><span class="step-vertical-desc__desc">Card or invoice</span></li>
</ol>''',
        css='''.step-vertical-desc { display: grid; gap: 16px; width: 240px; max-width: 100%; margin: 0; padding: 0; list-style: none; font-size: 13px; }
.step-vertical-desc__item { position: relative; display: grid; grid-template-columns: 24px 1fr; column-gap: 12px; color: var(--muted, #6b7280); }
.step-vertical-desc__dot { grid-row: span 2; display: grid; place-items: center; width: 24px; height: 24px; box-sizing: border-box; border: 2px solid var(--line, #e5e7eb); border-radius: 50%; background: var(--bg, #fff); font-size: 11px; font-weight: 600; line-height: 1; }
.step-vertical-desc__item:not(:last-child)::after { content: ""; position: absolute; left: 11px; top: 28px; bottom: -14px; width: 2px; background: var(--line, #e5e7eb); }
.step-vertical-desc--done:not(:last-child)::after { background: var(--accent, #2f62e8); }
.step-vertical-desc__title { color: var(--fg, #111318); font-weight: 600; line-height: 24px; }
.step-vertical-desc__desc { font-size: 12px; line-height: 1.4; }
.step-vertical-desc--done .step-vertical-desc__dot { border-color: var(--accent, #2f62e8); background: var(--accent, #2f62e8); color: var(--on-accent, #fff); }
.step-vertical-desc--current .step-vertical-desc__dot { border-color: var(--accent, #2f62e8); color: var(--accent, #2f62e8); }
.step-vertical-desc--todo .step-vertical-desc__title { color: var(--muted, #6b7280); font-weight: 500; }''',
        note="The title's line-height equals the dot's height so the two centre on each other; the description hangs below without pushing the dot.",
    ),
    dict(
        id="rail-substeps",
        name="Rail with substeps",
        family="Vertical",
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
.step-rail-substeps__item.step-rail-substeps--todo { color: var(--muted, #6b7280); font-weight: 500; }
.step-rail-substeps__sub { margin: 2px 0 0; padding: 0; list-style: none; font-size: 12px; font-weight: 400; }
.step-rail-substeps__substep { position: relative; padding: 2px 0 2px 14px; color: var(--muted, #6b7280); }
.step-rail-substeps__substep::before { content: ""; position: absolute; left: 0; top: 8px; width: 6px; height: 6px; border-radius: 50%; background: var(--line, #e5e7eb); }
.step-rail-substeps__substep.step-rail-substeps--done::before { background: var(--accent, #2f62e8); }
.step-rail-substeps__substep.step-rail-substeps--current { color: var(--fg, #111318); font-weight: 600; }
.step-rail-substeps__substep.step-rail-substeps--current::before { background: var(--fg, #111318); }''',
        note="One rail, two levels. Only the active substep carries aria-current; the parent step is marked current by class alone so assistive tech hears one current position, not two.",
    ),
    dict(
        id="status-badges",
        name="Status badges",
        family="Vertical",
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
.step-status-badges--todo { color: var(--muted, #6b7280); }''',
        note="A checklist rather than a path: each row names its state in words, which suits onboarding where steps can be done out of order. Done is a fixed green (5.9:1) so the accent stays reserved for the active row.",
    ),
    # --------------------------------------------------------------- Timeline
    dict(
        id="timeline-dates",
        name="Timeline with dates",
        family="Timeline",
        tags=["vertical", "dates", "rail"],
        html=steps("timeline-dates", [
            f'<time class="step-timeline-dates__date">{d}</time><span class="step-timeline-dates__title">{t}</span>'
            for d, t in [("12 Jan", "Kickoff"), ("2 Feb", "Design review"), ("9 Mar", "Build"), ("1 Apr", "Launch")]
        ], 2, "Release timeline"),
        css='''.step-timeline-dates { display: grid; gap: 14px; width: 240px; max-width: 100%; margin: 0; padding: 0; list-style: none; font-size: 13px; }
.step-timeline-dates__item { position: relative; display: grid; grid-template-columns: 44px 12px 1fr; align-items: center; column-gap: 12px; color: var(--muted, #6b7280); }
.step-timeline-dates__date { grid-column: 1; font-size: 12px; font-variant-numeric: tabular-nums; text-align: right; white-space: nowrap; }
.step-timeline-dates__item::before { content: ""; grid-column: 2; justify-self: center; z-index: 1; width: 10px; height: 10px; box-sizing: border-box; border: 2px solid var(--muted, #6b7280); border-radius: 50%; background: var(--bg, #fff); }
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
        family="Timeline",
        tags=["tracker", "pulse", "dates"],
        wide=True,
        html=steps("order-tracker", [
            f'<span class="step-order-tracker__dot"></span><span class="step-order-tracker__label">{t}</span><span class="step-order-tracker__date">{d}</span>'
            for t, d in [("Ordered", "2 Mar"), ("Shipped", "4 Mar"), ("Delivered", "Expected 7 Mar")]
        ], 1, "Order status"),
        css='''.step-order-tracker { display: flex; width: 480px; max-width: 100%; margin: 0; padding: 0; list-style: none; font-size: 13px; }
.step-order-tracker__item { position: relative; flex: 1; display: flex; flex-direction: column; align-items: center; gap: 4px; color: var(--muted, #6b7280); text-align: center; }
.step-order-tracker__item:not(:last-child)::after { content: ""; position: absolute; top: 7px; left: calc(50% + 12px); right: calc(-50% + 12px); height: 2px; background: var(--line, #e5e7eb); }
.step-order-tracker--done:not(:last-child)::after { background: var(--accent, #2f62e8); }
.step-order-tracker__dot { position: relative; width: 16px; height: 16px; box-sizing: border-box; margin-bottom: 6px; border: 2px solid var(--line, #e5e7eb); border-radius: 50%; background: var(--bg, #fff); }
.step-order-tracker--done .step-order-tracker__dot { border-color: var(--accent, #2f62e8); background: var(--accent, #2f62e8); }
.step-order-tracker--current .step-order-tracker__dot { border-color: var(--accent, #2f62e8); background: var(--accent, #2f62e8); box-shadow: inset 0 0 0 3px var(--bg, #fff); }
.step-order-tracker--current .step-order-tracker__dot::after { content: ""; position: absolute; inset: -2px; border: 2px solid var(--accent, #2f62e8); border-radius: 50%; animation: step-order-tracker-pulse 1.6s ease-out infinite; }
.step-order-tracker__label { color: var(--fg, #111318); font-weight: 600; }
.step-order-tracker--todo .step-order-tracker__label { color: var(--muted, #6b7280); font-weight: 500; }
.step-order-tracker__date { font-size: 12px; }
@keyframes step-order-tracker-pulse { 0% { transform: scale(.8); opacity: 1; } 100% { transform: scale(1.9); opacity: 0; } }
@media (prefers-reduced-motion: reduce) { .step-order-tracker--current .step-order-tracker__dot::after { animation: none; inset: -5px; opacity: .4; } }''',
        note="Ordered, shipped, delivered. The current dot pulses a ring outward; with reduced motion the ring stays as a still halo, so the state is not lost when the animation is.",
    ),
    dict(
        id="milestone-line",
        name="Milestone line",
        family="Timeline",
        tags=["horizontal", "dates", "milestones"],
        wide=True,
        html=steps("milestone-line", [
            f'<time class="step-milestone-line__date">{d}</time><span class="step-milestone-line__label">{t}</span>'
            for d, t in [("12 Jan", "Kickoff"), ("2 Feb", "Design"), ("9 Mar", "Build"), ("1 Apr", "Launch")]
        ], 2, "Release timeline"),
        css='''.step-milestone-line { display: flex; width: 560px; max-width: 100%; margin: 0; padding: 0; list-style: none; font-size: 13px; }
.step-milestone-line__item { position: relative; flex: 1; display: flex; flex-direction: column; align-items: center; color: var(--muted, #6b7280); text-align: center; }
.step-milestone-line__date { margin-bottom: 8px; font-size: 11px; font-variant-numeric: tabular-nums; letter-spacing: .06em; line-height: 16px; text-transform: uppercase; }
.step-milestone-line__item::before { content: ""; order: 1; position: relative; z-index: 1; width: 12px; height: 12px; box-sizing: border-box; margin-bottom: 8px; border: 2px solid var(--muted, #6b7280); border-radius: 50%; background: var(--bg, #fff); }
.step-milestone-line__label { order: 2; color: var(--fg, #111318); font-weight: 500; }
.step-milestone-line__item:not(:last-child)::after { content: ""; position: absolute; top: 29px; left: 50%; width: 100%; height: 2px; background: var(--line, #e5e7eb); }
.step-milestone-line--done:not(:last-child)::after { background: var(--accent, #2f62e8); }
.step-milestone-line--done::before { border-color: var(--accent, #2f62e8); background: var(--accent, #2f62e8); }
.step-milestone-line--current::before { border-color: var(--accent, #2f62e8); background: var(--accent, #2f62e8); box-shadow: 0 0 0 4px color-mix(in srgb, var(--accent, #2f62e8) 20%, transparent); }
.step-milestone-line--current .step-milestone-line__label { color: var(--accent, #2f62e8); font-weight: 600; }
.step-milestone-line--todo .step-milestone-line__label { color: var(--muted, #6b7280); }''',
        note="Dates above, names below, dots on one line: a roadmap strip rather than a form stepper. The dot is the list item's ::before placed with flex order, so the markup is the same as every other stepper here.",
    ),
]
