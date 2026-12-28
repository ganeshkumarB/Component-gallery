"""Audio players, covered end to end: one anatomy (a native <audio controls> with its title and a transcript, and the
custom controls that audio.js swaps in: Play, a scrubber that says the time in words, elapsed and remaining time,
Back and Forward, Mute, volume and speed), six looks, every state and the edge cases of playing a recording.
Rendered by render() here and, in the browser, by src/assets/js/render-audio.js (a line-for-line port; tools/check.py
compares the two).

Anatomy:  <div class="aud-{look}" [lang] [dir] data-ug="audio" data-duration="1080" [data-demo]>
            [<span __art aria-hidden>]                                        the Cover card look only: drawn in CSS
            <button __play aria-label="Play: Weekly standup, 12 May" data-play data-pause data-again hidden> <svg __go> <svg __pause> <svg __again> </button>
            <div __head> <p __title> [<p __meta>] </div>
            <audio __media controls preload="none" aria-label [muted]></audio>   no src: the person who copies it adds theirs
            <div __controls role="group" aria-label="Audio controls" hidden>
              <span __time __time--now aria-hidden>0:00</span>
              <span __scrub> [<span __wave aria-hidden> <span __bar style="--_h: 54"> × n </span>]
                <input __seek type="range" aria-label="Seek" aria-valuetext="0 seconds of 18 minutes" data-text="{now} of {total}"> </span>
              <span __time __time--left aria-hidden>−18:00</span>
              [<button __skip data-skip="-15" aria-label="Back 15 seconds"> <button __skip data-skip="30" aria-label="Forward 30 seconds">]
              <span __sound> <button __mute aria-pressed="false" aria-label="Mute"> <svg __loud> <svg __off> </button> [<input __vol type="range" aria-label="Volume">] </span>
              [<label __speed> <span __sr>Playback speed</span> <select __rate> </label>]
            </div>
            <p __status role="status" data-playing data-paused data-buffering data-ended>     audio.js speaks here, on state changes only
            <div __fail hidden> <svg> <p __error> <button __retry>Retry</button> </div>
            [<details __fold> <summary __toggle>Transcript <svg __chev></summary> <p __text> … </details>]
          </div>
The markup alone works: the browser's own audio controls, the title and the transcript. Play and the controls group
ship with hidden; audio.js removes controls from the <audio> element and shows them. The copied code has no src (the
gallery ships no media and no URLs), so audio.js runs the same interface on its own clock, data-duration seconds
long: a gallery demo. With a real source the media element drives everything. data-demo ("paused 130") poses a demo in
a state and is read only while there is no source.
"""
import html as _h
import re as _re

SVG = '<svg{c} aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {"go": '<path d="m8 5 11 7-11 7z"/>',
         "pause": '<path d="M9 5v14M15 5v14"/>',
         "again": '<path d="M4 12a8 8 0 1 0 2.6-5.9"/><path d="M4 4v5h5"/>',
         "back": '<path d="M4 12a8 8 0 1 0 2.6-5.9"/><path d="M4 4v5h5"/>',
         "fwd": '<path d="M20 12a8 8 0 1 1-2.6-5.9"/><path d="M20 4v5h-5"/>',
         "loud": '<path d="M4 9.5v5h3.5L12 18V6L7.5 9.5z"/><path d="M15.5 9a4 4 0 0 1 0 6"/><path d="M18 6.5a7.5 7.5 0 0 1 0 11"/>',
         "off": '<path d="M4 9.5v5h3.5L12 18V6L7.5 9.5z"/><path d="m16 9.5 5 5M21 9.5l-5 5"/>',
         "alert": '<circle cx="12" cy="12" r="9"/><path d="M12 8v4.5M12 16h.01"/>',
         "chev": '<path d="m6 9 6 6 6-6"/>'}
# a waveform is a picture of the sound, not the sound: fixed bar heights (percent), hidden from screen readers
WAVE = [54, 86, 95, 75, 38, 45, 60, 49, 27, 36, 30, 45, 76, 91, 78, 42, 46, 70, 67, 45, 26, 31, 34, 62, 82, 76, 45, 45,
        76, 81, 62, 34, 31, 25, 46, 68, 70, 46, 42, 78, 91, 76, 44, 30, 36, 28, 50, 60, 46, 38, 75, 95, 85, 54, 28, 45]
MINUS = "\u2212"


def icon(name, cls="", size=18):
    return SVG.replace("{c}", f' class="{cls}"' if cls else "").replace("{s}", str(size)).replace("{p}", ICONS[name])


def clock(s):
    """Seconds as 2:10, or 1:02:10 from an hour up."""
    s = int(s)
    h, m, x = s // 3600, s % 3600 // 60, s % 60
    return (f"{h}:{m:02d}" if h else str(m)) + f":{x:02d}"


