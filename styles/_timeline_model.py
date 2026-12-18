"""Activity timelines, covered end to end: one anatomy, seven looks, relative or clock time, three sizes, every
state and the edge cases audit trails hit. Rendered by render() here and, in the browser, by
src/assets/js/render-timeline.js (a line-for-line port; tools/check.py compares the two).

Anatomy:  <section class="tl-{look}[ --s|--l]" aria-labelledby="{uid}-title" [aria-busy] [lang] [dir]>
            <div __head>
              <h2 __title id>Activity</h2>
              [<fieldset __filter><legend __legend>Show</legend><label __chip><input __radio type="radio">All</label>…</fieldset>]
            </div>
            <p __status role="status">Showing changes only (14)</p>
            <ol __days>
              <li __day>
                <h3 __date><time datetime="2026-12-11">Today</time></h3>
                <ol __list>
                  <li __entry __entry--comment|change|system|file|create|restricted id>
                    <span __icon aria-hidden="true">svg</span>
                    <div __body><p __line>{actor} changed {field} from {old} to {new}</p>[__comment][__file]</div>
                    <a __when __when--link href="#id"><time datetime title>3 h ago</time> <span __exact>11 Dec 2026, 11:05 CET</span></a>
                    [<details __run><summary __more>Show 8 more updates</summary><ol __sub>…entries…</ol></details>]
                  </li>
                </ol>
              </li>
            </ol>
            [<button __button __button--load>Load earlier activity</button> | __error--more | __note--end]
          </section>
Newest first. Each event is one sentence built from one translatable template, so word order can change per
language. The icon is decoration: the verb says what happened. No JavaScript: the product's own code reloads
the list when the filter changes and fetches the previous page for Load earlier.
"""
import html as _h
import re as _re

SVG = '<svg{cls} aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {
    "comment": '<path d="M20 12a8 8 0 0 1-11.5 7.2L4 20l.8-4.5A8 8 0 1 1 20 12z"/>',
    "change": '<path d="M4 20h4L19 9l-4-4L4 16z"/><path d="m13 7 4 4"/>',
    "system": '<path d="M13 3 5 13h6l-1 8 8-10h-6z"/>',
    "file": '<path d="m20 11-8 8a5 5 0 0 1-7-7l8-8a3.5 3.5 0 0 1 5 5l-8 8a2 2 0 0 1-3-3l7-7"/>',
    "create": '<path d="M12 5v14M5 12h14"/>',
    "restricted": '<rect x="5" y="11" width="14" height="9" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>',
    "doc": '<path d="M14 3H6v18h12V7z"/><path d="M14 3v4h4"/>',
    "alert": '<circle cx="12" cy="12" r="9"/><path d="M12 8v5M12 16h.01"/>',
    "chevron": '<path d="m9 6 6 6-6 6"/>',
}


def icon(name, size=14, cls="", width=2):
    return SVG.format(cls=f' class="{cls}"' if cls else "", s=size, w=width, p=ICONS[name])


# ------------------------------------------------------------------ looks (the skin over the anatomy)
# geo: icon box size, icon radius (px; 999 for round), rail thickness (0: no rail).
# rules: the look's own CSS, with {c} for its class.
LOOKS = [
    dict(id="rail", name="Rail", family="Rail", geo=(28, 999, 2), rules=[
        ".{c}__icon { background: var(--bg-2, #f4f5f7); box-shadow: 0 0 0 4px var(--_surface); }",
        ".{c}__entry--system .{c}__icon { background: var(--_surface); box-shadow: inset 0 0 0 1px var(--muted, #666e7b), 0 0 0 4px var(--_surface); }"],
     note="The reference feed: round icons on a 2px rail, the sentence beside each and the time at the end. Automations get an outlined icon, people a filled one."),
    dict(id="compact", name="Compact", family="Rail", geo=(16, 0, 1), rules=[
        ".{c} { --_gap: 10px; --_pt: 4px; --_pb: 8px; font-size: calc(13px * var(--_fk)); }",
        ".{c}__title { font-size: calc(14px * var(--_fk)); line-height: 20px; }",
        ".{c}__icon { background: var(--_surface); color: var(--muted, #666e7b); }",
        ".{c}__comment { padding: 0; padding-inline-start: 10px; border-inline-start: 2px solid var(--line, #e5e7eb); border-radius: 0; background: none; }",
        ".{c}__chip { min-height: 24px; padding-inline: calc(8px * var(--_k)); font-size: calc(12px * var(--_fk)); }"],
     note="Bare 16px icons on a hairline and tighter rows: for the activity column beside a record, 320 to 400px wide."),
    dict(id="tinted", name="Tinted", family="Rail", geo=(32, 8, 0), rules=[
        ".{c}__icon { --_t: var(--muted, #666e7b); background: color-mix(in srgb, var(--_t) 14%, var(--bg, #ffffff)); color: var(--_t); }",
        ".{c}__entry--comment .{c}__icon { --_t: var(--accent, #2f62e8); }",
        ".{c}__entry--change .{c}__icon { --_t: var(--warning, #b54708); }",
        ".{c}__entry--file .{c}__icon, .{c}__entry--create .{c}__icon { --_t: var(--success, #067647); }",
        ".{c}__entry--system .{c}__icon { background: none; box-shadow: inset 0 0 0 1px var(--muted, #666e7b); }",
        ".{c}__comment { background: color-mix(in srgb, var(--accent, #2f62e8) 7%, var(--bg, #ffffff)); }"],
     note="Each event type has its own tinted tile as well as its icon and verb, so a busy feed sorts itself at a glance. Colour is the second cue, never the only one."),
    dict(id="cards", name="Cards", family="Feed", geo=(28, 999, 2), rules=[
        ".{c} { --_gap: 20px; --_pt: 12px; --_pb: 20px; isolation: isolate; }",
        ".{c}__entry { padding-inline-end: 12px; }",
        ".{c}__entry::after { content: \"\"; position: absolute; z-index: -1; inset-block: 0 8px; inset-inline: calc(var(--_m) * var(--_k) + 8px) 0; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--_surface); }",
        ".{c}__sub > .{c}__entry::after { display: none; }",
        ".{c}__icon { background: var(--bg-2, #f4f5f7); }",
        ".{c}__comment { margin-block-start: 8px; padding: 0; border-radius: 0; background: none; }"],
     note="Every event in its own card on a rail, so comments read as messages rather than log lines. For records where people talk more than fields change."),
    dict(id="ledger", name="Ledger", family="Ledger", geo=(20, 4, 0), rules=[
        ".{c} { --_tc: 84px; --_pt: 8px; --_pb: 8px; }",
        ".{c}__entry { padding-inline-start: 0; border-block-end: 1px solid var(--line, #e5e7eb); }",
        ".{c}__icon { position: static; order: -1; align-self: start; margin-block-start: 0; color: var(--muted, #666e7b); }",
        ".{c}__when { order: -2; flex: 0 0 var(--_tc); white-space: normal; }",
        ".{c}__run, .{c}__note--end { margin-inline-start: calc(var(--_tc) + 24px + var(--_m) * var(--_k)); padding-inline-start: 0; }",
        ".{c}__date { padding-inline: 8px; background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); }",
        ".{c}__comment { padding: 0; padding-inline-start: 10px; border-inline-start: 2px solid var(--line, #e5e7eb); border-radius: 0; background: none; }"],
     note="Time first in its own column, small icons and a rule under every row: an audit log people scan by time. For compliance reviews and admin screens."),
    dict(id="split", name="Split", family="Ledger", geo=(24, 999, 2), rules=[
        ".{c}__day { display: flex; flex-wrap: wrap; align-items: flex-start; column-gap: 16px; }",
        ".{c}__date { flex: 0 0 7.5em; color: var(--fg, #111318); font-size: calc(13px * var(--_fk)); line-height: 20px; }",
        ".{c}__list { flex: 1 1 22em; min-width: 0; }",
        ".{c}__day + .{c}__day { margin-block-start: calc(16px * var(--_k)); padding-block-start: calc(12px * var(--_k)); border-block-start: 1px solid var(--line, #e5e7eb); }",
        ".{c}__icon { background: var(--bg-2, #f4f5f7); box-shadow: 0 0 0 3px var(--_surface); }"],
     note="Day headings in their own sticky column beside the events, so the date never scrolls out of sight on wide screens. Below about 420px the heading goes back on top."),
    dict(id="brutalist", name="Brutalist", family="Playful", geo=(30, 0, 2), rules=[
        '.{c} { font-family: ui-monospace, "SF Mono", Menlo, monospace; }',
        ".{c}__icon { border: 2px solid var(--fg, #111318); background: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); color: var(--fg, #111318); box-shadow: 2px 2px 0 var(--fg, #111318); }",
        ".{c}__entry--system .{c}__icon { background: #ffd23f; color: #111111; }",
        ".{c}__list > .{c}__entry:not(:last-child)::before { background: var(--fg, #111318); }",
        ".{c}__date { text-transform: uppercase; letter-spacing: .08em; color: var(--fg, #111318); }",
        ".{c}__comment, .{c}__file, .{c}__button, .{c}__chip, .{c}__tag { border: 2px solid var(--fg, #111318); border-radius: 0; }",
        ".{c}__chip:has(:checked) { border-color: var(--fg, #111318); background: #ffd23f; color: #111; }",
        ".{c}__button { box-shadow: 3px 3px 0 var(--fg, #111318); }",
        ".{c}__button:active { box-shadow: 1px 1px 0 var(--fg, #111318); transform: translate(2px, 2px); }"],
     note="Square cream icons with a hard shadow, a heavy rail and a yellow automation tile. Lines follow the theme's ink, so it holds on light and dark."),
]
FAMILIES = ["Rail", "Feed", "Ledger", "Playful"]


