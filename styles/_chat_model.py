"""Chat bubbles, covered end to end: one anatomy, six looks, three sizes, grouped or single messages, every delivery
state and the edge cases a conversation hits. Rendered by render() here and, in the browser, by
src/assets/js/render-chat.js (a line-for-line port; tools/check.py compares the two).

Anatomy:  <div class="chat-{look}[ --s|--l]" [lang] [dir]>
            <div __log role="log" aria-label="Conversation with Maya Chen" aria-live="polite">
              <ol __list>
                [<li __day><h3 __dayname><time>Today</time></h3></li>]
                [<li __unread><span __unreadtext>New messages</span></li>]
                <li __row __row--theirs|--mine __row--single|--first|--middle|--last[ __row--sending|--failed]>
                  [<span __avatar aria-hidden="true">MC</span>]                 (theirs only)
                  <div __main>
                    <p __name>Maya Chen</p>                                     (shown on the first of a run; read on every one)
                    <div __bubble[ __bubble--emoji|--deleted] tabindex="-1">  (tap or click: focus shows the actions)
                      [<p __quote><span __sr>Replying to </span><b __qname>…</b><span __qtext>…</span></p>]
                      <p __text[ __text--long]>text, <code __code>, <a __link dir="ltr"></p>
                      [<pre __pre tabindex="0" role="group" aria-label="Code block" dir="ltr"><code>…</code></pre>]
                      [<details __long><summary __show><span __more>Show more</span><span __less>Show less</span></summary></details>]
                      [<a __file href>svg <span __fname> <span __fsize></a>] [<span __image role="img" aria-label>]
                      [an attachment by type, in one of three states (see _att):
                         file    <a __file __file--card href><span __ftype __ftype--pdf|doc|sheet|zip|code>PDF</span><span __fbody><span __fname><span __fsize></span></a>
                                 loading: a <div>, with <span __bar role="progressbar"><span __barfill></span></span> and <button __fbtn> to cancel
                                 failed:  a <div>, with <span __fsize __ferr> saying why and, when it was sent to you, <button __retry>
                         image   <span __image[ __image--loading] role="img" aria-label>, or <div __image __image--failed> with the reason and Retry
                         video   <div __video><span __poster role="img" aria-label></span><button __play __vplay aria-label>svg</button><span __fsize __vdur>1:24</span></div>
                                 uploading: <div __video __video--loading><span __poster __poster--loading role="img"><span __spin></span></span>
                                            <span __vrow><span __fbody><span __fsize> <span __bar role="progressbar"></span><button __fbtn></span></div>
                                 failed:  <div __poster __poster--failed> with the reason and Retry
                         audio   <div __audio[ --loading|--failed]><button __play aria-label>svg</button><span __wave aria-hidden><i>×24</span><span __fsize __dur>0:42</span></div>]
                    </div>
                    <p __meta><time __time datetime>09:44</time> [<span __edited>Edited</span>]
                              [<span __status __status--{state}>svg <span>Read</span></span>] [<button __retry>Retry</button>]</p>
                    [<div __reactions role="group" aria-label="Reactions"><button __reaction aria-pressed aria-label>…</button></div>]
                    [<div __actions><button __act __act--react|--reply|--more aria-label>svg</button>×3</div>]
                  </div>
                </li>
              </ol>
            </div>
            [<div __typing>[<span __avatar>] <span __bubble __bubble--typing><span __dots aria-hidden> <span __dot>×3 </span><span __sr>Maya Chen is typing</span></span></div>]
          </div>
Only the log is live: new rows appended to it are read once, and the typing indicator sits outside it so it doesn't
interrupt. The actions are always in the tab order and show on hover and on :focus-within; the bubble's tabindex="-1"
lets a tap or click focus the message, which shows its actions on touch screens too. No script.
"""
import html as _h

SVG = '<svg{cls} aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {
    "smile": '<circle cx="12" cy="12" r="9"/><path d="M8.5 14.5a4.5 4.5 0 0 0 7 0"/><path d="M9 9.5h.01M15 9.5h.01"/>',
    "reply": '<path d="M9 15 4 10l5-5"/><path d="M4 10h10a6 6 0 0 1 0 12h-2"/>',
    "more": '<circle cx="5" cy="12" r="1"/><circle cx="12" cy="12" r="1"/><circle cx="19" cy="12" r="1"/>',
    "sent": '<path d="M20 6 9 17l-5-5"/>',
    "two": '<path d="m2 12.5 4.5 4.5L15 8.5"/><path d="m13 15.5 1.5 1.5L23 8.5"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "alert": '<circle cx="12" cy="12" r="9"/><path d="M12 8v5M12 16h.01"/>',
    "play": '<path d="M8 5.5v13l10.5-6.5z"/>',
    "x": '<path d="M6 6l12 12M18 6 6 18"/>',
    "file": '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5"/>',
}
STATUS_ICON = dict(sending="clock", sent="sent", delivered="two", read="two", failed="alert")


def icon(name, size=16, cls=""):
    return SVG.format(cls=f' class="{cls}"' if cls else "", s=size, p=ICONS[name])


# ------------------------------------------------------------------ looks (the skin over the anatomy)
# vars: the look's own values for the private variables (mine and theirs fill, ink and edge, corner, edge width).
# rules: the look's own CSS, with {c} for its class.
_SR = "position: absolute; width: 1px; height: 1px; margin: 0; padding: 0; overflow: hidden; clip-path: inset(50%); white-space: nowrap;"
_LAST_ONLY = (".{c}__row--first .{c}__meta:not(:has(.{c}__status)):not(:has(.{c}__edited)), "
              ".{c}__row--middle .{c}__meta:not(:has(.{c}__status)):not(:has(.{c}__edited)) { " + _SR + " }")

LOOKS = [
    dict(id="classic", name="Classic", family="Bubbles", vars="", rules=[
        ".{c}__row--theirs.{c}__row--last .{c}__bubble, .{c}__row--theirs.{c}__row--single .{c}__bubble { border-end-start-radius: 4px; }",
        ".{c}__row--mine.{c}__row--last .{c}__bubble, .{c}__row--mine.{c}__row--single .{c}__bubble { border-end-end-radius: 4px; }",
        ".{c}__row--last .{c}__bubble:not(.{c}__bubble--emoji):not(.{c}__bubble--deleted)::after, .{c}__row--single .{c}__bubble:not(.{c}__bubble--emoji):not(.{c}__bubble--deleted)::after { content: \"\"; position: absolute; inset-block-end: calc(-1 * var(--_bw)); inset-inline-start: var(--_ts); inset-inline-end: var(--_te); width: 8px; height: 10px; background: inherit; clip-path: var(--_tail); }",
        ".{c}__row--theirs { --_ts: -7px; --_te: auto; --_tail: polygon(100% 0, 100% 100%, 0 100%); } .{c}__row--mine { --_ts: auto; --_te: -7px; --_tail: polygon(0 0, 100% 100%, 0 100%); } .{c}:dir(rtl) .{c}__bubble::after { transform: scaleX(-1); }"],
     note="Your messages filled with the accent, theirs on a soft surface, each run ending in a small tail on the sender's side. The everyday messenger look; the tail and the side say who wrote it before the colour does."),
    dict(id="stack", name="Rounded stack", family="Bubbles", vars="--_r: 20px; --_mbg: var(--fg, #111318); --_mfg: var(--bg, #ffffff);", rules=[
        ".{c}__row--theirs.{c}__row--first .{c}__bubble { border-end-start-radius: 6px; } .{c}__row--theirs.{c}__row--last .{c}__bubble { border-start-start-radius: 6px; }",
        ".{c}__row--theirs.{c}__row--middle .{c}__bubble { border-start-start-radius: 6px; border-end-start-radius: 6px; }",
        ".{c}__row--mine.{c}__row--first .{c}__bubble { border-end-end-radius: 6px; } .{c}__row--mine.{c}__row--last .{c}__bubble { border-start-end-radius: 6px; }",
        ".{c}__row--mine.{c}__row--middle .{c}__bubble { border-start-end-radius: 6px; border-end-end-radius: 6px; }",
        _LAST_ONLY],
     note="Round bubbles that join into one shape per run: the corners on the sender's side tighten between messages, and the time shows once, under the last. Yours in solid ink, so it holds in any brand."),
    dict(id="flat", name="Flat rows", family="Rows", vars="--_mbg: transparent; --_tbg: transparent; --_mfg: var(--fg, #111318); --_av: 36px; --_r: 0px; --_px: 0px; --_py: 0px; --_bw: 0px;", rules=[
        ".{c}__row.{c}__row--mine { justify-content: flex-start; } .{c}__row { align-items: flex-start; padding: calc(4px * var(--_k)) calc(8px * var(--_k)); border-radius: 6px; } .{c}__row--mine .{c}__main { margin-inline-start: calc(var(--_av) * var(--_k) + 8px * var(--_k)); }",
        ".{c}__row:hover { background: var(--bg-2, #f4f5f7); }",
        ".{c}__main { display: grid; grid-template-columns: auto 1fr; align-items: baseline; column-gap: 8px; flex: 1 1 auto; max-width: none; } .{c}__bubble, .{c}__reactions { grid-column: 1 / -1; } .{c}__meta { grid-column: 2; grid-row: 1; margin: 0; }",
        ".{c}__name { padding: 0; color: var(--fg, #111318); font-size: calc(14px * var(--_fk)); font-weight: 650; line-height: 20px; letter-spacing: -.01em; } .{c} .{c}__row--mine.{c}__row--first .{c}__name, .{c} .{c}__row--mine.{c}__row--single .{c}__name { position: static; width: auto; height: auto; overflow: visible; clip-path: none; white-space: normal; }",
        ".{c}__avatar { border-radius: 8px; } .{c}__row--first .{c}__avatar { visibility: visible; } .{c}__row--last .{c}__avatar { visibility: hidden; }",
        ".{c}__row--failed .{c}__bubble { padding-inline-start: 10px; border-inline-start: 3px solid var(--danger, #b42318); } .{c} .{c}__bubble--deleted { padding-block: 2px; }",
        ".{c}__main { position: static; } .{c}__actions, .{c}__row--mine .{c}__actions { inset-block-start: -24px; inset-inline-start: auto; inset-inline-end: 4px; } .{c}__typing { gap: 8px; padding-inline: 8px; }",
        _LAST_ONLY.replace("__row--first ", "__row--last ")],
     note="No bubbles: avatar, name and time on one line and the text under it, like a team chat. Every message sits on the same side, so it reads fast in busy channels; a run of messages shows the name once."),
    dict(id="outline", name="Outline", family="Bubbles", vars="--_mbg: transparent; --_tbg: transparent; --_mfg: var(--fg, #111318); --_medge: var(--accent, #2f62e8); --_tedge: var(--muted, #666e7b); --_bw: 1.5px; --_r: 16px;", rules=[
        ".{c}__row--theirs.{c}__row--first .{c}__bubble, .{c}__row--theirs.{c}__row--single .{c}__bubble { border-start-start-radius: 3px; }",
        ".{c}__row--mine.{c}__row--first .{c}__bubble, .{c}__row--mine.{c}__row--single .{c}__bubble { border-start-end-radius: 3px; }"],
     note="Lines instead of fills: grey around theirs, the accent around yours, one sharp corner where each run starts. Quiet next to dense data, and every edge keeps 3:1."),
    dict(id="minimal", name="Minimal", family="Rows", vars="--_mbg: var(--bg-2, #f4f5f7); --_mfg: var(--fg, #111318); --_tbg: transparent; --_r: 18px;", rules=[
        ".{c}__row--theirs { --_px: 0px; } .{c}__row--theirs .{c}__main { max-width: 100%; } .{c}__row--theirs .{c}__bubble { padding-block: 2px; }",
        ".{c}__avatar { align-self: flex-start; } .{c}__row--first .{c}__avatar { visibility: visible; } .{c}__row--last .{c}__avatar { visibility: hidden; }"],
     note="Only your messages sit in a soft pill; replies are plain text at full width. For assistants and support answers, where the reply is long and the question is short."),
    dict(id="brutalist", name="Brutalist", family="Playful",
         vars="--_mbg: #ffd23f; --_mfg: #111318; --_tbg: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); --_medge: var(--fg, #111318); --_tedge: var(--fg, #111318); --_bw: 2px; --_r: 0px; --_shadow: 3px 3px 0 var(--fg, #111318); font-family: ui-monospace, \"SF Mono\", Menlo, monospace;",
         rules=[
        ".{c}__avatar { border: 2px solid var(--fg, #111318); border-radius: 0; background: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); }",
        ".{c}__actions, .{c}__reaction, .{c}__retry { border: 2px solid var(--fg, #111318); border-radius: 0; box-shadow: 2px 2px 0 var(--fg, #111318); } .{c}__act { border-radius: 0; }",
        ".{c}__reaction[aria-pressed=\"true\"] { border-color: var(--fg, #111318); background: #ffd23f; color: #111318; }"],
     note="Thick edges, hard shadows and a yellow fill for yours, set in monospace. Lines follow the theme's ink, so it holds on light and dark; for products with a personality, one per screen."),
]
FAMILIES = ["Bubbles", "Rows", "Playful"]