# ------------------------------------------------------------------ looks (the skin over the anatomy)
# root: the look's variables and surface, written into the root rule (--_bg fill, --_fg ink, --_mut muted ink, --_on
# the played part, --_rail the unplayed track at 3:1, --_ring focus, --_w width, --_ps Play's size, --_pbg / --_pfg
# Play's fill and icon, --_sh the scrubber row's height, --_th the played line's thickness, --_tw / --_tt / --_tc the
# thumb's width, height and corner). rules: its own CSS, {c} = the block and {r} = the player's root. art: it draws a
# cover. bars: the scrubber is a waveform of that many bars. m: the controls it carries unless the Controls choice
# says otherwise. at: a pattern's player is a part of a larger block ("__player"), so its root is {c}{at}.
WAVEFORM = [
    ".{c}__wave { position: absolute; inset: 0; display: flex; align-items: center; column-gap: min(2px, .8%); pointer-events: none; } "
    ".{c}__bar { flex: 1 1 0; min-width: 1px; height: calc(var(--_h) * 1%); border-radius: 2px; background: var(--_rail); } .{c}__bar[data-on] { background: var(--_on); }",
    ".{c}__seek { position: relative; background: none; }",
    "@media (forced-colors: active) { .{c}__bar { forced-color-adjust: none; } }",
]
LOOKS = [
    dict(id="card", name="Cover card", family="Card", art=True, m=dict(skip_on=True, volume_on=True, speed_on=True),
         root=("--_w: 440px; --_ps: 48px; --_pbg: var(--accent, #2f62e8); --_pfg: var(--on-accent, #ffffff); "
               "padding: calc(20px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 16px; background: var(--_bg); box-shadow: 0 1px 2px rgba(16, 24, 40, .04);"),
         rules=[
             ".{c}__art { flex: none; position: relative; overflow: hidden; width: calc(64px * var(--_k)); height: calc(64px * var(--_k)); border-radius: 12px; background-color: color-mix(in srgb, var(--_on) 16%, var(--_bg)); }",
             '.{c}__art::before { content: ""; position: absolute; inset: 30% -24% -24% 30%; border-radius: 50%; background: var(--_on); } '
             '.{c}__art::after { content: ""; position: absolute; inset: 16% 50% 50% 16%; border: 2px solid var(--_fg); border-radius: 50%; }',
             ".{c}__play { order: 1; } .{c}__media, .{c}__controls, .{c}__fail, .{c}__fold { order: 2; }",
             ".{c}__scrub { flex: 1 0 calc(100% - 9em); }"],
         note="The reference player: a drawn cover, the title and an accent Play on the first row, the scrubber between the two times, then Back, Forward, volume and speed. For a podcast episode, a recorded call or a lesson."),
    dict(id="bar", name="One-line bar", family="Bar", m=dict(skip_on=False, volume_on=False, speed_on=True),
         root=("--_w: 640px; --_ps: 40px; padding-block: calc(8px * var(--_k)); padding-inline: calc(8px * var(--_k)) calc(20px * var(--_k)); "
               "border: 1px solid var(--line, #e5e7eb); border-radius: 28px; background: var(--_bg); box-shadow: 0 1px 2px rgba(16, 24, 40, .04);"),
         rules=[
             ".{c}__head { flex: 1 1 150px; } .{c}__title { font-size: 14px; line-height: 20px; }",
             ".{c}__controls { flex: 5 1 280px; } .{c}__scrub { flex-basis: 64px; } .{c}__fold { flex: 0 1 auto; } .{c}__fold[open] { flex-basis: 100%; padding-inline: calc(8px * var(--_k)); }"],
         note="Everything on one line: Play, the title, the scrubber with its times, mute and speed, and Transcript at the end, which opens underneath. For the top of an article or a row in a dashboard; in a narrow column it wraps to two rows."),
    dict(id="wave", name="Waveform", family="Inverted", bars=56, m=dict(skip_on=True, volume_on=False, speed_on=True),
         root=("--_bg: var(--fg, #111318); --_fg: var(--bg, #ffffff); --_mut: color-mix(in srgb, var(--bg, #ffffff) 80%, var(--fg, #111318)); --_on: var(--bg, #ffffff); "
               "--_rail: color-mix(in srgb, var(--bg, #ffffff) 50%, var(--fg, #111318)); --_ring: var(--bg, #ffffff); --_w: 440px; --_ps: 48px; --_sh: 64px; --_tw: 3px; --_tt: 64px; --_tc: 2px; "
               "padding: calc(20px * var(--_k)); border-radius: 20px; background: var(--_bg);"),
         rules=WAVEFORM + [
             ".{c}__scrub { order: -1; flex: 1 0 100%; } .{c}__time--left { order: 1; }",
             '.{r}[data-state="playing"] .{c}__bar { animation: {c}-beat 1s ease-in-out infinite alternate; animation-delay: calc(var(--_h) * -19ms); }',
             "@keyframes {c}-beat { to { scale: 1 .7; } }",
             '@media (prefers-reduced-motion: reduce) { .{r}[data-state="playing"] .{c}__bar { animation: none; } }'],
         note="The page's colours swapped, with the scrubber drawn as a waveform across the full width: played bars in full ink, the rest at half, a thin line for the playhead. The bars breathe while it plays and hold still under reduced motion. Fill and ink both come from the tokens, so they flip together."),
    dict(id="bubble", name="Voice bubble", family="Bubble", bars=30, m=dict(skip_on=False, volume_on=False, speed_on=True),
         root=("--_bg: var(--accent, #2f62e8); --_fg: var(--on-accent, #ffffff); --_mut: var(--on-accent, #ffffff); --_on: var(--on-accent, #ffffff); "
               "--_rail: color-mix(in srgb, var(--on-accent, #ffffff) 66%, var(--accent, #2f62e8)); --_ring: var(--on-accent, #ffffff); --_w: 380px; --_ps: 40px; --_tw: 3px; --_tt: 36px; --_tc: 2px; "
               "padding: calc(12px * var(--_k)) calc(16px * var(--_k)); border-radius: 20px; border-end-end-radius: 6px; background: var(--_bg);"),
         rules=WAVEFORM + [
             ".{c}__head { order: -1; flex-basis: 100%; } .{c}__title { font-size: 13px; line-height: 18px; } .{c}__controls { flex: 1 1 100px; }"],
         note="A sent voice message: an accent bubble with one tight corner, a small waveform to scrub, both times, mute and speed on one row, and the transcript inside the bubble. Unlike the Voice note in Chat bubbles, which is a still picture, this one plays, scrubs and carries its words."),
    dict(id="row", name="Episode row", family="Rows", m=dict(skip_on=True, volume_on=False, speed_on=True),
         root="--_w: 560px; --_ps: 36px; --_pbg: transparent; --_pfg: var(--_fg); padding-block: calc(12px * var(--_k)); border-block-end: 1px solid var(--line, #e5e7eb);",
         rules=[
             ".{c}__play { border: 1.5px solid var(--_rail); }",
             ".{c}__controls { flex: 0 1 auto; } .{r}[data-state] .{c}__controls { flex: 1 1 100%; } .{r}:not([data-state]) .{c}__controls > :not(.{c}__time--left) { display: none; }",
             ".{c}__fold { flex: 0 1 auto; } .{c}__fold[open] { flex-basis: 100%; }"],
         note="No surface, only a hairline under it: an outlined Play, the title and the length, for a list of episodes. The scrubber, Back, Forward, mute and speed appear under the row once it has been started, so a long list stays quiet."),
    dict(id="brutalist", name="Brutalist", family="Playful", m=dict(skip_on=True, volume_on=True, speed_on=True),
         root=("--_bg: color-mix(in srgb, var(--bg, #ffffff) 90%, #ffcd05); --_mut: var(--fg, #111318); --_on: var(--fg, #111318); --_rail: var(--fg, #111318); --_w: 440px; --_th: 12px; --_tw: 12px; --_tt: 22px; --_tc: 0px; "
               "padding: calc(16px * var(--_k)); border: 2px solid var(--_fg); background: var(--_bg); box-shadow: 4px 4px 0 var(--_fg); font-family: ui-monospace, SFMono-Regular, Menlo, monospace;"),
         rules=[
             ".{c}__head { order: -1; flex-basis: 100%; padding-block-end: calc(10px * var(--_k)); border-block-end: 2px solid var(--_fg); } .{c}__title { letter-spacing: .02em; text-transform: uppercase; }",
             ".{c}__controls { flex: 1 1 100px; } .{c}__scrub { flex: 1 0 calc(100% - 9em); }",
             ".{c}__play, .{c}__skip, .{c}__mute, .{c}__retry, .{c}__rate { border: 2px solid var(--_fg); border-radius: 0; }"],
         note="A hard frame and a hard shadow on a warm fill that follows the page's theme, in monospace: a title strip, square buttons and a played part drawn as a thick block along a line. For internal tools and products with a personality."),
]
FAMILIES = ["Card", "Bar", "Inverted", "Bubble", "Rows", "Playful"]

