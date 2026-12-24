"""Video players, covered end to end. The anatomy, the six looks, every state and the edge cases live in
styles/_video_model.py; tools/build.py renders them into the complete component page. STYLES keeps the default of each
look (for counts and styles.css) plus the one-job patterns below, which are hand-built and copied as they are.
The markup alone is a native <video controls> with its title. video.js takes the browser's controls off, shows the
bar of real buttons, a native range and a native select, keeps them in step with the video, handles the keys and says
each change of state once.

The gallery holds no media files, so the copied <video> has no src and no poster: the picture is a drawing in inline
SVG that stands in for a poster. Whoever copies the code deletes the drawing and adds a src, a poster and a captions
track. Until the video has a source, video.js runs the same interface on a clock of its own over data-duration
seconds (the gallery's demo); with a real source the media element drives everything. Nothing ever plays by itself."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_video_model", _P(__file__).with_name("_video_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    roomy=True,  # the page shows two styles to a row: these are wider than a tile
    slug="video",
    name="Video players",
    short="Video",
    prefix="vid",
    blurb="Video players that start as the browser's own: real buttons, a scrubber that speaks the time in words, captions, speed and full screen, no autoplay, and a status line that talks only when something changes.",
    families=MODEL.FAMILIES + ["Pattern"],
)

_ON = [p["id"] for p in MODEL.PARTS if p.get("on")]
LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "video", "player", "media"],
         html=MODEL.render(L, MODEL.compose(None, None, _ON), L["id"]),
         css=MODEL.look_css(L), note=L["note"], look=True, wide=True)  # a bar of seven controls needs a wide card
    for L in MODEL.LOOKS
]

# ------------------------------------------------------------------ what the patterns share
_ico = MODEL.ico
_HIDE = MODEL._HIDE
_SAY = 'data-playing="Playing" data-paused="Paused" data-ended="Ended"'
_SOUND = 'data-muted="Muted" data-unmuted="Sound on"'
# The pictures: drawings in fixed colours that stand in for a poster, like a photograph (the same in either theme).
_SLIDE = ('<svg class="{c}__poster" aria-hidden="true" viewBox="0 0 320 180" preserveAspectRatio="xMidYMid slice">'
          '<rect width="320" height="180" fill="#18212b"/><rect x="36" y="34" width="120" height="10" rx="5" fill="#e3e9f1"/>'
          '<rect x="36" y="52" width="76" height="6" rx="3" fill="#5f7088"/><path d="M92 106h36M192 106h36" stroke="#5f7088" stroke-width="3" stroke-linecap="round"/>'
          '<rect x="36" y="86" width="56" height="40" rx="8" fill="#2a6f97"/><rect x="128" y="86" width="64" height="40" rx="8" fill="#b9791f"/>'
          '<rect x="228" y="86" width="56" height="40" rx="8" fill="#23806a"/><path d="M50 106h28M142 106h36M242 106h28" stroke="#ffffff" stroke-width="4" stroke-linecap="round"/></svg>')
_PERSON = ('<svg class="{c}__poster" aria-hidden="true" viewBox="0 0 200 250" preserveAspectRatio="xMidYMid slice">'
           '<rect width="200" height="250" fill="{wall}"/><rect x="126" y="30" width="48" height="60" rx="4" fill="{art}"/>'
           '<path d="M26 250c0-66 34-104 74-104s74 38 74 104z" fill="{top}"/><circle cx="100" cy="116" r="36" fill="{skin}"/>'
           '<path d="M63 114c-4-52 78-52 74 0-10-22-64-22-74 0z" fill="{hair}"/></svg>')


def _person(c, wall, art, top, skin, hair):
    return _PERSON.replace("{c}", c).replace("{wall}", wall).replace("{art}", art).replace("{top}", top).replace("{skin}", skin).replace("{hair}", hair)


def _frame(c, poster, title, muted=False, cue=""):
    """The picture: the stand-in drawing, the <video> (no src: add yours), and the lines video.js shows in it."""
    line = f'<p class="{c}__cue" data-cue="{cue}" hidden></p>' if cue else ""
    return (f'<div class="{c}__frame">{poster}<video class="{c}__media" controls{" muted" if muted else ""} playsinline preload="metadata" aria-label="{title}"></video>{line}'
            f'<p class="{c}__wait" hidden>Buffering…</p><div class="{c}__fail" hidden><p class="{c}__error" id="{c}-error">This video didn\'t load. Check your connection and try again.</p>'
            f'<button class="{c}__retry" type="button" aria-describedby="{c}-error">Retry</button></div></div>')


def _play(c):
    return (f'<button class="{c}__play" type="button" data-play="Play" data-pause="Pause" data-replay="Replay" aria-label="Play">'
            f'{_ico(c, "play")}{_ico(c, "pause", True)}{_ico(c, "replay", True)}</button>')


def _time(c, length):
    return f'<span class="{c}__time"><span class="{c}__cur">0:00</span><span class="{c}__sep" aria-hidden="true">/</span><span class="{c}__dur">{length}</span></span>'


def _seek(c, seconds):
    return f'<input class="{c}__seek" type="range" min="0" max="{seconds}" step="1" value="0" aria-label="Seek" data-of="{{t}} of {{d}}">'


def _mute(c):
    return f'<button class="{c}__mute {c}__btn" type="button" aria-pressed="false" aria-label="Mute">{_ico(c, "sound")}{_ico(c, "muted", True)}</button>'


def _full(c):
    return (f'<button class="{c}__full {c}__btn" type="button" data-enter="Full screen" data-exit="Exit full screen" aria-label="Full screen">'
            f'{_ico(c, "enter")}{_ico(c, "exit", True)}</button>')


def _pic(c, ratio="16 / 9"):
    """The picture's CSS: a fixed dark surface with fixed light inks, the buffering mark and the error message."""
    return [
        f".{c}:dir(rtl) {{ --_to: to left; }}",
        f".{c}__frame {{ position: relative; display: grid; place-items: center; overflow: clip; aspect-ratio: {ratio}; border-radius: var(--_r); background-color: #14161a; color: #ffffff; }}",
        f".{c}__poster, .{c}__media {{ position: absolute; inset: 0; width: 100%; height: 100%; }}",
        f".{c}__wait, .{c}__fail {{ grid-area: 1 / 1; z-index: 1; margin: 0; font-size: 13px; line-height: 18px; }}",
        f".{c}__wait {{ display: inline-flex; align-items: center; gap: 8px; padding: 6px 12px; border-radius: 999px; background-color: rgba(0, 0, 0, .8); color: #ffffff; }} "
        f'.{c}__wait::before {{ content: ""; width: 14px; height: 14px; border: 2px solid rgba(255, 255, 255, .35); border-block-start-color: #ffffff; border-radius: 50%; animation: {c}-spin .8s linear infinite; }}',
        f"@keyframes {c}-spin {{ to {{ rotate: 1turn; }} }}",
        f".{c}__fail {{ display: grid; justify-items: center; gap: 10px; padding: 14px; text-align: center; }} .{c}__error {{ max-width: 34ch; margin: 0; }}",
        f".{c}__retry {{ box-sizing: border-box; min-height: calc(36px * var(--_k)); margin: 0; padding: 0 14px; border: 1px solid #ffffff; border-radius: 8px; background: transparent; color: #ffffff; font: inherit; font-weight: 600; cursor: pointer; }}",
        f".{c}__retry:hover {{ background: rgba(255, 255, 255, .16); }}",
        f".{c}__retry:focus-visible {{ outline: 2px solid #ffffff; outline-offset: 2px; }}",
        f'.{c}[data-state="error"] .{c}__poster {{ opacity: .2; }}',
        f".{c}__bar[hidden], .{c}__cue[hidden], .{c}__wait[hidden], .{c}__fail[hidden], .{c}__btn[hidden], .{c}__ico[hidden] {{ display: none; }}",
        f".{c}__live {{ {_HIDE} }}",
    ]