def look_css(L):
    c = f"chat-{L['id']}"
    ring = "outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px;"
    mono = 'font-family: ui-monospace, "SF Mono", Menlo, monospace;'
    lines = [
        f".{c} {{ --_k: var(--density, 1); --_fk: 1; --_av: 28px; --_r: 18px; --_bw: 1px; --_px: 14px; --_py: 10px; --_mbg: var(--accent, #2f62e8); --_mfg: var(--on-accent, #ffffff); --_medge: transparent; --_tbg: var(--bg-2, #f4f5f7); --_tfg: var(--fg, #111318); --_tedge: transparent; box-sizing: border-box; width: 100%; max-width: 560px; color: var(--fg, #111318); font-size: calc(14px * var(--_fk)); line-height: 20px; }}",
    ]
    if L["vars"]:
        lines.append(f".{c} {{ {L['vars']} }}")
    lines += [
        f".{c}__list {{ display: flex; flex-direction: column; gap: calc(4px * var(--_k)); margin: 0; padding: 0; list-style: none; }}",
        # who wrote it is read on every message, shown on the first of a run
        f".{c}__sr, .{c}__row--mine .{c}__name, .{c}__row--middle .{c}__name, .{c}__row--last .{c}__name {{ {_SR} }}",
        f".{c}__row {{ position: relative; display: flex; align-items: flex-end; gap: calc(8px * var(--_k)); }} .{c}__row--first:not(:first-child), .{c}__row--single:not(:first-child) {{ margin-block-start: calc(12px * var(--_k)); }}",
        f".{c}__row--theirs, .{c}__typing {{ --_bg: var(--_tbg); --_ink: var(--_tfg); --_edge: var(--_tedge); }} .{c}__row--mine {{ --_bg: var(--_mbg); --_ink: var(--_mfg); --_edge: var(--_medge); justify-content: flex-end; }}",
        f".{c}__row--sending, .{c}__row--failed {{ --_bg: color-mix(in srgb, var(--_mbg) 22%, var(--bg, #ffffff)); --_ink: var(--fg, #111318); }} .{c}__row--failed {{ --_edge: var(--danger, #b42318); }}",
        f".{c}__avatar {{ display: grid; flex: none; place-items: center; box-sizing: border-box; width: calc(var(--_av) * var(--_k)); height: calc(var(--_av) * var(--_k)); border-radius: 50%; background: var(--bg-2, #f4f5f7); box-shadow: inset 0 0 0 1px var(--line, #e5e7eb); color: var(--fg, #111318); font-size: 11px; font-weight: 600; line-height: 1; }} .{c}__row--first .{c}__avatar, .{c}__row--middle .{c}__avatar {{ visibility: hidden; }}",
        f".{c}__main {{ display: flex; flex-direction: column; align-items: flex-start; min-width: 0; max-width: 78%; position: relative; }} .{c}__row--mine .{c}__main {{ align-items: flex-end; }}",
        f".{c}__name {{ margin: 0 0 2px; padding-inline: calc(var(--_px) * var(--_k)); color: var(--muted, #666e7b); font-size: calc(12px * var(--_fk)); font-weight: 600; line-height: 16px; overflow-wrap: anywhere; }}",
        # the bubble: fill, ink and edge come from the side (and the state), so a look only sets the variables
        f".{c}__bubble {{ position: relative; box-sizing: border-box; max-width: 100%; min-width: 0; padding: calc(var(--_py) * var(--_k)) calc(var(--_px) * var(--_k)); border: var(--_bw) solid var(--_edge); border-radius: var(--_r); background: var(--_bg); color: var(--_ink); box-shadow: var(--_shadow, none); overflow-wrap: anywhere; }}",
        f".{c}__row--sending .{c}__bubble {{ border-style: dashed; }} .{c}__text {{ margin: 0; white-space: pre-line; }} .{c}__text--long {{ display: -webkit-box; -webkit-box-orient: vertical; -webkit-line-clamp: 4; overflow: hidden; }} .{c}__bubble:has(.{c}__long[open]) .{c}__text--long {{ display: block; -webkit-line-clamp: none; }}",
        f".{c} .{c}__bubble--emoji {{ padding: 0; border-color: transparent; background: none; box-shadow: none; color: var(--fg, #111318); font-size: 32px; line-height: 40px; }} .{c} .{c}__bubble--deleted {{ border-style: dashed; border-color: var(--muted, #666e7b); background: none; box-shadow: none; color: var(--muted, #666e7b); font-style: italic; }}",
        # what can sit in a bubble: a quote, links, inline code, a code block that scrolls, Show more, a file, an image
        f".{c}__quote {{ display: grid; margin: 0 0 calc(6px * var(--_k)); padding: calc(4px * var(--_k)) calc(8px * var(--_k)); border-inline-start: 3px solid currentColor; border-radius: 4px; background: color-mix(in srgb, var(--_bg) 86%, var(--fg, #111318)); font-size: calc(13px * var(--_fk)); line-height: 18px; }} .{c}__qname {{ font-weight: 600; }} .{c}__qtext {{ display: -webkit-box; -webkit-box-orient: vertical; -webkit-line-clamp: 2; overflow: hidden; }}",
        f".{c}__link {{ color: inherit; font-weight: 500; text-decoration: underline; text-underline-offset: 2px; }} .{c}__code {{ padding: 1px 4px; border-radius: 4px; background: color-mix(in srgb, var(--_bg) 82%, var(--fg, #111318)); {mono} font-size: .9em; }}",
        f".{c}__link:hover, .{c}__show:hover {{ text-decoration-thickness: 2px; }}",
        f".{c}__main:has(.{c}__pre), .{c}__bubble:has(.{c}__pre) {{ width: 100%; }} .{c}__pre {{ contain: inline-size; max-width: 100%; margin: calc(6px * var(--_k)) 0 0; padding: calc(8px * var(--_k)) calc(12px * var(--_k)); overflow-x: auto; border-radius: 8px; background: color-mix(in srgb, var(--_bg) 86%, var(--fg, #111318)); {mono} font-size: calc(12px * var(--_fk)); line-height: 18px; white-space: pre; }}",
        f".{c}__long {{ margin-block-start: 2px; }} .{c}__show {{ display: inline-flex; align-items: center; min-height: 24px; border-radius: 4px; font-weight: 600; text-decoration: underline; text-underline-offset: 2px; list-style: none; cursor: pointer; }} .{c}__show::-webkit-details-marker {{ display: none; }} .{c}__long[open] .{c}__more, .{c}__long:not([open]) .{c}__less {{ display: none; }}",
        f".{c}__file {{ display: flex; flex-wrap: wrap; align-items: center; gap: 2px 8px; box-sizing: border-box; min-height: max(24px, calc(40px * var(--_k))); margin-block-start: calc(6px * var(--_k)); padding: calc(8px * var(--_k)) calc(12px * var(--_k)); border-radius: 12px; background: color-mix(in srgb, var(--_bg) 86%, var(--fg, #111318)); color: inherit; text-decoration: none; }} .{c}__file > svg {{ flex: none; }} .{c}__fname {{ min-width: 0; font-weight: 600; overflow-wrap: anywhere; }} .{c}__fsize {{ font-size: calc(12px * var(--_fk)); white-space: nowrap; }}",
        f".{c}__file:hover {{ background: color-mix(in srgb, var(--_bg) 78%, var(--fg, #111318)); }}",
        f".{c}__image {{ display: block; width: min(220px, 100%); aspect-ratio: 4 / 3; margin-block-start: calc(6px * var(--_k)); border-radius: 12px; box-shadow: inset 0 0 0 1px #d0d5dd; background: linear-gradient(#2f62e8, #2f62e8) 12% 30% / 26% 22% no-repeat, linear-gradient(#e8590c, #e8590c) 62% 30% / 26% 22% no-repeat, linear-gradient(#067647, #067647) 12% 78% / 26% 22% no-repeat, linear-gradient(#6941c6, #6941c6) 62% 78% / 26% 22% no-repeat, #f8f9fb; }}",
        # an attachment by type: a card with a type tile, a name and one line of facts; while it moves, a bar and Cancel; when it fails, why
        f".{c}__file--card {{ flex-wrap: nowrap; gap: 12px; min-width: min(240px, 100%); }} .{c}__fbody {{ display: grid; flex: 1 1 auto; gap: 2px; min-width: 0; }} .{c}__file--card .{c}__fsize {{ white-space: normal; }} .{c}__main:has(.{c}__file--card, .{c}__audio) {{ max-width: 88%; }}",
        f".{c}__ftype {{ display: grid; flex: none; place-items: center; box-sizing: border-box; width: 36px; height: 40px; border-radius: 6px; background: var(--bg, #ffffff); box-shadow: inset 0 0 0 1px var(--line, #e5e7eb); color: var(--fg, #111318); font-size: 10px; font-weight: 700; letter-spacing: .02em; line-height: 1; }}",
        f".{c}__ftype--pdf {{ color: var(--danger, #b42318); }} .{c}__ftype--sheet {{ color: var(--success, #067647); }} .{c}__ftype--doc {{ color: var(--accent, #2f62e8); }} .{c}__ftype--zip {{ color: var(--warning, #b54708); }}",
        f".{c}__file--loading, .{c}__file--failed {{ cursor: default; }} .{c}__file--loading:hover {{ background: color-mix(in srgb, var(--_bg) 86%, var(--fg, #111318)); }} .{c}__file--loading:active, .{c}__file--failed:active {{ transform: none; }}",
        f".{c}__bar {{ display: block; height: 4px; margin-block-start: 4px; overflow: hidden; border-radius: 999px; background: color-mix(in srgb, currentColor 22%, transparent); }} .{c}__barfill {{ display: block; height: 100%; border-radius: inherit; background: currentColor; }}",
        # a failure sits on the page colour with a danger edge, so its words reach 4.5:1 on any bubble, yours or theirs
        f".{c} .{c}__file--failed, .{c} .{c}__audio--failed, .{c} .{c}__image--failed {{ background: var(--bg, #ffffff); box-shadow: inset 0 0 0 1px var(--danger, #b42318); color: var(--fg, #111318); }} .{c}__file--failed:hover {{ background: var(--bg, #ffffff); }}",
        f".{c}__ferr {{ color: var(--danger, #b42318); font-weight: 600; }}",
        f".{c}__fbtn, .{c}__play {{ display: grid; flex: none; place-items: center; box-sizing: border-box; width: max(24px, calc(32px * var(--_k))); height: max(24px, calc(32px * var(--_k))); padding: 0; border: 0; border-radius: 50%; background: color-mix(in srgb, currentColor 14%, transparent); color: inherit; cursor: pointer; transition: background-color .15s; }}",
        f".{c}__fbtn:hover, .{c}__play:hover {{ background: color-mix(in srgb, currentColor 26%, transparent); }}",
        f".{c}__audio {{ display: flex; align-items: center; gap: 10px; box-sizing: border-box; min-width: min(240px, 100%); min-height: max(24px, calc(44px * var(--_k))); margin-block-start: calc(6px * var(--_k)); padding: calc(8px * var(--_k)) calc(12px * var(--_k)); border-radius: 12px; background: color-mix(in srgb, var(--_bg) 86%, var(--fg, #111318)); }} .{c}__audio > svg {{ flex: none; color: var(--danger, #b42318); }} .{c}__audio--failed {{ flex-wrap: wrap; }}",
        f".{c}__wave {{ display: flex; flex: 1 1 auto; align-items: center; gap: 2px; height: 24px; min-width: 0; overflow: hidden; }} .{c}__wave > i {{ flex: 0 0 3px; height: 35%; border-radius: 2px; background: currentColor; opacity: .7; }} .{c}__wave > i:nth-child(3n + 1) {{ height: 70%; }} .{c}__wave > i:nth-child(4n + 2) {{ height: 100%; }} .{c}__wave > i:nth-child(5n) {{ height: 50%; }} .{c}__audio--loading .{c}__wave > i {{ opacity: .3; }}",
        f".{c}__image--loading, .{c}__image--failed {{ display: grid; place-items: center; align-content: center; gap: 6px; box-sizing: border-box; padding: 12px; box-shadow: inset 0 0 0 1px var(--line, #e5e7eb); background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); text-align: center; }} .{c}__image--failed > svg {{ color: var(--danger, #b42318); }}",
        # a video: a 16:9 frame (a drawn stand-in for the poster), Play on top of it, the length in a corner; an upload keeps the frame's shape
        f".{c}__video {{ position: relative; display: block; width: min(260px, 100%); margin-block-start: calc(6px * var(--_k)); }} .{c}__main:has(.{c}__video) {{ max-width: 88%; }}",
        f".{c}__poster {{ display: block; width: 100%; aspect-ratio: 16 / 9; border-radius: 12px; box-shadow: inset 0 0 0 1px #344054; background: radial-gradient(circle at 72% 34%, #fdb022 0 9%, transparent 9.5%), linear-gradient(to top, #101828 0 34%, transparent 34%), linear-gradient(160deg, #1d2939, #475467); }}",
        f".{c} .{c}__vplay {{ position: absolute; inset: 0; margin: auto; width: 44px; height: 44px; background: #ffffff; color: #101828; box-shadow: 0 1px 4px rgba(16, 24, 40, .4); }} .{c} .{c}__vplay:hover {{ background: #e4e7ec; }} .{c} .{c}__vplay:focus-visible {{ outline: 2px solid #ffffff; outline-offset: 2px; box-shadow: 0 0 0 2px #101828; }}",
        f".{c} .{c}__vdur {{ position: absolute; inset-block-end: 6px; inset-inline-end: 6px; padding: 1px 6px; border-radius: 4px; background: #101828; color: #ffffff; font-variant-numeric: tabular-nums; }}",
        f".{c}__poster--loading, .{c}__poster--failed {{ display: grid; place-items: center; align-content: center; gap: 6px; box-sizing: border-box; padding: 12px; box-shadow: inset 0 0 0 1px var(--line, #e5e7eb); background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); text-align: center; }} .{c} .{c}__poster--failed {{ width: min(260px, 100%); margin-block-start: calc(6px * var(--_k)); background: var(--bg, #ffffff); box-shadow: inset 0 0 0 1px var(--danger, #b42318); }} .{c}__poster--failed > svg {{ color: var(--danger, #b42318); }}",
        f".{c}__vrow {{ display: flex; align-items: center; gap: 10px; margin-block-start: 6px; }}",
        f".{c}__spin {{ box-sizing: border-box; width: 24px; height: 24px; border: 3px solid color-mix(in srgb, currentColor 22%, transparent); border-block-start-color: currentColor; border-radius: 50%; animation: {c}-spin .9s linear infinite; }} @keyframes {c}-spin {{ to {{ transform: rotate(1turn); }} }}",
        # time, edited and delivery status, under the bubble
        f".{c}__meta {{ display: flex; flex-wrap: wrap; align-items: center; gap: 2px 6px; margin: calc(2px * var(--_k)) 0 0; padding-inline: 2px; color: var(--muted, #666e7b); font-size: calc(12px * var(--_fk)); line-height: 16px; }} .{c}__time {{ font-variant-numeric: tabular-nums; white-space: nowrap; }} .{c}__edited {{ font-style: italic; }}",
        f".{c}__status {{ display: inline-flex; align-items: center; gap: 3px; white-space: nowrap; }} .{c}__status > svg {{ flex: none; }} .{c}__status--read > svg {{ color: var(--accent, #2f62e8); }} .{c}__status--sending {{ font-style: italic; }} .{c}__status--failed {{ color: var(--danger, #b42318); font-weight: 600; }}",
        f".{c}__retry {{ display: inline-flex; align-items: center; box-sizing: border-box; min-height: max(24px, calc(28px * var(--_k))); padding-inline: calc(8px * var(--_k)); border: 1px solid var(--danger, #b42318); border-radius: 6px; background: var(--bg, #ffffff); color: var(--danger, #b42318); font: inherit; font-weight: 600; white-space: nowrap; cursor: pointer; }}",
        f".{c}__retry:hover {{ background: color-mix(in srgb, var(--danger, #b42318) 8%, var(--bg, #ffffff)); }}",
        # reactions: real toggle buttons
        f".{c}__reactions {{ display: flex; flex-wrap: wrap; gap: 4px; margin-block-start: calc(4px * var(--_k)); }} .{c}__reaction {{ display: inline-flex; align-items: center; gap: 4px; box-sizing: border-box; min-height: max(24px, calc(28px * var(--_k))); padding-inline: calc(8px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 999px; background: var(--bg, #ffffff); color: var(--fg, #111318); font: inherit; font-size: calc(12px * var(--_fk)); font-weight: 600; font-variant-numeric: tabular-nums; cursor: pointer; transition: border-color .15s, background-color .15s; }}",
        f".{c}__reaction:hover {{ border-color: var(--muted, #666e7b); }}",
        f".{c}__reaction[aria-pressed=\"true\"] {{ border-color: var(--accent, #2f62e8); background: color-mix(in srgb, var(--accent, #2f62e8) 12%, var(--bg, #ffffff)); box-shadow: inset 0 0 0 1px var(--accent, #2f62e8); color: var(--fg, #111318); }}",
        # the actions: always in the tab order, shown on hover and while anything in the message has focus
        f".{c}__actions {{ position: absolute; inset-block-start: -26px; inset-inline-start: max(0px, 100% - 96px); z-index: 2; display: flex; gap: 2px; padding: 2px; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; background: var(--bg, #ffffff); box-shadow: var(--shadow-sm, 0 1px 2px rgba(16, 24, 40, 0.06)); opacity: 0; pointer-events: none; transition: opacity .15s; }} .{c}__row--mine .{c}__actions {{ inset-inline-start: auto; inset-inline-end: max(0px, 100% - 96px); }}",
        f".{c}__row:hover .{c}__actions, .{c}__row:focus-within .{c}__actions {{ opacity: 1; pointer-events: auto; }}",
        f".{c}__act {{ display: grid; place-items: center; box-sizing: border-box; width: max(24px, calc(28px * var(--_k))); height: max(24px, calc(28px * var(--_k))); padding: 0; border: 0; border-radius: 6px; background: none; color: var(--muted, #666e7b); cursor: pointer; transition: background-color .15s, color .15s; }} .{c}:dir(rtl) .{c}__act--reply > svg {{ transform: scaleX(-1); }}",
        f".{c}__act:hover {{ background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); }}",
        f".{c}__act:active, .{c}__reaction:active, .{c}__retry:active, .{c}__file:active {{ transform: translateY(1px); }}",
        f".{c}__fbtn:focus-visible, .{c}__play:focus-visible {{ outline: 2px solid currentColor; outline-offset: 2px; }} .{c}__play:disabled, .{c}__fbtn:disabled {{ opacity: .5; cursor: not-allowed; }}",
        f".{c}__act--react:focus-visible, .{c}__act--reply:focus-visible, .{c}__act--more:focus-visible, .{c}__reaction:focus-visible, .{c}__retry:focus-visible, .{c}__bubble:focus-visible {{ {ring} }}",
        f".{c}__file:focus-visible, .{c}__link:focus-visible, .{c}__show:focus-visible, .{c}__pre:focus-visible {{ outline: 2px solid currentColor; outline-offset: 2px; }}",
        f".{c}__act:disabled, .{c}__reaction:disabled, .{c}__retry:disabled {{ opacity: .5; cursor: not-allowed; }}",
        # typing, day and unread lines
        f".{c}__typing {{ display: flex; align-items: flex-end; gap: calc(8px * var(--_k)); margin-block-start: calc(10px * var(--_k)); }} .{c}__bubble--typing {{ display: inline-flex; align-items: center; min-height: 36px; }} .{c}__dots {{ display: inline-flex; gap: 4px; }}",
        f".{c}__dot {{ width: 6px; height: 6px; border-radius: 50%; background: currentColor; animation: {c}-dot 1.2s ease-in-out infinite; }} .{c}__dot:nth-child(2) {{ animation-delay: .15s; }} .{c}__dot:nth-child(3) {{ animation-delay: .3s; }}",
        f"@keyframes {c}-dot {{ 0%, 60%, 100% {{ opacity: .45; transform: none; }} 30% {{ opacity: 1; transform: translateY(-3px); }} }}",
        f".{c}__day, .{c}__unread {{ display: flex; align-items: center; gap: 12px; margin-block: calc(10px * var(--_k)) calc(2px * var(--_k)); color: var(--muted, #666e7b); font-size: calc(12px * var(--_fk)); font-weight: 600; line-height: 16px; }} .{c}__day::before, .{c}__day::after, .{c}__unread::after {{ content: \"\"; flex: 1 1 0; border-block-start: 1px solid var(--line, #e5e7eb); }}",
        f".{c}__dayname {{ margin: 0; font: inherit; }} .{c}__unread {{ color: var(--accent, #2f62e8); }} .{c}__unread::after {{ border-color: var(--accent, #2f62e8); }}",
        f".{c}--s {{ --_k: calc(.85 * var(--density, 1)); --_fk: .93; }} .{c}--l {{ --_k: calc(1.15 * var(--density, 1)); --_fk: 1.07; }} .{c}--l .{c}__act {{ width: 44px; height: 44px; }} .{c}--l .{c}__reaction, .{c}--l .{c}__retry, .{c}--l .{c}__show, .{c}--l .{c}__file {{ min-height: 44px; }} .{c}--l .{c}__fbtn, .{c}--l .{c}__play {{ width: 44px; height: 44px; }}",
    ]
    lines += [x.replace("{c}", c) for x in L["rules"]]
    lines += [
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__dot {{ animation: none; opacity: .5; }} .{c}__dot:nth-child(2) {{ opacity: .75; }} .{c}__dot:nth-child(3) {{ opacity: 1; }} .{c}__spin {{ animation: none; }} .{c}__actions, .{c}__act, .{c}__reaction, .{c}__fbtn, .{c}__play {{ transition: none; }} .{c}__act:active, .{c}__reaction:active, .{c}__retry:active, .{c}__file:active {{ transform: none; }} }}",
        f"@media (forced-colors: active) {{ .{c}__bubble, .{c}__actions, .{c}__reaction, .{c}__retry, .{c}__file, .{c}__quote {{ border-color: CanvasText; }} .{c}__bubble {{ border-width: max(1px, var(--_bw)); }} .{c}__row--failed .{c}__bubble {{ border-width: 3px; }} .{c}__reaction[aria-pressed=\"true\"] {{ forced-color-adjust: none; border-color: Highlight; background: Highlight; color: HighlightText; }} .{c}__dot, .{c}__image {{ forced-color-adjust: none; background: CanvasText; }} .{c}__day::before, .{c}__day::after, .{c}__unread::after {{ border-color: CanvasText; }} .{c}__audio, .{c}__ftype, .{c}__fbtn, .{c}__play {{ border: 1px solid CanvasText; }} .{c}__poster {{ border: 1px solid CanvasText; background: Canvas; color: CanvasText; }} .{c} .{c}__vplay {{ background: ButtonFace; color: ButtonText; }} .{c} .{c}__vdur {{ background: Canvas; color: CanvasText; border: 1px solid CanvasText; }} .{c}__image--loading, .{c}__image--failed {{ border: 1px solid CanvasText; background: Canvas; color: CanvasText; }} .{c}__barfill, .{c}__wave > i {{ forced-color-adjust: none; background: CanvasText; }} .{c}__bar {{ border: 1px solid CanvasText; }} }}",
    ]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model
