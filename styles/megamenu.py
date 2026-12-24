"""Mega menus, covered end to end. The anatomy, the six looks, every state and the edge cases live in
styles/_megamenu_model.py; tools/build.py renders them into the complete component page. STYLES keeps the default of
each look (for counts and styles.css) plus the one-job patterns below. The patterns are the same anatomy with their
own skin and their own content, so megamenu.js drives them without a line of extra script: a product site's
navigation, a documentation header with a version switch, a shop's categories and an app's Create launcher.

This is the disclosure navigation pattern, not a menu: no role="menu", no arrow keys. Without megamenu.js every top
item is a native <details> that opens and closes, one at a time. The script turns each into a button that says
expanded or collapsed, closes the panel on Escape, on a click outside and when focus leaves, and makes room under the
bar for the open panel. The copied code is closed; the gallery draws each style with its first panel open (show).
Every company, product, page and version is invented."""
import importlib.util as _u
from pathlib import Path as _P

_spec = _u.spec_from_file_location("_megamenu_model", _P(__file__).with_name("_megamenu_model.py"))
MODEL = _u.module_from_spec(_spec)
_spec.loader.exec_module(MODEL)

COMPONENT = dict(
    roomy=True,
    slug="megamenu",
    name="Mega menus",
    short="Mega menus",
    prefix="mega",
    blurb="Site navigation as a disclosure, not a menu: buttons that say expanded or collapsed, panels of headed links, Escape to close, and one markup that folds into an accordion.",
    families=MODEL.FAMILIES + ["Pattern"],
)

_ON = [p["id"] for p in MODEL.PARTS if p.get("on")]
_DEF = MODEL.compose(None, None, _ON)
LOOK_STYLES = [
    dict(id=L["id"], name=L["name"], family=L["family"], tags=[L["family"].lower(), "mega menu", "navigation", "disclosure", "site header"],
         html=MODEL.render(L, _DEF, L["id"]),
         show=MODEL.render(L, {**_DEF, "open": "products"}, L["id"]),
         css=MODEL.look_css(L), note=L["note"], look=True)
    for L in MODEL.LOOKS
]

link, group = MODEL.link, MODEL.group
PATTERNS = []


def _pattern(pid, m, root, rules):
    """A pattern is the model's anatomy with its own skin: (html, show, css) for the pseudo-look pid. html is the
    code to copy, closed; show is what the gallery draws, with the pattern's first panel open."""
    L = dict(id=pid, root=root, rules=rules)
    m = {**MODEL.compose(None, None, []), **m}
    first = next(it["id"] for it in m["items"] if it.get("groups"))
    return MODEL.render(L, m, pid), MODEL.render(L, {**m, "open": first}, pid), MODEL.look_css(L)


# ------------------------------------------------------------------ a product site: icons in soft tiles, a line on each product, one featured card, Sign in at the end
_PRODUCTS, _SOLUTIONS = MODEL.BASE["items"][0], MODEL.BASE["items"][1]
_html, _show, _css = _pattern(
    "site", dict(label="Main", current="/products/analytics", desc_on=True, feature_on=True, icons_on=True, foot_on=True,
                 items=[_PRODUCTS, dict(_SOLUTIONS, groups=_SOLUTIONS["groups"][:1]), dict(text="Pricing", href="/pricing"), dict(text="Sign in", href="/sign-in")]),
    "--_r: 10px; --_on: var(--_soft);",
    [".{c}__ico { box-sizing: content-box; padding: 7px; border-radius: 8px; background: var(--_soft); color: var(--_fg); }",
     ".{c}__feature { background: color-mix(in srgb, var(--accent, #2f62e8) 9%, var(--_bg)); } .{c}__kicker { border-color: var(--accent, #2f62e8); }",
     ".{c}__foot { padding-block-start: calc(8px * var(--_k)); border-block-start: 1px solid var(--_rule); }",
     # wide: the bar on a hairline, the last top item (Sign in) at the far end
     "@container (min-width: 400px) { {w} .{c}__bar { border-block-end: 1px solid var(--_rule); } {w} .{c}__panel { margin-block-start: 1px; } {w} .{c}__top:last-child { margin-inline-start: auto; } }"])
PATTERNS.append(dict(
    id="site", name="Product site", family="Pattern", tags=["product", "marketing site", "header", "icons", "featured"], wide=True,
    html=_html, show=_show, css=_css,
    note="A product site's main navigation: each product with an icon in a soft tile and a line on what it does, one featured card in the accent's tint, a link to everything under a rule, and Sign in pushed to the far end of the bar. The current page and its section are bold and underlined. megamenu.js opens and closes the panels; without it each one is a <details>.",
))