def _ctl(c, parts=("play", "btn"), ring="var(--_ring)"):
    """Buttons and the scrubber. The root sets --_ink, --_soft, --_on, --_off, --_ring and --_to."""
    btn = ", ".join(f".{c}__{p}" for p in parts)
    return [
        f"{btn} {{ flex: none; display: inline-grid; place-items: center; box-sizing: border-box; width: calc(36px * var(--_k)); height: calc(36px * var(--_k)); margin: 0; padding: 0; border: 0; border-radius: 50%; background: transparent; color: inherit; cursor: pointer; transition: background-color .15s, box-shadow .15s; }}",
        f"{', '.join(f'.{c}__{p}:hover' for p in parts)} {{ background: var(--_soft); }}",
        f"{', '.join(f'.{c}__{p}:active' for p in parts)} {{ translate: 0 1px; }}",
        f"{', '.join(f'.{c}__{p}:focus-visible' for p in parts + ('seek',))} {{ outline: 2px solid {ring}; outline-offset: 2px; }}",
        f".{c}__time {{ flex: none; display: inline-flex; gap: 4px; white-space: nowrap; font-variant-numeric: tabular-nums; }}",
        f".{c}__seek {{ --_p: 0; flex: 1 1 80px; box-sizing: border-box; min-width: 0; height: calc(36px * var(--_k)); margin: 0; padding: 0; border-radius: 4px; "
        f"background: linear-gradient(var(--_to), var(--_on) calc(7px + var(--_p) * (100% - 14px)), var(--_off) 0) center / 100% 4px no-repeat; -webkit-appearance: none; appearance: none; cursor: pointer; }}",
        f".{c}__seek::-webkit-slider-thumb {{ -webkit-appearance: none; appearance: none; width: 14px; height: 14px; border: 0; border-radius: 50%; background: var(--_on); }}",
        f".{c}__seek::-moz-range-thumb {{ width: 14px; height: 14px; border: 0; border-radius: 50%; background: var(--_on); }} .{c}__seek::-moz-range-track {{ background: transparent; }}",
    ]