def _code(s):
    return dict(code=s)


def _url(text, to):
    return dict(link=text, to=to)


def _plain(segs):
    return "".join(s if isinstance(s, str) else (s.get("code") if s.get("code") is not None else s["link"]) for s in segs)


EN = dict(
    label="Conversation with Maya Chen", them=("Maya Chen", "MC"), you="You",
    typing="Maya Chen is typing", react="Add reaction", reply="Reply", more="More actions", retry="Retry", reactions="Reactions",
    st=dict(sending="Sending", sent="Sent", delivered="Delivered", read="Read", failed="Not sent"),
    edited="Edited", deleted="This message was deleted", quoting="Replying to", show_more="Show more", show_less="Show less",
    code="Code block", today="Today", unread="New messages",
    m1=["Morning! Is the Q2 forecast ready for the 11:00 review?"],
    m2=["Finance also wants the regional split in it."],
    m3=["Done. The regional split is on the second tab."],
    m4=["Perfect, thanks. Sharing it with Theo now."],
    file=("Q2-forecast.xlsx", "48 KB"), thumbs="Thumbs up", thanks="Folded hands",
)
LONG = dict(EN, them=("Maya Chen-Okonkwo", "MC"), label="Conversation with Maya Chen-Okonkwo", typing="Maya Chen-Okonkwo is typing",
            m2=["The export is at ", _url("files.example/exports/2026/q2/regional-forecast_final_v3_approved-by-finance_DO-NOT-EDIT.xlsx", "files/regional-forecast"),
                " and the batch reference is QF8F2C91A7D44B0E6F3A9C1B2D7E8F0A5C."],
            file=("Q2-regional-forecast_final_v3_approved-by-finance_2026-12-20.xlsx", "48 KB"))
