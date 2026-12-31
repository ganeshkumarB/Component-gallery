"""Backgrounds: page grounds to copy, not components. The first set is mesh gradients, each with its own kind of motion.

Every look is plain CSS on one wrapper, `.mesh mesh--<id>`, with empty `.mesh__l` layers first and your content after them.
Redrawn in 0.69.0: each look is a finished picture with its own palette (a ground, --m1 to --m4 and an ink that reads on
all of it), folds with one crisp edge, and a fine film grain. Set --m1 to --m4 on the wrapper to recolour one.
Rules every look keeps:
  - the layers move by transform (or one filter on one layer); nothing animates a blur
  - `prefers-reduced-motion` stops the motion; `data-paused` on the wrapper pauses it (WCAG 2.2.2: motion over 5 s needs a pause)
  - `--mesh-speed` scales every duration (1 is the drawn speed); `--mesh-grain` is the strength of the grain (0 is none)
  - no picture files: the grain is a few bytes of SVG inside the CSS, so it works as copied
  - the ink keeps 4.5:1 on what passes behind the middle of the box; no look follows the page's light or dark theme
"""
import json

GRAIN = ("url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='200' height='200'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' "
         "baseFrequency='.85' numOctaves='2' stitchTiles='stitch'/%3E%3CfeColorMatrix values='1.8 0 0 0 -.4 1.8 0 0 0 -.4 1.8 0 0 0 -.4 0 0 0 0 1'/%3E%3C/filter%3E"
         "%3Crect width='200' height='200' filter='url(%23n)'/%3E%3C/svg%3E\")")

# Copied with every look.
BASE_CSS = f""".mesh {{ --mesh-speed: 1; --mesh-grain: .22; position: relative; isolation: isolate; overflow: hidden; }}
.mesh__l {{ position: absolute; z-index: -1; pointer-events: none; }}
.mesh::after {{ content: ""; position: absolute; z-index: -1; inset: 0; pointer-events: none; opacity: var(--mesh-grain); mix-blend-mode: overlay; background: {GRAIN} 0 0 / 200px; }}
.mesh[data-paused] .mesh__l {{ animation-play-state: paused; }}
@media (prefers-reduced-motion: reduce) {{ .mesh .mesh__l {{ animation: none; transition: none; }} }}"""

# a glow with no visible centre, and a fold: bright along one crisp rim, fading inwards
GLOW = ("border-radius: 50%; background: radial-gradient(closest-side, var(--c), color-mix(in oklab, var(--c) 72%, transparent) 34%, "
        "color-mix(in oklab, var(--c) 26%, transparent) 68%, transparent);")
FOLD = ("border-radius: 50%; background: radial-gradient(closest-side, transparent 22%, color-mix(in oklab, var(--c) 40%, transparent) 62%, "
        "var(--c) 93%, transparent 99.5%);")


# a quiet patch behind the middle, last of the layers, so the ink keeps its contrast whatever passes
def _calm(c, k=88):
    return f"inset: -8% -14%; width: auto; height: auto; aspect-ratio: auto; border-radius: 50%; background: radial-gradient(closest-side, color-mix(in oklab, {c} {k}%, transparent) 30%, color-mix(in oklab, {c} {k * 2 // 3}%, transparent) 62%, transparent); -webkit-mask: none; mask: none; filter: none; animation: none;"


def _d(s):
    return f"calc({s}s / var(--mesh-speed))"