def look_css(L):
    c = f"tl-{L['id']}"
    mk, r, line = L["geo"]
    E = f".{c}__entry"
    M = "var(--_m) * var(--_k)"
    ring = "outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px;"
    lines = [
        f".{c} {{ --_m: {mk}px; --_k: var(--density, 1); --_fk: 1; --_gap: 12px; --_pt: 6px; --_pb: 12px; --_surface: var(--bg, #ffffff); box-sizing: border-box; width: 100%; max-width: 640px; color: var(--fg, #111318); font-size: calc(14px * var(--_fk)); line-height: 20px; }}",
        f".{c}__head {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: calc(8px * var(--_k)) 16px; margin-block-end: calc(12px * var(--_k)); }}",
        f".{c}__title {{ margin: 0; font-size: calc(16px * var(--_fk)); font-weight: 600; line-height: 24px; }}",
        f".{c}__filter {{ display: flex; flex-wrap: wrap; align-items: center; gap: 4px; min-inline-size: 0; margin: 0; padding: 0; border: 0; }}",
        f".{c}__legend {{ float: inline-start; margin-inline-end: 4px; padding: 0; color: var(--muted, #666e7b); font-size: calc(12px * var(--_fk)); }}",
        f".{c}__chip {{ position: relative; display: inline-flex; align-items: center; box-sizing: border-box; min-height: max(24px, calc(28px * var(--_k))); padding-inline: calc(10px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 999px; color: var(--muted, #666e7b); font-size: calc(13px * var(--_fk)); font-weight: 500; white-space: nowrap; cursor: pointer; transition: background-color .15s, color .15s; }}",
        f".{c}__radio {{ position: absolute; inset: 0; width: 100%; height: 100%; margin: 0; opacity: 0; cursor: inherit; }}",
        f".{c}__chip:hover {{ border-color: var(--muted, #666e7b); color: var(--fg, #111318); }}",
        f".{c}__chip:active {{ transform: translateY(1px); }}",
        f".{c}__chip:has(:checked) {{ border-color: var(--fg, #111318); background: var(--fg, #111318); color: var(--bg, #ffffff); }}",
        f".{c}__chip:has(:focus-visible) {{ {ring} }}",
        f".{c}__status {{ margin: 0 0 calc(8px * var(--_k)); color: var(--muted, #666e7b); font-size: calc(12px * var(--_fk)); font-weight: 500; }}",
        f".{c}__status:empty {{ margin: 0; }}",  # stays in the page (empty), so screen readers announce what is written into it
        f".{c}__days, .{c}__list, .{c}__sub, .{c}__line {{ margin: 0; padding: 0; list-style: none; }}",
        f".{c}__day + .{c}__day {{ margin-block-start: calc(8px * var(--_k)); }}",
        # the day heading sticks while its own day scrolls past, then gives way to the next one
        f".{c}__date {{ position: sticky; top: 0; z-index: 2; margin: 0; padding-block: calc(6px * var(--_k)); background: var(--_surface); color: var(--muted, #666e7b); font-size: calc(12px * var(--_fk)); font-weight: 600; letter-spacing: .02em; line-height: 16px; }}",
        # the icon hangs in its own column; the sentence and the time share a row that wraps on narrow panels
        f"{E} {{ position: relative; display: flex; flex-wrap: wrap; align-items: baseline; column-gap: 12px; padding-block: calc(var(--_pt) * var(--_k)) calc(var(--_pb) * var(--_k)); padding-inline-start: calc({M} + var(--_gap)); }}",
        f".{c}__icon {{ position: absolute; inset-inline-start: 0; top: calc(var(--_pt) * var(--_k)); z-index: 1; display: grid; place-items: center; box-sizing: border-box; width: calc({M}); height: calc({M}); border-radius: {r}px; color: var(--fg, #111318); }}",
        f".{c}__list > {E}:not(:last-child)::before {{ content: \"\"; position: absolute; top: calc(var(--_pt) * var(--_k) + {M}); bottom: calc(var(--_pt) * var(--_k) * -1); inset-inline-start: calc({M} / 2 - {line / 2}px); width: {line}px; background: var(--line, #e5e7eb); }}",
        f".{c}__body {{ flex: 1 1 16em; min-width: 0; padding-block-start: max(0px, ({M} - 20px) / 2); overflow-wrap: anywhere; }}",
        f".{c}__actor, .{c}__value {{ font-weight: 600; }}",
        f".{c}__tag {{ display: inline-block; padding-inline: 5px; border: 1px solid var(--line, #e5e7eb); border-radius: 4px; color: var(--muted, #666e7b); font-size: calc(11px * var(--_fk)); font-weight: 600; line-height: 16px; vertical-align: 1px; white-space: nowrap; }}",
        f".{c}__field, .{c}__filename {{ min-width: 0; font-weight: 500; }}",
        f".{c}__value--old {{ font-weight: 500; text-decoration: line-through; text-decoration-color: var(--muted, #666e7b); }}",
        f".{c}__value--empty {{ color: var(--muted, #666e7b); font-style: italic; font-weight: 400; }}",
        f".{c}__comment {{ max-width: 68ch; margin: 6px 0 0; padding: calc(8px * var(--_k)) calc(12px * var(--_k)); border-radius: 8px; background: var(--bg-2, #f4f5f7); }}",
        f".{c}__file {{ display: inline-flex; align-items: center; gap: 8px; box-sizing: border-box; max-width: 100%; min-height: calc(32px * var(--_k)); margin-block-start: 6px; padding-inline: 10px; border: 1px solid var(--line, #e5e7eb); border-radius: 6px; color: var(--fg, #111318); text-decoration: none; }}",
        f".{c}__file:hover .{c}__filename {{ text-decoration: underline; text-underline-offset: 2px; }}",
        f".{c}__file:focus-visible {{ {ring} }}",
        f".{c}__meta {{ color: var(--muted, #666e7b); font-size: calc(12px * var(--_fk)); white-space: nowrap; }}",
        # the time: relative, with the exact time in title, read by screen readers and shown on focus
        f".{c}__when {{ flex: 0 0 auto; color: var(--muted, #666e7b); font-size: calc(12px * var(--_fk)); font-variant-numeric: tabular-nums; white-space: nowrap; }}",
        f".{c}__when--link {{ display: inline-block; min-height: 24px; border-radius: 4px; text-decoration: none; }}",
        f".{c}__when--link:hover {{ color: var(--fg, #111318); text-decoration: underline; text-underline-offset: 2px; }}",
        f".{c}__when--link:active {{ color: var(--fg-hover, #2a2d36); }}",
        f".{c}__when--link:focus-visible {{ {ring} color: var(--fg, #111318); }}",
        f".{c}__exact {{ position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }}",
        f".{c}__when--link:focus-visible .{c}__exact {{ position: static; display: block; width: auto; height: auto; clip-path: none; white-space: normal; }}",
        # a run of similar updates, folded into one entry
        f".{c}__run {{ flex: 1 1 100%; margin-block-start: 2px; }}",
        f".{c}__more {{ display: inline-flex; align-items: center; gap: 6px; min-height: 24px; padding-inline: 2px 6px; border-radius: 4px; color: var(--accent, #2f62e8); font-size: calc(13px * var(--_fk)); font-weight: 500; list-style: none; cursor: pointer; }}",
        f".{c}__more::-webkit-details-marker {{ display: none; }}",
        f".{c}__more:hover {{ text-decoration: underline; text-underline-offset: 2px; }}",
        f".{c}__more:focus-visible {{ {ring} }}",
        f".{c}__more svg {{ flex: none; transition: transform .15s; }}",
        f".{c}:dir(rtl) .{c}__more svg {{ transform: scaleX(-1); }}",
        f".{c}__run[open] > .{c}__more svg {{ transform: rotate(90deg); }}",
        f".{c}__sub > {E} {{ --_m: 20px; --_pt: 4px; --_pb: 4px; }}",
        # load earlier, errors, the end of the history, empty and loading
        f".{c}__button {{ display: inline-flex; align-items: center; justify-content: center; gap: 8px; box-sizing: border-box; min-height: calc(36px * var(--_k)); padding-inline: calc(14px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 6px; background: var(--bg, #ffffff); color: var(--fg, #111318); font: inherit; font-size: calc(13px * var(--_fk)); font-weight: 500; cursor: pointer; transition: background-color .15s; }}",
        f".{c}__button:hover:not([aria-disabled=\"true\"]) {{ background: var(--bg-2, #f4f5f7); }}",
        f".{c}__button:active {{ transform: translateY(1px); }}",
        f".{c}__button:focus-visible {{ {ring} }}",
        f".{c}__button[aria-disabled=\"true\"] {{ color: var(--muted, #666e7b); cursor: progress; transform: none; }}",
        f".{c}__days + * {{ margin-block-start: calc(8px * var(--_k)); }}",
        f".{c}__button--load {{ width: 100%; }}",
        f".{c}__note {{ margin: 0; color: var(--muted, #666e7b); font-size: calc(13px * var(--_fk)); }}",
        f".{c}__note--end {{ padding-block: calc(8px * var(--_k)); padding-inline-start: calc({M} + var(--_gap)); }}",
        f".{c}__empty {{ display: grid; justify-items: start; gap: 12px; padding: calc(24px * var(--_k)) calc(16px * var(--_k)); border: 1px dashed var(--line, #e5e7eb); border-radius: 8px; }}",
        f".{c}__error {{ display: flex; flex-wrap: wrap; align-items: center; gap: 8px 12px; padding: calc(12px * var(--_k)); border: 1px solid var(--danger, #b42318); border-inline-start-width: 4px; border-radius: 8px; color: var(--danger, #b42318); }}",
        f".{c}__error > svg, .{c}__file > svg {{ flex: none; }}",
        f".{c}__error .{c}__note {{ flex: 1 1 14em; color: var(--fg, #111318); }}",
        f".{c}__skeleton {{ display: grid; gap: calc(16px * var(--_k)); padding-block: 8px; }}",
        f".{c}__bone {{ position: relative; display: block; height: calc({M}); padding-inline-start: calc({M} + var(--_gap)); }}",
        f".{c}__bone::before {{ content: \"\"; position: absolute; inset-inline-start: 0; top: 0; width: calc({M}); height: 100%; border-radius: {r}px; background: var(--line, #e5e7eb); }}",
        f".{c}__bone::after {{ content: \"\"; display: block; width: 64%; height: 10px; margin-block-start: calc(({M} - 10px) / 2); border-radius: 4px; background: var(--line, #e5e7eb); animation: {c}-pulse 1.4s ease-in-out infinite alternate; }}",
        f"@keyframes {c}-pulse {{ to {{ opacity: .4; }} }}",
        f".{c}__spinner {{ box-sizing: border-box; width: 14px; height: 14px; border: 2px solid currentColor; border-inline-end-color: transparent; border-radius: 50%; animation: {c}-spin .7s linear infinite; }}",
        f"@keyframes {c}-spin {{ to {{ transform: rotate(1turn); }} }}",
        f".{c}--s {{ --_k: calc(.85 * var(--density, 1)); --_fk: .93; }}",
        f".{c}--l {{ --_k: calc(1.15 * var(--density, 1)); --_fk: 1.07; }}",
        f".{c}--l :is(.{c}__chip, .{c}__button, .{c}__file) {{ min-height: 44px; }}",
    ]
    lines += [x.replace("{c}", c) for x in L["rules"]]
    if not line:
        lines.append(f".{c}__list > {E}::before {{ display: none; }}")
    lines += [
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__bone::after {{ animation: none; }} .{c}__spinner {{ animation-duration: 2s; }} :is(.{c}__chip, .{c}__button):active {{ transform: none; }} .{c}__more svg {{ transition: none; }} }}",
        f"@media (forced-colors: active) {{ .{c}__icon {{ border: 1px solid CanvasText; }} .{c}__list > {E}::before {{ background: CanvasText; }} :is(.{c}__chip, .{c}__button, .{c}__file, .{c}__error, .{c}__tag) {{ border-color: CanvasText; }} .{c}__chip:has(:checked) {{ background: Highlight; color: HighlightText; forced-color-adjust: none; }} .{c} :is(.{c}__when--link, .{c}__more, .{c}__button, .{c}__file):focus-visible, .{c}__chip:has(:focus-visible) {{ outline-color: Highlight; }} .{c}__bone::before, .{c}__bone::after {{ background: GrayText; }} }}",
    ]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model
