"""Comment threads, covered end to end: one anatomy, seven looks, relative or exact time, three sizes, every state
and the edge cases a discussion on a record hits. Rendered by render() here and, in the browser, by
src/assets/js/render-comments.js (a line-for-line port; tools/check.py compares the two).

Anatomy:  <section class="cmt-{look}[ --s|--l]" aria-labelledby="{uid}-title" data-ug="comments" [lang] [dir]>
            <h2 __title id>Comments <span __total>5</span></h2>
            <p __status role="status"></p>                                  (visually hidden; announces new and failed comments)
            <ol __list>
              <li __thread[ __thread--resolved]>
                [<details __fold><summary __summary>Priya Nair · Resolved by Marcus Lee · 4 min ago · 3 comments</summary>]
                <article __comment[ --internal|--customer][ --guest][ --own][ --deleted|--pending|--failed][ --new] id aria-labelledby="{id}-by">
                  [<span __avatar aria-hidden="true">PN</span>]
                  <div __main>
                    <div __head>
                      <p __meta><span __by id><b __name>Dana Okafor</b> <span __badge>Guest</span></span>
                                <a __when href="#id"><time datetime title>1 h ago</time><span __exact>…</span></a>
                                [<span __edited>Edited</span>] [<span __new>New</span>] [<span __vis>svg Internal</span>]</p>
                      <div __more><button __act __act--more aria-expanded aria-controls aria-label>⋯</button><ul __menu id hidden>…</ul></div>
                    </div>
                    <p __body>text, line breaks kept, <a __mention>@Marcus Lee</a>, <a __link dir="ltr">files…</a></p>
                    [<div __bar><button __act>Reply</button><button __act>Resolve</button></div>]   (the thread's first comment only)
                  </div>
                </article>
                [<ol __replies><li><article …></li></ol>]             (one level only)
                [<form __composer __composer--reply>…</form>]
              </li>
            </ol>
            <form __composer> [<fieldset __pick>Internal note | Visible to customer</fieldset>]
              <label __label for>Add a comment</label> <textarea __field id required data-max aria-describedby>
              <div __foot>[<p __hint id>] <p __count id data-count data-over>0 of 2,000 characters</p> <div __buttons>Cancel, Comment</div></div>
            </form>  |  <p __locked>why you can't comment, and how to get access</p>
          </section>
Oldest first, composer last, like a conversation. Bodies are the text people typed, escaped, with line breaks kept by
CSS (white-space: pre-line). The More actions list is a disclosure: comments.js opens it, closes it on Esc, and keeps
the character count live; Cancel is a reset button and the browser's own required check covers an empty comment.
"""
import html as _h
import re as _re

SVG = '<svg{cls} aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {
    "lock": '<rect x="5" y="11" width="14" height="9" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>',
    "eye": '<path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
    "more": '<circle cx="5" cy="12" r="1"/><circle cx="12" cy="12" r="1"/><circle cx="19" cy="12" r="1"/>',
    "check": '<path d="M20 6 9 17l-5-5"/>',
    "alert": '<circle cx="12" cy="12" r="9"/><path d="M12 8v5M12 16h.01"/>',
    "chevron": '<path d="m9 6 6 6-6 6"/>',
    "comment": '<path d="M20 12a8 8 0 0 1-11.5 7.2L4 20l.8-4.5A8 8 0 1 1 20 12z"/>',
}


def icon(name, size=14, cls=""):
    return SVG.format(cls=f' class="{cls}"' if cls else "", s=size, p=ICONS[name])


# ------------------------------------------------------------------ looks (the skin over the anatomy)
# geo: avatar size (px), avatar radius (px; 999 for round), reply avatar size (px).
# rules: the look's own CSS, with {c} for its class.
LOOKS = [
    dict(id="thread", name="Thread", family="Thread", geo=(32, 999, 24), rules=[],
         note="The reference: round initials, name and time on one line, the text under it and quiet text actions. Replies hang one level in, on a line under the parent's avatar."),
    dict(id="compact", name="Compact", family="Thread", geo=(20, 999, 20), rules=[
        ".{c} { --_gap: 8px; font-size: calc(13px * var(--_fk)); }",
        ".{c}__name { font-size: calc(13px * var(--_fk)); } .{c}__body { margin-block-start: 2px; }",
        ".{c}__thread + .{c}__thread { margin-block-start: calc(10px * var(--_k)); padding-block-start: calc(10px * var(--_k)); }",
        ".{c}__replies { margin-block-start: calc(8px * var(--_k)); } .{c}__replies > li + li { margin-block-start: calc(8px * var(--_k)); }"],
     note="20px initials, 13px text and tighter rows, for the comments column beside a record at 320 to 400px. Targets stay 24px; size L restores 44px for touch."),
    dict(id="desk", name="Desk notes", family="Desk", geo=(28, 6, 24), rules=[
        ".{c}__comment--internal { padding: calc(10px * var(--_k)) calc(12px * var(--_k)); border-inline-start: 3px solid var(--warning, #b54708); border-radius: 6px; background: color-mix(in srgb, var(--warning, #b54708) 6%, var(--bg, #ffffff)); }",
        ".{c}__comment--internal .{c}__vis { color: var(--fg, #111318); font-weight: 600; }",
        ".{c}__composer:has(.{c}__radio[value=\"internal\"]:checked) .{c}__field { border-inline-start: 3px solid var(--warning, #b54708); background: color-mix(in srgb, var(--warning, #b54708) 6%, var(--bg, #ffffff)); }"],
     note="Internal notes sit on an amber strip, and the composer turns amber while Internal note is chosen, so nobody answers a customer in the team's voice. For support and billing desks; the strip always comes with the word Internal."),
    dict(id="bubbles", name="Bubbles", family="Chat", geo=(32, 999, 24), rules=[
        ".{c}__body { box-sizing: border-box; width: fit-content; max-width: 100%; margin-block-start: 4px; padding: calc(10px * var(--_k)) calc(14px * var(--_k)); border-radius: 16px; border-start-start-radius: 4px; background: var(--bg-2, #f4f5f7); }",
        ".{c}__comment--own .{c}__body { background: color-mix(in srgb, var(--accent, #2f62e8) 8%, var(--bg, #ffffff)); } .{c}__body--deleted { background: none; border: 1px dashed var(--line, #e5e7eb); }",
        ".{c}__thread + .{c}__thread { padding-block-start: 0; border-block-start: 0; } .{c}__replies { border-inline-start-color: transparent; }"],
     note="Each comment in a bubble, yours tinted, for threads that read as a conversation with a customer or a supplier. Your name stays on your bubbles: the tint is a second cue, not the only one."),
    dict(id="cards", name="Cards", family="Card", geo=(28, 999, 24), rules=[
        ".{c}__thread { padding: calc(20px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 16px; background: var(--_surface); box-shadow: 0 1px 2px rgba(16, 24, 40, .04); }",
        ".{c}__thread + .{c}__thread { margin-block-start: calc(12px * var(--_k)); padding-block-start: calc(20px * var(--_k)); border-block-start: 1px solid var(--line, #e5e7eb); } .{c}__thread--resolved { background: var(--bg-2, #f4f5f7); }",
        ".{c}__replies { margin-inline-start: 0; padding-inline-start: calc(var(--_av) * var(--_k) + var(--_gap)); border-inline-start: 0; } .{c}__replies > li { padding-block-start: calc(12px * var(--_k)); border-block-start: 1px solid var(--line, #e5e7eb); }",
        ".{c}__composer:not(.{c}__composer--reply) { padding: calc(20px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 16px; }"],
     note="Every thread in its own card, resolved ones greyed, for design reviews and approvals where each thread is one question to close. Cards make Resolve read as finishing a topic."),
    dict(id="record", name="Record", family="Document", geo=(0, 0, 0), rules=[
        ".{c} { --_gap: 0px; } .{c}__avatar { display: none; } .{c}__body { font-family: Georgia, \"Times New Roman\", serif; font-size: calc(15px * var(--_fk)); line-height: 22px; }",
        ".{c}__thread + .{c}__thread { border-block-start: 2px solid var(--fg, #111318); } .{c}__name { font-size: calc(13px * var(--_fk)); }",
        ".{c}__replies { margin-inline-start: 0; padding-inline-start: calc(16px * var(--_k)); }"],
     note="No avatars, a serif body and heavy rules between threads: a discussion that reads as part of the record. For disputes, approvals and audits that get exported or printed; pair it with Exact time."),
    dict(id="brutalist", name="Brutalist", family="Playful", geo=(32, 0, 24), rules=[
        '.{c} { font-family: ui-monospace, "SF Mono", Menlo, monospace; }',
        ".{c}__avatar { border: 2px solid var(--fg, #111318); background: color-mix(in srgb, var(--bg, #ffffff) 96%, #ffcd05); color: var(--fg, #111318); box-shadow: 2px 2px 0 var(--fg, #111318); }",
        ".{c}__badge, .{c}__new { border: 2px solid var(--fg, #111318); border-radius: 0; background: #ffd23f; color: #111; }",
        ".{c}__replies { border-inline-start: 2px solid var(--fg, #111318); } .{c}__thread + .{c}__thread { border-block-start: 2px solid var(--fg, #111318); }",
        ".{c}__field, .{c}__button, .{c}__opt, .{c}__menu, .{c}__locked, .{c}__empty { border: 2px solid var(--fg, #111318); border-radius: 0; }",
        ".{c}__button--primary { background: #ffd23f; color: #111; box-shadow: 3px 3px 0 var(--fg, #111318); }",
        ".{c}__button--primary:active { box-shadow: 1px 1px 0 var(--fg, #111318); transform: translate(2px, 2px); }",
        ".{c}__button--primary:hover:not(:disabled):not([aria-disabled=\"true\"]) { background: #ffe07a; }"],
     note="Monospace, square cream initials with a hard shadow and a yellow Comment button. Lines follow the theme's ink, so it holds on light and dark; for internal tools with a personality."),
]
FAMILIES = ["Thread", "Desk", "Chat", "Card", "Document", "Playful"]


