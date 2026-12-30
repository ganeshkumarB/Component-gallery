"""Styles taken off the gallery, and why. Curation of 2026-12-24: a style stays only if it looks current and is
unlike every other style of its component. Nothing here is deleted: each definition is still in its component's
files, so removing a line below brings that style back. Every styles/<slug>.py ends by calling keep().

The reasons are short on purpose:
  dated      a look from an older trend (bevels, gradients for their own sake, ribbons, neon, skeuomorphic parts)
  = <id>     the same idea as the style named, which stays
  variation  the reference look with one small change (denser, roomier, a frame, an underline)
  elsewhere  another component of the gallery is the home of this
"""
import re


RETIRED = {
    "button": {
        "bevel": "dated", "neumorphic": "dated", "fab": "dated", "shine-sweep": "dated",
        "pill": "variation of solid", "split-action": "elsewhere: Split buttons", "toggle-press": "elsewhere: Toggles",
        "slide-fill": "= liquid-fill", "split-reveal": "= liquid-fill", "water-drop": "= ripple", "burst": "= like",
        "elastic": "= jelly", "cursor-glow": "= magnetic", "gradient-border": "= border-chase",
        "success-swap": "= progress-morph",
    },
    "accordion": {"card": "variation of hairline", "minimal": "variation of hairline", "faq": "= numbered-faq",
                  "timeline-dots": "= cascade", "water-drop": "= jelly"},
    "appbar": {"surface": "variation of quiet", "spring-underline": "= route-progress"},
    "avatar": {"gradient": "dated", "neutral": "variation of mono", "presence-set": "= the looks, which show presence",
               "hexagon-clip": "dated", "stack-overflow": "= fan-out", "pixel-face": "dated", "pressable": "variation of soft"},
    "badge": {"plain": "variation of dot", "status-trio": "= soft", "new-ribbon": "dated", "gradient-pro": "dated",
              "overflow-count": "elsewhere: Avatars", "icon-count": "= jelly"},
    "bottomnav": {"water-drop": "= jelly"},
    "breadcrumb": {"underlined": "variation of classic", "bar": "variation of classic"},
    "alert": {"plain": "variation of outline", "success-check": "= soft", "banner-maintenance": "= banner-offline",
              "compact-pill": "elsewhere: Toasts"},
    "bulk": {"minimal": "variation of neutral"},
    "calendar": {"cards": "variation of ruled", "tiles": "variation of ruled"},
    "carousel": {"minimal": "variation of classic", "soft": "variation of classic"},
    "chat": {"stack": "variation of classic", "minimal": "variation of flat"},
    "checkbox": {"rounded": "variation of classic", "ink": "variation of classic", "task-list": "= strike-through",
                 "toggle-chips": "elsewhere: Chips", "segmented-pills": "elsewhere: Segmented controls",
                 "water-radio": "= water-drop", "elastic": "= jelly", "ripple": "= water-drop", "success-morph": "= shape-shift"},
    "card": {"elevated": "variation of outline", "empty-state": "elsewhere: Empty states", "pricing-plan": "elsewhere: Pricing cards",
             "stat-delta": "elsewhere: Stats", "progress-bar": "elsewhere: Meters", "list-row": "elsewhere: List rows",
             "notification": "elsewhere: Notifications"},
    "chips": {"soft": "variation of outlined", "compact": "variation of outlined"},
    "code": {"compact": "variation of outline", "large": "variation of outline", "slots": "variation of boxes"},
    "colorpicker": {"soft": "variation of outline", "underline": "variation of outline"},
    "comments": {"compact": "variation of thread"},
    "composer": {"minimal": "variation of bar"},
    "countdown": {"strip": "variation of tiles"},
    "datepicker": {"soft": "variation of outline", "compact": "variation of outline", "underline": "variation of outline"},
    "description": {"card": "variation of plain"},
    "drawer": {"tinted": "variation of classic"},
    "empty": {"card": "variation of plain", "tinted": "variation of plain", "dashed-tile": "= dashed",
              "drop-zone": "elsewhere: File upload", "folder-shape": "= soft-landing", "inbox-tray": "= cleared"},
    "filter": {"soft": "variation of plain", "underline": "variation of plain"},
    "form": {"card": "variation of classic"},
    "inline": {"mono": "variation of record"},
    "input": {"float-filled": "variation of float-outline", "inline-edit": "elsewhere: Inline edit", "mono-token": "= mono",
              "code-boxes": "elsewhere: Code inputs", "pill-search": "elsewhere: Search bar"},
    "kanban": {"elevated": "variation of lanes"},
    "lightbox": {"polaroid": "dated", "frosted": "variation of dark"},
    "list": {"boxed": "variation of hairline", "rail": "variation of hairline"},
    "loader": {"ink": "variation of accent", "soft": "variation of accent", "hairline": "variation of accent",
               "subtle": "variation of accent", "dual-ring": "= ring", "bar-striped": "dated",
               "typing-bubble": "elsewhere: Chat bubbles", "skeleton-lines": "= skeleton-card"},
    "menu": {"dense": "variation of classic", "elevated": "variation of classic", "native": "variation of classic",
             "radio-sort": "= water-drop"},
    "meter": {"card": "variation of accent", "compact": "variation of accent", "native": "variation of accent",
              "spring-fill": "= target-burst"},
    "modal": {"divided": "variation of classic", "soft": "variation of classic", "side-drawer": "elsewhere: Drawers",
              "image-band": "dated"},
    "notifications": {"page": "variation of panel", "rail": "variation of panel"},
    "number": {"soft": "variation of outline", "head-shake": "= limit-bounce"},
    "pagination": {"soft": "variation of classic", "outline": "variation of classic", "dense-footer": "= table-footer",
                   "range-arrows": "= table-footer", "infinite-sentinel": "= load-more", "water-drop": "= jelly"},
    "palette": {"compact": "variation of classic", "minimal": "variation of classic"},
    "password": {"soft": "variation of outline", "reset": "= change"},
    "permissions": {"card": "variation of ruled", "banded": "variation of grid"},
    "phone": {"soft": "variation of outline", "mono": "variation of outline"},
    "pricing": {"soft": "variation of classic"},
    "radio": {"ring": "variation of classic", "ink": "variation of classic", "tile": "variation of card", "delivery": "= soft"},
    "rating": {"ink": "variation of classic", "accent": "variation of classic"},
    "searchbar": {"trigger": "= pill", "table-filter": "variation of classic"},
    "segmented": {"ink": "variation of outlined", "soft": "variation of classic", "units": "variation of outlined"},
    "select": {"soft": "variation of outline", "quiet": "variation of outline", "mono": "variation of outline"},
    "sidenav": {"surface": "variation of quiet", "water-drop": "= jelly"},
    "slider": {"soft": "variation of accent", "ink": "variation of hairline", "water-drop": "= jelly"},
    "split": {"dense": "variation of classic", "ink": "variation of gapped", "water-drop": "= jelly"},
    "stat": {"soft": "variation of outline", "divided": "variation of outline", "goal-burst": "= goal-meter"},
    "stepper": {"ink": "variation of classic", "soft": "variation of classic", "chevron-arrows": "dated",
                "mobile-compact": "= wizard-header", "milestone-line": "= order-tracker", "timeline-dates": "= rail-substeps",
                "water-fill": "= classic", "burst-finish": "= bars"},
    "table": {"boxed": "variation of grid", "pricing-compare": "elsewhere: Pricing cards", "status-pills": "= the looks, which show status"},
    "tabs": {"ink-bar": "variation of underline", "gradient-underline": "dated", "slide-segment": "elsewhere: Segmented control",
             "icon-segment": "= icon-only", "pill-pair": "= pill", "water-drop": "= pill"},
    "tags": {"soft": "variation of outline", "mono": "variation of outline", "slide-from-field": "= drop-in"},
    "time": {"soft": "variation of outline", "compact": "variation of outline", "mono": "variation of outline"},
    "timeline": {"compact": "variation of rail", "tinted": "variation of rail"},
    "toast": {"soft": "variation of classic", "water-drop": "= jelly"},
    "toggle": {"material": "dated", "inset": "dated", "neon-glow": "dated", "hairline": "variation of outlined",
               "water-drop": "= jelly", "stretch-thumb": "= jelly"},
    "toolbar": {"dense": "variation of quiet", "water-drop": "= jelly"},
    "tooltip": {"compact": "variation of dark", "dark-compact": "variation of dark", "soft": "variation of light",
                "popover": "elsewhere: Popovers", "coachmark": "elsewhere: Coachmarks", "step-counter": "elsewhere: Coachmarks",
                "water-drop": "= jelly"},
    "tree": {"outline": "variation of classic", "minimal": "variation of classic"},
    "upload": {"soft": "variation of dashed", "accent": "variation of dashed", "panel": "variation of dashed"},
}


