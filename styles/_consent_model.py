"""Cookie consent, covered end to end: one anatomy (a named, non-modal region with two equal buttons, a quieter way
into the preferences, the categories as switches that all start off, a status line and a way back), six looks, every
state and the edge cases of asking for consent without a dark pattern. Rendered by render() here and, in the
browser, by src/assets/js/render-consent.js (a line-for-line port; tools/check.py compares the two).

Anatomy:  <section class="consent-{look}" aria-labelledby [lang] [dir] data-ug="consent" [data-consent-prefs="inline"] [data-state="saved"]>
            <form __form method="post">                                   Reject all and Accept all are its submit buttons
              <div __copy> [<h2 __title id>] <p __text> </div>
              <div __acts> <button __btn name="consent" value="reject"> <button __btn name="consent" value="accept"> </div>
            </form>
            [<details __fold [open]>                                      the preferences, without the script
              <summary __toggle>Choose cookies <svg __chev></summary>
              <dialog __prefs open aria-labelledby>                       in place until consent.js opens it with showModal()
                <form __pform method="post">
                  <h3 __ptitle id>
                  [<div __scroll role="group" aria-label tabindex="0">]   only with more than four categories
                  <ul __cats>
                    <li __cat> <p __row __row--fixed> <span __name>Necessary</span> <span __always>Always on</span> </p> [<p __desc>] </li>
                    <li __cat> <label __row> <span __name> <input __input type="checkbox" role="switch" name="cookies" value>
                                 <span __track aria-hidden> <span __thumb> </span> </label> [<p __desc id>] </li>  × each optional category
                  </ul>
                  <div __pacts> <button __save name="consent" value="custom">Save choices</button> <button __cancel type="button" hidden>Cancel</button> </div>
                </form>
              </dialog>
            </details>]
            <div __done> <svg __tick> <p __status role="status" data-reject data-accept data-custom> <button __reopen hidden>Cookie settings</button> </div>
          </section>
The markup alone is honest and complete: two forms that post the choice (consent=reject, consent=accept, or
consent=custom with a cookies=<category> for each switch that is on) and a native <details> for the preferences.
consent.js stops the post, opens the preferences as a modal dialog (or leaves them in place with
data-consent-prefs="inline"), says what was saved in the status line and fires "ug:consent" with the categories.
It sets no cookie and stores nothing: that is the site's job. Cancel and Cookie settings ship hidden, because
only the script can make them work.
"""
import html as _h
import re as _re

SVG = '<svg{c} aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {"chev": '<path d="m6 9 6 6 6-6"/>',
         "tick": '<path d="m5 12 4 4L19 7"/>'}


def icon(name, cls="", size=16):
    return SVG.replace("{c}", f' class="{cls}"' if cls else "").replace("{s}", str(size)).replace("{p}", ICONS[name])


_HIDE = "position: absolute; width: 1px; height: 1px; margin: 0; padding: 0; overflow: hidden; clip-path: inset(50%); white-space: nowrap;"
_PARTS4 = ("btn", "save", "cancel", "reopen")
# in place (inside the open <details>) the summary already says what this is; as a modal dialog the heading shows
IN_PLACE = ".{c}__prefs:not(:modal) .{c}__ptitle { " + _HIDE + " }"