DE = dict(
    label="Unterhaltung mit Maya Chen", them=("Maya Chen", "MC"), you="Du",
    typing="Maya Chen schreibt", react="Reaktion hinzufügen", reply="Antworten", more="Weitere Aktionen", retry="Erneut senden", reactions="Reaktionen",
    st=dict(sending="Wird gesendet", sent="Gesendet", delivered="Zugestellt", read="Gelesen", failed="Nicht gesendet"),
    edited="Bearbeitet", deleted="Diese Nachricht wurde gelöscht", quoting="Antwort auf", show_more="Mehr anzeigen", show_less="Weniger anzeigen",
    code="Codeblock", today="Heute", unread="Neue Nachrichten",
    m1=["Guten Morgen! Ist die Q2-Prognose für die Besprechung um 11:00 fertig?"],
    m2=["Die Finanzabteilung möchte darin auch die Aufteilung nach Regionen sehen."],
    m3=["Erledigt. Die Aufteilung nach Regionen steht auf dem zweiten Tabellenblatt."],
    m4=["Perfekt, danke. Ich teile sie jetzt mit Theo."],
    file=("Q2-Prognose.xlsx", "48 KB"), thumbs="Daumen hoch", thanks="Gefaltete Hände",
)
AR = dict(
    label="محادثة مع مايا تشن", them=("مايا تشن", "م"), you="أنت",
    typing="مايا تشن تكتب", react="إضافة تفاعل", reply="ردّ", more="إجراءات أخرى", retry="إعادة المحاولة", reactions="التفاعلات",
    st=dict(sending="جارٍ الإرسال", sent="أُرسلت", delivered="تم التسليم", read="مقروءة", failed="لم تُرسل"),
    edited="معدّلة", deleted="تم حذف هذه الرسالة", quoting="ردًا على", show_more="عرض المزيد", show_less="عرض أقل",
    code="كتلة برمجية", today="اليوم", unread="رسائل جديدة",
    m1=["صباح الخير! هل توقعات الربع الثاني جاهزة لمراجعة الساعة 11:00؟"],
    m2=["يريد قسم المالية أيضًا التقسيم حسب المنطقة."],
    m3=["تم. التقسيم حسب المنطقة في الورقة الثانية."],
    m4=["ممتاز، شكرًا. سأشاركها مع ثيو الآن."],
    file=("Q2-forecast.xlsx", "48 كيلوبايت"), thumbs="إعجاب", thanks="شكر",
)