FOCUS = "outline: 2px solid var(--_ring); outline-offset: 2px;"
_HIDE = "position: absolute; inset-block-start: 0; inset-inline-start: 0; width: 1px; height: 1px; margin: 0; padding: 0; overflow: hidden; clip-path: inset(50%); white-space: nowrap;"
_THUMB = "box-sizing: border-box; width: var(--_tw, 14px); height: var(--_tt, 14px); border: 0; border-radius: var(--_tc, 50%); background: var(--_thumb, var(--_fg));"
_BTNS = ("play", "skip", "mute", "retry")


def look_css(L):
    c = f"aud-{L['id']}"
    r = c + L.get("at", "")
    btn = lambda suffix="": ", ".join(f".{c}__{p}{suffix}" for p in _BTNS)
    lines = [
        f".{r} {{ --_k: var(--density, 1); --_bg: var(--bg, #ffffff); --_fg: var(--fg, #111318); --_mut: var(--muted, #666e7b); --_on: var(--accent, #2f62e8); "
        f"--_rail: color-mix(in srgb, var(--_fg) 46%, var(--_bg)); --_ring: var(--accent, #2f62e8); "
        f"position: relative; box-sizing: border-box; display: flex; flex-wrap: wrap; align-items: center; gap: calc(10px * var(--_k)) calc(12px * var(--_k)); "
        f"width: var(--_w, 420px); max-width: 100%; color: var(--_fg); font-size: 14px; line-height: 20px; text-align: start; {L['root']} }}",
        f".{c}__head {{ flex: 1 1 96px; display: grid; gap: 2px; min-width: 0; }} .{c}__title {{ margin: 0; font-size: 15px; font-weight: 600; line-height: 22px; letter-spacing: -.01em; overflow-wrap: anywhere; }} "
        f".{c}__meta {{ margin: 0; color: var(--_mut); font-size: 13px; font-weight: 500; line-height: 18px; overflow-wrap: anywhere; }}",
        # without the script: the browser's own player. With it: Play and the controls group, which ship hidden
        f".{c}__media, .{c}__controls, .{c}__fail, .{c}__fold {{ flex: 1 1 100%; min-width: 0; }} .{c}__media {{ height: 40px; }}",
        f".{c}__play[hidden], .{c}__controls[hidden], .{c}__fail[hidden], .{c}__media:not([controls]) {{ display: none; }}",
        # the timeline runs left to right in every language, as on other media players
        f".{c}__controls {{ display: flex; flex-wrap: wrap; align-items: center; gap: calc(6px * var(--_k)) calc(10px * var(--_k)); direction: ltr; }}",
        f"{btn()} {{ flex: none; box-sizing: border-box; display: inline-grid; grid-auto-flow: column; place-items: center; gap: 3px; min-width: 36px; height: 36px; margin: 0; padding: 0 8px; "
        f"border: 0; border-radius: 999px; background: transparent; color: inherit; font: inherit; font-size: 12px; font-weight: 600; font-variant-numeric: tabular-nums; cursor: pointer; transition: background-color .15s; }}",
        f".{c}__play {{ width: var(--_ps, 44px); height: var(--_ps, 44px); padding: 0; background: var(--_pbg, var(--_fg)); color: var(--_pfg, var(--_bg)); }}",
        f".{c}__play:hover {{ background: color-mix(in srgb, var(--_pbg, var(--_fg)) 82%, var(--_pfg, var(--_bg))); }}",
        f".{c}__skip:hover, .{c}__mute:hover, .{c}__retry:hover {{ background: color-mix(in srgb, var(--_fg) 12%, transparent); }}",
        f"{btn(':active')} {{ translate: 0 1px; }}",
        f"{btn(':focus-visible')}, .{c}__vol:focus-visible, .{c}__rate:focus-visible, .{c}__toggle:focus-visible {{ {FOCUS} }}",
        f".{c}__scrub:has(:focus-visible) {{ {FOCUS} }}",
        # Play shows one of three icons, Mute one of two: the state is a shape, never a colour alone
        f".{c}__go {{ fill: currentColor; }} .{c}__pause, .{c}__again, .{c}__off {{ display: none; }} "
        f'.{r}[data-state="playing"] .{c}__go, .{r}[data-state="buffering"] .{c}__go, .{r}[data-state="ended"] .{c}__go, .{c}__mute[aria-pressed="true"] .{c}__loud {{ display: none; }}',
        f'.{r}[data-state="playing"] .{c}__pause, .{r}[data-state="ended"] .{c}__again, .{c}__mute[aria-pressed="true"] .{c}__off {{ display: block; }} '
        f'.{c}__mute[aria-pressed="true"] {{ background: color-mix(in srgb, var(--_fg) 16%, transparent); }}',
        f'.{r}[data-state="buffering"] .{c}__play::after {{ content: ""; box-sizing: border-box; width: 18px; height: 18px; border: 2px solid currentColor; border-block-start-color: transparent; border-radius: 50%; animation: {c}-spin .8s linear infinite; }}',
        f"@keyframes {c}-spin {{ to {{ rotate: 1turn; }} }}",
        # elapsed and remaining: tabular numerals in boxes wide enough that nothing shifts as they change
        f".{c}__time {{ flex: none; min-width: 4ch; color: var(--_mut); font-size: 12px; line-height: 16px; font-variant-numeric: tabular-nums; white-space: nowrap; }} .{c}__time--left {{ min-width: 6ch; text-align: end; }}",
        # the scrubber and volume: native ranges. The whole row is the hit area; the track is a 2px line with the played
        # part over it, as wide as --_p (set by audio.js)
        f".{c}__scrub {{ position: relative; flex: 1 1 80px; display: flex; align-items: center; min-width: 56px; height: var(--_sh, 36px); border-radius: 4px; }}",
        f".{c}__seek, .{c}__vol {{ -webkit-appearance: none; appearance: none; flex: 1 1 auto; width: 100%; min-width: 0; height: 100%; margin: 0; outline: none; "
        f"background: linear-gradient(var(--_on), var(--_on)) 0 50% / var(--_p, 0%) var(--_th, 4px) no-repeat, linear-gradient(var(--_rail), var(--_rail)) 0 50% / 100% 2px no-repeat; cursor: pointer; }}",
        f".{c}__seek::-webkit-slider-thumb, .{c}__vol::-webkit-slider-thumb {{ -webkit-appearance: none; appearance: none; {_THUMB} }} .{c}__seek::-moz-range-thumb, .{c}__vol::-moz-range-thumb {{ {_THUMB} }}",
        f".{c}__sound {{ flex: none; display: inline-flex; align-items: center; gap: 4px; margin-inline-start: auto; }} .{c}__vol {{ --_p: 100%; flex: 0 1 72px; width: 72px; min-width: 40px; height: 36px; border-radius: 4px; }}",
        f".{c}__speed {{ flex: none; display: inline-flex; }} .{c}__rate {{ box-sizing: border-box; height: 36px; margin: 0; padding: 0 6px; border: 1px solid var(--_rail); border-radius: 8px; "
        f"background-color: var(--_bg); color: var(--_fg); font: inherit; font-size: 12px; font-weight: 600; font-variant-numeric: tabular-nums; cursor: pointer; }}",
        f".{c}__rate:hover {{ border-color: var(--_fg); }}",
        f".{c}__status, .{c}__sr {{ {_HIDE} }}",
        # error: the message in words with Retry, in place of the controls
        f".{c}__fail {{ display: flex; flex-wrap: wrap; align-items: center; gap: 6px 10px; }} .{c}__warn {{ flex: none; }} .{c}__error {{ flex: 1 1 10em; margin: 0; font-size: 13px; line-height: 18px; }} "
        f".{c}__retry {{ padding: 0 12px; border: 1px solid var(--_rail); font-size: 13px; }}",
        # the transcript: a native <details>
        f".{c}__fold {{ font-size: 13px; line-height: 20px; }} .{c}__text {{ margin: calc(4px * var(--_k)) 0 0; overflow-wrap: anywhere; }} .{c}__chev {{ transition: rotate .15s; }} .{c}__fold[open] .{c}__chev {{ rotate: 180deg; }}",
        f".{c}__toggle {{ display: inline-flex; align-items: center; gap: 4px; min-height: 36px; border-radius: 4px; font-weight: 600; white-space: nowrap; cursor: pointer; list-style: none; }} .{c}__toggle::-webkit-details-marker {{ display: none; }}",
        f".{c}__toggle:hover {{ text-decoration: underline; text-underline-offset: 3px; }}",
    ]
    lines += [x.replace("{c}", c).replace("{r}", r) for x in L["rules"]]
    lines += [
        f"@media (pointer: coarse) {{ {btn()} {{ min-width: 44px; min-height: 44px; }} .{c}__scrub, .{c}__vol, .{c}__rate, .{c}__toggle {{ min-height: 44px; }} }}",
        f'@media (prefers-reduced-motion: reduce) {{ {btn()}, .{c}__chev {{ transition: none; }} {btn(":active")} {{ translate: none; }} .{r}[data-state="buffering"] .{c}__play::after {{ animation: none; }} }}',
        f"@media (forced-colors: active) {{ .{r} {{ --_fg: CanvasText; --_bg: Canvas; --_mut: CanvasText; --_on: Highlight; --_rail: CanvasText; --_ring: Highlight; --_thumb: CanvasText; border: 1px solid CanvasText; }} "
        f'{btn()} {{ border: 1px solid ButtonText; }} .{c}__mute[aria-pressed="true"] {{ border: 2px solid Highlight; }} .{c}__seek, .{c}__vol {{ forced-color-adjust: none; }} }}',
    ]
    return "\n".join(lines)


