"""Badges & chips: 21 copy-paste styles. Plain HTML + CSS, every class scoped under badge-{id}."""

COMPONENT = dict(
    slug="badge",
    name="Badges & chips",
    prefix="badge",
    blurb="Status pills, dots, counters and chips: the small labels that carry state and metadata.",
    families=["Status", "Soft", "Outline", "Dot", "Count", "Chip"],
)

_SVG = '<svg class="{c}" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{p}</svg>'
_BELL = _SVG.format(c="{c}", s=24, p='<path d="M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9"/><path d="M10.3 21a1.94 1.94 0 0 0 3.4 0"/>')
_X = _SVG.format(c="{c}", s=12, p='<path d="M18 6L6 18"/><path d="M6 6l12 12"/>')
_CHECK = _SVG.format(c="{c}", s=14, p='<path d="M5 12l5 5L20 7"/>')
_CALENDAR = _SVG.format(c="{c}", s=14, p='<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18"/><path d="M8 3v4M16 3v4"/>')

STYLES = [
    # --------------------------------------------------------------- Status
    dict(
        id="status-trio",
        name="Status trio",
        family="Status",
        tags=["success", "warning", "danger", "pill"],
        html='''<span class="badge-status-trio">
  <span class="badge-status-trio__pill badge-status-trio--ok">Active</span>
  <span class="badge-status-trio__pill badge-status-trio--warn">Pending</span>
  <span class="badge-status-trio__pill badge-status-trio--fail">Failed</span>
</span>''',
        css='''.badge-status-trio { display: inline-flex; gap: 8px; align-items: center; font: inherit; }
.badge-status-trio__pill { display: inline-flex; align-items: center; height: 22px; padding: 0 9px; border-radius: 999px; font-size: 12px; font-weight: 500; line-height: 1; white-space: nowrap; }
.badge-status-trio--ok { background: #dcfce7; color: #166534; }
.badge-status-trio--warn { background: #fef3c7; color: #92400e; }
.badge-status-trio--fail { background: #fee2e2; color: #991b1b; }''',
        note="Fixed pastel fills with dark text (6:1 or better) so the three states read identically in light and dark UI.",
    ),
    dict(
        id="new-ribbon",
        name="New ribbon",
        family="Status",
        tags=["new", "corner", "card", "ribbon"],
        html='''<div class="badge-new-ribbon">
  <span class="badge-new-ribbon__title">Insights</span>
  <span class="badge-new-ribbon__ribbon">New</span>
</div>''',
        css='''.badge-new-ribbon { box-sizing: border-box; position: relative; display: flex; align-items: flex-end; width: 160px; height: 80px; padding: 12px; overflow: hidden; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); font: inherit; }
.badge-new-ribbon__title { font-size: 14px; font-weight: 500; line-height: 1; }
.badge-new-ribbon__ribbon { position: absolute; top: 12px; right: -30px; width: 110px; padding: 4px 0; transform: rotate(45deg); background: var(--accent, #2f62e8); color: var(--on-accent, #fff); font-size: 11px; font-weight: 600; line-height: 1; letter-spacing: .1em; text-transform: uppercase; text-align: center; }''',
        note="The card is only here to show the corner; copy the ribbon rule onto any positioned container with overflow hidden.",
    ),
    dict(
        id="beta-tag",
        name="Beta tag",
        family="Status",
        tags=["beta", "feature", "lifecycle", "inline"],
        html='<span class="badge-beta-tag"><span class="badge-beta-tag__feature">Workflows</span><span class="badge-beta-tag__tag">Beta</span></span>',
        css='''.badge-beta-tag { display: inline-flex; align-items: center; gap: 8px; color: var(--fg, #111318); font: inherit; font-size: 14px; font-weight: 500; line-height: 1; white-space: nowrap; }
.badge-beta-tag__tag { display: inline-flex; align-items: center; height: 18px; padding: 0 6px; border-radius: 4px; background: color-mix(in srgb, var(--accent, #2f62e8) 10%, transparent); color: color-mix(in srgb, var(--accent, #2f62e8) 80%, var(--fg, #111318)); font-size: 11px; font-weight: 600; letter-spacing: .06em; text-transform: uppercase; }''',
        note="Sits after a nav item or heading; the tag is smaller and tinted so the feature name stays the thing you read.",
    ),
    dict(
        id="gradient-pro",
        name="Gradient label",
        family="Status",
        tags=["plan", "premium", "gradient", "uppercase"],
        html='<span class="badge-gradient-pro">Pro</span>',
        css='''.badge-gradient-pro { display: inline-flex; align-items: center; height: 20px; padding: 0 8px; border-radius: 5px; background: linear-gradient(135deg, #6d28d9, #be185d); color: #fff; font: inherit; font-size: 11px; font-weight: 700; line-height: 1; letter-spacing: .12em; text-transform: uppercase; white-space: nowrap; box-shadow: 0 1px 2px rgba(17, 19, 24, .25); }''',
        note="The one place a gradient earns its keep: a plan tier that should feel different from every status colour. White clears 6:1 at both ends.",
    ),
    dict(
        id="micro-label",
        name="Micro label",
        family="Status",
        tags=["uppercase", "required", "form", "solid"],
        html='<span class="badge-micro-label">Required</span>',
        css='''.badge-micro-label { display: inline-flex; align-items: center; height: 18px; padding: 0 6px; border-radius: 3px; background: var(--fg, #111318); color: var(--bg, #fff); font: inherit; font-size: 11px; font-weight: 600; line-height: 1; letter-spacing: .08em; text-transform: uppercase; white-space: nowrap; }''',
        note="Inverted and tiny: for field-level flags (Required, Read only, Admin) that must be seen but never compete with the label.",
    ),
    # ----------------------------------------------------------------- Soft
    dict(
        id="hash-tag",
        name="Hash tag",
        family="Soft",
        tags=["tag", "topic", "hash", "neutral"],
        html='<span class="badge-hash-tag"><span class="badge-hash-tag__hash">#</span>design-system</span>',
        css='''.badge-hash-tag { display: inline-flex; align-items: center; height: 24px; padding: 0 8px 0 7px; border-radius: 6px; background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); font: inherit; font-size: 12px; font-weight: 500; line-height: 1; white-space: nowrap; }
.badge-hash-tag__hash { margin-right: 1px; color: color-mix(in srgb, var(--muted, #6b7280) 60%, var(--fg, #111318)); font-weight: 400; }''',
        note="The hash is a shade lighter than the word so the topic reads first; it is mixed toward the foreground to stay above 4.5:1 on the tinted fill.",
    ),
    dict(
        id="soft-indigo",
        name="Soft indigo",
        family="Soft",
        tags=["accent", "tinted", "pill", "category"],
        html='<span class="badge-soft-indigo">Enterprise</span>',
        css='''.badge-soft-indigo { display: inline-flex; align-items: center; height: 22px; padding: 0 9px; border-radius: 999px; background: color-mix(in srgb, var(--accent, #2f62e8) 10%, transparent); color: color-mix(in srgb, var(--accent, #2f62e8) 80%, var(--fg, #111318)); font: inherit; font-size: 12px; font-weight: 500; line-height: 1; white-space: nowrap; }''',
        note="Accent-tinted for the one category you want to stand out in a list of neutral tags.",
    ),
    dict(
        id="tag-row",
        name="Tag row",
        family="Soft",
        tags=["tags", "neutral", "table", "list"],
        html='''<span class="badge-tag-row">
  <span class="badge-tag-row__tag">Design</span>
  <span class="badge-tag-row__tag">Research</span>
  <span class="badge-tag-row__tag">Ops</span>
</span>''',
        css='''.badge-tag-row { display: inline-flex; flex-wrap: wrap; gap: 6px; font: inherit; }
.badge-tag-row__tag { display: inline-flex; align-items: center; height: 22px; padding: 0 8px; border-radius: 5px; background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); font-size: 12px; font-weight: 500; line-height: 1; white-space: nowrap; }''',
        note="Neutral by default: colour-coding every tag in a table turns into noise after five rows.",
    ),
    # -------------------------------------------------------------- Outline
    dict(
        id="outlined-tag",
        name="Outlined tag",
        family="Outline",
        tags=["category", "border", "pill", "neutral"],
        html='<span class="badge-outlined-tag">Marketing</span>',
        css='''.badge-outlined-tag { box-sizing: border-box; display: inline-flex; align-items: center; height: 24px; padding: 0 10px; border: 1px solid var(--line, #e5e7eb); border-radius: 999px; background: transparent; color: var(--fg, #111318); font: inherit; font-size: 12px; font-weight: 500; line-height: 1; white-space: nowrap; }''',
        note="The quietest tag: a hairline and the text. Use it on busy surfaces where a filled pill would add weight.",
    ),
    dict(
        id="version-mono",
        name="Version tag",
        family="Outline",
        tags=["version", "monospace", "release", "code"],
        html='<span class="badge-version-mono">v2.14.0</span>',
        css='''.badge-version-mono { box-sizing: border-box; display: inline-flex; align-items: center; height: 22px; padding: 0 7px; border: 1px solid var(--line, #e5e7eb); border-radius: 4px; background: var(--bg, #fff); color: var(--fg, #111318); font-family: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 12px; font-weight: 500; line-height: 1; letter-spacing: 0; white-space: nowrap; font-variant-numeric: tabular-nums; }''',
        note="Mono with tabular numerals keeps versions aligned in a changelog column.",
    ),
    dict(
        id="kbd-keys",
        name="Keyboard keys",
        family="Outline",
        tags=["kbd", "shortcut", "keys", "monospace"],
        html='<kbd class="badge-kbd-keys"><kbd class="badge-kbd-keys__key">⌘</kbd><kbd class="badge-kbd-keys__key">K</kbd></kbd>',
        css='''.badge-kbd-keys { display: inline-flex; align-items: center; gap: 4px; font: inherit; }
.badge-kbd-keys__key { box-sizing: border-box; display: inline-flex; align-items: center; justify-content: center; min-width: 22px; height: 22px; padding: 0 6px; border: 1px solid var(--line, #e5e7eb); border-bottom-width: 2px; border-radius: 5px; background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); font-family: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 12px; font-weight: 500; line-height: 1; white-space: nowrap; }''',
        note="Nested <kbd> is the correct markup: the outer element is the shortcut, each inner one a key. The 2px bottom border is the keycap.",
    ),
    # ------------------------------------------------------------------ Dot
    dict(
        id="dot-indicator",
        name="Dot indicator",
        family="Dot",
        tags=["online", "presence", "dot", "inline"],
        html='<span class="badge-dot-indicator"><span class="badge-dot-indicator__dot"></span>Connected</span>',
        css='''.badge-dot-indicator { display: inline-flex; align-items: center; gap: 8px; color: var(--fg, #111318); font: inherit; font-size: 13px; font-weight: 500; line-height: 1; white-space: nowrap; }
.badge-dot-indicator__dot { width: 8px; height: 8px; border-radius: 50%; background: #16a34a; box-shadow: 0 0 0 3px rgba(22, 163, 74, .2); }''',
        note="The dot carries the state and the word confirms it, so colour is never the only signal.",
    ),
    dict(
        id="live-pulse",
        name="Live pulse",
        family="Dot",
        tags=["live", "pulse", "animation", "red"],
        html='<span class="badge-live-pulse"><span class="badge-live-pulse__dot"></span>Live</span>',
        css='''.badge-live-pulse { box-sizing: border-box; display: inline-flex; align-items: center; gap: 8px; height: 24px; padding: 0 10px 0 8px; border: 1px solid var(--line, #e5e7eb); border-radius: 999px; color: var(--fg, #111318); font: inherit; font-size: 11px; font-weight: 600; line-height: 1; letter-spacing: .1em; text-transform: uppercase; white-space: nowrap; }
.badge-live-pulse__dot { position: relative; width: 8px; height: 8px; border-radius: 50%; background: #dc2626; }
.badge-live-pulse__dot::after { content: ""; position: absolute; inset: 0; border-radius: 50%; background: #dc2626; animation: badge-live-pulse-ring 1.6s ease-out infinite; }
@keyframes badge-live-pulse-ring { 0% { transform: scale(1); opacity: .6; } 100% { transform: scale(2.6); opacity: 0; } }
@media (prefers-reduced-motion: reduce) { .badge-live-pulse__dot::after { animation: none; transform: scale(1.8); opacity: .3; } }''',
        note="One pulse every 1.6s, from the dot outward; with reduced motion the ring freezes as a soft halo so 'live' still looks live.",
    ),
    dict(
        id="dot-pill",
        name="Dot pill",
        family="Dot",
        tags=["status", "outline", "dot", "workflow"],
        html='<span class="badge-dot-pill"><span class="badge-dot-pill__dot"></span>In review</span>',
        css='''.badge-dot-pill { box-sizing: border-box; display: inline-flex; align-items: center; gap: 6px; height: 24px; padding: 0 10px 0 8px; border: 1px solid var(--line, #e5e7eb); border-radius: 999px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; font-size: 12px; font-weight: 500; line-height: 1; white-space: nowrap; }
.badge-dot-pill__dot { width: 6px; height: 6px; border-radius: 50%; background: var(--accent, #2f62e8); }''',
        note="For workflow stages (Draft, In review, Approved): swap only the dot colour and the text stays readable everywhere.",
    ),
    # ---------------------------------------------------------------- Count
    dict(
        id="icon-count",
        name="Count on icon",
        family="Count",
        tags=["notification", "bell", "counter", "bubble"],
        html='<span class="badge-icon-count">' + _BELL.format(c="badge-icon-count__icon") + '<span class="badge-icon-count__count">3</span></span>',
        css='''.badge-icon-count { position: relative; display: inline-flex; width: 32px; height: 32px; align-items: center; justify-content: center; color: var(--fg, #111318); font: inherit; }
.badge-icon-count__icon { flex: none; }
.badge-icon-count__count { box-sizing: border-box; position: absolute; top: -4px; right: -6px; display: inline-flex; align-items: center; justify-content: center; min-width: 16px; height: 16px; padding: 0 3px; border: 2px solid var(--bg, #fff); border-radius: 999px; background: #dc2626; color: #fff; font-size: 11px; font-weight: 600; line-height: 1; font-variant-numeric: tabular-nums; }''',
        note="The 2px border in the page colour cuts the bubble out of the icon so it stays legible over the bell on both themes.",
    ),
    dict(
        id="count-pill",
        name="Count pill",
        family="Count",
        tags=["counter", "tab", "inverted", "list"],
        html='<span class="badge-count-pill">Inbox<span class="badge-count-pill__count">12</span></span>',
        css='''.badge-count-pill { display: inline-flex; align-items: center; gap: 8px; color: var(--fg, #111318); font: inherit; font-size: 14px; font-weight: 500; line-height: 1; white-space: nowrap; }
.badge-count-pill__count { display: inline-flex; align-items: center; justify-content: center; min-width: 20px; height: 20px; padding: 0 6px; border-radius: 999px; background: var(--fg, #111318); color: var(--bg, #fff); font-size: 12px; font-weight: 600; font-variant-numeric: tabular-nums; }''',
        note="Inverted rather than red: a count next to a tab or folder is information, not an alarm.",
    ),
    dict(
        id="overflow-count",
        name="Overflow count",
        family="Count",
        tags=["avatars", "stack", "more", "people"],
        html='''<span class="badge-overflow-count">
  <span class="badge-overflow-count__avatar">AK</span>
  <span class="badge-overflow-count__avatar">MR</span>
  <span class="badge-overflow-count__avatar badge-overflow-count--more">+4</span>
</span>''',
        css='''.badge-overflow-count { display: inline-flex; align-items: center; font: inherit; }
.badge-overflow-count__avatar { box-sizing: border-box; display: inline-flex; align-items: center; justify-content: center; width: 28px; height: 28px; border: 2px solid var(--bg, #fff); border-radius: 50%; font-size: 11px; font-weight: 600; line-height: 1; letter-spacing: .02em; }
.badge-overflow-count__avatar + .badge-overflow-count__avatar { margin-left: -8px; }
.badge-overflow-count__avatar:nth-child(1) { background: #dbeafe; color: #1e3a8a; }
.badge-overflow-count__avatar:nth-child(2) { background: #dcfce7; color: #14532d; }
.badge-overflow-count--more { background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); box-shadow: inset 0 0 0 1px var(--line, #e5e7eb); }''',
        note="Two faces and a count say 'a team' faster than six faces. The +N circle uses canvas colours so it never clashes with the avatar palette.",
    ),
    # ----------------------------------------------------------------- Chip
    dict(
        id="removable-chip",
        name="Removable chip",
        family="Chip",
        tags=["filter", "remove", "interactive", "token"],
        html='<span class="badge-removable-chip">Design<button class="badge-removable-chip__remove" type="button" aria-label="Remove Design">' + _X.format(c="badge-removable-chip__icon") + '</button></span>',
        css='''.badge-removable-chip { box-sizing: border-box; display: inline-flex; align-items: center; gap: 4px; height: 28px; padding: 0 4px 0 10px; border: 1px solid var(--line, #e5e7eb); border-radius: 999px; background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); font: inherit; font-size: 13px; font-weight: 500; line-height: 1; white-space: nowrap; }
.badge-removable-chip__remove { display: inline-flex; align-items: center; justify-content: center; width: 20px; height: 20px; padding: 0; border: 0; border-radius: 50%; background: transparent; color: var(--muted, #6b7280); cursor: pointer; transition: background-color .15s, color .15s; }
.badge-removable-chip__icon { flex: none; }
.badge-removable-chip__remove:hover { background: var(--line, #e5e7eb); color: var(--fg, #111318); }
.badge-removable-chip__remove:active { background: var(--muted, #6b7280); color: var(--bg, #fff); }
.badge-removable-chip__remove:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }''',
        note="The × is a real button with a label that names what it removes, so a screen reader hears 'Remove Design', not 'button'.",
    ),
    dict(
        id="avatar-chip",
        name="Avatar chip",
        family="Chip",
        tags=["person", "assignee", "initials", "pill"],
        html='<span class="badge-avatar-chip"><span class="badge-avatar-chip__avatar">AK</span>Aisha Khan</span>',
        css='''.badge-avatar-chip { box-sizing: border-box; display: inline-flex; align-items: center; gap: 7px; height: 28px; padding: 0 11px 0 3px; border: 1px solid var(--line, #e5e7eb); border-radius: 999px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; font-size: 13px; font-weight: 500; line-height: 1; white-space: nowrap; }
.badge-avatar-chip__avatar { display: inline-flex; align-items: center; justify-content: center; width: 22px; height: 22px; border-radius: 50%; background: var(--accent, #2f62e8); color: var(--on-accent, #fff); font-size: 10.5px; font-weight: 600; letter-spacing: .02em; }''',
        note="Initials fall back gracefully when there is no photo; swap the inner span for an <img> with the same size and radius.",
    ),
    dict(
        id="filter-chip",
        name="Selected chip",
        family="Chip",
        tags=["filter", "toggle", "selected", "interactive"],
        html='<button class="badge-filter-chip" type="button" aria-pressed="true">' + _CHECK.format(c="badge-filter-chip__icon") + 'Last 30 days</button>',
        css='''.badge-filter-chip { box-sizing: border-box; display: inline-flex; align-items: center; gap: 6px; height: 28px; padding: 0 11px 0 9px; border: 1px solid color-mix(in srgb, var(--accent, #2f62e8) 40%, transparent); border-radius: 999px; background: color-mix(in srgb, var(--accent, #2f62e8) 10%, transparent); color: color-mix(in srgb, var(--accent, #2f62e8) 80%, var(--fg, #111318)); font: inherit; font-size: 13px; font-weight: 500; line-height: 1; white-space: nowrap; cursor: pointer; transition: background-color .15s, border-color .15s; }
.badge-filter-chip__icon { flex: none; }
.badge-filter-chip:hover { background: color-mix(in srgb, var(--accent, #2f62e8) 16%, transparent); }
.badge-filter-chip:active { background: color-mix(in srgb, var(--accent, #2f62e8) 24%, transparent); }
.badge-filter-chip:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }''',
        note="aria-pressed carries the state; the check icon and tint show it. The unselected twin is the Outlined tag with a cursor.",
    ),
    dict(
        id="icon-chip",
        name="Icon chip",
        family="Chip",
        tags=["metadata", "date", "icon", "neutral"],
        html='<span class="badge-icon-chip">' + _CALENDAR.format(c="badge-icon-chip__icon") + 'Due Fri 12 Dec</span>',
        css='''.badge-icon-chip { display: inline-flex; align-items: center; gap: 6px; height: 26px; padding: 0 9px 0 8px; border-radius: 6px; background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); font: inherit; font-size: 12px; font-weight: 500; line-height: 1; white-space: nowrap; font-variant-numeric: tabular-nums; }
.badge-icon-chip__icon { flex: none; color: var(--muted, #6b7280); }''',
        note="Icon in the muted colour, text in the foreground: the icon classifies the chip, the text is what you read.",
    ),
]