# Controls that lie on the picture: fixed light inks, each group on its own dark backing so it reads on any frame.
_ON_PIC = "--_ink: #ffffff; --_soft: rgba(255, 255, 255, .2); --_on: #ffffff; --_off: rgba(255, 255, 255, .5); --_ring: #ffffff; --_to: to right; --_chip: rgba(13, 14, 18, .78);"


def _over(c):
    """A bar laid over the picture: it fades only during playback with the pointer still, and steps aside for the error."""
    return [
        f".{c}__player {{ display: grid; grid-template-columns: minmax(0, 1fr); min-width: 0; }} .{c}__frame, .{c}__bar {{ grid-area: 1 / 1; }}",
        f".{c}__player:fullscreen {{ --_r: 0px; grid-template-rows: minmax(0, 1fr); background: #000000; }} .{c}__player:fullscreen .{c}__frame {{ aspect-ratio: auto; }}",
        f".{c}[data-idle]:not(:focus-within) .{c}__bar {{ opacity: 0; }} .{c}[data-idle]:not(:focus-within) .{c}__bar, .{c}[data-idle]:not(:focus-within) .{c}__bar > * {{ pointer-events: none; }} "
        f'.{c}[data-state="error"] .{c}__bar {{ visibility: hidden; }}',
    ]


def _tail(c, big, motion, forced):
    return [
        f"@media (pointer: coarse) {{ {big} {{ min-width: 44px; min-height: 44px; }} .{c}__seek {{ min-height: 44px; }} }}",
        f"@media (prefers-reduced-motion: reduce) {{ {motion} {{ transition: none; }} .{c}__play:active {{ translate: none; }} .{c}__wait::before {{ animation: none; }} }}",
        f"@media (forced-colors: active) {{ .{c}__frame, .{c}__wait {{ border: 1px solid CanvasText; }} {big} {{ border: 1px solid ButtonText; }} "
        f".{c}__seek {{ --_on: Highlight; --_off: GrayText; forced-color-adjust: none; }} {forced} }}",
    ]