def _t(L, day, clock, rel=None):
    """When an event happened: the datetime, the clock time, the relative time and the exact time with its zone."""
    iso, _label, date = L["days"][day]
    return dict(iso=f"{iso}T{clock}+01:00", clock=clock, rel=rel or clock, exact=L["exact"].replace("{d}", date).replace("{t}", clock))


RUN = ((2, "12", "16"), (3, "8", "10"), (4, "30", "24"), (5, "5", "6"), (6, "60", "72"), (7, "20", "25"), (8, "9", "12"), (9, "40", "36"))


def _days(L, restricted=False):
    """Purchase order PO-20417 for Northwind Traders, newest first, in one language."""
    P, M = L["people"]
    run = [dict(id=f"e5-{n}", type="system", actor=L["sync"], system=True, field=L["qty"].replace("{n}", str(n)), old=a, new=b, **_t(L, 1, "17:15"))
           for n, a, b in RUN]
    today = [dict(id="e1", type="comment", actor=M, text=L["comment"], **_t(L, 0, "14:32", L["rel"][0])),
             dict(id="e2", type="change", actor=P, field=L["status"], old=L["draft"], new=L["approved"], **_t(L, 0, "11:05", L["rel"][1])),
             dict(id="e3", type="system", actor=L["credit"], system=True, field=L["cstatus"], old=L["pending"], new=L["passed"], **_t(L, 0, "10:58", L["rel"][2])),
             dict(id="e4", type="file", actor=M, file=L["file"], meta=L["meta"], **_t(L, 0, "09:40", L["rel"][3]))]
    yesterday = [dict(id="e5", type="system", actor=L["sync"], system=True, field=L["qty"].replace("{n}", "1"), old="40", new="48", run=run, **_t(L, 1, "17:15")),
                 dict(id="e8", type="change", actor=M, field=L["delivery"], old=L["dates"][0], new=L["dates"][1], **_t(L, 1, "15:02"))]
    if restricted:
        yesterday.append(dict(id="e9", type="restricted", actor=P, **_t(L, 1, "12:47")))
    older = [dict(id="e6", type="change", actor=P, field=L["supplier"], new=L["acme"], **_t(L, 2, "16:31")),
             dict(id="e7", type="create", actor=P, **_t(L, 2, "16:20"))]
    return [dict(iso=L["days"][i][0], label=L["days"][i][1], events=ev) for i, ev in enumerate((today, yesterday, older))]


