"""Pagination: 20 static pagers. Every control is a real <button> inside <nav aria-label="Pagination">;
the current page carries aria-current="page" and the CSS reads that attribute, so swapping it is the only
wiring a product needs. Disabled prev/next use the disabled attribute, not a class."""

COMPONENT = dict(
    slug="pagination",
    name="Pagination",
    prefix="pager",
    blurb="Numbered, compact, cursor and table-footer pagers with real buttons, aria-current and disabled states.",
    families=["Numbered", "Compact", "Minimal", "Pill", "Cursor", "Dense"],
)

# Shared icon markup (inline SVG, aria-hidden, stroke currentColor, 1–2 paths, 16px).
_SVG = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{p}</svg>'
_PREV = _SVG.format(p='<path d="M15 6l-6 6 6 6"/>')
_NEXT = _SVG.format(p='<path d="M9 6l6 6-6 6"/>')
_FIRST = _SVG.format(p='<path d="M17 6l-6 6 6 6"/><path d="M11 6l-6 6 6 6"/>')
_LAST = _SVG.format(p='<path d="M7 6l6 6-6 6"/><path d="M13 6l6 6-6 6"/>')
_UP = _SVG.format(p='<path d="M6 15l6-6 6 6"/>')
_DOWN = _SVG.format(p='<path d="M6 9l6 6 6-6"/>')


def nav(sid, rows, label="Pagination"):
    return "\n".join([f'<nav class="pager-{sid}" aria-label="{label}">', *rows, "</nav>"])


def arrow(sid, kind, disabled=False, mod="", label=None):
    """Prev / next / first / last icon button. `kind` picks the icon and the default aria-label."""
    icon = {"prev": _PREV, "next": _NEXT, "first": _FIRST, "last": _LAST}[kind]
    label = label or {"prev": "Previous page", "next": "Next page", "first": "First page", "last": "Last page"}[kind]
    cls = f"pager-{sid}__btn pager-{sid}__btn--{kind}" + (f" pager-{sid}__btn--{mod}" if mod else "")
    dis = " disabled" if disabled else ""
    return f'<button class="{cls}" type="button" aria-label="{label}"{dis}>{icon}</button>'


def page(sid, n, current=False, mod=""):
    cls = f"pager-{sid}__btn pager-{sid}__btn--page" + (f" pager-{sid}__btn--{mod}" if mod else "")
    cur = ' aria-current="page"' if current else ""
    return f'<button class="{cls}" type="button"{cur}>{n}</button>'


def gap(sid):
    return f'<span class="pager-{sid}__gap" aria-hidden="true">…</span>'


def pages(sid, nums, current, mod=""):
    """Render a list like [1, 2, 3, None, 12]: None becomes the ellipsis."""
    return [gap(sid) if n is None else page(sid, n, n == current, mod) for n in nums]


# Shared item CSS for pagers made of equal 30px cells; each style pastes it under its own class.
def _cell(sid, size=30, radius=6, font=13):
    return (f".pager-{sid}__btn {{ display: inline-flex; align-items: center; justify-content: center; min-width: {size}px; height: {size}px; padding: 0 6px; border: 0; border-radius: {radius}px; background: none; color: var(--fg, #111318); "
            f"font: inherit; font-size: {font}px; font-weight: 500; line-height: 1; font-variant-numeric: tabular-nums; cursor: pointer; transition: background-color .15s, color .15s; }}")


