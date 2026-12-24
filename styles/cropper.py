"""Image croppers, covered end to end. The anatomy, the six looks, every state and the edge cases live in
styles/_cropper_model.py; tools/build.py renders them into the complete component page. STYLES keeps the default of
each look (for counts and styles.css) plus the one-job patterns below, which are built from the same anatomy (so
cropper.js finds the same parts) with their own controls, and copied as they are.

The markup alone is the whole picture with a sentence saying that cropping needs JavaScript: the crop box is hidden
and every control is disabled. cropper.js shows the box and enables the controls: drag, arrow keys, a click to
centre, ratios, zoom, rotate and typed numbers, all kept inside the picture. It never exports pixels. The crop stays
on the root as numbers (data-crop, data-zoom, data-turn) and is sent in a ug:crop event.

The copied code has no image (the gallery ships no media and no URLs): the picture is an inline SVG drawing. Put your
<img> in its place with the same __pic class and set data-natural to its size in pixels."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_cropper_model", _P(__file__).with_name("_cropper_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    roomy=True,  # the page shows two styles to a row: these are wider than a tile
    slug="cropper",
    name="Image croppers",
    short="Cropper",
    prefix="crop",
    blurb="Choosing the part of a picture to keep: a crop box that moves with the pointer or the arrow keys, native ratios, zoom and rotate, and the result as numbers, never pixels.",
    families=MODEL.FAMILIES + ["Pattern"],
)

_ON = [p["id"] for p in MODEL.PARTS if p.get("on")]
LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "cropper", "crop", "image", "photo"],
         html=MODEL.render(L, MODEL.compose(None, None, _ON), L["id"]),
         css=MODEL.look_css(L), note=L["note"], look=True, wide=True)
    for L in MODEL.LOOKS
]

_NO_IMG = " The picture is a drawing: put your <img> in its place and set data-natural to its size in pixels."

# ---------------------------------------------------------------- Profile photo (a circle)
_AV = dict(id="avatar",
           m=dict(scene="portrait", title="Profile photo", alt="Your picture: a person facing the camera", round=True, ratio="1:1", box="20 10 60 80",
                  ratios_on=False, turn_on=False, size_on=False, apply="Save photo", applied="Saved",
                  hint="Drag the circle, or use the arrow keys. Shift + arrow keys resize it.",
                  say="Crop {w} by {h}, circle", say_applied="Photo saved."),
           root=("--_wd: 340px; --_ab: var(--accent, #2f62e8); --_af: var(--on-accent, #ffffff); --_scrim: rgba(10, 12, 16, .66); "
                 "padding: calc(20px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 20px; background: var(--_bg);"),
           rules=[".{c}__title, .{c}__hint { text-align: center; } .{c}__stage { border-radius: 12px; }",
                  ".{c}__zoom { flex: 1 1 100%; } .{c}__acts { flex: 1 1 100%; } .{c}__reset, .{c}__apply { flex: 1 1 0; }"])

# ---------------------------------------------------------------- Cover image (16:9, locked)
_CO = dict(id="cover",
           m=dict(title="Cover image", ratio="16:9", box="6 14.75 88 66", ratios_on=False, turn_on=False, apply="Use as cover", applied="Cover set",
                  hint="The cover is always 16:9. Drag the box, or use the arrow keys. Shift + arrow keys resize it.",
                  say_applied="Cover set."),
           root=("--_wd: 560px; --_ab: var(--accent, #2f62e8); --_af: var(--on-accent, #ffffff); gap: 0; overflow: hidden; border: 1px solid var(--line, #e5e7eb); border-radius: 16px; background: var(--_bg);"),
           rules=[".{c}__title { padding: calc(12px * var(--_k)) calc(16px * var(--_k)); } .{c}__stage { border-radius: 0; }",
                  ".{c}__hint { padding: calc(12px * var(--_k)) calc(16px * var(--_k)) 0; } .{c}__controls { padding: calc(12px * var(--_k)) calc(16px * var(--_k)) calc(16px * var(--_k)); }",
                  ".{c}__zoom { flex: 1 1 160px; }"])

# ---------------------------------------------------------------- Product photo (a square, with the grid always on)
_PR = dict(id="product",
           m=dict(scene="mug", title="Product photo", alt="Your picture: a mug on a table", ratio="1:1", box="20 10 60 80", ratios_on=False, turn_on=False,
                  apply="Save crop", applied="Saved",
                  hint="Listings show a square. Line the product up with the grid: drag the box, or use the arrow keys. Shift + arrow keys resize it.",
                  say_applied="Crop saved."),
           root=("--_wd: 440px; --_scrim: rgba(244, 245, 247, .78); --_be: #111318; --_bo: #ffffff; --_gl: #111318; --_hf: #111318; --_hb: #ffffff; --_hr: 0; "
                 "padding: calc(14px * var(--_k)); border-radius: 14px; background: var(--bg-2, #f4f5f7); --_bg: var(--bg-2, #f4f5f7); "
                 "--_mut: color-mix(in srgb, var(--fg, #111318) 72%, var(--bg-2, #f4f5f7));"),
           rules=[".{c}__grid { opacity: .5; } .{c}__stage { border-radius: 8px; } .{c}__zoom { flex: 1 1 100%; }"])

# ---------------------------------------------------------------- Document scan (any shape, with rotate)
_SC = dict(id="scan", sides=True,
           m=dict(scene="receipt", title="Scan: receipt", alt="Your picture: a paper receipt on a wooden desk", box="26 8 48 86", ratios_on=False, zoom_on=False,
                  apply="Save scan", applied="Saved",
                  hint="Fit the box to the page: drag its corners and sides, or use the arrow keys. Shift + arrow keys resize it.",
                  say="Crop {w} by {h}", say_applied="Scan saved."),
           root=("--_wd: 420px; --_hf: var(--accent, #2f62e8); --_hb: #ffffff; --_hs: 12px; --_ab: var(--accent, #2f62e8); --_af: var(--on-accent, #ffffff); "
                 "padding: calc(16px * var(--_k)); border: 1px solid var(--line, #e5e7eb); border-radius: 16px; background: var(--_bg);"),
           rules=[".{c}__size { margin-inline-start: auto; } .{c}__acts { flex: 1 1 100%; }"])


def _pattern(look, name, tags, note):
    return dict(id=look["id"], name=name, family="Pattern", tags=tags, html=MODEL.render(look, MODEL.compose(None, None, _ON), look["id"]),
                css=MODEL.look_css(look), note=note, wide=True)


PATTERNS = [
    _pattern(_AV, "Profile photo", ["avatar", "profile", "circle", "round"],
             "A profile photo cropped in the shape it will be shown in: the box is a circle, locked to 1:1, with zoom and two buttons. "
             "The output is still a square, the circle's bounding box as left, top, width and height; round it where it is shown with border-radius: 50%." + _NO_IMG),
    _pattern(_CO, "Cover image", ["cover", "banner", "16:9", "locked"],
             "A cover slot has one shape, so there is no ratio control: data-ratio=\"16:9\" on the root locks the box and the hint says why. "
             "The picture runs edge to edge with zoom, the size in pixels and the two actions in one bar under it." + _NO_IMG),
    _pattern(_PR, "Product photo", ["product", "square", "grid", "listing"],
             "A square crop for a listing, with the grid of thirds always on so the product can be centred. The part that will be cut is washed out to a light grey, "
             "the way the listing's background will look, instead of dimmed. Edge, grid and handles are fixed dark ink on that fixed light wash." + _NO_IMG),
    _pattern(_SC, "Document scan", ["scan", "document", "rotate", "free"],
             "Straightening a scanned page: the box is any shape, with accent handles on all four corners and sides, and Rotate turns the page a quarter at a time. "
             "There is no zoom and no ratio: the job is to fit the box to the paper." + _NO_IMG),
]

STYLES = LOOK_STYLES + PATTERNS
import importlib.util as _ru
from pathlib import Path as _RP
_rs = _ru.spec_from_file_location("_retired", _RP(__file__).with_name("_retired.py"))
_retired = _ru.module_from_spec(_rs)
_rs.loader.exec_module(_retired)
STYLES = _retired.keep(COMPONENT["slug"], STYLES, globals().get("MODEL"), COMPONENT)