def _msg(mid, side, L, clock, text, **kw):
    name, ini = L["them"] if side == "theirs" else (L["you"], "")
    return dict(dict(id=mid, side=side, name=name, ini=ini, time=clock, iso=f"2026-12-20T{clock}", text=text), **kw)


def _data(L):
    """The conversation in one language: Maya asks about the forecast, you send it (with a quote, a file and reactions on hand)."""
    T = L["them"][0]
    msgs = [
        _msg("m1", "theirs", L, "09:41", L["m1"]),
        _msg("m2", "theirs", L, "09:42", L["m2"], reacts=[dict(e="👍", label=L["thumbs"], n=1, on=True)]),
        _msg("m3", "mine", L, "09:44", L["m3"], quote=dict(name=T, text=_plain(L["m2"])),
             file=dict(name=L["file"][0], size=L["file"][1], to="q2-forecast"),
             reacts=[dict(e="🙏", label=L["thanks"], n=1, on=False)], status="delivered"),
    ]
    out = {k: v for k, v in L.items() if not (len(k) == 2 and k[0] == "m" and k[1].isdigit()) and k not in ("file", "thumbs", "thanks")}
    return dict(out, msgs=msgs, arrive=_msg("m4", "theirs", L, "09:45", L["m4"]))


GROUP = [
    _msg("g1", "theirs", EN, "10:30", ["Quick update on the office move:"]),
    _msg("g2", "theirs", EN, "10:30", ["Movers arrive Monday at 8:00."]),
    _msg("g3", "theirs", EN, "10:31", ["Desks are labelled by team, so pack yours before Friday."]),
    _msg("g4", "theirs", EN, "10:31", ["New badges work from Tuesday."]),
    _msg("g5", "mine", EN, "10:33", ["Got it. I'll tell the support team."], status="read"),
]
EMOJI = [
    _msg("e1", "theirs", EN, "10:02", ["Theo joins the team on Monday."]),
    _msg("e2", "mine", EN, "10:03", ["🎉"], emoji=True, status="read"),
    _msg("e3", "theirs", EN, "10:03", ["👏👏👏"], emoji=True),
]
LONG_MSG = [
    _msg("l1", "theirs", EN, "10:10", ["Notes from the planning call:\nWe keep the 11:00 review on Thursdays until the end of June, and Finance joins for the "
                                       "first half hour. Regional leads send their numbers by Wednesday at 17:00 so the deck can be updated overnight. "
                                       "If a region misses the cut-off, we show last week's figures and flag them in the summary. Theo owns the deck "
                                       "from next week; I'll stay on as backup until the quarter closes."], long=True),
    _msg("l2", "mine", EN, "10:12", ["Thanks, that's clear."], status="read"),
]
CODE = [
    _msg("k1", "theirs", EN, "10:20", ["The import stops at row 12. Can you run ", _code("validate --strict"), " on the file first?"],
         pre="validate --strict --file q2-forecast.csv --report errors.json --fail-on warnings,errors --locale en-GB\nexit code 2: 3 errors, 1 warning"),
    _msg("k2", "mine", EN, "10:21", ["Running it now."], status="sent"),
]
ATTACH = [
    _msg("a1", "theirs", EN, "10:40", ["Here's the whiteboard from this morning."], image="Whiteboard photo: four boxes for the steps of the returns flow"),
    _msg("a2", "mine", EN, "10:41", ["And the written version:"], file=dict(name="returns-flow-v2.pdf", size="1.2 MB", to="returns-flow"), status="delivered"),
]


# ---- attachments by type. Each set shows the three states one file can be in: there, on its way, and failed.
# An attachment carries its own words (they describe one file), so a translation supplies its own sets.
def _file(k, badge, name, note, to):
    return dict(k=k, badge=badge, name=name, note=note, to=to)


def _moving(k, badge, name, pct, size):
    return dict(k=k, st="loading", badge=badge, name=name, pct=pct, note=f"Uploading · {pct}% of {size}",
                bar=f"Uploading {name}", cancel=f"Cancel upload of {name}")


def _broken(k, badge, name, err):
    return dict(k=k, st="failed", badge=badge, name=name, err=err)


def _three(pre, ready, moving, broken, says):
    return [
        _msg(pre + "1", "theirs", EN, "10:40", [says[0]], att=ready),
        _msg(pre + "2", "mine", EN, "10:41", [says[1]], att=moving, status="sending"),
        _msg(pre + "3", "mine", EN, "10:42", [says[2]], att=broken, status="failed"),
    ]


ATT_IMAGE = [
    _msg("i1", "theirs", EN, "10:40", ["Here's the whiteboard from this morning."],
         att=dict(k="image", alt="Whiteboard photo: four boxes for the steps of the returns flow")),
    _msg("i2", "theirs", EN, "10:41", ["And a close-up of step three."], att=dict(k="image", st="loading", alt="Image loading")),
    _msg("i3", "theirs", EN, "10:41", ["Plus the seating plan."], att=dict(k="image", st="failed", err="Image didn't load")),
]
ATT_AUDIO = [
    _msg("v1", "theirs", EN, "10:40", ["Easier to say than type:"], att=dict(k="audio", note="0:42", play="Play voice message, 42 seconds")),
    _msg("v2", "mine", EN, "10:41", ["My answer:"], att=dict(k="audio", st="loading", note="Uploading · 60%", play="Voice message, uploading"), status="sending"),
    _msg("v3", "theirs", EN, "10:42", ["One more thing:"], att=dict(k="audio", st="failed", err="Voice message didn't load")),
]
ATT_VIDEO = [
    _msg("m1", "theirs", EN, "10:40", ["Screen recording of the bug:"],
         att=dict(k="video", alt="Video: the returns form closing when Save is pressed", note="1:24", play="Play video, 1 minute 24 seconds")),
    _msg("m2", "mine", EN, "10:41", ["Here's what I see on my side."],
         att=dict(k="video", st="loading", alt="Video uploading", pct=35, note="Uploading · 35% of 48 MB", bar="Uploading returns-form-recording.mp4",
                  cancel="Cancel upload of returns-form-recording.mp4"), status="sending"),
    _msg("m3", "theirs", EN, "10:42", ["And the one from the phone."], att=dict(k="video", st="failed", err="Video didn't load")),
]
ATT_PDF = _three("p", _file("pdf", "PDF", "returns-policy-2026.pdf", "PDF · 14 pages · 1.2 MB", "returns-policy"),
                 _moving("pdf", "PDF", "supplier-contract-signed.pdf", 40, "3.4 MB"),
                 _broken("pdf", "PDF", "audit-report-full.pdf", "Too large: the limit is 25 MB"),
                 ("The policy we agreed on:", "Sending the signed contract.", "And the full audit report."))
ATT_DOC = _three("d", _file("doc", "DOC", "Onboarding-checklist.docx", "Word document · 6 pages · 84 KB", "onboarding-checklist"),
                 _moving("doc", "DOC", "Meeting-notes-March.docx", 75, "210 KB"),
                 _broken("doc", "DOC", "Team-handbook-draft.docx", "You went offline while it was uploading"),
                 ("Checklist for Theo's first week:", "My notes from the call.", "And the handbook draft."))
ATT_SHEET = _three("s", _file("sheet", "XLS", "Q2-forecast.xlsx", "Spreadsheet · 3 sheets · 48 KB", "q2-forecast"),
                   _moving("sheet", "XLS", "Regional-split-by-month.xlsx", 20, "1.8 MB"),
                   _broken("sheet", "CSV", "orders-export-2026-full.csv", "Too large: the limit is 25 MB"),
                   ("The forecast, with the regional split:", "Sending the monthly view.", "And the raw export."))
ATT_ZIP = _three("z", _file("zip", "ZIP", "brand-assets.zip", "ZIP archive · 42 files · 18.6 MB", "brand-assets"),
                 _moving("zip", "ZIP", "launch-screenshots.zip", 55, "9.2 MB"),
                 _broken("zip", "ZIP", "installer-build.zip", "This file type is blocked in your workspace"),
                 ("All the logos and fonts:", "Screenshots for the launch post.", "And the installer."))
ATT_CODE = _three("c", dict(_file("code", "PY", "import_orders.py", "Python · 48 lines · 2 KB", "import-orders"),
                            pre="def import_orders(path, strict=True):\n    rows = read_csv(path, locale=\"en-GB\")\n    return [validate(row, strict=strict) for row in rows]"),
                  _moving("code", "SQL", "migrate_orders_table.sql", 90, "6 KB"),
                  _broken("code", "SH", "deploy.sh", "Scripts can't be sent in this conversation"),
                  ("The import script, as it runs today:", "The migration that goes with it.", "And the deploy script."))
ATTACHMENTS = [("image", "Image", ATT_IMAGE), ("video", "Video", ATT_VIDEO), ("audio", "Voice message", ATT_AUDIO), ("pdf", "PDF", ATT_PDF), ("doc", "Document", ATT_DOC),
               ("sheet", "Spreadsheet", ATT_SHEET), ("zip", "ZIP archive", ATT_ZIP), ("code", "Code file", ATT_CODE)]

BASE = dict(data=_data(EN), avatars=True)


def esc(s):
    return _h.escape(str(s))