# ------------------------------------------------------------------ looks (the skin over the anatomy)
# root: the look's variables and surface, written into the root rule (--_bg fill, --_fg ink, --_mut muted ink, --_edge
# control edges at 3:1, --_line dividers, --_ring focus, --_on / --_onfg a switch that is on, --_w width, --_r and
# --_bw the buttons' corner and border, --_bbg / --_bfg / --_bbd the fill, ink and border that Reject all and Accept
# all share, --_bhv their hover). dock: where --docked pins it. rules: its own CSS, {c} = the block and {r} = the
# region's root. m: the model it starts from. at: a pattern's region is a part of a larger block ("__bar").
LOOKS = [
    dict(id="bar", name="Bottom bar", family="Bar",
         root=("--_w: 760px; --_bbg: var(--fg, #111318); --_bfg: var(--bg, #ffffff); --_bbd: var(--fg, #111318); --_bhv: var(--fg-hover, #2a2d36); "
               "padding: calc(16px * var(--_k)) calc(24px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 16px; box-shadow: 0 12px 32px -16px rgba(16, 24, 40, .3);"),
         rules=[IN_PLACE],
         note="The reference: the message at the start, Reject all and Accept all as two identical ink buttons at the end, and Choose cookies as an underlined link after them. Add the --docked class to pin it to the bottom of the window; the page behind stays usable."),
    dict(id="card", name="Corner card", family="Card", dock="margin-inline: auto 0;",
         root=("--_w: 360px; --_r: 10px; padding: calc(24px * var(--_k)) calc(24px * var(--_k)) calc(16px * var(--_k)); "
               "border: 1px solid var(--line, #e5e7eb); border-radius: 16px; box-shadow: 0 16px 40px -20px rgba(16, 24, 40, .35);"),
         rules=[".{c}__form, .{c}__copy, .{c}__acts { flex-basis: 100%; } .{c}__title { font-size: 17px; line-height: 24px; }",
                '.{c}__fold { flex: 1 1 100%; text-align: center; } .{c}__prefs { text-align: start; } .{r}[data-state="saved"] { padding-block-end: calc(24px * var(--_k)); }',
                IN_PLACE],
         note="A small card for a bottom corner: a heading, the message, then two outlined buttons that split the width in half, so neither can be the bigger one. Choose cookies sits centred under them. With --docked it floats in the end corner."),
    dict(id="band", name="Top band", family="Inline", dock="position: sticky; inset-block: 0 auto; inset-inline: 0; max-width: 100%; margin: 0;",
         root=("--_w: 880px; --_bg: var(--bg-2, #f4f5f7); --_mut: color-mix(in srgb, var(--fg, #111318) 76%, var(--bg-2, #f4f5f7)); --_r: 999px; --_bw: 1.5px; --_bbd: var(--fg, #111318); "
               "padding: calc(10px * var(--_k)) calc(20px * var(--_k)); border-block-end: 1px solid var(--line, #e5e7eb); font-size: 13px;"),
         rules=[".{c}__copy { display: block; } .{c}__title, .{c}__text { display: inline; font-size: 13px; line-height: 20px; }",
                ".{c}__btn, .{c}__save, .{c}__cancel, .{c}__reopen { min-height: 36px; padding: 4px 14px; font-size: 13px; } .{c}__toggle { min-height: 36px; }",
                IN_PLACE],
         note="A tinted band in the page's flow, above the header: it pushes the page down and covers nothing, so there is no overlay to get wrong. The heading and the message run on as one line of text, with two outlined pill buttons at the end."),
    dict(id="split", name="Split panel", family="Panel", m=dict(inline=True, open=True),
         root=("--_w: 680px; --_r: 10px; --_bbg: var(--accent, #2f62e8); --_bfg: var(--on-accent, #ffffff); --_bbd: var(--accent, #2f62e8); "
               "--_bhv: color-mix(in srgb, var(--accent, #2f62e8) 84%, var(--fg, #111318)); container-type: inline-size; "
               "padding: calc(24px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 20px;"),
         rules=[".{c}__form { flex: 1 1 260px; align-self: stretch; flex-direction: column; align-items: stretch; justify-content: space-between; } .{c}__copy, .{c}__acts { flex: none; } "
                ".{c}__title { font-size: 20px; line-height: 26px; letter-spacing: -.01em; }",
                ".{c}__fold, .{c}__fold[open]:not(:has(.{c}__prefs:modal)) { flex: 1 1 300px; align-self: flex-start; }",
                "@container (min-width: 620px) { .{c}__fold { padding-inline-start: calc(20px * var(--_k)); border-inline-start: 1px solid var(--_line); } }",
                IN_PLACE],
         note="Both steps at once: the message and the two equal accent buttons on one side, the categories open on the other, every switch off. For sites whose visitors expect to choose. The preferences stay in place (data-consent-prefs=\"inline\") and the two halves stack in a narrow column."),
    dict(id="line", name="One line", family="Inverted", m=dict(compact=True),
         root=("--_bg: var(--fg, #111318); --_fg: var(--bg, #ffffff); --_mut: color-mix(in srgb, var(--bg, #ffffff) 90%, var(--fg, #111318)); "
               "--_edge: color-mix(in srgb, var(--bg, #ffffff) 84%, var(--fg, #111318)); --_line: color-mix(in srgb, var(--bg, #ffffff) 32%, var(--fg, #111318)); "
               "--_ring: var(--bg, #ffffff); --_on: var(--bg, #ffffff); --_onfg: var(--fg, #111318); --_w: 720px; --_r: 999px; "
               "padding-block: calc(8px * var(--_k)); padding-inline: calc(22px * var(--_k)) calc(16px * var(--_k)); border-radius: 28px; font-size: 13px;"),
         rules=[".{c}__title { " + _HIDE + " } .{c}__text { color: var(--_fg); }",
                ".{c}__btn, .{c}__save, .{c}__cancel, .{c}__reopen { min-height: 36px; padding: 4px 14px; font-size: 13px; } .{c}__toggle { min-height: 36px; }",
                IN_PLACE],
         note="The page's colours swapped, in a pill: one short sentence, two outlined buttons of the same size and Choose cookies, on one line where there is room. The heading stays in the markup for screen readers. Fill and ink both come from the tokens, so they flip together."),
    dict(id="brutalist", name="Brutalist", family="Playful", dock="margin-inline: auto 0;",
         root=("--_bg: color-mix(in srgb, var(--bg, #ffffff) 90%, #ffcd05); --_mut: var(--fg, #111318); --_edge: var(--fg, #111318); --_line: var(--fg, #111318); "
               "--_on: var(--fg, #111318); --_onfg: var(--bg, #ffffff); --_r: 0px; --_bw: 2px; --_bbg: var(--bg, #ffffff); --_w: 400px; "
               "padding: calc(20px * var(--_k)) calc(20px * var(--_k)) calc(12px * var(--_k)); border: 2px solid var(--fg, #111318); box-shadow: 5px 5px 0 var(--fg, #111318); "
               "font-family: ui-monospace, SFMono-Regular, Menlo, monospace;"),
         rules=['.{c}__form, .{c}__copy, .{c}__acts { flex-basis: 100%; } .{c}__title { letter-spacing: .04em; text-transform: uppercase; } .{r}[data-state="saved"] { padding-block-end: calc(20px * var(--_k)); }',
                ".{c}__btn, .{c}__save, .{c}__reopen { box-shadow: 3px 3px 0 var(--_fg); }",
                ".{c}__btn:hover { border-color: var(--_fg); background: var(--_fg); color: var(--_bg); }",
                ".{c}__btn:active, .{c}__save:active, .{c}__reopen:active { translate: 2px 2px; box-shadow: 1px 1px 0 var(--_fg); }",
                ".{c}__track { border-width: 2px; border-radius: 0; } .{c}__thumb { width: 16px; height: 16px; border-radius: 0; } "
                ".{r} .{c}__prefs:modal { border: 2px solid var(--_fg); border-radius: 0; box-shadow: 6px 6px 0 var(--_fg); }",
                IN_PLACE],
         note="A hard frame and a hard shadow on a warm fill that follows the page's theme, in monospace: a capital heading and two square buttons with the same frame, the same shadow and the same width. For internal tools and products with a personality."),
]
FAMILIES = ["Bar", "Card", "Inline", "Panel", "Inverted", "Playful"]