EN = dict(
    people=("Priya Nair", "Marcus Lee"), credit="Credit check", sync="Inventory sync",
    status="Status", draft="Draft", approved="Approved", cstatus="Credit status", pending="Pending", passed="Passed",
    supplier="Supplier", acme="Acme Logistics", qty="Quantity, line {n}", delivery="Delivery date", dates=("18 Dec 2026", "22 Dec 2026"),
    comment="Northwind confirmed the delivery window. They want the pallets split across two docks, so I've asked Acme Logistics to quote for a second truck before we release this.",
    file="Northwind-delivery-schedule.pdf", meta="PDF, 240 KB",
    days=(("2026-12-11", "Today", "11 Dec 2026"), ("2026-12-10", "Yesterday", "10 Dec 2026"), ("2026-12-08", "Tuesday 8 December", "8 Dec 2026")),
    rel=("12 min ago", "3 h ago", "3 h ago", "5 h ago"), exact="{d}, {t} CET",
)
LONG = dict(EN,
    people=("Priya Nair-Venkataraman", "Marcus Lee-Fitzgerald"), credit="Credit check for orders over €25,000", sync="Inventory sync from the Rotterdam warehouse",
    status="Approval status", draft="Draft, waiting for procurement review", approved="Approved with conditions: legal review of the indemnity clause",
    cstatus="Credit status for Northwind Traders", delivery="Requested delivery date at the customer's dock",
    comment=("Northwind confirmed the delivery window for the week of 18 January. They want the 48 pallets split across docks 3 and 7 because the "
             "cold-store dock is being refitted, so I've asked Acme Logistics to quote for a second truck before we release this. If the quote comes "
             "in over €1,200 we should go back to Northwind about sharing the cost, since the split is their request."),
    file="Northwind-Traders_delivery-schedule_Q1-2027_two-dock-split_revised-final-v3.pdf", meta="PDF, 1.8 MB",
)
DE = dict(
    people=("Priya Nair", "Marcus Lee"), credit="Bonitätsprüfung", sync="Bestandsabgleich",
    status="Status", draft="Entwurf", approved="Genehmigt", cstatus="Bonitätsstatus", pending="Ausstehend", passed="Bestanden",
    supplier="Lieferant", acme="Acme Logistics", qty="Menge, Position {n}", delivery="Liefertermin", dates=("18.12.2026", "22.12.2026"),
    comment=("Northwind hat das Lieferfenster bestätigt. Die Paletten sollen auf zwei Rampen verteilt werden, deshalb habe ich bei Acme Logistics "
             "ein Angebot für einen zweiten Lkw angefragt, bevor wir die Bestellung freigeben."),
    file="Northwind-Lieferplan.pdf", meta="PDF, 240 KB",
    days=(("2026-12-11", "Heute", "11.12.2026"), ("2026-12-10", "Gestern", "10.12.2026"), ("2026-12-08", "Dienstag, 8. Dezember", "08.12.2026")),
    rel=("vor 12 Min.", "vor 3 Std.", "vor 3 Std.", "vor 5 Std."), exact="{d}, {t} MEZ",
)
AR = dict(
    people=("بريا ناير", "ماركوس لي"), credit="فحص الائتمان", sync="مزامنة المخزون",
    status="الحالة", draft="مسودة", approved="معتمد", cstatus="حالة الائتمان", pending="قيد الانتظار", passed="ناجح",
    supplier="المورّد", acme="Acme Logistics", qty="الكمية، السطر {n}", delivery="تاريخ التسليم", dates=("18 ديسمبر 2026", "22 ديسمبر 2026"),
    comment="أكّدت Northwind موعد التسليم. يريدون توزيع المنصّات على رصيفين، لذلك طلبت من Acme Logistics عرض سعر لشاحنة ثانية قبل أن نعتمد الطلب.",
    file="Northwind-delivery-schedule.pdf", meta="PDF، 240 كيلوبايت",
    days=(("2026-12-11", "اليوم", "11 ديسمبر 2026"), ("2026-12-10", "أمس", "10 ديسمبر 2026"), ("2026-12-08", "الثلاثاء 8 ديسمبر", "8 ديسمبر 2026")),
    rel=("قبل 12 دقيقة", "قبل 3 ساعات", "قبل 3 ساعات", "قبل 5 ساعات"), exact="{d}، {t} بتوقيت وسط أوروبا",
)