def _text(c, segs):
    out = ""
    for s in segs:
        if isinstance(s, str):
            out += esc(s)
        elif s.get("code") is not None:
            out += f'<code class="{c}__code">{esc(s["code"])}</code>'
        else:
            out += f'<a class="{c}__link" href="#{s["to"]}" dir="ltr">{esc(s["link"])}</a>'
    return out


def _att(c, a, D):
    """One attachment, by type (image, audio, or a file card) and state (ready, loading, failed)."""
    k, st = a["k"], a.get("st", "ready")
    retry = f'<button class="{c}__retry" type="button">{esc(D["retry"])}</button>'
    if k == "image":
        if st == "loading":
            return f'<span class="{c}__image {c}__image--loading" role="img" aria-label="{esc(a["alt"])}"><span class="{c}__spin" aria-hidden="true"></span></span>'
        if st == "failed":
            return f'<div class="{c}__image {c}__image--failed">{icon("alert", 20)}<span class="{c}__fsize {c}__ferr">{esc(a["err"])}</span>{retry}</div>'
        return f'<span class="{c}__image" role="img" aria-label="{esc(a["alt"])}"></span>'
    if k == "video":
        if st == "failed":
            return f'<div class="{c}__poster {c}__poster--failed">{icon("alert", 20)}<span class="{c}__fsize {c}__ferr">{esc(a["err"])}</span>{retry}</div>'
        if st == "loading":
            return (f'<div class="{c}__video {c}__video--loading"><span class="{c}__poster {c}__poster--loading" role="img" aria-label="{esc(a["alt"])}"><span class="{c}__spin" aria-hidden="true"></span></span>'
                    f'<span class="{c}__vrow"><span class="{c}__fbody"><span class="{c}__fsize">{esc(a["note"])}</span><span class="{c}__bar" role="progressbar" aria-label="{esc(a["bar"])}" aria-valuemin="0" '
                    f'aria-valuemax="100" aria-valuenow="{a["pct"]}"><span class="{c}__barfill" style="inline-size: {a["pct"]}%"></span></span></span>'
                    f'<button class="{c}__fbtn" type="button" aria-label="{esc(a["cancel"])}">{icon("x", 16)}</button></span></div>')
        return (f'<div class="{c}__video"><span class="{c}__poster" role="img" aria-label="{esc(a["alt"])}"></span><button class="{c}__play {c}__vplay" type="button" aria-label="{esc(a["play"])}">'
                f'{icon("play", 20)}</button><span class="{c}__fsize {c}__vdur">{esc(a["note"])}</span></div>')
    if k == "audio":
        if st == "failed":
            return f'<div class="{c}__audio {c}__audio--failed">{icon("alert", 20)}<span class="{c}__fsize {c}__ferr">{esc(a["err"])}</span>{retry}</div>'
        wait = st == "loading"
        return (f'<div class="{c}__audio{f" {c}__audio--loading" if wait else ""}"><button class="{c}__play" type="button" aria-label="{esc(a["play"])}"{" disabled" if wait else ""}>'
                f'{icon("play", 16)}</button><span class="{c}__wave" aria-hidden="true">{"<i></i>" * 24}</span><span class="{c}__fsize {c}__dur">{esc(a["note"])}</span></div>')
    head = f'<span class="{c}__ftype {c}__ftype--{k}" aria-hidden="true">{esc(a["badge"])}</span>'
    body = f'<span class="{c}__fname">{esc(a["name"])}</span>'
    if st == "loading":
        body += (f'<span class="{c}__fsize">{esc(a["note"])}</span><span class="{c}__bar" role="progressbar" aria-label="{esc(a["bar"])}" aria-valuemin="0" aria-valuemax="100" '
                 f'aria-valuenow="{a["pct"]}"><span class="{c}__barfill" style="inline-size: {a["pct"]}%"></span></span>')
        return (f'<div class="{c}__file {c}__file--card {c}__file--loading">{head}<span class="{c}__fbody">{body}</span>'
                f'<button class="{c}__fbtn" type="button" aria-label="{esc(a["cancel"])}">{icon("x", 16)}</button></div>')
    if st == "failed":
        body += f'<span class="{c}__fsize {c}__ferr">{esc(a["err"])}</span>'
        return f'<div class="{c}__file {c}__file--card {c}__file--failed">{head}<span class="{c}__fbody">{body}</span>{retry if a.get("retry") else ""}</div>'
    body += f'<span class="{c}__fsize">{esc(a["note"])}</span>'
    out = f'<a class="{c}__file {c}__file--card" href="#{a["to"]}">{head}<span class="{c}__fbody">{body}</span></a>'
    if a.get("pre"):
        out += f'<pre class="{c}__pre" tabindex="0" role="group" aria-label="{esc(D["code"])}" dir="ltr"><code>{esc(a["pre"])}</code></pre>'
    return out


def _items(m):
    """The messages with this model's states applied, in order, with the day and unread lines between them."""
    D = m["data"]
    msgs = m.get("msgs") or D["msgs"]
    if m.get("arrived"):
        msgs = msgs + [D["arrive"]]
    msgs = [dict(x) for x in msgs if m.get("only") is None or x["id"] in m["only"]]
    mine = [x for x in msgs if x["side"] == "mine"]
    if mine:
        f = mine[-1]
        if m.get("status"):
            f["status"] = m["status"]
        if m.get("edited"):
            f["edited"] = True
    for x in msgs:
        if m.get("deleted") == x["id"]:
            x["deleted"] = True
    items = [dict(kind="day")] if m.get("day") else []
    for x in msgs:
        if m.get("unread") == x["id"]:
            items.append(dict(kind="unread"))
        items.append(dict(x, kind="msg"))
    for i, x in enumerate(items):
        if x["kind"] != "msg":
            continue
        who = x["side"] + "|" + x["name"]
        prev = i > 0 and items[i - 1]["kind"] == "msg" and items[i - 1]["side"] + "|" + items[i - 1]["name"] == who
        nxt = i + 1 < len(items) and items[i + 1]["kind"] == "msg" and items[i + 1]["side"] + "|" + items[i + 1]["name"] == who
        if m.get("ungroup"):
            prev = nxt = False
        x["pos"] = ("middle" if nxt else "last") if prev else ("first" if nxt else "single")
    return items


def _row(c, x, m, D):
    status = x.get("status") if x["side"] == "mine" else None
    gone = bool(x.get("deleted"))
    cls = f"{c}__row {c}__row--{x['side']} {c}__row--{x['pos']}"
    if status in ("sending", "failed") and not gone:
        cls += f" {c}__row--{status}"
    out = [f'      <li class="{cls}">']
    if m.get("avatars") and x["side"] == "theirs":
        out.append(f'        <span class="{c}__avatar" aria-hidden="true">{esc(x["ini"])}</span>')
    out.append(f'        <div class="{c}__main">')
    out.append(f'          <p class="{c}__name">{esc(x["name"])}</p>')
    if gone:
        out.append(f'          <div class="{c}__bubble {c}__bubble--deleted"><p class="{c}__text">{esc(D["deleted"])}</p></div>')
    else:
        b = f"{c}__bubble" + (f" {c}__bubble--emoji" if x.get("emoji") else "")
        inner = ""
        if m.get("quotes") and x.get("quote"):
            q = x["quote"]
            inner += (f'<p class="{c}__quote"><span class="{c}__sr">{esc(D["quoting"])} </span><b class="{c}__qname">{esc(q["name"])}</b>'
                      f'<span class="{c}__qtext">{esc(q["text"])}</span></p>')
        inner += f'<p class="{c}__text{f" {c}__text--long" if x.get("long") else ""}">{_text(c, x["text"])}</p>'
        if x.get("pre"):
            inner += f'<pre class="{c}__pre" tabindex="0" role="group" aria-label="{esc(D["code"])}" dir="ltr"><code>{esc(x["pre"])}</code></pre>'
        if x.get("long"):
            inner += (f'<details class="{c}__long"><summary class="{c}__show"><span class="{c}__more">{esc(D["show_more"])}</span>'
                      f'<span class="{c}__less">{esc(D["show_less"])}</span></summary></details>')
        if m.get("files") and x.get("file"):
            f = x["file"]
            inner += (f'<a class="{c}__file" href="#{f["to"]}">{icon("file", 20)}<span class="{c}__fname">{esc(f["name"])}</span>'
                      f'<span class="{c}__fsize">{esc(f["size"])}</span></a>')
        if m.get("files") and x.get("image"):
            inner += f'<span class="{c}__image" role="img" aria-label="{esc(x["image"])}"></span>'
        if m.get("files") and x.get("att"):
            inner += _att(c, x["att"], D)
        out.append(f'          <div class="{b}" tabindex="-1">{inner}</div>')
    meta = f'<time class="{c}__time" datetime="{x["iso"]}">{esc(x["time"])}</time>'
    if x.get("edited") and not gone:
        meta += f' <span class="{c}__edited">{esc(D["edited"])}</span>'
    if status and not gone:
        meta += f' <span class="{c}__status {c}__status--{status}">{icon(STATUS_ICON[status], 14)}<span>{esc(D["st"][status])}</span></span>'
        if status == "failed":
            meta += f' <button class="{c}__retry" type="button">{esc(D["retry"])}</button>'
    out.append(f'          <p class="{c}__meta">{meta}</p>')
    live = not gone and status not in ("sending", "failed")
    if live and m.get("reactions") and x.get("reacts"):
        btns = "".join(
            f'<button class="{c}__reaction" type="button" aria-pressed="{"true" if r["on"] else "false"}" aria-label="{esc(r["label"])}, {r["n"]}">'
            f'<span aria-hidden="true">{r["e"]}</span><span>{r["n"]}</span></button>' for r in x["reacts"])
        out.append(f'          <div class="{c}__reactions" role="group" aria-label="{esc(D["reactions"])}">{btns}</div>')
    if live:
        out.append(f'          <div class="{c}__actions">'
                   f'<button class="{c}__act {c}__act--react" type="button" aria-label="{esc(D["react"])}">{icon("smile")}</button>'
                   f'<button class="{c}__act {c}__act--reply" type="button" aria-label="{esc(D["reply"])}">{icon("reply")}</button>'
                   f'<button class="{c}__act {c}__act--more" type="button" aria-label="{esc(D["more"])}">{icon("more")}</button></div>')
    out += ["        </div>", "      </li>"]
    return out


