"""Audio players, covered end to end. The anatomy, the six looks, every state and the edge cases live in
styles/_audio_model.py; tools/build.py renders them into the complete component page. STYLES keeps the default of each
look (for counts and styles.css) plus the one-job patterns below, which are built from the same anatomy (so audio.js
finds the same parts) with their own surroundings, and copied as they are.

The markup alone is a native <audio controls> with its title and transcript. audio.js swaps the browser's controls
for the look's own: Play named with the track, a scrubber that says the time in words, Back and Forward, mute, volume,
speed, one player at a time, and announcements on state changes only.

The copied code has no src (the gallery ships no media and no URLs) and no demo attribute. What the gallery draws
(show) adds data-demo, which poses a player part-way through; audio.js reads it only while the <audio> element has no
source, and then runs on its own clock, data-duration seconds long."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_audio_model", _P(__file__).with_name("_audio_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    roomy=True,  # the page shows two styles to a row: these are wider than a tile
    slug="audio",
    name="Audio players",
    short="Audio",
    prefix="aud",
    blurb="Players for a recording: a native audio element first, then named controls, a scrubber that says the time in words, a transcript, and one playing at a time.",
    families=MODEL.FAMILIES + ["Pattern"],
)

_ON = [p["id"] for p in MODEL.PARTS if p.get("on")]
_AT = "paused 130"   # what the gallery draws: 2:10 into 18 minutes, so the played part and both times can be seen
LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "audio", "player", "podcast"],
         html=MODEL.render(L, MODEL.compose(None, None, _ON), L["id"]),
         show=MODEL.render(L, {**MODEL.compose(None, None, _ON), "demo": _AT}, L["id"]),
         css=MODEL.look_css(L), note=L["note"], look=True, wide=True)
    for L in MODEL.LOOKS
]

_HIDE = MODEL._HIDE
_NO_SRC = " The audio element has no src: add yours. Until then audio.js runs it on a demo clock."


def _player(L, m, demo="", tag="div", uid="player"):
    """One pattern's player: the model's anatomy under the pattern's own block, as copied (html) and as drawn (show)."""
    out = []
    for d in ("", demo):
        h = MODEL.render(L, {**m, "demo": d}, uid)
        if tag != "div":
            h = f"<{tag}" + h[len("<div"):-len("</div>")] + f"</{tag}>"
        out.append(h)
    return out


def _inside(html, pad="  "):
    return "\n".join(pad + line for line in html.splitlines())


# ---------------------------------------------------------------- Podcast episode with transcript
_EP = dict(id="episode",
           root=("--_w: 560px; --_ps: 48px; --_pbg: var(--accent, #2f62e8); --_pfg: var(--on-accent, #ffffff); "
                 "padding: calc(20px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 16px; background: var(--_bg);"),
           rules=[
               ".{c}__play { order: 1; } .{c}__media, .{c}__controls, .{c}__fail, .{c}__fold { order: 2; }",
               ".{c}__meta { order: -1; font-size: 12px; font-weight: 600; letter-spacing: .04em; text-transform: uppercase; }",
               ".{c}__fold { padding-block-start: calc(8px * var(--_k)); border-block-start: 1px solid var(--line, #e5e7eb); }",
               ".{c}__lines { display: grid; gap: calc(4px * var(--_k)); margin: calc(4px * var(--_k)) 0 0; padding: 0; list-style: none; }",
               ".{c}__line { display: flex; align-items: flex-start; gap: calc(12px * var(--_k)); }",
               ".{c}__stamp { flex: none; box-sizing: border-box; min-width: 52px; height: 36px; margin: 0; padding: 0 8px; border: 1px solid var(--_rail); border-radius: 8px; background: transparent; "
               "color: inherit; font: inherit; font-size: 12px; font-weight: 600; font-variant-numeric: tabular-nums; cursor: pointer; transition: background-color .15s; }",
               ".{c}__stamp:hover { background: color-mix(in srgb, var(--_fg) 12%, transparent); }",
               ".{c}__stamp:focus-visible { outline: 2px solid var(--_ring); outline-offset: 2px; }",
               # the line being spoken: a filled stamp and bold words, not a colour alone
               '.{c}__stamp[aria-current="true"] { border-color: var(--_fg); background: var(--_fg); color: var(--_bg); } .{c}__stamp[aria-current="true"] + .{c}__said { font-weight: 600; }',
               ".{c}__said { flex: 1 1 0; min-width: 0; margin: 0; padding-block: 8px; overflow-wrap: anywhere; } .{c}__who { font-weight: 600; }",
               "@media (pointer: coarse) { .{c}__stamp { min-height: 44px; } }",
               "@media (prefers-reduced-motion: reduce) { .{c}__stamp { transition: none; } }",
               '@media (forced-colors: active) { .{c}__stamp { border: 1px solid ButtonText; } .{c}__stamp[aria-current="true"] { border: 3px solid Highlight; } }'])