def look_css(L):
    c = f"cmt-{L['id']}"
    av, r, rav = L["geo"]
    A = "var(--_av) * var(--_k)"
    ring = "outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px;"
    lines = [
        f".{c} {{ --_av: {av}px; --_k: var(--density, 1); --_fk: 1; --_gap: 12px; --_surface: var(--bg, #ffffff); box-sizing: border-box; width: 100%; max-width: 640px; color: var(--fg, #111318); font-size: calc(14px * var(--_fk)); line-height: 20px; }}",
        f".{c}__title {{ display: flex; flex-wrap: wrap; align-items: baseline; gap: 8px; margin: 0 0 calc(16px * var(--_k)); font-size: calc(16px * var(--_fk)); font-weight: 600; line-height: 24px; letter-spacing: -.01em; }} .{c}__total {{ color: var(--muted, #666e7b); font-size: calc(13px * var(--_fk)); font-weight: 500; font-variant-numeric: tabular-nums; }}",
        # the status line is for screen readers: sighted people see the New marker or the failure in place
        f".{c}__status, .{c}__exact {{ position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }} .{c}__list, .{c}__replies, .{c}__menu {{ margin: 0; padding: 0; list-style: none; }}",
        f".{c}__thread + .{c}__thread {{ margin-block-start: calc(16px * var(--_k)); padding-block-start: calc(16px * var(--_k)); border-block-start: 1px solid var(--line, #e5e7eb); }} .{c}__comment {{ display: flex; align-items: flex-start; gap: var(--_gap); }} .{c}__main {{ flex: 1 1 auto; min-width: 0; }}",
        f".{c}__avatar {{ display: grid; flex: none; place-items: center; box-sizing: border-box; width: calc({A}); height: calc({A}); border-radius: {r}px; background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); font-size: max(9px, calc(var(--_av) * .36)); font-weight: 600; line-height: 1; }}",
        # guests get an outlined avatar as well as the Guest badge; a deleted comment keeps an empty placeholder
        f".{c}__comment--guest .{c}__avatar {{ background: var(--_surface); box-shadow: inset 0 0 0 1.5px var(--muted, #666e7b); }} .{c}__avatar--none {{ background: none; box-shadow: inset 0 0 0 1px var(--line, #e5e7eb); }}",
        f".{c}__meta {{ display: flex; flex-wrap: wrap; align-items: baseline; gap: 0 8px; margin: 0; color: var(--muted, #666e7b); font-size: calc(12px * var(--_fk)); line-height: 20px; }} .{c}__by {{ min-width: 0; overflow-wrap: anywhere; }}",
        f".{c}__name {{ color: var(--fg, #111318); font-size: calc(14px * var(--_fk)); font-weight: 600; }} .{c}__vis {{ display: inline-flex; align-items: center; gap: 4px; }} .{c}__vis > svg {{ flex: none; }} .{c}__vis--customer {{ color: var(--warning, #b54708); font-weight: 600; }}",
        f".{c}__badge, .{c}__new {{ display: inline-block; padding-inline: 7px; border: 1px solid transparent; border-radius: 999px; background: color-mix(in srgb, var(--muted, #666e7b) 12%, transparent); color: color-mix(in srgb, var(--muted, #666e7b) 70%, var(--fg, #111318)); font-size: calc(11px * var(--_fk)); font-weight: 600; line-height: 16px; vertical-align: 1px; white-space: nowrap; }} .{c}__badge {{ margin-inline-start: 4px; }} .{c}__new {{ border-color: var(--accent, #2f62e8); background: var(--accent, #2f62e8); color: var(--on-accent, #ffffff); }}",
        # the time: relative, with the exact time in title, read by screen readers and shown on focus
        f".{c}__when {{ color: var(--muted, #666e7b); font-variant-numeric: tabular-nums; white-space: nowrap; }} .{c}__when--link {{ display: inline-block; border-radius: 4px; text-decoration: none; }}",
        f".{c}__when--link:hover {{ color: var(--fg, #111318); text-decoration: underline; text-underline-offset: 2px; }}",
        f".{c}__when--link:active {{ color: var(--fg-hover, #2a2d36); }}",
        f".{c}__when--link:focus-visible {{ {ring} color: var(--fg, #111318); }}",
        f".{c}__when--link:focus-visible .{c}__exact {{ position: static; display: block; width: auto; height: auto; clip-path: none; white-space: normal; }}",
        # what people typed: escaped, line breaks kept, long words and links broken anywhere
        f".{c}__body {{ max-width: 68ch; margin: 2px 0 0; white-space: pre-line; overflow-wrap: anywhere; }} .{c}__body--deleted {{ color: var(--muted, #666e7b); font-style: italic; }} .{c}__comment--pending .{c}__body {{ color: var(--muted, #666e7b); }}",
        f".{c}__mention, .{c}__link {{ border-radius: 3px; color: var(--accent, #2f62e8); font-weight: 500; text-decoration: underline; text-underline-offset: 2px; }} .{c}__mention {{ font-weight: 600; text-decoration: none; }}",
        f".{c}__mention:hover, .{c}__link:hover {{ text-decoration: underline; text-decoration-thickness: 2px; }} .{c}__mention:active, .{c}__link:active {{ color: var(--fg-hover, #2a2d36); }}",
        # actions: quiet text buttons, a More actions disclosure, the failed comment's Retry
        f".{c}__bar {{ display: flex; flex-wrap: wrap; align-items: center; gap: 2px; margin-block-start: calc(4px * var(--_k)); margin-inline-start: -6px; }}",
        f".{c}__head {{ display: flex; align-items: flex-start; gap: 8px; }} .{c}__head > .{c}__meta {{ flex: 1 1 auto; min-width: 0; }} .{c}__more {{ position: relative; flex: none; margin-block: -4px; margin-inline-end: -6px; }}",
        f".{c}__act {{ display: inline-flex; align-items: center; justify-content: center; gap: 6px; box-sizing: border-box; min-width: max(24px, calc(28px * var(--_k))); min-height: max(24px, calc(28px * var(--_k))); padding-inline: calc(6px * var(--_k)); border: 0; border-radius: 8px; background: none; color: var(--muted, #666e7b); font: inherit; font-size: calc(13px * var(--_fk)); font-weight: 500; white-space: nowrap; cursor: pointer; transition: background-color .15s, color .15s; }}",
        f".{c}__act:hover:not(:disabled):not([aria-disabled=\"true\"]) {{ background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); }}",
        f".{c}__act:active:not(:disabled):not([aria-disabled=\"true\"]) {{ background: color-mix(in srgb, var(--fg, #111318) 12%, transparent); color: var(--fg, #111318); transform: translateY(1px); }}",
        f".{c}__act[aria-expanded=\"true\"] {{ background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); }} .{c}__act--retry {{ color: var(--danger, #b42318); text-decoration: underline; text-underline-offset: 2px; }}",
        f".{c}__act:disabled, .{c}__act[aria-disabled=\"true\"] {{ opacity: .55; cursor: not-allowed; }} .{c}__menu {{ position: absolute; inset-block-start: calc(100% + 4px); inset-inline-end: 0; z-index: 3; box-sizing: border-box; min-width: 168px; padding: 4px; border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg, #ffffff); box-shadow: 0 8px 24px color-mix(in srgb, var(--fg, #111318) 14%, transparent); }}",
        f".{c}__item {{ display: flex; align-items: center; box-sizing: border-box; width: 100%; min-height: max(24px, calc(32px * var(--_k))); padding-inline: calc(10px * var(--_k)); border: 0; border-radius: 8px; background: none; color: var(--fg, #111318); font: inherit; font-size: calc(13px * var(--_fk)); text-align: start; white-space: nowrap; cursor: pointer; }} .{c}__item--danger {{ color: var(--danger, #b42318); }}",
        f".{c}__item:hover {{ background: var(--bg-2, #f4f5f7); }} .{c}__item:active {{ background: color-mix(in srgb, var(--fg, #111318) 12%, transparent); }}",
        f".{c}__item:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: -2px; }} .{c}__item:disabled {{ color: var(--muted, #666e7b); cursor: not-allowed; }}",
        # replies: one level, on a line under the parent's avatar, text aligned with the parent's text
        f".{c}__replies {{ margin-block-start: calc(12px * var(--_k)); margin-inline-start: calc({A} / 2 - 1px); padding-inline-start: calc({A} / 2 + var(--_gap) - 1px); border-inline-start: 2px solid var(--line, #e5e7eb); }}",
        f".{c}__replies > li + li {{ margin-block-start: calc(12px * var(--_k)); }} .{c}__replies .{c}__comment {{ --_av: {rav}px; }}",
        # resolved threads fold behind a native details, which says who resolved it
        f".{c}__summary {{ display: flex; align-items: center; gap: 8px; box-sizing: border-box; min-height: max(24px, calc(32px * var(--_k))); padding-inline: calc(10px * var(--_k)); border-radius: 8px; background: var(--bg-2, #f4f5f7); color: var(--muted, #666e7b); font-size: calc(13px * var(--_fk)); list-style: none; cursor: pointer; }}",
        f".{c}__summary::-webkit-details-marker {{ display: none; }} .{c}__summary > svg {{ flex: none; }} .{c}__summary > svg:first-child {{ color: var(--success, #067647); }} .{c}__sum {{ flex: 1 1 auto; min-width: 0; overflow-wrap: anywhere; }}",
        f".{c}__summary:hover {{ color: var(--fg, #111318); }} .{c}__summary:active {{ background: var(--line, #e5e7eb); }}",
        f".{c}__chev {{ transition: transform .15s; }} .{c}:dir(rtl) .{c}__fold:not([open]) .{c}__chev {{ transform: scaleX(-1); }} .{c}__fold[open] .{c}__chev {{ transform: rotate(90deg); }} .{c}__fold[open] > .{c}__summary {{ margin-block-end: calc(12px * var(--_k)); }}",
        # sending and failed comments stay in place
        f".{c}__sending {{ display: inline-flex; align-items: center; gap: 6px; font-style: italic; }} .{c}__spinner {{ box-sizing: border-box; width: 12px; height: 12px; border: 2px solid currentColor; border-inline-end-color: transparent; border-radius: 50%; animation: {c}-spin .7s linear infinite; }}",
        f"@keyframes {c}-spin {{ to {{ transform: rotate(1turn); }} }}",
        f".{c}__failed {{ display: flex; flex-wrap: wrap; align-items: center; gap: 2px 8px; margin-block-start: 6px; color: var(--danger, #b42318); font-size: calc(13px * var(--_fk)); }} .{c}__failed > svg {{ flex: none; }} .{c}__failed .{c}__note {{ flex: 1 1 12em; }} .{c}__comment--failed .{c}__main {{ padding-inline-start: 10px; border-inline-start: 2px solid var(--danger, #b42318); }}",
        # the composer
        f".{c}__composer {{ display: grid; gap: calc(8px * var(--_k)); margin-block-start: calc(16px * var(--_k)); padding-block-start: calc(16px * var(--_k)); border-block-start: 1px solid var(--line, #e5e7eb); }} .{c}__composer--reply {{ margin-block-start: calc(12px * var(--_k)); margin-inline-start: calc({A} + var(--_gap)); padding-block-start: 0; border-block-start: 0; }}",
        f".{c}__label {{ font-size: calc(13px * var(--_fk)); font-weight: 600; }} .{c}__pick {{ display: flex; flex-wrap: wrap; align-items: center; gap: 4px; min-inline-size: 0; margin: 0; padding: 0; border: 0; }} .{c}__legend {{ float: inline-start; margin-inline-end: 4px; padding: 0; color: var(--muted, #666e7b); font-size: calc(12px * var(--_fk)); }}",
        f".{c}__opt {{ position: relative; display: inline-flex; align-items: center; gap: 6px; box-sizing: border-box; min-height: max(24px, calc(28px * var(--_k))); padding-inline: calc(10px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 999px; color: var(--muted, #666e7b); font-size: calc(13px * var(--_fk)); font-weight: 500; white-space: nowrap; cursor: pointer; transition: background-color .15s, color .15s; }} .{c}__radio {{ position: absolute; inset: 0; width: 100%; height: 100%; margin: 0; opacity: 0; cursor: inherit; }} .{c}__opt > svg {{ flex: none; }}",
        f".{c}__opt:hover {{ border-color: var(--muted, #666e7b); color: var(--fg, #111318); }} .{c}__opt:active {{ transform: translateY(1px); }}",
        f".{c}__opt:has(:checked) {{ border-color: var(--fg, #111318); background: var(--fg, #111318); color: var(--bg, #ffffff); }}",
        f".{c}__opt:has(:focus-visible) {{ {ring} }} .{c}__opt:has(:disabled) {{ opacity: .55; cursor: not-allowed; }}",
        f".{c}__field {{ display: block; box-sizing: border-box; width: 100%; min-height: calc(76px * var(--_k)); padding: calc(10px * var(--_k)) calc(12px * var(--_k)); border: 1px solid var(--muted, #666e7b); border-radius: 10px; background: var(--bg, #ffffff); color: var(--fg, #111318); font: inherit; font-size: calc(14px * var(--_fk)); line-height: 20px; resize: vertical; }}",
        f".{c}__composer--reply .{c}__field {{ min-height: calc(56px * var(--_k)); }} .{c}__field:hover {{ border-color: var(--fg, #111318); }}",
        f".{c}__field:focus-visible {{ {ring} border-color: var(--fg, #111318); }}",
        f".{c}__field[aria-invalid=\"true\"] {{ border-color: var(--danger, #b42318); box-shadow: inset 0 0 0 1px var(--danger, #b42318); }}",
        f".{c}__field:disabled, .{c}__field:read-only {{ border-style: dashed; background: var(--bg-2, #f4f5f7); color: var(--muted, #666e7b); cursor: not-allowed; }}",
        f".{c}__foot {{ display: flex; flex-wrap: wrap; align-items: center; gap: 8px 12px; }} .{c}__hint {{ flex: 1 1 12em; margin: 0; color: var(--muted, #666e7b); font-size: calc(12px * var(--_fk)); }}",
        f".{c}__count {{ display: inline-flex; align-items: center; gap: 4px; margin: 0; color: var(--muted, #666e7b); font-size: calc(12px * var(--_fk)); font-variant-numeric: tabular-nums; }} .{c}__warn {{ display: none; flex: none; }}",
        f".{c}__count--over {{ color: var(--danger, #b42318); font-weight: 600; }} .{c}__count--over .{c}__warn {{ display: block; }} .{c}__buttons {{ display: flex; flex-wrap: wrap; gap: 8px; margin-inline-start: auto; }}",
        f".{c}__button {{ display: inline-flex; align-items: center; justify-content: center; box-sizing: border-box; min-height: max(24px, calc(32px * var(--_k))); padding-inline: calc(14px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 8px; background: var(--bg, #ffffff); color: var(--fg, #111318); font: inherit; font-size: calc(13px * var(--_fk)); font-weight: 600; white-space: nowrap; cursor: pointer; transition: background-color .15s; }}",
        f".{c}__button:hover:not(:disabled):not([aria-disabled=\"true\"]) {{ background: var(--bg-2, #f4f5f7); }}",
        f".{c}__button:active:not(:disabled):not([aria-disabled=\"true\"]) {{ transform: translateY(1px); }}",
        f".{c}__mention:focus-visible, .{c}__link:focus-visible, .{c}__act:focus-visible, .{c}__summary:focus-visible, .{c}__button:focus-visible {{ {ring} }}",
        f".{c}__button--primary {{ border-color: var(--accent, #2f62e8); background: var(--accent, #2f62e8); color: var(--on-accent, #ffffff); }}",
        f".{c}__button--primary:hover:not(:disabled):not([aria-disabled=\"true\"]) {{ background: color-mix(in srgb, var(--accent, #2f62e8) 86%, var(--fg, #111318)); }}",
        f".{c}__button:disabled, .{c}__button[aria-disabled=\"true\"] {{ opacity: .55; cursor: not-allowed; }}",
        # who can't comment is told why; an empty thread invites the first comment; loading draws placeholders
        f".{c}__locked {{ display: flex; align-items: flex-start; gap: 8px; margin: calc(16px * var(--_k)) 0 0; padding: calc(14px * var(--_k)) calc(16px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 12px; background: var(--bg-2, #f4f5f7); font-size: calc(13px * var(--_fk)); }} .{c}__locked > svg {{ flex: none; margin-block-start: 2px; color: var(--muted, #666e7b); }} .{c}__empty {{ display: flex; align-items: flex-start; gap: 12px; padding: calc(20px * var(--_k)); border: 1px dashed var(--line, #e5e7eb); border-radius: 12px; color: var(--muted, #666e7b); }} .{c}__empty > svg {{ flex: none; }} .{c}__note {{ margin: 0; }}",
        f".{c}__skeleton {{ display: grid; gap: calc(16px * var(--_k)); padding-block: 4px; }} .{c}__bone {{ position: relative; display: block; min-height: max(28px, calc({A})); padding-inline-start: calc({A} + var(--_gap)); }} .{c}__bone::before {{ content: \"\"; position: absolute; inset-inline-start: 0; top: 0; width: calc({A}); height: calc({A}); border-radius: {r}px; background: var(--line, #e5e7eb); }}",
        f".{c}__bone::after {{ content: \"\"; display: block; width: 64%; height: 10px; margin-block-start: 6px; border-radius: 4px; background: var(--line, #e5e7eb); animation: {c}-pulse 1.4s ease-in-out infinite alternate; }}",
        f"@keyframes {c}-pulse {{ to {{ opacity: .4; }} }}",
        f".{c}--s {{ --_k: calc(.85 * var(--density, 1)); --_fk: .93; }} .{c}--l {{ --_k: calc(1.15 * var(--density, 1)); --_fk: 1.07; }}",
        f".{c}--l :is(.{c}__act, .{c}__item, .{c}__button, .{c}__opt, .{c}__summary) {{ min-height: 44px; }} .{c}--l .{c}__act {{ min-width: 44px; }}",
    ]
    lines += [x.replace("{c}", c) for x in L["rules"]]
    lines += [
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__bone::after {{ animation: none; }} .{c}__spinner {{ animation-duration: 2s; }} :is(.{c}__act, .{c}__button, .{c}__opt):active {{ transform: none; }} .{c}__chev, .{c}__act, .{c}__opt, .{c}__button {{ transition: none; }} }}",
        f"@media (forced-colors: active) {{ :is(.{c}__avatar, .{c}__badge, .{c}__new, .{c}__field, .{c}__button, .{c}__opt, .{c}__menu, .{c}__locked, .{c}__empty, .{c}__summary) {{ border: 1px solid CanvasText; }} .{c}__replies, .{c}__comment--failed .{c}__main, .{c}__comment--internal {{ border-color: CanvasText; }} .{c}__opt:has(:checked), .{c}__button--primary {{ background: Highlight; color: HighlightText; forced-color-adjust: none; }} .{c} :is(.{c}__act, .{c}__item, .{c}__button, .{c}__field, .{c}__when--link, .{c}__mention, .{c}__link, .{c}__summary):focus-visible, .{c}__opt:has(:focus-visible) {{ outline-color: Highlight; }} .{c}__bone::before, .{c}__bone::after {{ background: GrayText; }} }}",
    ]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model
