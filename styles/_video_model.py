"""Video players, covered end to end: one anatomy (the picture with a <video> in it, a bar of real controls, the
title and a status line that speaks only when the state changes), six looks, every state and the edge cases of playing
media in a page. Rendered by render() here and, in the browser, by src/assets/js/render-video.js (a line-for-line
port; tools/check.py compares the two).

Anatomy:  <figure class="vid-{look}" [lang] [dir] data-ug="video" data-duration="245" [data-state] [aria-label]>
            <div __frame>                                   the picture: a fixed dark surface, 16:9
              [<svg __poster aria-hidden>]                  the gallery's stand-in for your poster
              <video __media controls playsinline preload="metadata" [muted] aria-label>     no src: add yours
              [<p __cue data-cue hidden>]                   video.js writes the captions here
              <p __wait hidden>Buffering…</p>
              <div __fail hidden> <p __error> <button __retry>Retry</button> </div>
            </div>
            <div __bar hidden>                              the custom controls: video.js shows them
              <button __play data-play data-pause data-replay aria-label="Play"> <svg __ico> ×3 </button>
              <span __time> <span __cur>0:00</span> <span __sep aria-hidden>/</span> <span __dur>4:05</span> </span>
              <input __seek type="range" min="0" max="245" step="1" value="0" aria-label="Seek" data-of="{t} of {d}">
              <span __vol> <button __mute __btn aria-pressed aria-label="Mute"> [<input __level type="range" aria-label="Volume">] </span>
              [<span __opts> [<button __cc __btn aria-pressed aria-label="Captions" data-none>]
                [<select __speed aria-label="Playback speed">] [<button __full __btn data-enter data-exit aria-label="Full screen">] </span>]
            </div>
            <p __live role="status" data-playing data-paused data-ended data-cc-on data-cc-off data-muted data-unmuted>
            [<figcaption __title> <span __name> <span __meta> </figcaption>]
          </figure>
The markup is complete without the script: a native <video controls> (the browser's own controls) over the picture,
and the title. The bar ships with hidden; video.js takes the native controls off and shows it.
The copied code has no src and no poster, because the gallery holds no media files: the picture is a drawing in
inline SVG. Delete it, and give the <video> your src, your poster and a <track kind="captions">.
Gallery demo: while the <video> has no source, video.js runs the same interface on a clock of its own over
data-duration seconds, so every control can be tried. With a real source the media element drives everything.
"""
import html as _h
import re as _re

SVG = ('<svg class="{c}__ico" aria-hidden="true" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
       'stroke-width="2" stroke-linecap="round" stroke-linejoin="round"{h}>{p}</svg>')
ICONS = {"play": '<path d="m8 5 11 7-11 7z"/>',
         "pause": '<path d="M9 5v14M15 5v14"/>',
         "replay": '<path d="M4 12a8 8 0 1 0 2.6-5.9"/><path d="M4 4v5h5"/>',
         "sound": '<path d="M4 9.5v5h3.5l4.5 4v-13l-4.5 4z"/><path d="M15.5 9a4.5 4.5 0 0 1 0 6"/><path d="M18.2 6.5a8 8 0 0 1 0 11"/>',
         "muted": '<path d="M4 9.5v5h3.5l4.5 4v-13l-4.5 4z"/><path d="m16 9.5 5 5M21 9.5l-5 5"/>',
         "cc": '<rect x="3" y="5.5" width="18" height="13" rx="2.5"/><path d="M10.5 10.6a2 2 0 1 0 0 2.8M16.5 10.6a2 2 0 1 0 0 2.8"/>',
         "enter": '<path d="M4 9V5h4M20 9V5h-4M4 15v4h4M20 15v4h-4"/>',
         "exit": '<path d="M8 4v4H4M16 4v4h4M8 20v-4H4M16 20v-4h4"/>'}
# The picture: a screen recording drawn in shapes, 320 × 180 (16:9). Fixed colours, like a photograph: the same in
# either theme. It stands in for your poster and is never the video itself.
POSTER = ('<svg class="{c}__poster" aria-hidden="true" viewBox="0 0 320 180" preserveAspectRatio="xMidYMid slice">'
          '<rect width="320" height="180" fill="#1b222d"/><rect x="24" y="22" width="272" height="136" rx="8" fill="#273142"/>'
          '<path d="M32 22h52v136H32a8 8 0 0 1-8-8V30a8 8 0 0 1 8-8z" fill="#212a38"/>'
          '<path d="M38 42h32M38 58h24M38 72h28M38 86h20" stroke="#4a5a72" stroke-width="5" stroke-linecap="round"/>'
          '<rect x="102" y="38" width="92" height="10" rx="5" fill="#dfe6f0"/>'
          '<path d="M102 62h180v24H102zM102 92h180v24H102zM102 122h180v24H102z" fill="#313d52"/>'
          '<circle cx="116" cy="74" r="5" fill="#35c2a1"/><circle cx="116" cy="104" r="5" fill="#f2b84b"/><circle cx="116" cy="134" r="5" fill="#6b7d95"/>'
          '<path d="M130 74h62M130 104h78M130 134h50" stroke="#8494ab" stroke-width="5" stroke-linecap="round"/>'
          '<rect x="238" y="68" width="34" height="12" rx="6" fill="#4f8ff7"/></svg>')


def ico(c, name, hidden=False):
    return SVG.replace("{c}", c).replace("{h}", " hidden" if hidden else "").replace("{p}", ICONS[name])


# ------------------------------------------------------------------ looks (the skin over the anatomy)
# vars: the look's private values on the root, over _VARS. --_ink and --_dim are the inks of the controls, --_inv the ink on a
# pressed button, --_soft a hovered button, --_on and --_off the scrubber's fill and rail, --_ring focus, --_pop the
# speed list, --_page the surface in full screen, --_th the rail's height, --_tr the thumb's corner, --_cue how far
# the captions sit above the bottom of the picture. rules: the look's own CSS, {c} = the look. forced: more rules
# for forced colours. Looks whose controls sit on the picture use fixed light inks on fixed dark fills (rule R1);
# looks whose controls sit on the page read the theme tokens.
_VARS = dict(k="var(--density, 1)", w="560px", r="16px", ink="var(--fg, #111318)", dim="var(--muted, #666e7b)", inv="var(--bg, #ffffff)",
             soft="color-mix(in srgb, var(--_ink) 12%, transparent)", off="color-mix(in srgb, var(--_ink) 50%, transparent)", on="var(--_ink)",
             ring="var(--accent, #2f62e8)", pop="var(--bg, #ffffff)", page="var(--bg, #ffffff)", th="4px", cue="12px", to="to right")
