"""Fifty more mesh gradients (0.74.0): ten compositions, each drawn in five palettes.

Same rules as tools/backgrounds.py: plain CSS on `.mesh mesh--<id>`, empty `.mesh__l` layers first, motion by transform only,
still under reduced motion, paused by `data-paused`, `--mesh-speed` and `--mesh-grain` as before, a solid colour under every
ground, and a quiet patch behind the middle so the ink keeps 4.5:1 (checked by `python3 tools/backgrounds_more.py`).
Each look carries its own keyframes, so one copied alone still moves.
"""

# name, light or dark, ground, --m1 to --m4, ink, words for the blurb, search tags
PALETTES = [
    ("Peach", 0, "#fdeede", "#ff8a5c", "#ffb37a", "#ff6fa3", "#ffe1b8", "#2e0f0a", "Peach, coral and pink", "peach coral pink warm"),
    ("Midnight", 1, "#050a24", "#2f5bff", "#7aa2ff", "#9b5cff", "#12c2e9", "#f3f6ff", "Blue, violet and cyan", "midnight blue violet cyan night"),
    ("Mint", 0, "#eafaf1", "#35d39a", "#8ae6c4", "#1fa9a0", "#d6f7b8", "#05281f", "Mint, teal and lime", "mint green teal lime fresh"),
    ("Ember", 1, "#140604", "#ff5a1f", "#ffb36b", "#c2251a", "#ffd9a0", "#fff4ec", "Orange, red and amber", "ember orange red amber fire"),
    ("Sky", 0, "#eaf4ff", "#4a9dff", "#9fd0ff", "#7c7bff", "#c6f0ff", "#071a3d", "Sky blue and periwinkle", "sky blue periwinkle clean"),
    ("Plum", 1, "#14051a", "#c04bff", "#ff6ad5", "#6b2bd9", "#ffb3ec", "#fdf2ff", "Purple and hot pink", "plum purple pink magenta"),
    ("Lilac", 0, "#f4eeff", "#a77bff", "#d3b8ff", "#ff8fd0", "#bcd0ff", "#1f0b40", "Lilac, pink and soft blue", "lilac lavender pink pastel"),
    ("Forest", 1, "#04140f", "#1fbf75", "#7be3a8", "#0e7c66", "#d4f76a", "#f1fff6", "Green, pine and lime", "forest green pine lime"),
    ("Lemon", 0, "#fff9dc", "#ffd23d", "#ffe98a", "#ff9f43", "#d9f27a", "#2b2203", "Yellow, orange and lime", "lemon yellow orange sunny"),
    ("Ocean", 1, "#021a24", "#12b5c9", "#6ee7f0", "#0b6fa4", "#a7ffe0", "#effdff", "Teal, aqua and deep blue", "ocean teal aqua sea"),
    ("Rose", 0, "#ffeef2", "#ff5c8a", "#ffa3b8", "#ff8a4c", "#ffd1e0", "#3a0718", "Rose, blush and orange", "rose pink blush warm"),
    ("Graphite", 1, "#0e0f12", "#8a93a6", "#d5dbe6", "#4b5263", "#ffd54a", "#f5f6f8", "Greys with one yellow", "graphite grey silver yellow mono"),
    ("Sand", 0, "#f6f0e6", "#d9a066", "#e8c39e", "#b5651d", "#f3dfc1", "#2a1a08", "Sand, tan and clay", "sand tan clay earth neutral"),
    ("Wine", 1, "#1a0508", "#e0244f", "#ff7a8a", "#8a1030", "#ffc2a8", "#fff1f1", "Crimson, rose and burgundy", "wine crimson red burgundy"),
    ("Ice", 0, "#f1fbfd", "#5ad1e6", "#a8ecf5", "#3b82f6", "#d7f5ee", "#06232b", "Ice blue, aqua and cobalt", "ice aqua blue cool"),
    ("Cosmos", 1, "#07051c", "#ff4fa3", "#5b6cff", "#23d5ab", "#ffcf5c", "#f6f4ff", "Pink, blue, green and gold", "cosmos space neon multicolour"),
]