def _mention(name, to):
    return dict(mention=name, to=to)


def _url(text, to):
    return dict(link=text, to=to)


def _over(text, n=2120):
    """A draft 120 characters over the 2,000-character limit, in the content's language."""
    s = text
    while len(s) < n:
        s += " " + text
    return s[:n]


def _data(L):
    """INV-2041 for Northwind Traders: an internal thread about a short delivery, then the customer's own thread."""
    (P, pi), (M, mi), (D, di) = L["people"]

    def cm(cid, name, ini, body, clock, i, vis, own=False, guest=False, edited=False, replies=None):
        return dict(id=cid, name=name, initials=ini, body=body, vis=vis, own=own, guest=guest, edited=edited, replies=replies or [],
                    iso=f"2026-12-11T{clock}+01:00", rel=L["rel"][i], exact=L["exact"].replace("{t}", clock))

    threads = [
        cm("c1", P, pi, L["c1"], "09:40", 0, "internal", own=True, replies=[
            cm("r1", M, mi, L["r1"], "10:58", 1, "internal"),
            cm("r2", P, pi, L["r2"], "11:05", 2, "internal", own=True, edited=True)]),
        cm("c2", D, di, L["c2"], "13:20", 3, "customer", guest=True, replies=[
            cm("r3", M, mi, L["r3"], "14:32", 4, "customer")]),
    ]
    resolver = dict(name=M, iso="2026-12-11T14:40+01:00", rel=L["rel"][6], exact=L["exact"].replace("{t}", "14:40"))
    return dict(threads=threads, mine=cm("c3", P, pi, L["mine"], "14:44", 5, "internal", own=True),
                resolver=resolver, new_by=M, draft_over=_over(L["draft"]))