LOOKS = [
    dict(id="drift", name="Drift", layers=5, tags="cream pink orange peach poster grain calm light warm",
         blurb="Pink and tangerine folds wander over cream, like a printed poster.",
         css=f""".mesh--drift {{ --m1: #ff7fb2; --m2: #ff5a36; --m3: #ffb45c; --m4: #fff3df; background: #fbeeda; color: #2a0f12; }}
.mesh--drift .mesh__l {{ width: 90%; aspect-ratio: 1; {GLOW} animation: mesh-drift {_d(19)} ease-in-out infinite alternate; }}
.mesh--drift .mesh__l:nth-child(1) {{ --c: var(--m3); right: -30%; top: -75%; --x: -22%; --y: 14%; }}
.mesh--drift .mesh__l:nth-child(2) {{ --c: var(--m1); width: 105%; left: 12%; top: -12%; --x: -16%; --y: -12%; animation-duration: {_d(25)}; }}
.mesh--drift .mesh__l:nth-child(3) {{ --c: var(--m2); width: 100%; left: -55%; bottom: -80%; --x: 18%; --y: -8%; animation-duration: {_d(29)}; }}
.mesh--drift .mesh__l:nth-child(4) {{ --c: var(--m4); width: 120%; left: -30%; top: -118%; {FOLD} --x: 14%; --y: 10%; animation-duration: {_d(23)}; }}
.mesh--drift .mesh__l:nth-child(5) {{ --c: var(--m2); width: 70%; right: -40%; bottom: -60%; --x: -14%; --y: 10%; animation-duration: {_d(21)}; }}
@keyframes mesh-drift {{ to {{ transform: translate(var(--x), var(--y)) rotate(14deg) scale(1.08); }} }}"""),
    dict(id="orbit", name="Orbit", layers=4, tags="navy blue mint green deep dark circle rotate loop", dark=True,
         blurb="Pale blue and mint lobes circle through deep navy.",
         css=f""".mesh--orbit {{ --m1: #1740d6; --m2: #7fb8ff; --m3: #35d39a; --m4: #04073a; background: #04073a; color: #f4f7ff; }}
.mesh--orbit .mesh__l {{ width: 86%; aspect-ratio: 1; {GLOW} animation: mesh-orbit {_d(38)} linear infinite; }}
.mesh--orbit .mesh__l:nth-child(1) {{ --c: var(--m1); width: 130%; left: -35%; top: -50%; transform-origin: 60% 56%; }}
.mesh--orbit .mesh__l:nth-child(2) {{ --c: var(--m2); left: -48%; bottom: -92%; transform-origin: 114% 22%; {FOLD} animation-duration: {_d(46)}; }}
.mesh--orbit .mesh__l:nth-child(3) {{ --c: var(--m3); width: 74%; right: -34%; top: -66%; transform-origin: 20% 101%; animation-direction: reverse; animation-duration: {_d(54)}; }}
.mesh--orbit .mesh__l:nth-child(4) {{ {_calm("#0a1467", 92)} }}
@keyframes mesh-orbit {{ to {{ transform: rotate(360deg); }} }}"""),
    dict(id="breathe", name="Breathe", layers=4, tags="ember orange black glow dark warm pulse grain", dark=True,
         blurb="An ember glows and fades behind the edge of a black ground.",
         css=f""".mesh--breathe {{ --m1: #ff5a1f; --m2: #ffb36b; --m3: #a3200d; --m4: #ffe9d2; --mesh-grain: .32; background: #0a0504; color: #fff4ec; }}
.mesh--breathe .mesh__l {{ aspect-ratio: 1; {GLOW} animation: mesh-breathe {_d(9)} ease-in-out infinite alternate; }}
.mesh--breathe .mesh__l:nth-child(1) {{ --c: var(--m3); width: 150%; right: -75%; top: -105%; }}
.mesh--breathe .mesh__l:nth-child(2) {{ --c: var(--m1); width: 108%; right: -58%; top: -98%; animation-delay: {_d(-2)}; }}
.mesh--breathe .mesh__l:nth-child(3) {{ --c: var(--m2); width: 70%; right: -44%; top: -78%; animation-delay: {_d(-4)}; }}
.mesh--breathe .mesh__l:nth-child(4) {{ --c: var(--m4); width: 40%; right: -26%; top: -50%; animation-delay: {_d(-5)}; }}
@keyframes mesh-breathe {{ from {{ transform: scale(.86); opacity: .7; }} to {{ transform: scale(1.1); opacity: 1; }} }}"""),
    dict(id="hue", name="Hue shift", layers=1, tags="colour cycle aqua lime sky bright light fresh",
         blurb="Nothing moves: the colours turn from aqua through lime to gold and back.",
         css=f""".mesh--hue {{ --m1: #2fd6ff; --m2: #7df0c4; --m3: #ffe27a; --m4: #46a8ff; background: #a9f0ea; color: #062329; }}
.mesh--hue .mesh__l {{ inset: 0; background:
    radial-gradient(75% 60% at 50% 48%, rgb(255 255 255 / .62), transparent),
    radial-gradient(60% 90% at 4% 0%, var(--m4), transparent),
    radial-gradient(58% 80% at 100% 4%, var(--m3), transparent),
    radial-gradient(70% 90% at 96% 104%, var(--m1), transparent),
    radial-gradient(70% 80% at 8% 108%, var(--m2), transparent), #bdf3ea;
  animation: mesh-hue {_d(14)} ease-in-out infinite alternate; }}
@keyframes mesh-hue {{ to {{ filter: hue-rotate(-105deg); }} }}"""),
    dict(id="aurora", name="Aurora", layers=6, tags="dark night curtain northern lights green teal", dark=True,
         blurb="Green curtains with a bright lower hem sway over a night sky.",
         css=f""".mesh--aurora {{ --m1: #2ef2a0; --m2: #12b5c9; --m3: #c8ff8a; --m4: #0b4a6b; background: linear-gradient(#020713, #04202c 70%, #06353a) #04202c; color: #f1fff9; }}
.mesh--aurora .mesh__l {{ top: -46%; width: 34%; height: 120%; transform-origin: 50% 0; background: linear-gradient(transparent 10%, color-mix(in oklab, var(--c) 28%, transparent) 55%, color-mix(in oklab, var(--c) 78%, transparent) 90%, transparent);
  -webkit-mask: linear-gradient(90deg, transparent, #000 30%, rgb(0 0 0 / .35) 48%, #000 66%, transparent); mask: linear-gradient(90deg, transparent, #000 30%, rgb(0 0 0 / .35) 48%, #000 66%, transparent); animation: mesh-aurora {_d(13)} ease-in-out infinite alternate; }}
.mesh--aurora .mesh__l:nth-child(1) {{ --c: var(--m4); left: -8%; width: 60%; height: 150%; }}
.mesh--aurora .mesh__l:nth-child(2) {{ --c: var(--m2); left: 52%; width: 56%; height: 138%; animation-duration: {_d(17)}; animation-delay: {_d(-6)}; }}
.mesh--aurora .mesh__l:nth-child(3) {{ --c: var(--m1); left: 0; animation-duration: {_d(15)}; animation-delay: {_d(-3)}; }}
.mesh--aurora .mesh__l:nth-child(4) {{ --c: var(--m1); left: 34%; height: 98%; animation-duration: {_d(19)}; animation-delay: {_d(-9)}; }}
.mesh--aurora .mesh__l:nth-child(5) {{ --c: var(--m3); left: 66%; width: 26%; height: 106%; animation-duration: {_d(12)}; animation-delay: {_d(-4)}; }}
.mesh--aurora .mesh__l:nth-child(6) {{ {_calm("#03222b", 84)} }}
@keyframes mesh-aurora {{ from {{ transform: translateX(-14%) skewX(-16deg) scaleY(.94); }} to {{ transform: translateX(16%) skewX(12deg) scaleY(1.06); }} }}"""),
    dict(id="flow", name="Flow", layers=4, tags="silk pleats folds stream coral amber rose slide",
         blurb="Silk pleats in coral, rose and gold slide past without a seam.",
         css=f""".mesh--flow {{ --m1: #ff6242; --m2: #ff93ad; --m3: #ffbe5c; --m4: #fff1de; background: linear-gradient(100deg, #ffd9b8, #ffc1b8) #ffd0b8; color: #300b0b; }}
.mesh--flow .mesh__l {{ left: 0; top: -45%; width: 400%; height: 190%; rotate: -8deg; animation: mesh-flow {_d(36)} linear infinite; background: radial-gradient(closest-side, transparent 8%, color-mix(in oklab, var(--c) 34%, transparent) 52%, var(--c) 94%, transparent 99.4%) 0 0 / var(--p) 100% repeat-x; }}
.mesh--flow .mesh__l:nth-child(1) {{ --c: var(--m1); --p: 25%; }}
.mesh--flow .mesh__l:nth-child(2) {{ --c: var(--m3); --p: 20%; top: -80%; animation-duration: {_d(47)}; }}
.mesh--flow .mesh__l:nth-child(3) {{ --c: var(--m2); --p: 28%; top: -20%; animation-duration: {_d(30)}; }}
.mesh--flow .mesh__l:nth-child(4) {{ --c: var(--m4); --p: 32%; top: -60%; animation-duration: {_d(58)}; }}
@keyframes mesh-flow {{ to {{ transform: translateX(calc(var(--p) * -1)); }} }}"""),
    dict(id="conic", name="Conic spin", layers=4, tags="halo ring light blue dark rotate sweep neon", dark=True,
         blurb="A ring of light turns around your text, brightest where it leads.",
         css=f""".mesh--conic {{ --m1: #8fd4ff; --m2: #1d6dff; --m3: #0a2a7a; --m4: #ffffff; background: radial-gradient(80% 90% at 50% 50%, #061334, #02040d) #040d26; color: #f2f8ff; }}
.mesh--conic .mesh__l {{ left: 50%; top: 50%; width: 92%; aspect-ratio: 1; translate: -50% -50%; border-radius: 50%; background: conic-gradient(var(--m4), var(--m1) 5%, var(--m2) 18%, var(--m3) 42%, transparent 60%, var(--m3) 72%, var(--m2) 90%, var(--m1) 97%, var(--m4)); animation: mesh-conic {_d(16)} linear infinite; }}
.mesh--conic .mesh__l:nth-child(1) {{ width: 128%; opacity: .75; -webkit-mask: radial-gradient(closest-side, transparent 40%, #000 66%, transparent); mask: radial-gradient(closest-side, transparent 40%, #000 66%, transparent); }}
.mesh--conic .mesh__l:nth-child(2) {{ -webkit-mask: radial-gradient(closest-side, transparent 85%, rgb(0 0 0 / .5) 93%, #000 94.8%, #000 95.6%, transparent 97%); mask: radial-gradient(closest-side, transparent 85%, rgb(0 0 0 / .5) 93%, #000 94.8%, #000 95.6%, transparent 97%); }}
.mesh--conic .mesh__l:nth-child(3) {{ width: 76%; opacity: .4; animation-direction: reverse; animation-duration: {_d(27)}; -webkit-mask: radial-gradient(closest-side, transparent 60%, rgb(0 0 0 / .5) 94%, transparent 98%); mask: radial-gradient(closest-side, transparent 60%, rgb(0 0 0 / .5) 94%, transparent 98%); }}
.mesh--conic .mesh__l:nth-child(4) {{ width: 86%; background: radial-gradient(closest-side, #040d26 72%, rgb(4 13 38 / .7) 88%, transparent); animation: none; }}
@keyframes mesh-conic {{ to {{ transform: rotate(360deg); }} }}"""),
    dict(id="lava", name="Lava", layers=5, tags="lamp rise melt red orange hot dark", dark=True,
         blurb="Molten shapes with a hot rim swell up through deep red and sink again.",
         css=f""".mesh--lava {{ --m1: #ff4a1c; --m2: #ff9a3d; --m3: #d11a3f; --m4: #5a0716; background: linear-gradient(#1f0209, #4a0612 60%, #8f1712) #4a0612; color: #fff3ea; }}
.mesh--lava .mesh__l {{ bottom: -70%; width: 62%; aspect-ratio: 1; border-radius: 46% 54% 52% 48%; background: radial-gradient(circle at 50% 30%, #2a030c 12%, color-mix(in oklab, var(--c) 48%, #2a030c) 48%, var(--c) 66%, color-mix(in oklab, var(--c) 40%, var(--m2)) 71%); filter: blur(9px);
  animation: mesh-lava {_d(22)} ease-in-out infinite alternate; }}
.mesh--lava .mesh__l:nth-child(1) {{ --c: var(--m3); left: 20%; bottom: -38%; width: 70%; --y: -18%; animation-duration: {_d(31)}; }}
.mesh--lava .mesh__l:nth-child(2) {{ --c: var(--m1); left: -26%; --y: -52%; animation-delay: {_d(-9)}; }}
.mesh--lava .mesh__l:nth-child(3) {{ --c: var(--m1); left: 66%; width: 54%; --y: -66%; animation-duration: {_d(26)}; animation-delay: {_d(-4)}; }}
.mesh--lava .mesh__l:nth-child(4) {{ --c: var(--m2); left: 22%; width: 34%; bottom: -46%; --y: -34%; animation-duration: {_d(17)}; animation-delay: {_d(-13)}; }}
.mesh--lava .mesh__l:nth-child(5) {{ {_calm("#35040e", 78)} }}
@keyframes mesh-lava {{ from {{ transform: translateY(0) scale(1.08, .94) rotate(-14deg); }} to {{ transform: translateY(var(--y)) scale(.94, 1.08) rotate(16deg); }} }}"""),
    dict(id="morph", name="Morph", layers=3, tags="shape petal organic cobalt ice blue white light clean",
         blurb="A cobalt petal changes outline as it turns on ice white. One a page: its outline is repainted each frame.",
         css=f""".mesh--morph {{ --m1: #0f3df2; --m2: #3fa2ff; --m3: #a9dcff; --m4: #ffffff; background: linear-gradient(160deg, #ffffff, #e3f1ff) #eef6ff; color: #06123d; }}
.mesh--morph .mesh__l {{ width: 96%; aspect-ratio: 1; animation: mesh-morph {_d(22)} ease-in-out infinite alternate; }}
.mesh--morph .mesh__l:nth-child(1) {{ right: -42%; top: -92%; background: radial-gradient(circle at 70% 24%, var(--m1) 26%, var(--m2) 50%, var(--m3) 68%, #e9f6ff 82%); }}
.mesh--morph .mesh__l:nth-child(2) {{ left: -46%; bottom: -100%; background: radial-gradient(circle at 26% 78%, var(--m1) 22%, var(--m2) 48%, var(--m3) 66%, #e9f6ff 82%); animation-duration: {_d(28)}; animation-direction: alternate-reverse; }}
.mesh--morph .mesh__l:nth-child(3) {{ width: 60%; right: -24%; bottom: -78%; background: radial-gradient(circle at 74% 74%, var(--m2) 20%, var(--m3) 54%, #f1f9ff 80%); animation-duration: {_d(33)}; }}
@keyframes mesh-morph {{ from {{ border-radius: 60% 40% 34% 66% / 56% 36% 64% 44%; transform: rotate(-12deg); }} to {{ border-radius: 38% 62% 62% 38% / 44% 58% 42% 56%; transform: rotate(16deg); }} }}"""),
    dict(id="wave", name="Wave", layers=4, tags="sea tide water teal swell layered light",
         blurb="Four swells, each lit along its crest, roll from pale foam to deep teal.",
         css=f""".mesh--wave {{ --m1: #a5ead9; --m2: #3fbdb6; --m3: #12808d; --m4: #0a4a5e; background: linear-gradient(#f6fbf3, #d3f2e8 72%) #e4f6ee; color: #04282f; }}
.mesh--wave .mesh__l {{ width: 230%; aspect-ratio: 1; border-radius: 47% 53% 48% 52% / 52% 47% 53% 48%; background: radial-gradient(closest-side, var(--e) 82%, var(--c) 97%, color-mix(in oklab, var(--c) 45%, #d8fff4)); animation: mesh-wave {_d(64)} linear infinite; }}
.mesh--wave .mesh__l:nth-child(1) {{ --c: #c9f3e6; --e: var(--m1); left: -128%; top: 58%; }}
.mesh--wave .mesh__l:nth-child(2) {{ --c: var(--m1); --e: var(--m2); left: -14%; top: 66%; animation-direction: reverse; animation-duration: {_d(52)}; }}
.mesh--wave .mesh__l:nth-child(3) {{ --c: var(--m2); --e: var(--m3); left: -112%; top: 73%; animation-duration: {_d(46)}; }}
.mesh--wave .mesh__l:nth-child(4) {{ --c: var(--m3); --e: var(--m4); left: -28%; top: 83%; animation-direction: reverse; animation-duration: {_d(40)}; }}
@keyframes mesh-wave {{ to {{ transform: rotate(360deg); }} }}"""),
    dict(id="pointer", name="Pointer follow", layers=3, tags="cursor mouse spotlight interactive graphite dark", dark=True,
         blurb="A warm light follows the pointer across dark graphite folds. Without the script, or on touch, it rests in the middle.",
         css=f""".mesh--pointer {{ --m1: #ff7a3a; --m2: #b8381c; --m3: #6d5b4b; --m4: #211d1a; background: linear-gradient(150deg, #2b2622, #0e0c0b 60%) #0e0c0b; color: #fff7f2; }}
.mesh--pointer .mesh__l:nth-child(1) {{ inset: 0; background: radial-gradient(90% 150% at -18% -40%, transparent 52%, var(--m4) 66%, var(--m3) 93%, transparent 99%), radial-gradient(80% 130% at 118% 130%, transparent 40%, var(--m4) 64%, var(--m3) 95%, transparent 100%); }}
.mesh--pointer .mesh__l:nth-child(n + 2) {{ --c: var(--m2); left: 50%; top: 50%; width: 96%; aspect-ratio: 1; {GLOW} opacity: .72;
  transform: translate(calc(-50% + var(--mesh-x, 0px)), calc(-50% + var(--mesh-y, 0px))); transition: transform 1s cubic-bezier(.2, .7, .2, 1); }}
.mesh--pointer .mesh__l:nth-child(3) {{ --c: var(--m1); width: 46%; opacity: .2; transition-duration: .5s; }}""",
         js="""document.querySelectorAll(".mesh--pointer").forEach(function (m) {
  m.addEventListener("pointermove", function (e) {
    var r = m.getBoundingClientRect();
    m.style.setProperty("--mesh-x", (e.clientX - r.left - r.width / 2) + "px");
    m.style.setProperty("--mesh-y", (e.clientY - r.top - r.height / 2) + "px");
  });
});"""),
    dict(id="scroll", name="Scroll shift", layers=3, tags="sunset sky sun horizon scroll driven parallax timeline warm light",
         blurb="The sun sinks as you scroll past. Where a browser has no scroll timelines, it stays still.",
         css=f""".mesh--scroll {{ --m1: #ff7d4d; --m2: #ffd27a; --m3: #7fc4e8; --m4: #ff9d9a; background: linear-gradient(#8fcdec, #d9ecdf 34%, #ffe3a8 58%, #ffb37a 80%, #ff8a6a) #ffdca8; color: #35130a; }}
.mesh--scroll .mesh__l:nth-child(1) {{ --c: #fff1c4; width: 110%; left: -5%; top: -34%; aspect-ratio: 1; {GLOW} --y: 16%; }}
.mesh--scroll .mesh__l:nth-child(2) {{ width: 36%; left: 32%; top: 22%; aspect-ratio: 1; border-radius: 50%; background: linear-gradient(#fff3c9, var(--m2) 45%, color-mix(in oklab, var(--m1) 55%, transparent)); filter: blur(2px); --y: 56%; }}
.mesh--scroll .mesh__l:nth-child(3) {{ left: -40%; width: 180%; top: 78%; aspect-ratio: 1; border-radius: 50%; background: radial-gradient(closest-side, #e8573a 88%, var(--m1) 96%, #ffd0a0 99.5%, transparent); --y: -4%; }}
@supports (animation-timeline: view()) {{
  .mesh--scroll .mesh__l {{ animation: mesh-scroll linear both; animation-timeline: view(); }}
}}
@keyframes mesh-scroll {{ from {{ transform: translateY(calc(var(--y) * -1)); }} to {{ transform: translateY(var(--y)); }} }}"""),
]