# ------------------------------------------------------------------ the content model and its renderer
# Every title, team and speaker here is invented.
BASE = dict(
    title="Weekly standup, 12 May", meta="Design team · 18 min", duration=1080,
    play="Play: {title}", pause="Pause: {title}", again="Play again: {title}", group="Audio controls",
    seek="Seek", seek_text="{now} of {total}", seek_now="0 seconds of 18 minutes",
    back="Back 15 seconds", fwd="Forward 30 seconds", mute="Mute", volume="Volume",
    speed="Playback speed", rates=["0.75", "1", "1.25", "1.5", "2"], rate="1",
    s_playing="Playing", s_paused="Paused", s_buffering="Buffering", s_ended="Ended",
    error="This audio couldn't be loaded. Check your connection and try again.", retry="Retry",
    transcript_label="Transcript",
    transcript=["Asha: Two things today. The design review moves to Thursday at ten.",
                "Tom: The export fix ships this afternoon. The billing copy still needs a second reader."],
    demo="", muted=False, open=False, nojs=False, skip_on=True, volume_on=True, speed_on=True, meta_on=True, transcript_on=True,
)


def esc(s):
    return _h.escape(str(s))


def render(look, m, uid="player"):
    """HTML for one look in one state. m is BASE, then the look's own controls, then the content, the Controls
    choice, the state and the parts. uid names the one id the markup has: the error message's, which describes Retry.
    Two players on a page need two uids."""
    m = {**BASE, **look.get("m", {}), **m}
    c = f"aud-{look['id']}"
    title, d = str(m["title"]), int(m["duration"])
    name = lambda k: esc(str(m[k]).replace("{title}", title))
    attrs = [f'class="{c}{look.get("at", "")}"']
    if m.get("lang"):
        attrs.append(f'lang="{m["lang"]}"')
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    if not m.get("nojs"):
        attrs.append('data-ug="audio"')
    attrs.append(f'data-duration="{d}"')
    if m.get("demo"):
        attrs.append(f'data-demo="{esc(m["demo"])}"')
    out = [f'<div {" ".join(attrs)}>']
    if look.get("art"):
        out.append(f'  <span class="{c}__art" aria-hidden="true"></span>')
    out.append(f'  <button class="{c}__play" type="button" aria-label="{name("play")}" data-play="{name("play")}" data-pause="{name("pause")}" data-again="{name("again")}" hidden>'
               f'{icon("go", c + "__go")}{icon("pause", c + "__pause")}{icon("again", c + "__again")}</button>')
    out.append(f'  <div class="{c}__head">')
    out.append(f'    <p class="{c}__title">{esc(title)}</p>')
    if m.get("meta_on") and m["meta"]:
        out.append(f'    <p class="{c}__meta">{esc(m["meta"])}</p>')
    out.append("  </div>")
    out.append(f'  <audio class="{c}__media" controls preload="none" aria-label="{esc(title)}"{" muted" if m.get("muted") else ""}></audio>')
    out.append(f'  <div class="{c}__controls" role="group" aria-label="{esc(m["group"])}" hidden>')
    out.append(f'    <span class="{c}__time {c}__time--now" aria-hidden="true">{clock(0)}</span>')
    wave = ""
    if look.get("bars"):
        wave = (f'<span class="{c}__wave" aria-hidden="true">'
                + "".join(f'<span class="{c}__bar" style="--_h: {h}"></span>' for h in WAVE[:look["bars"]]) + "</span>")
    out.append(f'    <span class="{c}__scrub">{wave}<input class="{c}__seek" type="range" min="0" max="{d}" step="{5 if d >= 300 else 1}" value="0" '
               f'aria-label="{esc(m["seek"])}" aria-valuetext="{esc(m["seek_now"])}" data-text="{esc(m["seek_text"])}"></span>')
    out.append(f'    <span class="{c}__time {c}__time--left" aria-hidden="true">{MINUS}{clock(d)}</span>')
    if m.get("skip_on"):
        out.append(f'    <button class="{c}__skip" type="button" data-skip="-15" aria-label="{esc(m["back"])}">{icon("back", "", 16)}<span aria-hidden="true">15</span></button>')
        out.append(f'    <button class="{c}__skip" type="button" data-skip="30" aria-label="{esc(m["fwd"])}"><span aria-hidden="true">30</span>{icon("fwd", "", 16)}</button>')
    vol = (f'<input class="{c}__vol" type="range" min="0" max="100" step="5" value="100" aria-label="{esc(m["volume"])}" aria-valuetext="100%">'
           if m.get("volume_on") else "")
    out.append(f'    <span class="{c}__sound"><button class="{c}__mute" type="button" aria-pressed="{"true" if m.get("muted") else "false"}" aria-label="{esc(m["mute"])}">'
               f'{icon("loud", c + "__loud")}{icon("off", c + "__off")}</button>{vol}</span>')
    if m.get("speed_on"):
        opts = "".join(f'<option value="{r}"{" selected" if r == str(m["rate"]) else ""}>{r}×</option>' for r in m["rates"])
        out.append(f'    <label class="{c}__speed"><span class="{c}__sr">{esc(m["speed"])}</span><select class="{c}__rate">{opts}</select></label>')
    out.append("  </div>")
    out.append(f'  <p class="{c}__status" role="status" data-playing="{esc(m["s_playing"])}" data-paused="{esc(m["s_paused"])}" '
               f'data-buffering="{esc(m["s_buffering"])}" data-ended="{esc(m["s_ended"])}"></p>')
    out.append(f'  <div class="{c}__fail" hidden>{icon("alert", c + "__warn")}<p class="{c}__error" id="{uid}-error">{esc(m["error"])}</p>'
               f'<button class="{c}__retry" type="button" aria-describedby="{uid}-error">{esc(m["retry"])}</button></div>')
    if m.get("transcript_on") and m["transcript"]:
        out.append(f'  <details class="{c}__fold"{" open" if m.get("open") else ""}>')
        out.append(f'    <summary class="{c}__toggle">{esc(m["transcript_label"])}{icon("chev", c + "__chev", 16)}</summary>')
        for line in m["transcript"]:
            out.append(f'    <p class="{c}__text">{esc(line)}</p>')
        out.append("  </details>")
    out.append("</div>")
    return "\n".join(out)