EN = dict(
    people=(("Priya Nair", "PN"), ("Marcus Lee", "ML"), ("Dana Okafor", "DO")),
    c1=["Northwind was billed for 48 pallets on line 3, but only 40 arrived.\n", _mention("Marcus Lee", "marcus-lee"),
        " can you check the signed delivery note from Acme Logistics before I issue a credit note?"],
    r1=["The delivery note on the PO says 40. Signed copy from Acme:\n", _url("files.fieldops.example/acme/DN-88213.pdf", "dn-88213")],
    r2=["Thanks. The credit note for 8 pallets is drafted; I'll send it once Dana confirms the count."],
    c2=["Hello, we received 40 pallets on 4 December, not 48.\nCould you send a corrected invoice? Our PO reference is NWT-55120."],
    r3=[_mention("Dana Okafor", "dana-okafor"), " thanks for flagging it. A credit note for the 8 missing pallets goes out today."],
    mine=["Credit note CN-0412 is approved. Sending it to Dana now."],
    draft=("Dana asked for the corrected invoice to show the original quantity, the 8 missing pallets and the credit as three separate lines, "
           "so their accounts payable team can match it to PO NWT-55120 without calling us."),
    rel=("5 h ago", "4 h ago", "4 h ago", "1 h ago", "12 min ago", "just now", "4 min ago"), exact="11 Dec 2026, {t} CET",
)
LONG = dict(EN,
    people=(("Priya Nair-Venkataraman", "PN"), ("Marcus Lee-Fitzgerald", "ML"), ("Dana Okafor-Whitfield", "DO")),
    c1=["Northwind Traders was billed for 48 pallets on line 3 of INV-2041, but the signed delivery note shows only 40 reached the Rotterdam cold-store dock.\n"
        "Reference: NWT-55120/INV-2041/LINE-3/PALLET-QUANTITY-DISPUTE-2026-12\n",
        _mention("Marcus Lee-Fitzgerald", "marcus-lee"), " can you check with Acme Logistics before I issue a credit note?"],
    r1=["Signed copy from Acme Logistics:\n",
        _url("files.fieldops.example/acme-logistics/delivery-notes/2026/12/DN-88213_signed_northwind-traders_dock-3-and-dock-7_revised-final-v3.pdf", "dn-88213")],
    c2=["Hello, we received 40 pallets on 4 December, not 48. Could you send a corrected invoice?\n"
        "Our PO reference is NWT-55120, and corrected invoices go to accounts-payable.northwind-traders.rotterdam-cold-store@example.com."],
    r3=[_mention("Dana Okafor-Whitfield", "dana-okafor"), " thanks for flagging it. A credit note for the 8 missing pallets goes out today."],
)
DE = dict(
    people=(("Priya Nair", "PN"), ("Marcus Lee", "ML"), ("Dana Okafor", "DO")),
    c1=["Northwind wurden in Position 3 48 Paletten berechnet, angekommen sind aber nur 40.\n", _mention("Marcus Lee", "marcus-lee"),
        " kannst du den unterschriebenen Lieferschein von Acme Logistics prüfen, bevor ich eine Gutschrift ausstelle?"],
    r1=["Laut Lieferschein zur Bestellung sind es 40. Unterschriebene Kopie von Acme:\n", _url("files.fieldops.example/acme/DN-88213.pdf", "dn-88213")],
    r2=["Danke. Die Gutschriftsanforderung über 8 Paletten ist vorbereitet; ich sende sie, sobald Dana die Menge bestätigt."],
    c2=["Guten Tag, wir haben am 4. Dezember 40 Paletten erhalten, nicht 48.\nKönnten Sie uns eine korrigierte Rechnung schicken? Unsere Bestellnummer ist NWT-55120."],
    r3=[_mention("Dana Okafor", "dana-okafor"), " danke für den Hinweis. Die Gutschrift für die 8 fehlenden Paletten geht heute raus."],
    mine=["Gutschrift CN-0412 ist freigegeben. Ich sende sie jetzt an Dana."],
    draft=("Dana möchte, dass die korrigierte Rechnung die ursprüngliche Menge, die 8 fehlenden Paletten und die Gutschrift als drei getrennte "
           "Positionen ausweist, damit die Kreditorenbuchhaltung sie der Bestellung NWT-55120 zuordnen kann."),
    rel=("vor 5 Std.", "vor 4 Std.", "vor 4 Std.", "vor 1 Std.", "vor 12 Min.", "gerade eben", "vor 4 Min."), exact="11.12.2026, {t} MEZ",
)
AR = dict(
    people=(("بريا ناير", "ب"), ("ماركوس لي", "م"), ("دانا أوكافور", "د")),
    c1=["تمت محاسبة Northwind على 48 منصّة في السطر 3، لكن لم يصل سوى 40.\n", _mention("ماركوس لي", "marcus-lee"),
        " هل يمكنك التحقق من إشعار التسليم الموقّع من Acme Logistics قبل أن أصدر إشعارًا دائنًا؟"],
    r1=["إشعار التسليم المرفق بأمر الشراء يذكر 40. النسخة الموقّعة من Acme:\n", _url("files.fieldops.example/acme/DN-88213.pdf", "dn-88213")],
    r2=["شكرًا. أعددت الإشعار الدائن لـ 8 منصّات، وسأرسله بعد أن تؤكد دانا العدد."],
    c2=["مرحبًا، استلمنا 40 منصّة في 4 ديسمبر وليس 48.\nهل يمكنكم إرسال فاتورة مصحّحة؟ رقم أمر الشراء لدينا NWT-55120."],
    r3=[_mention("دانا أوكافور", "dana-okafor"), " شكرًا على التنبيه. سيُرسل الإشعار الدائن للمنصّات الثماني الناقصة اليوم."],
    mine=["تمت الموافقة على الإشعار الدائن CN-0412. سأرسله إلى دانا الآن."],
    draft=("طلبت دانا أن تُظهر الفاتورة المصحّحة الكمية الأصلية والمنصّات الثماني الناقصة والإشعار الدائن في ثلاثة أسطر منفصلة، "
           "حتى يتمكن فريق الحسابات الدائنة لديهم من مطابقتها مع أمر الشراء NWT-55120."),
    rel=("قبل 5 ساعات", "قبل 4 ساعات", "قبل 4 ساعات", "قبل ساعة", "قبل 12 دقيقة", "الآن", "قبل 4 دقائق"),
    exact="11 ديسمبر 2026، {t} بتوقيت وسط أوروبا",
)

