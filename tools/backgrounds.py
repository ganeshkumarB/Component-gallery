"""Backgrounds: page grounds to copy, not components. The first set is mesh gradients, each with its own kind of motion.

Every look is plain CSS on one wrapper, `.mesh mesh--<id>`, with empty `.mesh__l` layers first and your content after them.
The colours come from the theme's accent (--accent) and ground (--bg), so a look follows whichever theme is picked.
Rules every look keeps:
  - the layers move by transform (or one filter on one layer); nothing animates a blur
  - `prefers-reduced-motion` stops the motion; `data-paused` on the wrapper pauses it (WCAG 2.2.2: motion over 5 s needs a pause)
  - `--mesh-speed` scales every duration (1 is the drawn speed)
  - no images and no addresses: the CSS works as copied
"""
import json

# Copied with every look. --m2…--m4 are turned from the accent where the browser can do it; the fixed colours stand in elsewhere.
BASE_CSS = """.mesh { --m1: var(--accent, #6e56cf); --m2: #d2479f; --m3: #2a9fc9; --m4: #f0a23b; --mesh-speed: 1;
  position: relative; isolation: isolate; overflow: hidden; background: var(--bg, #fff); color: var(--fg, #14161a); }
@supports (color: oklch(from red l c h)) {
  .mesh { --m2: oklch(from var(--m1) l c calc(h + 55)); --m3: oklch(from var(--m1) calc(l + .1) c calc(h - 70)); --m4: oklch(from var(--m1) calc(l + .18) calc(c * .8) calc(h + 140)); }
}
.mesh__l { position: absolute; z-index: -1; pointer-events: none; }
.mesh[data-paused] .mesh__l { animation-play-state: paused; }
@media (prefers-reduced-motion: reduce) { .mesh .mesh__l { animation: none; transition: none; } }"""

BLOB = "border-radius: 50%; background: radial-gradient(closest-side, color-mix(in oklab, var(--c) 62%, transparent), transparent);"