_ON_DARK = dict(ink="#ffffff", dim="#c9ced6", inv="#111318", ring="#ffffff", pop="#1c1f25", page="#000000")
# a bar on the picture fades during playback with the pointer still (video.js sets data-idle), and steps aside for the error message
_IDLE = ('.{c}[data-idle]:not(:focus-within) .{c}__bar { opacity: 0; } .{c}[data-idle]:not(:focus-within) .{c}__bar, .{c}[data-idle]:not(:focus-within) .{c}__bar > * { pointer-events: none; } '
         '.{c}[data-state="error"] .{c}__bar { visibility: hidden; }')
_OVER = ".{c}__frame, .{c}__bar { grid-area: 1 / 1; }"
LOOKS = [
    dict(id="docked", name="Docked bar", family="Bar", vars={},
         rules=[".{c}__frame { border-end-start-radius: 0; border-end-end-radius: 0; }",
                ".{c}__bar { border: 1px solid var(--line, #e5e7eb); border-block-start: 0; border-radius: 0 0 var(--_r) var(--_r); background: var(--bg-2, #f4f5f7); } .{c}__opts { margin-inline-start: auto; }"],
         note="The reference player: one row of controls docked under the picture, in the page's own colours, so nothing ever covers the video. For help centres, docs and course pages. The copied video has no src: add yours."),
    dict(id="overlay", name="Overlay bar", family="Immersive", vars=dict(_ON_DARK, cue="96px"),
         rules=[_OVER,
                ".{c}__bar { z-index: 1; align-self: end; padding-block-start: 0; border-end-start-radius: var(--_r); border-end-end-radius: var(--_r); background-color: rgba(13, 14, 18, .78); color-scheme: dark; transition: opacity .2s; }",
                ".{c}__seek { order: -1; flex: 1 0 100%; }",
                _IDLE],
         forced=".{c}__bar { border-block-start: 1px solid CanvasText; }",
         note="The bar lies over the bottom of the picture, the scrubber across its full width with the buttons under it. It fades only during playback with the pointer still, and stays while paused or focused. For media pages where the picture should be as large as it can."),
    dict(id="minimal", name="Minimal", family="Minimal",
         vars=dict(_ON_DARK, dim="#ffffff", soft="rgba(255, 255, 255, .22)", th="3px", cue="100px", chip="rgba(13, 14, 18, .72)"),
         rules=[_OVER,
                # the bar covers the picture but only its controls take the pointer, so a click on the picture still plays and pauses
                ".{c}__bar { z-index: 1; display: grid; grid-template: minmax(0, 1fr) auto auto / auto minmax(0, 1fr) auto auto; align-items: center; gap: 0 6px; padding: calc(10px * var(--_k)) calc(10px * var(--_k)) 0; color-scheme: dark; pointer-events: none; transition: opacity .2s; } .{c}__bar > * { pointer-events: auto; }",
                ".{c}__play { grid-area: 1 / 1 / 2 / -1; place-self: center; width: clamp(44px, 16%, 64px); height: auto; aspect-ratio: 1; border-radius: 50%; background-color: #ffffff; color: #111318; } .{c}__play .{c}__ico { width: 28px; height: 28px; }",
                ".{c}__play:hover { background-color: #ffffff; box-shadow: 0 0 0 6px rgba(255, 255, 255, .3); }",
                ".{c}__time, .{c}__vol, .{c}__opts { border-radius: 999px; background-color: var(--_chip); } .{c}__time { grid-area: 2 / 1; padding: 4px 10px; } .{c}__vol { grid-area: 2 / 3; margin: 0; } .{c}__opts { grid-area: 2 / 4; }",
                ".{c}__btn { border-radius: 50%; } .{c}__speed { border-color: transparent; border-radius: 999px; } .{c}__level { margin-inline-end: 10px; }",
                ".{c}__seek { grid-area: 3 / 1 / 4 / -1; margin: calc(8px * var(--_k)) calc(-10px * var(--_k)) 0; border-radius: 0 0 var(--_r) var(--_r); background-color: var(--_chip); }",
                ".{c}__wait { align-self: start; margin-block-start: 12px; }",
                _IDLE],
         forced=".{c}__time, .{c}__vol, .{c}__opts { border: 1px solid CanvasText; }",
         note="One large Play button in the middle of the picture and a thin progress line in a strip along its bottom edge; the time and the other controls are small chips with their own dark backing, so they read on any frame. For product pages and landing pages."),
    dict(id="card", name="Media card", family="Card", vars=dict(w="440px", r="12px", on="var(--accent, #2f62e8)"),
         rules=[".{c} { gap: calc(16px * var(--_k)); padding: calc(20px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 20px; background: var(--bg, #ffffff); box-shadow: 0 1px 2px rgba(16, 24, 40, .04); }",
                ".{c}__title { order: 1; display: grid; gap: 4px; margin: 0; } .{c}__name { font-size: 16px; line-height: 22px; }",
                '.{c}__bar { order: 2; gap: calc(6px * var(--_k)) 10px; padding: 0; } .{c}__bar::before { content: ""; order: 4; flex: 1 0 100%; }',
                ".{c}__time { display: contents; } .{c}__sep { display: none; } .{c}__cur { order: 1; } .{c}__seek { order: 2; } .{c}__dur { order: 3; } .{c}__play { order: 5; } .{c}__vol { order: 6; } .{c}__opts { order: 7; }",
                ".{c}__play { width: 44px; height: 44px; border-radius: 50%; background: var(--accent, #2f62e8); color: var(--on-accent, #ffffff); }",
                ".{c}__play:hover { background: var(--accent, #2f62e8); box-shadow: 0 0 0 4px color-mix(in srgb, var(--accent, #2f62e8) 24%, transparent); }",
                ".{c}:fullscreen { border: 0; border-radius: 0; }"],
         note="A card that reads title first: the picture inset, the title and length under it, a scrubber with the time at each end, then a round accent Play button with the other controls opposite. For a lesson, an announcement or a release note."),
    dict(id="islands", name="Islands", family="Floating", vars=dict(_ON_DARK, r="20px", cue="68px", isle="rgba(13, 14, 18, .78)"),
         rules=[_OVER,
                ".{c}__bar { z-index: 1; align-self: end; flex-wrap: nowrap; margin: calc(10px * var(--_k)); padding: 4px; border: 1px solid rgba(255, 255, 255, .18); border-radius: 999px; background-color: var(--_isle); color-scheme: dark; transition: opacity .2s; }",
                ".{c}__opts { position: absolute; inset-block-start: calc(10px * var(--_k)); inset-inline-end: calc(10px * var(--_k)); padding: 4px; border: 1px solid rgba(255, 255, 255, .18); border-radius: 999px; background-color: var(--_isle); }",
                ".{c}__play, .{c}__btn { border-radius: 50%; } .{c}__speed { border-color: transparent; border-radius: 999px; } .{c}__level { margin-inline-end: 10px; }",
                _IDLE],
         forced=".{c}__bar, .{c}__opts { border-color: CanvasText; }",
         note="Two floating capsules on a picture with large corners: play, time, scrubber and sound along the bottom, captions, speed and full screen in the top corner. They fade together during playback with the pointer still."),
    dict(id="brutalist", name="Brutalist", family="Playful",
         vars=dict(r="0px", th="8px", tr="0", page="color-mix(in srgb, var(--bg, #ffffff) 90%, #ffcd05)"),
         rules=[".{c} { padding: 0 4px 4px 0; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; }",
                ".{c}__frame { border: 2px solid var(--fg, #111318); box-shadow: 4px 4px 0 var(--fg, #111318); }",
                ".{c}__bar { border: 2px solid var(--fg, #111318); border-block-start: 0; background: var(--_page); box-shadow: 4px 4px 0 var(--fg, #111318); }",
                ".{c}__play, .{c}__btn, .{c}__speed { border: 2px solid var(--fg, #111318); border-radius: 0; } .{c}__play { background: var(--fg, #111318); color: var(--bg, #ffffff); }",
                ".{c}__play:hover { background: var(--fg-hover, #2a2d36); }",
                ".{c}__seek { order: -1; flex: 1 0 100%; } .{c}__vol, .{c}__opts { gap: 6px; } .{c}__retry { border-radius: 0; } .{c}__title { margin-block-start: 14px; } .{c}__name { text-transform: uppercase; letter-spacing: .02em; }"],
         note="Hard frames, a hard shadow and square buttons in monospace on a warm fill that follows the page's theme, with a thick scrubber across the full width and a square thumb. For internal tools and products with a personality."),
]
FAMILIES = ["Bar", "Immersive", "Minimal", "Card", "Floating", "Playful"]