UI_EN = dict(
    title="Comments", reply="Reply", reply_label="Reply to {name}", reply_thread="Reply to this thread",
    resolve="Resolve", resolve_label="Resolve thread started by {name}", reopen="Reopen", reopen_label="Reopen thread started by {name}",
    more="More actions for comment by {name}", edit="Edit", copy="Copy link", delete="Delete",
    guest="Guest", edited="Edited", new="New", internal="Internal", customer="Visible to customer",
    sending="Sending…", failed="Not sent. Check your connection, then try again.", retry="Retry",
    deleted="This comment was deleted.", resolved="Resolved by {name}", count_n="{n} comments",
    label="Add a comment", reply_to="Reply to {name}", legend="Who can see it", opt_internal="Internal note", opt_customer="Visible to customer",
    hint="Ctrl+Enter or ⌘+Enter sends.", count="{n} of {max} characters", over="{n} characters over the limit",
    cancel="Cancel", discard="Discard draft", send="Comment", send_reply="Reply",
    empty="No comments yet. Ask a question or leave a note for the team working on INV-2041.", empty_ro="No comments on INV-2041 yet.",
    locked="You can read this discussion but not comment: you have view access to INV-2041.", access="Request edit access",
    loading="Loading comments…", st_new="New reply from {name}", st_failed="Your comment wasn't sent.", sep=",",
)
UI_DE = dict(
    title="Kommentare", reply="Antworten", reply_label="Antworten an {name}", reply_thread="Antworten auf diesen Thread",
    resolve="Abschließen", resolve_label="Thread von {name} abschließen", reopen="Wieder öffnen", reopen_label="Thread von {name} wieder öffnen",
    more="Weitere Aktionen für den Kommentar von {name}", edit="Bearbeiten", copy="Link kopieren", delete="Löschen",
    guest="Gast", edited="Bearbeitet", new="Neu", internal="Intern", customer="Für Kunden sichtbar",
    sending="Wird gesendet…", failed="Nicht gesendet. Prüfen Sie Ihre Verbindung und versuchen Sie es erneut.", retry="Erneut senden",
    deleted="Dieser Kommentar wurde gelöscht.", resolved="Abgeschlossen von {name}", count_n="{n} Kommentare",
    label="Kommentar hinzufügen", reply_to="Antwort an {name}", legend="Wer kann es sehen", opt_internal="Interne Notiz", opt_customer="Für Kunden sichtbar",
    hint="Strg+Eingabe oder ⌘+Eingabe sendet.", count="{n} von {max} Zeichen", over="{n} Zeichen über dem Limit",
    cancel="Abbrechen", discard="Entwurf verwerfen", send="Kommentieren", send_reply="Antworten",
    empty="Noch keine Kommentare. Stellen Sie eine Frage oder hinterlassen Sie dem Team eine Notiz zu INV-2041.", empty_ro="Noch keine Kommentare zu INV-2041.",
    locked="Sie können diese Diskussion lesen, aber nicht kommentieren: Sie haben Lesezugriff auf INV-2041.", access="Bearbeitungszugriff anfordern",
    loading="Kommentare werden geladen…", st_new="Neue Antwort von {name}", st_failed="Ihr Kommentar wurde nicht gesendet.", sep=".",
)
UI_AR = dict(
    title="التعليقات", reply="ردّ", reply_label="ردّ على {name}", reply_thread="ردّ على هذا النقاش",
    resolve="حلّ", resolve_label="حلّ النقاش الذي بدأه {name}", reopen="إعادة فتح", reopen_label="إعادة فتح النقاش الذي بدأه {name}",
    more="إجراءات أخرى لتعليق {name}", edit="تعديل", copy="نسخ الرابط", delete="حذف",
    guest="ضيف", edited="معدّل", new="جديد", internal="داخلي", customer="مرئي للعميل",
    sending="جارٍ الإرسال…", failed="لم يُرسل. تحقّق من اتصالك ثم حاول مرة أخرى.", retry="إعادة المحاولة",
    deleted="تم حذف هذا التعليق.", resolved="حلّه {name}", count_n="{n} تعليقات",
    label="أضف تعليقًا", reply_to="الرد على {name}", legend="من يمكنه رؤيته", opt_internal="ملاحظة داخلية", opt_customer="مرئي للعميل",
    hint="Ctrl+Enter أو ⌘+Enter للإرسال.", count="{n} من {max} حرف", over="{n} حرفًا فوق الحد",
    cancel="إلغاء", discard="تجاهل المسودة", send="تعليق", send_reply="ردّ",
    empty="لا توجد تعليقات بعد. اطرح سؤالًا أو اترك ملاحظة للفريق الذي يعمل على INV-2041.", empty_ro="لا توجد تعليقات على INV-2041 بعد.",
    locked="يمكنك قراءة هذا النقاش لكن لا يمكنك التعليق: لديك صلاحية عرض فقط على INV-2041.", access="طلب صلاحية التعديل",
    loading="جارٍ تحميل التعليقات…", st_new="ردّ جديد من {name}", st_failed="لم يُرسل تعليقك.", sep=",",
)

BASE = dict(data=_data(EN), ui=UI_EN, max=2000, avatars=True, vis=True, resolve=True, hint=True, composer=True)


def esc(s):
    return _h.escape(str(s))


def _num(n, sep):
    """2000 → 2,000 (or 2.000): grouped the same way in render-comments.js."""
    s, out = str(n), ""
    while len(s) > 3:
        out = sep + s[-3:] + out
        s = s[:-3]
    return s + out


def _body(c, segs):
    out = ""
    for s in segs:
        if isinstance(s, str):
            out += esc(s)
        elif s.get("mention") is not None:
            out += f'<a class="{c}__mention" href="#people/{s["to"]}">@{esc(s["mention"])}</a>'
        else:
            out += f'<a class="{c}__link" href="#files/{s["to"]}" dir="ltr">{esc(s["link"])}</a>'
    return out


def _when(c, eid, e, m):
    t = f'<time datetime="{e["iso"]}" title="{esc(e["exact"])}">'
    if m.get("time") == "exact":
        return f'<span class="{c}__when">{t}{esc(e["exact"])}</time></span>'
    return f'<a class="{c}__when {c}__when--link" href="#{eid}">{t}{esc(e["rel"])}</time> <span class="{c}__exact">{esc(e["exact"])}</span></a>'


def _meta(c, eid, e, m, T, state, new):
    s = f'<span class="{c}__by" id="{eid}-by"><b class="{c}__name">{esc(e["name"])}</b>'
    if e["guest"]:
        s += f' <span class="{c}__badge">{esc(T["guest"])}</span>'
    s += "</span>"
    if state == "pending":
        s += f' <span class="{c}__sending"><span class="{c}__spinner" aria-hidden="true"></span>{esc(T["sending"])}</span>'
    elif state != "failed":
        s += " " + _when(c, eid, e, m)
    if e["edited"]:
        s += f' <span class="{c}__edited">{esc(T["edited"])}</span>'
    if new:
        s += f' <span class="{c}__new">{esc(T["new"])}</span>'
    if m.get("vis"):
        s += f' <span class="{c}__vis {c}__vis--{e["vis"]}">{icon("lock" if e["vis"] == "internal" else "eye", 14)}{esc(T[e["vis"]])}</span>'
    return s