def look_css(L):
    c = f"consent-{L['id']}"
    r = c + L.get("at", "")
    btn = lambda suffix="": ", ".join(f".{c}__{p}{suffix}" for p in _PARTS4)
    lines = [
        f".{r} {{ --_k: var(--density, 1); --_bg: var(--bg, #ffffff); --_fg: var(--fg, #111318); --_mut: var(--muted, #666e7b); --_edge: var(--muted, #666e7b); --_line: var(--line, #e5e7eb); "
        f"--_ring: var(--accent, #2f62e8); --_on: var(--accent, #2f62e8); --_onfg: var(--on-accent, #ffffff); --_r: 8px; "
        f"position: relative; box-sizing: border-box; display: flex; flex-wrap: wrap; align-items: center; gap: 0 calc(20px * var(--_k)); width: var(--_w, 440px); max-width: 100%; "
        f"background: var(--_bg); color: var(--_fg); font-size: 14px; line-height: 20px; text-align: start; {L['root']} }}",
        # not a wall: in the page's flow as copied. --docked pins it to the window and leaves the page behind usable
        f".{r}--docked {{ position: fixed; z-index: 20; inset-block-end: 16px; inset-inline: 16px; max-width: calc(100% - 32px); max-height: calc(100dvh - 32px); margin-inline: auto; overflow-y: auto;{' ' + L['dock'] if L.get('dock') else ''} }}",
        f".{c}__form {{ flex: 1 1 320px; display: flex; flex-wrap: wrap; align-items: center; gap: calc(12px * var(--_k)) calc(20px * var(--_k)); min-width: 0; margin: 0; }}",
        f".{c}__copy {{ flex: 999 1 240px; display: grid; gap: 4px; min-width: 0; }} .{c}__title {{ margin: 0; font-size: 15px; font-weight: 600; line-height: 22px; letter-spacing: -.01em; overflow-wrap: anywhere; }} "
        f".{c}__text {{ margin: 0; color: var(--_mut); overflow-wrap: anywhere; }}",
        # equal weight: Reject all and Accept all are one class in two equal columns, so neither can be larger or louder.
        # Beside the message the pair keeps its own width; on a row of its own it fills the row
        f".{c}__acts {{ flex: 1 1 auto; display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 8px; min-width: 0; }}",
        f"{btn()} {{ box-sizing: border-box; display: inline-flex; align-items: center; justify-content: center; min-height: max(36px, calc(40px * var(--_k))); margin: 0; padding: 6px 12px; "
        f"border: var(--_bw, 1px) solid var(--_edge); border-radius: var(--_r); background: transparent; color: var(--_fg); font: inherit; font-size: 14px; font-weight: 600; line-height: 20px; "
        f"text-align: center; overflow-wrap: anywhere; cursor: pointer; transition: background-color .15s, border-color .15s; }}",
        f".{c}__btn {{ border-color: var(--_bbd, var(--_edge)); background: var(--_bbg, transparent); color: var(--_bfg, var(--_fg)); }}",
        f".{c}__btn:hover {{ border-color: var(--_bhv, var(--_fg)); background: var(--_bhv, color-mix(in srgb, var(--_fg) 10%, transparent)); }}",
        f".{c}__save:hover, .{c}__cancel:hover, .{c}__reopen:hover {{ border-color: var(--_fg); background: color-mix(in srgb, var(--_fg) 10%, transparent); }}",
        f"{btn(':active')} {{ translate: 0 1px; box-shadow: inset 0 0 0 2px currentColor; }}",
        f"{btn(':focus-visible')}, .{c}__toggle:focus-visible, .{c}__scroll:focus-visible {{ outline: 2px solid var(--_ring); outline-offset: 2px; }}",
        f".{c}__cancel {{ border-color: transparent; text-decoration: underline; text-underline-offset: 3px; }} .{c}__cancel[hidden], .{c}__reopen[hidden] {{ display: none; }}",
        # the preferences: a native <details>; the third, quieter action is its summary
        f".{c}__fold {{ flex: 0 1 auto; min-width: 0; }} .{c}__fold[open]:not(:has(.{c}__prefs:modal)) {{ flex-basis: 100%; }}",
        # the fold's own grow animation would hold the modal dialog at no size for its first quarter second, so it
        # opens late and takes no focus: while the dialog is modal the fold's content is simply there
        f".{c}__fold:has(.{c}__prefs:modal)::details-content {{ block-size: auto; transition: none; }}",
        f".{c}__toggle {{ display: inline-flex; align-items: center; gap: 4px; min-height: max(36px, calc(40px * var(--_k))); border-radius: 4px; font-weight: 600; text-decoration: underline; "
        f"text-underline-offset: 3px; cursor: pointer; list-style: none; }} .{c}__toggle::-webkit-details-marker {{ display: none; }}",
        f".{c}__toggle:hover {{ text-decoration-thickness: 2px; }}",
        f".{c}__toggle:active {{ color: var(--_mut); }}",
        f".{c}__chev {{ flex: none; transition: rotate .15s; }} .{c}__fold[open] .{c}__chev {{ rotate: 180deg; }}",
        # in place inside the <details> until consent.js opens it with showModal(): then it is a dialog over the page.
        # The modal rule names the region first, so a page's own "dialog[open]" rule can't undo it
        f".{c}__prefs {{ position: static; box-sizing: border-box; width: 100%; max-width: none; margin: 0; padding: calc(8px * var(--_k)) 0 calc(12px * var(--_k)); border: 0; background: transparent; color: inherit; }}",
        # closing is immediate: once it stops being modal the dialog has its in-place style, which must never show over the page
        f".{c}__prefs:not([open]) {{ display: none; }} .{r} .{c}__prefs:not([open]) {{ transition: none; }}",
        f".{r} .{c}__prefs:modal {{ position: fixed; inset: 0; width: min(440px, calc(100% - 32px)); max-height: calc(100dvh - 32px); margin: auto; padding: calc(24px * var(--_k)); overflow: auto; "
        f"overscroll-behavior: contain; border: 1px solid var(--_line); border-radius: 16px; background: var(--_bg); color: var(--_fg); box-shadow: 0 24px 48px -16px rgba(16, 24, 40, .4); }}",
        f".{c}__prefs::backdrop {{ background: rgba(15, 17, 21, .5); }}",
        f".{c}__pform {{ display: grid; gap: calc(12px * var(--_k)); margin: 0; }} .{c}__ptitle {{ margin: 0; font-size: 16px; font-weight: 600; line-height: 22px; letter-spacing: -.01em; overflow-wrap: anywhere; }}",
        # many categories scroll inside a named, focusable region; position: relative keeps the hidden inputs inside its clip
        f".{c}__scroll {{ position: relative; max-height: calc(236px * var(--_k)); overflow-y: auto; overscroll-behavior: contain; padding-inline-end: 8px; border-block: 1px solid var(--_line); border-radius: 4px; }}",
        f".{c}__cats {{ display: grid; margin: 0; padding: 0; list-style: none; }} .{c}__cat {{ padding-block: calc(12px * var(--_k)); border-block-start: 1px solid var(--_line); }} "
        f".{c}__cat:first-child {{ border-block-start: 0; }}",
        f".{c}__row {{ position: relative; display: flex; align-items: center; justify-content: space-between; gap: 12px; min-height: 36px; margin: 0; font-weight: 600; cursor: pointer; }} "
        f".{c}__row--fixed {{ cursor: auto; }} .{c}__name {{ min-width: 0; overflow-wrap: anywhere; }}",
        # necessary cookies are a line of text, not a ticked box
        f".{c}__always {{ flex: none; color: var(--_mut); font-size: 13px; font-weight: 500; white-space: nowrap; }} "
        f".{c}__desc {{ margin: 2px 0 0; padding-inline-end: 52px; color: var(--_mut); font-size: 13px; line-height: 18px; overflow-wrap: anywhere; }}",
        # the switch: a native checkbox with role="switch" laid over its row; off is a hollow track, on a filled one with the thumb at the end
        f".{c}__input {{ position: absolute; inset: 0; width: 100%; height: 100%; margin: 0; opacity: 0; cursor: pointer; }}",
        f".{c}__track {{ flex: none; box-sizing: border-box; display: inline-flex; align-items: center; width: 40px; height: 24px; padding: 2px; border: 1.5px solid var(--_edge); border-radius: 999px; "
        f"transition: background-color .15s, border-color .15s; }}",
        f".{c}__thumb {{ width: 17px; height: 17px; border-radius: 50%; background: var(--_edge); transition: translate .15s, background-color .15s; }}",
        f".{c}__row:hover .{c}__track {{ border-color: var(--_fg); }}",
        f".{c}__input:checked + .{c}__track {{ border-color: var(--_on); background: var(--_on); }} .{c}__input:checked + .{c}__track .{c}__thumb {{ translate: 16px 0; background: var(--_onfg); }} "
        f".{c}__input:checked + .{c}__track:dir(rtl) .{c}__thumb {{ translate: -16px 0; }}",
        f".{c}__input:focus-visible + .{c}__track {{ outline: 2px solid var(--_ring); outline-offset: 2px; }}",
        f".{c}__pacts {{ display: flex; flex-wrap: wrap; align-items: center; gap: 8px; }}",
        # after a choice: what was saved, in words, and the way to change it
        f".{c}__done {{ flex: 1 1 100%; display: flex; flex-wrap: wrap; align-items: center; gap: 8px 10px; min-width: 0; }} .{c}__tick {{ display: none; flex: none; }} "
        f".{c}__status {{ flex: 1 1 12em; min-width: 0; margin: 0; font-weight: 600; overflow-wrap: anywhere; }}",
        f'.{r}[data-state="saved"] .{c}__form, .{r}[data-state="saved"] .{c}__toggle {{ display: none; }} .{r}[data-state="saved"] .{c}__tick {{ display: block; }}',
    ]
    lines += [x.replace("{c}", c).replace("{r}", r) for x in L["rules"]]
    lines += [
        f"@media (pointer: coarse) {{ {btn()}, .{c}__toggle, .{c}__row {{ min-height: 44px; }} }}",
        f"@media (prefers-reduced-motion: reduce) {{ {btn()}, .{c}__track, .{c}__thumb, .{c}__chev {{ transition: none; }} {btn(':active')} {{ translate: none; }} }}",
        f"@media (forced-colors: active) {{ .{r}, .{r} .{c}__prefs:modal {{ border: 1px solid CanvasText; }} {btn()} {{ border: 1px solid ButtonText; box-shadow: none; }} "
        f".{c}__track {{ forced-color-adjust: none; border-color: ButtonText; background: Canvas; }} .{c}__thumb {{ forced-color-adjust: none; background: ButtonText; }} "
        f".{c}__input:checked + .{c}__track {{ border-color: Highlight; background: Highlight; }} .{c}__input:checked + .{c}__track .{c}__thumb {{ background: HighlightText; }} "
        f"{btn(':focus-visible')}, .{c}__toggle:focus-visible, .{c}__scroll:focus-visible, .{c}__input:focus-visible + .{c}__track {{ outline-color: Highlight; }} }}",
    ]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