def named(html):
    """The player has a title; the <audio> element is named and has no source or autoplay; Play is named with the
    track in all three of its states; every button has a name or text; both ranges are named and the scrubber says
    its value in words; the speed select sits in a label with text; and there is one status line."""
    if not _re.search(r'__title">[^<\s]', html):
        return False
    audio = _re.findall(r"<audio\b[^>]*>", html)
    if len(audio) != 1 or not _re.search(r'aria-label="[^"]+"', audio[0]) or _re.search(r"\s(src|autoplay)\b", audio[0]):
        return False
    play = _re.search(r'<button class="[^"]*__play"[^>]*>', html)
    if not play or any(not _re.search(rf'\s{a}="[^"]*[^"\s:][^"]*"', play.group(0)) for a in ("aria-label", "data-play", "data-pause", "data-again")):
        return False
    for b in _re.findall(r"<button\b[^>]*>.*?</button>", html, flags=_re.S):
        if not _re.search(r'aria-label="[^"]+"', b) and not _re.sub(r"<[^>]+>", "", b).strip():
            return False
    for r in _re.findall(r'<input\b[^>]*type="range"[^>]*>', html):
        if not _re.search(r'aria-label="[^"]+"', r) or not _re.search(r'aria-valuetext="[^"]+"', r):
            return False
    for s in _re.findall(r"<label\b[^>]*>.*?</label>", html, flags=_re.S):
        if "<select" in s and not _re.search(r'__sr">[^<\s]', s):
            return False
    if html.count("<select") != len(_re.findall(r"<label\b[^>]*>(?:(?!</label>).)*<select", html, flags=_re.S)):
        return False
    return html.count('role="status"') == 1


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = ("[hidden]", ":not([controls])", '[data-state="playing"]', '[data-state="buffering"]', '[data-state="ended"]', 'aria-pressed="true"',
                "direction: ltr", "tabular-nums", "::-webkit-slider-thumb", "::-moz-range-thumb", "__fold[open]", ":hover", ":active", "focus-visible",
                "pointer: coarse", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
# data-demo poses a demo: a state and the second it stands at. The pose is a still frame (so every state can be looked
# at, and compared pixel for pixel); a press on any control makes it live.
AT = dict(demo="paused 130")
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="playing", name="Playing", m=dict(demo="playing 130")),
    dict(id="paused", name="Paused", m=AT),
    dict(id="buffering", name="Buffering", m=dict(demo="buffering 130")),
    dict(id="ended", name="Ended", m=dict(demo="ended")),
    dict(id="muted", name="Muted", m=dict(demo="paused 130", muted=True)),
    dict(id="error", name="Error", m=dict(demo="error")),
]
PARITY_STATES = ("default", "paused", "muted", "error")
FORCE_FIRST = ("__play", "__play", "")   # Hover and Focus are drawn on Play alone, not on every control at once