_HIDE = "position: absolute; inset-block-start: 0; inset-inline-start: 0; width: 1px; height: 1px; margin: 0; padding: 0; overflow: hidden; clip-path: inset(50%); white-space: nowrap;"
_THUMB = "width: 14px; height: 14px; border: 0; border-radius: var(--_tr, 50%); background: var(--_on);"


def look_css(L):
    c = f"vid-{L['id']}"
    focus = ", ".join(f".{c}__{p}:focus-visible" for p in ("play", "btn", "seek", "level", "speed"))
    private = " ".join(f"--_{k}: {v};" for k, v in {**_VARS, **L["vars"]}.items())
    forced = (" " + L["forced"].replace("{c}", c)) if L.get("forced") else ""
    lines = [
        f".{c} {{ {private} position: relative; container-type: inline-size; box-sizing: border-box; display: grid; grid-template-columns: minmax(0, 1fr); width: var(--_w); max-width: 100%; "
        f"margin: 0; color: var(--fg, #111318); font-size: 14px; line-height: 20px; text-align: start; }}",
        f".{c}:dir(rtl) {{ --_to: to left; }}",
        # the picture: a fixed dark surface with fixed light inks on it, whatever the page's theme
        f".{c}__frame {{ position: relative; display: grid; place-items: center; overflow: clip; aspect-ratio: 16 / 9; border-radius: var(--_r); background-color: #14161a; color: #ffffff; }}",
        f".{c}__poster, .{c}__media {{ position: absolute; inset: 0; width: 100%; height: 100%; }}",
        f".{c}__cue, .{c}__wait, .{c}__fail {{ grid-area: 1 / 1; z-index: 1; margin: 0; }}",
        f".{c}__cue {{ align-self: end; max-width: 86%; margin-block-end: var(--_cue); padding: 2px 8px; border-radius: 6px; background-color: rgba(0, 0, 0, .8); color: #ffffff; text-align: center; white-space: pre-line; }}",
        f".{c}__wait {{ display: inline-flex; align-items: center; gap: 8px; padding: 6px 12px; border-radius: 999px; background-color: rgba(0, 0, 0, .8); color: #ffffff; font-size: 13px; }} "
        f'.{c}__wait::before {{ content: ""; width: 14px; height: 14px; border: 2px solid rgba(255, 255, 255, .35); border-block-start-color: #ffffff; border-radius: 50%; animation: {c}-spin .8s linear infinite; }}',
        f"@keyframes {c}-spin {{ to {{ rotate: 1turn; }} }}",
        # a failed load: the reason in words and Retry, never a silent black box; the bar steps back
        f".{c}__fail {{ display: grid; justify-items: center; gap: calc(10px * var(--_k)); padding: 16px; font-size: 13px; line-height: 18px; text-align: center; }} .{c}__error {{ max-width: 34ch; margin: 0; }}",
        f".{c}__retry {{ box-sizing: border-box; min-height: calc(36px * var(--_k)); margin: 0; padding: 0 14px; border: 1px solid #ffffff; border-radius: 8px; background: transparent; color: #ffffff; font: inherit; font-weight: 600; cursor: pointer; }}",
        f".{c}__retry:hover {{ background: rgba(255, 255, 255, .16); }}",
        f".{c}__retry:focus-visible {{ outline: 2px solid #ffffff; outline-offset: 2px; }}",
        f'.{c}[data-state="error"] .{c}__poster {{ opacity: .2; }} .{c}[data-state="error"] .{c}__bar {{ opacity: .5; }}',
        f".{c}__bar[hidden], .{c}__cue[hidden], .{c}__wait[hidden], .{c}__fail[hidden], .{c}__btn[hidden], .{c}__ico[hidden] {{ display: none; }}",
        # the bar: real buttons, a native range and a native select; numbers that don't shift
        f".{c}__bar {{ display: flex; flex-wrap: wrap; align-items: center; gap: calc(4px * var(--_k)) calc(8px * var(--_k)); min-width: 0; padding: calc(8px * var(--_k)) calc(12px * var(--_k)); color: var(--_ink); font-size: 13px; font-variant-numeric: tabular-nums; }}",
        f".{c}__play, .{c}__btn {{ flex: none; display: inline-grid; place-items: center; box-sizing: border-box; width: calc(36px * var(--_k)); height: calc(36px * var(--_k)); margin: 0; padding: 0; border: 0; border-radius: 8px; background: transparent; color: inherit; cursor: pointer; transition: background-color .15s, box-shadow .15s; }}",
        f".{c}__play:hover, .{c}__btn:hover {{ background: var(--_soft); }}",
        f".{c}__play:active, .{c}__btn:active {{ translate: 0 1px; }}",
        f"{focus} {{ outline: 2px solid var(--_ring); outline-offset: 2px; }}",
        f'.{c}__btn[aria-pressed="true"] {{ background: var(--_ink); color: var(--_inv); }} .{c}__btn[aria-disabled="true"] {{ opacity: .5; cursor: not-allowed; }}',
        f".{c}__time {{ flex: none; display: inline-flex; gap: 4px; white-space: nowrap; }} .{c}__sep, .{c}__dur {{ color: var(--_dim); }}",
        # the scrubber and the volume: native ranges, the fill drawn on the input from --_p (0 to 1, set by video.js)
        f".{c}__seek, .{c}__level {{ --_p: 0; flex: 1 1 64px; box-sizing: border-box; min-width: 0; height: calc(36px * var(--_k)); margin: 0; padding: 0; border-radius: 4px; "
        f"background: linear-gradient(var(--_to), var(--_on) calc(7px + var(--_p) * (100% - 14px)), var(--_off) 0) center / 100% var(--_th) no-repeat; -webkit-appearance: none; appearance: none; cursor: pointer; }}",
        f".{c}__level {{ flex: 0 1 64px; }}",
        f".{c}__seek::-webkit-slider-thumb, .{c}__level::-webkit-slider-thumb {{ -webkit-appearance: none; appearance: none; {_THUMB} }}",
        f".{c}__seek::-moz-range-thumb, .{c}__level::-moz-range-thumb {{ {_THUMB} }} .{c}__seek::-moz-range-track, .{c}__level::-moz-range-track {{ background: transparent; }}",
        f".{c}__vol, .{c}__opts {{ flex: none; display: flex; align-items: center; gap: calc(2px * var(--_k)); min-width: 0; }} .{c}__vol {{ margin-inline-start: auto; }}",
        f".{c}__speed {{ box-sizing: border-box; height: calc(36px * var(--_k)); margin: 0; padding: 0 6px; border: 1px solid var(--_off); border-radius: 8px; background-color: transparent; color: inherit; font: inherit; cursor: pointer; }} "
        f".{c}__speed option {{ background-color: var(--_pop); color: var(--_ink); }}",
        f".{c}__speed:hover {{ border-color: var(--_ink); }}",
        f".{c}__title {{ display: flex; flex-wrap: wrap; align-items: baseline; gap: 2px 10px; margin-block-start: calc(12px * var(--_k)); overflow-wrap: anywhere; }} "
        f".{c}__name {{ font-weight: 600; letter-spacing: -.01em; }} .{c}__meta {{ color: var(--muted, #666e7b); font-size: 13px; }}",
        f".{c}__live {{ {_HIDE} }}",
        # full screen: the whole player, so the bar and the captions come along
        f".{c}:fullscreen {{ --_r: 0px; grid-template-rows: minmax(0, 1fr); background: var(--_page); }} .{c}:fullscreen .{c}__frame {{ aspect-ratio: auto; }} .{c}:fullscreen .{c}__title {{ display: none; }}",
    ]
    lines += [x.replace("{c}", c) for x in L["rules"]]
    lines += [
        # narrow players drop the volume slider (Mute stays), then the total time and the speed list; touch screens get 44px targets
        f"@container (max-width: 400px) {{ .{c}__level {{ display: none; }} }}",
        f"@container (max-width: 300px) {{ .{c}__sep, .{c}__dur, .{c}__speed {{ display: none; }} }}",
        f"@media (pointer: coarse) {{ .{c}__play, .{c}__btn, .{c}__speed, .{c}__retry {{ min-width: 44px; min-height: 44px; }} .{c}__seek {{ min-height: 44px; }} .{c}__level {{ display: none; }} }}",
        f"@media (prefers-reduced-motion: reduce) {{ .{c}__bar, .{c}__play, .{c}__btn {{ transition: none; }} .{c}__play:active, .{c}__btn:active {{ translate: none; }} .{c}__wait::before {{ animation: none; }} }}",
        f"@media (forced-colors: active) {{ .{c}__frame, .{c}__cue, .{c}__wait {{ border: 1px solid CanvasText; }} .{c}__play, .{c}__btn, .{c}__speed, .{c}__retry {{ border: 1px solid ButtonText; }} "
        f'.{c}__btn[aria-pressed="true"] {{ border-color: Highlight; outline: 2px solid Highlight; outline-offset: -3px; }} .{c}__seek, .{c}__level {{ --_on: Highlight; --_off: GrayText; forced-color-adjust: none; }} '
        f"{focus}, .{c}__retry:focus-visible {{ outline: 2px solid Highlight; outline-offset: 2px; }}{forced} }}",
    ]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