# Every category here is invented and neutral. A category: its key (the checkbox's value), its name, what it is for.
CATS = [["preferences", "Preferences", "Remember your language and theme."],
        ["analytics", "Analytics", "Count visits, so we can see which pages work."],
        ["marketing", "Marketing", "Show our adverts on other sites."]]
BASE = dict(
    title="Cookies",
    text="We use cookies to keep you signed in. With your permission, we also use them to measure visits.",
    brief="We'd like to use cookies to measure visits.",
    reject="Reject all", accept="Accept all", choose="Choose cookies",
    prefs_title="Cookie preferences", cats_label="Cookie categories",
    necessary="Necessary", always="Always on", necessary_text="Keep you signed in and remember this choice. They can't be switched off.",
    cats=CATS, save="Save choices", cancel="Cancel", settings="Cookie settings",
    s_reject="Saved: only necessary cookies", s_accept="Saved: all cookies", s_custom="Saved: {list}", list_and=" and ",
    action="/cookies",
    on=[], open=False, inline=False, compact=False, state="", choice="reject", nojs=False,
    title_on=True, prefs_on=True, desc_on=True,
)


def esc(s):
    return _h.escape(str(s))


def render(look, m, uid="cookies"):
    """HTML for one look in one state. m is BASE, then the look's own model, then the content, the Preferences
    choice, the state and the parts. uid starts every id (the heading that names the region, the heading that names
    the preferences, each category's description): two consent regions on a page need two uids."""
    m = {**BASE, **look.get("m", {}), **m}
    c = f"consent-{look['id']}"
    saved = m.get("state") == "saved"
    keys = [x[0] for x in m["cats"]]
    if saved and m["choice"] == "accept":
        on = keys
    elif saved and m["choice"] == "reject":
        on = []
    else:
        on = [k for k in keys if k in m["on"]]
    attrs = [f'class="{c}{look.get("at", "")}"']
    attrs.append(f'aria-labelledby="{uid}-title"' if m.get("title_on") else f'aria-label="{esc(m["title"])}"')
    if m.get("lang"):
        attrs.append(f'lang="{m["lang"]}"')
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    if not m.get("nojs"):
        attrs.append('data-ug="consent"')
    if m.get("inline"):
        attrs.append('data-consent-prefs="inline"')
    if saved:
        attrs.append('data-state="saved"')
    tag = look.get("tag", "section")
    out = [f'<{tag} {" ".join(attrs)}>']
    out.append(f'  <form class="{c}__form" method="post" action="{esc(m["action"])}">')
    out.append(f'    <div class="{c}__copy">')
    if m.get("title_on"):
        out.append(f'      <h2 class="{c}__title" id="{uid}-title">{esc(m["title"])}</h2>')
    out.append(f'      <p class="{c}__text">{esc(m["brief"] if m.get("compact") else m["text"])}</p>')
    out.append("    </div>")
    out.append(f'    <div class="{c}__acts">')
    out.append(f'      <button class="{c}__btn" type="submit" name="consent" value="reject">{esc(m["reject"])}</button>')
    out.append(f'      <button class="{c}__btn" type="submit" name="consent" value="accept">{esc(m["accept"])}</button>')
    out.append("    </div>")
    out.append("  </form>")
    if m.get("prefs_on"):
        out.append(f'  <details class="{c}__fold"{" open" if m.get("open") and not saved else ""}>')
        out.append(f'    <summary class="{c}__toggle">{esc(m["choose"])}{icon("chev", c + "__chev")}</summary>')
        out.append(f'    <dialog class="{c}__prefs" open aria-labelledby="{uid}-prefs">')
        out.append(f'      <form class="{c}__pform" method="post" action="{esc(m["action"])}">')
        out.append(f'        <h3 class="{c}__ptitle" id="{uid}-prefs">{esc(m["prefs_title"])}</h3>')
        scroll = len(keys) > 3
        if scroll:
            out.append(f'        <div class="{c}__scroll" role="group" aria-label="{esc(m["cats_label"])}" tabindex="0">')
        out.append(f'        <ul class="{c}__cats">')
        out.append(f'          <li class="{c}__cat">')
        out.append(f'            <p class="{c}__row {c}__row--fixed"><span class="{c}__name">{esc(m["necessary"])}</span><span class="{c}__always">{esc(m["always"])}</span></p>')
        if m.get("desc_on"):
            out.append(f'            <p class="{c}__desc">{esc(m["necessary_text"])}</p>')
        out.append("          </li>")
        for key, name, text in m["cats"]:
            by = f' aria-describedby="{uid}-{key}"' if m.get("desc_on") else ""
            out.append(f'          <li class="{c}__cat">')
            out.append(f'            <label class="{c}__row"><span class="{c}__name">{esc(name)}</span><input class="{c}__input" type="checkbox" role="switch" name="cookies" value="{esc(key)}"{by}'
                       f'{" checked" if key in on else ""}><span class="{c}__track" aria-hidden="true"><span class="{c}__thumb"></span></span></label>')
            if m.get("desc_on"):
                out.append(f'            <p class="{c}__desc" id="{uid}-{key}">{esc(text)}</p>')
            out.append("          </li>")
        out.append("        </ul>")
        if scroll:
            out.append("        </div>")
        out.append(f'        <div class="{c}__pacts">')
        out.append(f'          <button class="{c}__save" type="submit" name="consent" value="custom">{esc(m["save"])}</button>')
        out.append(f'          <button class="{c}__cancel" type="button" hidden>{esc(m["cancel"])}</button>')
        out.append("        </div>")
        out.append("      </form>")
        out.append("    </dialog>")
        out.append("  </details>")
    said = ""
    if saved:
        if not on:
            said = m["s_reject"]
        elif len(on) == len(keys):
            said = m["s_accept"]
        else:
            names = [m["necessary"]] + [x[1] for x in m["cats"] if x[0] in on]
            said = m["s_custom"].replace("{list}", ", ".join(names[:-1]) + m["list_and"] + names[-1])
    out.append(f'  <div class="{c}__done">')
    out.append(f'    {icon("tick", c + "__tick")}<p class="{c}__status" role="status" data-reject="{esc(m["s_reject"])}" data-accept="{esc(m["s_accept"])}" '
               f'data-custom="{esc(m["s_custom"])}">{esc(said)}</p>')
    out.append(f'    <button class="{c}__reopen" type="button"{"" if saved else " hidden"}>{esc(m["settings"])}</button>')
    out.append("  </div>")
    out.append(f"</{tag}>")
    return "\n".join(out)