# ------------------------------------------------------------------ documentation: ruled groups of plain links, and a version switch at the end that opens a small panel of its own
_html, _show, _css = _pattern(
    "docs", dict(label="Documentation", current="/docs/quick-start", desc_on=True, feature_on=False, icons_on=False, foot_on=True, items=[
        dict(id="guides", text="Guides", all=dict(text="All guides", href="/docs"), groups=[
            group("Get started", link("Quick start", "/docs/quick-start"), link("Installation", "/docs/installation"), link("Your first project", "/docs/first-project")),
            group("Concepts", link("Projects", "/docs/projects"), link("Roles and access", "/docs/roles"), link("Webhooks", "/docs/webhooks"))]),
        dict(id="reference", text="Reference", groups=[
            group("API", link("REST API", "/reference/rest"), link("Events", "/reference/events"), link("Errors", "/reference/errors")),
            group("Tools", link("Command line", "/reference/cli"), link("Client libraries", "/reference/libraries"))]),
        dict(text="Changelog", href="/changelog"),
        dict(id="version", text="Version 4.2", all=dict(text="All versions", href="/docs/versions"), groups=[
            group("Read the docs for", link("4.2", "/docs/4.2", "Latest"), link("4.1", "/docs/4.1", "Maintained"), link("3.9", "/docs/3.9", "Long-term support"))])]),
    "--_r: 6px; --_on: var(--_soft);",
    [".{c}__heading { font-size: 11px; letter-spacing: .06em; text-transform: uppercase; " + MODEL.MONO + " } .{c}__group { border-inline-start: 2px solid var(--_rule); }",
     ".{c}__text { font-weight: 400; } .{c}__link { grid-template-columns: minmax(0, 1fr) auto; align-items: center; } .{c}__desc { font-size: 12px; }",
     # wide: the version switch sits at the far end as an outlined item, and its panel is a small card under it
     "@container (min-width: 400px) { {w} .{c}__bar { border-block-end: 1px solid var(--_rule); } {w} .{c}__panel { margin-block-start: 1px; } {w} .{c}__top:last-child { margin-inline-start: auto; } "
     "{w} .{c}__top:last-child .{c}__trigger { border: 1px solid var(--_mut); font-size: 13px; " + MODEL.MONO + " } "
     "{w} .{c}__top:last-child .{c}__panel { inset-inline-start: auto; inline-size: min(100%, 248px); margin: 6px var(--_px) 10px; padding: 8px 4px; border: 1px solid var(--line, #e5e7eb); border-radius: 10px; } "
     "{w} .{c}__top:last-child .{c}__groups { grid-template-columns: minmax(0, 1fr); } }"])
PATTERNS.append(dict(
    id="docs", name="Docs with versions", family="Pattern", tags=["documentation", "docs", "version", "developer", "reference"],
    html=_html, show=_show, css=_css,
    note="A documentation header: Guides and Reference open ruled groups of plain links, and the version switch at the far end is an outlined item whose panel is a small card listing each version with its status in words. The same script and the same markup; only the last panel is narrower. Version numbers and statuses here are invented.",
))

# ------------------------------------------------------------------ a shop: a dark bar, short category names in narrow columns, and a buying guide as the one featured card
_html, _show, _css = _pattern(
    "store", dict(label="Shop", current="/furniture/sofas", desc_on=False, feature_on=True, icons_on=False, foot_on=True, items=[
        dict(id="furniture", text="Furniture", all=dict(text="All furniture", href="/furniture"),
             feature=dict(kicker="Guide", title="Measure before you buy", text="How to check that a sofa fits your door, your stairs and your room.", cta="Read the guide", href="/guides/measuring"),
             groups=[
                 group("Living room", link("Sofas", "/furniture/sofas"), link("Armchairs", "/furniture/armchairs"), link("Coffee tables", "/furniture/coffee-tables"), link("Shelving", "/furniture/shelving")),
                 group("Bedroom", link("Beds", "/furniture/beds"), link("Wardrobes", "/furniture/wardrobes"), link("Bedside tables", "/furniture/bedside-tables"), link("Mattresses", "/furniture/mattresses")),
                 group("Workspace", link("Desks", "/furniture/desks"), link("Office chairs", "/furniture/office-chairs"), link("Storage", "/furniture/storage"))]),
        dict(id="lighting", text="Lighting", all=dict(text="All lighting", href="/lighting"), groups=[
            group("By type", link("Ceiling lights", "/lighting/ceiling"), link("Floor lamps", "/lighting/floor"), link("Table lamps", "/lighting/table"), link("Wall lights", "/lighting/wall")),
            group("By room", link("Kitchen", "/lighting/kitchen"), link("Bathroom", "/lighting/bathroom"), link("Outdoor", "/lighting/outdoor"))]),
        dict(text="Textiles", href="/textiles"),
        dict(text="Gift cards", href="/gift-cards")]),
    "--_r: 6px; --_lhover: transparent;",
    [".{c}__heading { color: var(--_fg); font-size: 13px; font-weight: 700; line-height: 20px; } .{c}__text { font-weight: 400; }",
     MODEL.UNDERLINE,
     # wide: the bar is a fixed dark surface with its own light ink, hover, ring and open fill; the panel goes back to the page's ink
     "@container (min-width: 400px) { {w} .{c}__bar { background: #14161a; color: #f5f6f8; } {w} .{c}__panel { border-block-end: 1px solid var(--_rule); background: var(--_bg); color: var(--_fg); } "
     "{w} .{c}__trigger { --_hover: rgb(255 255 255 / .14); --_press: rgb(255 255 255 / .24); --_on: #ffffff; --_onfg: #14161a; --_ring: #ffffff; } {w} .{c}__chev { color: inherit; } "
     "{w} .{c}__groups { grid-template-columns: repeat(auto-fit, minmax(min(100%, 120px), 1fr)); } }"])