RATES = ["0.5", "0.75", "1", "1.25", "1.5", "2"]
SAYS = ["playing", "paused", "ended", "cc_on", "cc_off", "muted", "unmuted"]
BASE = dict(
    title="Getting started with approvals", meta="4 min · English captions",
    duration=245, at=0, volume=80, rate="1", rates=RATES,
    play="Play", pause="Pause", replay="Replay", seek="Seek", of="{t} of {d}",
    mute="Mute", level="Volume", cc="Captions", cc_none="Captions unavailable for this video",
    cue="We'll start in the approvals queue.", speed="Playback speed", enter="Full screen", exit="Exit full screen",
    wait="Buffering…", error="This video didn't load. Check your connection and try again.", retry="Retry",
    say_playing="Playing", say_paused="Paused", say_ended="Ended", say_cc_on="Captions on", say_cc_off="Captions off",
    say_muted="Muted", say_unmuted="Sound on",
    state="", muted=False, cc_on=False, track=True, poster=True,
    show_title=True, show_volume=True, show_cc=True, show_speed=True, show_full=True,
)


def esc(s):
    return _h.escape(str(s))


def clock(s, long=False):
    """84 -> "1:24"; with hours (or in a video an hour long or more) "0:01:24", so the width holds."""
    s = max(0, int(s))
    h, m, x = s // 3600, s % 3600 // 60, s % 60
    return (f"{h}:{m:02d}" if h or long else str(m)) + f":{x:02d}"