def named(html):
    """The region has a name; Reject all and Accept all are two submit buttons of one class, side by side in one
    group, each with text; every button has text; every checkbox is a role="switch" inside a <label> that holds its
    name; no hidden input carries a choice; the preferences are a <dialog> with a name; and there is one status line."""
    root = _re.match(r"<\w+ [^>]*>", html)
    if not root or not _re.search(r'aria-(labelledby|label)="[^"]+"', root.group(0)):
        return False
    pair = _re.findall(r'<button class="([^"]+)" type="submit" name="consent" value="(reject|accept)">([^<]*)</button>', html)
    if [p[1] for p in pair] != ["reject", "accept"] or pair[0][0] != pair[1][0] or not all(p[2].strip() for p in pair):
        return False
    for b in _re.findall(r"<button\b[^>]*>.*?</button>", html, flags=_re.S):
        if not _re.sub(r"<[^>]+>", "", b).strip():
            return False
    labels = _re.findall(r"<label\b[^>]*>.*?</label>", html, flags=_re.S)
    inputs = _re.findall(r"<input\b[^>]*>", html)
    if len(inputs) != len(labels) or any('type="checkbox" role="switch"' not in i for i in inputs):
        return False
    if any(not _re.search(r'__name">[^<\s]', x) or x.count("<input") != 1 for x in labels):
        return False
    for d in _re.findall(r"<dialog\b[^>]*>", html):
        if not _re.search(r'aria-(labelledby|label)="[^"]+"', d):
            return False
    return html.count('role="status"') == 1


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = ("[hidden]", "--docked", "repeat(2, minmax(0, 1fr))", ":checked", ":dir(rtl)", "__prefs:modal", "::backdrop", "__prefs:not([open])", "__fold[open]",
                '[data-state="saved"]', ":hover", ":active", "focus-visible", "pointer: coarse", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
OPEN = dict(open=True)
SAVED = dict(state="saved", choice="reject")
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="pressed", name="Pressed", m={}, force="active"),
    dict(id="preferences", name="Preferences", m=OPEN),
    dict(id="on", name="Switch on", m=dict(open=True, on=["analytics"])),
    dict(id="saved", name="Saved", m=SAVED),
]
PARITY_STATES = ("default", "preferences", "on", "saved")
# Hover and Pressed are drawn on Reject all, Focus on Accept all: one button at a time, each of the pair in turn
FORCE_FIRST = ("__btn", "__btn", {"focus": ":nth-child(2)"})