def render(look, m, uid="chat"):
    """HTML for one look in one state. m is BASE updated with the controls, state, content and parts."""
    m = {**BASE, **m}
    c = f"chat-{look['id']}"
    D = m["data"]
    mods = f" {c}--{m['size']}" if m.get("size") and m["size"] != "m" else ""
    attrs = f'class="{c}{mods}"'
    if m.get("lang"):
        attrs += f' lang="{m["lang"]}"'
    if m.get("dir"):
        attrs += f' dir="{m["dir"]}"'
    out = [f"<div {attrs}>",
           f'  <div class="{c}__log" role="log" aria-label="{esc(D["label"])}" aria-live="polite">',
           f'    <ol class="{c}__list">']
    for x in _items(m):
        if x["kind"] == "day":
            out.append(f'      <li class="{c}__day"><h3 class="{c}__dayname"><time datetime="2026-12-20">{esc(D["today"])}</time></h3></li>')
        elif x["kind"] == "unread":
            out.append(f'      <li class="{c}__unread"><span>{esc(D["unread"])}</span></li>')
        else:
            out += _row(c, x, m, D)
    out += ["    </ol>", "  </div>"]
    if m.get("typing"):
        av = f'<span class="{c}__avatar" aria-hidden="true">{esc(D["them"][1])}</span>' if m.get("avatars") else ""
        out.append(f'  <div class="{c}__typing">{av}<span class="{c}__bubble {c}__bubble--typing"><span class="{c}__dots" aria-hidden="true">'
                   f'<span class="{c}__dot"></span><span class="{c}__dot"></span><span class="{c}__dot"></span></span>'
                   f'<span class="{c}__sr">{esc(D["typing"])}</span></span></div>')
    out.append("</div>")
    return "\n".join(out)


def named(html):
    """The log has a name; every button has words or a label; every code block and image a label."""
    import re
    buttons = re.findall(r"<button [^>]*>.*?</button>", html)
    return ('role="log" aria-label="' in html
            and all(re.sub(r"<[^>]+>", "", b).strip() or 'aria-label="' in b for b in buttons)
            and html.count("<pre ") == html.count('__pre" tabindex="0" role="group" aria-label="')
            and html.count('role="img"') == html.count('role="img" aria-label="'))


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = ("focus-visible", ":hover", ":active", ":disabled", ":focus-within", "__row--first", "__row--middle", "__row--last",
                "__row--sending", "__row--failed", "__status--read", "__bubble--deleted", "__bubble--emoji", "__text--long", "__long[open]",
                "__pre", "__quote", "__file", "__image", "__file--card", "__file--loading", "__file--failed", "__ftype", "__bar", "__fbtn", "__audio",
                "__play", "__wave", "__video", "__poster", "__vplay", "__vdur", "__poster--loading", "__poster--failed", "__image--loading", "__image--failed", "__spin", '__reaction[aria-pressed="true"]', "__typing", "__dot", "__day", "__unread",
                "--s ", "--l ", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="sending", name="Sending", m=dict(status="sending")),
    dict(id="sent", name="Sent", m=dict(status="sent")),
    dict(id="read", name="Read", m=dict(status="read")),
    dict(id="failed", name="Not sent", m=dict(status="failed")),
    dict(id="typing", name="Typing", m=dict(typing=True)),
    dict(id="edited", name="Edited", m=dict(edited=True)),
    dict(id="deleted", name="Deleted", m=dict(deleted="m2")),
]
PARITY_STATES = ("default", "failed", "typing", "deleted")

CONTENT = [
    dict(id="long", name="Long names, links and tokens", m=dict(data=_data(LONG))),
    dict(id="translated", name="Translated (German)", m=dict(lang="de", data=_data(DE))),
    dict(id="rtl", name="Right to left (Arabic)", m=dict(lang="ar", dir="rtl", data=_data(AR))),
] + [dict(id="att-" + k, name=f"Attachment: {n.lower()}", m=dict(msgs=msgs, files=True)) for k, n, msgs in ATTACHMENTS]

CONTROLS = [
    dict(id="show", name="Messages", default="all", options=[
        dict(id="all", name="Conversation", m={}),
        dict(id="theirs", name="Theirs", m=dict(only=["m1"])),
        dict(id="mine", name="Yours", m=dict(only=["m3"]))]),
    dict(id="group", name="Runs", default="grouped", options=[
        dict(id="grouped", name="Grouped", m={}),
        dict(id="single", name="Every message", m=dict(ungroup=True))]),
    dict(id="size", name="Size", default="m", options=[
        dict(id="s", name="S", m=dict(size="s")),
        dict(id="m", name="M", m={}),
        dict(id="l", name="L", m=dict(size="l"))]),
]