def render(look, m, uid="video"):
    """HTML for one look in one state. m is BASE updated with the content, the state and the parts. A state other
    than the default is the markup as video.js leaves it (data-state, the button's name, the scrubber's value).
    uid names the one id the markup has: the error message's, which describes Retry. Two players on a page need two uids."""
    m = {**BASE, **m}
    c = f"vid-{look['id']}"
    state = m.get("state") or ""
    d = int(m["duration"])
    at = d if state == "ended" else min(int(m["at"]), d)
    on, long = state in ("playing", "buffering"), d >= 3600
    attrs = [f'class="{c}"']
    if m.get("lang"):
        attrs.append(f'lang="{m["lang"]}"')
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    if not m.get("nojs"):
        attrs.append('data-ug="video"')
    if d:
        attrs.append(f'data-duration="{d}"')
    if state:
        attrs.append(f'data-state="{state}"')
    if not m.get("show_title"):
        attrs.append(f'aria-label="{esc(m["title"])}"')
    out = [f'<figure {" ".join(attrs)}>', f'  <div class="{c}__frame">']
    if m.get("poster"):
        out.append("    " + POSTER.replace("{c}", c))
    out.append(f'    <video class="{c}__media" controls playsinline preload="metadata"{" muted" if m.get("muted") else ""} aria-label="{esc(m["title"])}"></video>')
    if m.get("show_cc"):
        showing = bool(m.get("cc_on")) and bool(m.get("track"))
        track = f' data-cue="{esc(m["cue"])}"' if m.get("track") else ""
        out.append(f'    <p class="{c}__cue"{track}{"" if showing else " hidden"}>{esc(m["cue"]) if showing else ""}</p>')
    out.append(f'    <p class="{c}__wait"{"" if state == "buffering" else " hidden"}>{esc(m["wait"])}</p>')
    out.append(f'    <div class="{c}__fail"{"" if state == "error" else " hidden"}><p class="{c}__error" id="{uid}-error">{esc(m["error"])}</p>'
               f'<button class="{c}__retry" type="button" aria-describedby="{uid}-error">{esc(m["retry"])}</button></div>')
    out.append("  </div>")
    out.append(f'  <div class="{c}__bar"{" inert" if state == "error" else ""} hidden>')
    name = m["replay"] if state == "ended" else m["pause"] if on else m["play"]
    face = "replay" if state == "ended" else "pause" if on else "play"
    icons = "".join(ico(c, k, k != face) for k in ("play", "pause", "replay"))
    out.append(f'    <button class="{c}__play" type="button" data-play="{esc(m["play"])}" data-pause="{esc(m["pause"])}" data-replay="{esc(m["replay"])}" aria-label="{esc(name)}">{icons}</button>')
    out.append(f'    <span class="{c}__time"><span class="{c}__cur">{clock(at, long)}</span><span class="{c}__sep" aria-hidden="true">/</span><span class="{c}__dur">{clock(d, long)}</span></span>')
    out.append(f'    <input class="{c}__seek" type="range" min="0" max="{d}" step="1" value="{at}" aria-label="{esc(m["seek"])}" data-of="{esc(m["of"])}">')
    muted = bool(m.get("muted"))
    level = (f'<input class="{c}__level" type="range" min="0" max="100" step="5" value="{int(m["volume"])}" aria-label="{esc(m["level"])}">'
             if m.get("show_volume") else "")
    out.append(f'    <span class="{c}__vol"><button class="{c}__mute {c}__btn" type="button" aria-pressed="{"true" if muted else "false"}" aria-label="{esc(m["mute"])}">'
               f'{ico(c, "sound", muted)}{ico(c, "muted", not muted)}</button>{level}</span>')
    opts = []
    if m.get("show_cc"):
        pressed = "true" if m.get("cc_on") and m.get("track") else "false"
        opts.append(f'      <button class="{c}__cc {c}__btn" type="button" aria-pressed="{pressed}" aria-label="{esc(m["cc"])}" data-none="{esc(m["cc_none"])}">{ico(c, "cc")}</button>')
    if m.get("show_speed"):
        options = "".join(f'<option value="{r}"{" selected" if r == str(m["rate"]) else ""}>{r}×</option>' for r in m["rates"])
        opts.append(f'      <select class="{c}__speed" aria-label="{esc(m["speed"])}">{options}</select>')
    if m.get("show_full"):
        opts.append(f'      <button class="{c}__full {c}__btn" type="button" data-enter="{esc(m["enter"])}" data-exit="{esc(m["exit"])}" aria-label="{esc(m["enter"])}">'
                    f'{ico(c, "enter")}{ico(c, "exit", True)}</button>')
    if opts:
        out += [f'    <span class="{c}__opts">'] + opts + ["    </span>"]
    out.append("  </div>")
    says = "".join(f' data-{k.replace("_", "-")}="{esc(m["say_" + k])}"' for k in SAYS)
    out.append(f'  <p class="{c}__live" role="status"{says}></p>')
    if m.get("show_title"):
        meta = f' <span class="{c}__meta">{esc(m["meta"])}</span>' if m.get("meta") else ""
        out.append(f'  <figcaption class="{c}__title"><span class="{c}__name">{esc(m["title"])}</span>{meta}</figcaption>')
    out.append("</figure>")
    return "\n".join(out)