SIX = CATS + [["media", "Embedded media", "Play videos and show maps that other sites host."],
              ["support", "Support chat", "Remember your conversation with our support team."]]
CONTENT = [
    dict(id="long", name="Long text", m=dict(
        title="Cookies and similar technologies on this site and in our apps",
        text="We use cookies and local storage to keep you signed in, remember what is in your basket and protect your account. With your permission, we also use them to measure visits across our site and apps, and to show our adverts on other sites.",
        brief="We'd like to use cookies to measure visits across our site and apps, and to show our adverts on other sites.",
        reject="Reject all optional cookies", accept="Accept all optional cookies", choose="Choose which cookies to allow",
        cats=[["preferences", "Preferences and personalisation", "Remember your language, theme, region and the layout you chose for your dashboard."],
              ["analytics", "Analytics and performance", "Count visits and measure how pages load, so we can see which pages work and fix the ones that don't."],
              ["marketing", "Marketing and advertising", "Show our adverts on other sites and measure whether they brought you here."]])),
    dict(id="translated", name="Translated (German)", m=dict(
        lang="de", text="Wir verwenden Cookies, damit Sie angemeldet bleiben. Mit Ihrer Erlaubnis messen wir damit auch die Besuche.",
        brief="Wir möchten mit Cookies die Besuche messen.",
        reject="Alle ablehnen", accept="Alle akzeptieren", choose="Cookies auswählen",
        prefs_title="Cookie-Einstellungen", cats_label="Cookie-Kategorien",
        necessary="Notwendig", always="Immer aktiv", necessary_text="Halten Sie angemeldet und merken sich diese Auswahl. Sie lassen sich nicht abschalten.",
        cats=[["preferences", "Präferenzen", "Merken sich Ihre Sprache und Ihr Design."],
              ["analytics", "Statistik", "Zählen Besuche, damit wir sehen, welche Seiten funktionieren."],
              ["marketing", "Marketing", "Zeigen unsere Anzeigen auf anderen Websites."]],
        save="Auswahl speichern", cancel="Abbrechen", settings="Cookie-Einstellungen",
        s_reject="Gespeichert: nur notwendige Cookies", s_accept="Gespeichert: alle Cookies", s_custom="Gespeichert: {list}", list_and=" und ")),
    dict(id="rtl", name="Right to left (Arabic)", m=dict(
        lang="ar", dir="rtl", title="ملفات تعريف الارتباط",
        text="نستخدم ملفات تعريف الارتباط لإبقائك مسجّلًا للدخول. وبإذنك نستخدمها أيضًا لقياس الزيارات.",
        brief="نودّ استخدام ملفات تعريف الارتباط لقياس الزيارات.",
        reject="رفض الكل", accept="قبول الكل", choose="اختيار الملفات",
        prefs_title="تفضيلات ملفات تعريف الارتباط", cats_label="فئات ملفات تعريف الارتباط",
        necessary="الضرورية", always="مفعّلة دائمًا", necessary_text="تُبقيك مسجّلًا للدخول وتحفظ هذا الاختيار. لا يمكن إيقافها.",
        cats=[["preferences", "التفضيلات", "تحفظ لغتك ومظهر الموقع."],
              ["analytics", "التحليلات", "تحصي الزيارات لنعرف أي الصفحات تفيد."],
              ["marketing", "التسويق", "تعرض إعلاناتنا على مواقع أخرى."]],
        save="حفظ الاختيارات", cancel="إلغاء", settings="إعدادات ملفات تعريف الارتباط",
        s_reject="تم الحفظ: الملفات الضرورية فقط", s_accept="تم الحفظ: كل الملفات", s_custom="تم الحفظ: {list}", list_and=" و")),
]

CONTROLS = [
    dict(id="prefs", name="Preferences open", default="look", options=[
        dict(id="look", name="As the look has them", m={}),
        dict(id="dialog", name="In a dialog", m=dict(inline=False)),
        dict(id="inline", name="In place", m=dict(inline=True))]),
]