_EP_LINES = [(0, "0:00", "0 seconds", "Asha", "Welcome back. Today: why a good name saves more support tickets than a good tooltip."),
             (42, "0:42", "42 seconds", "Tom", "We renamed “Workspaces” twice last year. Both times search traffic to the help page doubled."),
             (130, "2:10", "2 minutes 10 seconds", "Asha", "The test we use now: can someone who has never seen the product say what it does?"),
             (245, "4:05", "4 minutes 5 seconds", "Tom", "And if two teams call it different things, the interface has to pick one and stick to it.")]


def _episode(c="aud-episode"):
    lines = "\n".join(
        f'      <li class="{c}__line"><button class="{c}__stamp" type="button" data-seek="{t}" aria-label="Play from {words}">{clock}</button>'
        f'<p class="{c}__said"><span class="{c}__who">{who}:</span> {text}</p></li>'
        for t, clock, words, who, text in _EP_LINES)
    fold = (f'  <details class="{c}__fold" open>\n'
            f'    <summary class="{c}__toggle">Transcript{MODEL.icon("chev", c + "__chev", 16)}</summary>\n'
            f'    <ol class="{c}__lines">\n{lines}\n    </ol>\n'
            f'  </details>\n</div>')
    m = dict(title="Naming things so people can find them", meta="Field notes · Episode 12 · 18 min", transcript_on=False, volume_on=False)
    return [h[:-len("</div>")] + fold for h in _player(_EP, m, _AT, uid="episode")]


# ---------------------------------------------------------------- Voice message in a chat thread
_VO = dict(id="voice", at="__player", bars=30, m=dict(skip_on=False, volume_on=False, speed_on=True),
           root=("--_bg: var(--bg-2, #f4f5f7); --_w: 340px; --_ps: 40px; --_pbg: var(--accent, #2f62e8); --_pfg: var(--on-accent, #ffffff); --_tw: 3px; --_tt: 36px; --_tc: 2px; "
                 "padding: calc(10px * var(--_k)) calc(14px * var(--_k)); border-radius: 18px; border-start-start-radius: 6px; background: var(--_bg);"),
           rules=MODEL.WAVEFORM + [
               ".{c} { --_k: var(--density, 1); position: relative; display: grid; grid-template-columns: minmax(0, 1fr); justify-items: start; gap: calc(6px * var(--_k)); width: 420px; max-width: 100%; color: var(--fg, #111318); font-size: 14px; line-height: 20px; text-align: start; }",
               ".{c}__sent { justify-self: end; max-width: 80%; margin: 0; padding: calc(8px * var(--_k)) calc(14px * var(--_k)); border-radius: 18px; border-end-end-radius: 6px; "
               "background: var(--accent, #2f62e8); color: var(--on-accent, #ffffff); overflow-wrap: anywhere; }",
               ".{c}__from { margin: calc(6px * var(--_k)) 0 0; color: var(--muted, #666e7b); font-size: 12px; line-height: 16px; }",
               f".{{c}}__head {{ {_HIDE} }} .{{c}}__controls {{ flex: 1 1 100px; }}"])