import backgrounds_more  # fifty more, drawn from ten compositions (0.74.0)
LOOKS += backgrounds_more.more(GLOW, FOLD, _calm, _d)

SETS = [("mesh", "Mesh gradients", "Rich colour with a fine grain, for a hero, a sign-in screen or an empty state. Each has its own palette and its own motion.")]


def markup(look, inner="  <!-- your content -->"):
    """The HTML to copy: the wrapper, its empty layers first, then the content."""
    layers = "\n".join('  <span class="mesh__l" aria-hidden="true"></span>' for _ in range(look["layers"]))
    return f'<div class="mesh mesh--{look["id"]}">\n{layers}\n{inner}\n</div>'


# Copied only, never on the gallery's page (its previews are sized by the page): without it a pasted box is as tall as its content.
COPY_LAYOUT = "/* Size and layout: yours to change */\n.mesh { min-height: 320px; display: grid; place-items: center; padding: 24px; }"


def pretty(css):
    """Copied CSS, one declaration per line, two-space indents. Quotes and brackets are kept whole (the grain is a data URL)."""
    out, buf, depth, i, q, paren = [], "", 0, 0, "", 0
    def line(t):
        out.append("  " * depth + t)
    while i < len(css):
        c = css[i]
        if q:
            buf += c; q = "" if c == q else q
        elif c in "\"'":
            buf += c; q = c
        elif css.startswith("/*", i):
            j = css.index("*/", i) + 2
            if buf.strip(): line(" ".join(buf.split())); buf = ""
            line(css[i:j]); i = j; continue
        elif c == "(":
            buf += c; paren += 1
        elif c == ")":
            buf += c; paren -= 1
        elif paren:
            buf += c
        elif c == "{":
            line(" ".join(buf.split()) + " {"); buf = ""; depth += 1
        elif c == ";":
            line(" ".join(buf.split()) + ";"); buf = ""
        elif c == "}":
            if buf.strip(): line(" ".join(buf.split()) + ";")
            buf = ""; depth -= 1; line("}")
            if depth == 0: out.append("")
        else:
            buf += c
        i += 1
    return "\n".join(out).strip() + "\n"