PATTERNS = []

# ------------------------------------------------------------------ a lesson: the player with its chapters beside it
c = "vid-lesson"
_CH = [(0, "0:00", "Why rules beat reminders"), (48, "0:48", "Set an amount limit"), (131, "2:11", "Add a second approver"), (224, "3:44", "Cover for time off"), (305, "5:05", "Check the audit trail")]
_chapters = "\n".join(f'      <li><button class="{c}__chapter" type="button" data-seek="{s}" disabled><span class="{c}__at">{t}</span> {name}</button></li>' for s, t, name in _CH)
PATTERNS.append(dict(
    id="lesson",
    name="Lesson with chapters",
    family="Pattern",
    tags=["lesson", "course", "chapters", "learning"],
    wide=True,
    html=f"""<div class="{c}" data-ug="video" data-duration="372">
  <div class="{c}__player">
    {_frame(c, _SLIDE.replace("{c}", c), "Lesson 3: Approval rules", cue="A rule sends each request to the right person.")}
    <div class="{c}__bar" hidden>{_play(c)}{_time(c, "6:12")}{_seek(c, 372)}{_mute(c)}
      <span class="{c}__opts"><button class="{c}__cc {c}__btn" type="button" aria-pressed="false" aria-label="Captions" data-none="Captions unavailable for this video">{_ico(c, "cc")}</button>
        <select class="{c}__speed" aria-label="Playback speed"><option value="0.75">0.75×</option><option value="1" selected>1×</option><option value="1.25">1.25×</option><option value="1.5">1.5×</option><option value="2">2×</option></select>{_full(c)}</span></div>
  </div>
  <div class="{c}__side">
    <p class="{c}__kicker">Lesson 3 of 8 · 6 min</p>
    <h3 class="{c}__title">Approval rules</h3>
    <ol class="{c}__list">
{_chapters}
    </ol>
  </div>
  <p class="{c}__live" role="status" {_SAY} data-cc-on="Captions on" data-cc-off="Captions off" {_SOUND}></p>
</div>""",
    css="\n".join([
        f".{c} {{ --_k: var(--density, 1); --_r: 12px; --_ink: var(--fg, #111318); --_soft: color-mix(in srgb, var(--_ink) 12%, transparent); --_on: var(--accent, #2f62e8); --_off: color-mix(in srgb, var(--_ink) 50%, transparent); "
        f"--_ring: var(--accent, #2f62e8); --_to: to right; position: relative; box-sizing: border-box; display: flex; flex-wrap: wrap; align-items: flex-start; gap: calc(16px * var(--_k)) 24px; width: 680px; max-width: 100%; "
        f"color: var(--fg, #111318); font-size: 14px; line-height: 20px; text-align: start; }}",
        f".{c}__player {{ flex: 1.8 1 300px; display: grid; grid-template-columns: minmax(0, 1fr); min-width: 0; }}",
        *_pic(c),
        f".{c}__frame {{ border-end-start-radius: 0; border-end-end-radius: 0; }}",
        f".{c}__cue {{ grid-area: 1 / 1; z-index: 1; align-self: end; max-width: 86%; margin: 0 0 12px; padding: 2px 8px; border-radius: 4px; background-color: rgba(0, 0, 0, .8); color: #ffffff; text-align: center; }}",
        f".{c}__bar {{ display: flex; flex-wrap: wrap; align-items: center; gap: 2px 6px; padding: calc(6px * var(--_k)) 8px; border: 1px solid var(--line, #e5e7eb); border-block-start: 0; border-radius: 0 0 var(--_r) var(--_r); background: var(--bg-2, #f4f5f7); font-size: 13px; }}",
        *_ctl(c),
        f".{c}__sep, .{c}__dur {{ color: var(--muted, #666e7b); }} .{c}__opts {{ flex: none; display: flex; align-items: center; gap: 2px; margin-inline-start: auto; }}",
        f'.{c}__btn[aria-pressed="true"] {{ background: var(--_ink); color: var(--bg, #ffffff); }} .{c}__btn[aria-disabled="true"] {{ opacity: .5; cursor: not-allowed; }}',
        f".{c}__speed {{ box-sizing: border-box; height: calc(36px * var(--_k)); margin: 0; padding: 0 6px; border: 1px solid var(--_off); border-radius: 8px; background-color: transparent; color: inherit; font: inherit; cursor: pointer; }} "
        f".{c}__speed option {{ background-color: var(--bg, #ffffff); color: var(--fg, #111318); }}",
        f".{c}__speed:hover {{ border-color: var(--_ink); }}",
        f".{c}__speed:focus-visible {{ outline: 2px solid var(--_ring); outline-offset: 2px; }}",
        f".{c}__player:fullscreen {{ --_r: 0px; grid-template-rows: minmax(0, 1fr); background: var(--bg, #ffffff); }} .{c}__player:fullscreen .{c}__frame {{ aspect-ratio: auto; }}",
        # the chapters: buttons that jump to their second; the one being played is marked by weight and fill, not colour alone
        f".{c}__side {{ flex: 1 1 200px; min-width: 0; }} .{c}__kicker {{ margin: 0; color: var(--muted, #666e7b); font-size: 13px; }}",
        f".{c}__title {{ margin: 2px 0 calc(10px * var(--_k)); font-size: 18px; font-weight: 600; line-height: 24px; }}",
        f".{c}__list {{ display: grid; gap: 2px; margin: 0; padding: 0; list-style: none; }}",
        f".{c}__chapter {{ display: flex; align-items: baseline; gap: 10px; box-sizing: border-box; width: 100%; min-height: calc(36px * var(--_k)); margin: 0; padding: 6px 10px; border: 0; border-radius: 8px; background: transparent; color: inherit; font: inherit; text-align: start; cursor: pointer; transition: background-color .15s; }}",
        f".{c}__chapter:hover {{ background: var(--bg-2, #f4f5f7); }}",
        f".{c}__chapter:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}",
        f".{c}__chapter:disabled {{ cursor: default; }}",
        f'.{c}__chapter[aria-current="true"] {{ background: var(--bg-2, #f4f5f7); font-weight: 600; }}',
        f".{c}__at {{ flex: none; min-width: 4ch; color: var(--muted, #666e7b); font-size: 13px; font-variant-numeric: tabular-nums; }}",
        *_tail(c, f".{c}__play, .{c}__btn, .{c}__speed, .{c}__retry, .{c}__chapter", f".{c}__play, .{c}__btn, .{c}__chapter",
               f'.{c}__btn[aria-pressed="true"], .{c}__chapter[aria-current="true"] {{ outline: 2px solid Highlight; outline-offset: -3px; }} '
               f".{c}__play:focus-visible, .{c}__btn:focus-visible, .{c}__speed:focus-visible, .{c}__seek:focus-visible, .{c}__chapter:focus-visible, .{c}__retry:focus-visible {{ outline: 2px solid Highlight; outline-offset: 2px; }}"),
    ]),
    note="A lesson with its chapters beside it: each chapter is a button that jumps to its second (data-seek) and the one being played is marked. The chapters ship disabled and video.js switches them on, so without the script they are a plain list. Only the player goes full screen. The video has no src: add yours.",
))