CONTENT = [
    dict(id="long", name="Long text", m=dict(
        title="Quarterly planning review with the product, design and customer support teams: decisions, owners and open questions",
        meta="Recorded 12 May · Operations and planning · 1 hr 2 min", duration=3720, seek_now="0 seconds of 1 hour 2 minutes",
        transcript=["Asha: Before we start, a reminder that this is recorded and the notes go to everyone who couldn't join, including the two teams in other time zones.",
                    "Tom: First item. The export fix ships this afternoon, the billing copy still needs a second reader, and the design review moves to Thursday at ten so support can attend."])),
    dict(id="translated", name="Translated (German)", m=dict(
        lang="de", title="Wöchentliches Stand-up, 12. Mai", meta="Designteam · 18 Min.",
        play="Wiedergabe: {title}", pause="Pausieren: {title}", again="Erneut abspielen: {title}", group="Audiosteuerung",
        seek="Position", seek_text="{now} von {total}", seek_now="0 Sekunden von 18 Minuten",
        back="15 Sekunden zurück", fwd="30 Sekunden vor", mute="Stummschalten", volume="Lautstärke", speed="Wiedergabegeschwindigkeit",
        s_playing="Wiedergabe läuft", s_paused="Pausiert", s_buffering="Wird geladen", s_ended="Beendet",
        error="Diese Audiodatei konnte nicht geladen werden. Prüfen Sie Ihre Verbindung und versuchen Sie es erneut.", retry="Erneut versuchen",
        transcript_label="Transkript",
        transcript=["Asha: Heute zwei Punkte. Das Design-Review wird auf Donnerstag um zehn verschoben.",
                    "Tom: Die Korrektur für den Export geht heute Nachmittag live. Die Abrechnungstexte brauchen noch eine zweite Durchsicht."])),
    dict(id="rtl", name="Right to left (Arabic)", m=dict(
        lang="ar", dir="rtl", title="الاجتماع الأسبوعي، 12 مايو", meta="فريق التصميم · 18 دقيقة",
        play="تشغيل: {title}", pause="إيقاف مؤقت: {title}", again="تشغيل من جديد: {title}", group="عناصر التحكم في الصوت",
        seek="موضع التشغيل", seek_text="{now} من {total}", seek_now="0 ثانية من 18 دقيقة",
        back="رجوع 15 ثانية", fwd="تقديم 30 ثانية", mute="كتم الصوت", volume="مستوى الصوت", speed="سرعة التشغيل",
        s_playing="جارٍ التشغيل", s_paused="متوقف مؤقتًا", s_buffering="جارٍ التحميل", s_ended="انتهى التشغيل",
        error="تعذّر تحميل هذا الملف الصوتي. تحقق من اتصالك وحاول مرة أخرى.", retry="إعادة المحاولة",
        transcript_label="النص المكتوب",
        transcript=["آشا: لدينا موضوعان اليوم. مراجعة التصميم تنتقل إلى يوم الخميس الساعة العاشرة.",
                    "توم: إصلاح التصدير يصدر بعد ظهر اليوم. نصوص الفوترة ما زالت بحاجة إلى مراجعة ثانية."])),
]

CONTROLS = [
    dict(id="set", name="Controls", default="look", options=[
        dict(id="look", name="As the look has them", m={}),
        dict(id="all", name="All", m=dict(skip_on=True, volume_on=True, speed_on=True)),
        dict(id="few", name="Essential", m=dict(skip_on=False, volume_on=False, speed_on=False))]),
]