PATTERNS.append(dict(
    id="store", name="Store categories", family="Pattern", tags=["shop", "store", "categories", "e-commerce", "departments"], wide=True,
    html=_html, show=_show, css=_css,
    note="A shop's departments: a dark bar whose open item turns white, and under it short category names in narrow columns with a bold heading each, no descriptions. The one featured card is a buying guide, not a promotion, and the link to the whole department comes last. Stacked, the dark bar gives way to the page's own colours.",
))

# ------------------------------------------------------------------ an app's Create launcher: one accent top item, and a two-column card of things to make, each with an icon and a line
_html, _show, _css = _pattern(
    "create", dict(label="Create", current="", desc_on=True, feature_on=False, icons_on=True, foot_on=True, items=[
        dict(id="create", text="Create new", all=dict(text="Start from a template", href="/templates"), groups=[
            group("", link("Task", "/new/task", "One thing to do, with an owner", "task"), link("Board", "/new/board", "Columns for work in progress", "board"),
                  link("Form", "/new/form", "Collect requests from anyone", "form"), link("Document", "/new/document", "Notes, specs and write-ups", "file"),
                  link("Folder", "/new/folder", "Keep related work together", "folder"), link("Automation", "/new/automation", "A rule that runs by itself", "bolt"))])]),
    "--_r: 10px;",
    [".{c}__trigger { --_hover: color-mix(in srgb, var(--accent, #2f62e8) 86%, var(--fg, #111318)); --_press: color-mix(in srgb, var(--accent, #2f62e8) 74%, var(--fg, #111318)); --_on: var(--_hover); --_onfg: var(--on-accent, #ffffff); "
     "background: var(--accent, #2f62e8); color: var(--on-accent, #ffffff); font-weight: 600; } .{c}__chev { color: inherit; }",
     ".{c}__ico { box-sizing: content-box; padding: 7px; border-radius: 8px; background: var(--_soft); color: var(--_fg); }",
     ".{c}__foot { padding-block-start: calc(4px * var(--_k)); border-block-start: 1px solid var(--_rule); }",
     # wide: no bar, only the button; its panel is a card as wide as two columns of links, at the start edge
     "@container (min-width: 400px) { {w} .{c}__bar { min-height: 0; padding: 0; } {w} .{c}__panel { inset-inline-end: auto; inline-size: min(100%, 440px); margin-block: 8px 4px; padding: 8px 4px; border: 1px solid var(--line, #e5e7eb); border-radius: 14px; } "
     "{w} .{c}__groups { grid-template-columns: minmax(0, 1fr); } {w} .{c}__links { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 2px; } }"])
PATTERNS.append(dict(
    id="create", name="Create launcher", family="Pattern", tags=["create", "new", "launcher", "app", "add"],
    html=_html, show=_show, css=_css,
    note="An app's Create new button as a one-item navigation: the accent button opens a card of the things you can make, two to a row, each a link with an icon and a line on what it is, and Start from a template under a rule. They are links to the pages where each thing is made; for commands that act on the current screen use a menu instead.",
))

STYLES = LOOK_STYLES + PATTERNS

# ---- curation (styles/_retired.py): the styles cut from this component, and why, live in one place
import importlib.util as _ru
from pathlib import Path as _RP
_rs = _ru.spec_from_file_location("_retired", _RP(__file__).with_name("_retired.py"))
_retired = _ru.module_from_spec(_rs)
_rs.loader.exec_module(_retired)
STYLES = _retired.keep(COMPONENT["slug"], STYLES, globals().get("MODEL"), COMPONENT)