def _types(names, status, none):
    return [dict(id=i, name=n, status=s, none=z) for i, n, s, z in zip(("all", "comment", "change", "file"), names, ("",) + status, ("",) + none)]


UI_EN = dict(
    title="Activity", legend="Show", auto="Automation", none="empty",
    types=_types(("All", "Comments", "Changes", "Files"),
                 ("Showing comments only ({n})", "Showing changes only ({n})", "Showing files only ({n})"),
                 ("No comments on PO-20417 yet.", "No changes on PO-20417 yet.", "No files attached to PO-20417 yet.")),
    tpl=dict(comment="{actor} commented", change="{actor} changed {field} from {old} to {new}", system="{actor} changed {field} from {old} to {new}",
             file="{actor} attached a file", create="{actor} created this purchase order", restricted="{actor} changed a field you don't have access to"),
    more="Show {n} more updates", load="Load earlier activity", loading_more="Loading earlier activity…", end="No earlier activity.",
    empty="No activity yet. Changes, comments and files on PO-20417 will show up here.", reset="Show all activity",
    error="Couldn't load activity. Check your connection, then try again.", more_error="Couldn't load earlier activity.", retry="Try again",
    loading="Loading activity…",
)
UI_DE = dict(
    title="Aktivität", legend="Anzeigen", auto="Automatisierung", none="leer",
    types=_types(("Alle", "Kommentare", "Änderungen", "Dateien"),
                 ("Nur Kommentare ({n})", "Nur Änderungen ({n})", "Nur Dateien ({n})"),
                 ("Noch keine Kommentare zu PO-20417.", "Noch keine Änderungen an PO-20417.", "Noch keine Dateien an PO-20417.")),
    tpl=dict(comment="{actor} hat kommentiert", change="{actor} hat {field} von {old} in {new} geändert", system="{actor} hat {field} von {old} in {new} geändert",
             file="{actor} hat eine Datei angehängt", create="{actor} hat diese Bestellung angelegt",
             restricted="{actor} hat ein Feld geändert, für das Sie keine Berechtigung haben"),
    more="{n} weitere Aktualisierungen anzeigen", load="Frühere Aktivität laden", loading_more="Frühere Aktivität wird geladen…", end="Keine frühere Aktivität.",
    empty="Noch keine Aktivität. Änderungen, Kommentare und Dateien zu PO-20417 erscheinen hier.", reset="Alle Aktivitäten anzeigen",
    error="Aktivität konnte nicht geladen werden. Prüfen Sie Ihre Verbindung und versuchen Sie es erneut.",
    more_error="Frühere Aktivität konnte nicht geladen werden.", retry="Erneut versuchen", loading="Aktivität wird geladen…",
)
UI_AR = dict(
    title="النشاط", legend="عرض", auto="أتمتة", none="فارغ",
    types=_types(("الكل", "التعليقات", "التغييرات", "الملفات"),
                 ("التعليقات فقط ({n})", "التغييرات فقط ({n})", "الملفات فقط ({n})"),
                 ("لا توجد تعليقات على PO-20417 بعد.", "لا توجد تغييرات على PO-20417 بعد.", "لا توجد ملفات مرفقة بـ PO-20417 بعد.")),
    tpl=dict(comment="علّق {actor}", change="غيّر {actor} {field} من {old} إلى {new}", system="غيّر {actor} {field} من {old} إلى {new}",
             file="أرفق {actor} ملفًا", create="أنشأ {actor} أمر الشراء هذا", restricted="غيّر {actor} حقلًا لا تملك صلاحية الوصول إليه"),
    more="عرض {n} تحديثات أخرى", load="تحميل النشاط السابق", loading_more="جارٍ تحميل النشاط السابق…", end="لا يوجد نشاط سابق.",
    empty="لا يوجد نشاط بعد. ستظهر هنا التغييرات والتعليقات والملفات الخاصة بـ PO-20417.", reset="عرض كل النشاط",
    error="تعذّر تحميل النشاط. تحقّق من اتصالك ثم حاول مرة أخرى.", more_error="تعذّر تحميل النشاط السابق.", retry="حاول مرة أخرى",
    loading="جارٍ تحميل النشاط…",
)

BASE = dict(days=_days(EN), ui=UI_EN, filter="all", filter_ui=True, runs=True, load=True)
KINDS = {"comment": "comment", "file": "file"}   # every other type is a change: system, create, restricted


def esc(s):
    return _h.escape(str(s))


def _sentence(c, e, T):
    """One translatable template per event type; the placeholders become marked-up parts."""
    bits = _re.split(r"\{(\w+)\}", T["tpl"][e["type"]])
    out = ""
    for i, b in enumerate(bits):
        if i % 2 == 0:
            out += esc(b)
        elif b == "actor":
            out += f'<span class="{c}__actor">{esc(e["actor"])}</span>'
            if e.get("system"):
                out += f' <span class="{c}__tag">{esc(T["auto"])}</span>'
        elif b == "field":
            out += f'<span class="{c}__field">{esc(e["field"])}</span>'
        elif e.get(b) is None:
            out += f'<span class="{c}__value {c}__value--empty">{esc(T["none"])}</span>'
        else:
            out += f'<span class="{c}__value {c}__value--{b}">{esc(e[b])}</span>'
    return out


