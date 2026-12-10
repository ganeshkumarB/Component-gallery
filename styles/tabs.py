"""Tabs & segmented controls: static tablists. The selected tab is styled through
[aria-selected="true"] on the scoped class. tools/behaviour.py wraps each tablist with its panels
(data-ug="tabs"); tabs.js links them and adds the keyboard."""

COMPONENT = dict(
    slug="tabs",
    name="Tabs & segmented controls",
    prefix="tabs",
    blurb="Tablists with panels, a selected state, disabled tabs and a focus ring. Add tabs.js for the keyboard.",
    families=["Underline", "Pill", "Segmented", "Boxed", "Vertical", "Icon"],
)


def tabs(sid, labels, selected=1, extra="", attrs=""):
    """Plain tablist markup: one button per label; `selected` is the index of the active tab."""
    rows = [f'<div class="tabs-{sid}" role="tablist" aria-label="{extra or "Sections"}"{attrs}>']
    for i, label in enumerate(labels):
        sel = "true" if i == selected else "false"
        rows.append(f'<button class="tabs-{sid}__tab" role="tab" type="button" aria-selected="{sel}">{label}</button>')
    rows.append("</div>")
    return "\n".join(rows)


STYLES = [
    # -------------------------------------------------------------- Underline
    dict(
        id="underline-accent",
        name="Underline accent",
        family="Underline",
        tags=["default", "accent", "minimal"],
        wide=True,
        html=tabs("underline-accent", ["Overview", "Activity", "Members", "Settings"], 0, "Project"),
        css='''.tabs-underline-accent { display: flex; gap: 4px; border-bottom: 1px solid var(--line, #e5e7eb); }
.tabs-underline-accent__tab { position: relative; padding: 10px 12px 12px; border: 0; background: none; color: var(--muted, #6b7280); font: inherit; font-size: 14px; font-weight: 500; line-height: 1; white-space: nowrap; cursor: pointer; transition: color .15s; }
.tabs-underline-accent__tab::after { content: ""; position: absolute; left: 12px; right: 12px; bottom: -1px; height: 2px; background: var(--accent, #2f62e8); transform: scaleX(0); transition: transform .15s ease-out; }
.tabs-underline-accent__tab:hover { color: var(--fg, #111318); }
.tabs-underline-accent__tab[aria-selected="true"] { color: var(--fg, #111318); }
.tabs-underline-accent__tab[aria-selected="true"]::after { transform: scaleX(1); }
.tabs-underline-accent__tab:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; border-radius: 4px; }
@media (prefers-reduced-motion: reduce) { .tabs-underline-accent__tab::after { transition: none; } }''',
        note="The indicator sits on top of the hairline (bottom: -1px) so the two lines read as one. Inset focus ring because the tab touches the rule.",
    ),
    dict(
        id="rounded-indicator",
        name="Rounded indicator",
        family="Underline",
        tags=["underline", "rounded", "soft"],
        wide=True,
        html=tabs("rounded-indicator", ["Inbox", "Mentions", "Snoozed", "Done"], 1, "Notifications"),
        css='''.tabs-rounded-indicator { display: flex; gap: 8px; border-bottom: 1px solid var(--line, #e5e7eb); }
.tabs-rounded-indicator__tab { position: relative; padding: 10px 10px 14px; border: 0; background: none; color: var(--muted, #6b7280); font: inherit; font-size: 14px; font-weight: 500; line-height: 1; white-space: nowrap; cursor: pointer; transition: color .15s; }
.tabs-rounded-indicator__tab::after { content: ""; position: absolute; left: 10px; right: 10px; bottom: 0; height: 3px; border-radius: 3px 3px 0 0; background: var(--fg, #111318); opacity: 0; transition: opacity .15s; }
.tabs-rounded-indicator__tab:hover { color: var(--fg, #111318); }
.tabs-rounded-indicator__tab:hover::after { opacity: .25; }
.tabs-rounded-indicator__tab[aria-selected="true"] { color: var(--fg, #111318); }
.tabs-rounded-indicator__tab[aria-selected="true"]::after { opacity: 1; }
.tabs-rounded-indicator__tab:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; border-radius: 6px; }''',
        note="3px bar with rounded top corners, ink instead of accent. Hover previews the bar at 25% so the target feels live.",
    ),
    dict(
        id="bottom-line",
        name="Bottom line",
        family="Underline",
        tags=["underline", "full-width", "header"],
        wide=True,
        html=tabs("bottom-line", ["General", "Security", "Billing", "Integrations"], 0, "Account settings"),
        css='''.tabs-bottom-line { display: flex; width: 100%; max-width: 520px; border-bottom: 2px solid var(--line, #e5e7eb); }
.tabs-bottom-line__tab { position: relative; flex: 0 0 auto; margin-bottom: -2px; padding: 12px 14px; border: 0; border-bottom: 2px solid transparent; background: none; color: var(--muted, #6b7280); font: inherit; font-size: 14px; font-weight: 500; line-height: 1; white-space: nowrap; cursor: pointer; transition: color .15s, border-color .15s; }
.tabs-bottom-line__tab:hover { color: var(--fg, #111318); border-bottom-color: var(--muted, #6b7280); }
.tabs-bottom-line__tab[aria-selected="true"] { color: var(--accent, #2f62e8); border-bottom-color: var(--accent, #2f62e8); }
.tabs-bottom-line__tab:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; border-radius: 4px; }''',
        note="The row stretches the full width with a 2px rule; the selected tab's own border replaces that segment of the rule. Selected text takes the accent too.",
    ),
    dict(
        id="gradient-underline",
        name="Gradient underline",
        family="Underline",
        tags=["gradient", "underline", "brand"],
        wide=True,
        html=tabs("gradient-underline", ["Highlights", "Stats", "Media", "Sources"], 0, "Report"),
        css='''.tabs-gradient-underline { display: flex; gap: 6px; border-bottom: 1px solid var(--line, #e5e7eb); }
.tabs-gradient-underline__tab { position: relative; padding: 10px 12px 12px; border: 0; background: none; color: var(--muted, #6b7280); font: inherit; font-size: 14px; font-weight: 600; line-height: 1; white-space: nowrap; cursor: pointer; transition: color .15s; }
.tabs-gradient-underline__tab::after { content: ""; position: absolute; left: 12px; right: 12px; bottom: -1px; height: 3px; border-radius: 2px; background: linear-gradient(90deg, #2f62e8, #9b4de3 60%, #e8458b); opacity: 0; transition: opacity .15s; }
.tabs-gradient-underline__tab:hover { color: var(--fg, #111318); }
.tabs-gradient-underline__tab[aria-selected="true"] { color: var(--fg, #111318); }
.tabs-gradient-underline__tab[aria-selected="true"]::after { opacity: 1; }
.tabs-gradient-underline__tab:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; border-radius: 4px; }''',
        note="The only colour on the page is the 3px gradient bar; the labels stay in ink so contrast never depends on the gradient.",
    ),
    dict(
        id="dot-indicator",
        name="Dot indicator",
        family="Underline",
        tags=["dot", "minimal", "quiet"],
        wide=True,
        html=tabs("dot-indicator", ["Today", "This week", "This month", "All time"], 1, "Period"),
        css='''.tabs-dot-indicator { display: flex; gap: 12px; }
.tabs-dot-indicator__tab { position: relative; padding: 8px 6px 18px; border: 0; background: none; color: var(--muted, #6b7280); font: inherit; font-size: 14px; font-weight: 500; line-height: 1; white-space: nowrap; cursor: pointer; transition: color .15s; }
.tabs-dot-indicator__tab::after { content: ""; position: absolute; left: 50%; bottom: 6px; width: 5px; height: 5px; border-radius: 50%; background: var(--accent, #2f62e8); transform: translate(-50%, 4px); opacity: 0; transition: opacity .15s, transform .15s; }
.tabs-dot-indicator__tab:hover { color: var(--fg, #111318); }
.tabs-dot-indicator__tab[aria-selected="true"] { color: var(--fg, #111318); }
.tabs-dot-indicator__tab[aria-selected="true"]::after { opacity: 1; transform: translate(-50%, 0); }
.tabs-dot-indicator__tab:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 0; border-radius: 6px; }
@media (prefers-reduced-motion: reduce) { .tabs-dot-indicator__tab::after { transition: none; transform: translate(-50%, 0); } }''',
        note="No rule at all: a 5px dot rises under the selected label. Good above charts where a full-width line would compete with axes.",
    ),
    dict(
        id="uppercase-mono",
        name="Uppercase mono",
        family="Underline",
        tags=["mono", "uppercase", "technical"],
        wide=True,
        html=tabs("uppercase-mono", ["Request", "Response", "Headers", "Logs"], 1, "Request details"),
        css='''.tabs-uppercase-mono { display: flex; gap: 2px; border-bottom: 1px solid var(--line, #e5e7eb); font-family: ui-monospace, "SF Mono", Menlo, Consolas, monospace; }
.tabs-uppercase-mono__tab { position: relative; padding: 10px 12px; border: 0; background: none; color: var(--muted, #6b7280); font: inherit; font-size: 12px; font-weight: 500; letter-spacing: .08em; text-transform: uppercase; line-height: 1; white-space: nowrap; cursor: pointer; transition: color .15s, background-color .15s; }
.tabs-uppercase-mono__tab::after { content: ""; position: absolute; left: 0; right: 0; bottom: -1px; height: 2px; background: var(--fg, #111318); transform: scaleX(0); transform-origin: left; transition: transform .15s ease-out; }
.tabs-uppercase-mono__tab:hover { color: var(--fg, #111318); background: var(--bg-2, #f4f5f7); }
.tabs-uppercase-mono__tab[aria-selected="true"] { color: var(--fg, #111318); }
.tabs-uppercase-mono__tab[aria-selected="true"]::after { transform: scaleX(1); }
.tabs-uppercase-mono__tab:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }
@media (prefers-reduced-motion: reduce) { .tabs-uppercase-mono__tab::after { transition: none; } }''',
        note="12px mono caps with .08em tracking for developer tools and consoles. The underline grows from the left, like a cursor.",
    ),
    # ------------------------------------------------------------------- Pill
    dict(
        id="pill-track",
        name="Pill track",
        family="Pill",
        tags=["pill", "track", "soft"],
        wide=True,
        html=tabs("pill-track", ["All", "Open", "In review", "Closed"], 0, "Issue state"),
        css='''.tabs-pill-track { display: inline-flex; gap: 2px; padding: 4px; border-radius: 999px; background: var(--bg-2, #f4f5f7); }
.tabs-pill-track__tab { height: 32px; padding: 0 14px; border: 0; border-radius: 999px; background: transparent; color: var(--muted, #6b7280); font: inherit; font-size: 14px; font-weight: 500; line-height: 1; white-space: nowrap; cursor: pointer; transition: background-color .15s, color .15s; }
.tabs-pill-track__tab:hover { color: var(--fg, #111318); }
.tabs-pill-track__tab:active { transform: translateY(1px); }
.tabs-pill-track__tab[aria-selected="true"] { background: var(--fg, #111318); color: var(--bg, #fff); }
.tabs-pill-track__tab:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }''',
        note="Ink pill on a soft track. The track tells the user the set is exclusive before they read a single label.",
    ),
    dict(
        id="count-pills",
        name="Count pills",
        family="Pill",
        tags=["counts", "badge", "filter"],
        wide=True,
        html='''<div class="tabs-count-pills" role="tablist" aria-label="Pull requests">
<button class="tabs-count-pills__tab" role="tab" type="button" aria-selected="true">Open <span class="tabs-count-pills__count">24</span></button>
<button class="tabs-count-pills__tab" role="tab" type="button" aria-selected="false">Review requested <span class="tabs-count-pills__count">3</span></button>
<button class="tabs-count-pills__tab" role="tab" type="button" aria-selected="false">Merged <span class="tabs-count-pills__count">1,208</span></button>
</div>''',
        css='''.tabs-count-pills { display: flex; flex-wrap: wrap; gap: 6px; }
.tabs-count-pills__tab { display: inline-flex; align-items: center; gap: 8px; height: 34px; padding: 0 12px; border: 1px solid var(--line, #e5e7eb); border-radius: 999px; background: var(--bg, #fff); color: var(--muted, #6b7280); font: inherit; font-size: 14px; font-weight: 500; line-height: 1; white-space: nowrap; cursor: pointer; transition: border-color .15s, color .15s, background-color .15s; }
.tabs-count-pills__count { display: inline-flex; align-items: center; min-width: 20px; height: 20px; padding: 0 6px; border-radius: 10px; background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); font-size: 12px; font-weight: 600; font-variant-numeric: tabular-nums; justify-content: center; transition: background-color .15s, color .15s; }
.tabs-count-pills__tab:hover { border-color: var(--muted, #6b7280); color: var(--fg, #111318); }
.tabs-count-pills__tab[aria-selected="true"] { border-color: var(--accent, #2f62e8); background: color-mix(in srgb, var(--accent, #2f62e8) 10%, var(--bg, #fff)); color: var(--fg, #111318); }
.tabs-count-pills__tab[aria-selected="true"] .tabs-count-pills__count { background: var(--accent, #2f62e8); color: var(--on-accent, #fff); }
.tabs-count-pills__tab:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }''',
        note="Counts in tabular figures so the pills do not shift width as numbers change. The selected pill lifts its count into the accent.",
    ),
    dict(
        id="glass-tabs",
        name="Glass tabs",
        family="Pill",
        tags=["glass", "blur", "tinted"],
        wide=True,
        html='''<div class="tabs-glass-tabs">
<div class="tabs-glass-tabs__track" role="tablist" aria-label="Media">
<button class="tabs-glass-tabs__tab" role="tab" type="button" aria-selected="true">Photos</button>
<button class="tabs-glass-tabs__tab" role="tab" type="button" aria-selected="false">Albums</button>
<button class="tabs-glass-tabs__tab" role="tab" type="button" aria-selected="false">Shared</button>
</div>
</div>''',
        css='''.tabs-glass-tabs { display: inline-flex; padding: 28px 32px; border-radius: 16px; background: radial-gradient(120% 140% at 10% 0%, #5f7cff 0%, #7a3fd1 55%, #2a1f5c 100%); }
.tabs-glass-tabs__track { display: inline-flex; gap: 4px; padding: 4px; isolation: isolate; border: 1px solid rgba(255, 255, 255, .28); border-radius: 999px; background: rgba(255, 255, 255, .14); backdrop-filter: blur(12px); -webkit-backdrop-filter: blur(12px); }
.tabs-glass-tabs__tab { height: 32px; padding: 0 16px; border: 0; border-radius: 999px; background: transparent; color: #fff; font: inherit; font-size: 14px; font-weight: 500; line-height: 1; white-space: nowrap; cursor: pointer; transition: background-color .15s; }
.tabs-glass-tabs__tab:hover { background: rgba(255, 255, 255, .14); }
.tabs-glass-tabs__tab[aria-selected="true"] { background: #fff; color: #2a1f5c; box-shadow: 0 1px 3px rgba(0, 0, 0, .25); }
.tabs-glass-tabs__tab:focus-visible { outline: 2px solid #fff; outline-offset: 2px; }''',
        note="Carries its own tinted backdrop so the glass has something to blur. Selected tab goes opaque white with deep-violet text (13:1) because frosted text would fail contrast.",
    ),
    # -------------------------------------------------------------- Segmented
    dict(
        id="ios-segmented",
        name="iOS segmented",
        family="Segmented",
        tags=["segmented", "raised", "system"],
        wide=True,
        html=tabs("ios-segmented", ["Day", "Week", "Month", "Year"], 1, "Calendar view"),
        css='''.tabs-ios-segmented { display: inline-flex; padding: 2px; border-radius: 9px; background: var(--bg-2, #f4f5f7); box-shadow: inset 0 0 0 1px var(--line, #e5e7eb); }
.tabs-ios-segmented__tab { position: relative; min-width: 72px; height: 30px; padding: 0 12px; border: 0; border-radius: 7px; background: transparent; color: var(--fg, #111318); font: inherit; font-size: 13px; font-weight: 500; line-height: 1; white-space: nowrap; cursor: pointer; transition: background-color .15s, box-shadow .15s, color .15s; }
.tabs-ios-segmented__tab + .tabs-ios-segmented__tab::before { content: ""; position: absolute; left: -1px; top: 7px; bottom: 7px; width: 1px; background: var(--line, #e5e7eb); }
.tabs-ios-segmented__tab:hover { color: var(--fg-hover, #2a2d36); }
.tabs-ios-segmented__tab:active { opacity: .7; }
.tabs-ios-segmented__tab[aria-selected="true"] { background: var(--bg, #fff); font-weight: 600; box-shadow: 0 1px 2px rgba(0, 0, 0, .12), 0 0 0 .5px rgba(0, 0, 0, .06); }
.tabs-ios-segmented__tab[aria-selected="true"]::before, .tabs-ios-segmented__tab[aria-selected="true"] + .tabs-ios-segmented__tab::before { opacity: 0; }
.tabs-ios-segmented__tab:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 1px; }''',
        note="Raised white segment with a hairline shadow; the dividers next to the selected segment disappear, which is the detail that makes it read as native.",
    ),
    dict(
        id="equal-width",
        name="Equal width",
        family="Segmented",
        tags=["full-width", "equal", "mobile"],
        wide=True,
        html=tabs("equal-width", ["Details", "Comments", "History"], 0, "Ticket"),
        css='''.tabs-equal-width { display: grid; grid-auto-flow: column; grid-auto-columns: 1fr; width: 100%; max-width: 520px; border-bottom: 1px solid var(--line, #e5e7eb); }
.tabs-equal-width__tab { position: relative; height: 44px; padding: 0 8px; border: 0; background: none; color: var(--muted, #6b7280); font: inherit; font-size: 14px; font-weight: 500; line-height: 1; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; cursor: pointer; transition: color .15s, background-color .15s; }
.tabs-equal-width__tab::after { content: ""; position: absolute; left: 0; right: 0; bottom: 0; height: 2px; background: var(--accent, #2f62e8); transform: scaleX(0); transition: transform .15s ease-out; }
.tabs-equal-width__tab:hover { color: var(--fg, #111318); background: var(--bg-2, #f4f5f7); }
.tabs-equal-width__tab[aria-selected="true"] { color: var(--fg, #111318); }
.tabs-equal-width__tab[aria-selected="true"]::after { transform: scaleX(1); }
.tabs-equal-width__tab:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }
@media (prefers-reduced-motion: reduce) { .tabs-equal-width__tab::after { transition: none; } }''',
        note="Each tab takes an equal column and the indicator spans the whole column, so it works as a 44px-tall mobile header. Labels ellipsise rather than wrap.",
    ),
    dict(
        id="brutalist-segments",
        name="Brutalist segments",
        family="Segmented",
        tags=["brutalist", "border", "bold"],
        wide=True,
        html=tabs("brutalist-segments", ["Draft", "Published", "Archived"], 1, "Post status"),
        css='''.tabs-brutalist-segments { display: inline-flex; border: 2px solid var(--fg, #111318); background: var(--fg, #111318); gap: 2px; box-shadow: 4px 4px 0 var(--fg, #111318); }
.tabs-brutalist-segments__tab { height: 38px; padding: 0 16px; border: 0; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; font-size: 13px; font-weight: 700; letter-spacing: .04em; text-transform: uppercase; line-height: 1; white-space: nowrap; cursor: pointer; transition: background-color .1s, color .1s; }
.tabs-brutalist-segments__tab:hover { background: var(--bg-2, #f4f5f7); }
.tabs-brutalist-segments__tab:active { background: var(--line, #e5e7eb); }
.tabs-brutalist-segments__tab[aria-selected="true"] { background: var(--fg, #111318); color: var(--bg, #fff); }
.tabs-brutalist-segments__tab:focus-visible { outline: 3px solid var(--accent, #2f62e8); outline-offset: -3px; }''',
        note="2px ink frame, 2px ink gaps and a hard shadow; the selected segment inverts. Zero radius anywhere.",
    ),
    dict(
        id="retro-bevel",
        name="Retro bevel",
        family="Segmented",
        tags=["retro", "bevel", "90s"],
        wide=True,
        html='''<div class="tabs-retro-bevel">
<div class="tabs-retro-bevel__row" role="tablist" aria-label="Control panel">
<button class="tabs-retro-bevel__tab" role="tab" type="button" aria-selected="true">General</button>
<button class="tabs-retro-bevel__tab" role="tab" type="button" aria-selected="false">Display</button>
<button class="tabs-retro-bevel__tab" role="tab" type="button" aria-selected="false">Sound</button>
<button class="tabs-retro-bevel__tab" role="tab" type="button" aria-selected="false">Network</button>
</div>
<div class="tabs-retro-bevel__panel"></div>
</div>''',
        css='''.tabs-retro-bevel { display: inline-block; min-width: 360px; padding: 8px 8px 0; border: 2px solid; border-color: #fff #404040 #404040 #fff; background: #c0c0c0; box-shadow: inset 1px 1px 0 #dfdfdf, inset -1px -1px 0 #808080; font-size: 13px; }
.tabs-retro-bevel__row { display: flex; align-items: flex-end; padding-left: 2px; }
.tabs-retro-bevel__tab { position: relative; height: 24px; padding: 0 12px; border: 2px solid; border-color: #fff #404040 transparent #fff; border-bottom: 0; background: #c0c0c0; color: #000; box-shadow: inset 1px 0 0 #dfdfdf, inset -1px 0 0 #808080; font: inherit; font-size: 13px; line-height: 1; white-space: nowrap; cursor: pointer; }
.tabs-retro-bevel__tab:hover { background: #cacaca; }
.tabs-retro-bevel__tab[aria-selected="true"] { height: 28px; margin: 0 -2px -2px; padding: 0 14px 2px; font-weight: 700; z-index: 1; }
.tabs-retro-bevel__tab:focus-visible { outline: 1px dotted #000; outline-offset: -4px; }
.tabs-retro-bevel__panel { height: 36px; border: 2px solid; border-color: #fff #404040 transparent #fff; border-bottom: 0; background: #c0c0c0; box-shadow: inset 1px 1px 0 #dfdfdf, inset -1px 0 0 #808080; }''',
        note="Hard-coded greys so it reads the same on both canvases. The selected tab grows 4px and sits over the panel's top bevel, exactly like the old property sheets; the dotted inner focus is period-correct and still visible.",
    ),
    # ------------------------------------------------------------------ Boxed
    dict(
        id="browser-tabs",
        name="Browser tabs",
        family="Boxed",
        tags=["boxed", "panel", "attached"],
        wide=True,
        html='''<div class="tabs-browser-tabs">
<div class="tabs-browser-tabs__row" role="tablist" aria-label="Editors">
<button class="tabs-browser-tabs__tab" role="tab" type="button" aria-selected="true">index.html</button>
<button class="tabs-browser-tabs__tab" role="tab" type="button" aria-selected="false">styles.css</button>
<button class="tabs-browser-tabs__tab" role="tab" type="button" aria-selected="false">app.js</button>
</div>
<div class="tabs-browser-tabs__panel">Panel content</div>
</div>''',
        css='''.tabs-browser-tabs { width: 100%; max-width: 520px; font-size: 14px; }
.tabs-browser-tabs__row { display: flex; gap: 2px; padding: 0 8px; border-bottom: 1px solid var(--line, #e5e7eb); }
.tabs-browser-tabs__tab { position: relative; margin-bottom: -1px; padding: 10px 14px; border: 1px solid transparent; border-bottom: 0; border-radius: 8px 8px 0 0; background: transparent; color: var(--muted, #6b7280); font: inherit; font-size: 13px; font-weight: 500; line-height: 1; white-space: nowrap; cursor: pointer; transition: color .15s, background-color .15s; }
.tabs-browser-tabs__tab:hover { color: var(--fg, #111318); background: var(--bg-2, #f4f5f7); }
.tabs-browser-tabs__tab[aria-selected="true"] { border-color: var(--line, #e5e7eb); background: var(--bg, #fff); color: var(--fg, #111318); }
.tabs-browser-tabs__tab[aria-selected="true"]::after { content: ""; position: absolute; left: 0; right: 0; bottom: -1px; height: 1px; background: var(--bg, #fff); }
.tabs-browser-tabs__tab:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }
.tabs-browser-tabs__panel { padding: 16px; border: 1px solid var(--line, #e5e7eb); border-top: 0; border-radius: 0 0 8px 8px; background: var(--bg, #fff); color: var(--muted, #6b7280); font-size: 13px; }''',
        note="The selected tab paints a 1px strip over the row's border so it merges with the panel beneath. Shown with a short panel so the join is visible.",
    ),
    dict(
        id="closable-tabs",
        name="Closable tabs",
        family="Boxed",
        tags=["close", "documents", "editor"],
        wide=True,
        html='''<div class="tabs-closable-tabs" role="tablist" aria-label="Open documents">
<div class="tabs-closable-tabs__item"><button class="tabs-closable-tabs__tab" role="tab" type="button" aria-selected="true">Q3 budget.xlsx</button><button class="tabs-closable-tabs__close" type="button" aria-label="Close tab">&times;</button></div>
<div class="tabs-closable-tabs__item"><button class="tabs-closable-tabs__tab" role="tab" type="button" aria-selected="false">Roadmap.md</button><button class="tabs-closable-tabs__close" type="button" aria-label="Close tab">&times;</button></div>
<div class="tabs-closable-tabs__item"><button class="tabs-closable-tabs__tab" role="tab" type="button" aria-selected="false">Notes</button><button class="tabs-closable-tabs__close" type="button" aria-label="Close tab">&times;</button></div>
</div>''',
        css='''.tabs-closable-tabs { display: flex; gap: 4px; padding: 4px; border-radius: 10px; background: var(--bg-2, #f4f5f7); }
.tabs-closable-tabs__item { position: relative; display: inline-flex; align-items: center; border-radius: 7px; transition: background-color .15s; }
.tabs-closable-tabs__item:hover { background: color-mix(in srgb, var(--fg, #111318) 6%, transparent); }
.tabs-closable-tabs__item:has(.tabs-closable-tabs__tab[aria-selected="true"]) { background: var(--bg, #fff); box-shadow: 0 1px 2px rgba(0, 0, 0, .08), 0 0 0 1px var(--line, #e5e7eb); }
.tabs-closable-tabs__tab { height: 32px; padding: 0 6px 0 12px; border: 0; background: none; color: var(--muted, #6b7280); font: inherit; font-size: 13px; font-weight: 500; line-height: 1; white-space: nowrap; cursor: pointer; border-radius: 7px; }
.tabs-closable-tabs__tab[aria-selected="true"] { color: var(--fg, #111318); }
.tabs-closable-tabs__close { display: grid; place-items: center; width: 22px; height: 22px; margin-right: 5px; border: 0; border-radius: 5px; background: none; color: var(--muted, #6b7280); font: inherit; font-size: 16px; line-height: 1; cursor: pointer; transition: background-color .12s, color .12s; }
.tabs-closable-tabs__close:hover { background: var(--line, #e5e7eb); color: var(--fg, #111318); }
.tabs-closable-tabs__tab:focus-visible, .tabs-closable-tabs__close:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }''',
        note="Close is a sibling button, not nested inside the tab (buttons cannot contain buttons). Both get their own focus ring; the × stays visible on every tab, not only on hover, so keyboard users can find it.",
    ),
    dict(
        id="scroll-tabs",
        name="Scroll tabs",
        family="Boxed",
        tags=["overflow", "scroll", "many"],
        wide=True,
        html=tabs("scroll-tabs", ["Overview", "Transactions", "Statements", "Cards", "Limits", "Notifications", "Security"], 0, "Account"),
        css='''.tabs-scroll-tabs { display: flex; gap: 20px; width: 100%; max-width: 460px; padding: 0 2px; border-bottom: 1px solid var(--line, #e5e7eb); overflow-x: auto; scrollbar-width: thin; scroll-snap-type: x proximity; -webkit-overflow-scrolling: touch; mask-image: linear-gradient(90deg, #000 calc(100% - 32px), transparent); -webkit-mask-image: linear-gradient(90deg, #000 calc(100% - 32px), transparent); }
.tabs-scroll-tabs__tab { position: relative; flex: 0 0 auto; padding: 10px 0 12px; border: 0; background: none; color: var(--muted, #6b7280); font: inherit; font-size: 14px; font-weight: 500; line-height: 1; white-space: nowrap; scroll-snap-align: start; cursor: pointer; transition: color .15s; }
.tabs-scroll-tabs__tab::after { content: ""; position: absolute; left: 0; right: 0; bottom: 0; height: 2px; background: var(--fg, #111318); opacity: 0; transition: opacity .15s; }
.tabs-scroll-tabs__tab:hover { color: var(--fg, #111318); }
.tabs-scroll-tabs__tab[aria-selected="true"] { color: var(--fg, #111318); }
.tabs-scroll-tabs__tab[aria-selected="true"]::after { opacity: 1; }
.tabs-scroll-tabs__tab:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; border-radius: 4px; }''',
        note="Seven tabs in a 460px row: the right edge fades out via mask-image as the affordance that more exists; the fade clears when you reach the end because the mask is on the scroller, not the content.",
    ),
    # --------------------------------------------------------------- Vertical
    dict(
        id="vertical-rail",
        name="Vertical rail",
        family="Vertical",
        tags=["vertical", "sidebar", "settings"],
        html='''<div class="tabs-vertical-rail" role="tablist" aria-label="Settings" aria-orientation="vertical">
<button class="tabs-vertical-rail__tab" role="tab" type="button" aria-selected="false">Profile</button>
<button class="tabs-vertical-rail__tab" role="tab" type="button" aria-selected="true">Notifications</button>
<button class="tabs-vertical-rail__tab" role="tab" type="button" aria-selected="false">Security</button>
<button class="tabs-vertical-rail__tab" role="tab" type="button" aria-selected="false">Billing</button>
</div>''',
        css='''.tabs-vertical-rail { display: flex; flex-direction: column; gap: 2px; width: 180px; border-left: 1px solid var(--line, #e5e7eb); }
.tabs-vertical-rail__tab { position: relative; height: 34px; margin-left: -1px; padding: 0 14px; border: 0; border-left: 2px solid transparent; background: none; color: var(--muted, #6b7280); font: inherit; font-size: 14px; font-weight: 500; line-height: 1; text-align: left; white-space: nowrap; cursor: pointer; transition: color .15s, border-color .15s, background-color .15s; }
.tabs-vertical-rail__tab:hover { color: var(--fg, #111318); background: var(--bg-2, #f4f5f7); }
.tabs-vertical-rail__tab[aria-selected="true"] { color: var(--fg, #111318); border-left-color: var(--accent, #2f62e8); }
.tabs-vertical-rail__tab:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; border-radius: 4px; }''',
        note="aria-orientation=\"vertical\" tells a script (and screen readers) that Up/Down move between tabs. The 2px indicator overlaps the 1px rail.",
    ),
    # ------------------------------------------------------------------- Icon
    dict(
        id="leading-icons",
        name="Leading icons",
        family="Icon",
        tags=["icons", "underline", "labels"],
        wide=True,
        html='''<div class="tabs-leading-icons" role="tablist" aria-label="Workspace">
<button class="tabs-leading-icons__tab" role="tab" type="button" aria-selected="true"><svg class="tabs-leading-icons__icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 12l9-8 9 8"/><path d="M5 10v10h14V10"/></svg>Home</button>
<button class="tabs-leading-icons__tab" role="tab" type="button" aria-selected="false"><svg class="tabs-leading-icons__icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 19V5"/><path d="M4 19h16"/><path d="M8 15l4-5 3 3 5-7"/></svg>Analytics</button>
<button class="tabs-leading-icons__tab" role="tab" type="button" aria-selected="false"><svg class="tabs-leading-icons__icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="9" cy="8" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0 1 13 0"/><path d="M16 4.5a3.5 3.5 0 0 1 0 7M18 13.5a6 6 0 0 1 3.5 6.5"/></svg>Team</button>
</div>''',
        css='''.tabs-leading-icons { display: flex; gap: 4px; border-bottom: 1px solid var(--line, #e5e7eb); }
.tabs-leading-icons__tab { position: relative; display: inline-flex; align-items: center; gap: 8px; padding: 10px 12px 12px; border: 0; background: none; color: var(--muted, #6b7280); font: inherit; font-size: 14px; font-weight: 500; line-height: 1; white-space: nowrap; cursor: pointer; transition: color .15s; }
.tabs-leading-icons__icon { width: 16px; height: 16px; flex: 0 0 auto; }
.tabs-leading-icons__tab::after { content: ""; position: absolute; left: 12px; right: 12px; bottom: -1px; height: 2px; background: var(--accent, #2f62e8); opacity: 0; transition: opacity .15s; }
.tabs-leading-icons__tab:hover { color: var(--fg, #111318); }
.tabs-leading-icons__tab[aria-selected="true"] { color: var(--fg, #111318); }
.tabs-leading-icons__tab[aria-selected="true"] .tabs-leading-icons__icon { color: var(--accent, #2f62e8); }
.tabs-leading-icons__tab[aria-selected="true"]::after { opacity: 1; }
.tabs-leading-icons__tab:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; border-radius: 4px; }''',
        note="16px icons at 8px from the label; only the selected icon takes the accent, which gives a second cue beside the underline.",
    ),
    dict(
        id="icon-only",
        name="Icon only",
        family="Icon",
        tags=["icons", "compact", "toolbar"],
        html='''<div class="tabs-icon-only" role="tablist" aria-label="View">
<button class="tabs-icon-only__tab" role="tab" type="button" aria-selected="true" aria-label="List view"><svg class="tabs-icon-only__icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 6h16M4 12h16M4 18h16"/></svg></button>
<button class="tabs-icon-only__tab" role="tab" type="button" aria-selected="false" aria-label="Board view"><svg class="tabs-icon-only__icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="5" height="16" rx="1"/><rect x="10" y="4" width="5" height="10" rx="1"/><rect x="17" y="4" width="4" height="13" rx="1"/></svg></button>
<button class="tabs-icon-only__tab" role="tab" type="button" aria-selected="false" aria-label="Calendar view"><svg class="tabs-icon-only__icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18"/><path d="M8 3v4M16 3v4"/></svg></button>
</div>''',
        css='''.tabs-icon-only { display: inline-flex; gap: 2px; padding: 3px; border: 1px solid var(--line, #e5e7eb); border-radius: 8px; background: var(--bg, #fff); }
.tabs-icon-only__tab { display: grid; place-items: center; width: 32px; height: 30px; border: 0; border-radius: 6px; background: transparent; color: var(--muted, #6b7280); cursor: pointer; transition: background-color .15s, color .15s; }
.tabs-icon-only__icon { width: 16px; height: 16px; }
.tabs-icon-only__tab:hover { color: var(--fg, #111318); background: var(--bg-2, #f4f5f7); }
.tabs-icon-only__tab:active { transform: scale(.96); }
.tabs-icon-only__tab[aria-selected="true"] { background: var(--fg, #111318); color: var(--bg, #fff); }
.tabs-icon-only__tab:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }''',
        note="Every tab has an aria-label because there is no visible text; pair it with a tooltip in production. Selected = inverted, not just tinted, so it survives at 16px.",
    ),
    dict(
        id="numbered-steps",
        name="Numbered steps",
        family="Icon",
        tags=["stepper", "wizard", "numbers"],
        wide=True,
        html='''<div class="tabs-numbered-steps" role="tablist" aria-label="Checkout steps">
<button class="tabs-numbered-steps__tab" role="tab" type="button" aria-selected="false"><span class="tabs-numbered-steps__num" aria-hidden="true">1</span>Cart</button>
<button class="tabs-numbered-steps__tab" role="tab" type="button" aria-selected="true"><span class="tabs-numbered-steps__num" aria-hidden="true">2</span>Shipping</button>
<button class="tabs-numbered-steps__tab" role="tab" type="button" aria-selected="false"><span class="tabs-numbered-steps__num" aria-hidden="true">3</span>Payment</button>
<button class="tabs-numbered-steps__tab" role="tab" type="button" aria-selected="false"><span class="tabs-numbered-steps__num" aria-hidden="true">4</span>Review</button>
</div>''',
        css='''.tabs-numbered-steps { display: flex; align-items: center; gap: 4px; }
.tabs-numbered-steps__tab { display: inline-flex; align-items: center; gap: 8px; height: 36px; padding: 0 10px 0 6px; border: 0; border-radius: 999px; background: none; color: var(--muted, #6b7280); font: inherit; font-size: 14px; font-weight: 500; line-height: 1; white-space: nowrap; cursor: pointer; transition: color .15s, background-color .15s; }
.tabs-numbered-steps__tab + .tabs-numbered-steps__tab::before { content: ""; width: 16px; height: 1px; margin: 0 4px 0 -4px; background: var(--line, #e5e7eb); }
.tabs-numbered-steps__num { display: grid; place-items: center; width: 24px; height: 24px; border: 1.5px solid var(--muted, #6b7280); border-radius: 50%; color: var(--muted, #6b7280); font-size: 12px; font-weight: 600; font-variant-numeric: tabular-nums; transition: background-color .15s, border-color .15s, color .15s; }
.tabs-numbered-steps__tab:hover { color: var(--fg, #111318); }
.tabs-numbered-steps__tab:hover .tabs-numbered-steps__num { border-color: var(--fg, #111318); color: var(--fg, #111318); }
.tabs-numbered-steps__tab[aria-selected="true"] { color: var(--fg, #111318); font-weight: 600; }
.tabs-numbered-steps__tab[aria-selected="true"] .tabs-numbered-steps__num { background: var(--accent, #2f62e8); border-color: var(--accent, #2f62e8); color: var(--on-accent, #fff); }
.tabs-numbered-steps__tab:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }''',
        note="Numbers are aria-hidden because the tab's position in the list already gives the order. Wizards usually disable future steps; here every step is reachable like a normal tab.",
    ),
]