def _voice(c="aud-voice"):
    m = dict(title="Voice message from Mira, 09:41", meta_on=False, duration=42, seek_now="0 seconds of 42 seconds",
             transcript=["I've found the export bug. It only happens when the date range crosses a month end, so the fix is small. I'll have it ready before the review."])
    return [f'<div class="{c}">\n'
            f'  <p class="{c}__sent"><span class="{c}__sr">You: </span>Any luck with the export bug?</p>\n'
            f'  <p class="{c}__from">Mira Okafor · 09:41</p>\n'
            f'{_inside(h)}\n</div>' for h in _player(_VO, m, "paused 14", uid="voice")]


# ---------------------------------------------------------------- Track list
_TR = dict(id="tracks", at="__row", m=dict(skip_on=False, volume_on=False, speed_on=False),
           root="--_w: 100%; --_ps: 36px; --_pbg: transparent; --_pfg: var(--_fg); padding: calc(10px * var(--_k)) calc(14px * var(--_k));",
           rules=[
               ".{c} { --_k: var(--density, 1); box-sizing: border-box; width: 560px; max-width: 100%; margin: 0; padding: 0; border: 1px solid var(--line, #e5e7eb); border-radius: 14px; background: var(--bg, #ffffff); list-style: none; overflow: hidden; }",
               ".{r} + .{r} { border-block-start: 1px solid var(--line, #e5e7eb); }",
               # the row in use: a tint, and the pause icon and scrubber that only it shows
               ".{r}[data-state] { background: var(--bg-2, #f4f5f7); --_bg: var(--bg-2, #f4f5f7); }",
               ".{c}__play { border: 1.5px solid var(--_rail); } .{c}__title { font-size: 14px; line-height: 20px; }",
               ".{c}__controls { flex: 0 1 auto; } .{r}[data-state] .{c}__controls { flex: 1 1 100%; } .{r}:not([data-state]) .{c}__controls > :not(.{c}__time--left) { display: none; }",
               ".{c}__fold { flex: 0 1 auto; } .{c}__fold[open] { flex-basis: 100%; }"])
_TR_ROWS = [dict(title="Onboarding call: Fernhill Logistics", meta="Mira Okafor · 9 May", duration=1452, seek_now="0 seconds of 24 minutes 12 seconds",
                 transcript=["Mira: Thanks for making time. Let's start with how your team plans a delivery week today."]),
            dict(title="Renewal check-in: Copperline", meta="Tom Reyes · 8 May", duration=726, seek_now="0 seconds of 12 minutes 6 seconds",
                 transcript=["Tom: Before the renewal, I'd like to hear what has and hasn't worked since January."]),
            dict(title="Support call: duplicate charge", meta="Asha Verma · 6 May", duration=360, seek_now="0 seconds of 6 minutes",
                 transcript=["Asha: I can see the second charge on the 3rd. I'll refund it to the same card today."])]


def _tracks(c="aud-tracks"):
    rows = [_player(_TR, r, "playing 318" if i == 1 else "", tag="li", uid=f"track-{i + 1}") for i, r in enumerate(_TR_ROWS)]
    return [f'<ol class="{c}" aria-label="Recorded calls">\n' + "\n".join(_inside(r[k]) for r in rows) + "\n</ol>" for k in (0, 1)]


# ---------------------------------------------------------------- Sticky mini player
_MI = dict(id="mini", at="__bar", m=dict(skip_on=True, volume_on=False, speed_on=False),
           root=("--_bg: var(--fg, #111318); --_fg: var(--bg, #ffffff); --_mut: color-mix(in srgb, var(--bg, #ffffff) 80%, var(--fg, #111318)); --_on: var(--bg, #ffffff); "
                 "--_rail: color-mix(in srgb, var(--bg, #ffffff) 50%, var(--fg, #111318)); --_ring: var(--bg, #ffffff); --_w: 100%; --_ps: 40px; "
                 "position: sticky; inset-block-end: calc(12px * var(--_k)); margin-block: calc(16px * var(--_k)) calc(12px * var(--_k)); padding-block: calc(8px * var(--_k)); padding-inline: calc(8px * var(--_k)) calc(14px * var(--_k)); "
                 "border-radius: 16px; background: var(--_bg);"),
           rules=[
               ".{c} { --_k: var(--density, 1); position: relative; box-sizing: border-box; width: 560px; max-width: 100%; max-height: 320px; overflow-y: auto; padding: calc(20px * var(--_k)) calc(20px * var(--_k)) 0; "
               "border: 1px solid var(--line, #e5e7eb); border-radius: 14px; background: var(--bg, #ffffff); color: var(--fg, #111318); font-size: 14px; line-height: 22px; text-align: start; }",
               ".{c}:focus-visible { outline: 2px solid var(--accent, #2f62e8); outline-offset: 2px; }",
               ".{c}__h { margin: 0 0 calc(8px * var(--_k)); font-size: 18px; font-weight: 600; line-height: 26px; } .{c}__p { margin: 0 0 calc(12px * var(--_k)); overflow-wrap: anywhere; }",
               ".{c}__head { flex: 1 1 120px; } .{c}__title { font-size: 13px; line-height: 18px; } .{c}__controls { flex: 4 1 260px; }"])