def more(GLOW, FOLD, calm, d):
    """The fifty looks, in the shape tools/backgrounds.py keeps in LOOKS."""
    def head(i, p):
        return (f".mesh--{i} {{ --m1: {p[3]}; --m2: {p[4]}; --m3: {p[5]}; --m4: {p[6]}; background: {p[2]}; color: {p[7]}; }}")

    def quiet(c, k=93, hold=54):
        return (f"inset: -8% -14%; width: auto; height: auto; aspect-ratio: auto; border-radius: 50%; rotate: none; translate: none; "
                f"background: radial-gradient(closest-side, color-mix(in oklab, {c} {k}%, transparent) {hold}%, color-mix(in oklab, {c} {k * 3 // 5}%, transparent) 78%, transparent); "
                f"-webkit-mask: none; mask: none; clip-path: none; filter: none; animation: none;")

    def bloom(i, p):
        s = f".mesh--{i} .mesh__l"
        return 5, f"""{head(i, p)}
{s} {{ width: 80%; aspect-ratio: 1; {GLOW} animation: mesh-bloom {d(21)} ease-in-out infinite alternate; }}
{s}:nth-child(1) {{ --c: var(--m1); left: -30%; top: -60%; --x: 12%; --y: 10%; }}
{s}:nth-child(2) {{ --c: var(--m2); right: -28%; top: -70%; --x: -10%; --y: 14%; animation-duration: {d(27)}; }}
{s}:nth-child(3) {{ --c: var(--m3); right: -34%; bottom: -80%; --x: -12%; --y: -10%; animation-duration: {d(24)}; }}
{s}:nth-child(4) {{ --c: var(--m4); width: 96%; left: -26%; bottom: -96%; {FOLD} --x: 10%; --y: -12%; animation-duration: {d(31)}; }}
{s}:nth-child(5) {{ {calm(p[2], 90)} }}
@keyframes mesh-bloom {{ to {{ transform: translate(var(--x), var(--y)) scale(1.12); }} }}"""

    def ribbon(i, p):
        s = f".mesh--{i} .mesh__l"
        return 4, f"""{head(i, p)}
{s} {{ left: -30%; width: 160%; height: 50%; rotate: -18deg; border-radius: 50%; background: radial-gradient(closest-side, transparent 30%, color-mix(in oklab, var(--c) 45%, transparent) 70%, var(--c) 94%, transparent 99.5%); animation: mesh-ribbon {d(23)} ease-in-out infinite alternate; }}
{s}:nth-child(1) {{ --c: var(--m1); top: -34%; --x: 8%; }}
{s}:nth-child(2) {{ --c: var(--m2); top: 22%; rotate: -13deg; --x: -10%; animation-duration: {d(29)}; }}
{s}:nth-child(3) {{ --c: var(--m3); top: 74%; --x: 12%; animation-duration: {d(26)}; }}
{s}:nth-child(4) {{ {quiet(p[2], 92, 58)} }}
@keyframes mesh-ribbon {{ from {{ transform: translateX(calc(var(--x) * -1)); }} to {{ transform: translateX(var(--x)); }} }}"""

    def halo(i, p):
        s = f".mesh--{i} .mesh__l"
        return 4, f"""{head(i, p)}
{s} {{ left: 50%; top: 50%; translate: -50% -50%; aspect-ratio: 1; {FOLD} animation: mesh-halo {d(11)} ease-in-out infinite alternate; }}
{s}:nth-child(1) {{ --c: var(--m3); width: 150%; animation-delay: {d(-7)}; }}
{s}:nth-child(2) {{ --c: var(--m1); width: 118%; }}
{s}:nth-child(3) {{ --c: var(--m2); width: 88%; animation-delay: {d(-4)}; }}
{s}:nth-child(4) {{ {quiet(p[2], 95)} }}
@keyframes mesh-halo {{ from {{ transform: scale(.9); opacity: .7; }} to {{ transform: scale(1.08); opacity: 1; }} }}"""

    def horizon(i, p):
        s = f".mesh--{i} .mesh__l"
        return 5, f"""{head(i, p)}
{s} {{ left: 50%; translate: -50% 0; aspect-ratio: 1; animation: mesh-horizon {d(13)} ease-in-out infinite alternate; }}
{s}:nth-child(1) {{ --c: var(--m3); width: 200%; top: 60%; {FOLD} --y: -3%; }}
{s}:nth-child(2) {{ --c: var(--m1); width: 150%; top: 70%; {FOLD} --y: 3%; animation-duration: {d(17)}; }}
{s}:nth-child(3) {{ --c: var(--m2); width: 100%; top: 78%; {GLOW} --y: -4%; animation-duration: {d(15)}; }}
{s}:nth-child(4) {{ --c: var(--m4); width: 52%; top: 84%; {GLOW} --y: 5%; animation-duration: {d(10)}; }}
{s}:nth-child(5) {{ {quiet(p[2], 93, 58)} inset: -26% -14% 2%; }}
@keyframes mesh-horizon {{ from {{ transform: translateY(0) scale(1); }} to {{ transform: translateY(var(--y)) scale(1.04); }} }}"""

    def prism(i, p):
        s = f".mesh--{i} .mesh__l"
        return 3, f"""{head(i, p)}
{s}:nth-child(1) {{ left: 50%; top: 50%; width: 190%; aspect-ratio: 1; translate: -50% -50%; border-radius: 50%; opacity: .8; background: conic-gradient(var(--m1), var(--m2), var(--m3), var(--m4), var(--m2), var(--m1)); animation: mesh-prism {d(48)} linear infinite; }}
{s}:nth-child(2) {{ left: 50%; top: 50%; width: 120%; aspect-ratio: 1; translate: -50% -50%; border-radius: 50%; opacity: .55; background: conic-gradient(from 120deg, transparent, var(--m4) 20%, transparent 45%, var(--m3) 70%, transparent); animation: mesh-prism {d(31)} linear infinite reverse; }}
{s}:nth-child(3) {{ {quiet(p[2], 94, 62)} inset: -4% -8%; }}
@keyframes mesh-prism {{ to {{ transform: rotate(360deg); }} }}"""

    def silk(i, p):
        s = f".mesh--{i} .mesh__l"
        return 5, f"""{head(i, p)}
{s} {{ left: -50%; width: 200%; height: 62%; rotate: -12deg; background: linear-gradient(transparent, color-mix(in oklab, var(--c) 30%, transparent) 55%, color-mix(in oklab, var(--c) 80%, transparent) 92%, var(--c) 98.5%, transparent 99.5%); animation: mesh-silk {d(15)} ease-in-out infinite alternate; }}
{s}:nth-child(1) {{ --c: var(--m4); top: -58%; --y: 6%; }}
{s}:nth-child(2) {{ --c: var(--m1); top: -48%; rotate: -9deg; --y: -7%; animation-duration: {d(19)}; }}
{s}:nth-child(3) {{ --c: var(--m2); top: 52%; height: 46%; --y: 8%; animation-duration: {d(22)}; }}
{s}:nth-child(4) {{ --c: var(--m3); top: 74%; height: 46%; rotate: -15deg; --y: -6%; animation-duration: {d(17)}; }}
{s}:nth-child(5) {{ {quiet(p[2], 92)} }}
@keyframes mesh-silk {{ from {{ transform: translateY(calc(var(--y) * -1)); }} to {{ transform: translateY(var(--y)); }} }}"""

    def tide(i, p):
        s = f".mesh--{i} .mesh__l"
        return 4, f"""{head(i, p)}
{s} {{ width: 120%; aspect-ratio: 1; border-radius: 44% 56% 48% 52% / 52% 46% 54% 48%; background: radial-gradient(closest-side, color-mix(in oklab, var(--c) 22%, {p[2]}) 62%, color-mix(in oklab, var(--c) 70%, {p[2]}) 88%, var(--c) 97%, color-mix(in oklab, var(--c) 50%, #fff)); animation: mesh-tide {d(52)} linear infinite; }}
{s}:nth-child(1) {{ --c: var(--m1); left: -94%; top: -46%; }}
{s}:nth-child(2) {{ --c: var(--m2); right: -98%; top: -66%; animation-direction: reverse; animation-duration: {d(64)}; }}
{s}:nth-child(3) {{ --c: var(--m3); width: 150%; left: -25%; top: 84%; animation-duration: {d(44)}; }}
{s}:nth-child(4) {{ {calm(p[2], 88)} }}
@keyframes mesh-tide {{ to {{ transform: rotate(360deg); }} }}"""

    def beams(i, p):
        s = f".mesh--{i} .mesh__l"
        return 4, f"""{head(i, p)}
{s} {{ top: -24%; width: 46%; height: 160%; transform-origin: 50% 0; background: linear-gradient(color-mix(in oklab, var(--c) 92%, transparent), color-mix(in oklab, var(--c) 40%, transparent) 26%, color-mix(in oklab, var(--c) 14%, transparent) 52%, transparent 86%); clip-path: polygon(44% 0, 56% 0, 100% 100%, 0 100%); animation: mesh-beams {d(9)} ease-in-out infinite alternate; }}
{s}:nth-child(1) {{ --c: var(--m1); left: -4%; --a: 13deg; }}
{s}:nth-child(2) {{ --c: var(--m2); left: 27%; --a: -9deg; animation-duration: {d(12)}; }}
{s}:nth-child(3) {{ --c: var(--m3); left: 58%; --a: 11deg; animation-duration: {d(10)}; animation-delay: {d(-3)}; }}
{s}:nth-child(4) {{ {quiet(p[2], 93)} transform-origin: center; }}
@keyframes mesh-beams {{ from {{ transform: rotate(calc(var(--a) * -1)); }} to {{ transform: rotate(var(--a)); }} }}"""

    def grid(i, p):
        s = f".mesh--{i} .mesh__l"
        line = f"color-mix(in oklab, {p[7]} 13%, transparent)"
        return 5, f"""{head(i, p)}
{s} {{ width: 74%; aspect-ratio: 1; {GLOW} animation: mesh-grid {d(18)} ease-in-out infinite alternate; }}
{s}:nth-child(1) {{ --c: var(--m1); left: -24%; top: -70%; --x: 30%; --y: 16%; }}
{s}:nth-child(2) {{ --c: var(--m2); right: -26%; bottom: -84%; --x: -28%; --y: -14%; animation-duration: {d(24)}; }}
{s}:nth-child(3) {{ --c: var(--m3); width: 56%; right: -8%; top: -62%; --x: -20%; --y: 12%; animation-duration: {d(21)}; }}
{s}:nth-child(4) {{ inset: 0; width: auto; aspect-ratio: auto; border-radius: 0; background: linear-gradient({line} 1px, transparent 1px) 0 0 / 100% 28px, linear-gradient(90deg, {line} 1px, transparent 1px) 0 0 / 28px 100%; -webkit-mask: radial-gradient(120% 120% at 50% 50%, #000 30%, transparent 78%); mask: radial-gradient(120% 120% at 50% 50%, #000 30%, transparent 78%); animation: none; }}
{s}:nth-child(5) {{ {calm(p[2], 84)} }}
@keyframes mesh-grid {{ to {{ transform: translate(var(--x), var(--y)) scale(1.1); }} }}"""

    def eclipse(i, p):
        s = f".mesh--{i} .mesh__l"
        ring = "radial-gradient(closest-side, transparent 80%, #000 86%, #000 97%, transparent 100%)"
        return 3, f"""{head(i, p)}
{s} {{ left: 50%; top: 50%; translate: -50% -50%; aspect-ratio: 1; border-radius: 50%; }}
{s}:nth-child(1) {{ --c: var(--m1); width: 128%; {GLOW} animation: mesh-eclipse-glow {d(8)} ease-in-out infinite alternate; }}
{s}:nth-child(2) {{ width: 96%; background: conic-gradient(var(--m4), var(--m2) 12%, transparent 34%, transparent 62%, var(--m3) 84%, var(--m4)); -webkit-mask: {ring}; mask: {ring}; animation: mesh-eclipse {d(20)} linear infinite; }}
{s}:nth-child(3) {{ width: 84%; background: radial-gradient(closest-side, {p[2]} 90%, color-mix(in oklab, {p[2]} 60%, transparent) 97%, transparent); }}
@keyframes mesh-eclipse {{ to {{ transform: rotate(360deg); }} }}
@keyframes mesh-eclipse-glow {{ from {{ transform: scale(.88); opacity: .6; }} to {{ transform: scale(1.06); opacity: 1; }} }}"""

    # family, drawing, what it does (after the palette's colours), search tags
    FAMILIES = [
        ("Bloom", bloom, "glows open from the four corners and lean towards the middle.", "bloom corners glow soft drift"),
        ("Ribbon", ribbon, "ribbons with one bright edge slide across on a slant.", "ribbon band diagonal stripe slide"),
        ("Halo", halo, "rings breathe in and out around your text.", "halo ring circle pulse breathe centre"),
        ("Horizon", horizon, "arcs rise from the lower edge like a sun coming up.", "horizon sunrise dome arc bottom glow"),
        ("Prism", prism, "turn slowly around the middle, a full wheel of colour.", "prism conic wheel rotate rainbow sweep"),
        ("Silk", silk, "sheets with a crisp hem lift and settle, one over the next.", "silk sheet fold layers cloth soft"),
        ("Tide", tide, "shapes roll in from both sides and from below.", "tide blob shape roll organic sides"),
        ("Beams", beams, "beams swing down from the top edge like stage lights.", "beams spotlight stage light rays swing"),
        ("Grid", grid, "glows wander under a fine drawn grid.", "grid lines tech blueprint graph paper glow"),
        ("Eclipse", eclipse, "light runs around the rim of a still disc behind your text.", "eclipse disc ring rim corona orbit"),
    ]
    out = []
    for fi, (fam, draw, does, ftags) in enumerate(FAMILIES):
        for j in range(5):
            p = PALETTES[(fi * 5 + j) % len(PALETTES)]
            i = f"{fam.lower()}-{p[0].lower()}"
            layers, css = draw(i, p)
            look = dict(id=i, name=f"{p[0]} {fam.lower()}", layers=layers, tags=f"{ftags} {p[9]} {'dark' if p[1] else 'light'}", blurb=f"{p[8]} {does}", css=css)
            if p[1]:
                look["dark"] = True
            out.append(look)
    return out


if __name__ == "__main__":
    # the ink against each palette's ground. What the layers add behind the words is measured in a browser, not here.
    def lum(h):
        c = [((v / 255) / 12.92 if v / 255 <= .04045 else ((v / 255 + .055) / 1.055) ** 2.4) for v in (int(h[k:k + 2], 16) for k in (1, 3, 5))]
        return .2126 * c[0] + .7152 * c[1] + .0722 * c[2]

    worst = 99
    for p in PALETTES:
        a, b = sorted((lum(p[7]), lum(p[2])), reverse=True)
        r = (a + .05) / (b + .05)
        worst = min(worst, r)
        print(f"{p[0]:9} ink on ground {r:5.2f}")
    print("lowest", round(worst, 2), "PASS" if worst >= 4.5 else "FAIL")
    raise SystemExit(0 if worst >= 4.5 else 1)