PARTS = [
    dict(id="meta", name="Details line", on=True, m=dict(meta_on=True), off=dict(meta_on=False)),
    dict(id="transcript", name="Transcript", on=True, m=dict(transcript_on=True), off=dict(transcript_on=False)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Title, Play and scrubber", "what it is and the way to hear it")
WIDTH_LABEL = "Container width"
ANATOMY_DEMO = dict(demo="paused 130")
ANATOMY_BOX = "__controls"
ANATOMY_SIDES = {"__art": "left", "__title": "top", "__meta": "left", "__play": "right", "__time": "left", "__seek": "top", "__skip": "left",
                 "__mute": "top", "__vol": "top", "__rate": "right", "__toggle": "right"}
ANATOMY_PICK = {"__time": 0, "__skip": 0}   # one time and one skip button, not both
JS = dict(file="audio.js", parts=["*"], required=True,
          note="The <audio> element has no src, because the gallery ships no media: add yours. Until then this demo runs on audio.js's own clock (data-duration), and data-demo only poses it in a state: delete it. The custom controls need",
          facts="swaps the browser's audio controls for the look's own: Play and Pause named with the track, a scrubber that says the time in words, Back and Forward, mute, volume and speed, one player at a time, and announcements on state changes only")


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the Controls choice, then state, then the parts switched on.
    The page's render-audio.js composes the same way; tools/check.py compares the two."""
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
    """What render-audio.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG, wave=WAVE, minus=MINUS,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[{k: L[k] for k in ("id", "at", "art", "bars", "m") if k in L} for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
_DE, _AR = CONTENT[1]["m"], CONTENT[2]["m"]
CALL = dict(title="Customer call, 9 May", meta="Support · 6 min", duration=360, seek_now="0 seconds of 6 minutes",
            transcript=["Mira: Thanks for calling. I can see the duplicate charge on the 3rd.", "Caller: That's the one. Can it be refunded to the same card?"])
EDGES = [
    dict(id="native-fallback", title="Without the script", why="If the script is blocked, fails or arrives late, custom buttons that do nothing are worse than no player at all.",
         rule="The markup is a native <audio controls> with the title above it and the transcript below: it plays, seeks and changes volume with the browser's own controls. Play and the custom controls ship with the hidden attribute; audio.js removes controls from the <audio> element and shows them only once it is ready.",
         ms=[dict(nojs=True)]),
    dict(id="no-autoplay", title="Never plays by itself", why="Sound that starts unasked talks over a screen reader, startles people in a quiet room and spends mobile data.",
         rule="There is no autoplay attribute, and audio.js never calls play() without a press. preload=\"none\" means nothing is downloaded until someone presses Play; the length shown before that comes from data-duration.",
         ms=[{}]),
    dict(id="transcript", title="A transcript, always", why="People who are deaf or hard of hearing get nothing from an audio file, and nobody can search, skim or quote one.",
         rule="The words are part of the component: a native <details> under the player, opened with Enter or Space, or a link to a transcript page when it is long. Say who is speaking before each line.",
         ms=[dict(open=True)]),
    dict(id="keyboard", title="Real controls, native keys", why="A player drawn from divs needs every key rebuilt by hand, and one is usually missed.",
         rule="Play, Back, Forward, Mute and Retry are buttons. The scrubber and volume are native range inputs, so the arrow keys, Page Up, Page Down, Home and End already work; speed is a native select. Space on the scrubber also plays and pauses. The script listens for that one key on the scrubber only: nothing is taken from a text field, a select or the page.",
         ms=[AT]),
    dict(id="scrub", title="A scrubber that says where you are", why="A range input reads its value as a bare number, and “130” says nothing about a recording.",
         rule="The scrubber's aria-valuetext is in words, “2 minutes 10 seconds of 18 minutes”, spelled by the browser in the page's language (the nearest lang attribute). Elapsed and remaining time sit beside it in tabular numerals, so the digits don't shift; they are hidden from screen readers because the scrubber already says them.",
         ms=[AT]),
    dict(id="announce", title="Spoken on changes only", why="A live region that follows the clock would read a new time every second, over the recording itself.",
         rule="One role=\"status\" line speaks when the state changes: Playing, Paused, Buffering, Ended, or the error message. The time is never announced, and Buffering is said only when it lasts longer than 400ms.",
         ms=[dict(demo="playing 130")]),
    dict(id="speed", title="Playback speed", why="People listen to speech faster or slower than it was recorded, and a custom menu for five options is a lot to get wrong.",
         rule="Speed is a native <select> with a hidden label, from 0.75× to 2×: it opens the system picker on a phone and works with the arrow keys. The times stay in recording time, so 18 minutes is 18 minutes at any speed.",
         ms=[dict(demo="paused 130", rate="1.5", speed_on=True)]),
    dict(id="long-title", title="Long titles", why="Episode titles run to a sentence, and a title cut with an ellipsis can't be told from the next one in a list.",
         rule="The title and the details line wrap; nothing is truncated. Controls keep their size and move to the next row when the title needs the room. The full title is also in Play's name.",
         ms=[CONTENT[0]["m"]]),
    dict(id="no-src", title="No source in the copied code", why="The gallery can't ship media files or URLs, and a player that looks finished but plays nothing would be pasted as it is.",
         rule="The <audio> element in the code has no src: add yours, or <source> elements. Until then audio.js runs the same interface on its own clock, data-duration seconds long, which is how every demo on this page moves: a gallery demo. With a real source the media element drives everything, and data-duration is only the length shown before the file loads.",
         ms=[{}]),
    dict(id="one-at-a-time", title="One at a time", why="Two recordings playing together are noise, and the one still running is hard to find and stop.",
         rule="Starting a player pauses every other one on the page, and so does any other audio or video element that starts with its sound on. The first one here is shown playing: press Play on the second.",
         ms=[dict(demo="playing 130"), CALL]),
    dict(id="touch-size", title="Touch targets", why="A 24px icon is easy to miss with a thumb, and a 4px track can't be grabbed.",
         rule="Every button is at least 36px, 44px where the pointer is coarse. The scrubber's hit area is the full height of its row, not the thin line it draws: 36px, 44px on touch screens.",
         ms=[AT]),
    dict(id="translation", title="30% longer when translated", why="German names for the controls run long, and a script that writes English into the page breaks the translation.",
         rule="The controls are icons named in aria-label, so only the title, Retry and Transcript can grow, and they wrap. Every word the script uses comes from the markup: data-play, data-pause and data-again on Play, data-text on the scrubber, the status words. Durations are spelled by the browser in the element's lang.",
         ms=[dict(_DE, demo="paused 130")]),
    dict(id="rtl", title="Right-to-left", why="In Arabic and Hebrew the layout mirrors, but time doesn't: a timeline that fills from the right reads as rewinding.",
         rule="The title, Play and the transcript follow the page's direction. The controls group is direction: ltr in every language, as on other media players: the scrubber fills from the left, elapsed time sits on the left and Back points left.",
         ms=[dict(_AR, demo="paused 130")]),
    dict(id="narrow", title="Narrow columns", why="A title, two times, a scrubber and four controls don't fit across a 240px sidebar.",
         rule="The player fills the width it gets and never scrolls sideways: the title wraps, the scrubber keeps at least 56px, and the controls wrap to more rows in the same order.",
         ms=[dict(demo="paused 130", width="narrow")]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours drop fills, so a filled Play, a pressed Mute and the played part of the track all disappear.",
         rule="Buttons get ButtonText borders and a pressed Mute a Highlight one, beside its crossed icon. The track is CanvasText with the played part in Highlight: the scrubber and the waveform opt out of forced colours to keep that difference. Focus rings use Highlight.",
         ms=[dict(demo="paused 130", muted=True)]),
    dict(id="reduced-motion", title="Reduced motion", why="Bars that pulse and a ring that spins are constant motion beside the text someone is reading.",
         rule="Under prefers-reduced-motion the Waveform look's bars stand still while it plays, the buffering ring stops turning and stays a broken ring, and buttons don't move when pressed. The scrubber still advances: that is information, not decoration.",
         ms=[dict(demo="playing 130"), dict(demo="buffering 130")]),
]

SPEC = dict(
    use=["A recording people listen to: a podcast episode, a recorded meeting or call, a voice message, a lesson.",
         "Several recordings in a list, where each row plays in place and only one plays at a time."],
    avoid=[("Sound with pictures", "a video player"),
           ("A short sound for a notification or an action", "no player: play it from the action, with a setting to turn sounds off"),
           ("Music or speech that starts with the page", "nothing: never autoplay; let people start it"),
           ("Words that exist only as audio", "the text itself on the page, with the recording as an extra")],
    anatomy=[("Cover art", "__art", "Optional", "Drawn in CSS and hidden from screen readers; only the Cover card look has one. Swap in your image with an empty alt."),
             ("Play", "__play", "Required", "A button named with the track: “Play: Weekly standup, 12 May”, then Pause, then Play again. Shipped hidden; audio.js shows it."),
             ("Title", "__title", "Required", "What the recording is, as text. It is also the name of the <audio> element."),
             ("Details", "__meta", "Optional", "Who it is from and how long it is."),
             ("Elapsed and remaining", "__time", "Required", "Tabular numerals, hidden from screen readers: the scrubber says them in words."),
             ("Scrubber", "__seek", "Required", "A native range input with aria-valuetext in words. In the Waveform and Voice bubble looks it lies over decorative bars."),
             ("Back and Forward", "__skip", "Optional", "Back 15 seconds and Forward 30 seconds, each a named button."),
             ("Mute", "__mute", "Required", "A toggle button (aria-pressed) whose icon changes shape."),
             ("Volume", "__vol", "Optional", "A native range input, 0 to 100%."),
             ("Speed", "__rate", "Optional", "A native select with a hidden label, 0.75× to 2×."),
             ("Transcript", "__toggle", "Optional", "The <summary> of a native <details> holding the words; a link to a transcript page works too.")],
    keys=[("Tab / Shift+Tab", "Moves through Play, the scrubber, Back, Forward, Mute, volume, speed and Transcript, in the order they are drawn."),
          ("Enter or Space", "Presses the focused button: Play or Pause, Back, Forward, Mute, Retry. On Transcript it opens and closes the words."),
          ("Space", "On the scrubber: plays or pauses, so there is no need to Tab back to Play."),
          ("← → ↑ ↓", "On the scrubber: 5 seconds back or forward (1 second in recordings under 5 minutes). On volume: 5% down or up. On speed: the next speed."),
          ("Page Up / Page Down", "On the scrubber: a larger step, as the browser sets it."),
          ("Home / End", "On the scrubber: the start or the end of the recording.")],
    sr=[("Play", "“Play: Weekly standup, 12 May, button.” While it plays: “Pause: Weekly standup, 12 May, button.” At the end: “Play again: …”."),
        ("A state change", "Politely, once: “Playing”, “Paused”, “Buffering” or “Ended”. The time is never read out."),
        ("Scrubber", "“Seek, slider, 2 minutes 10 seconds of 18 minutes.”"),
        ("Mute", "“Mute, toggle button, not pressed.” After a press: “pressed”."),
        ("Speed", "“Playback speed, 1×”, as a pop-up button or combo box."),
        ("Error", "“This audio couldn't be loaded. Check your connection and try again.” Focus moves to Retry when it was on one of the controls."),
        ("Without the script", "The browser's own audio controls, named with the title, then the transcript.")],
    responsive=[("Width", "Each look has its own width, from 380 to 640px, and never exceeds its container."),
                ("Wrapping", "The title wraps and the controls wrap to more rows in the same order; the scrubber keeps at least 56px."),
                ("Touch", "Buttons are 36px, 44px where the pointer is coarse; the scrubber's hit area is its full row."),
                ("Zoom 200%", "Text reflows and the player grows; nothing is clipped."),
                ("Before loading", "preload=\"none\": nothing is fetched until Play. The length shown comes from data-duration."),
                ("High contrast", "System colours for borders, the track and the played part; state is always a shape or a word as well.")],
    dos=[(dict(transcript_on=False), "Don't publish a recording without its words.",
          dict(open=True), "Do put the transcript under the player, or link to it."),
         (dict(title="recording_final_v3.mp3", meta_on=False), "Don't name the player with a file name.",
          {}, "Do use the title people know it by: Play carries it too."),
         (dict(demo="playing 4"), "Don't start playing when the page loads.",
          {}, "Do wait for a press on Play.")],
)