def css_of(look):
    """The CSS button: what the look needs, readable, with how to change it on top."""
    note = (f"/* Kalai Kit · {look['name']} background. Put your content after the empty layers.\n"
            "   Recolour with --m1 to --m4 on .mesh--" + look["id"] + "; --mesh-speed: 2 is twice as fast; --mesh-grain: 0 has no grain.\n"
            "   Motion stops under reduced motion; data-paused on the wrapper pauses it. */\n\n")
    return note + pretty(BASE_CSS) + "\n" + pretty(COPY_LAYOUT) + "\n" + pretty(look["css"])


def both_of(look):
    """HTML & CSS: one paste that works in a blank file, the markup, then its CSS, then its script if it has one."""
    js = f"\n\n<script>\n{look['js']}\n</script>" if look.get("js") else ""
    return markup(look) + "\n\n<style>\n" + css_of(look).rstrip() + "\n</style>" + js


def css_all():
    return ("/* Kalai Kit · Backgrounds. Plain CSS: copy the first block and the look you want. */\n" + BASE_CSS + "\n\n"
            + "\n\n".join(f"/* {l['name']} */\n{l['css']}" for l in LOOKS) + "\n")


def data_json():
    """What the Copy buttons write, keyed by look. `</` is broken so the JSON can sit in a script element."""
    d = {l["id"]: dict(name=l["name"], html=markup(l), css=css_of(l), both=both_of(l), js=l.get("js", "")) for l in LOOKS}
    return json.dumps(d, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