def _bar(c, eid, e, m, T, top, deleted, resolved, own):
    ro = m.get("readonly")
    name = e["name"]
    out = ""
    if top and not ro and not resolved:
        lab = "" if deleted else f' aria-label="{esc(T["reply_label"].replace("{name}", name))}"'
        out += f'<button class="{c}__act" type="button"{lab}>{esc(T["reply"])}</button>'
    if top and m.get("resolve") and not ro:
        k = "reopen" if resolved else "resolve"
        lab = "" if deleted else f' aria-label="{esc(T[k + "_label"].replace("{name}", name))}"'
        out += f'<button class="{c}__act" type="button"{lab}>{esc(T[k])}</button>'
    return out


def _more(c, eid, e, m, T, own):
    """More actions: a disclosure at the end of the comment's head line (comments.js opens it)."""
    mid = f"{eid}-menu"
    shown = bool(m.get("actions")) and e["id"] == "c1"
    items = ([("edit", T["edit"], "")] if own else []) + [("copy", T["copy"], "")] + ([("delete", T["delete"], f" {c}__item--danger")] if own else [])
    lis = "".join(f'<li><button class="{c}__item{d}" type="button" data-action="{a}">{esc(t)}</button></li>' for a, t, d in items)
    return (f'<div class="{c}__more"><button class="{c}__act {c}__act--more" type="button" aria-expanded="{"true" if shown else "false"}" '
            f'aria-controls="{mid}" aria-label="{esc(T["more"].replace("{name}", e["name"]))}">{icon("more", 16)}</button>'
            f'<ul class="{c}__menu" id="{mid}"{"" if shown else " hidden"}>{lis}</ul></div>')


def _comment(c, p, e, m, T, ind, top, resolved):
    deleted = top and bool(m.get("deleted")) and e["id"] == "c1"
    state = e.get("state")
    own = e["own"] and not m.get("readonly")
    new = bool(m.get("new")) and e["id"] == "r3"
    cls = f"{c}__comment"
    if m.get("vis") and not deleted:
        cls += f" {c}__comment--{e['vis']}"
    if e["guest"] and not deleted:
        cls += f" {c}__comment--guest"
    if own and not deleted:
        cls += f" {c}__comment--own"
    if deleted:
        cls += f" {c}__comment--deleted"
    if state:
        cls += f" {c}__comment--{state}"
    if new:
        cls += f" {c}__comment--new"
    eid = f"{p}-{e['id']}"
    head = f'{ind}<article class="{cls}" id="{eid}"'
    if not deleted:
        head += f' aria-labelledby="{eid}-by"'
    if state == "pending":
        head += ' aria-busy="true"'
    out = [head + ">"]
    if m.get("avatars"):
        if deleted:
            out.append(f'{ind}  <span class="{c}__avatar {c}__avatar--none" aria-hidden="true"></span>')
        else:
            out.append(f'{ind}  <span class="{c}__avatar" aria-hidden="true">{esc(e["initials"])}</span>')
    out.append(f'{ind}  <div class="{c}__main">')
    if deleted:
        out.append(f'{ind}    <p class="{c}__body {c}__body--deleted">{esc(T["deleted"])}</p>')
    else:
        more = "" if state else _more(c, eid, e, m, T, own)
        out.append(f'{ind}    <div class="{c}__head"><p class="{c}__meta">{_meta(c, eid, e, m, T, state, new)}</p>{more}</div>')
        out.append(f'{ind}    <p class="{c}__body">{_body(c, e["body"])}</p>')
    if state == "failed":
        out.append(f'{ind}    <div class="{c}__failed">{icon("alert", 16)}<p class="{c}__note">{esc(T["failed"])}</p>'
                   f'<button class="{c}__act {c}__act--retry" type="button">{esc(T["retry"])}</button></div>')
    elif state != "pending":
        bar = _bar(c, eid, e, m, T, top, deleted, resolved, own)
        if bar:
            out.append(f'{ind}    <div class="{c}__bar">{bar}</div>')
    out += [f"{ind}  </div>", f"{ind}</article>"]
    return out


def _composer(c, p, m, T, ind, t=None):
    reply = t is not None
    fid = f"{p}-{t['id']}-reply" if reply else f"{p}-new"
    draft = m["data"]["draft_over"] if (m.get("over") and not reply) else ""
    n, mx, sep = len(draft), m["max"], T["sep"]
    over = n > mx
    out = [f'{ind}<form class="{c}__composer{f" {c}__composer--reply" if reply else ""}">']
    if not reply and m.get("vis"):
        opts = "".join(
            f'<label class="{c}__opt"><input class="{c}__radio" type="radio" name="{p}-vis" value="{v}"{" checked" if v == "internal" else ""}>'
            f'{icon("lock" if v == "internal" else "eye", 14)}{esc(T["opt_" + v])}</label>' for v in ("internal", "customer"))
        out.append(f'{ind}  <fieldset class="{c}__pick"><legend class="{c}__legend">{esc(T["legend"])}</legend>{opts}</fieldset>')
    if reply:
        deleted = bool(m.get("deleted")) and t["id"] == "c1"
        label = T["reply_thread"] if deleted else T["reply_to"].replace("{name}", t["name"])
    else:
        label = T["label"]
    hint = bool(m.get("hint")) and not reply
    desc = f"{fid}-count" + (f" {fid}-hint" if hint else "")
    inv = ' aria-invalid="true"' if over else ""
    out.append(f'{ind}  <label class="{c}__label" for="{fid}">{esc(label)}</label>')
    out.append(f'{ind}  <textarea class="{c}__field" id="{fid}" name="comment" rows="{2 if reply else 3}" required data-max="{mx}" aria-describedby="{desc}"{inv}>{esc(draft)}</textarea>')
    out.append(f'{ind}  <div class="{c}__foot">')
    if hint:
        out.append(f'{ind}    <p class="{c}__hint" id="{fid}-hint">{esc(T["hint"])}</p>')
    text = T["over"].replace("{n}", _num(n - mx, sep)) if over else T["count"].replace("{n}", _num(n, sep)).replace("{max}", _num(mx, sep))
    out.append(f'{ind}    <p class="{c}__count{f" {c}__count--over" if over else ""}" id="{fid}-count" data-count="{esc(T["count"])}" data-over="{esc(T["over"])}">'
               f'{icon("alert", 14, c + "__warn")}<span class="{c}__num">{esc(text)}</span></p>')
    out.append(f'{ind}    <div class="{c}__buttons"><button class="{c}__button" type="reset" data-discard="{esc(T["discard"])}">{esc(T["cancel"])}</button>'
               f'<button class="{c}__button {c}__button--primary" type="submit">{esc(T["send_reply"] if reply else T["send"])}</button></div>')
    out.append(f"{ind}  </div>")
    out.append(f"{ind}</form>")
    return out


def _thread(c, p, t, m, T, first):
    resolved = bool(m.get("resolved")) and t["id"] == "c1"
    out = [f'    <li class="{c}__thread{f" {c}__thread--resolved" if resolved else ""}">']
    ind = "      "
    if resolved:
        r = m["data"]["resolver"]
        when = r["exact"] if m.get("time") == "exact" else r["rel"]
        n = str(1 + len(t["replies"]))
        who = "" if m.get("deleted") else f'<b class="{c}__name">{esc(t["name"])}</b> · '
        out.append(f'{ind}<details class="{c}__fold"{" open" if m.get("open") else ""}><summary class="{c}__summary">{icon("check", 16)}'
                   f'<span class="{c}__sum">{who}{esc(T["resolved"].replace("{name}", r["name"]))} · <time datetime="{r["iso"]}" title="{esc(r["exact"])}">{esc(when)}</time>'
                   f' · {esc(T["count_n"].replace("{n}", n))}</span>{icon("chevron", 16, c + "__chev")}</summary>')
        ind = "        "
    out += _comment(c, p, t, m, T, ind, True, resolved)
    if t["replies"]:
        out.append(f'{ind}<ol class="{c}__replies">')
        for r in t["replies"]:
            out.append(f"{ind}  <li>")
            out += _comment(c, p, r, m, T, ind + "    ", False, resolved)
            out.append(f"{ind}  </li>")
        out.append(f"{ind}</ol>")
    if m.get("replying") and first and not resolved and not m.get("readonly"):
        out += _composer(c, p, m, T, ind, t)
    if resolved:
        out.append("      </details>")
    out.append("    </li>")
    return out