# ------------------------------------------------------------------ a product demo in a hero card: the pitch on one side, one large Play on the other
c = "vid-hero"
PATTERNS.append(dict(
    id="hero",
    name="Product demo hero",
    family="Pattern",
    tags=["hero", "demo", "landing", "product"],
    wide=True,
    html=f"""<div class="{c}" data-ug="video" data-duration="134">
  <div class="{c}__copy">
    <p class="{c}__kicker">Product tour · 2 min</p>
    <h3 class="{c}__title">Approvals, from request to sign-off</h3>
    <p class="{c}__text">Follow one invoice through the queue, the rules and the audit trail.</p>
    <a class="{c}__link" href="#">Read the transcript</a>
  </div>
  <div class="{c}__player">
    {_frame(c, MODEL.POSTER.replace("{c}", c), "Product tour: approvals, from request to sign-off")}
    <div class="{c}__bar" hidden>{_play(c)}<span class="{c}__ctl">{_time(c, "2:14")}{_seek(c, 134)}{_mute(c)}{_full(c)}</span></div>
  </div>
  <p class="{c}__live" role="status" {_SAY} {_SOUND}></p>
</div>""",
    css="\n".join([
        f".{c} {{ --_k: var(--density, 1); --_r: 14px; {_ON_PIC} position: relative; box-sizing: border-box; display: flex; flex-wrap: wrap; align-items: center; gap: calc(20px * var(--_k)) 32px; width: 720px; max-width: 100%; "
        f"padding: calc(24px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 20px; background: var(--bg, #ffffff); color: var(--fg, #111318); font-size: 14px; line-height: 20px; text-align: start; }}",
        f".{c}__copy {{ flex: 1 1 220px; display: grid; justify-items: start; gap: calc(8px * var(--_k)); min-width: 0; }}",
        f".{c}__kicker {{ margin: 0; color: var(--muted, #666e7b); font-size: 13px; }}",
        f".{c}__title {{ margin: 0; font-size: 28px; font-weight: 600; line-height: 34px; letter-spacing: -.01em; text-wrap: balance; overflow-wrap: anywhere; }}",
        f".{c}__text {{ margin: 0; color: var(--muted, #666e7b); font-size: 15px; line-height: 22px; }}",
        f".{c}__link {{ display: inline-flex; align-items: center; min-height: calc(36px * var(--_k)); border-radius: 4px; color: var(--fg, #111318); font-weight: 600; text-underline-offset: 3px; }}",
        f".{c}__link:hover {{ text-decoration-thickness: 2px; }}",
        f".{c}__link:focus-visible {{ outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }}",
        f".{c}__player {{ flex: 1.5 1 300px; }}",
        *_over(c),
        *_pic(c),
        # one large Play in the middle of the picture; everything else in one capsule along its bottom
        f".{c}__bar {{ z-index: 1; display: grid; grid-template: minmax(0, 1fr) auto / minmax(0, 1fr); gap: 6px; padding: calc(10px * var(--_k)); color: var(--_ink); font-size: 13px; pointer-events: none; transition: opacity .2s; }} "
        f".{c}__bar > * {{ pointer-events: auto; }} .{c}__wait {{ align-self: start; margin-block-start: 10px; }}",
        *_ctl(c),
        f".{c}__play {{ place-self: center; width: clamp(44px, 22%, 64px); height: auto; aspect-ratio: 1; background-color: #ffffff; color: #111318; }} .{c}__play .{c}__ico {{ width: 28px; height: 28px; }}",
        f".{c}__play:hover {{ background-color: #ffffff; box-shadow: 0 0 0 6px rgba(255, 255, 255, .3); }}",
        f".{c}__ctl {{ display: flex; align-items: center; gap: 8px; min-width: 0; padding-block: 2px; padding-inline: 14px 4px; border-radius: 999px; background-color: var(--_chip); }}",
        f'.{c}__btn[aria-pressed="true"] {{ background: #ffffff; color: #111318; }}',
        *_tail(c, f".{c}__play, .{c}__btn, .{c}__retry", f".{c}__bar, .{c}__play, .{c}__btn",
               f'.{c}__ctl {{ border: 1px solid CanvasText; }} .{c}__link {{ color: LinkText; }} .{c}__btn[aria-pressed="true"] {{ outline: 2px solid Highlight; outline-offset: -3px; }} '
               f".{c}__play:focus-visible, .{c}__btn:focus-visible, .{c}__seek:focus-visible, .{c}__link:focus-visible, .{c}__retry:focus-visible {{ outline: 2px solid Highlight; outline-offset: 2px; }}"),
    ]),
    note="The top of a product page: what the tour shows and a link to its transcript on one side, the picture with one large Play button on the other. It waits for Play; the rest of the controls sit in one capsule along the bottom and fade while it plays. The two halves stack in a narrow column.",
))