LOOKS = [
    dict(id="drift", name="Drift", layers=4, tags="blobs slow float calm",
         blurb="Four soft patches wander past each other. The calmest of the set.",
         css=f""".mesh--drift .mesh__l {{ width: 70%; aspect-ratio: 1; {BLOB} animation: mesh-drift calc(18s / var(--mesh-speed)) ease-in-out infinite alternate; }}
.mesh--drift .mesh__l:nth-child(1) {{ --c: var(--m1); left: -20%; top: -40%; --x: 35%; --y: 25%; }}
.mesh--drift .mesh__l:nth-child(2) {{ --c: var(--m2); right: -20%; top: -20%; --x: -30%; --y: 35%; animation-duration: calc(23s / var(--mesh-speed)); }}
.mesh--drift .mesh__l:nth-child(3) {{ --c: var(--m3); left: 5%; bottom: -70%; --x: 30%; --y: -30%; animation-duration: calc(27s / var(--mesh-speed)); }}
.mesh--drift .mesh__l:nth-child(4) {{ --c: var(--m4); right: 0; bottom: -80%; --x: -35%; --y: -20%; animation-duration: calc(21s / var(--mesh-speed)); }}
@keyframes mesh-drift {{ to {{ transform: translate(var(--x), var(--y)) scale(1.15); }} }}"""),
    dict(id="orbit", name="Orbit", layers=3, tags="circle rotate loop",
         blurb="Three patches circle a point off their own centre, so the mix never repeats quite the same.",
         css=f""".mesh--orbit .mesh__l {{ width: 62%; aspect-ratio: 1; {BLOB} animation: mesh-orbit calc(26s / var(--mesh-speed)) linear infinite; }}
.mesh--orbit .mesh__l:nth-child(1) {{ --c: var(--m1); left: -5%; top: -45%; transform-origin: 88% 82%; }}
.mesh--orbit .mesh__l:nth-child(2) {{ --c: var(--m3); right: -5%; top: -25%; transform-origin: 12% 74%; animation-direction: reverse; animation-duration: calc(34s / var(--mesh-speed)); }}
.mesh--orbit .mesh__l:nth-child(3) {{ --c: var(--m2); left: 22%; bottom: -85%; transform-origin: 50% 8%; animation-duration: calc(41s / var(--mesh-speed)); }}
@keyframes mesh-orbit {{ to {{ transform: rotate(360deg); }} }}"""),
    dict(id="breathe", name="Breathe", layers=3, tags="pulse scale glow",
         blurb="The patches stay put and swell in turn, like slow breathing.",
         css=f""".mesh--breathe .mesh__l {{ width: 66%; aspect-ratio: 1; {BLOB} animation: mesh-breathe calc(9s / var(--mesh-speed)) ease-in-out infinite alternate; }}
.mesh--breathe .mesh__l:nth-child(1) {{ --c: var(--m1); left: -18%; top: -35%; }}
.mesh--breathe .mesh__l:nth-child(2) {{ --c: var(--m4); right: -18%; top: -10%; animation-delay: calc(-3s / var(--mesh-speed)); }}
.mesh--breathe .mesh__l:nth-child(3) {{ --c: var(--m2); left: 18%; bottom: -75%; animation-delay: calc(-6s / var(--mesh-speed)); }}
@keyframes mesh-breathe {{ from {{ transform: scale(.72); opacity: .55; }} to {{ transform: scale(1.28); opacity: 1; }} }}"""),
    dict(id="hue", name="Hue shift", layers=1, tags="colour cycle rainbow",
         blurb="Nothing moves: the colours themselves turn through the wheel.",
         css=""".mesh--hue .mesh__l { inset: 0; background:
    radial-gradient(60% 85% at 12% 15%, color-mix(in oklab, var(--m1) 58%, transparent), transparent),
    radial-gradient(55% 80% at 90% 20%, color-mix(in oklab, var(--m2) 55%, transparent), transparent),
    radial-gradient(70% 90% at 55% 110%, color-mix(in oklab, var(--m3) 58%, transparent), transparent);
  animation: mesh-hue calc(24s / var(--mesh-speed)) linear infinite; }
@keyframes mesh-hue { to { filter: hue-rotate(360deg); } }"""),
    dict(id="aurora", name="Aurora", layers=3, tags="dark night curtain northern lights", dark=True,
         blurb="Tall curtains of light sway on a night ground. Dark in both themes, so the text on it is light.",
         css=""".mesh--aurora { background: #070b1a; color: #f3f5ff; }
.mesh--aurora .mesh__l { top: -30%; width: 42%; height: 160%; border-radius: 50%; background: radial-gradient(closest-side, color-mix(in oklab, var(--c) 70%, transparent), transparent);
  animation: mesh-aurora calc(14s / var(--mesh-speed)) ease-in-out infinite alternate; }
.mesh--aurora .mesh__l:nth-child(1) { --c: var(--m3); left: 2%; }
.mesh--aurora .mesh__l:nth-child(2) { --c: var(--m1); left: 30%; animation-duration: calc(19s / var(--mesh-speed)); animation-delay: calc(-5s / var(--mesh-speed)); }
.mesh--aurora .mesh__l:nth-child(3) { --c: var(--m2); left: 58%; animation-duration: calc(16s / var(--mesh-speed)); animation-delay: calc(-9s / var(--mesh-speed)); }
@keyframes mesh-aurora { from { transform: translateX(-18%) skewX(-20deg) scaleY(.88); } to { transform: translateX(22%) skewX(-6deg) scaleY(1.08); } }"""),
    dict(id="flow", name="Flow", layers=1, tags="stream pan slide linear",
         blurb="One long gradient slides sideways without a seam.",
         css=""".mesh--flow .mesh__l { left: 0; top: 0; width: 400%; height: 100%; background: linear-gradient(100deg,
    color-mix(in oklab, var(--m1) 46%, var(--bg, #fff)), color-mix(in oklab, var(--m2) 42%, var(--bg, #fff)), color-mix(in oklab, var(--m4) 42%, var(--bg, #fff)), color-mix(in oklab, var(--m3) 44%, var(--bg, #fff)),
    color-mix(in oklab, var(--m1) 46%, var(--bg, #fff)), color-mix(in oklab, var(--m2) 42%, var(--bg, #fff)), color-mix(in oklab, var(--m4) 42%, var(--bg, #fff)), color-mix(in oklab, var(--m3) 44%, var(--bg, #fff)),
    color-mix(in oklab, var(--m1) 46%, var(--bg, #fff)));
  animation: mesh-flow calc(28s / var(--mesh-speed)) linear infinite; }
@keyframes mesh-flow { to { transform: translateX(-50%); } }"""),
    dict(id="conic", name="Conic spin", layers=2, tags="wheel rotate sweep",
         blurb="A colour wheel far larger than the box turns slowly; the middle is calmed so text sits on it.",
         css=""".mesh--conic .mesh__l:nth-child(1) { left: 50%; top: 50%; width: 190%; aspect-ratio: 1; translate: -50% -50%; background: conic-gradient(
    color-mix(in oklab, var(--m1) 50%, var(--bg, #fff)), color-mix(in oklab, var(--m3) 46%, var(--bg, #fff)), color-mix(in oklab, var(--m4) 44%, var(--bg, #fff)), color-mix(in oklab, var(--m2) 46%, var(--bg, #fff)), color-mix(in oklab, var(--m1) 50%, var(--bg, #fff)));
  animation: mesh-conic calc(32s / var(--mesh-speed)) linear infinite; }
.mesh--conic .mesh__l:nth-child(2) { inset: 0; background: radial-gradient(closest-side, color-mix(in oklab, var(--bg, #fff) 82%, transparent), transparent); }
@keyframes mesh-conic { to { transform: rotate(360deg); } }"""),
    dict(id="lava", name="Lava", layers=4, tags="lamp rise bubbles",
         blurb="Rounder, firmer shapes rise and sink like a lava lamp. Drawn without a blur filter, so they pass rather than melt together.",
         css=""".mesh--lava .mesh__l { bottom: -45%; width: 30%; aspect-ratio: 1; border-radius: 50%; background: radial-gradient(closest-side, color-mix(in oklab, var(--c) 60%, transparent) 55%, transparent);
  animation: mesh-lava calc(16s / var(--mesh-speed)) ease-in-out infinite; }
.mesh--lava .mesh__l:nth-child(1) { --c: var(--m1); left: 4%; }
.mesh--lava .mesh__l:nth-child(2) { --c: var(--m2); left: 26%; width: 38%; animation-duration: calc(22s / var(--mesh-speed)); animation-delay: calc(-7s / var(--mesh-speed)); }
.mesh--lava .mesh__l:nth-child(3) { --c: var(--m4); left: 55%; width: 26%; animation-duration: calc(13s / var(--mesh-speed)); animation-delay: calc(-4s / var(--mesh-speed)); }
.mesh--lava .mesh__l:nth-child(4) { --c: var(--m3); left: 72%; width: 34%; animation-duration: calc(19s / var(--mesh-speed)); animation-delay: calc(-11s / var(--mesh-speed)); }
@keyframes mesh-lava { 0%, 100% { transform: translateY(0) scale(1); } 50% { transform: translateY(-190%) scale(1.25, .9); } }"""),
    dict(id="morph", name="Morph", layers=2, tags="shape blob organic",
         blurb="Two large shapes change outline as they turn. The outline is repainted each frame, so keep it to one area a page.",
         css=""".mesh--morph .mesh__l { width: 75%; aspect-ratio: 1; animation: mesh-morph calc(20s / var(--mesh-speed)) ease-in-out infinite alternate; }
.mesh--morph .mesh__l:nth-child(1) { left: -22%; top: -55%; background: linear-gradient(135deg, color-mix(in oklab, var(--m1) 55%, transparent), color-mix(in oklab, var(--m2) 30%, transparent)); }
.mesh--morph .mesh__l:nth-child(2) { right: -25%; bottom: -95%; background: linear-gradient(315deg, color-mix(in oklab, var(--m3) 50%, transparent), color-mix(in oklab, var(--m4) 30%, transparent)); animation-duration: calc(26s / var(--mesh-speed)); animation-direction: alternate-reverse; }
@keyframes mesh-morph { from { border-radius: 60% 40% 30% 70% / 60% 30% 70% 40%; transform: rotate(0deg); } to { border-radius: 30% 60% 70% 40% / 50% 60% 30% 60%; transform: rotate(120deg); } }"""),
    dict(id="wave", name="Wave", layers=3, tags="sea tide water bands",
         blurb="Three tinted swells roll along the bottom edge, each at its own pace.",
         css=""".mesh--wave .mesh__l { left: -50%; width: 200%; aspect-ratio: 1; background: color-mix(in oklab, var(--c) 38%, transparent); animation: mesh-wave calc(16s / var(--mesh-speed)) linear infinite; }
.mesh--wave .mesh__l:nth-child(1) { --c: var(--m3); top: 66%; border-radius: 43%; }
.mesh--wave .mesh__l:nth-child(2) { --c: var(--m1); top: 74%; border-radius: 45%; animation-duration: calc(21s / var(--mesh-speed)); animation-direction: reverse; }
.mesh--wave .mesh__l:nth-child(3) { --c: var(--m2); top: 82%; border-radius: 41%; animation-duration: calc(27s / var(--mesh-speed)); }
@keyframes mesh-wave { to { transform: rotate(360deg); } }"""),
    dict(id="pointer", name="Pointer follow", layers=2, tags="cursor mouse spotlight interactive",
         blurb="A patch of light follows the pointer over a still mesh. Without the script, or on touch, it rests in the middle.",
         css=""".mesh--pointer .mesh__l:nth-child(1) { inset: 0; background:
    radial-gradient(60% 85% at 8% 10%, color-mix(in oklab, var(--m3) 45%, transparent), transparent),
    radial-gradient(60% 85% at 95% 100%, color-mix(in oklab, var(--m2) 42%, transparent), transparent); }
.mesh--pointer .mesh__l:nth-child(2) { left: 50%; top: 50%; width: 58%; aspect-ratio: 1; border-radius: 50%; background: radial-gradient(closest-side, color-mix(in oklab, var(--m1) 62%, transparent), transparent);
  transform: translate(calc(-50% + var(--mesh-x, 0px)), calc(-50% + var(--mesh-y, 0px))); transition: transform .6s cubic-bezier(.2, .7, .2, 1); }""",
         js="""document.querySelectorAll(".mesh--pointer").forEach(function (m) {
  m.addEventListener("pointermove", function (e) {
    var r = m.getBoundingClientRect();
    m.style.setProperty("--mesh-x", (e.clientX - r.left - r.width / 2) + "px");
    m.style.setProperty("--mesh-y", (e.clientY - r.top - r.height / 2) + "px");
  });
});"""),
    dict(id="scroll", name="Scroll shift", layers=2, tags="scroll driven parallax timeline",
         blurb="The patches slide as the block passes through the window: scrolling is the clock. Where a browser has no scroll timelines, it stays still.",
         css=f""".mesh--scroll .mesh__l {{ width: 70%; aspect-ratio: 1; {BLOB} }}
.mesh--scroll .mesh__l:nth-child(1) {{ --c: var(--m1); left: -15%; top: -40%; --y: 70%; }}
.mesh--scroll .mesh__l:nth-child(2) {{ --c: var(--m4); right: -15%; bottom: -80%; --y: -70%; }}
@supports (animation-timeline: view()) {{
  .mesh--scroll .mesh__l {{ animation: mesh-scroll linear both; animation-timeline: view(); }}
}}
@keyframes mesh-scroll {{ from {{ transform: translateY(calc(var(--y) * -1)); }} to {{ transform: translateY(var(--y)); filter: hue-rotate(60deg); }} }}"""),
]

SETS = [("mesh", "Mesh gradients", "Soft colour grounds for a hero, a sign-in screen or an empty state. Each moves in its own way.")]


def markup(look, inner="  <!-- your content -->"):
    """The HTML to copy: the wrapper, its empty layers first, then the content."""
    layers = "\n".join('  <span class="mesh__l" aria-hidden="true"></span>' for _ in range(look["layers"]))
    return f'<div class="mesh mesh--{look["id"]}">\n{layers}\n{inner}\n</div>'


def css_of(look):
    return BASE_CSS + "\n" + look["css"]


def css_all():
    return ("/* UI Gallery · Backgrounds. Plain CSS: copy the first block and the look you want. */\n" + BASE_CSS + "\n\n"
            + "\n\n".join(f"/* {l['name']} */\n{l['css']}" for l in LOOKS) + "\n")


def data_json():
    """What the Copy buttons write, keyed by look. `</` is broken so the JSON can sit in a script element."""
    d = {l["id"]: dict(name=l["name"], html=markup(l), css=css_of(l), js=l.get("js", "")) for l in LOOKS}
    return json.dumps(d, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