def render(look, m, uid="discussion"):
    """HTML for one look in one state. m is BASE updated with the time format, size, state, content and parts."""
    m = {**BASE, **m}
    c = f"cmt-{look['id']}"
    p = uid
    T = m["ui"]
    D = m["data"]
    mods = f" {c}--{m['size']}" if m.get("size") and m["size"] != "m" else ""
    attrs = f'class="{c}{mods}" aria-labelledby="{p}-title" data-ug="comments"'
    if m.get("lang"):
        attrs += f' lang="{m["lang"]}"'
    if m.get("dir"):
        attrs += f' dir="{m["dir"]}"'
    busy = bool(m.get("loading") or m.get("empty"))
    shown = [] if busy else [t for t in D["threads"] if m.get("only") is None or t["id"] in m["only"]]
    mine = None
    if not busy and (m.get("pending") or m.get("failed")):
        mine = dict(D["mine"], state="failed" if m.get("failed") else "pending")
    total = 0
    for t in shown:
        total += 1 + len(t["replies"])
        if m.get("deleted") and t["id"] == "c1":
            total -= 1
    title = esc(T["title"]) + (f' <span class="{c}__total">{total}</span>' if shown else "")
    out = [f"<section {attrs}>", f'  <h2 class="{c}__title" id="{p}-title">{title}</h2>']
    status = ""
    if m.get("loading"):
        status = T["loading"]
    elif mine and m.get("failed"):
        status = T["st_failed"]
    elif m.get("new") and any(t["id"] == "c2" for t in shown):
        status = T["st_new"].replace("{name}", D["new_by"])
    out.append(f'  <p class="{c}__status" role="status">{esc(status)}</p>')
    if m.get("loading"):
        out.append(f'  <div class="{c}__skeleton" aria-hidden="true" aria-busy="true"><span class="{c}__bone"></span><span class="{c}__bone"></span><span class="{c}__bone"></span></div>')
    elif m.get("list") is False:
        pass
    elif not shown and not mine:
        out.append(f'  <div class="{c}__empty">{icon("comment", 20)}<p class="{c}__note">{esc(T["empty_ro"] if m.get("readonly") else T["empty"])}</p></div>')
    else:
        out.append(f'  <ol class="{c}__list">')
        for i, t in enumerate(shown):
            out += _thread(c, p, t, m, T, i == 0)
        if mine:
            out.append(f'    <li class="{c}__thread">')
            out += _comment(c, p, mine, m, T, "      ", True, False)
            out.append("    </li>")
        out.append("  </ol>")
    if m.get("readonly"):
        out.append(f'  <p class="{c}__locked">{icon("lock", 16)}<span>{esc(T["locked"])} <a class="{c}__link" href="#request-access">{esc(T["access"])}</a></span></p>')
    elif m.get("composer") is not False:
        out += _composer(c, p, m, T, "  ")
    out.append("</section>")
    return "\n".join(out)


def named(html):
    """The thread is a region named by its visible heading; every button has words or a label; every textarea a label."""
    buttons = _re.findall(r"<button [^>]*>.*?</button>", html)
    fields = _re.findall(r'<textarea [^>]*?\sid="([^"]+)"', html)
    return ('aria-labelledby="' in html and '__title" id="' in html
            and all(_re.sub(r"<[^>]+>", "", b).strip() or 'aria-label="' in b for b in buttons)
            and all(f'for="{f}"' in html for f in fields))


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = ("focus-visible", ":hover", ":active", ":disabled", 'aria-disabled="true"', '[aria-invalid="true"]', ":read-only",
                "__count--over", "__menu", "__fold", "__summary", "__failed", "__sending", "__spinner", "__body--deleted", "__vis--customer",
                "__badge", "__new", "__locked", "__empty", "__skeleton", "__opt:has(:checked)", "__composer--reply", "--s ", "--l ",
                "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover Reply", m={}, force="hover"),
    dict(id="focus", name="Focus Reply", m={}, force="focus"),
    dict(id="pressed", name="Pressed Reply", m={}, force="active"),
    dict(id="replying", name="Replying", m=dict(replying=True)),
    dict(id="actions", name="More actions open", m=dict(actions=True)),
    dict(id="error", name="Over the limit", m=dict(over=True)),
    dict(id="sending", name="Sending", m=dict(pending=True)),
    dict(id="failed", name="Not sent", m=dict(failed=True)),
    dict(id="resolved", name="Resolved", m=dict(resolved=True)),
    dict(id="empty", name="Empty", m=dict(empty=True)),
    dict(id="readonly", name="Read-only", m=dict(readonly=True)),
    dict(id="loading", name="Loading", m=dict(loading=True)),
]
PARITY_STATES = ("default", "replying", "actions", "failed")

CONTENT = [
    dict(id="long", name="Long names, words and links", m=dict(data=_data(LONG))),
    dict(id="translated", name="Translated (German)", m=dict(lang="de", ui=UI_DE, data=_data(DE))),
    dict(id="rtl", name="Right to left (Arabic)", m=dict(lang="ar", dir="rtl", ui=UI_AR, data=_data(AR))),
    dict(id="deleted", name="Deleted comment", m=dict(deleted=True)),
]

CONTROLS = [
    dict(id="time", name="Time", default="relative", options=[
        dict(id="relative", name="Relative", m={}),
        dict(id="exact", name="Exact", m=dict(time="exact"))]),
    dict(id="size", name="Size", default="m", options=[
        dict(id="s", name="S", m=dict(size="s")),
        dict(id="m", name="M", m={}),
        dict(id="l", name="L", m=dict(size="l"))]),
]