# ------------------------------------------------------------------ a clip in a feed: muted until asked, with the way to turn sound on in view
c = "vid-feed"
PATTERNS.append(dict(
    id="feed",
    name="Feed clip",
    family="Pattern",
    tags=["feed", "social", "clip", "muted"],
    html=f"""<article class="{c}" data-ug="video" data-duration="38">
  <header class="{c}__head"><span class="{c}__avatar" aria-hidden="true">MO</span><span class="{c}__who"><span class="{c}__name">Maya Okafor</span><span class="{c}__meta">Design lead · 2 h</span></span></header>
  <div class="{c}__player">
    {_frame(c, _person(c, "#1f3a3d", "#2c5053", "#d9634a", "#e3aa84", "#22262c"), "Clip from Maya Okafor: approving on a phone", muted=True)}
    <div class="{c}__bar" hidden>
      <button class="{c}__mute" type="button" data-mute="Mute" data-unmute="Unmute">{_ico(c, "sound", True)}{_ico(c, "muted")}<span class="{c}__label">Unmute</span></button>
      <span class="{c}__ctl">{_play(c)}{_seek(c, 38)}{_time(c, "0:38")}</span>
    </div>
  </div>
  <p class="{c}__text">Approving on a phone: two taps, and the receipt opens in place.</p>
  <p class="{c}__live" role="status" {_SAY} {_SOUND}></p>
</article>""",
    css="\n".join([
        f".{c} {{ --_k: var(--density, 1); --_r: 12px; {_ON_PIC} position: relative; box-sizing: border-box; display: grid; grid-template-columns: minmax(0, 1fr); gap: calc(10px * var(--_k)); width: 320px; max-width: 100%; "
        f"padding: calc(14px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 16px; background: var(--bg, #ffffff); color: var(--fg, #111318); font-size: 14px; line-height: 20px; text-align: start; }}",
        f".{c}__head {{ display: flex; align-items: center; gap: 10px; min-width: 0; }}",
        f".{c}__avatar {{ flex: none; display: grid; place-items: center; width: 36px; height: 36px; border-radius: 50%; background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); font-size: 12px; font-weight: 600; }}",
        f".{c}__who {{ display: grid; min-width: 0; }} .{c}__name {{ font-weight: 600; overflow-wrap: anywhere; }} .{c}__meta {{ color: var(--muted, #666e7b); font-size: 13px; line-height: 18px; }}",
        f".{c}__text {{ margin: 0; overflow-wrap: anywhere; }}",
        *_over(c),
        *_pic(c, "4 / 5"),
        # Unmute is in view at the top of the picture, in words; play, the scrubber and the time share a capsule at the bottom
        f".{c}__bar {{ z-index: 1; display: grid; grid-template: auto minmax(0, 1fr) auto / minmax(0, 1fr); padding: calc(10px * var(--_k)); color: var(--_ink); font-size: 13px; pointer-events: none; transition: opacity .2s; }} "
        f".{c}__bar > * {{ pointer-events: auto; }}",
        *_ctl(c, ("play",)),
        f".{c}__mute {{ justify-self: end; display: inline-flex; align-items: center; gap: 6px; box-sizing: border-box; min-height: calc(36px * var(--_k)); margin: 0; padding: 0 14px 0 10px; border: 0; border-radius: 999px; "
        f"background-color: var(--_chip); color: inherit; font: inherit; font-weight: 600; cursor: pointer; transition: background-color .15s; }}",
        f".{c}__mute:hover {{ background-color: #0d0e12; }}",
        f".{c}__mute:focus-visible {{ outline: 2px solid var(--_ring); outline-offset: 2px; }}",
        f".{c}__ctl {{ grid-row: 3; display: flex; align-items: center; gap: 8px; min-width: 0; padding-block: 2px; padding-inline: 4px 14px; border-radius: 999px; background-color: var(--_chip); }}",
        *_tail(c, f".{c}__play, .{c}__mute, .{c}__retry", f".{c}__bar, .{c}__play, .{c}__mute",
               f".{c}, .{c}__ctl, .{c}__avatar {{ border: 1px solid CanvasText; }} "
               f".{c}__play:focus-visible, .{c}__mute:focus-visible, .{c}__seek:focus-visible, .{c}__retry:focus-visible {{ outline: 2px solid Highlight; outline-offset: 2px; }}"),
    ]),
    note="A clip in a feed. The video carries the muted attribute, and the button that turns sound on is on the picture, in words: Unmute, then Mute. Nothing plays until Play is pressed; if your feed plays clips as they scroll into view, do that in your own code, keep them muted and keep Pause in reach.",
))

