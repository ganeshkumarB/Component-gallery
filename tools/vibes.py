"""Vibes: the handful of looks-and-feels the gallery can be filtered by, on every page.

A style's `family` says how it is built (Contained, Joined, Underline...): there are over 80 of them and most hold one
to three styles, so they can't filter the whole gallery. A vibe says how a style feels. It is worked out here, in this
order: the style's own entry in STYLE, what its id says (dark, pill, hairline...), then its family's entry in FAMILY.
A family that is in neither list stops the build, so a new family is always given a vibe on purpose.
"""

VIBES = [  # (id, name, what it means: shown as the chip's title)
    ("classic", "Classic", "The default product look: neutral, bordered, familiar"),
    ("minimal", "Minimal", "Lines, underlines and text; almost no surface"),
    ("soft", "Soft", "Rounded, tinted and floating surfaces"),
    ("bold", "Bold", "Solid fills in ink or the accent"),
    ("brutalist", "Brutalist", "Hard edges, thick borders, offset shadows"),
    ("dark", "Dark", "Dark surfaces, on a light page too"),
    ("motion", "Motion", "Styles built around an animation"),
    ("pattern", "Patterns", "The component set up for a real job"),
]
NAMES = {k: n for k, n, _ in VIBES}

# by id, whatever the family: the id is the look's own name for itself
ID = {
    "brutalist": "brutalist",
    "dark": "dark", "ink": "dark", "inverted": "dark", "terminal": "dark", "overlay": "dark", "flap": "dark",
    "pill": "soft", "pills": "soft", "soft": "soft", "floating": "soft", "island": "soft", "glass": "soft",
    "accent": "bold", "solid": "bold",
    "plain": "minimal", "hairline": "minimal", "quiet": "minimal", "ruled": "minimal", "underline": "minimal",
    "ledger": "minimal", "editorial": "minimal", "minimal": "minimal", "ghost": "minimal",
    "classic": "classic", "outline": "classic", "outlined": "classic", "bordered": "classic",
}

FAMILY = {
    "Creative": "motion", "Pattern": "pattern", "Spotlight": "dark", "Playful": "brutalist", "Depth": "brutalist",
    **dict.fromkeys(["Classic", "Outline", "Standard", "Neutral", "Bordered", "Boxed", "Numbered", "Stars", "Single",
                     "Drop zone", "Add-on", "Joined", "Segmented", "Track", "Thread", "Bubbles", "Cards", "Layout",
                     "Alert", "Feed", "Status", "Rail", "Box", "Bar", "List", "Separated", "Outlined", "Row", "Desk",
                     "Contained", "Dense", "Striped", "Beacon", "Shape", "Docked", "Labelled"], "classic"),
    **dict.fromkeys(["Minimal", "Underline", "Line", "Text", "Open", "Flat", "Editorial", "Ledger", "Light", "Inline",
                     "Ghost", "Mono", "Developer", "Tabular", "Seamless", "Rows", "Document"], "minimal"),
    **dict.fromkeys(["Rounded", "Filled", "Card", "Floating", "Panel", "Surface", "Tinted", "Pill", "Soft", "Raised",
                     "Glass", "Initials", "Indicator", "Shapes", "Chat", "Grouped", "Bubble", "Inset"], "soft"),
    **dict.fromkeys(["Bold", "Brand", "Colour", "Solid", "Accent", "Hero", "Visual"], "bold"),
    **dict.fromkeys(["Dark", "Inverted", "Elevated", "Immersive", "Native", "Terminal"], "dark"),
}

# one style at a time, where neither its id nor its family says it right
STYLE = {
    ("chips", "ink"): "bold",
    ("tabs", "segmented"): "soft",
    ("input", "float-outline"): "classic",
    ("meter", "accent"): "minimal",
    ("bottomnav", "filled"): "bold",
    ("timeline", "rail"): "minimal",
    ("savebar", "island"): "dark",
    ("chart", "blocks"): "bold",
    ("split", "tactile"): "bold",
    ("split", "spotlight"): "dark",
    ("split", "stack"): "soft",
}


def vibe(slug, s):
    """The vibe id of one style (a dict with id and family)."""
    sid, fam = s["id"], s.get("family", "")
    if fam in ("Creative", "Pattern", "Spotlight"):
        return FAMILY[fam]
    if (slug, sid) in STYLE:
        return STYLE[(slug, sid)]
    if sid in ID:
        return ID[sid]
    if fam not in FAMILY:
        raise SystemExit(f'vibes: {slug}:{sid} has family "{fam}", which has no vibe yet; add it to FAMILY in tools/vibes.py')
    return FAMILY[fam]


def counts(slug, styles):
    """{vibe id: number of styles} for one component, in VIBES order, without the empty ones."""
    got = {}
    for s in styles:
        v = vibe(slug, s)
        got[v] = got.get(v, 0) + 1
    return {k: got[k] for k, _, _ in VIBES if k in got}