def _entry(c, p, e, m, ind):
    T = m["ui"]
    body = f'<p class="{c}__line">{_sentence(c, e, T)}</p>'
    if e.get("text"):
        body += f'<p class="{c}__comment">{esc(e["text"])}</p>'
    if e.get("file"):
        body += (f'<a class="{c}__file" href="#{p}-{e["id"]}-file">{icon("doc", 16)}<span class="{c}__filename">{esc(e["file"])}</span>'
                 f'<span class="{c}__meta">{esc(e["meta"])}</span></a>')
    t = f'<time datetime="{e["iso"]}" title="{esc(e["exact"])}">'
    if m.get("time") == "clock":
        when = f'<span class="{c}__when">{t}{esc(e["clock"])}</time></span>'
    else:
        when = f'<a class="{c}__when {c}__when--link" href="#{p}-{e["id"]}">{t}{esc(e["rel"])}</time> <span class="{c}__exact">{esc(e["exact"])}</span></a>'
    head = (f'{ind}<li class="{c}__entry {c}__entry--{e["type"]}" id="{p}-{e["id"]}"><span class="{c}__icon" aria-hidden="true">{icon(e["type"])}</span>'
            f'<div class="{c}__body">{body}</div>{when}')
    run = e.get("run") if m.get("runs") else None
    if not run:
        return [head + "</li>"]
    more = T["more"].replace("{n}", str(len(run)))
    out = [head, f'{ind}  <details class="{c}__run"{" open" if m.get("open") else ""}><summary class="{c}__more">{icon("chevron")}{esc(more)}</summary>',
           f'{ind}    <ol class="{c}__sub">']
    for x in run:
        out += _entry(c, p, x, m, ind + "      ")
    out += [f"{ind}    </ol>", f"{ind}  </details>", f"{ind}</li>"]
    return out


def _error(c, text, retry, mod):
    return (f'<div class="{c}__error{mod}" role="alert">{icon("alert", 16)}<p class="{c}__note">{esc(text)}</p>'
            f'<button class="{c}__button" type="button">{esc(retry)}</button></div>')


def render(look, m, uid="activity"):
    """HTML for one look in one state. m is BASE updated with the time format, size, state, content and parts."""
    m = {**BASE, **m}
    c = f"tl-{look['id']}"
    p = uid
    T = m["ui"]
    flt = m.get("filter") or "all"
    opt = T["types"][0]
    for o in T["types"]:
        if o["id"] == flt:
            opt = o
    mods = f" {c}--{m['size']}" if m.get("size") and m["size"] != "m" else ""
    attrs = f'class="{c}{mods}" aria-labelledby="{p}-title"'
    if m.get("loading"):
        attrs += ' aria-busy="true"'
    if m.get("lang"):
        attrs += f' lang="{m["lang"]}"'
    if m.get("dir"):
        attrs += f' dir="{m["dir"]}"'
    out = [f"<section {attrs}>", f'  <div class="{c}__head">', f'    <h2 class="{c}__title" id="{p}-title">{esc(T["title"])}</h2>']
    if m.get("filter_ui"):
        out.append(f'    <fieldset class="{c}__filter"><legend class="{c}__legend">{esc(T["legend"])}</legend>')
        for o in T["types"]:
            chk = " checked" if o["id"] == flt else ""
            out.append(f'      <label class="{c}__chip"><input class="{c}__radio" type="radio" name="{p}-type" value="{o["id"]}"{chk}>{esc(o["name"])}</label>')
        out.append("    </fieldset>")
    out.append("  </div>")
    # the loaded events of the chosen type, by day; days with nothing left drop out
    days, n = [], 0
    if not (m.get("loading") or m.get("error") or m.get("empty")):
        for d in m["days"]:
            evs = []
            for e in d["events"]:
                group = [e] + (e["run"] if e.get("run") and not m.get("runs") else [])
                for x in group:
                    if flt == "all" or KINDS.get(x["type"], "change") == flt:
                        evs.append(x)
                        n += 1 + (len(x["run"]) if x.get("run") and m.get("runs") else 0)
            if evs:
                days.append((d, evs))
    status = ""
    if m.get("loading"):
        status = T["loading"]
    elif flt != "all" and not m.get("error"):
        status = opt["status"].replace("{n}", str(n))
    out.append(f'  <p class="{c}__status" role="status">{esc(status)}</p>')
    if m.get("loading"):
        out.append(f'  <div class="{c}__skeleton" aria-hidden="true"><span class="{c}__bone"></span><span class="{c}__bone"></span><span class="{c}__bone"></span></div>')
    elif m.get("error"):
        out.append("  " + _error(c, T["error"], T["retry"], ""))
    elif not days:
        reset = f'<button class="{c}__button" type="button">{esc(T["reset"])}</button>' if flt != "all" else ""
        out.append(f'  <div class="{c}__empty"><p class="{c}__note">{esc(opt["none"] if flt != "all" else T["empty"])}</p>{reset}</div>')
    else:
        out.append(f'  <ol class="{c}__days">')
        for d, evs in days:
            out.append(f'    <li class="{c}__day">')
            out.append(f'      <h3 class="{c}__date"><time datetime="{d["iso"]}">{esc(d["label"])}</time></h3>')
            out.append(f'      <ol class="{c}__list">')
            for e in evs:
                out += _entry(c, p, e, m, "        ")
            out.append("      </ol>")
            out.append("    </li>")
        out.append("  </ol>")
        if m.get("more_error"):
            out.append("  " + _error(c, T["more_error"], T["retry"], f" {c}__error--more"))
        elif m.get("more"):
            out.append(f'  <button class="{c}__button {c}__button--load" type="button" aria-disabled="true"><span class="{c}__spinner" aria-hidden="true"></span>{esc(T["loading_more"])}</button>')
        elif m.get("end"):
            out.append(f'  <p class="{c}__note {c}__note--end">{esc(T["end"])}</p>')
        elif m.get("load"):
            out.append(f'  <button class="{c}__button {c}__button--load" type="button">{esc(T["load"])}</button>')
    out.append("</section>")
    return "\n".join(out)


def named(html):
    """The feed is a region named by its visible heading, and every button has words."""
    buttons = _re.findall(r"<button [^>]*>.*?</button>", html)
    return ('aria-labelledby="' in html and '__title" id="' in html
            and all(_re.sub(r"<[^>]+>", "", b).strip() for b in buttons))


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = ("__when--link:hover", "focus-visible", ":active", "__chip:has(:checked)", "position: sticky", "__value--old", "__value--empty",
                "__tag", "__comment", "__file", "__run", "__more", "__button", 'aria-disabled="true"', "__error", "__empty", "__skeleton",
                "__spinner", "__status", "__note--end", "--s ", "--l ", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover time", m={}, force="hover"),
    dict(id="focus", name="Focus time", m={}, force="focus"),
    dict(id="pressed", name="Pressed time", m={}, force="active"),
    dict(id="filtered", name="Filtered", m=dict(filter="change", filter_ui=True)),
    dict(id="expanded", name="Updates shown", m=dict(runs=True, open=True)),
    dict(id="more", name="Loading earlier", m=dict(more=True)),
    dict(id="end", name="All loaded", m=dict(end=True)),
    dict(id="empty", name="Empty", m=dict(empty=True)),
    dict(id="loading", name="Loading", m=dict(loading=True)),
    dict(id="error", name="Error", m=dict(error=True)),
]
PARITY_STATES = ("default", "filtered", "more", "error")