# ------------------------------------------------------------------ a video message in a conversation: a small square clip in a bubble
c = "vid-message"
PATTERNS.append(dict(
    id="message",
    name="Video message",
    family="Pattern",
    tags=["message", "chat", "bubble", "recording"],
    html=f"""<figure class="{c}" data-ug="video" data-duration="42">
  <div class="{c}__player">
    {_frame(c, _person(c, "#3b3423", "#5a4d2c", "#2a6f97", "#c98f6b", "#3a2a22"), "Video message from Tomas Lindqvist, 42 seconds")}
    <div class="{c}__bar" hidden>{_play(c)}{_seek(c, 42)}{_time(c, "0:42")}</div>
  </div>
  <figcaption class="{c}__text">Here's the export walkthrough we talked about. <span class="{c}__meta">Tomas Lindqvist · 09:14</span></figcaption>
  <p class="{c}__live" role="status" {_SAY}></p>
</figure>""",
    css="\n".join([
        f".{c} {{ --_k: var(--density, 1); --_r: 12px; {_ON_PIC} position: relative; box-sizing: border-box; display: grid; grid-template-columns: minmax(0, 1fr); gap: calc(8px * var(--_k)); width: 248px; max-width: 100%; margin: 0; "
        f"padding: calc(8px * var(--_k)); border-radius: 18px; border-end-start-radius: 4px; background: var(--bg-2, #f4f5f7); color: var(--fg, #111318); font-size: 14px; line-height: 20px; text-align: start; }}",
        *_over(c),
        *_pic(c, "1"),
        # one capsule along the bottom of the clip: play, the scrubber and the time
        f".{c}__bar {{ z-index: 1; align-self: end; display: flex; align-items: center; gap: 8px; min-width: 0; margin: calc(8px * var(--_k)); padding-block: 2px; padding-inline: 4px 14px; border-radius: 999px; "
        f"background-color: var(--_chip); color: var(--_ink); font-size: 13px; transition: opacity .2s; }}",
        *_ctl(c, ("play",)),
        f".{c}__sep, .{c}__dur {{ display: none; }}",
        f".{c}__text {{ display: grid; gap: 2px; padding: 0 6px 4px; overflow-wrap: anywhere; }} .{c}__meta {{ color: var(--muted, #666e7b); font-size: 12px; line-height: 16px; }}",
        *_tail(c, f".{c}__play, .{c}__retry", f".{c}__bar, .{c}__play",
               f".{c}, .{c}__bar {{ border: 1px solid CanvasText; }} .{c}__play:focus-visible, .{c}__seek:focus-visible, .{c}__retry:focus-visible {{ outline: 2px solid Highlight; outline-offset: 2px; }}"),
    ]),
    note="A recorded message in a conversation: a small square clip in a bubble with one capsule of controls (play, a scrubber, the time), the sender's words and the time sent under it. The video's name says who it is from and how long it runs.",
))

STYLES = LOOK_STYLES + PATTERNS

# Curation: cuts and renames for this component, if any, live in styles/_retired.py.
import importlib.util as _ru
from pathlib import Path as _RP
_rs = _ru.spec_from_file_location("_retired", _RP(__file__).with_name("_retired.py"))
_retired = _ru.module_from_spec(_rs)
_rs.loader.exec_module(_retired)
STYLES = _retired.keep(COMPONENT["slug"], STYLES, globals().get("MODEL"), COMPONENT)