def _mini(c="aud-mini"):
    m = dict(title="Listen: What changed in May", meta_on=False, transcript_on=False, duration=252, seek_now="0 seconds of 4 minutes 12 seconds")
    return [f'<div class="{c}" tabindex="0" role="region" aria-label="Article with a player that stays at the bottom">\n'
            f'  <p class="{c}__h">What changed in May</p>\n'
            f'  <p class="{c}__p">Exports now finish in the background. Start one, carry on working, and the file is waiting in Downloads when it is ready.</p>\n'
            f'  <p class="{c}__p">Billing pages load the last twelve months by default, and the date filter remembers what you chose last time.</p>\n'
            f'  <p class="{c}__p">Shared views can be pinned for a whole team. Anyone with edit access can pin one; everyone else sees it at the top of their list.</p>\n'
            f'  <p class="{c}__p">Search matches on customer reference numbers as well as names, so a number copied from an email finds the account.</p>\n'
            f'{_inside(h)}\n</div>' for h in _player(_MI, m, "paused 48", uid="mini")]


def _pattern(pid, name, tags, pair, look, note):
    return dict(id=pid, name=name, family="Pattern", tags=tags, html=pair[0], show=pair[1], css=MODEL.look_css(look), note=note, wide=True)


PATTERNS = [
    _pattern("episode", "Podcast episode with transcript", ["podcast", "episode", "transcript", "timestamps"], _episode(), _EP,
             "An episode with its words underneath, split at the points where the speaker changes. Each timestamp is a button that plays from there, and the line being spoken is marked with a filled stamp and bold text. "
             "Without the script the timestamps do nothing, so render them as plain text on the server and let audio.js be the upgrade." + _NO_SRC),
    _pattern("voice", "Voice message in a chat thread", ["voice", "message", "chat", "waveform"], _voice(), _VO,
             "A received voice message under the sender's name: a neutral bubble, a waveform to scrub, both times, mute, speed and the words in a transcript. "
             "The visible title is the sender line; the player's own title is kept for screen readers and for Play's name." + _NO_SRC),
    _pattern("tracks", "Track list", ["list", "tracks", "recordings", "rows"], _tracks(), _TR,
             "A list of recordings where each row is its own player. Idle rows show Play, the title and the length; the row in use opens its scrubber and is tinted. "
             "Starting one row pauses the row that was playing." + _NO_SRC),
    _pattern("mini", "Sticky mini player", ["sticky", "mini", "article", "read aloud"], _mini(), _MI,
             "An article read aloud: the player stays at the bottom of the scrolling area while you read, with Play, Back, Forward, the scrubber and mute. The article is the transcript, so there is no separate one. "
             "On a real page, leave padding at the end as tall as the bar so it never covers the last lines." + _NO_SRC),
]

STYLES = LOOK_STYLES + PATTERNS
import importlib.util as _ru
from pathlib import Path as _RP
_rs = _ru.spec_from_file_location("_retired", _RP(__file__).with_name("_retired.py"))
_retired = _ru.module_from_spec(_rs)
_rs.loader.exec_module(_retired)
STYLES = _retired.keep(COMPONENT["slug"], STYLES, globals().get("MODEL"), COMPONENT)