PARTS = [
    dict(id="avatars", name="Avatars", m=dict(avatars=True), off=dict(avatars=False), on=True),
    dict(id="quotes", name="Reply quote", m=dict(quotes=True)),
    dict(id="files", name="Attachment", m=dict(files=True)),
    dict(id="reactions", name="Reactions", m=dict(reactions=True)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Messages", "sender, text and time")
WIDTH_LABEL = "Panel width"
# hover and focus show on the last message's actions; focus rings its React button
FORCE_FIRST = ("__row", "__act--react", ":last-child")
ANATOMY_DEMO = dict(avatars=True, quotes=True, files=True, reactions=True, day=True, typing=True)
ANATOMY_BOX = ""
ANATOMY_SIDES = {"__avatar": "left", "__name": "top", "__bubble": "right", "__quote": "right", "__file": "right", "__meta": "bottom",
                 "__status": "right", "__reactions": "bottom", "__typing": "bottom", "__day": "top"}
ANATOMY_PICK = {"__avatar": 1, "__name": 0, "__bubble": 0, "__quote": 0, "__file": 0, "__meta": 2, "__status": 0, "__reactions": 0}


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-chat.js composes the same way; tools/check.py compares the two."""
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
    """What render-chat.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG, statusIcon=STATUS_ICON,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
EDGES = [
    dict(id="long-word", title="Unbroken links and tokens", why="People paste file paths, links and reference codes with no spaces. One 90-character token pushes a bubble past the panel and the time and actions off screen.",
         rule="Break long words anywhere inside the bubble (overflow-wrap: anywhere) and give links dir=\"ltr\" so a path reads in one piece. The bubble keeps its maximum width; nothing scrolls sideways except code.",
         ms=[dict(CONTENT[0]["m"], files=True)]),
    dict(id="translation", title="30% longer when translated", why="German runs about a third longer (Zugestellt, Erneut senden, Reaktion hinzufügen). Fixed-width bubbles and meta lines overflow or cut words.",
         rule="Bubbles grow to their maximum width and then wrap; the meta line and reactions wrap too. Translate every string, including the screen-reader names of React, Reply and More actions.",
         ms=[dict(CONTENT[1]["m"], quotes=True, reactions=True)]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the whole conversation mirrors: in those apps your messages sit on the left and theirs on the right, with the tail and the Reply arrow turned round.",
         rule="Lay out with flex and logical properties (inset-inline, border-end-end-radius), set dir on the root and flip the tail and the Reply icon with :dir(rtl). Yours stays on the inline end, which is the left. Code and links keep dir=\"ltr\".",
         ms=[dict(CONTENT[2]["m"], quotes=True, reactions=True)]),
    dict(id="emoji-only", title="Emoji on their own", why="A single 🎉 in a full-size bubble reads as a tiny afterthought; people send one to three emoji as a reaction in their own right.",
         rule="One to three emoji with no text render at 32px with no fill, edge or tail. Four or more, or emoji with words, stay in a normal bubble.",
         ms=[dict(msgs=EMOJI)]),
    dict(id="long-message", title="Long messages", why="A pasted page of notes pushes everything else out of view, and people scroll past the question that came after it.",
         rule="Clamp the bubble to four lines with a Show more button (a native <details>, so it's a real control with no script). The whole text stays in the page, so screen readers and find-in-page still reach it.",
         ms=[dict(msgs=LONG_MSG)]),
    dict(id="code", title="Code and commands", why="Commands and log lines lose their meaning when they wrap, and one long line widens the bubble past the panel.",
         rule="Inline code gets a tinted monospace chip; a block keeps its lines (white-space: pre) and scrolls sideways inside the bubble. The block is a named tab stop so keyboard users can scroll it with the arrow keys.",
         ms=[dict(msgs=CODE)]),
    dict(id="grouping", title="Runs of messages", why="Four quick messages from one person, each with its own name and avatar, take twice the space and read as four people talking.",
         rule="Messages from one sender in a row join into a run: the name shows on the first, the avatar on the last, and the inner corners tighten. Screen readers still hear the name on every message.",
         ms=[dict(msgs=GROUP)]),
    dict(id="day-divider", title="Day dividers", why="Times alone don't say whether 09:41 was this morning or last week, and a long history gives no way to jump between days.",
         rule="Start each day with a divider (“Today”, “Yesterday”, then the date), marked up as a heading inside the list so screen-reader users can jump from day to day.",
         ms=[dict(day=True)]),
    dict(id="unread", title="Where new messages start", why="Coming back to a busy conversation, people can't tell which messages they've already read and start replying to old ones.",
         rule="Draw a “New messages” line above the first unread message, in the accent with words, and scroll there when the conversation opens. Remove it once they reply or leave.",
         ms=[dict(unread="m2")]),
    dict(id="attachment", title="Files and images", why="A file shown as a bare link hides its type and size; an image with no description is invisible to screen-reader users.",
         rule="A file is a link with its icon, full name and size (the name breaks anywhere). An image has a written description as its accessible name; when the sender adds none, describe it as “Image from Maya Chen”.",
         ms=[dict(msgs=ATTACH, files=True)]),
    dict(id="att-image", title="An image: loaded, loading, failed", why="A photo takes seconds to arrive on a slow connection. If the bubble has no size until it does, the conversation jumps when it lands; if it fails silently, people wait for a picture that never comes.",
         rule="Hold the image's place at its final shape from the start. While it loads, show a spinner on a quiet tile and name it “Image loading” for screen readers. If it fails, say so in the same place with a Retry button; never leave an empty frame.",
         ms=[dict(msgs=ATT_IMAGE, files=True)]),
    dict(id="att-video", title="A video: ready, uploading, failed", why="A video is the heaviest thing people send. Without a frame and a length nobody knows what they are about to play or how long it runs, and a large upload with no progress looks stuck.",
         rule="Show a 16:9 frame with Play in the middle, named with the length (“Play video, 1 minute 24 seconds”), and the time in a corner. While it uploads the frame keeps its shape, with a named progress bar, how much has gone and Cancel under it. If it fails, the reason and Retry take the frame's place.",
         ms=[dict(msgs=ATT_VIDEO, files=True)]),
    dict(id="att-audio", title="A voice message: ready, uploading, failed", why="A voice message is a control, not a file: people press play in place. A play button that does nothing while the audio is still on its way looks broken.",
         rule="Play is a real button named with the length (“Play voice message, 42 seconds”), next to a waveform that is decoration and the time in digits. While it uploads the button is disabled and the line says how far it is. If it fails, the reason and Retry replace the player.",
         ms=[dict(msgs=ATT_AUDIO, files=True)]),
    dict(id="att-pdf", title="A PDF: sent, uploading, too large", why="“document.pdf” says nothing about whether it is one page or two hundred, or whether it is worth opening on a phone.",
         rule="A file card: a type tile (PDF), the full name, then one line of facts (type, pages, size). While it uploads the card is not a link: it shows a named progress bar, how much has gone and a Cancel button. When it fails the card says why in words.",
         ms=[dict(msgs=ATT_PDF, files=True)]),
    dict(id="att-doc", title="A document: sent, uploading, offline", why="Uploads fail for reasons the sender can fix (no connection) and reasons they can't (a limit). “Failed” alone doesn't say which.",
         rule="Say what happened in the card (“You went offline while it was uploading”) and keep the file attached to the message, so Retry on the message sends the same file again without choosing it twice.",
         ms=[dict(msgs=ATT_DOC, files=True)]),
    dict(id="att-sheet", title="A spreadsheet: sent, uploading, failed", why="Spreadsheet names are long and carry the meaning at the end (…-by-month.xlsx, …-full.csv). Cutting them with an ellipsis hides the part that tells two files apart.",
         rule="The name wraps and breaks anywhere; it is never cut. The tile says the format (XLS, CSV), the facts line says how many sheets and the size, and the bar keeps its place under them however long the name runs.",
         ms=[dict(msgs=ATT_SHEET, files=True)]),
    dict(id="att-zip", title="An archive: sent, uploading, blocked", why="A ZIP hides what is inside it, and many workspaces block some file types. People find out only after waiting for the whole upload.",
         rule="Say how many files the archive holds as well as its size. When a type is blocked, say that it is blocked and by whom (“in your workspace”) instead of a generic error, because Retry will not help.",
         ms=[dict(msgs=ATT_ZIP, files=True)]),
    dict(id="att-code", title="A code file: sent with a preview, uploading, refused", why="A code file is usually sent to be read, not downloaded. Opening it elsewhere to see three lines breaks the conversation.",
         rule="The card names the language and the number of lines, and the first lines show under it in a code block that keeps its line breaks and scrolls sideways. The block is a named tab stop; the card is still the link to the whole file.",
         ms=[dict(msgs=ATT_CODE, files=True)]),
    dict(id="reply", title="Replies to a message", why="In a fast conversation “Yes, do that” can answer any of the last five messages.",
         rule="Quote the message being answered above the reply: the sender's name and two lines of the text, with “Replying to” for screen readers. Quote, don't nest: a reply to a reply quotes one level only.",
         ms=[dict(quotes=True, only=["m2", "m3"])]),
    dict(id="reactions", title="Reactions", why="A row of emoji counts that can't be clicked, or doesn't say which one is yours, makes people reply “+1” instead.",
         rule="Each reaction is a real toggle button: aria-pressed says whether you reacted, the name says the emoji and the count (“Thumbs up, 1”), and yours is drawn with a thicker accent edge as well as the tint.",
         ms=[dict(reactions=True)]),
    dict(id="announce", title="New messages and screen readers", why="Messages from others arrive while someone is reading or typing. Moving focus to them loses the reply being written; a live region around the whole panel re-reads old messages and the typing indicator.",
         rule="Only the list is the live region: role=\"log\" with aria-live=\"polite\". A log announces what's added to its end, once, when the screen reader is free; messages already there aren't re-read because nothing about them changed, and the typing indicator sits outside the log.",
         ms=[dict(arrived=True, unread="m4")]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours drop every fill, so yours and theirs lose the colour that told them apart, and your reactions look like everyone else's.",
         rule="Under forced-colors: active, bubbles keep a CanvasText edge, a message that wasn't sent gets a thicker one, and your reactions are drawn in Highlight. The side, the name and the status words still say who and what.",
         ms=[dict(reactions=True, status="failed")]),
    dict(id="reduced-motion", title="Reduced motion", why="Bouncing typing dots and sliding actions can bother people with vestibular disorders, and they keep moving for as long as someone types.",
         rule="Under prefers-reduced-motion the typing dots stand still at three steps of strength, the actions appear without a fade and buttons don't move when pressed.",
         ms=[dict(typing=True)]),
]

SPEC = dict(
    use=["Messaging between people inside a product: a customer and a support agent, two colleagues, a buyer and a supplier.",
         "Conversations where someone is waiting for the answer and needs to see it was delivered and read.",
         "An assistant's answers next to the questions that asked for them (Minimal)."],
    avoid=[("Discussion attached to one record, with resolve", "comment threads"),
           ("A history of changes and system events", "an activity timeline"),
           ("Alerts from many places", "a notification inbox"),
           ("Long documents and formal letters", "email or a document view")],
    anatomy=[("Log", "__log", "Required", "A role=\"log\" with aria-live=\"polite\", named for the conversation. The only live part of the chat."),
             ("Message", "__row", "Required", "A list item. Its side (mine or theirs) and its place in a run (single, first, middle, last) are modifiers."),
             ("Avatar", "__avatar", "Optional", "Initials, hidden from screen readers: the name is always in the text."),
             ("Sender", "__name", "Required", "Shown on the first message of a run, read on every one; your own messages say You."),
             ("Bubble", "__bubble", "Required", "The text, kept as typed with its line breaks. tabindex=\"-1\" so a tap or click shows the actions."),
             ("Reply quote", "__quote", "Optional", "The name and two lines of the message being answered, with “Replying to” for screen readers."),
             ("Attachment", "__file", "Optional", "A link with the file's icon, name and size; images carry a written description. By type (PDF, document, spreadsheet, archive, code, image, video, voice message) it is a card with a type tile, and it shows its own loading and failed states."),
             ("Time and status", "__meta", "Required", "A <time> with the full date, Edited, and for your messages the delivery status as an icon and a word."),
             ("Reactions", "__reactions", "Optional", "Toggle buttons with aria-pressed, each named with the emoji and the count."),
             ("Actions", "__actions", "Required", "React, Reply and More actions: named buttons, shown on hover and while the message has focus."),
             ("Typing", "__typing", "Optional", "Three dots in a bubble outside the log, with the words for screen readers."),
             ("Day divider", "__day", "Optional", "A heading inside the list: Today, Yesterday or the date.")],
    keys=[("Tab", "Moves through each message's links, file, Show more and reactions, then its React, Reply and More actions, which appear as focus reaches them. Then Retry on a message that wasn't sent."),
          ("Shift+Tab", "Moves back the same way."),
          ("Enter / Space", "Presses a reaction (adding or removing yours), an action, Retry or Show more."),
          ("← →", "Scroll a code block sideways once it has focus.")],
    sr=[("The conversation", "“Conversation with Maya Chen, log”, then “list, 3 items”."),
        ("A message", "“Maya Chen. Morning! Is the Q2 forecast ready for the 11:00 review? 09:41”. Grouped messages still start with the name."),
        ("Your message", "“You. Replying to Maya Chen, Finance also wants… Done. The regional split is on the second tab. Q2-forecast.xlsx 48 KB, link. 09:44 Delivered”."),
        ("A reaction", "“Thumbs up, 1, toggle button, pressed”."),
        ("A new message", "Read once from the log when it arrives (“Maya Chen. Perfect, thanks…”), without moving focus. Older messages aren't read again."),
        ("A failed message", "“Not sent”, then “Retry, button”; the text stays where it was.")],
    responsive=[("Narrow panels", "Bubbles take up to 78% of the width and wrap; the meta line and reactions wrap under them."),
                ("Touch", "Tap a message to show its actions (the bubble takes focus). Size L gives actions, reactions, Retry and Show more a 44px target."),
                ("Long content", "Words and links break anywhere; code scrolls inside its bubble; long messages fold behind Show more."),
                ("Zoom 200%", "Everything wraps in reading order; the actions stay inside the message's row."),
                ("High contrast", "Bubbles keep a CanvasText edge; your reactions use Highlight; status is always in words."),
                ("Reduced motion", "Typing dots stand still and the actions appear without a fade.")],
    dos=[(dict(status="failed", data=dict(BASE["data"], st=dict(BASE["data"]["st"], failed="Error"))), "Don't mark a failed message with a bare “Error”.",
          dict(status="failed"), "Do say it wasn't sent, keep the text and offer Retry."),
         (dict(quotes=True, only=["m1", "m3"]), "Don't remove a deleted message without a trace: replies to it stop making sense.",
          dict(quotes=True, deleted="m2"), "Do keep its place with “This message was deleted”."),
         (dict(msgs=GROUP, ungroup=True), "Don't repeat the name and avatar on every message of a run.",
          dict(msgs=GROUP), "Do show them once per run, and keep the name for screen readers."),
         ],
)