PARTS = [
    dict(id="avatars", name="Avatars", m=dict(avatars=True), off=dict(avatars=False), on=True),
    dict(id="vis", name="Internal or customer", m=dict(vis=True), off=dict(vis=False), on=True),
    dict(id="resolve", name="Resolve", m=dict(resolve=True), off=dict(resolve=False), on=True),
    dict(id="hint", name="Shortcut hint", m=dict(hint=True), off=dict(hint=False), on=True),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Comments", "author, time and text")
WIDTH_LABEL = "Panel width"
JS = dict(file="comments.js", parts=["*"], required=True, note="More actions, the live character count and Ctrl+Enter need",
          facts="opens More actions, keeps the character count live and sends with Ctrl+Enter or ⌘+Enter")
# hover, focus and pressed show on the first thread's Reply, not on any More actions button
FORCE_FIRST = ("__act", "__act", ':first-child:not([data-force] li + li *):not([data-force] [class*="__replies"] *):not([data-force] [class*="__more"] *)')
ANATOMY_DEMO = dict(avatars=True, vis=True, resolve=True, hint=True)
ANATOMY_BOX = "__list"
ANATOMY_SIDES = {"__title": "top", "__avatar": "left", "__meta": "right", "__more": "right", "__badge": "right", "__vis": "right", "__body": "right",
                 "__mention": "right", "__bar": "right", "__replies": "left", "__pick": "left", "__field": "left", "__count": "bottom"}
ANATOMY_PICK = {"__avatar": 0, "__meta": 0, "__more": 0, "__vis": 0, "__body": 0, "__mention": 0, "__bar": 0, "__badge": 0}


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the panel controls, then state, then the parts switched on.
    The page's render-comments.js composes the same way; tools/check.py compares the two."""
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
    """What render-comments.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
ONE = dict(only=["c2"], composer=False)   # the customer's thread on its own
SMALL = dict(only=["c1"], composer=False)  # the internal thread on its own
OVER_ONLY = dict(over=True, list=False, vis=False)

EDGES = [
    dict(id="long-text", title="Long names, words and links", why="Comments hold whatever people paste: a 70-character reference with no spaces, a file link with five folders, an email address. One unbroken token pushes the actions and the time off a side panel.",
         rule="Break long words and links anywhere inside the body, wrap names under the avatar and keep the time on its own. Never cut a comment short: show it in full and let the thread scroll.",
         ms=[dict(CONTENT[0]["m"], composer=False)], wide=True),
    dict(id="translation", title="Translated", why="German labels run a third longer (Kommentar hinzufügen, Wieder öffnen) and relative times change word order (vor 4 Std.). Fixed-width actions and counters overflow.",
         rule="Translate every string with its placeholders, including the counter, the relative times and the screen-reader names of Reply and More actions. Actions and the composer footer wrap instead of overflowing.",
         ms=[dict(CONTENT[1]["m"])], wide=True),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the avatar, the reply line and the actions belong on the right. A file link inside Arabic text can come out scrambled as the browser reorders its slashes and dots.",
         rule="Lay out with logical properties (margin-inline, border-inline-start), set dir on the section and give links dir=\"ltr\" so a path reads in one piece. Mirror the resolved chevron; keep numbers and IDs as typed.",
         ms=[dict(CONTENT[2]["m"])], wide=True),
    dict(id="narrow", title="Narrow side panels", why="Comments usually live in a 320 to 400px column beside the invoice or ticket, where name, badge, time and visibility can't share a line.",
         rule="Let the meta line wrap, keep replies at one fixed indent and let the composer's footer stack the hint, the counter and the buttons.",
         ms=[dict(ONE, width="narrow", composer=True)]),
    dict(id="formatting", title="Line breaks, mentions and links", why="People write in short paragraphs and paste references. Collapsing their line breaks merges a question into the sentence above it, and rendering their text as HTML lets one comment inject markup.",
         rule="Escape the text and keep its line breaks with white-space: pre-line. Mentions are links to the person, written @ plus their full name; pasted links are real links named by their text.",
         ms=[dict(SMALL)]),
    dict(id="exact-time", title="Relative and exact time", why="“4 h ago” is fine for a glance and useless in a dispute about when the customer was told something. A page left open also makes relative times stale.",
         rule="Put the exact time and zone in datetime and title, in text screen readers read and on focus of the time link, which is the comment's permalink. Offer exact time for records that get audited.",
         ms=[dict(ONE), dict(ONE, time="exact")]),
    dict(id="one-level", title="Replies one level deep", why="Nested replies indent a little more each time until a reply in a side panel is three words wide, and people can't tell which reply answers which.",
         rule="Replies sit one level under the comment that started the thread. A reply to a reply joins the same list and starts with an @mention of the person it answers.",
         ms=[dict(ONE, replying=True)]),
    dict(id="resolve", title="Resolve and reopen", why="Settled threads bury the open question under old back-and-forth, but deleting them loses the decision and who made it.",
         rule="Resolve folds the thread into a native details that says whose thread it was, who resolved it, when and how many comments it holds. Opening it shows the thread and Reopen; nobody can reply until it's reopened.",
         ms=[dict(SMALL, resolved=True), dict(SMALL, resolved=True, open=True)]),
    dict(id="deleted", title="Deleted comments with replies", why="Removing a comment that has replies leaves answers to a question nobody can see, and the thread stops making sense.",
         rule="Keep its place with “This comment was deleted.”, drop the author, the text and More actions, and keep the replies and the thread's Reply. Ask before deleting a comment others replied to.",
         ms=[dict(SMALL, deleted=True)]),
    dict(id="sending", title="Sending and not sent", why="A comment that vanishes while it posts gets typed twice; one that fails silently is lost, often with a long explanation in it.",
         rule="Show the comment at once, muted, with Sending… in place of its time. If it fails, keep the text where it is, say Not sent in words with an icon and an edge, and offer Retry. The status line announces the failure.",
         ms=[dict(only=[], pending=True, composer=False), dict(only=[], failed=True, composer=False)]),
    dict(id="internal", title="Internal notes and customer replies", why="On a record a customer can also see, one wrong comment shares the margin you're arguing about. A yellow tint alone doesn't tell a colour-blind agent, or a screen reader, who will read it.",
         rule="Say who can see each comment in words with an icon (Internal, Visible to customer), mark guests with a Guest badge and an outlined avatar, and make the composer's choice a pair of labelled radios that starts on Internal note.",
         ms=[dict(SMALL, only=None, composer=True)]),
    dict(id="permission", title="People who can only read", why="A viewer who finds no composer thinks the page is broken, or that comments are off for everyone, and asks in another channel.",
         rule="Replace the composer with a note that says why they can't comment and how to get access. Hide Reply, Resolve, Edit and Delete; keep Copy link in More actions.",
         ms=[dict(ONE, readonly=True)]),
    dict(id="announce", title="New comments", why="Comments from others arrive while someone reads or types. Moving focus to them breaks the reply being written; inserting them silently means a screen reader user never knows.",
         rule="Insert new comments in place without moving focus, mark them New in words and write “New reply from Marcus Lee” into the polite role=\"status\" line, which screen readers announce when they're free.",
         ms=[dict(ONE, new=True)]),
    dict(id="empty", title="An empty thread", why="An empty panel reads as “nothing to see” or “still loading”, and nobody starts the discussion that belongs on the record instead of in email.",
         rule="Say there are no comments yet and what the space is for, with the composer right under it. Read-only viewers get a plain sentence instead of an invitation they can't accept.",
         ms=[dict(empty=True, hint=False), dict(empty=True, readonly=True)]),
    dict(id="limit", title="Character limit", why="A maxlength silently cuts a pasted explanation mid-sentence, and a counter that only turns red tells nobody how much to cut.",
         rule="No maxlength: count as people type (“1,840 of 2,000 characters”), and past the limit say “120 characters over the limit” with an icon, mark the field aria-invalid and stop the send. The counter is in aria-describedby.",
         ms=[dict(OVER_ONLY)]),
]

SPEC = dict(
    use=["Discussion attached to one record: an invoice, a ticket, a purchase order, a design under review.",
         "Questions and decisions that need to stay with the record, with who said what and when.",
         "Records shared with customers or guests, where some notes are internal and some are for them."],
    avoid=[("A history of field changes and system events", "an activity timeline"),
           ("Live chat with someone waiting for an answer", "a chat or messaging view with presence and typing"),
           ("Notifications from many records", "a notification inbox that links to each record's comments"),
           ("One-off feedback on a whole page", "a feedback form")],
    anatomy=[("Title", "__title", "Required", "An h2 with the count; the section is labelled by it, so it's a region. Match the level to your page."),
             ("Avatar", "__avatar", "Optional", "Initials, hidden from screen readers: the name is in the text beside it. Guests get an outlined one."),
             ("Author and time", "__meta", "Required", "The name, a Guest badge for outsiders, the time (a permalink with the exact time) and Edited."),
             ("Guest badge", "__badge", "Optional", "Says Guest in words for anyone outside the workspace, such as the customer's contact."),
             ("Who can see it", "__vis", "Optional", "Internal or Visible to customer, in words with a lock or an eye."),
             ("Body", "__body", "Required", "The text people typed, escaped, with line breaks kept and long words broken."),
             ("Mention", "__mention", "Optional", "A link to the person, @ plus their full name."),
             ("More actions", "__more", "Required", "A ⋯ button at the end of the author line, named for the comment, with aria-expanded: Edit and Delete on your own comments, Copy link on all."),
             ("Thread actions", "__bar", "Required", "Reply and Resolve, under the comment that starts the thread. Replies have none: a reply goes to the thread."),
             ("Replies", "__replies", "Optional", "One level of replies in an ordered list, on a line under the parent's avatar."),
             ("Visibility choice", "__pick", "Optional", "Two labelled radios, Internal note first and chosen."),
             ("Comment field", "__field", "Required", "A labelled textarea, required, with no maxlength."),
             ("Counter", "__count", "Required", "Characters used of the limit, or how far over it; in the field's aria-describedby.")],
    keys=[("Tab", "Moves through each comment's time link and More actions, the mentions and links in its text, then the thread's Reply and Resolve; at the end the visibility choice, the comment field, Cancel and Comment."),
          ("Enter / Space", "Presses Reply, Resolve, Retry or More actions; Enter on More actions opens its list and Tab moves through Edit, Copy link and Delete."),
          ("Esc", "Closes More actions and returns focus to its button (comments.js)."),
          ("← → ↑ ↓", "Move between Internal note and Visible to customer (native radios)."),
          ("Ctrl+Enter / ⌘+Enter", "Sends from the comment field (comments.js). An empty or over-long comment isn't sent; the browser or the counter says why."),
          ("Enter (summary)", "Opens and closes a resolved thread (native details).")],
    sr=[("The thread", "“Comments 5, region”, then “Comments 5, heading level 2”, then “list, 2 items”."),
        ("A comment", "“Dana Okafor Guest, article”, then the time, “1 h ago 11 Dec 2026, 13:20 CET, link”, Visible to customer, More actions, then the text."),
        ("Reply and More actions", "“Reply to Dana Okafor, button”; “More actions for comment by Dana Okafor, button, collapsed”."),
        ("A resolved thread", "“Priya Nair · Resolved by Marcus Lee · 4 min ago · 3 comments”, with collapsed or expanded; the wording varies by screen reader."),
        ("The comment field", "“Add a comment, edit text, required”, then “0 of 2,000 characters. Ctrl+Enter or ⌘+Enter sends.”"),
        ("A new or failed comment", "“New reply from Marcus Lee” or “Your comment wasn't sent”, from the status line, without moving focus.")],
    responsive=[("Narrow panels", "The meta line wraps under the name; replies keep one indent; the composer footer stacks."),
                ("Long text", "Words, links and names break anywhere instead of overflowing; nothing is cut short."),
                ("Touch", "Size L gives actions, menu items, buttons and the visibility choice a 44px target."),
                ("Zoom 200%", "Everything wraps in reading order; the More actions list stays under its button."),
                ("High contrast", "Avatars, badges, the field and buttons keep a CanvasText edge; the chosen option, Comment and focus use Highlight."),
                ("Reduced motion", "The loading placeholders stop pulsing, the spinner turns slowly and buttons don't move when pressed.")],
    dos=[(dict(ONE), "Don't hide the composer without saying why.",
          dict(ONE, readonly=True), "Do say why, and how to get access."),
         (dict(only=[], failed=True, composer=False, ui=dict(UI_EN, failed="Error.")), "Don't drop a comment that failed or show a bare error.",
          dict(only=[], failed=True, composer=False), "Do keep the text in place and offer Retry."),
         (dict(OVER_ONLY, ui=dict(UI_EN, over="Too long")), "Don't say only that it's too long.",
          dict(OVER_ONLY), "Do say how much to cut."),
         (dict(empty=True, hint=False, ui=dict(UI_EN, empty="No data.")), "Don't leave an empty thread unexplained.",
          dict(empty=True, hint=False), "Do say what the space is for."),
         ],
)