PARTS = [
    dict(id="title", name="Heading", on=True, m=dict(title_on=True), off=dict(title_on=False)),
    dict(id="prefs", name="Choose cookies", on=True, m=dict(prefs_on=True), off=dict(prefs_on=False)),
    dict(id="desc", name="Category descriptions", on=True, m=dict(desc_on=True), off=dict(desc_on=False)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Reject all and Accept all", "always a pair, always equal")
WIDTH_LABEL = "Container width"
ANATOMY_DEMO = dict(open=True, on=["analytics"])
ANATOMY_BOX = "__acts"
ANATOMY_SIDES = {"__title": "top", "__text": "left", "__btn": "top", "__toggle": "right", "__name": "left", "__always": "right", "__track": "right",
                 "__desc": "left", "__save": "left", "__status": "left"}
ANATOMY_PICK = {"__btn": 0, "__name": 1, "__track": 0, "__desc": 1}   # one of the pair, one category
JS = dict(file="consent.js", parts=["*"], required=True,
          note="Without the script the buttons post their form and Choose cookies opens in place. It sets no cookie and stores nothing: listen for ug:consent and save the choice yourself. The dialog, the status line and Cookie settings need",
          facts="stops the form posting, opens the preferences as a modal dialog and returns focus, says what was saved in a status line and fires ug:consent with the categories. It sets no cookie and stores nothing")


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the Preferences choice, then state, then the parts switched on.
    The page's render-consent.js composes the same way; tools/check.py compares the two."""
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
    """What render-consent.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[{k: L[k] for k in ("id", "at", "tag", "m") if k in L} for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
_LONG, _DE, _AR = CONTENT[0]["m"], CONTENT[1]["m"], CONTENT[2]["m"]
EDGES = [
    dict(id="equal-weight", title="Two equal buttons", why="A filled Accept beside a grey Reject link is the commonest dark pattern on the web: it steers people to yes, and regulators treat it as no consent at all.",
         rule="Reject all and Accept all are the same element with the same class, in two equal columns: same size, same weight, same fill, side by side, in every look and every state. Choose cookies is the third, quieter action. Nothing here can make one of the pair louder.",
         ms=[{}]),
    dict(id="nothing-preticked", title="Every switch starts off", why="A box that is already ticked is a choice somebody else made. Consent has to be something the person does.",
         rule="Every optional category starts off, and no checked attribute is in the copied code. Save choices saves exactly what the switches show, so saving without touching anything is the same as Reject all.",
         ms=[OPEN]),
    dict(id="necessary-explained", title="Necessary, in words", why="A ticked, greyed-out box for necessary cookies looks like a choice that was taken away, and says nothing about why.",
         rule="Necessary cookies are not a control. They are a line of text: the name, “Always on”, and what they do (“Keep you signed in and remember this choice”). Only cookies the site can't work without belong there.",
         ms=[OPEN]),
    dict(id="not-a-wall", title="Not a wall", why="A modal that blocks the page until someone answers is pressure, and it locks out anyone who can't operate it.",
         rule="The banner is a region with a name, not a dialog: the page behind it scrolls, links work and focus is never trapped. As copied it sits in the page's flow; the --docked class pins it to the window. Only the preferences open as a dialog, and only when asked.",
         ms=[{}]),
    dict(id="focus-order", title="Met early, never forced", why="A banner fixed to the bottom of the window is usually last in the markup, so a keyboard or screen reader user reaches it after the whole page, or never.",
         rule="Put the region first in the <body>, before the header: it is the first thing Tab reaches and a screen reader lists it as a region named Cookies, wherever CSS places it on screen. It never takes focus when the page loads.",
         ms=[{}]),
    dict(id="close-is-not-yes", title="No close button", why="An × on a consent banner is ambiguous, and sites read it as yes. So is scrolling, or carrying on.",
         rule="There is no close button. The banner stays until one of the three actions is used, and nothing else counts as an answer: not scrolling, not following a link, not waiting. If your design needs an ×, make it do exactly what Reject all does and say so in its name.",
         ms=[{}]),
    dict(id="reopen", title="A way back", why="Consent that can't be withdrawn as easily as it was given isn't consent, and people do change their minds.",
         rule="After a choice the banner gives way to one line and a Cookie settings button, which opens the preferences with the switches as they were saved. Keep the same button in the footer of every page (the Footer settings row pattern).",
         ms=[SAVED]),
    dict(id="announce", title="Says what was saved", why="When the banner disappears without a word, people who can't see it go don't know whether their answer was taken, or which one.",
         rule="A role=\"status\" line that is in the markup from the start says the result in words: “Saved: only necessary cookies”, “Saved: all cookies”, or the names of what is on. The sentences are in data-reject, data-accept and data-custom, so they translate with the page.",
         ms=[SAVED, dict(state="saved", choice="custom", on=["analytics"])]),
    dict(id="long-text", title="Long text", why="Legal teams add sentences, and translated button labels run long. A fixed-height bar cuts them off.",
         rule="The heading and the message wrap; nothing is truncated. The two buttons stay in two equal columns and wrap their labels inside, so they stay the same size as each other however long the words are.",
         ms=[_LONG]),
    dict(id="many-categories", title="Six categories", why="A long list of categories pushes Save choices off a phone screen, and a scrolling area that keys can't reach traps the choices inside it.",
         rule="With more than four categories the list scrolls inside a region with a name (“Cookie categories”) and tabindex=\"0\", so the arrow keys scroll it; Save choices stays in view below it. Every switch inside is still a Tab stop.",
         ms=[dict(open=True, cats=SIX)]),
    dict(id="keyboard", title="Keys and focus", why="Custom switches and a dialog built from divs need every key rebuilt by hand, and focus is usually what gets lost.",
         rule="The buttons are buttons, each switch is a native checkbox with role=\"switch\" (Space toggles it), and Choose cookies is a <summary>. The preferences open with showModal(): the browser keeps focus inside, Esc closes them without saving and focus returns to Choose cookies. After a choice focus moves to Cookie settings.",
         ms=[dict(open=True, on=["preferences"])]),
    dict(id="no-script", title="Without the script", why="If the script is blocked or fails, a banner whose buttons do nothing can't be answered, and it never goes away.",
         rule="Reject all and Accept all are submit buttons of a form (consent=reject, consent=accept). Choose cookies is a native <details> holding a second form: Save choices posts consent=custom with cookies=analytics for each switch that is on. Cancel and Cookie settings ship hidden, since only the script can make them work.",
         ms=[dict(nojs=True, open=True)]),
    dict(id="translation", title="30% longer when translated", why="“Alle akzeptieren” is half as long again as “Accept all”. If one button grows and the other doesn't, the pair is no longer equal.",
         rule="The pair shares two equal columns, so both grow together. Every word the script uses comes from the markup: the status sentences are data attributes, and the list of names in “Gespeichert: Notwendig und Statistik” is joined by the browser in the region's lang.",
         ms=[dict(_DE, open=True)]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the reading order flips: a switch that still slides to the right for on now slides towards its label, and the pair's order reverses.",
         rule="Everything uses logical properties. Reject all stays first in reading order, the switch sits at the end of its row and its thumb travels the other way for on (:dir(rtl)).",
         ms=[dict(_AR, open=True, on=["analytics"])]),
    dict(id="narrow", title="Narrow columns", why="On a small phone a bar with three actions on one row doesn't fit, and stacking them usually puts Accept on top, in the thumb's reach.",
         rule="The message goes above and the pair stays side by side in two equal columns at any width, down to 240px; labels wrap inside the buttons. Choose cookies moves under them. On touch screens every button, the summary and each switch row is 44px tall.",
         ms=[dict(width="narrow")]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove fills, so a filled button pair loses its edges and a switch that is on looks the same as one that is off.",
         rule="The region and every button get a system-colour border. A switch is drawn in ButtonText on Canvas and turns Highlight when on, with its thumb at the other end: the state is a position as well as a colour. Focus rings use Highlight.",
         ms=[dict(open=True, on=["analytics"])]),
    dict(id="reduced-motion", title="Reduced motion", why="A banner that slides or bounces in is motion nobody asked for, on the first screen of a visit.",
         rule="The banner has no entrance animation. Only the preferences fade and settle as they open; under prefers-reduced-motion they open at once, the switch thumb changes side at once, the chevron doesn't turn and buttons don't move when pressed.",
         ms=[dict(open=True, on=["analytics"])]),
]

SPEC = dict(
    use=["Asking, on a first visit, whether a site may use cookies it doesn't strictly need: analytics, personalisation, marketing.",
         "Letting people see and change that choice later, from a Cookie settings button in the footer or in account settings."],
    avoid=[("A site that only uses necessary cookies", "no banner: say so on the cookies page, or use the Necessary only notice pattern"),
           ("Blocking the page until someone answers", "this banner as it is: a region beside the page, never a modal"),
           ("Asking permission for notifications, location or the camera", "the browser's own prompt, after a button that explains why"),
           ("Agreeing to terms when creating an account", "a checkbox in the sign-up form")],
    anatomy=[("Heading", "__title", "Optional", "Names the region (aria-labelledby). An <h2> as copied: set the level your page needs. When it is off the region has an aria-label."),
             ("Message", "__text", "Required", "One or two plain sentences: what is always used, and what you are asking for."),
             ("Reject all and Accept all", "__btn", "Required", "Two submit buttons of one class in two equal columns. The same size, weight and fill, always."),
             ("Choose cookies", "__toggle", "Optional", "The third, quieter action: the <summary> of a native <details>. consent.js opens its content as a dialog."),
             ("Category", "__name", "Required", "A neutral name for one purpose. The name is the switch's label."),
             ("Always on", "__always", "Required", "Necessary cookies are text, not a control: this says so, with the reason under it."),
             ("Switch", "__track", "Required", "A native checkbox with role=\"switch\", off by default. The thumb's side is the state."),
             ("Description", "__desc", "Optional", "What the category is for, in a sentence, linked to its switch with aria-describedby."),
             ("Save choices", "__save", "Required", "Saves exactly what the switches show."),
             ("Status", "__status", "Required", "A role=\"status\" line that says what was saved. Cookie settings beside it opens the preferences again.")],
    keys=[("Tab / Shift+Tab", "Moves through Reject all, Accept all and Choose cookies, in that order; in the preferences, through each switch, then Save choices and Cancel. The banner never holds focus in."),
          ("Enter or Space", "Presses the focused button. On Choose cookies it opens the preferences."),
          ("Space", "On a switch: turns the category on or off. Nothing is saved until Save choices."),
          ("Esc", "In the preferences: closes them without saving, puts the switches back as they were and returns focus to Choose cookies."),
          ("↑ ↓", "On the list of categories when it scrolls (more than four): scrolls it.")],
    sr=[("Arriving", "“Cookies, region.” Then the heading, the message and the buttons, in reading order. Nothing is announced when the page loads and focus isn't moved."),
        ("The pair", "“Reject all, button.” “Accept all, button.”"),
        ("Opening the preferences", "“Cookie preferences, dialog.” Focus lands on the first switch."),
        ("A switch", "“Analytics, switch, off. Count visits, so we can see which pages work.”"),
        ("Necessary", "Read as text: “Necessary. Always on. Keep you signed in and remember this choice. They can't be switched off.”"),
        ("After a choice", "Politely, once: “Saved: only necessary cookies.” Focus is on “Cookie settings, button.”")],
    responsive=[("Width", "Each look has its own width, from 360 to 880px, and never exceeds its container."),
                ("Wrapping", "The message goes above the actions when there isn't room beside them; the pair keeps two equal columns down to 240px."),
                ("Placement", "In the page's flow as copied. Add the --docked class to pin a look to the window: the bar and the panel along the bottom, the cards in the end corner, the band stuck to the top. It scrolls inside itself if it is taller than the window."),
                ("Touch", "Buttons are 40px tall (36px in the two compact looks), 44px where the pointer is coarse; each switch's whole row is its target."),
                ("Zoom 200%", "Text reflows and the banner grows; nothing is clipped. Docked, it never covers more than the window, and scrolls."),
                ("High contrast", "System colours for borders, buttons and switches; the state of a switch is also its thumb's side.")],
    dos=[(dict(reject="No thanks", accept="Accept all and continue"), "Don't make yes sound like the way forward and no like an afterthought.",
          {}, "Do word the pair the same way: Reject all, Accept all."),
         (dict(open=True, on=["preferences", "analytics", "marketing"]), "Don't open the preferences with the switches already on.",
          OPEN, "Do start every optional category off."),
         (dict(text="We value your privacy. We and our partners use cookies and similar technologies to improve your experience and for other purposes."), "Don't hide what you are asking behind legal language.",
          {}, "Do say what the cookies are for in one or two plain sentences."),
         (dict(prefs_on=False), "Don't offer all or nothing when you use several kinds of cookie.",
          {}, "Do give a third, quieter way to choose by category.")],
)