STYLES = [
    # ------------------------------------------------------------- Numbered
    dict(
        id="numbered-ellipsis",
        name="Numbered ellipsis",
        family="Numbered",
        tags=["default", "ellipsis", "numbers"],
        hero=True,
        html=nav("numbered-ellipsis", [arrow("numbered-ellipsis", "prev"), *pages("numbered-ellipsis", [1, 2, 3, None, 12], 2), arrow("numbered-ellipsis", "next")]),
        css=f'''.pager-numbered-ellipsis {{ display: inline-flex; align-items: center; gap: 4px; }}
{_cell("numbered-ellipsis")}
.pager-numbered-ellipsis__gap {{ display: inline-grid; place-items: center; min-width: 24px; height: 30px; color: var(--muted, #6b7280); font-size: 13px; }}
.pager-numbered-ellipsis__btn:hover:not(:disabled) {{ background: var(--bg-2, #f4f5f7); }}
.pager-numbered-ellipsis__btn:active:not(:disabled) {{ transform: translateY(1px); }}
.pager-numbered-ellipsis__btn[aria-current="page"] {{ background: var(--fg, #111318); color: var(--bg, #fff); }}
.pager-numbered-ellipsis__btn:disabled {{ color: var(--muted, #6b7280); opacity: .45; cursor: not-allowed; }}
.pager-numbered-ellipsis__btn:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}''',
        note="The baseline: 30px cells, current page inverted in ink, an ellipsis that is a span (not a button) so it is skipped by the keyboard. Always show first and last so the range is visible.",
    ),
    dict(
        id="bordered-group",
        name="Bordered group",
        family="Numbered",
        tags=["segmented", "border", "joined"],
        html=nav("bordered-group", [arrow("bordered-group", "prev", True), *pages("bordered-group", [1, 2, 3, 4], 1), arrow("bordered-group", "next")]),
        css='''.pager-bordered-group { display: inline-flex; border: 1px solid var(--line, #e5e7eb); border-radius: 8px; background: var(--bg, #fff); overflow: hidden; }
.pager-bordered-group__btn { display: inline-flex; align-items: center; justify-content: center; min-width: 34px; height: 32px; padding: 0 8px; border: 0; border-left: 1px solid var(--line, #e5e7eb); background: none; color: var(--fg, #111318); font: inherit; font-size: 13px; font-weight: 500; line-height: 1; font-variant-numeric: tabular-nums; cursor: pointer; transition: background-color .15s; }
.pager-bordered-group__btn:first-child { border-left: 0; }
.pager-bordered-group__btn:hover:not(:disabled) { background: var(--bg-2, #f4f5f7); }
.pager-bordered-group__btn:active:not(:disabled) { background: color-mix(in srgb, var(--fg, #111318) 10%, var(--bg, #fff)); }
.pager-bordered-group__btn[aria-current="page"] { background: var(--bg-2, #f4f5f7); color: var(--accent, #2f62e8); box-shadow: inset 0 -2px 0 var(--accent, #2f62e8); }
.pager-bordered-group__btn:disabled { color: var(--muted, #6b7280); opacity: .5; cursor: not-allowed; }
.pager-bordered-group__btn:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; z-index: 1; }''',
        note="One outer border and inner hairlines; the current cell is tinted and underlined inside the box so the group outline stays unbroken. Inset ring because the cells touch.",
    ),
    dict(
        id="soft-tiles",
        name="Soft tiles",
        family="Numbered",
        tags=["tiles", "soft", "accent"],
        html=nav("soft-tiles", [arrow("soft-tiles", "prev"), *pages("soft-tiles", [4, 5, 6, 7, 8], 6), arrow("soft-tiles", "next")]),
        css=f'''.pager-soft-tiles {{ display: inline-flex; gap: 4px; }}
{_cell("soft-tiles", 32, 8)}
.pager-soft-tiles__btn {{ background: var(--bg-2, #f4f5f7); }}
.pager-soft-tiles__btn:hover:not(:disabled) {{ background: color-mix(in srgb, var(--fg, #111318) 10%, var(--bg-2, #f4f5f7)); }}
.pager-soft-tiles__btn:active:not(:disabled) {{ transform: scale(.96); }}
.pager-soft-tiles__btn[aria-current="page"] {{ background: color-mix(in srgb, var(--accent, #2f62e8) 14%, var(--bg, #fff)); color: var(--accent, #2f62e8); font-weight: 600; }}
.pager-soft-tiles__btn:disabled {{ color: var(--muted, #6b7280); opacity: .5; cursor: not-allowed; }}
.pager-soft-tiles__btn:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}''',
        note="Every cell is a soft tile so the pager reads as a row of targets; the current one takes a 14% accent tint and bold rather than a solid fill. Sliding window of five, no ellipsis.",
    ),
    dict(
        id="large-touch",
        name="Large touch",
        family="Numbered",
        tags=["mobile", "44px", "touch"],
        html=nav("large-touch", [arrow("large-touch", "prev"), *pages("large-touch", [1, 2, 3], 2), arrow("large-touch", "next")]),
        css=f'''.pager-large-touch {{ display: inline-flex; gap: 6px; }}
{_cell("large-touch", 44, 10, 15)}
.pager-large-touch__btn {{ border: 1px solid var(--line, #e5e7eb); }}
.pager-large-touch__btn:hover:not(:disabled) {{ background: var(--bg-2, #f4f5f7); }}
.pager-large-touch__btn:active:not(:disabled) {{ transform: scale(.95); }}
.pager-large-touch__btn[aria-current="page"] {{ background: var(--accent, #2f62e8); border-color: var(--accent, #2f62e8); color: var(--on-accent, #fff); }}
.pager-large-touch__btn:disabled {{ color: var(--muted, #6b7280); opacity: .5; cursor: not-allowed; }}
.pager-large-touch__btn:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}''',
        note="44px cells meet the mobile touch target. Show only three numbers on phones; the ellipsis and far pages belong on wider screens.",
    ),
    dict(
        id="brutalist-boxes",
        name="Brutalist boxes",
        family="Numbered",
        tags=["brutalist", "mono", "hard-shadow"],
        html=nav("brutalist-boxes", [arrow("brutalist-boxes", "prev"), *pages("brutalist-boxes", [1, 2, 3, 4], 3), arrow("brutalist-boxes", "next")]),
        css='''.pager-brutalist-boxes { display: inline-flex; gap: 8px; font-family: ui-monospace, "SF Mono", Menlo, monospace; }
.pager-brutalist-boxes__btn { display: inline-flex; align-items: center; justify-content: center; min-width: 32px; height: 32px; padding: 0 8px; border: 2px solid #111; background: #fffdf5; color: #111; font: inherit; font-size: 13px; font-weight: 700; line-height: 1; box-shadow: 3px 3px 0 #111; cursor: pointer; transition: none; }
.pager-brutalist-boxes__btn:hover:not(:disabled) { background: #ffd23f; }
.pager-brutalist-boxes__btn:active:not(:disabled) { transform: translate(3px, 3px); box-shadow: 0 0 0 #111; }
.pager-brutalist-boxes__btn[aria-current="page"] { background: #111; color: #fffdf5; }
.pager-brutalist-boxes__btn:disabled { color: #8a8a8a; background: #ededed; box-shadow: none; cursor: not-allowed; }
.pager-brutalist-boxes__btn:focus-visible { outline: 2px solid #2f62e8; outline-offset: 3px; }''',
        note="Own cream and ink palette so it reads on both canvases. Active presses the box into its shadow, which is the one piece of motion and needs no transition.",
    ),
    # -------------------------------------------------------------- Compact
    dict(
        id="page-of",
        name="Page of",
        family="Compact",
        tags=["compact", "status", "arrows"],
        html=nav("page-of", [arrow("page-of", "prev"), '<span class="pager-page-of__status">Page <strong class="pager-page-of__n">3</strong> of 12</span>', arrow("page-of", "next")]),
        css='''.pager-page-of { display: inline-flex; align-items: center; gap: 8px; }
.pager-page-of__btn { display: inline-grid; place-items: center; width: 30px; height: 30px; border: 1px solid var(--line, #e5e7eb); border-radius: 6px; background: var(--bg, #fff); color: var(--fg, #111318); cursor: pointer; transition: background-color .15s, border-color .15s; }
.pager-page-of__btn:hover:not(:disabled) { background: var(--bg-2, #f4f5f7); border-color: var(--muted, #6b7280); }
.pager-page-of__btn:active:not(:disabled) { transform: translateY(1px); }
.pager-page-of__btn:disabled { color: var(--muted, #6b7280); opacity: .5; cursor: not-allowed; }
.pager-page-of__status { min-width: 92px; text-align: center; color: var(--muted, #6b7280); font-size: 13px; font-variant-numeric: tabular-nums; }
.pager-page-of__n { color: var(--fg, #111318); font-weight: 600; }
.pager-page-of__btn:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }''',
        note="When page numbers are not destinations in their own right. The status has a min-width so the arrows do not shift as the digits change.",
    ),
    dict(
        id="jump-input",
        name="Jump input",
        family="Compact",
        tags=["input", "jump", "number"],
        html=nav("jump-input", [
            arrow("jump-input", "prev"),
            '<label class="pager-jump-input__field"><span class="pager-jump-input__text">Page</span><input class="pager-jump-input__input" type="number" min="1" max="24" value="3" inputmode="numeric"><span class="pager-jump-input__text">of 24</span></label>',
            arrow("jump-input", "next"),
        ]),
        css='''.pager-jump-input { display: inline-flex; align-items: center; gap: 8px; }
.pager-jump-input__btn { display: inline-grid; place-items: center; width: 30px; height: 30px; border: 0; border-radius: 6px; background: none; color: var(--fg, #111318); cursor: pointer; transition: background-color .15s; }
.pager-jump-input__btn:hover:not(:disabled) { background: var(--bg-2, #f4f5f7); }
.pager-jump-input__btn:active:not(:disabled) { transform: translateY(1px); }
.pager-jump-input__btn:disabled { color: var(--muted, #6b7280); opacity: .5; cursor: not-allowed; }
.pager-jump-input__field { display: inline-flex; align-items: center; gap: 6px; color: var(--muted, #6b7280); font-size: 13px; }
.pager-jump-input__input { box-sizing: border-box; width: 44px; height: 30px; padding: 0 6px; border: 1px solid var(--line, #e5e7eb); border-radius: 6px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; font-size: 13px; font-weight: 600; text-align: center; font-variant-numeric: tabular-nums; -moz-appearance: textfield; appearance: textfield; transition: border-color .15s; }
.pager-jump-input__input::-webkit-outer-spin-button, .pager-jump-input__input::-webkit-inner-spin-button { -webkit-appearance: none; margin: 0; }
.pager-jump-input__input:hover { border-color: var(--muted, #6b7280); }
.pager-jump-input__btn:focus-visible, .pager-jump-input__input:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }''',
        note="The label wraps the input, so 'Page' and 'of 24' are both read with the field. Spinners are hidden: typing a page number is faster than clicking up 20 times.",
    ),
    dict(
        id="progress-count",
        name="Progress count",
        family="Compact",
        tags=["progress", "bar", "reading"],
        html=nav("progress-count", [
            '<div class="pager-progress-count__row">', arrow("progress-count", "prev"), '<span class="pager-progress-count__status"><strong class="pager-progress-count__n">3</strong> / 12</span>', arrow("progress-count", "next"), "</div>",
            '<div class="pager-progress-count__bar" aria-hidden="true"><span class="pager-progress-count__fill"></span></div>',
        ]),
        css='''.pager-progress-count { display: grid; gap: 8px; width: 200px; }
.pager-progress-count__row { display: flex; align-items: center; justify-content: space-between; }
.pager-progress-count__btn { display: inline-grid; place-items: center; width: 30px; height: 30px; border: 0; border-radius: 50%; background: none; color: var(--fg, #111318); cursor: pointer; transition: background-color .15s; }
.pager-progress-count__btn:hover:not(:disabled) { background: var(--bg-2, #f4f5f7); }
.pager-progress-count__btn:active:not(:disabled) { transform: scale(.94); }
.pager-progress-count__btn:disabled { color: var(--muted, #6b7280); opacity: .5; cursor: not-allowed; }
.pager-progress-count__status { color: var(--muted, #6b7280); font-size: 13px; font-variant-numeric: tabular-nums; }
.pager-progress-count__n { color: var(--fg, #111318); font-weight: 600; font-size: 15px; }
.pager-progress-count__bar { height: 3px; border-radius: 2px; background: var(--line, #e5e7eb); overflow: hidden; }
.pager-progress-count__fill { display: block; width: 25%; height: 100%; border-radius: 2px; background: var(--accent, #2f62e8); transition: width .25s ease-out; }
.pager-progress-count__btn:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }''',
        note="For stepped reading (onboarding, a quiz, a slideshow): the bar shows how far there is to go, which numbers alone do not. Set the fill width from the page index.",
    ),
    # -------------------------------------------------------------- Minimal
    dict(
        id="text-prev-next",
        name="Text prev next",
        family="Minimal",
        tags=["text", "minimal", "blog"],
        html=nav("text-prev-next", [
            f'<button class="pager-text-prev-next__btn" type="button">{_PREV}Previous</button>',
            '<span class="pager-text-prev-next__dot" aria-hidden="true"></span>',
            f'<button class="pager-text-prev-next__btn" type="button">Next{_NEXT}</button>',
        ]),
        css='''.pager-text-prev-next { display: inline-flex; align-items: center; gap: 14px; }
.pager-text-prev-next__btn { display: inline-flex; align-items: center; gap: 4px; height: 32px; padding: 0 2px; border: 0; background: none; color: var(--muted, #6b7280); font: inherit; font-size: 14px; font-weight: 500; line-height: 1; cursor: pointer; transition: color .15s; }
.pager-text-prev-next__btn:hover:not(:disabled) { color: var(--fg, #111318); }
.pager-text-prev-next__btn:active:not(:disabled) { color: var(--accent, #2f62e8); }
.pager-text-prev-next__btn:disabled { opacity: .45; cursor: not-allowed; }
.pager-text-prev-next__dot { width: 3px; height: 3px; border-radius: 50%; background: var(--line, #e5e7eb); }
.pager-text-prev-next__btn:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; border-radius: 4px; }''',
        note="Two words and two chevrons for sequential content. The labels are visible, so no aria-label is needed here, unlike icon-only arrows.",
    ),
    dict(
        id="underline-current",
        name="Underline current",
        family="Minimal",
        tags=["underline", "quiet", "editorial"],
        html=nav("underline-current", [arrow("underline-current", "prev", True), *pages("underline-current", [1, 2, 3, None, 9], 1), arrow("underline-current", "next")]),
        css=f'''.pager-underline-current {{ display: inline-flex; align-items: center; gap: 2px; }}
{_cell("underline-current", 30, 0, 14)}
.pager-underline-current__btn {{ position: relative; color: var(--muted, #6b7280); font-weight: 500; }}
.pager-underline-current__gap {{ display: inline-grid; place-items: center; min-width: 22px; color: var(--muted, #6b7280); font-size: 14px; }}
.pager-underline-current__btn::after {{ content: ""; position: absolute; left: 8px; right: 8px; bottom: 2px; height: 2px; background: var(--fg, #111318); transform: scaleX(0); transition: transform .15s ease-out; }}
.pager-underline-current__btn:hover:not(:disabled) {{ color: var(--fg, #111318); }}
.pager-underline-current__btn:active:not(:disabled) {{ transform: translateY(1px); }}
.pager-underline-current__btn[aria-current="page"] {{ color: var(--fg, #111318); font-weight: 600; }}
.pager-underline-current__btn[aria-current="page"]::after {{ transform: scaleX(1); }}
.pager-underline-current__btn:disabled {{ opacity: .4; cursor: not-allowed; }}
.pager-underline-current__btn:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; border-radius: 4px; }}
@media (prefers-reduced-motion: reduce) {{ .pager-underline-current__btn::after {{ transition: none; }} }}''',
        note="No boxes at all: numbers in muted ink, the current one bold with a short rule under it. Suits editorial and documentation pages where chrome should disappear.",
    ),
    dict(
        id="dots-indicator",
        name="Dots indicator",
        family="Minimal",
        tags=["dots", "carousel", "slides"],
        html=nav("dots-indicator", [
            '<button class="pager-dots-indicator__dot" type="button" aria-label="Slide 1 of 5"></button>',
            '<button class="pager-dots-indicator__dot" type="button" aria-label="Slide 2 of 5" aria-current="page"></button>',
            '<button class="pager-dots-indicator__dot" type="button" aria-label="Slide 3 of 5"></button>',
            '<button class="pager-dots-indicator__dot" type="button" aria-label="Slide 4 of 5"></button>',
            '<button class="pager-dots-indicator__dot" type="button" aria-label="Slide 5 of 5"></button>',
        ], "Slides"),
        css='''.pager-dots-indicator { display: inline-flex; align-items: center; gap: 4px; padding: 4px; }
.pager-dots-indicator__dot { position: relative; width: 24px; height: 24px; padding: 0; border: 0; background: none; cursor: pointer; }
.pager-dots-indicator__dot::before { content: ""; position: absolute; left: 50%; top: 50%; width: 8px; height: 8px; border-radius: 4px; background: var(--muted, #6b7280); opacity: .4; transform: translate(-50%, -50%); transition: width .2s ease-out, opacity .15s, background-color .15s; }
.pager-dots-indicator__dot:hover::before { opacity: .8; }
.pager-dots-indicator__dot:active::before { transform: translate(-50%, -50%) scale(.85); }
.pager-dots-indicator__dot[aria-current="page"]::before { width: 20px; background: var(--fg, #111318); opacity: 1; }
.pager-dots-indicator__dot:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 0; border-radius: 12px; }
@media (prefers-reduced-motion: reduce) { .pager-dots-indicator__dot::before { transition: none; } }''',
        note="Each dot is a 24px button around an 8px mark, so the target is usable while the visual stays small. The current dot stretches to a 20px pill so position reads without colour.",
    ),
    # ----------------------------------------------------------------- Pill
    dict(
        id="pill-group",
        name="Pill group",
        family="Pill",
        tags=["pill", "rounded", "accent"],
        html=nav("pill-group", [arrow("pill-group", "prev"), *pages("pill-group", [1, 2, 3, None, 8], 3), arrow("pill-group", "next")]),
        css=f'''.pager-pill-group {{ display: inline-flex; align-items: center; gap: 4px; padding: 4px; border: 1px solid var(--line, #e5e7eb); border-radius: 999px; background: var(--bg, #fff); }}
{_cell("pill-group", 28, 999)}
.pager-pill-group__gap {{ display: inline-grid; place-items: center; min-width: 20px; color: var(--muted, #6b7280); font-size: 13px; }}
.pager-pill-group__btn:hover:not(:disabled) {{ background: var(--bg-2, #f4f5f7); }}
.pager-pill-group__btn:active:not(:disabled) {{ transform: scale(.95); }}
.pager-pill-group__btn[aria-current="page"] {{ background: var(--accent, #2f62e8); color: var(--on-accent, #fff); }}
.pager-pill-group__btn:disabled {{ color: var(--muted, #6b7280); opacity: .45; cursor: not-allowed; }}
.pager-pill-group__btn:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 1px; }}''',
        note="A track with 4px padding holds round 28px cells; the current page is the only accent fill in the row. Outline offset is 1px so the ring stays inside the track.",
    ),
    dict(
        id="dark-glass-pills",
        name="Dark glass pills",
        family="Pill",
        tags=["dark", "glass", "overlay"],
        html=nav("dark-glass-pills", [arrow("dark-glass-pills", "prev"), *pages("dark-glass-pills", [1, 2, 3, 4], 2), arrow("dark-glass-pills", "next")]),
        css='''.pager-dark-glass-pills { display: inline-flex; align-items: center; gap: 2px; padding: 4px; border: 1px solid rgba(255, 255, 255, .14); border-radius: 999px; background: rgba(20, 22, 28, .82); -webkit-backdrop-filter: blur(14px); backdrop-filter: blur(14px); box-shadow: 0 12px 30px -14px rgba(0, 0, 0, .6); }
.pager-dark-glass-pills__btn { display: inline-flex; align-items: center; justify-content: center; min-width: 30px; height: 30px; padding: 0 6px; border: 0; border-radius: 999px; background: none; color: #d7dbe4; font: inherit; font-size: 13px; font-weight: 500; line-height: 1; font-variant-numeric: tabular-nums; cursor: pointer; transition: background-color .15s, color .15s; }
.pager-dark-glass-pills__btn:hover:not(:disabled) { background: rgba(255, 255, 255, .1); color: #fff; }
.pager-dark-glass-pills__btn:active:not(:disabled) { background: rgba(255, 255, 255, .18); }
.pager-dark-glass-pills__btn[aria-current="page"] { background: #fff; color: #111318; }
.pager-dark-glass-pills__btn:disabled { color: #7d8595; cursor: not-allowed; }
.pager-dark-glass-pills__btn:focus-visible { outline: 2px solid #8fb0ff; outline-offset: 1px; }''',
        note="For pagers floating over images or video: a dark translucent track with its own palette, current page in solid white. Reads the same on both canvases.",
    ),
    dict(
        id="outline-pills",
        name="Outline pills",
        family="Pill",
        tags=["outline", "pill", "airy"],
        html=nav("outline-pills", [arrow("outline-pills", "prev", True), *pages("outline-pills", [1, 2, 3], 1), arrow("outline-pills", "next")]),
        css=f'''.pager-outline-pills {{ display: inline-flex; gap: 8px; }}
{_cell("outline-pills", 32, 999)}
.pager-outline-pills__btn {{ border: 1.5px solid var(--line, #e5e7eb); color: var(--muted, #6b7280); }}
.pager-outline-pills__btn:hover:not(:disabled) {{ border-color: var(--fg, #111318); color: var(--fg, #111318); }}
.pager-outline-pills__btn:active:not(:disabled) {{ transform: scale(.95); }}
.pager-outline-pills__btn[aria-current="page"] {{ border-color: var(--fg, #111318); color: var(--fg, #111318); font-weight: 600; }}
.pager-outline-pills__btn:disabled {{ opacity: .4; cursor: not-allowed; }}
.pager-outline-pills__btn:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}''',
        note="Separate outlined rounds with 8px gaps; the current page is simply drawn in ink instead of grey. No fills, so it sits well beside outlined buttons.",
    ),
    # --------------------------------------------------------------- Cursor
    dict(
        id="newer-older",
        name="Newer older",
        family="Cursor",
        tags=["cursor", "feed", "timeline"],
        html=nav("newer-older", [
            f'<button class="pager-newer-older__btn" type="button" disabled>{_PREV}Newer</button>',
            f'<button class="pager-newer-older__btn" type="button">Older{_NEXT}</button>',
        ]),
        css='''.pager-newer-older { display: inline-flex; border: 1px solid var(--line, #e5e7eb); border-radius: 8px; background: var(--bg, #fff); overflow: hidden; }
.pager-newer-older__btn { display: inline-flex; align-items: center; gap: 6px; height: 34px; padding: 0 14px 0 10px; border: 0; background: none; color: var(--fg, #111318); font: inherit; font-size: 13px; font-weight: 500; line-height: 1; white-space: nowrap; cursor: pointer; transition: background-color .15s; }
.pager-newer-older__btn + .pager-newer-older__btn { padding: 0 10px 0 14px; border-left: 1px solid var(--line, #e5e7eb); }
.pager-newer-older__btn:hover:not(:disabled) { background: var(--bg-2, #f4f5f7); }
.pager-newer-older__btn:active:not(:disabled) { background: color-mix(in srgb, var(--fg, #111318) 10%, var(--bg, #fff)); }
.pager-newer-older__btn:disabled { color: var(--muted, #6b7280); opacity: .5; cursor: not-allowed; }
.pager-newer-older__btn:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }''',
        note="Keyset pagination has no page numbers, only a direction. 'Newer' is disabled on the first page: the control stays in the layout so the pair never jumps.",
    ),
    dict(
        id="load-more",
        name="Load more",
        family="Cursor",
        tags=["load-more", "count", "button"],
        html=nav("load-more", [
            '<p class="pager-load-more__status">Showing <strong class="pager-load-more__n">25</strong> of 300</p>',
            f'<button class="pager-load-more__btn" type="button">Load 25 more{_DOWN}</button>',
        ]),
        css='''.pager-load-more { display: grid; justify-items: center; gap: 8px; }
.pager-load-more__status { margin: 0; color: var(--muted, #6b7280); font-size: 12px; font-variant-numeric: tabular-nums; }
.pager-load-more__n { color: var(--fg, #111318); font-weight: 600; }
.pager-load-more__btn { display: inline-flex; align-items: center; gap: 6px; height: 36px; padding: 0 16px 0 18px; border: 1px solid var(--line, #e5e7eb); border-radius: 999px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; font-size: 14px; font-weight: 500; line-height: 1; white-space: nowrap; cursor: pointer; transition: background-color .15s, border-color .15s; }
.pager-load-more__btn:hover:not(:disabled) { background: var(--bg-2, #f4f5f7); border-color: var(--muted, #6b7280); }
.pager-load-more__btn:active:not(:disabled) { transform: translateY(1px); }
.pager-load-more__btn:disabled { color: var(--muted, #6b7280); opacity: .5; cursor: not-allowed; }
.pager-load-more__btn:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }''',
        note="Tell people how much is loaded and how much the click adds. Disable the button and change its label when the last batch is in, instead of hiding it.",
    ),
    dict(
        id="infinite-sentinel",
        name="Infinite sentinel",
        family="Cursor",
        tags=["infinite", "loading", "sentinel"],
        html=nav("infinite-sentinel", [
            '<div class="pager-infinite-sentinel__row" role="status" aria-live="polite"><span class="pager-infinite-sentinel__spin" aria-hidden="true"></span>Loading more…</div>',
            '<button class="pager-infinite-sentinel__btn" type="button">Load manually</button>',
        ]),
        css='''.pager-infinite-sentinel { display: grid; justify-items: center; gap: 6px; width: 220px; padding: 10px 0; }
.pager-infinite-sentinel__row { display: inline-flex; align-items: center; gap: 8px; color: var(--muted, #6b7280); font-size: 13px; }
.pager-infinite-sentinel__spin { width: 14px; height: 14px; border: 2px solid var(--line, #e5e7eb); border-top-color: var(--accent, #2f62e8); border-radius: 50%; animation: pager-infinite-sentinel-turn .8s linear infinite; }
@keyframes pager-infinite-sentinel-turn { to { transform: rotate(360deg); } }
.pager-infinite-sentinel__btn { height: 28px; padding: 0 10px; border: 0; border-radius: 6px; background: none; color: var(--muted, #6b7280); font: inherit; font-size: 12px; font-weight: 500; text-decoration: underline; text-underline-offset: 3px; cursor: pointer; transition: color .15s, background-color .15s; }
.pager-infinite-sentinel__btn:hover { color: var(--fg, #111318); background: var(--bg-2, #f4f5f7); }
.pager-infinite-sentinel__btn:active { opacity: .8; }
.pager-infinite-sentinel__btn:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }
@media (prefers-reduced-motion: reduce) { .pager-infinite-sentinel__spin { animation: none; border-top-color: var(--line, #e5e7eb); border-bottom-color: var(--accent, #2f62e8); } }''',
        note="The row that sits at the end of an infinite list. role=status announces the load; the manual button is the keyboard and screen-reader escape hatch when scrolling cannot trigger it. Reduced motion shows a still two-tone ring.",
    ),
    # ---------------------------------------------------------------- Dense
    dict(
        id="table-footer",
        name="Table footer",
        family="Dense",
        tags=["table", "rows-per-page", "range"],
        wide=True,
        html=nav("table-footer", [
            '<label class="pager-table-footer__rows"><span class="pager-table-footer__text">Rows per page</span><select class="pager-table-footer__select"><option>10</option><option selected>25</option><option>50</option><option>100</option></select></label>',
            '<span class="pager-table-footer__range">1–25 of 300</span>',
            '<span class="pager-table-footer__arrows">', arrow("table-footer", "first", True), arrow("table-footer", "prev", True), arrow("table-footer", "next"), arrow("table-footer", "last"), "</span>",
        ]),
        css='''.pager-table-footer { box-sizing: border-box; display: flex; align-items: center; justify-content: flex-end; gap: 20px; width: 560px; max-width: 100%; height: 44px; padding: 0 8px 0 16px; border-top: 1px solid var(--line, #e5e7eb); color: var(--muted, #6b7280); font-size: 13px; }
.pager-table-footer__rows { display: inline-flex; align-items: center; gap: 8px; }
.pager-table-footer__select { height: 28px; padding: 0 24px 0 8px; border: 1px solid var(--line, #e5e7eb); border-radius: 6px; background: var(--bg, #fff); color: var(--fg, #111318); font: inherit; font-size: 13px; cursor: pointer; transition: border-color .15s; }
.pager-table-footer__select:hover { border-color: var(--muted, #6b7280); }
.pager-table-footer__range { min-width: 84px; text-align: right; color: var(--fg, #111318); font-variant-numeric: tabular-nums; }
.pager-table-footer__arrows { display: inline-flex; gap: 2px; }
.pager-table-footer__btn { display: inline-grid; place-items: center; width: 30px; height: 30px; border: 0; border-radius: 6px; background: none; color: var(--fg, #111318); cursor: pointer; transition: background-color .15s; }
.pager-table-footer__btn:hover:not(:disabled) { background: var(--bg-2, #f4f5f7); }
.pager-table-footer__btn:active:not(:disabled) { transform: translateY(1px); }
.pager-table-footer__btn:disabled { color: var(--muted, #6b7280); opacity: .4; cursor: not-allowed; }
.pager-table-footer__btn:focus-visible, .pager-table-footer__select:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }''',
        note="The data-grid standard: rows-per-page, a range in tabular figures, then first/prev/next/last. The range has a min-width so the arrows stay put when '1–25' becomes '276–300'.",
    ),
    dict(
        id="dense-footer",
        name="Dense footer",
        family="Dense",
        tags=["table", "30px", "numbers"],
        wide=True,
        html=nav("dense-footer", [
            '<span class="pager-dense-footer__range">Showing 51–75 of 1,240</span>',
            '<span class="pager-dense-footer__cells">', arrow("dense-footer", "prev"), *pages("dense-footer", [1, 2, 3, None, 50], 3), arrow("dense-footer", "next"), "</span>",
        ]),
        css=f'''.pager-dense-footer {{ box-sizing: border-box; display: flex; align-items: center; justify-content: space-between; gap: 12px; width: 560px; max-width: 100%; height: 30px; padding: 0 2px 0 10px; border-top: 1px solid var(--line, #e5e7eb); background: var(--bg-2, #f4f5f7); }}
.pager-dense-footer__range {{ color: var(--muted, #6b7280); font-size: 12px; font-variant-numeric: tabular-nums; white-space: nowrap; }}
.pager-dense-footer__cells {{ display: inline-flex; align-items: center; gap: 1px; }}
{_cell("dense-footer", 26, 4, 12)}
.pager-dense-footer__gap {{ display: inline-grid; place-items: center; min-width: 18px; color: var(--muted, #6b7280); font-size: 12px; }}
.pager-dense-footer__btn:hover:not(:disabled) {{ background: color-mix(in srgb, var(--fg, #111318) 8%, var(--bg-2, #f4f5f7)); }}
.pager-dense-footer__btn:active:not(:disabled) {{ background: color-mix(in srgb, var(--fg, #111318) 14%, var(--bg-2, #f4f5f7)); }}
.pager-dense-footer__btn[aria-current="page"] {{ background: var(--bg, #fff); color: var(--fg, #111318); box-shadow: 0 0 0 1px var(--line, #e5e7eb); font-weight: 600; }}
.pager-dense-footer__btn:disabled {{ color: var(--muted, #6b7280); opacity: .45; cursor: not-allowed; }}
.pager-dense-footer__btn:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }}''',
        note="A 30px bar for dense admin tables: 26px cells, 12px figures, the current page lifted on a white tile. The bar takes the raised surface colour so it separates from table rows.",
    ),
    dict(
        id="range-arrows",
        name="Range arrows",
        family="Dense",
        tags=["range", "compact", "inline"],
        html=nav("range-arrows", ['<span class="pager-range-arrows__range"><strong class="pager-range-arrows__n">1–25</strong> of 300</span>', arrow("range-arrows", "prev", True), arrow("range-arrows", "next")]),
        css='''.pager-range-arrows { display: inline-flex; align-items: center; gap: 2px; height: 28px; padding: 0 2px 0 10px; border: 1px solid var(--line, #e5e7eb); border-radius: 6px; background: var(--bg, #fff); }
.pager-range-arrows__range { margin-right: 6px; color: var(--muted, #6b7280); font-size: 12px; font-variant-numeric: tabular-nums; white-space: nowrap; }
.pager-range-arrows__n { color: var(--fg, #111318); font-weight: 600; }
.pager-range-arrows__btn { display: inline-grid; place-items: center; width: 24px; height: 22px; border: 0; border-radius: 4px; background: none; color: var(--fg, #111318); cursor: pointer; transition: background-color .15s; }
.pager-range-arrows__btn:hover:not(:disabled) { background: var(--bg-2, #f4f5f7); }
.pager-range-arrows__btn:active:not(:disabled) { background: color-mix(in srgb, var(--fg, #111318) 10%, var(--bg, #fff)); }
.pager-range-arrows__btn:disabled { color: var(--muted, #6b7280); opacity: .4; cursor: not-allowed; }
.pager-range-arrows__btn:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }''',
        note="The smallest honest pager: range plus two arrows in a 28px chip, for toolbars and card headers where a full pager would not fit. Targets are 24px; keep it for pointer-first screens.",
    ),
]