def named(html):
    """The video is named, every button has a name (its words or an aria-label), every range and the speed list has
    an aria-label, and the scrubber carries the words for its spoken value."""
    if not _re.search(r'<video [^>]*aria-label="[^"]+"', html):
        return False
    for b in _re.findall(r"<button [^>]*>.*?</button>", html, flags=_re.S):
        if not _re.match(r'<button [^>]*aria-label="[^"]+"', b) and not _re.sub(r"<[^>]+>", "", b).strip():
            return False
    for f in _re.findall(r"<(?:input|select) [^>]*>", html):
        if not _re.search(r'aria-label="[^"]+"', f):
            return False
    return bool(_re.search(r'__seek" type="range" [^>]*data-of="[^"]*\{t\}[^"]*"', html)) and 'role="status"' in html


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = ("[hidden]", 'aria-pressed="true"', 'aria-disabled="true"', '[data-state="error"]', "tabular-nums", "-webkit-slider-thumb",
                "-moz-range-thumb", ":dir(rtl)", ":fullscreen", "@container", ":hover", ":active", "focus-visible", "pointer: coarse",
                "prefers-reduced-motion", "forced-colors")
# Hover, focus and pressed are drawn on the Play button only, not on every control at once
FORCE_FIRST = ("__play", "__play")

# ------------------------------------------------------------------ the Inspector
PAUSED = dict(state="paused", at=84)
PLAYING = dict(state="playing", at=84)
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="playing", name="Playing", m=PLAYING),
    dict(id="paused", name="Paused", m=PAUSED),
    dict(id="buffering", name="Buffering", m=dict(state="buffering", at=84)),
    dict(id="ended", name="Ended", m=dict(state="ended")),
    dict(id="muted", name="Muted", m=dict(muted=True)),
    dict(id="error", name="Error", m=dict(state="error")),
]
PARITY_STATES = ("default", "playing", "muted", "error")

CONTENT = [
    dict(id="long", name="Long title, long video", m=dict(
        title="Getting started with approvals, delegation rules and the month-end close for finance operations teams",
        meta="1 hr 2 min · English captions", duration=3725)),
    dict(id="translated", name="Translated (+30%)", m=dict(
        lang="de", title="Erste Schritte mit Freigaben", meta="4 Min. · Deutsche Untertitel",
        play="Wiedergabe", pause="Pause", replay="Erneut abspielen", seek="Position", of="{t} von {d}",
        mute="Stummschalten", level="Lautstärke", cc="Untertitel", cc_none="Für dieses Video gibt es keine Untertitel",
        cue="Wir beginnen in der Freigabeliste.", speed="Wiedergabegeschwindigkeit", enter="Vollbild", exit="Vollbild beenden",
        wait="Wird geladen…", error="Das Video konnte nicht geladen werden. Prüfen Sie Ihre Verbindung und versuchen Sie es erneut.",
        retry="Erneut versuchen", say_playing="Wiedergabe läuft", say_paused="Angehalten", say_ended="Beendet",
        say_cc_on="Untertitel ein", say_cc_off="Untertitel aus", say_muted="Stumm", say_unmuted="Ton ein")),
    dict(id="rtl", name="Right to left", m=dict(
        lang="ar", dir="rtl", title="البدء مع الموافقات", meta="4 دقائق · ترجمة بالعربية",
        play="تشغيل", pause="إيقاف مؤقت", replay="إعادة التشغيل", seek="موضع التشغيل", of="{t} من {d}",
        mute="كتم الصوت", level="مستوى الصوت", cc="الترجمة", cc_none="لا تتوفر ترجمة لهذا الفيديو",
        cue="سنبدأ من قائمة الموافقات.", speed="سرعة التشغيل", enter="ملء الشاشة", exit="الخروج من ملء الشاشة",
        wait="جارٍ التحميل…", error="تعذّر تحميل الفيديو. تحقق من اتصالك وحاول مرة أخرى.", retry="إعادة المحاولة",
        say_playing="قيد التشغيل", say_paused="متوقف مؤقتًا", say_ended="انتهى", say_cc_on="الترجمة مفعّلة",
        say_cc_off="الترجمة متوقفة", say_muted="الصوت مكتوم", say_unmuted="الصوت يعمل")),
]