CONTENT = [
    dict(id="long", name="Long names and values", m=dict(days=_days(LONG))),
    dict(id="translated", name="Translated (German)", m=dict(lang="de", ui=UI_DE, days=_days(DE))),
    dict(id="rtl", name="Right to left (Arabic)", m=dict(lang="ar", dir="rtl", ui=UI_AR, days=_days(AR))),
    dict(id="restricted", name="Restricted field", m=dict(days=_days(EN, restricted=True))),
]

CONTROLS = [
    dict(id="time", name="Time", default="relative", options=[
        dict(id="relative", name="Relative", m={}),
        dict(id="clock", name="Clock", m=dict(time="clock"))]),
    dict(id="size", name="Size", default="m", options=[
        dict(id="s", name="S", m=dict(size="s")),
        dict(id="m", name="M", m={}),
        dict(id="l", name="L", m=dict(size="l"))]),
]

PARTS = [
    dict(id="filter", name="Type filter", m=dict(filter_ui=True), off=dict(filter_ui=False), on=True),
    dict(id="runs", name="Grouped updates", m=dict(runs=True), off=dict(runs=False), on=True),
    dict(id="load", name="Load earlier", m=dict(load=True), off=dict(load=False), on=True),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Events", "who, what and when")
WIDTH_LABEL = "Panel width"
# hover, focus and pressed show on the first event's time only (the first entry of the first day)
FORCE_FIRST = ("__entry", "__when--link", ":first-child:not([data-force] li + li *)")
ANATOMY_DEMO = dict(filter_ui=True, runs=True, load=True)
ANATOMY_BOX = "__days"
ANATOMY_SIDES = {"__title": "top", "__filter": "top", "__date": "left", "__icon": "left", "__line": "right", "__when": "right",
                 "__comment": "right", "__file": "right", "__run": "right", "__button": "bottom"}
ANATOMY_PICK = {"__date": 0, "__icon": 1, "__line": 1, "__when": 1}


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-timeline.js composes the same way; tools/check.py compares the two."""
    m = {}
    for x in (content or {}, controls or {}, state or {}):
        m.update(x)
    for p in PARTS:
        if p["id"] in parts:
            m.update(p.get("m", {}))
        elif "off" in p:
            m.update(p["off"])
    return m


def render_data():
    """What render-timeline.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ data for single edge cases
def _one(label, events, iso="2026-12-11"):
    return [dict(iso=iso, label=label, events=events)]


_T0 = lambda clock, rel: _t(EN, 0, clock, rel)  # noqa: E731
VALUES = _one("Today", [
    dict(id="v1", type="change", actor="Priya Nair", field="Amount", old="$48,200.00", new="$51,950.00", **_T0("14:10", "34 min ago")),
    dict(id="v2", type="change", actor="Priya Nair", field="Discount", old="5%", **_T0("14:09", "35 min ago")),
    dict(id="v3", type="change", actor="Marcus Lee", field="Supplier", new="Acme Logistics", **_T0("11:20", "3 h ago")),
    dict(id="v4", type="change", actor="Marcus Lee", field="Payment terms", old="Net 30", new="Net 45", **_T0("11:18", "3 h ago"))])
AS_PERSON = _one("Today", [
    dict(id="a1", type="change", actor="Admin", field="Credit status", old="Pending", new="Passed", **_T0("10:58", "3 h ago")),
    dict(id="a2", type="change", actor="Priya Nair", field="Status", old="Draft", new="Approved", **_T0("11:05", "3 h ago"))])
AS_SYSTEM = _one("Today", [
    dict(id="a1", type="system", actor="Credit check", system=True, field="Credit status", old="Pending", new="Passed", **_T0("10:58", "3 h ago")),
    dict(id="a2", type="change", actor="Priya Nair", field="Status", old="Draft", new="Approved", **_T0("11:05", "3 h ago"))])
SMALL = dict(filter_ui=False, load=False)

# ------------------------------------------------------------------ edge cases (shown once, in any look)
EDGES = [
    dict(id="long-text", title="Long names, values and files", why="Field values are whatever people typed: a 90-character status, a file name with five underscores. One long token pushes the time off the panel.",
         rule="Let names and values wrap anywhere inside the sentence, keep the time on its own and break file names mid-word. Never truncate a value in an audit trail: the cut-off part is often the part that changed.",
         ms=[dict(CONTENT[0]["m"], filter_ui=False, runs=True)], wide=True),
    dict(id="translation", title="Translated sentences", why="German puts the verb last (“hat Status von Entwurf in Genehmigt geändert”). Sentences glued from fragments in English order come out as nonsense.",
         rule="Write one template per event type with placeholders for the actor, field and values, and translate the whole template. Translate the day names, relative times and the Automation tag with it.",
         ms=[dict(CONTENT[1]["m"])], wide=True),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the rail and icons belong on the right and the time on the left; a feed laid out with left and right stays the wrong way round.",
         rule="Lay entries out with logical properties (inset-inline, padding-inline) and set dir on the region. Mirror the Show more chevron; don't mirror the icons or the numbers.",
         ms=[dict(CONTENT[2]["m"])], wide=True),
    dict(id="narrow", title="Narrow side panels", why="Activity usually lives in a 320 to 400px column beside the record, where the sentence and the time can't share a line.",
         rule="Let the time wrap under the sentence instead of squeezing it. The icon column, rail and day headings stay; the comment keeps its full width.",
         ms=[dict(width="narrow", filter_ui=False, load=False)]),
    dict(id="day-groups", title="Grouped by day", why="In a long feed people lose track of which day they're reading, and a time like “09:40” means nothing without its date.",
         rule="Group events under an h3 per day (Today, Yesterday, then the weekday and date) with the date in a time element. The heading sticks to the top of the panel while its day scrolls past.",
         ms=[dict(runs=False, filter_ui=False)]),
    dict(id="exact-time", title="Relative and exact time", why="“3 h ago” is right for a glance and wrong in a dispute: people need the exact minute and time zone, and a page left open makes relative times stale.",
         rule="Put the exact time and zone in datetime and title, in text that screen readers read, and show it on focus. Use relative time only within today; older events show the clock time under their day.",
         ms=[dict(SMALL, days=AS_SYSTEM), dict(SMALL, days=AS_SYSTEM, time="clock")]),
    dict(id="not-colour", title="Event types without colour", why="A feed that tells comments from changes by hue alone fails colour-blind people and Windows high contrast, and screen readers hear no colour at all.",
         rule="Say the type in the sentence's verb (commented, changed, attached) and repeat it with the icon's shape. A tint, as in the Tinted look, is a third cue, never the only one.",
         ms=[dict(SMALL)]),
    dict(id="system-actor", title="Automations and people", why="“Who approved this?” is the first audit question. A workflow rule shown like a person, or as “Admin”, sends people chasing someone who never touched the record.",
         rule="Name the automation by its rule or integration (Credit check, Inventory sync) and tag it Automation in words, with its own icon. Keep people's names as they are in the directory.",
         ms=[dict(SMALL, days=AS_SYSTEM)]),
    dict(id="before-after", title="Before and after values", why="“Changed Discount” forces people to open an older version to see what it was. A cleared field shown as a blank reads like a rendering bug.",
         rule="Show both values in the sentence, the old one struck through as well as preceded by “from”. Say “empty” in words when a field was set or cleared.",
         ms=[dict(SMALL, days=VALUES)]),
    dict(id="restricted", title="Fields people can't see", why="Hiding events about restricted fields makes the history look complete when it isn't; showing their values leaks what the permission protects.",
         rule="Keep the event, with who and when, and say a restricted field changed without naming the values. The count of events stays honest.",
         ms=[dict(CONTENT[3]["m"], filter_ui=False, load=False)]),
    dict(id="runs", title="Runs of similar updates", why="An import or sync that changes 40 lines buries the one comment that matters under 40 near-identical rows.",
         rule="Fold consecutive updates by the same actor within a few minutes into one entry: the first change, then a native details element saying “Show 8 more updates” in words.",
         ms=[dict(SMALL, open=True)]),
    dict(id="load-earlier", title="Load earlier, not infinite scroll", why="Infinite scroll keeps moving the end of the panel, so keyboard users never reach what comes after it, and people lose their place when a page arrives.",
         rule="End the list with a Load earlier activity button. While it loads it stays in place with aria-disabled and a spinner; if it fails, keep what's loaded and offer Try again. After loading, move focus to the first new event.",
         ms=[dict(filter_ui=False, more=True), dict(filter_ui=False, more_error=True)]),
    dict(id="filter", title="Filtering by event type", why="The feed is paged, so filtering only the events already loaded says “no comments” when the comments are one page back.",
         rule="Ask the server for the chosen type and redraw the list. Say what is showing in the status line (Showing changes only), which screen readers announce, and keep the chosen option visible.",
         ms=[dict(filter="change", filter_ui=True)]),
    dict(id="empty", title="Empty, filtered and failed", why="“Nothing here” could mean a new record, a filter with no matches or a failed request, and each needs a different next step.",
         rule="Say which it is. A new record says what will appear; a filter with no matches names the filter and offers Show all activity; a failure says so and offers Try again.",
         ms=[dict(empty=True, filter_ui=False), dict(empty=True, filter="comment", filter_ui=True), dict(error=True, filter_ui=False)]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove fills and tints, so icon tiles, the chosen filter and the rail can disappear.",
         rule="Under forced-colors: active, outline icons, chips and buttons in CanvasText, draw the rail in CanvasText and fill the chosen filter with Highlight.",
         ms=[dict(SMALL)]),
]