_WORDS = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen", "twenty"]


def keep(slug, styles, model=None, component=None):
    """The styles of one component without its retired ones. The model's looks and families, the component's
    family list and the count of looks its blurb names all follow, so nothing on the page speaks of a style
    that is no longer there. An id that is not a style of the component is an error, not a silent no-op."""
    gone = RETIRED.get(slug, {})
    if not gone:
        return list(styles)
    have = {s["id"] for s in styles}
    unknown = sorted(set(gone) - have)
    if unknown:
        raise ValueError(f"_retired.py: {slug} has no style {', '.join(unknown)}")
    out = [s for s in styles if s["id"] not in gone]
    if model is not None and hasattr(model, "LOOKS"):
        before = len(model.LOOKS)
        model.LOOKS = [L for L in model.LOOKS if L["id"] not in gone]
        after = len(model.LOOKS)
        if hasattr(model, "FAMILIES"):
            left = {L.get("family") for L in model.LOOKS}
            model.FAMILIES = [f for f in model.FAMILIES if f in left]
        if component is not None and after != before and component.get("blurb") and before < len(_WORDS):
            component["blurb"] = re.sub(rf"\b{_WORDS[before]} looks\b", f"{_WORDS[after]} looks", component["blurb"])
    if component is not None and component.get("families"):
        left = {s["family"] for s in out}
        component["families"] = [f for f in component["families"] if f in left]
    return out