PARTS = [
    dict(id="title", name="Title", on=True, m=dict(show_title=True), off=dict(show_title=False)),
    dict(id="volume", name="Volume slider", on=True, m=dict(show_volume=True), off=dict(show_volume=False)),
    dict(id="captions", name="Captions", on=True, m=dict(show_cc=True), off=dict(show_cc=False)),
    dict(id="speed", name="Speed", on=True, m=dict(show_speed=True), off=dict(show_speed=False)),
    dict(id="fullscreen", name="Full screen", on=True, m=dict(show_full=True), off=dict(show_full=False)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Play, time, scrubber and Mute", "the least a player needs")
WIDTH_LABEL = "Container width"
ANATOMY_DEMO = dict(state="paused", at=84, cc_on=True)
ANATOMY_BOX = "__frame"
ANATOMY_SIDES = {"__frame": "left", "__cue": "right", "__play": "left", "__full": "right", "__title": "left"}
ANATOMY_PICK = {}
JS = dict(file="video.js", parts=["*"], required=True,
          note="The copied <video> has no src and no poster: add yours. Until it has a source, the script runs this demo on a clock of its own. The bar, the keys, captions and the status line need",
          facts="takes the browser's controls off and shows the bar, keeps the buttons, the time and the scrubber in step with the video, handles the keys and says each change of state once")


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then state, then the parts switched on. The page's render-video.js
    composes the same way; tools/check.py compares the two."""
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
    """What render-video.js needs to render exactly as render() does."""
    return dict(base=BASE, svg=SVG, icons=ICONS, poster=POSTER, says=SAYS,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"]) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
_DE, _AR = CONTENT[1]["m"], CONTENT[2]["m"]
_CC = dict(state="paused", at=84, cc_on=True)
EDGES = [
    dict(id="native-fallback", title="Without the script", why="If the script is blocked, late or broken, a player made only of custom buttons is a picture that does nothing.",
         rule="The markup is a <video controls> with its title, so the browser's own controls work before and without video.js. The custom bar ships with the hidden attribute; the script takes controls off the video and shows the bar in one step, so there are never two sets.",
         ms=[dict(nojs=True)]),
    dict(id="no-autoplay", title="Nothing plays until asked", why="Video that starts by itself takes attention, data and battery, talks over a screen reader, and is hard to stop for someone who can't find the control quickly.",
         rule="The markup has no autoplay attribute and video.js never calls play() by itself: the first frame, the title and the length wait for Play. This holds for muted video too. If you add autoplay yourself, the bar follows the video and Pause is one press away.",
         ms=[{}]),
    dict(id="captions", title="Captions, and none", why="Speech without captions shuts out deaf and hard-of-hearing people and anyone with the sound off. A captions button that does nothing is worse than no button.",
         rule="Captions is a toggle button (aria-pressed). video.js reads the first <track kind=\"captions\"> and writes each cue into a line above the bar, where the bar can't cover it. With no track the button stays focusable, marked aria-disabled, and its name gives the reason.",
         ms=[_CC, dict(track=False)]),
    dict(id="keyboard", title="Keys that don't steal", why="Players that grab Space or the arrow keys for the whole page break scrolling, typing and every other control near them.",
         rule="Keys work only while focus is inside the player: Space or K plays and pauses, M mutes, F goes full screen. Space on a button presses that button. The arrow keys belong to the native ranges. A key typed in a text field or in the speed list is left alone, and so is any key held with Ctrl, Alt or ⌘.",
         ms=[PAUSED]),
    dict(id="scrub", title="A scrubber that speaks", why="A custom-drawn progress bar is often a div: no keyboard, and a screen reader hears “84” or nothing at all.",
         rule="The scrubber is a native <input type=\"range\"> in seconds: ← → move a second, Home and End jump to the ends. video.js sets aria-valuetext in words, in the page's language (“1 minute 24 seconds of 4 minutes 5 seconds”), and holds it still while the video plays with focus on it.",
         ms=[PAUSED]),
    dict(id="announce", title="Said once, on change", why="A live region that follows the clock reads numbers without end; no live region at all leaves K, M and a stalled video silent.",
         rule="One role=\"status\" line says Playing, Paused, Buffering, Ended, Captions on or off, Muted or Sound on, and the error text, each once when it happens. The sentences are in the markup (data-playing, data-paused…), so they can be translated. It never speaks the time.",
         ms=[dict(state="buffering", at=84)]),
    dict(id="fullscreen", title="Full screen keeps the bar", why="Sending only the <video> full screen swaps the custom bar for the browser's, and the captions line is left behind on the page.",
         rule="The whole player goes full screen, so the bar, the captions and the keys come along; the button's name changes to Exit full screen, and Esc leaves it. On phones that only allow the system player, that opens instead. Where full screen isn't available the button is hidden.",
         ms=[{}]),
    dict(id="speed", title="Speed is a native select", why="A custom speed menu needs its own keyboard handling and focus management, and is hard to use on a phone.",
         rule="Playback speed is a <select> from 0.5× to 2×, named Playback speed. The browser gives it arrow keys, type-ahead and the system picker on touch screens; the list is painted for the bar it opens from, dark or light.",
         ms=[dict(state="playing", at=84, rate="1.5")]),
    dict(id="poster", title="A picture before play", why="A video with no poster is an empty black box until it loads, and a white one in some browsers.",
         rule="The picture area is a fixed dark surface at 16:9, so the layout never jumps and the controls read on it in any theme. The drawing here is the gallery's stand-in: delete it and set poster on the <video>. Without either, the dark surface, the title and the length still say what will play.",
         ms=[{}, dict(poster=False)]),
    dict(id="no-src", title="No source", why="The gallery holds no media files, and a player wired to nothing must not look as if it works.",
         rule="The copied <video> has no src: add yours. While there is none and the root has data-duration, video.js runs the interface on a clock of its own, which is this gallery's demo and a way to build the page before the file exists. With no source and no data-duration it shows the error message, as here.",
         ms=[dict(duration=0)]),
    dict(id="touch-size", title="Touch targets", why="Icon buttons packed at 28px are easy to miss on a phone, and a missed tap on a player pauses or seeks instead.",
         rule="Buttons are 36px square with a gap between them; where the pointer is coarse every button, the speed list and the scrubber are 44px. The volume slider is left out on touch screens, where the device's own buttons set the volume; Mute stays.",
         ms=[{}]),
    dict(id="controls-stay", title="Controls that stay", why="Controls that hide on a timer vanish while someone is still finding the button, and can't be found again by keyboard.",
         rule="The bar is always shown while paused, before the first play, after the end and while anything inside has focus. Only looks whose bar lies on the picture fade it, after 2.6 seconds of playback with the pointer still; any key, pointer move or tap brings it back, and a tap on a hidden bar only shows it.",
         ms=[PAUSED]),
    dict(id="long-title", title="Long titles and long videos", why="Real titles run to two lines, and a video over an hour adds a third pair of digits to both times.",
         rule="The title wraps; nothing is cut off. Times use tabular numerals, and in a video an hour long or more both show hours (0:01:24 of 1:02:05), so the row keeps its width from start to end.",
         ms=[dict(CONTENT[0]["m"], state="paused", at=84)]),
    dict(id="narrow", title="Narrow columns", why="Seven controls and a scrubber don't fit across a 280px card or a phone in a large text size.",
         rule="The player follows its container, not the screen: under 400px the volume slider goes (Mute stays), under 300px the total time and the speed list, and the bar wraps to a second row before anything overlaps. The picture keeps 16:9.",
         ms=[dict(state="paused", at=84, width="narrow")]),
    dict(id="translation", title="30% longer when translated", why="Button names, the spoken state and “of” are sentences in another language, and a script that writes English into the page breaks the translation.",
         rule="Every word the script writes comes from the markup: data-play, data-pause and data-replay, data-enter and data-exit, data-none, data-of and the status sentences. Spoken durations are spelled by the browser for the element's lang, with the right plurals.",
         ms=[dict(_DE, state="paused", at=84, cc_on=True)]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the bar starts at the right, and a progress fill drawn from the left runs the wrong way.",
         rule="Play sits at the start (the right) and full screen at the end; the native range mirrors itself and the fill follows it with :dir(rtl). Spacing uses logical properties. The time stays in digits, read from the start.",
         ms=[dict(_AR, state="paused", at=84, cc_on=True)]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours repaint fills, so a pressed button marked only by its fill, and a scrubber drawn as a gradient, both disappear.",
         rule="Every button, the speed list and the picture get a system-colour border; a pressed button gets a Highlight outline as well as its icon change; the scrubber is drawn in Highlight on GrayText; focus is a Highlight ring. Muted is also shown by a different icon, never by colour alone.",
         ms=[dict(state="playing", at=84, cc_on=True, muted=True)]),
    dict(id="reduced-motion", title="Reduced motion", why="Bars that slide in and out, and a spinner that never stops, are motion at the edge of someone's attention.",
         rule="The bar never slides in any look; it fades, and under prefers-reduced-motion it appears and disappears at once. The buffering mark stops turning and the word Buffering… stays beside it. Buttons don't move when pressed.",
         ms=[dict(state="buffering", at=84)]),
]

SPEC = dict(
    use=["One video a person chooses to watch: a lesson, a product walkthrough, a recorded message.",
         "When you need more than the browser's controls give in every browser: captions you can style, speed, chapters, your own look."],
    avoid=[("Motion behind a heading that nobody is meant to control", "a muted, looping <video> with no bar and a Pause button, or a still image"),
           ("Sound only: a podcast, a voice note", "an audio player"),
           ("Photos to page through", "a lightbox or a carousel"),
           ("A short loop that shows one interaction", "an animated image with a Pause button, or a still with a link to the video")],
    anatomy=[("Picture", "__frame", "Required", "A fixed dark surface at 16:9 holding the <video>. The drawing is the gallery's stand-in: set src and poster on the video."),
             ("Captions line", "__cue", "Optional", "Where video.js writes the cues of the captions track, above the bar."),
             ("Play", "__play", "Required", "One button whose name changes: Play, Pause, and Replay at the end."),
             ("Time", "__time", "Required", "Where you are and how long it is, in tabular numerals."),
             ("Scrubber", "__seek", "Required", "A native range in seconds with its value spoken in words."),
             ("Mute and volume", "__vol", "Required", "Mute is a toggle button; the volume slider is a native range and may be left out."),
             ("Captions", "__cc", "Optional", "A toggle button; unavailable, with the reason, when the video has no captions track."),
             ("Speed", "__speed", "Optional", "A native select from 0.5× to 2×."),
             ("Full screen", "__full", "Optional", "Sends the whole player full screen; its name changes to Exit full screen."),
             ("Title", "__title", "Optional", "The figure's caption: what the video is and how long. Without it the figure takes an aria-label.")],
    keys=[("Tab", "Play, the scrubber, Mute, Volume, Captions, Speed, Full screen, in that order. After a failed load: Retry."),
          ("Space or K", "Plays or pauses, from anywhere in the player. On a button, Space presses that button."),
          ("← →", "On the scrubber: back or forward one second. On Volume: quieter or louder."),
          ("Home and End", "On the scrubber: to the start or the end."),
          ("M", "Mutes or unmutes."),
          ("F", "Enters or leaves full screen. Esc leaves it too."),
          ("Enter", "Presses the focused button; opens the speed list.")],
    sr=[("The player", "“Getting started with approvals, 4 min, English captions, figure.”"),
        ("Play", "“Play, button.” After pressing: “Playing”, and the button is “Pause, button”. At the end: “Ended”, “Replay, button”."),
        ("Scrubber", "“Seek, slider, 1 minute 24 seconds of 4 minutes 5 seconds.”"),
        ("Mute", "“Mute, toggle button, not pressed.” After pressing: “Muted”."),
        ("Captions", "“Captions, toggle button, not pressed.” With no track: “Captions unavailable for this video, button, dimmed.”"),
        ("A stall or a failure", "Politely, once: “Buffering…”, or “This video didn't load. Check your connection and try again.”")],
    responsive=[("Width", "The root is 560px wide (440px for the card) and never wider than its container; the picture keeps 16:9."),
                ("Narrow", "Container queries: no volume slider under 400px, no total time or speed list under 300px; the bar wraps before it overlaps."),
                ("Touch", "Buttons, the speed list and the scrubber are 44px where the pointer is coarse; the volume slider is left to the device."),
                ("Full screen", "The whole player fills the screen: the picture stretches, the bar keeps its place, the title is hidden."),
                ("Zoom 200%", "The bar wraps and the title reflows; nothing is clipped."),
                ("High contrast", "System-colour borders on every control; pressed and focus use Highlight.")],
    dos=[(PLAYING, "Don't start playing when the page loads, with or without sound.",
          {}, "Do wait for Play, and show the picture, the title and the length."),
         (dict(track=False, state="paused", at=84), "Don't publish speech without captions, or leave a captions button that does nothing.",
          _CC, "Do add a captions track and keep the toggle in the bar."),
         (dict(state="error", error="Media error 4"), "Don't fail with a black box or a code nobody can act on.",
          dict(state="error"), "Do say what happened in plain words and offer Retry."),
         (dict(poster=False, show_title=False), "Don't leave an unnamed dark box: nobody knows what will play.",
          {}, "Do give it a poster and a title.")],
)