SPEC = dict(
    use=["The history of one record: who changed what, and when, on an order, an invoice, a ticket or an account.",
         "Audit trails people open when something went wrong or someone asks why a value changed.",
         "Records where comments, changes and files from people and automations need one place, in order."],
    avoid=[("Notifications from many records", "a notification inbox, each item linking to its record"),
           ("A process people move through in order", "a stepper"),
           ("A live conversation", "a message thread with a composer"),
           ("Raw system or security logs with thousands of rows a day", "a log table with search, columns and export")],
    anatomy=[("Title", "__title", "Required", "An h2 that names the feed (match the level to your page); the section is labelled by it, so it's a region."),
             ("Type filter", "__filter", "Optional", "Radios in a fieldset: All, Comments, Changes, Files. Your code reloads the list for the type."),
             ("Day heading", "__date", "Required", "An h3 with a time element. It sticks to the top while its day scrolls past."),
             ("Icon", "__icon", "Required", "The event type's shape. Hidden from screen readers: the sentence says it."),
             ("Sentence", "__line", "Required", "Who did what, from one translatable template, with the field and both values in it."),
             ("Time", "__when", "Required", "A time element with datetime; relative or clock time, the exact time in title, on focus and for screen readers."),
             ("Comment", "__comment", "Optional", "The comment's text, in full."),
             ("Attachment", "__file", "Optional", "A link named with the file name, type and size."),
             ("Grouped updates", "__run", "Optional", "A details element that folds a run of similar updates behind “Show 8 more updates”."),
             ("Load earlier", "__button", "Optional", "A button at the end that fetches the previous page. No infinite scroll.")],
    keys=[("Tab", "Moves to the type filter (one stop for the group), then each event's attachment and time link, each Show more, then Load earlier."),
          ("← → ↑ ↓", "Move between the filter's options and choose one (native radios)."),
          ("Enter", "Follows a time link (the event's permalink) or an attachment; presses Load earlier or Try again; opens grouped updates."),
          ("Space", "Opens and closes grouped updates (native details); presses buttons.")],
    sr=[("The feed", "“Activity, region”, then “Activity, heading level 2”."),
        ("A day", "“Today, heading level 3”, then “list, 4 items”."),
        ("A change", "“Priya Nair changed Status from Draft to Approved, 3 h ago 11 Dec 2026, 11:05 CET, link”."),
        ("An automation", "“Credit check Automation changed Credit status from Pending to Passed”."),
        ("Grouped updates", "“Show 8 more updates”, with collapsed or expanded; the wording varies by screen reader."),
        ("A filter", "“Showing changes only (14)”, announced by the status line when the list is redrawn.")],
    responsive=[("Narrow panels", "The time wraps under the sentence; the icon column and the rail stay."),
                ("Long values", "Names, values and file names wrap anywhere instead of overflowing."),
                ("Touch", "Size L gives filter options, buttons and attachments a 44px target."),
                ("Zoom 200%", "Everything wraps; the day heading stays sticky above its own day only."),
                ("High contrast", "Icons, options and buttons keep a CanvasText edge; the chosen filter and focus use Highlight."),
                ("Reduced motion", "The loading skeleton stops pulsing and the spinner turns slowly. Nothing else moves.")],
    dos=[(dict(runs=False, filter_ui=False, load=False), "Don't list every row of a bulk update.",
          dict(filter_ui=False, load=False), "Do fold the run into one entry with a count."),
         (dict(SMALL, days=AS_PERSON), "Don't show an automation as a person or “Admin”.",
          dict(SMALL, days=AS_SYSTEM), "Do name the rule and tag it Automation."),
         (dict(empty=True, filter_ui=False, ui=dict(UI_EN, empty="No data.")), "Don't leave an empty feed unexplained.",
          dict(empty=True, filter_ui=False), "Do say what will show up here."),
         (dict(error=True, filter_ui=False, ui=dict(UI_EN, error="Error 503.")), "Don't show a bare error code.",
          dict(error=True, filter_ui=False), "Do say what failed and offer Try again.")],
)
