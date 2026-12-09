"""Tables: twenty data tables with real <table> markup (thead, th scope="col", tbody), three columns by
three rows at most. Every cell carries a class so selectors never fall back to bare td/tr. All wide."""

COMPONENT = dict(
    slug="table",
    name="Tables",
    prefix="table",
    blurb="Real table markup with headers, alignment, states and actions; copy one row and extend.",
    families=["Classic", "Dense", "Striped", "Card", "Selectable", "Data"],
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


INVOICES = [["INV-2041", "Northwind Traders", ("$1,240.00", "num")], ["INV-2042", "Acme Logistics", ("$312.50", "num")], ["INV-2043", "Bluebird Studio", ("$4,980.00", "num")]]
MEMBERS = [["Amara Okafor", "Owner", "2 min ago"], ["Jonas Lindqvist", "Editor", "Yesterday"], ["Priya Raman", "Viewer", "3 days ago"]]

STYLES = [
    # ---------------------------------------------------------------- Classic
    dict(
        id="hairline-rows",
        name="Hairline rows",
        family="Classic",
        tags=["default", "lines", "invoices"],
        wide=True,
        html=table("hairline-rows", ["Invoice", "Customer", ("Amount", "num")], INVOICES),
        css='''.table-hairline-rows { width: min(100%, 560px); border-collapse: collapse; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }
.table-hairline-rows__th { padding: 0 12px 10px; border-bottom: 1px solid var(--line, #e5e7eb); color: var(--muted, #6b7280); font-size: 12px; font-weight: 500; text-align: left; }
.table-hairline-rows__td { padding: 12px; border-bottom: 1px solid var(--line, #e5e7eb); }
.table-hairline-rows__th--num, .table-hairline-rows__td--num { text-align: right; font-variant-numeric: tabular-nums; }
.table-hairline-rows__row:hover .table-hairline-rows__td { background: var(--bg-2, #f4f5f7); }''',
        note="The default for most product tables: one hairline per row, muted small headers, numbers right-aligned with tabular figures so decimals line up.",
    ),
    dict(
        id="grid-lines",
        name="Grid lines",
        family="Classic",
        tags=["bordered", "spreadsheet", "plans"],
        wide=True,
        html=table("grid-lines", ["Plan", ("Seats", "num"), "Renews"], [["Starter", ("5", "num"), "12 Jan 2027"], ["Team", ("25", "num"), "3 Mar 2027"], ["Enterprise", ("Unlimited", "num"), "Custom"]]),
        css='''.table-grid-lines { width: min(100%, 540px); border-collapse: collapse; border: 1px solid var(--line, #e5e7eb); color: var(--fg, #111318); font-size: 14px; line-height: 20px; }
.table-grid-lines__th { padding: 10px 12px; border: 1px solid var(--line, #e5e7eb); background: var(--bg-2, #f4f5f7); font-size: 13px; font-weight: 600; text-align: left; }
.table-grid-lines__td { padding: 10px 12px; border: 1px solid var(--line, #e5e7eb); }
.table-grid-lines__th--num, .table-grid-lines__td--num { text-align: right; font-variant-numeric: tabular-nums; }''',
        note="Full grid when cells will be compared across both axes (pricing, matrices). Too heavy for long lists; use hairlines there.",
    ),
    dict(
        id="sticky-header",
        name="Sticky header",
        family="Classic",
        tags=["scroll", "sticky", "members"],
        wide=True,
        html='''<div class="table-sticky-header">
''' + table("sticky-header", ["Member", "Role", "Last active"], MEMBERS).replace('class="table-sticky-header"', 'class="table-sticky-header__table"') + '''
</div>''',
        css='''.table-sticky-header { box-sizing: border-box; width: min(100%, 560px); max-height: 124px; overflow: auto; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; scrollbar-width: thin; }
.table-sticky-header__table { width: 100%; border-collapse: separate; border-spacing: 0; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }
.table-sticky-header__th { position: sticky; top: 0; z-index: 1; padding: 10px 12px; border-bottom: 1px solid var(--line, #e5e7eb); background: var(--bg-2, #f4f5f7); color: var(--muted, #6b7280); font-size: 12px; font-weight: 500; text-align: left; }
.table-sticky-header__td { padding: 11px 12px; border-bottom: 1px solid var(--line, #e5e7eb); background: var(--bg, #fff); }
.table-sticky-header__row:last-child .table-sticky-header__td { border-bottom: 0; }''',
        note="The wrapper scrolls and the header stays put: scroll the specimen to see it. border-collapse must be separate or sticky borders slide away.",
    ),
    dict(
        id="caption-footer",
        name="Caption footer",
        family="Classic",
        tags=["caption", "summary", "pagination"],
        wide=True,
        html=table("caption-footer", ["Invoice", "Customer", ("Amount", "num")], INVOICES, caption="Invoices due this month", foot=[("Showing 3 of 48", "", 'colspan="3"')]),
        css='''.table-caption-footer { width: min(100%, 560px); border-collapse: collapse; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }
.table-caption-footer__caption { padding: 0 0 10px; font-size: 15px; font-weight: 600; text-align: left; caption-side: top; }
.table-caption-footer__th { padding: 8px 12px; border-top: 1px solid var(--line, #e5e7eb); border-bottom: 1px solid var(--line, #e5e7eb); background: var(--bg-2, #f4f5f7); color: var(--muted, #6b7280); font-size: 12px; font-weight: 500; text-align: left; }
.table-caption-footer__td { padding: 10px 12px; border-bottom: 1px solid var(--line, #e5e7eb); }
.table-caption-footer__th--num, .table-caption-footer__td--num { text-align: right; font-variant-numeric: tabular-nums; }
.table-caption-footer__frow .table-caption-footer__td { padding: 8px 12px; border: 0; color: var(--muted, #6b7280); font-size: 12px; }''',
        note="A real <caption> names the table for screen readers and sighted users alike. The footer row is where the count and pagination live, inside the same element.",
    ),
    # ---------------------------------------------------------------- Dense
    dict(
        id="dense-rows",
        name="Dense rows",
        family="Dense",
        tags=["compact", "32px", "settings"],
        wide=True,
        html=table("dense-rows", ["Key", "Value", "Updated"], [[("API_REGION", "key"), "eu-west-1", "2 min ago"], [("RATE_LIMIT", "key"), "1,200 / min", "Yesterday"], [("LOG_LEVEL", "key"), "warn", "3 days ago"]]),
        css='''.table-dense-rows { width: min(100%, 520px); border-collapse: collapse; color: var(--fg, #111318); font-size: 13px; line-height: 16px; }
.table-dense-rows__th { height: 32px; padding: 0 10px; border-bottom: 1px solid var(--line, #e5e7eb); color: var(--muted, #6b7280); font-size: 11px; font-weight: 600; letter-spacing: .04em; text-transform: uppercase; text-align: left; }
.table-dense-rows__td { height: 32px; padding: 0 10px; border-bottom: 1px solid var(--line, #e5e7eb); white-space: nowrap; }
.table-dense-rows__td--key { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 12px; }
.table-dense-rows__row:hover .table-dense-rows__td { background: var(--bg-2, #f4f5f7); }''',
        note="32px rows for admin screens and config lists where the user scans hundreds of entries. Nowrap keeps every row one line tall so the eye can count them.",
    ),
    dict(
        id="mono-log",
        name="Mono log",
        family="Dense",
        tags=["terminal", "monospace", "logs"],
        wide=True,
        html=table("mono-log", ["Time", "Level", "Message"], [["09:41:02", ("INFO", "info"), "Worker 3 picked up job 8f2k1q"], ["09:41:05", ("WARN", "warn"), "Retrying webhook (attempt 2 of 5)"], ["09:41:09", ("ERROR", "error"), "Payment capture failed: card declined"]]),
        css='''.table-mono-log { width: min(100%, 560px); border-collapse: collapse; border: 1px solid #262b36; border-radius: 8px; overflow: hidden; background: #0b0e14; color: #d1d5db; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 12px; line-height: 16px; }
.table-mono-log__th { padding: 8px 12px; border-bottom: 1px solid #262b36; color: #8b93a3; font-weight: 500; text-align: left; }
.table-mono-log__td { padding: 6px 12px; white-space: nowrap; }
.table-mono-log__td--info { color: #60a5fa; }
.table-mono-log__td--warn { color: #fbbf24; }
.table-mono-log__td--error { color: #f87171; }
.table-mono-log__row:hover .table-mono-log__td { background: #141821; }''',
        note="A terminal palette that ignores the theme: level colours are tuned for the dark fill (all above 6:1) and the panel has its own border for the light canvas.",
    ),
    dict(
        id="borderless",
        name="Borderless",
        family="Dense",
        tags=["minimal", "no-lines", "files"],
        wide=True,
        html=table("borderless", ["File", ("Size", "num"), "Modified"], [["Q3-report-final.pdf", ("2.4 MB", "num"), "Today, 14:02"], ["brand-assets.zip", ("184 MB", "num"), "Yesterday"], ["onboarding-flow.fig", ("36 MB", "num"), "12 Nov"]]),
        css='''.table-borderless { width: min(100%, 540px); border-collapse: separate; border-spacing: 0 2px; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }
.table-borderless__th { padding: 4px 12px 8px; color: var(--muted, #6b7280); font-size: 12px; font-weight: 500; text-align: left; }
.table-borderless__td { padding: 9px 12px; }
.table-borderless__td:first-child { border-radius: 8px 0 0 8px; font-weight: 500; }
.table-borderless__td:last-child { border-radius: 0 8px 8px 0; color: var(--muted, #6b7280); }
.table-borderless__th--num, .table-borderless__td--num { text-align: right; font-variant-numeric: tabular-nums; }
.table-borderless__row:hover .table-borderless__td { background: var(--bg-2, #f4f5f7); }''',
        note="No rules at all; alignment does the separating and hover paints the whole row. Works when rows are short and columns few, as in a file list.",
    ),
    # ---------------------------------------------------------------- Striped
    dict(
        id="zebra",
        name="Zebra",
        family="Striped",
        tags=["striped", "alternating", "orders"],
        wide=True,
        html=table("zebra", ["Order", ("Items", "num"), ("Total", "num")], [["#10482", ("3", "num"), ("$186.00", "num")], ["#10483", ("1", "num"), ("$42.50", "num")], ["#10484", ("7", "num"), ("$1,012.90", "num")]]),
        css='''.table-zebra { width: min(100%, 540px); border-collapse: collapse; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }
.table-zebra__th { padding: 10px 12px; border-bottom: 2px solid var(--line, #e5e7eb); font-size: 13px; font-weight: 600; text-align: left; }
.table-zebra__td { padding: 10px 12px; }
.table-zebra__row:nth-child(even) .table-zebra__td { background: var(--bg-2, #f4f5f7); }
.table-zebra__th--num, .table-zebra__td--num { text-align: right; font-variant-numeric: tabular-nums; }''',
        note="Stripes help the eye track across wide rows without rules. The stripe is on the row class, so a filtered list keeps alternating when rows are removed.",
    ),
    dict(
        id="dark-glass",
        name="Dark glass",
        family="Striped",
        tags=["dark", "glass", "metrics"],
        wide=True,
        html=table("dark-glass", ["Region", ("Requests", "num"), ("p95 latency", "num")], [["eu-west-1", ("1,284,002", "num"), ("182 ms", "num")], ["us-east-1", ("3,410,775", "num"), ("96 ms", "num")], ["ap-south-1", ("642,118", "num"), ("241 ms", "num")]]),
        css='''.table-dark-glass { width: min(100%, 560px); border-collapse: separate; border-spacing: 0; border: 1px solid rgba(255, 255, 255, .1); border-radius: 12px; overflow: hidden; background: rgba(21, 24, 31, .92); color: #e5e7eb; font-size: 14px; line-height: 20px; backdrop-filter: blur(10px); -webkit-backdrop-filter: blur(10px); box-shadow: 0 16px 40px -20px rgba(0, 0, 0, .6); }
.table-dark-glass__th { padding: 10px 14px; border-bottom: 1px solid rgba(255, 255, 255, .1); color: #aab1bf; font-size: 12px; font-weight: 500; text-align: left; }
.table-dark-glass__td { padding: 10px 14px; }
.table-dark-glass__row:nth-child(even) .table-dark-glass__td { background: rgba(255, 255, 255, .04); }
.table-dark-glass__th--num, .table-dark-glass__td--num { text-align: right; font-variant-numeric: tabular-nums; }
.table-dark-glass__row:hover .table-dark-glass__td { background: rgba(255, 255, 255, .08); }''',
        note="Translucent stripes on a dark panel; the fill is opaque enough (92%) that text stays readable over a busy page even without backdrop-filter.",
    ),
    dict(
        id="brutalist",
        name="Brutalist",
        family="Striped",
        tags=["brutalist", "bold", "tasks"],
        wide=True,
        html=table("brutalist", ["Task", "Owner", "Due"], [["Migrate billing tables", "Amara", "Fri"], ["Review SSO rollout", "Jonas", "Mon"], ["Write release notes", "Priya", "Tue"]]),
        css='''.table-brutalist { width: min(100%, 540px); border-collapse: collapse; border: 3px solid var(--fg, #111318); color: var(--fg, #111318); font-size: 14px; font-weight: 500; line-height: 20px; box-shadow: 6px 6px 0 var(--fg, #111318); }
.table-brutalist__th { padding: 10px 12px; border: 2px solid var(--fg, #111318); background: var(--fg, #111318); color: var(--bg, #fff); font-size: 12px; font-weight: 800; letter-spacing: .06em; text-transform: uppercase; text-align: left; }
.table-brutalist__td { padding: 10px 12px; border: 2px solid var(--fg, #111318); }
.table-brutalist__row:nth-child(even) .table-brutalist__td { background: #ffe14d; color: #111; }''',
        note="Theme-aware ink borders with a hard shadow; the yellow stripe is the one fixed colour and reads at 14:1 on both canvases.",
    ),
    # ---------------------------------------------------------------- Card
    dict(
        id="card-rows",
        name="Card rows",
        family="Card",
        tags=["separated", "spacing", "projects"],
        wide=True,
        html=table("card-rows", ["Project", "Status", "Owner"], [["Billing redesign", "In review", "Amara Okafor"], ["Mobile onboarding", "In progress", "Jonas Lindqvist"], ["Reporting v2", "Planned", "Priya Raman"]]),
        css='''.table-card-rows { width: min(100%, 560px); border-collapse: separate; border-spacing: 0 8px; margin-top: -8px; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }
.table-card-rows__th { padding: 0 14px; color: var(--muted, #6b7280); font-size: 12px; font-weight: 500; text-align: left; }
.table-card-rows__td { padding: 12px 14px; border-top: 1px solid var(--line, #e5e7eb); border-bottom: 1px solid var(--line, #e5e7eb); background: var(--bg, #fff); }
.table-card-rows__td:first-child { border-left: 1px solid var(--line, #e5e7eb); border-radius: 10px 0 0 10px; font-weight: 500; }
.table-card-rows__td:last-child { border-right: 1px solid var(--line, #e5e7eb); border-radius: 0 10px 10px 0; color: var(--muted, #6b7280); }
.table-card-rows__row:hover .table-card-rows__td { background: var(--bg-2, #f4f5f7); }''',
        note="Still a table, so columns align and screen readers get headers, but each row is drawn as its own card via border-spacing and corner radii on the end cells.",
    ),
    dict(
        id="stacked-mobile",
        name="Stacked mobile",
        family="Card",
        tags=["responsive", "stacked", "labels"],
        wide=True,
        html=table("stacked-mobile", ["Invoice", "Customer", "Amount"], [[("INV-2041", "", 'data-label="Invoice"'), ("Northwind Traders", "", 'data-label="Customer"'), ("$1,240.00", "", 'data-label="Amount"')], [("INV-2042", "", 'data-label="Invoice"'), ("Acme Logistics", "", 'data-label="Customer"'), ("$312.50", "", 'data-label="Amount"')]]),
        css='''.table-stacked-mobile { display: block; width: min(100%, 560px); color: var(--fg, #111318); font-size: 14px; line-height: 20px; }
.table-stacked-mobile__head { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; }
.table-stacked-mobile__body { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.table-stacked-mobile__row { display: block; padding: 6px 14px; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg, #fff); }
.table-stacked-mobile__td { display: flex; justify-content: space-between; gap: 12px; padding: 7px 0; border-bottom: 1px solid var(--line, #e5e7eb); }
.table-stacked-mobile__td:last-child { border-bottom: 0; font-weight: 600; font-variant-numeric: tabular-nums; }
.table-stacked-mobile__td::before { content: attr(data-label); color: var(--muted, #6b7280); font-weight: 400; }''',
        note="The narrow-screen pattern drawn open: the header is visually hidden, each row becomes a card and data-label puts the column name back in front of every value. Wrap these rules in a max-width media query in production.",
    ),
    dict(
        id="pricing-compare",
        name="Pricing compare",
        family="Card",
        tags=["comparison", "checks", "plans"],
        wide=True,
        html=table("pricing-compare", ["Feature", ("Starter", "mid"), ("Team", "mid hi")], [["Projects", ("3", "mid"), ("Unlimited", "mid hi")], ["Version history", ("7 days", "mid"), ("90 days", "mid hi")], ["Single sign-on", ("<span class=\"table-pricing-compare__dash\">—</span>", "mid"), (ico("check", 16), "mid hi")]]),
        css='''.table-pricing-compare { width: min(100%, 540px); border-collapse: collapse; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }
.table-pricing-compare__th { padding: 10px 14px; border-bottom: 1px solid var(--line, #e5e7eb); font-size: 13px; font-weight: 600; text-align: left; }
.table-pricing-compare__td { padding: 10px 14px; border-bottom: 1px solid var(--line, #e5e7eb); }
.table-pricing-compare__th--mid, .table-pricing-compare__td--mid { width: 130px; text-align: center; }
.table-pricing-compare__th--hi, .table-pricing-compare__td--hi { background: color-mix(in srgb, var(--accent, #2f62e8) 8%, var(--bg, #fff)); font-weight: 600; }
.table-pricing-compare__th--hi { color: var(--accent, #2f62e8); }
.table-pricing-compare__td--hi svg { vertical-align: -3px; color: var(--accent, #2f62e8); }
.table-pricing-compare__dash { color: var(--muted, #6b7280); }''',
        note="The recommended column is tinted with 8% accent so the whole plan reads as one block. Dashes mark absence; checks get the accent and sit on the text baseline.",
    ),
    # ---------------------------------------------------------------- Selectable
    dict(
        id="checkbox-rows",
        name="Checkbox rows",
        family="Selectable",
        tags=["checkbox", "bulk", "selection"],
        wide=True,
        html=table("checkbox-rows", [('<label class="table-checkbox-rows__check"><input class="table-checkbox-rows__input" type="checkbox" aria-label="Select all rows"></label>', "sel"), "Member", "Role"],
                   [[('<label class="table-checkbox-rows__check"><input class="table-checkbox-rows__input" type="checkbox" aria-label="Select row" checked></label>', "sel"), "Amara Okafor", "Owner"],
                    [('<label class="table-checkbox-rows__check"><input class="table-checkbox-rows__input" type="checkbox" aria-label="Select row"></label>', "sel"), "Jonas Lindqvist", "Editor"],
                    [('<label class="table-checkbox-rows__check"><input class="table-checkbox-rows__input" type="checkbox" aria-label="Select row"></label>', "sel"), "Priya Raman", "Viewer"]]),
        css='''.table-checkbox-rows { width: min(100%, 540px); border-collapse: collapse; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }
.table-checkbox-rows__th { padding: 8px 12px; border-bottom: 1px solid var(--line, #e5e7eb); color: var(--muted, #6b7280); font-size: 12px; font-weight: 500; text-align: left; }
.table-checkbox-rows__td { padding: 10px 12px; border-bottom: 1px solid var(--line, #e5e7eb); }
.table-checkbox-rows__th--sel, .table-checkbox-rows__td--sel { width: 20px; padding-right: 0; }
.table-checkbox-rows__check { display: grid; place-items: center; width: 20px; height: 20px; cursor: pointer; }
.table-checkbox-rows__input { width: 16px; height: 16px; margin: 0; accent-color: var(--accent, #2f62e8); cursor: pointer; }
.table-checkbox-rows__input:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }
.table-checkbox-rows__row:hover .table-checkbox-rows__td { background: var(--bg-2, #f4f5f7); }
.table-checkbox-rows__row:has(.table-checkbox-rows__input:checked) .table-checkbox-rows__td { background: color-mix(in srgb, var(--accent, #2f62e8) 8%, var(--bg, #fff)); }''',
        note="The whole selected row tints via :has(), so the state is visible without looking at the box. Each checkbox has its own aria-label; the header one selects all.",
    ),
    dict(
        id="row-actions",
        name="Row actions",
        family="Selectable",
        tags=["actions", "icon-buttons", "webhooks"],
        wide=True,
        html=table("row-actions", ["Webhook", "Events", ("Actions", "act")],
                   [["Order created", "orders.*", (f'<button class="table-row-actions__btn" type="button" aria-label="Edit Order created">{ico("pencil")}</button><button class="table-row-actions__btn table-row-actions__btn--danger" type="button" aria-label="Delete Order created">{ico("trash")}</button>', "act")],
                    ["Payment failed", "payments.failed", (f'<button class="table-row-actions__btn" type="button" aria-label="Edit Payment failed">{ico("pencil")}</button><button class="table-row-actions__btn table-row-actions__btn--danger" type="button" aria-label="Delete Payment failed">{ico("trash")}</button>', "act")],
                    ["Refund issued", "refunds.*", (f'<button class="table-row-actions__btn" type="button" aria-label="Edit Refund issued">{ico("pencil")}</button><button class="table-row-actions__btn table-row-actions__btn--danger" type="button" aria-label="Delete Refund issued">{ico("trash")}</button>', "act")]]),
        css='''.table-row-actions { width: min(100%, 560px); border-collapse: collapse; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }
.table-row-actions__th { padding: 8px 12px; border-bottom: 1px solid var(--line, #e5e7eb); color: var(--muted, #6b7280); font-size: 12px; font-weight: 500; text-align: left; }
.table-row-actions__td { padding: 8px 12px; border-bottom: 1px solid var(--line, #e5e7eb); }
.table-row-actions__td:nth-child(2) { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 13px; color: var(--muted, #6b7280); }
.table-row-actions__th--act, .table-row-actions__td--act { width: 72px; text-align: right; white-space: nowrap; }
.table-row-actions__btn { display: inline-grid; place-items: center; width: 30px; height: 30px; margin-left: 2px; border: 0; border-radius: 6px; background: transparent; color: var(--muted, #6b7280); cursor: pointer; transition: background-color .15s, color .15s; }
.table-row-actions__btn:hover { background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); }
.table-row-actions__btn--danger:hover { background: #fee2e2; color: #b91c1c; }
.table-row-actions__btn:active { background: var(--line, #e5e7eb); }
.table-row-actions__btn:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 1px; }''',
        note="Actions are always visible, not hover-only, so keyboard and touch users can reach them. Each label names the row (“Delete Order created”) rather than a bare “Delete”.",
    ),
    dict(
        id="sortable-header",
        name="Sortable header",
        family="Selectable",
        tags=["sort", "aria-sort", "customers"],
        wide=True,
        html=table("sortable-header",
                   [(f'<button class="table-sortable-header__sort" type="button">Customer{ico("up")}</button>', "sorted", 'aria-sort="ascending"'), ('<button class="table-sortable-header__sort" type="button">Plan</button>', ""), (f'<button class="table-sortable-header__sort" type="button">MRR</button>', "num")],
                   [["Acme Logistics", "Team", ("$2,400", "num")], ["Bluebird Studio", "Starter", ("$290", "num")], ["Northwind Traders", "Enterprise", ("$9,800", "num")]]),
        css='''.table-sortable-header { width: min(100%, 560px); border-collapse: collapse; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }
.table-sortable-header__th { padding: 4px 6px; border-bottom: 1px solid var(--line, #e5e7eb); text-align: left; }
.table-sortable-header__sort { display: inline-flex; align-items: center; gap: 4px; height: 28px; padding: 0 6px; border: 0; border-radius: 6px; background: transparent; color: var(--muted, #6b7280); font: inherit; font-size: 12px; font-weight: 500; cursor: pointer; transition: background-color .15s, color .15s; }
.table-sortable-header__sort:hover { background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); }
.table-sortable-header__th--sorted .table-sortable-header__sort { color: var(--fg, #111318); font-weight: 600; }
.table-sortable-header__sort:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 1px; }
.table-sortable-header__td { padding: 10px 12px; border-bottom: 1px solid var(--line, #e5e7eb); }
.table-sortable-header__th--num, .table-sortable-header__td--num { text-align: right; font-variant-numeric: tabular-nums; }''',
        note="aria-sort lives on the th, the click target is a real button inside it. Only the sorted column shows a chevron; the others reveal theirs on hover in a live build.",
    ),
    # ---------------------------------------------------------------- Data
    dict(
        id="numeric-total",
        name="Numeric total",
        family="Data",
        tags=["numbers", "total", "tfoot"],
        wide=True,
        html=table("numeric-total", ["Item", ("Qty", "num"), ("Amount", "num")], [["Team seats (annual)", ("4", "num"), ("$4,980.00", "num")], ["Extra storage, 1 TB", ("1", "num"), ("$1,240.00", "num")], ["Priority support", ("1", "num"), ("$312.50", "num")]], foot=[("Total", "", 'colspan="2"'), ("$6,532.50", "num")]),
        css='''.table-numeric-total { width: min(100%, 540px); border-collapse: collapse; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }
.table-numeric-total__th { padding: 8px 12px; border-bottom: 1px solid var(--line, #e5e7eb); color: var(--muted, #6b7280); font-size: 12px; font-weight: 500; text-align: left; }
.table-numeric-total__td { padding: 10px 12px; border-bottom: 1px solid var(--line, #e5e7eb); }
.table-numeric-total__th--num, .table-numeric-total__td--num { text-align: right; font-variant-numeric: tabular-nums; }
.table-numeric-total__frow .table-numeric-total__td { padding-top: 12px; border-bottom: 0; border-top: 2px solid var(--fg, #111318); font-weight: 600; }''',
        note="Numbers right-aligned with tabular figures so every digit column lines up; the total sits in tfoot under a heavier rule, which is also where a screen reader expects it.",
    ),
    dict(
        id="status-pills",
        hero=True,
        name="Status pills",
        family="Data",
        tags=["status", "badges", "invoices"],
        wide=True,
        html=table("status-pills", ["Invoice", "Due", "Status"], [["INV-2041", "12 Nov 2026", '<span class="table-status-pills__pill table-status-pills__pill--paid">Paid</span>'], ["INV-2042", "28 Nov 2026", '<span class="table-status-pills__pill table-status-pills__pill--overdue">Overdue</span>'], ["INV-2043", "15 Dec 2026", '<span class="table-status-pills__pill table-status-pills__pill--pending">Pending</span>']]),
        css='''.table-status-pills { width: min(100%, 540px); border-collapse: collapse; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }
.table-status-pills__th { padding: 8px 12px; border-bottom: 1px solid var(--line, #e5e7eb); color: var(--muted, #6b7280); font-size: 12px; font-weight: 500; text-align: left; }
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
        family="Data",
        tags=["people", "initials", "members"],
        wide=True,
        html=table("avatar-names", ["Member", "Role", "Last active"], [['<span class="table-avatar-names__person"><span class="table-avatar-names__avatar" aria-hidden="true">AO</span>Amara Okafor</span>', "Owner", "2 min ago"], ['<span class="table-avatar-names__person"><span class="table-avatar-names__avatar table-avatar-names__avatar--b" aria-hidden="true">JL</span>Jonas Lindqvist</span>', "Editor", "Yesterday"], ['<span class="table-avatar-names__person"><span class="table-avatar-names__avatar table-avatar-names__avatar--c" aria-hidden="true">PR</span>Priya Raman</span>', "Viewer", "3 days ago"]]),
        css='''.table-avatar-names { width: min(100%, 560px); border-collapse: collapse; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }
.table-avatar-names__th { padding: 8px 12px; border-bottom: 1px solid var(--line, #e5e7eb); color: var(--muted, #6b7280); font-size: 12px; font-weight: 500; text-align: left; }
.table-avatar-names__td { padding: 8px 12px; border-bottom: 1px solid var(--line, #e5e7eb); }
.table-avatar-names__person { display: flex; align-items: center; gap: 10px; font-weight: 500; }
.table-avatar-names__td:last-child { color: var(--muted, #6b7280); }
.table-avatar-names__avatar { display: grid; place-items: center; width: 28px; height: 28px; border-radius: 50%; background: #e0e7ff; color: #3730a3; font-size: 11px; font-weight: 700; letter-spacing: .02em; }
.table-avatar-names__avatar--b { background: #dcfce7; color: #166534; }
.table-avatar-names__avatar--c { background: #fef3c7; color: #92400e; }''',
        note="Initials are aria-hidden because the name follows them. The name cell wraps a flex span so avatar and text centre on one line; three tints are enough to tell rows apart.",
    ),
    dict(
        id="progress-bars",
        name="Progress bars",
        family="Data",
        tags=["progress", "campaigns", "inline"],
        wide=True,
        html=table("progress-bars", ["Campaign", ("Sent", "num"), "Progress"],
                   [["Spring launch", ("12,400", "num"), '<span class="table-progress-bars__meter"><span class="table-progress-bars__track" role="progressbar" aria-label="Spring launch progress" aria-valuenow="68" aria-valuemin="0" aria-valuemax="100"><span class="table-progress-bars__fill"></span></span><span class="table-progress-bars__pct">68%</span></span>'],
                    ["Renewal reminders", ("8,210", "num"), '<span class="table-progress-bars__meter"><span class="table-progress-bars__track" role="progressbar" aria-label="Renewal reminders progress" aria-valuenow="100" aria-valuemin="0" aria-valuemax="100"><span class="table-progress-bars__fill table-progress-bars__fill--full"></span></span><span class="table-progress-bars__pct">100%</span></span>'],
                    ["Beta invites", ("1,050", "num"), '<span class="table-progress-bars__meter"><span class="table-progress-bars__track" role="progressbar" aria-label="Beta invites progress" aria-valuenow="24" aria-valuemin="0" aria-valuemax="100"><span class="table-progress-bars__fill table-progress-bars__fill--low"></span></span><span class="table-progress-bars__pct">24%</span></span>']]),
        css='''.table-progress-bars { width: min(100%, 560px); border-collapse: collapse; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }
.table-progress-bars__th { padding: 8px 12px; border-bottom: 1px solid var(--line, #e5e7eb); color: var(--muted, #6b7280); font-size: 12px; font-weight: 500; text-align: left; }
.table-progress-bars__td { padding: 10px 12px; border-bottom: 1px solid var(--line, #e5e7eb); }
.table-progress-bars__th--num, .table-progress-bars__td--num { text-align: right; font-variant-numeric: tabular-nums; }
.table-progress-bars__td:last-child { width: 200px; }
.table-progress-bars__meter { display: flex; align-items: center; gap: 10px; }
.table-progress-bars__track { flex: 1; height: 6px; border-radius: 3px; background: var(--bg-2, #f4f5f7); overflow: hidden; }
.table-progress-bars__fill { display: block; width: 68%; height: 100%; border-radius: inherit; background: var(--accent, #2f62e8); }
.table-progress-bars__fill--full { width: 100%; background: #16a34a; }
.table-progress-bars__fill--low { width: 24%; }
.table-progress-bars__pct { width: 36px; font-size: 12px; font-weight: 500; text-align: right; font-variant-numeric: tabular-nums; color: var(--muted, #6b7280); }''',
        note="Each bar carries role=progressbar with its value, and the percentage is printed beside it so the number is readable without hovering. Set width and aria-valuenow together.",
    ),
]
