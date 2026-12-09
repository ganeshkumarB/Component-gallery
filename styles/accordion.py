"""Accordions: native <details>/<summary>, no JavaScript. Each item is a <details class="__item">, its <summary
class="__head"> is the button and the panel is a sibling <div class="__body">. The open state is the [open]
attribute, so the browser handles keyboard (Enter/Space), focus and the expanded state for screen readers.
Every specimen shows the first item open and the second closed. The default marker is hidden twice: list-style
for Chrome/Firefox, ::-webkit-details-marker for Safari. Indicators rotate via [open] > __head."""

COMPONENT = dict(
    slug="accordion",
    name="Accordions",
    prefix="acc",
    blurb="Native details and summary, so keyboard and screen readers work with no script at all.",
    families=["Classic", "Bordered", "Card", "Minimal", "FAQ"],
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


CARD = '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 10h18"/>'
DISC = '<span class="acc-chevron-disc__disc">' + chev("chevron-disc") + "</span>"
BELL = '<path d="M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9"/><path d="M10.3 21a1.94 1.94 0 0 0 3.4 0"/>'


STYLES = [
    # ---------------------------------------------------------------- Classic
    dict(
        id="hairline-list",
        name="Hairline list",
        family="Classic",
        tags=["default", "hairline", "chevron"],
        html=acc("hairline-list", [
            ("What counts as an active user?", "Anyone who signs in during the billing month. Invited people who never sign in are free."),
            ("Can I pause my subscription?", "Yes, for up to three months. Your data stays and billing stops until you resume."),
        ]),
        css='''.acc-hairline-list { width: 252px; max-width: 100%; border-top: 1px solid var(--line, #e5e7eb); }
.acc-hairline-list__item { border-bottom: 1px solid var(--line, #e5e7eb); }
.acc-hairline-list__head { display: flex; align-items: center; justify-content: space-between; gap: 12px; min-height: 44px; padding: 0 4px; list-style: none; color: var(--fg, #111318); font-size: 14px; font-weight: 500; cursor: pointer; transition: color .15s; }
.acc-hairline-list__head::-webkit-details-marker { display: none; }
.acc-hairline-list__head::after { content: ""; flex: none; width: 7px; height: 7px; margin-right: 4px; border-right: 2px solid var(--muted, #6b7280); border-bottom: 2px solid var(--muted, #6b7280); transform: translateY(-2px) rotate(45deg); transition: transform .2s ease; }
.acc-hairline-list__item[open] > .acc-hairline-list__head::after { transform: translateY(2px) rotate(225deg); }
.acc-hairline-list__head:hover { color: var(--accent, #2f62e8); }
.acc-hairline-list__head:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; border-radius: 4px; }
.acc-hairline-list__body { padding: 0 4px 14px; color: var(--muted, #6b7280); font-size: 13px; line-height: 1.5; }
@media (prefers-reduced-motion: reduce) { .acc-hairline-list__head::after { transition: none; } }''',
        note="The default. The chevron is two borders on ::after, so there is no icon to copy; hairlines above and below every row make the list read as one block.",
    ),
    dict(
        id="chevron-disc",
        name="Chevron disc",
        family="Classic",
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
.acc-chevron-disc__body { padding: 0 40px 16px 0; color: var(--muted, #6b7280); font-size: 13px; line-height: 1.5; }
@media (prefers-reduced-motion: reduce) { .acc-chevron-disc__icon { transition: none; } }''',
        note="The chevron rotates half a turn inside a 28px disc that fills with ink when open, so the state reads from across the room, not only from the arrow's direction.",
    ),
    dict(
        id="leading-icon",
        name="Leading icon",
        family="Classic",
        tags=["icon", "settings", "tile"],
        html=acc("leading-icon", [
            ('<span class="acc-leading-icon__tile">' + svg("leading-icon", CARD, 18, "glyph") + '</span><span class="acc-leading-icon__label">Billing</span>' + chev("leading-icon"),
             "Team plan, billed yearly. The next invoice is due on 1 January."),
            ('<span class="acc-leading-icon__tile">' + svg("leading-icon", BELL, 18, "glyph") + '</span><span class="acc-leading-icon__label">Notifications</span>' + chev("leading-icon"),
             "Email for mentions and assignments; everything else stays in the inbox."),
        ]),
        css='''.acc-leading-icon { display: grid; gap: 4px; width: 252px; max-width: 100%; }
.acc-leading-icon__head { display: flex; align-items: center; gap: 12px; min-height: 48px; padding: 0 8px; border-radius: 8px; list-style: none; color: var(--fg, #111318); font-size: 14px; font-weight: 500; cursor: pointer; transition: background-color .15s; }
.acc-leading-icon__head::-webkit-details-marker { display: none; }
.acc-leading-icon__head:hover { background: var(--bg-2, #f4f5f7); }
.acc-leading-icon__tile { flex: none; display: grid; place-items: center; width: 32px; height: 32px; border-radius: 8px; background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); transition: background-color .15s, color .15s; }
.acc-leading-icon__head:hover .acc-leading-icon__tile { background: var(--bg, #fff); }
.acc-leading-icon__label { flex: 1; min-width: 0; }
.acc-leading-icon__icon { flex: none; color: var(--muted, #6b7280); transition: transform .2s ease; }
.acc-leading-icon__item[open] > .acc-leading-icon__head .acc-leading-icon__icon { transform: rotate(180deg); }
.acc-leading-icon__item[open] > .acc-leading-icon__head .acc-leading-icon__tile { background: color-mix(in srgb, var(--accent, #2f62e8) 12%, var(--bg, #fff)); color: var(--accent, #2f62e8); }
.acc-leading-icon__head:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }
.acc-leading-icon__body { padding: 2px 8px 12px 52px; color: var(--muted, #6b7280); font-size: 13px; line-height: 1.5; }
@media (prefers-reduced-motion: reduce) { .acc-leading-icon__icon { transition: none; } }''',
        note="The body is indented 52px so it lines up with the label, not the icon. The open item's tile takes the accent, a second cue next to the chevron.",
    ),
    dict(
        id="count-meta",
        name="Count meta",
        family="Classic",
        tags=["badge", "count", "meta"],
        html=acc("count-meta", [
            ('<span class="acc-count-meta__label">Pending invites</span><span class="acc-count-meta__count">3</span>' + chev("count-meta"),
             "Invites expire after 7 days. Resend or revoke them from Members."),
            ('<span class="acc-count-meta__label">Active sessions</span><span class="acc-count-meta__count">2</span>' + chev("count-meta"),
             "Signed in on a laptop and a phone. Sign out of any you do not recognise."),
        ]),
        css='''.acc-count-meta { width: 252px; max-width: 100%; }
.acc-count-meta__item + .acc-count-meta__item { border-top: 1px solid var(--line, #e5e7eb); }
.acc-count-meta__head { display: flex; align-items: center; gap: 10px; min-height: 44px; padding: 0 6px; border-radius: 6px; list-style: none; color: var(--fg, #111318); font-size: 14px; font-weight: 500; cursor: pointer; transition: background-color .15s; }
.acc-count-meta__head::-webkit-details-marker { display: none; }
.acc-count-meta__head:hover { background: var(--bg-2, #f4f5f7); }
.acc-count-meta__label { flex: 1; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.acc-count-meta__count { flex: none; min-width: 22px; height: 20px; padding: 0 7px; box-sizing: border-box; border-radius: 10px; background: var(--line, #e5e7eb); color: var(--fg, #111318); font-size: 12px; font-weight: 600; line-height: 20px; text-align: center; font-variant-numeric: tabular-nums; }
.acc-count-meta__icon { flex: none; color: var(--muted, #6b7280); transition: transform .2s ease; }
.acc-count-meta__item[open] > .acc-count-meta__head .acc-count-meta__icon { transform: rotate(180deg); }
.acc-count-meta__item[open] > .acc-count-meta__head .acc-count-meta__count { background: var(--accent, #2f62e8); color: var(--on-accent, #fff); }
.acc-count-meta__head:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }
.acc-count-meta__body { padding: 2px 6px 14px; color: var(--muted, #6b7280); font-size: 13px; line-height: 1.5; }
@media (prefers-reduced-motion: reduce) { .acc-count-meta__icon { transition: none; } }''',
        note="A count before the chevron tells people what is inside before they open it. Tabular figures keep the pill width steady; long labels ellipsise instead of pushing the count off the row.",
    ),
    # --------------------------------------------------------------- Bordered
    dict(
        id="separate-boxes",
        name="Separate boxes",
        family="Bordered",
        tags=["bordered", "boxes", "gap"],
        html=acc("separate-boxes", [
            (ic("separate-boxes", "Can I change plans later?"), "Upgrade any time and pay the difference pro rata. Downgrades apply at renewal."),
            (ic("separate-boxes", "Do you offer annual billing?"), "Yes. Annual plans cost two months less than paying monthly."),
        ]),
        css='''.acc-separate-boxes { display: grid; gap: 8px; width: 252px; max-width: 100%; }
.acc-separate-boxes__item { border: 1px solid var(--line, #e5e7eb); border-radius: 8px; background: var(--bg, #fff); transition: border-color .15s; }
.acc-separate-boxes__item[open] { border-color: var(--muted, #6b7280); }
.acc-separate-boxes__head { display: flex; align-items: center; justify-content: space-between; gap: 12px; min-height: 44px; padding: 0 14px; border-radius: 7px; list-style: none; color: var(--fg, #111318); font-size: 14px; font-weight: 500; cursor: pointer; transition: background-color .15s; }
.acc-separate-boxes__head::-webkit-details-marker { display: none; }
.acc-separate-boxes__head:hover { background: var(--bg-2, #f4f5f7); }
.acc-separate-boxes__icon { flex: none; color: var(--muted, #6b7280); transition: transform .2s ease; }
.acc-separate-boxes__item[open] > .acc-separate-boxes__head .acc-separate-boxes__icon { transform: rotate(180deg); }
.acc-separate-boxes__head:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }
.acc-separate-boxes__body { padding: 2px 14px 14px; color: var(--muted, #6b7280); font-size: 13px; line-height: 1.5; }
@media (prefers-reduced-motion: reduce) { .acc-separate-boxes__icon { transition: none; } }''',
        note="Each question is its own box with 8px between, and the open box's border darkens to the muted grey (3:1 or better on both canvases) so the expanded one stands out.",
    ),
    dict(
        id="settings-group",
        name="Settings group",
        family="Bordered",
        tags=["settings", "description", "grouped"],
        html=acc("settings-group", [
            ('<span class="acc-settings-group__title">Email notifications</span><span class="acc-settings-group__desc">Mentions, replies and assignments</span>' + chev("settings-group"),
             "Sent to the address on your profile. The weekly digest goes out on Monday mornings."),
            ('<span class="acc-settings-group__title">Security</span><span class="acc-settings-group__desc">Two-step verification and sessions</span>' + chev("settings-group"),
             "Two-step verification is on for 9 of 12 members."),
        ]),
        css='''.acc-settings-group { width: 252px; max-width: 100%; box-sizing: border-box; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg, #fff); overflow: hidden; }
.acc-settings-group__item + .acc-settings-group__item { border-top: 1px solid var(--line, #e5e7eb); }
.acc-settings-group__head { display: grid; grid-template-columns: 1fr auto; align-items: center; column-gap: 12px; row-gap: 2px; min-height: 60px; padding: 11px 14px; box-sizing: border-box; list-style: none; cursor: pointer; transition: background-color .15s; }
.acc-settings-group__head::-webkit-details-marker { display: none; }
.acc-settings-group__head:hover { background: color-mix(in srgb, var(--fg, #111318) 3%, var(--bg, #fff)); }
.acc-settings-group__title { color: var(--fg, #111318); font-size: 14px; font-weight: 600; line-height: 1.3; }
.acc-settings-group__desc { grid-column: 1; color: var(--muted, #6b7280); font-size: 12px; line-height: 1.4; }
.acc-settings-group__icon { grid-column: 2; grid-row: 1 / span 2; color: var(--muted, #6b7280); transition: transform .2s ease; }
.acc-settings-group__item[open] > .acc-settings-group__head .acc-settings-group__icon { transform: rotate(180deg); }
.acc-settings-group__head:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }
.acc-settings-group__body { margin: 0 14px; padding: 10px 0 14px; border-top: 1px dashed var(--line, #e5e7eb); color: var(--fg, #111318); font-size: 13px; line-height: 1.5; }
@media (prefers-reduced-motion: reduce) { .acc-settings-group__icon { transition: none; } }''',
        note="Title plus a one-line description in the summary, so people can scan a settings page without opening every group. The hover tint is only 3% because the muted description must stay at 4.5:1 on it.",
    ),
    dict(
        id="accent-bar",
        name="Accent bar",
        family="Bordered",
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
.acc-accent-bar__icon { flex: none; color: var(--muted, #6b7280); transition: transform .2s ease; }
.acc-accent-bar__item[open] > .acc-accent-bar__head { font-weight: 600; }
.acc-accent-bar__item[open] > .acc-accent-bar__head, .acc-accent-bar__item[open] > .acc-accent-bar__body { box-shadow: inset 3px 0 0 var(--accent, #2f62e8); }
.acc-accent-bar__item[open] > .acc-accent-bar__head .acc-accent-bar__icon { transform: rotate(180deg); color: var(--accent, #2f62e8); }
.acc-accent-bar__head:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }
.acc-accent-bar__body { padding: 0 14px 14px 16px; color: var(--muted, #6b7280); font-size: 13px; line-height: 1.5; }
@media (prefers-reduced-motion: reduce) { .acc-accent-bar__head, .acc-accent-bar__icon { transition: none; } }''',
        note="The 3px bar is an inset box-shadow on the head and the body, not a border, so it paints over the hover fill and never shifts the text.",
    ),
    dict(
        id="brutalist",
        name="Brutalist shadow",
        family="Bordered",
        tags=["brutalist", "hard-shadow", "bold"],
        html=acc("brutalist", [
            (ic("brutalist", "Shipping"), "Free on orders over $50. Everything else ships for a flat $5."),
            (ic("brutalist", "Gift cards"), "Gift cards never expire and work on every product."),
        ]),
        css='''.acc-brutalist { display: grid; gap: 14px; width: 248px; max-width: 100%; padding: 0 4px 4px 0; box-sizing: border-box; }
.acc-brutalist__item { border: 2px solid var(--fg, #111318); background: var(--bg, #fff); box-shadow: 4px 4px 0 var(--fg, #111318); }
.acc-brutalist__head { display: flex; align-items: center; justify-content: space-between; gap: 12px; min-height: 44px; padding: 0 12px; list-style: none; color: var(--fg, #111318); font-size: 13px; font-weight: 800; letter-spacing: .05em; text-transform: uppercase; cursor: pointer; transition: background-color .1s; }
.acc-brutalist__head::-webkit-details-marker { display: none; }
.acc-brutalist__head:hover { background: var(--bg-2, #f4f5f7); }
.acc-brutalist__icon { flex: none; transition: transform .15s; }
.acc-brutalist__item[open] > .acc-brutalist__head { border-bottom: 2px solid var(--fg, #111318); background: #ffd84d; color: #111318; }
.acc-brutalist__item[open] > .acc-brutalist__head .acc-brutalist__icon { transform: rotate(180deg); }
.acc-brutalist__head:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -5px; }
.acc-brutalist__item[open] > .acc-brutalist__head:focus-visible { outline-color: #111318; }
.acc-brutalist__body { padding: 12px; color: var(--fg, #111318); font-size: 13px; font-weight: 500; line-height: 1.5; }
@media (prefers-reduced-motion: reduce) { .acc-brutalist__icon { transition: none; } }''',
        note="2px ink frames, a hard 4px shadow and a yellow open head. The yellow always carries near-black text (13:1), and the focus ring switches to ink on it because blue on yellow is too faint in dark mode.",
    ),
    # ------------------------------------------------------------------- Card
    dict(
        id="shadow-card",
        name="Shadow card",
        family="Card",
        tags=["card", "shadow", "soft"],
        hero=True,
        html=acc("shadow-card", [
            (ic("shadow-card", "How do refunds work?"), "Cancel within 14 days of a charge and we refund it in full to the original card."),
            (ic("shadow-card", "When am I billed?"), "On the same date each month, starting the day your trial ends."),
        ]),
        css='''.acc-shadow-card { width: 252px; max-width: 100%; padding: 4px 16px; box-sizing: border-box; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #fff); box-shadow: 0 1px 2px rgba(16, 24, 40, .06), 0 8px 24px -8px rgba(16, 24, 40, .16); }
.acc-shadow-card__item + .acc-shadow-card__item { border-top: 1px solid var(--line, #e5e7eb); }
.acc-shadow-card__head { display: flex; align-items: center; justify-content: space-between; gap: 12px; min-height: 48px; margin: 4px -8px; padding: 0 8px; border-radius: 8px; list-style: none; color: var(--fg, #111318); font-size: 14px; font-weight: 600; cursor: pointer; transition: background-color .15s; }
.acc-shadow-card__head::-webkit-details-marker { display: none; }
.acc-shadow-card__head:hover { background: var(--bg-2, #f4f5f7); }
.acc-shadow-card__icon { flex: none; color: var(--muted, #6b7280); transition: transform .2s ease; }
.acc-shadow-card__item[open] > .acc-shadow-card__head .acc-shadow-card__icon { transform: rotate(180deg); color: var(--fg, #111318); }
.acc-shadow-card__head:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }
.acc-shadow-card__body { padding: 0 0 14px; color: var(--muted, #6b7280); font-size: 13px; line-height: 1.5; }
@media (prefers-reduced-motion: reduce) { .acc-shadow-card__icon { transition: none; } }''',
        note="One card holds the whole set. The hover fill bleeds 8px into the card padding (negative margin) so the text stays aligned with the body while the target looks generous.",
    ),
    dict(
        id="dark-glass",
        name="Dark glass",
        family="Card",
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
        id="filled-head",
        name="Filled head",
        family="Card",
        tags=["tinted", "accent", "card"],
        html=acc("filled-head", [
            (ic("filled-head", "Notifications"), "Choose which events send email, push or nothing at all."),
            (ic("filled-head", "Privacy"), "Control who can see your profile, status and activity."),
        ]),
        css='''.acc-filled-head { display: grid; gap: 6px; width: 252px; max-width: 100%; }
.acc-filled-head__item { border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg, #fff); overflow: hidden; transition: border-color .15s; }
.acc-filled-head__item[open] { border-color: color-mix(in srgb, var(--accent, #2f62e8) 40%, var(--line, #e5e7eb)); }
.acc-filled-head__head { display: flex; align-items: center; justify-content: space-between; gap: 12px; min-height: 44px; padding: 0 14px; list-style: none; color: var(--fg, #111318); font-size: 14px; font-weight: 500; cursor: pointer; transition: background-color .15s; }
.acc-filled-head__head::-webkit-details-marker { display: none; }
.acc-filled-head__head:hover { background: var(--bg-2, #f4f5f7); }
.acc-filled-head__item[open] > .acc-filled-head__head { background: color-mix(in srgb, var(--accent, #2f62e8) 10%, var(--bg, #fff)); font-weight: 600; }
.acc-filled-head__icon { flex: none; color: var(--muted, #6b7280); transition: transform .2s ease; }
.acc-filled-head__item[open] > .acc-filled-head__head .acc-filled-head__icon { transform: rotate(180deg); color: var(--accent, #2f62e8); }
.acc-filled-head__head:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; border-radius: 9px; }
.acc-filled-head__body { padding: 12px 14px 14px; color: var(--muted, #6b7280); font-size: 13px; line-height: 1.5; }
@media (prefers-reduced-motion: reduce) { .acc-filled-head__icon { transition: none; } }''',
        note="The open head fills with a 10% accent tint while its text stays ink; accent text on its own tint only just clears 4.5:1, so the colour goes to the chevron instead.",
    ),
    dict(
        id="two-tone",
        name="Two-tone",
        family="Card",
        tags=["two-tone", "surface", "panel"],
        html=acc("two-tone", [
            (chev("two-tone", 16, RIGHT) + "Billing details", "Shown on every invoice. Changes apply from the next invoice."),
            (chev("two-tone", 16, RIGHT) + "Tax ID", "Add a VAT or GST number to print it on invoices."),
        ]),
        css='''.acc-two-tone { width: 252px; max-width: 100%; box-sizing: border-box; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg, #fff); overflow: hidden; }
.acc-two-tone__item + .acc-two-tone__item { border-top: 1px solid var(--line, #e5e7eb); }
.acc-two-tone__head { display: flex; align-items: center; gap: 8px; min-height: 44px; padding: 0 12px; list-style: none; background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); font-size: 13px; font-weight: 600; cursor: pointer; transition: background-color .15s; }
.acc-two-tone__head::-webkit-details-marker { display: none; }
.acc-two-tone__head:hover { background: color-mix(in srgb, var(--fg, #111318) 7%, var(--bg-2, #f4f5f7)); }
.acc-two-tone__icon { flex: none; transition: transform .2s ease; }
.acc-two-tone__item[open] > .acc-two-tone__head { border-bottom: 1px solid var(--line, #e5e7eb); }
.acc-two-tone__item[open] > .acc-two-tone__head .acc-two-tone__icon { transform: rotate(90deg); }
.acc-two-tone__head:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }
.acc-two-tone__body { padding: 12px 14px 14px 36px; color: var(--muted, #6b7280); font-size: 13px; line-height: 1.5; }
@media (prefers-reduced-motion: reduce) { .acc-two-tone__icon { transition: none; } }''',
        note="Heads on the raised surface, panels on the page colour: the two tones make the boundary between label and content obvious without extra lines. Muted text lives only on the white panel, where it passes 4.5:1.",
    ),
    # ---------------------------------------------------------------- Minimal
    dict(
        id="text-only",
        name="Text only",
        family="Minimal",
        tags=["minimal", "text", "show-hide"],
        html=acc("text-only", [
            ('<span class="acc-text-only__label">Who can see my drafts?</span>', "Only you, until you share or publish them."),
            ('<span class="acc-text-only__label">Can I restore a deleted file?</span>', "Yes, from Trash for 30 days after you delete it."),
        ]),
        css='''.acc-text-only { display: grid; gap: 2px; width: 240px; max-width: 100%; }
.acc-text-only__head { display: flex; align-items: baseline; justify-content: space-between; gap: 12px; min-height: 36px; padding: 8px 0; box-sizing: border-box; list-style: none; color: var(--fg, #111318); font-size: 14px; font-weight: 500; cursor: pointer; }
.acc-text-only__head::-webkit-details-marker { display: none; }
.acc-text-only__head::after { content: "Show"; content: "Show" / ""; flex: none; color: var(--muted, #6b7280); font-size: 12px; font-weight: 500; }
.acc-text-only__item[open] > .acc-text-only__head::after { content: "Hide"; content: "Hide" / ""; }
.acc-text-only__head:hover .acc-text-only__label { text-decoration: underline; text-underline-offset: 3px; }
.acc-text-only__head:hover::after { color: var(--fg, #111318); }
.acc-text-only__head:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; border-radius: 4px; }
.acc-text-only__body { padding: 0 0 12px; color: var(--muted, #6b7280); font-size: 13px; line-height: 1.5; }''',
        note="No lines, no icons: the words Show and Hide are the indicator. The second content declaration gives them empty alt text so screen readers hear only the question and the native expanded state.",
    ),
    dict(
        id="nested-indent",
        name="Nested indent",
        family="Minimal",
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
.acc-nested-indent__icon { flex: none; color: var(--muted, #6b7280); transition: transform .2s ease; }
.acc-nested-indent__item[open] > .acc-nested-indent__head .acc-nested-indent__icon { transform: rotate(90deg); color: var(--fg, #111318); }
.acc-nested-indent__head:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }
.acc-nested-indent__body { display: grid; gap: 2px; margin: 2px 0 6px 11px; padding: 4px 0 4px 11px; border-left: 1px solid var(--line, #e5e7eb); color: var(--muted, #6b7280); font-size: 13px; line-height: 1.5; }
@media (prefers-reduced-motion: reduce) { .acc-nested-indent__icon { transition: none; } }''',
        note="Details inside details, with one set of classes for every level: each body indents 22px and draws a guide line under the parent's caret. The child selector (> __head) keeps a closed child's caret from turning with its open parent.",
    ),
    dict(
        id="sidebar-nav",
        name="Sidebar nav",
        family="Minimal",
        tags=["navigation", "sidebar", "sections"],
        html=acc("sidebar-nav", [
            (ic("sidebar-nav", "Projects", 14),
             '<button class="acc-sidebar-nav__link" type="button" aria-current="page">Roadmap</button><button class="acc-sidebar-nav__link" type="button">Q1 launch</button><button class="acc-sidebar-nav__link" type="button">Design system</button>'),
            (ic("sidebar-nav", "Reports", 14),
             '<button class="acc-sidebar-nav__link" type="button">Usage</button><button class="acc-sidebar-nav__link" type="button">Revenue</button>'),
        ]),
        css='''.acc-sidebar-nav { display: grid; gap: 2px; width: 220px; max-width: 100%; padding: 8px; box-sizing: border-box; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg, #fff); }
.acc-sidebar-nav__head { display: flex; align-items: center; justify-content: space-between; gap: 8px; min-height: 36px; padding: 0 8px; border-radius: 6px; list-style: none; color: var(--muted, #6b7280); font-size: 12px; font-weight: 600; letter-spacing: .06em; text-transform: uppercase; cursor: pointer; transition: background-color .15s, color .15s; }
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
        id="compact-dense",
        name="Compact dense",
        family="Minimal",
        tags=["dense", "compact", "inspector"],
        html=acc("compact-dense", [
            ("General", '<dt class="acc-compact-dense__k">Status</dt><dd class="acc-compact-dense__v">200 OK</dd><dt class="acc-compact-dense__k">Method</dt><dd class="acc-compact-dense__v">GET</dd><dt class="acc-compact-dense__k">Time</dt><dd class="acc-compact-dense__v">142 ms</dd>'),
            ("Response headers", '<dt class="acc-compact-dense__k">content-type</dt><dd class="acc-compact-dense__v">application/json</dd>'),
        ], body="dl"),
        css='''.acc-compact-dense { width: 252px; max-width: 100%; box-sizing: border-box; border: 1px solid var(--line, #e5e7eb); border-radius: 6px; background: var(--bg, #fff); font-size: 12px; overflow: hidden; }
.acc-compact-dense__item + .acc-compact-dense__item { border-top: 1px solid var(--line, #e5e7eb); }
.acc-compact-dense__head { display: flex; align-items: center; gap: 8px; height: 32px; padding: 0 10px; list-style: none; color: var(--fg, #111318); font-weight: 600; cursor: pointer; transition: background-color .12s; }
.acc-compact-dense__head::-webkit-details-marker { display: none; }
.acc-compact-dense__head::before { content: ""; flex: none; width: 0; height: 0; border-top: 4px solid transparent; border-bottom: 4px solid transparent; border-left: 5px solid var(--muted, #6b7280); transition: transform .15s; }
.acc-compact-dense__item[open] > .acc-compact-dense__head::before { transform: rotate(90deg); }
.acc-compact-dense__head:hover { background: var(--bg-2, #f4f5f7); }
.acc-compact-dense__head:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }
.acc-compact-dense__body { display: grid; grid-template-columns: auto 1fr; gap: 4px 12px; margin: 0; padding: 2px 10px 10px 23px; }
.acc-compact-dense__k { color: var(--muted, #6b7280); }
.acc-compact-dense__v { margin: 0; min-width: 0; overflow-wrap: anywhere; color: var(--fg, #111318); font-family: ui-monospace, "SF Mono", Menlo, Consolas, monospace; }
@media (prefers-reduced-motion: reduce) { .acc-compact-dense__head::before { transition: none; } }''',
        note="32px rows and 12px text, under the usual 36px floor on purpose: for desktop inspectors and dev tools used with a pointer, not for touch. The body is a dl, so each key and value stay paired for screen readers.",
    ),
    dict(
        id="timeline-dots",
        name="Timeline dots",
        family="Minimal",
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
.acc-timeline-dots__head::before { content: ""; position: absolute; left: -20px; top: 15px; width: 10px; height: 10px; box-sizing: border-box; border: 2px solid var(--muted, #6b7280); border-radius: 50%; background: var(--bg, #fff); transition: background-color .15s, border-color .15s; }
.acc-timeline-dots__head:hover { color: var(--accent, #2f62e8); }
.acc-timeline-dots__head:hover::before { border-color: var(--accent, #2f62e8); }
.acc-timeline-dots__item[open] > .acc-timeline-dots__head::before { border-color: var(--accent, #2f62e8); background: var(--accent, #2f62e8); }
.acc-timeline-dots__date { flex: none; color: var(--muted, #6b7280); font-size: 12px; font-weight: 500; font-variant-numeric: tabular-nums; }
.acc-timeline-dots__head:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; border-radius: 4px; }
.acc-timeline-dots__body { padding: 0 0 12px; color: var(--muted, #6b7280); font-size: 13px; line-height: 1.5; }''',
        note="A changelog where each entry expands. The dot is the indicator: hollow when closed, filled with the accent when open. The rail runs from the first dot to the last whatever the content height.",
    ),
    # -------------------------------------------------------------------- FAQ
    dict(
        id="faq-large",
        name="FAQ large",
        family="FAQ",
        tags=["faq", "large", "help-center"],
        wide=True,
        html=acc("faq-large", [
            (ic("faq-large", "What happens when my trial ends?", 20), "Your workspace moves to the free plan. Nothing is deleted, and you can upgrade at any point to unlock paid features again."),
            (ic("faq-large", "Can I invite people outside my company?", 20), "Yes. Guests can view and comment on the projects you share with them and never count as a paid seat."),
        ]),
        css='''.acc-faq-large { width: 560px; max-width: 100%; }
.acc-faq-large__item { border-bottom: 1px solid var(--line, #e5e7eb); }
.acc-faq-large__head { display: flex; align-items: center; justify-content: space-between; gap: 24px; min-height: 64px; padding: 16px 0; box-sizing: border-box; list-style: none; color: var(--fg, #111318); font-size: 18px; font-weight: 600; line-height: 1.35; letter-spacing: -.01em; cursor: pointer; transition: color .15s; }
.acc-faq-large__head::-webkit-details-marker { display: none; }
.acc-faq-large__head:hover { color: var(--accent, #2f62e8); }
.acc-faq-large__icon { flex: none; color: var(--muted, #6b7280); transition: transform .2s ease, color .15s; }
.acc-faq-large__head:hover .acc-faq-large__icon { color: var(--accent, #2f62e8); }
.acc-faq-large__item[open] > .acc-faq-large__head .acc-faq-large__icon { transform: rotate(180deg); }
.acc-faq-large__head:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; border-radius: 4px; }
.acc-faq-large__body { max-width: 60ch; padding: 0 44px 20px 0; color: var(--muted, #6b7280); font-size: 15px; line-height: 1.6; }
@media (prefers-reduced-motion: reduce) { .acc-faq-large__icon { transition: none; } }''',
        note="18px questions and a 60ch answer column for help centres. Add the same name attribute to every details (name=\"faq\") and current browsers keep only one open at a time, still with no script.",
    ),
    dict(
        id="plus-minus",
        name="Plus minus",
        family="FAQ",
        tags=["plus", "faq", "panels"],
        wide=True,
        html=acc("plus-minus", [
            ('How many seats are included?<span class="acc-plus-minus__icon"></span>', "Five on Starter, 25 on Team and unlimited on Enterprise. Add seats one at a time from Billing."),
            ('Do you offer discounts for nonprofits?<span class="acc-plus-minus__icon"></span>', "Yes, half price on any plan. Send proof of status from the billing page."),
        ]),
        css='''.acc-plus-minus { display: grid; gap: 8px; width: 560px; max-width: 100%; }
.acc-plus-minus__item { border-radius: 12px; background: var(--bg-2, #f4f5f7); }
.acc-plus-minus__head { display: flex; align-items: center; justify-content: space-between; gap: 20px; min-height: 60px; padding: 12px 14px 12px 20px; box-sizing: border-box; border-radius: 12px; list-style: none; color: var(--fg, #111318); font-size: 16px; font-weight: 600; line-height: 1.4; cursor: pointer; transition: background-color .15s; }
.acc-plus-minus__head::-webkit-details-marker { display: none; }
.acc-plus-minus__head:hover { background: color-mix(in srgb, var(--fg, #111318) 5%, var(--bg-2, #f4f5f7)); }
.acc-plus-minus__icon { position: relative; flex: none; width: 32px; height: 32px; border-radius: 50%; background: var(--fg, #111318); transition: background-color .2s; }
.acc-plus-minus__icon::before, .acc-plus-minus__icon::after { content: ""; position: absolute; left: 50%; top: 50%; width: 12px; height: 2px; margin: -1px 0 0 -6px; border-radius: 1px; background: var(--bg, #fff); transition: transform .2s ease, background-color .2s; }
.acc-plus-minus__icon::after { transform: rotate(90deg); }
.acc-plus-minus__item[open] > .acc-plus-minus__head .acc-plus-minus__icon { background: var(--accent, #2f62e8); }
.acc-plus-minus__item[open] > .acc-plus-minus__head .acc-plus-minus__icon::before, .acc-plus-minus__item[open] > .acc-plus-minus__head .acc-plus-minus__icon::after { background: var(--on-accent, #fff); }
.acc-plus-minus__item[open] > .acc-plus-minus__head .acc-plus-minus__icon::after { transform: rotate(0deg); }
.acc-plus-minus__head:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }
.acc-plus-minus__body { max-width: 62ch; padding: 0 20px 18px; color: color-mix(in srgb, var(--fg, #111318) 80%, var(--bg-2, #f4f5f7)); font-size: 15px; line-height: 1.6; }
@media (prefers-reduced-motion: reduce) { .acc-plus-minus__icon, .acc-plus-minus__icon::before, .acc-plus-minus__icon::after { transition: none; } }''',
        note="Both bars of the plus are pseudo-elements; opening rotates the vertical one flat so it lies on the other and becomes a minus. Answers sit on the grey panel, so they use 80% ink rather than the muted grey, which would fail 4.5:1 there.",
    ),
    dict(
        id="numbered-faq",
        name="Numbered FAQ",
        family="FAQ",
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
.acc-numbered-faq__icon { color: var(--muted, #6b7280); transition: transform .2s ease; }
.acc-numbered-faq__item[open] > .acc-numbered-faq__head .acc-numbered-faq__icon { transform: rotate(180deg); }
.acc-numbered-faq__head:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; border-radius: 4px; }
.acc-numbered-faq__body { max-width: 60ch; padding: 0 34px 18px 48px; color: var(--muted, #6b7280); font-size: 14px; line-height: 1.6; }
@media (prefers-reduced-motion: reduce) { .acc-numbered-faq__icon { transition: none; } }''',
        note="Numbers come from a CSS counter, so reordering or adding questions renumbers them for free. The counter has empty alt text, so screen readers skip the 01, 02.",
    ),
]
