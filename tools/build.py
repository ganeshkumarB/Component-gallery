#!/usr/bin/env python3
"""Build Kalai Kit into docs/ (GitHub Pages serves that folder).

    python3 tools/build.py            # all components
    python3 tools/build.py button     # one component (plus the entry redirect)

Reads styles/*.py (see styles/SCHEMA.md) and src/ (frame CSS, JS, fonts). Output:
    docs/index.html                   Discover, the front page
    docs/components/index.html        moved: sends old links to the list on the front page
    docs/<slug>/index.html            one page per component
    docs/<slug>/styles.css            every style of that component, copy-ready
    docs/assets/…                     frame assets
"""
import html as H
import importlib.util
import json
import re
import shutil
import sys
import time
from pathlib import Path

import behaviour
import rounding
import history
import complete
import templates
import tpl
import backgrounds
import ai_catalog
import icons
import tokens
import sunny_facts
import doc_counts
import illus
import sync_sunny
import vibes
import a11y

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT, STYLES = ROOT / "src", ROOT / "docs", ROOT / "styles"
VER = str(int(time.time()))
TOKENS = tokens.load()
FRAME_BG = {"light": "#ffffff", "dark": "#0a0a0b"}  # the frame's page colour, --kt-page in gallery.css


def load_changelog():
    """changelog.json: releases newest first, each with dated entries typed Added / Changed / Fixed / Removed."""
    data = json.loads((ROOT / "changelog.json").read_text())["releases"]
    seen = []
    for r in data:
        v = r["version"]
        if not re.fullmatch(r"\d+\.\d+\.\d+", v) or v in seen:
            raise ValueError(f"changelog: bad or repeated version {v!r}")
        if seen and tuple(map(int, v.split("."))) >= tuple(map(int, seen[-1].split("."))):
            raise ValueError(f"changelog: {v} must be older than {seen[-1]} (newest first)")
        seen.append(v)
        for e in r["entries"]:
            if e["type"] not in CHANGE_TYPES:
                raise ValueError(f"changelog {v}: type {e['type']!r} not in {CHANGE_TYPES}")
    return data


CHANGE_TYPES = ("Added", "Changed", "Fixed", "Removed")
CHANGES = load_changelog()
VERSION = CHANGES[0]["version"]


def vid(v):
    return "v" + v.replace(".", "-")


def updated_in(slug):
    """The newest release that names this component, or None."""
    return next((r for r in CHANGES if any(slug in e.get("components", []) or "*" in e.get("components", []) for e in r["entries"])), None)

SITE = dict(
    name="Kalai Kit",
    tagline="Copy-paste UI styles. Plain HTML and CSS, no framework.",
    description="A gallery of UI component styles you can copy and paste: buttons, inputs, toggles, cards, badges and more. Plain HTML and CSS, light and dark, with focus and reduced-motion states built in.",
    url="https://gallery.ganeshuxcraft.in/",  # GitHub Pages custom domain (docs/CNAME); the github.io address forwards here
    author="Ganeshkumar B",
    author_url="https://ganeshuxcraft.in/portfolio.html",
    repo="https://github.com/ganeshkumarB/Component-gallery",
    # Usage numbers (assets/js/track.js): a GoatCounter site code ("ui-gallery" for ui-gallery.goatcounter.com). No cookies,
    # no personal data. Empty: nothing is loaded and nothing is sent; events are only kept in memory for the page.
    analytics="",
    # The server behind "Describe it" (ai/README.md): the address `npx wrangler deploy` prints, with its closing slash.
    # Empty: the page still finds styles by the words typed, and doesn't offer screenshots.
    ai="",
    # Optional sign in with Google (assets/js/account.js; setup in account/README.md): the web app settings Firebase
    # shows for the project, e.g. dict(apiKey="...", authDomain="<project>.firebaseapp.com", projectId="<project>", appId="...").
    # They are public by design: what protects the data is account/firestore.rules. Empty: no button, no script, and
    # the privacy page leaves the sign-in section out.
    signin={},
    # The WhatsApp channel people are invited to follow: in the sign-in panel (above the Google button) and the footer.
    # followers is typed by hand, WhatsApp gives no number to read; 0 leaves the count out.
    channel=dict(url="https://whatsapp.com/channel/0029Vb9WydJKrWR2W2HZjy1a", followers=0),
)
BUILD_DAY = time.strftime("%Y-%m-%d")  # what an unreleased version's additions are dated, until its release has a date
# Sidebar groups (label, slugs). ORDER below still decides sequence inside a group; the first component is where the site opens.
GROUPS = [
    ("Actions", ["button", "split", "toolbar", "richtext", "menu", "pagination", "tabs", "stepper", "accordion"]),
    ("Navigation", ["appbar", "megamenu", "sidenav", "breadcrumb", "bottomnav", "palette"]),
    ("Forms", ["input", "searchbar", "number", "select", "tags", "phone", "code", "datepicker", "time", "colorpicker", "password", "checkbox", "radio", "toggle", "segmented", "chips", "rating", "seats", "slider", "upload", "signature", "form"]),
    ("Surfaces", ["card", "pricing", "testimonial", "ticket", "carousel", "table", "modal", "drawer", "popover", "alert", "toast", "consent"]),
    ("Media", ["lightbox", "video", "audio", "cropper"]),
    ("Display", ["badge", "avatar", "stat", "tooltip", "coachmark", "loader", "meter", "countdown", "weather", "empty"]),
    ("Data", ["filter", "bulk", "tree", "files", "description", "compare", "list", "timeline", "gantt", "calendar", "orgchart", "mindmap", "mappins"]),
    ("Workflows", ["chat", "composer", "comments", "notifications", "inline", "permissions", "settings", "onboarding", "kanban", "cart", "invoice"]),
]
ORDER = ["button", "split", "toolbar", "richtext", "input", "searchbar", "number", "select", "tags", "phone", "code", "datepicker", "time", "colorpicker", "password", "checkbox", "radio", "toggle", "segmented", "chips", "rating", "seats", "slider", "upload", "signature", "form", "tabs", "menu", "pagination", "stepper", "accordion", "sidenav", "breadcrumb", "bottomnav", "palette", "card", "pricing", "testimonial", "ticket", "carousel", "lightbox", "video", "audio", "cropper", "table", "modal", "drawer", "popover", "alert", "toast", "consent", "badge", "avatar", "stat", "tooltip", "coachmark", "loader", "meter", "countdown", "weather", "empty", "filter", "bulk", "tree", "files", "description", "compare", "list", "timeline", "gantt", "calendar", "orgchart", "mindmap", "mappins", "appbar", "megamenu", "inline", "permissions", "settings", "notifications", "chat", "composer", "comments", "onboarding", "kanban", "cart", "invoice"]

# Small inline icons for the frame (16px, stroke).
ICO = {
    "pause": '<path d="M7 4.5v11M13 4.5v11"/>',
    "play": '<path d="M6.5 4.5v11l9-5.5z"/>',
    "copy": '<path d="M8 8h9v9H8z"/><path d="M5 12H4V4h8v1"/>',
    "figma": '<path d="M7 2h3v5H7a2.5 2.5 0 0 1 0-5z"/><path d="M10 2h3a2.5 2.5 0 0 1 0 5h-3z"/><path d="M7 7h3v5H7a2.5 2.5 0 0 1 0-5zM10 9.5a2.5 2.5 0 1 1 5 0 2.5 2.5 0 0 1-5 0zM7 12h3v2.5A2.5 2.5 0 1 1 7 12z"/>',
    "code": '<path d="m7 7-4 5 4 5"/><path d="m13 7 4 5-4 5"/>',
    "sun": '<circle cx="10" cy="10" r="3.5"/><path d="M10 2v2M10 16v2M2 10h2M16 10h2M4.3 4.3l1.4 1.4M14.3 14.3l1.4 1.4M4.3 15.7l1.4-1.4M14.3 5.7l1.4-1.4"/>',
    "moon": '<path d="M16.5 12.5A7 7 0 0 1 7.5 3.5a7 7 0 1 0 9 9Z"/>',
    "github": '<path d="M10 2a8 8 0 0 0-2.5 15.6c.4 0 .5-.2.5-.4v-1.5c-2.2.5-2.7-1-2.7-1-.4-.9-.9-1.2-.9-1.2-.7-.5.1-.5.1-.5.8.1 1.2.8 1.2.8.7 1.3 1.9.9 2.4.7 0-.5.3-.9.5-1.1-1.8-.2-3.6-.9-3.6-4a3 3 0 0 1 .8-2.1 3 3 0 0 1 .1-2.1s.7-.2 2.2.8a7.6 7.6 0 0 1 4 0c1.5-1 2.2-.8 2.2-.8.4 1 .2 1.8.1 2.1a3 3 0 0 1 .8 2.1c0 3.1-1.9 3.8-3.6 4 .3.3.5.7.5 1.4v2.2c0 .2.1.5.6.4A8 8 0 0 0 10 2Z"/>',
    "arrow": '<path d="M4 10h12"/><path d="m11 5 5 5-5 5"/>',
    "back": '<path d="M16 10H4"/><path d="m9 5-5 5 5 5"/>',
    "search": '<circle cx="9" cy="9" r="5.5"/><path d="m13 13 4 4"/>',
    "x": '<path d="m5 5 10 10M15 5 5 15"/>',
    "menu": '<path d="M3.5 6h13M3.5 10h13M3.5 14h13"/>',
    "sliders": '<path d="M3 6h9M16 6h1M3 14h2M9 14h8"/><circle cx="14" cy="6" r="2"/><circle cx="7" cy="14" r="2"/>',
    "check": '<path d="m4 10 4 4 8-8"/>',
    "replay": '<path d="M4 10a6 6 0 1 0 1.8-4.3"/><path d="M4 3v3.5h3.5"/>',
    "clock": '<circle cx="10" cy="10" r="7.5"/><path d="M10 5.8V10l2.8 1.8"/>',
    "link": '<path d="M8.5 11.5a3.5 3.5 0 0 0 5 0l2.5-2.5a3.5 3.5 0 0 0-5-5l-1 1"/><path d="M11.5 8.5a3.5 3.5 0 0 0-5 0L4 11a3.5 3.5 0 0 0 5 5l1-1"/>',
    "rows": '<path d="M7 5.5h10M7 10h10M7 14.5h10M3.5 5.5h.01M3.5 10h.01M3.5 14.5h.01"/>',
    "star": '<path d="m10 2.9 2.2 4.5 4.9.7-3.6 3.5.9 4.9-4.4-2.3-4.4 2.3.9-4.9-3.6-3.5 4.9-.7z"/>',
    "download": '<path d="M10 3v10"/><path d="m6 9 4 4 4-4"/><path d="M4 17h12"/>',
    "g-actions": '<path d="M7.5 7.5 16 10.6l-3.8 1.6-1.6 3.8z"/><path d="M3.5 3.5 5 5M7.5 2.5v2M2.5 7.5h2"/>',
    "g-navigation": '<circle cx="10" cy="10" r="7.5"/><path d="m12.9 7.1-1.7 4.1-4.1 1.7 1.7-4.1z"/>',
    "g-forms": '<rect x="2.5" y="5" width="15" height="10" rx="2"/><path d="M6 8.5v3"/>',
    "g-surfaces": '<path d="M10 2.5 17.5 6.5 10 10.5 2.5 6.5z"/><path d="m2.5 10.5 7.5 4 7.5-4"/>',
    "g-display": '<rect x="2.5" y="3.5" width="15" height="13" rx="2"/><circle cx="7.5" cy="8" r="1.5"/><path d="m17.5 13-4-4-7 7.5"/>',
    "g-data": '<rect x="2.5" y="3.5" width="15" height="13" rx="2"/><path d="M2.5 8.5h15M7.5 8.5v8"/>',
    "g-workflows": '<circle cx="5" cy="5" r="2"/><circle cx="15" cy="15" r="2"/><path d="M5 7v4.5A3.5 3.5 0 0 0 8.5 15H13"/>',
    "g-mascots": '<circle cx="10" cy="10" r="7.5"/><path d="M7 11.6c.8 1.1 1.8 1.7 3 1.7s2.2-.6 3-1.7"/><path d="M7.6 8.2h.01M12.4 8.2h.01"/>',
    "sound": '<path d="M3.5 8v4h3l4 3.5v-11L6.5 8z"/><path d="M13.5 7.5a3.5 3.5 0 0 1 0 5M15.6 5.4a6.5 6.5 0 0 1 0 9.2"/>',
    "g-icons": '<circle cx="6.5" cy="6.5" r="3"/><rect x="11" y="3.5" width="6" height="6" rx="1.2"/><path d="M6.5 11.2 9.6 16.8H3.4Z"/><path d="M14 11.5v5.5M11.25 14.25h5.5"/>',
    "g-describe": '<path d="M3.5 4.5h13v9H9.8L6.5 16.5v-3h-3z"/><path d="M7 8h6M7 10.5h3.5"/>',
    "g-backgrounds": '<rect x="2.5" y="3.5" width="15" height="13" rx="2.5"/><circle cx="7.5" cy="8.5" r="2.6"/><path d="M11 16.5a5 5 0 0 1 6.5-4.8"/>',
    "g-templates": '<rect x="2.5" y="3" width="15" height="14" rx="2"/><path d="M2.5 7.5h15M8 7.5V17"/>',
    "chev": '<path d="m8 5 5 5-5 5"/>',
    "export": '<path d="M10 12.5V3M6.5 6.5 10 3l3.5 3.5"/><path d="M4 11v4a2 2 0 0 0 2 2h8a2 2 0 0 0 2-2v-4"/>',
    "down": '<path d="m5 8 5 5 5-5"/>',
    "eye": '<path d="M1.8 10S5 4.5 10 4.5 18.2 10 18.2 10 15 15.5 10 15.5 1.8 10 1.8 10Z"/><circle cx="10" cy="10" r="2.4"/>',
    # the accessibility marks on a card (tools/a11y.py) and the Inspector's device preview
    "a-kb": '<rect x="2.5" y="5.5" width="15" height="9" rx="2"/><path d="M5.8 9h1M9.5 9h1M13.2 9h1M7 12h6"/>',
    "a-hc": '<circle cx="10" cy="10" r="6.5"/><path d="M10 3.5a6.5 6.5 0 0 1 0 13z" fill="currentColor" stroke="none"/>',
    "a-rm": '<circle cx="10" cy="10" r="6.5"/><path d="M8.2 7.6v4.8M11.8 7.6v4.8"/>',
    "dev-phone": '<rect x="6" y="2.5" width="8" height="15" rx="2"/><path d="M9 14.8h2"/>',
    "dev-tablet": '<rect x="4" y="2.5" width="12" height="15" rx="2"/><path d="M9 14.8h2"/>',
    "dev-desktop": '<rect x="2.5" y="4" width="15" height="10" rx="1.5"/><path d="M7.5 17h5M10 14v3"/>',
    "grid": '<rect x="3" y="3" width="6" height="6" rx="1.5"/><rect x="11" y="3" width="6" height="6" rx="1.5"/><rect x="3" y="11" width="6" height="6" rx="1.5"/><rect x="11" y="11" width="6" height="6" rx="1.5"/>',
}


# One small drawing per component, for the left list: the component's own outline, in the icon grid of ICO (20 x 20, stroked).
COMP_ICO = {
    "all": '<path d="m10 3 7 3.5-7 3.5-7-3.5z"/><path d="M3.5 10.2 10 13.5l6.5-3.3M3.5 13.7 10 17l6.5-3.3"/>',
    # Actions
    "button": '<rect x="2.5" y="6" width="15" height="8" rx="4"/><path d="M7 10h6"/>',
    "split": '<rect x="2.5" y="6" width="15" height="8" rx="2.5"/><path d="M11.5 6v8M13.2 9.3l1.3 1.4 1.3-1.4M5.5 10h3"/>',
    "toolbar": '<rect x="2.5" y="6" width="15" height="8" rx="2.5"/><path d="M6 9v2M10 9v2M14 9v2"/>',
    "menu": '<rect x="4" y="3" width="12" height="14" rx="2.5"/><path d="M7 7.5h6M7 10h6M7 12.5h3.5"/>',
    "pagination": '<path d="M6 6.5 3 10l3 3.5M14 6.5l3 3.5-3 3.5"/><circle cx="10" cy="10" r="1.5"/>',
    "tabs": '<path d="M2.5 15.5h15M4 15.5V8a2 2 0 0 1 2-2h3a2 2 0 0 1 2 2v7.5M11 9.5h3.5A1.5 1.5 0 0 1 16 11v4.5"/>',
    "stepper": '<circle cx="4.75" cy="10" r="2.25"/><circle cx="15.25" cy="10" r="2.25"/><path d="M7 10h6"/>',
    "accordion": '<rect x="3" y="3" width="14" height="4" rx="1.5"/><rect x="3" y="9.5" width="14" height="7.5" rx="1.5"/><path d="M6 13.25h5"/>',
    # Navigation
    "appbar": '<rect x="2.5" y="4" width="15" height="12" rx="2.5"/><path d="M2.5 8h15"/>',
    "sidenav": '<rect x="2.5" y="4" width="15" height="12" rx="2.5"/><path d="M7.5 4v12"/>',
    "breadcrumb": '<path d="M2.5 10h3M8.5 7l2.5 3-2.5 3M14 10h3.5"/>',
    "bottomnav": '<rect x="2.5" y="4" width="15" height="12" rx="2.5"/><path d="M2.5 11.5h15M6.5 13.75h.01M10 13.75h.01M13.5 13.75h.01"/>',
    "palette": '<rect x="2.5" y="4.5" width="15" height="11" rx="2.5"/><path d="m6 8.5 2 1.5-2 1.5M10.5 11.5H14"/>',
    # Forms
    "input": '<rect x="2.5" y="6" width="15" height="8" rx="2.5"/><path d="M6 8.5v3"/>',
    "number": '<path d="M7.75 3.5 6.25 16.5M13.75 3.5l-1.5 13M3.75 7.5h13M3.25 12.5h13"/>',
    "select": '<rect x="2.5" y="6" width="15" height="8" rx="2.5"/><path d="m11.5 9.2 1.5 1.6 1.5-1.6"/>',
    "tags": '<path d="M3 4.5A1.5 1.5 0 0 1 4.5 3h5.1a1.5 1.5 0 0 1 1.06.44l6 6a1.5 1.5 0 0 1 0 2.12l-5.1 5.1a1.5 1.5 0 0 1-2.12 0l-6-6A1.5 1.5 0 0 1 3 9.6z"/><circle cx="7" cy="7" r="1"/>',
    "phone": '<rect x="5.5" y="2.5" width="9" height="15" rx="2.5"/><path d="M9 14.5h2"/>',
    "code": '<rect x="2" y="6.5" width="4.5" height="7" rx="1.2"/><rect x="7.75" y="6.5" width="4.5" height="7" rx="1.2"/><rect x="13.5" y="6.5" width="4.5" height="7" rx="1.2"/>',
    "colorpicker": '<path d="M10 3a7 7 0 1 0 0 14c1.2 0 1.6-.9 1.2-1.8-.5-1-.1-2.2 1.2-2.2H15a2 2 0 0 0 2-2A7 7 0 0 0 10 3z"/><circle cx="6.5" cy="9" r="1"/><circle cx="9" cy="6.2" r="1"/><circle cx="12.6" cy="6.8" r="1"/>',
    "datepicker": '<rect x="3" y="4" width="14" height="13" rx="2.5"/><path d="M3 8h14M7 2.5v3M13 2.5v3"/>',
    "time": '<circle cx="10" cy="10" r="7.5"/><path d="M10 6v4h3"/>',
    "checkbox": '<rect x="3.5" y="3.5" width="13" height="13" rx="3"/><path d="m7 10.2 2.2 2.2L13.2 8"/>',
    "radio": '<circle cx="10" cy="10" r="6.5"/><circle cx="10" cy="10" r="2.5" fill="currentColor" stroke="none"/>',
    "toggle": '<rect x="2" y="5.5" width="16" height="9" rx="4.5"/><circle cx="13.5" cy="10" r="2"/>',
    "searchbar": '<circle cx="8.5" cy="8.5" r="5.5"/><path d="m17 17-4.2-4.2"/>',
    "carousel": '<rect x="5" y="4" width="10" height="9" rx="1.5"/><path d="M2.5 6v5M17.5 6v5M8 16.5h.01M10 16.5h.01M12 16.5h.01"/>',
    "rating": '<path d="M10 2.8l2.1 4.4 4.8.7-3.5 3.3.9 4.8L10 13.7 5.7 16l.9-4.8-3.5-3.3 4.8-.7z"/>',
    "segmented": '<rect x="2" y="6" width="16" height="8" rx="2.5"/><rect x="3.5" y="7.5" width="6" height="5" rx="1.5" fill="currentColor" stroke="none"/><path d="M13 10h2.5"/>',
    "chips": '<rect x="2" y="4" width="10" height="5" rx="2.5"/><rect x="8" y="11" width="10" height="5" rx="2.5"/><path d="m4.5 6.5 1.2 1.1L8 5.4"/>',
    "slider": '<path d="M2.5 10H7M12 10h5.5"/><circle cx="9.5" cy="10" r="2.5"/>',
    "upload": '<path d="M10 13V4M6.5 7.5 10 4l3.5 3.5M3.5 13v2A1.5 1.5 0 0 0 5 16.5h10a1.5 1.5 0 0 0 1.5-1.5v-2"/>',
    "form": '<rect x="3" y="3" width="14" height="4.5" rx="1.5"/><rect x="3" y="9.5" width="14" height="4.5" rx="1.5"/><path d="M11 17h6"/>',
    # Surfaces
    "card": '<rect x="3" y="3.5" width="14" height="13" rx="2.5"/><path d="M3 9h14M6 12.75h5"/>',
    "table": '<rect x="2.5" y="4" width="15" height="12" rx="2.5"/><path d="M2.5 8h15M2.5 12h15M8 8v8"/>',
    "pricing": '<rect x="2.5" y="4" width="6.5" height="12" rx="1.5"/><rect x="11" y="2.5" width="6.5" height="15" rx="1.5"/><path d="M4.5 7.5h2.5M13 6h2.5M13 9.5h2.5M4.5 10.5h2.5"/>',
    "lightbox": '<rect x="2.5" y="3.5" width="15" height="13" rx="2"/><path d="m4.5 14 3.5-4 3 3 2-2 2.5 3"/><circle cx="13" cy="7" r="1.25"/>',
    "popover": '<rect x="3" y="6.5" width="14" height="10" rx="2"/><path d="M8.5 6.5 10 4l1.5 2.5M6.5 10.5h7M6.5 13h4"/>',
    "coachmark": '<circle cx="6" cy="6" r="2.5"/><path d="M6 1.5v1M6 9.5v1M1.5 6h1M9.5 6h1"/><rect x="8.5" y="10" width="9" height="7" rx="1.5"/>',
    "modal": '<rect x="3" y="4.5" width="14" height="11" rx="2.5"/><path d="M6 8h5M11.5 12.5H14"/>',
    "drawer": '<rect x="2.5" y="4" width="15" height="12" rx="2.5"/><path d="M11.5 4v12"/>',
    "alert": '<path d="M10 3.5 17.5 16h-15z"/><path d="M10 8.5V12M10 14h.01"/>',
    "toast": '<rect x="2.5" y="6" width="15" height="8" rx="2.5"/><path d="m5.5 10 1.3 1.3L9 9M11.5 10h3"/>',
    # Display
    "badge": '<circle cx="10" cy="10" r="6.5"/><path d="M8.6 8.4 10.2 7.3v5.4"/>',
    "avatar": '<circle cx="10" cy="10" r="7.5"/><circle cx="10" cy="8.3" r="2.3"/><path d="M5.6 15.3a5 5 0 0 1 8.8 0"/>',
    "stat": '<path d="m3 14.5 4.5-4.5 3 3 6-6.5M12.5 6.5h4v4"/>',
    "tooltip": '<path d="M5 3.5h10A1.5 1.5 0 0 1 16.5 5v6a1.5 1.5 0 0 1-1.5 1.5h-3L10 15l-2-2.5H5A1.5 1.5 0 0 1 3.5 11V5A1.5 1.5 0 0 1 5 3.5z"/>',
    "loader": '<path d="M10 2.5a7.5 7.5 0 1 1-7.5 7.5"/>',
    "meter": '<path d="M3 14.5a7 7 0 0 1 14 0"/><path d="m10 14.5 3-4.5"/>',
    "countdown": '<circle cx="10" cy="11" r="6.5"/><path d="M10 7.5V11l2.5 1.5M8 2.5h4"/>',
    "password": '<rect x="2.5" y="6" width="15" height="8" rx="2"/><circle cx="6.5" cy="10" r=".9"/><circle cx="10" cy="10" r=".9"/><circle cx="13.5" cy="10" r=".9"/>',
    "empty": '<path d="M3 11.5 5.2 5a1.5 1.5 0 0 1 1.4-1h6.8a1.5 1.5 0 0 1 1.4 1L17 11.5v3a1.5 1.5 0 0 1-1.5 1.5h-11A1.5 1.5 0 0 1 3 14.5z"/><path d="M3 11.5h4l1 2h4l1-2h4"/>',
    # Data
    "filter": '<path d="M3 4.5h14l-5.5 6.5v4.5l-3 1.5V11z"/>',
    "bulk": '<path d="m3 6 1.5 1.5L7 5M3 13l1.5 1.5L7 12M10 6.5h7M10 13.5h7"/>',
    "tree": '<path d="M5 3.5V14h6M5 8h6"/><rect x="11" y="6" width="6" height="4" rx="1"/><rect x="11" y="12" width="6" height="4" rx="1"/>',
    "description": '<path d="M3 6h4M10 6h7M3 10h4M10 10h7M3 14h4M10 14h5"/>',
    "list": '<path d="M7 5.5h10M7 10h10M7 14.5h10M3.5 5.5h.01M3.5 10h.01M3.5 14.5h.01"/>',
    "timeline": '<path d="M5 2.5v1.7M5 7.8v3.4M5 14.8v2.7M9 6h8M9 13h6"/><circle cx="5" cy="6" r="1.8"/><circle cx="5" cy="13" r="1.8"/>',
    "calendar": '<rect x="3" y="4" width="14" height="13" rx="2.5"/><path d="M3 8h14M7.7 8v9M12.3 8v9M3 12.5h14"/>',
    # Workflows
    "chat": '<path d="M3 5.5A2.5 2.5 0 0 1 5.5 3h6A2.5 2.5 0 0 1 14 5.5v2A2.5 2.5 0 0 1 11.5 10H7l-3 2.5V10.3A2.5 2.5 0 0 1 3 8z"/><path d="M14 7.5h.5A2.5 2.5 0 0 1 17 10v2a2.5 2.5 0 0 1-1 2v2.5l-3-2h-2.5a2.5 2.5 0 0 1-2.4-1.8"/>',
    "composer": '<rect x="2.5" y="5" width="15" height="10" rx="3"/><path d="M6 10h5M14 8.5 15.5 10 14 11.5"/>',
    "comments": '<path d="M4.5 4h11A1.5 1.5 0 0 1 17 5.5v7a1.5 1.5 0 0 1-1.5 1.5H9l-4 3v-3h-.5A1.5 1.5 0 0 1 3 12.5v-7A1.5 1.5 0 0 1 4.5 4z"/>',
    "notifications": '<path d="M5.5 13.5V9a4.5 4.5 0 0 1 9 0v4.5L16 15H4zM8.5 17.5h3"/>',
    "inline": '<path d="m3.5 16.5.8-3.6 9.3-9.3a1.4 1.4 0 0 1 2 0l.8.8a1.4 1.4 0 0 1 0 2l-9.3 9.3zM11.8 5.4l2.8 2.8"/>',
    "permissions": '<rect x="4" y="9" width="12" height="8" rx="2"/><path d="M7 9V6.5a3 3 0 0 1 6 0V9"/>',
    "richtext": '<path d="M5.5 4.5h4a2.5 2.5 0 0 1 0 5h-4zM5.5 9.5h5a2.75 2.75 0 0 1 0 5.5h-5z"/><path d="M14.5 5h3M16 5v9.5"/>',
    "compare": '<rect x="2.5" y="3.5" width="15" height="13" rx="2"/><path d="M8.5 3.5v13M13 3.5v13M2.5 8h15M2.5 12h15"/>',
    "video": '<rect x="2.5" y="4" width="15" height="12" rx="2.5"/><path d="m8.5 7.5 4 2.5-4 2.5z"/>',
    "audio": '<path d="M3.5 8v4M6.75 5.5v9M10 3.5v13M13.25 6.5v7M16.5 8.5v3"/>',
    "onboarding": '<path d="m3 5 1.5 1.5L7 4M3 10l1.5 1.5L7 9"/><circle cx="5" cy="15.5" r="1.75"/><path d="M10 5.5h7M10 10.5h7M10 15.5h7"/>',
    "testimonial": '<path d="M3 4.5h14v9H9l-4 3v-3H3z"/><path d="M6.5 8h7M6.5 10.5h4"/>',
    "orgchart": '<rect x="7" y="2.5" width="6" height="4" rx="1"/><path d="M10 6.5V10M4.5 13.5V10h11v3.5"/><path d="M2.5 13.5h4v4h-4zM13.5 13.5h4v4h-4z"/>',
    "mindmap": '<circle cx="10" cy="10" r="2.5"/><path d="M7.7 9C6 8 6.5 5 3 5M7.7 11C6 12 6.5 15 3 15M12.3 9C14 8 13.5 5 17 5M12.3 11c1.7 1 1.2 4 4.7 4"/>',
    "weather": '<circle cx="7.5" cy="7" r="2.75"/><path d="M7.5 1.5v1M2 7h1M3.6 3.1l.7.7M11.4 3.1l-.7.7"/><path d="M7 16.5h7.5a2.75 2.75 0 0 0 .2-5.5 4 4 0 0 0-7.7 1 2.3 2.3 0 0 0 0 4.5z"/>',
    "mappins": '<path d="M10 17.5s5.5-5 5.5-9a5.5 5.5 0 0 0-11 0c0 4 5.5 9 5.5 9z"/><circle cx="10" cy="8.5" r="2"/>',
    "cropper": '<path d="M6 2.5V14h11.5M2.5 6H14v11.5"/>',
    "signature": '<path d="M3 12.5c2-5 3.5-7 4.5-7s.5 6.5 2 6.5 2-3 3-3 1 2.5 4.5 2.5"/><path d="M3 16.5h14"/>',
    "megamenu": '<path d="M2.5 4.5h15"/><rect x="2.5" y="8" width="15" height="9" rx="1.5"/><path d="M10 8v9"/>',
    "files": '<path d="M2.5 5.5a1 1 0 0 1 1-1h4l1.5 2h7.5a1 1 0 0 1 1 1v7.5a1 1 0 0 1-1 1h-13a1 1 0 0 1-1-1z"/>',
    "seats": '<rect x="5" y="3.5" width="10" height="8" rx="2"/><path d="M3 9v4.5h14V9M6 13.5v3M14 13.5v3"/>',
    "gantt": '<path d="M3 5h8M6.5 10h9M4.5 15h6"/>',
    "cart": '<path d="M2.5 3.5h2l2 9h8.5l1.5-6.5H5.4"/><circle cx="7.5" cy="16" r="1.25"/><circle cx="14" cy="16" r="1.25"/>',
    "invoice": '<path d="M5 2.5h10v15l-2.5-1.5L10 17.5 7.5 16 5 17.5z"/><path d="M7.5 6.5h5M7.5 9.5h5M7.5 12.5h3"/>',
    "ticket": '<path d="M2.5 6.5a1.5 1.5 0 0 1 1.5-1.5h12a1.5 1.5 0 0 1 1.5 1.5V8a2 2 0 0 0 0 4v1.5a1.5 1.5 0 0 1-1.5 1.5H4a1.5 1.5 0 0 1-1.5-1.5V12a2 2 0 0 0 0-4z"/><path d="M12.5 5.5v9" stroke-dasharray="1.5 2"/>',
    "consent": '<path d="M10 2.5a7.5 7.5 0 1 0 7.5 7.5 3.5 3.5 0 0 1-4-4 3.5 3.5 0 0 1-3.5-3.5z"/><path d="M7 8.5h.01M11 12h.01M7.5 13h.01"/>',
    "settings": '<path d="M3 6h7M14 6h3M3 14h3M10 14h7"/><circle cx="12" cy="6" r="2"/><circle cx="8" cy="14" r="2"/>',
    "kanban": '<rect x="2.5" y="3.5" width="4" height="13" rx="1.2"/><rect x="8" y="3.5" width="4" height="8" rx="1.2"/><rect x="13.5" y="3.5" width="4" height="10.5" rx="1.2"/>',
}


def comp_ico(slug):
    """The component's icon in the left list; a component without a drawing yet gets the plain control outline."""
    d = COMP_ICO.get(slug, '<rect x="2.5" y="6" width="15" height="8" rx="2.5"/>')
    return f'<svg class="ico side__ico" viewBox="0 0 20 20" aria-hidden="true" focusable="false">{d}</svg>'


def ico(name, cls="ico"):
    return f'<svg class="{cls}" viewBox="0 0 20 20" aria-hidden="true" focusable="false">{ICO[name]}</svg>'


def esc(s):
    return H.escape(str(s), quote=True)


def load_components(only=None):
    comps = []
    for p in sorted(STYLES.glob("*.py")):
        if p.stem.startswith("_"):
            continue
        spec = importlib.util.spec_from_file_location(p.stem, p)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        comp = dict(mod.COMPONENT)
        comp["styles"] = behaviour.apply(comp, list(mod.STYLES))
        for st in comp["styles"]:
            st["css"] = rounding.apply(st.get("css", ""))
        comp["model"] = getattr(mod, "MODEL", None)  # complete components (see tools/complete.py)
        comps.append(comp)
    comps.sort(key=lambda c: (ORDER.index(c["slug"]) if c["slug"] in ORDER else 99, c["slug"]))
    if only:
        comps = [c for c in comps if c["slug"] in only] or comps
    return comps


# ---------------------------------------------------------------- shell

# Plain-http visits (an old tab, a cached copy, a typed address) move to https on the gallery's own host. GitHub Pages
# also redirects, but cannot send HSTS, so a copy saved over http would otherwise stay "Not secure".
HTTPS_UP = '<script>if(location.protocol==="http:"&&location.hostname==="gallery.ganeshuxcraft.in")location.replace("https:"+location.href.slice(5))</script>'

def head(title, description, rel, extra_css="", canonical=""):
    return f'''<!DOCTYPE html>
<html lang="en" data-theme="light">
<head>
<meta charset="utf-8">
{HTTPS_UP}
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<meta name="color-scheme" content="light dark">
<meta name="theme-color" content="{FRAME_BG["light"]}" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="{FRAME_BG["dark"]}" media="(prefers-color-scheme: dark)">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:type" content="website">
{f'<link rel="canonical" href="{esc(canonical)}">' if canonical else ''}
<link rel="icon" href="{rel}assets/favicon.svg" type="image/svg+xml">
<script>(function(){{document.documentElement.classList.add("ug-js");try{{var t=localStorage.getItem("ug-theme");if(t==="light"||t==="dark")document.documentElement.dataset.theme=t;else if(matchMedia("(prefers-color-scheme: dark)").matches)document.documentElement.dataset.theme="dark";}}catch(e){{}}}})();</script>
<script src="{rel}assets/gate/gate.js?v={VER}" data-world="2"></script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Geist:wght@400..900&family=Geist+Mono:wght@400..500&display=swap" rel="stylesheet">
<link rel="preload" href="{rel}assets/fonts/space-grotesk-300-700-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{rel}assets/css/theme.css?v={VER}">
<link rel="stylesheet" href="{rel}assets/css/gallery.css?v={VER}">
{f'<meta name="ug-analytics" content="{esc(SITE["analytics"])}">' if SITE.get("analytics") else ''}
<script src="{rel}assets/js/track.js?v={VER}" defer></script>
{f"""<meta name="ug-signin" data-rel="{rel}" data-channel="{esc(SITE["channel"]["url"])}" data-followers="{int(SITE["channel"].get("followers") or 0)}" content="{esc(json.dumps(SITE["signin"], separators=(",", ":")))}">
<script src="{rel}assets/js/account.js?v={VER}" defer></script>""" if SITE.get("signin") else ''}
<script src="{rel}assets/js/search.js?v={VER}" defer></script>
<script src="{rel}assets/js/theme.js?v={VER}" defer></script>
{extra_css}</head>
<body>
<a class="skip" href="#main">Skip to content</a>
'''


def short(comp):
    """Nav label: the first noun of the name ("Checkboxes & radios" → "Checkboxes", "Text inputs" → "Inputs")."""
    return comp.get("short") or comp["name"].split(" & ")[0].replace("Text inputs", "Inputs")


def group_of(slug):
    return next((label for label, slugs in GROUPS if slug in slugs), None)


def title_tile(slug):
    """The group's icon in a tinted tile, beside a component page's title."""
    g = group_of(slug)
    return f'<span class="head__tile" aria-hidden="true">{ico("g-" + g.lower())}</span>' if g else ""


# Mascots page (kept at its address; no menu leads to it, the mascots have a gallery of their own): the portfolio's two characters and every emotion each has (art and CSS copied from portfolio-motion).
# The names are the keys of EMOTIONS in assets/sunny/sunny.js and puppy.js, in their order.
MASCOTS = [
    ("sunny", "Sunny", "A little sun with a sprout, the site's companion.",
     ["happy", "surprised", "curious", "wink", "sleepy", "shy", "excited", "dizzy", "angry", "sad", "love", "cool", "laugh", "whoa", "bored", "proud", "blush", "focused", "relaxed", "confused"]),
    ("puppy", "Puppy", "Sunny's sidekick, drawn in Figma and traced to vector.",
     ["happy", "curious", "surprised", "sleepy", "excited", "sad", "shy", "love", "proud", "dizzy", "scared", "mischievous", "confused"]),
]

PAGE_NAMES = {"icons": "Icons", "mascots": "Mascots", "home": "All components", "templates": "Page templates", "backgrounds": "Backgrounds", "changelog": "Changelog", "collection": "Your collection"}


# Pages that sit under Components in the top bar and show the component list beside them; every other page is full width.
SECTIONS = [("components", "Components"), ("templates", "Templates"), ("icons", "Icons"), ("backgrounds", "Backgrounds"), ("collection", "Collection")]
# Secondary pages: one Explore menu in the top bar, plain rows in the narrow Menu sheet. Only pages that exist are listed.
EXPLORE = [("describe", "Describe it", "g-describe"), ("design-tokens", "Design tokens", "sliders"), ("accessibility", "Accessibility", "eye"), ("guidelines", "Guidelines", "rows"),
           ("changelog", "Changelog", "clock"), ("quiz", "Which component fits?", "check")]


def section_of(current, comps):
    if current == "home" or any(c["slug"] == current for c in comps):
        return "components"
    return current if current in dict(SECTIONS) else None


def topbar(rel, comps, current):
    """Component pages only: Components › group › component, above the page title."""
    comp = next((c for c in comps if c["slug"] == current), None)
    if not comp:
        return ""
    home = rel or "./"
    sep = ico("chev", "ico top__sep")
    crumbs = [f'<a href="{rel or './'}">Components</a>']
    g = group_of(current)
    if g:
        crumbs.append(f'<a href="{rel or './'}#{g.lower()}">{esc(g)}</a>')
    crumbs.append(f'<span aria-current="page">{esc(comp["name"])}</span>')
    return f'<div class="top"><nav class="top__crumbs" aria-label="Breadcrumb">{sep.join(crumbs)}</nav></div>'


# before the first paint: the groups left open and how far the column was scrolled carry over to the next page, so it stands still
SIDE_KEEP = """(function(){var s=document.getElementById("ug-side"),g=s.querySelectorAll(".side__grp"),K="ug-side",k=s.querySelector(".side__nav a").textContent,v={};try{v=JSON.parse(sessionStorage.getItem(K)||"{}")}catch(e){}
g.forEach(function(d){var n=d.firstChild.firstChild.data;if((v.o||[]).indexOf(n)>-1)d.open=true});if(innerWidth>=1024&&v.y&&v.k===k)s.scrollTop=v.y;
addEventListener("pagehide",function(){var o=[];g.forEach(function(d){if(d.open)o.push(d.firstChild.firstChild.data)});try{sessionStorage.setItem(K,JSON.stringify({o:o,k:k,y:innerWidth>=1024?s.scrollTop:0}))}catch(e){}})})();"""


def side_own(rel, current, own=()):
    """The column's list on the pages that aren't about components: what this section holds, in the component list's own rows.
    Templates and Icons list what they show; the Explore pages list each other, with the open one's parts under it."""
    row = lambda href, name, n="", cur="", more="": f'<li><a href="{href}"{cur}{more}><span>{esc(name)}</span>{f"""<span class="side__n">{n}</span>""" if n != "" else ""}</a></li>'
    page = ' aria-current="page"'
    parts = "".join(row(*o) for o in own)
    if current in ("templates", "icons"):
        name, n = ("All templates", len(own)) if current == "templates" else ("All icons", f"{len(icons.icons()):,}")
        inside = any(o[3:4] and o[3] for o in own)
        top = row(("../" if inside else "#main") if current == "templates" else "#", name, n, "" if inside else page, ' data-side-cat=""' if current == "icons" else "")
        return f'<ul class="side__top">{top}</ul><ul class="side__items">{parts}</ul>'
    if current == "backgrounds":
        return f'<ul class="side__top">{row("#main", "All backgrounds", len(own), page)}</ul><ul class="side__items">{parts}</ul>'
    if current in dict((k, n) for k, n, _ in EXPLORE):
        return '<ul class="side__items side__items--first">' + "".join(
            row(f"{rel}{k}/", n, "", page if k == current else "") + (f'<li><ul class="side__parts">{parts}</ul></li>' if k == current and own else "") for k, n, _ in EXPLORE) + "</ul>"
    return ""


def page_crumbs(rel, *names):
    """The line above a page's title, where a component page has its group: the title starts at one height on every page."""
    return (f'<nav class="cph__crumbs" aria-label="Breadcrumb"><a href="{rel or "./"}">{esc(SITE["name"])}</a>'
            + "".join(f'<span aria-hidden="true">/</span><span>{esc(n)}</span>' for n in names) + "</nav>")


def sidebar(rel, comps, current=None, own=()):
    """The frame of every page: brand, search and tools, then one column with the site's sections and the component list.
    On wide screens that column stands at the left of every page and the brand, search and tools sit at the page's corners;
    on narrow ones they make a bar, and the column is the Menu sheet."""
    home = rel or "./"
    sec = section_of(current, comps)
    hrefs = {"components": f"{rel or './'}", "templates": f"{rel}templates/", "icons": f"{rel}icons/", "backgrounds": f"{rel}backgrounds/", "collection": f"{rel}collection/",
             "design-tokens": f"{rel}design-tokens/", "accessibility": f"{rel}accessibility/", "guidelines": f"{rel}guidelines/",
             "changelog": f"{rel}changelog/", "quiz": f"{rel}quiz/", "describe": f"{rel}describe/"}
    SEC_ICO = {"components": "grid", "templates": "g-templates", "icons": "g-icons", "backgrounds": "g-backgrounds", "collection": "star"}
    def seclink(k, name):
        cur = ' aria-current="page"' if k == sec else ""
        if k == "collection":
            return f'<a href="{hrefs[k]}"{cur} data-saved-link>{ico(SEC_ICO[k], "ico side__si")}<span>{name}</span><span class="side__count" data-saved-count hidden></span></a>'
        return f'<a href="{hrefs[k]}"{cur}>{ico(SEC_ICO[k], "ico side__si")}<span>{name}</span></a>'

    def explink(k, name, icon):
        cur = ' aria-current="page"' if k == current else ""
        ver = f'<span class="nav__ver">{VERSION}</span>' if k == "changelog" else ""
        return f'<a href="{hrefs[k]}"{cur}>{ico(icon, "ico side__si")}<span>{name}</span>{ver}</a>'

    def link(c):
        cur = ' aria-current="page"' if current == c["slug"] else ""
        return f'<li><a href="{rel}{c["slug"]}/"{cur}>{comp_ico(c["slug"])}<span>{esc(short(c))}</span><span class="side__n">{len(c["styles"])}</span></a></li>'
    by_slug = {c["slug"]: c for c in comps}
    groups = []
    for label, slugs in GROUPS:
        items = [by_slug[x] for x in slugs if x in by_slug]
        if items:
            groups.append((label, items))
    rest = [c for c in comps if not any(c["slug"] in sl for _, sl in GROUPS)]
    if rest:
        groups.append(("Other", rest))
    hcur = ' aria-current="page"' if current == "home" else ""
    nav = f'<ul class="side__top"><li><a href="{rel or './'}"{hcur}>{comp_ico("all")}<span>All components</span><span class="side__n">{len(comps)}</span></a></li></ul>' + "".join(
        f'<details class="side__grp"{" open" if any(c["slug"] == current for c in items) else ""}><summary class="side__label">{esc(label)}<span class="side__n">{len(items)}</span></summary><ul>{"".join(link(c) for c in items)}</ul></details>'
        for label, items in groups)
    menu = ('<nav class="side__sections" aria-label="Site"><ul>' + "".join(f"<li>{seclink(k, n)}</li>" for k, n in SECTIONS) +
            "".join(f'<li class="side__sheet">{explink(*e)}</li>' for e in EXPLORE) + "</ul></nav>")
    here = " is-here" if current in [e[0] for e in EXPLORE] else ""
    explore = (f'<li><details class="tb__more{here}" data-explore><summary>Explore{ico("down")}</summary><div class="tb__pop">' + "".join(explink(*e) for e in EXPLORE) +
               f'<button type="button" data-tp-jump>{ico("eye", "ico side__si")}<span>Vision simulation</span></button></div></details></li>')
    out = (f'<div class="side__kit"><p class="side__kit-h">The kit</p><p class="side__kit-p">Every look, the design tokens and the page templates in one zip. MIT licensed.</p>'
           f'<a class="top__kit" href="{rel}ui-gallery-kit.zip" download>{ico("download")}<span>Download the kit</span></a>'
           f'<a class="side__kit-fig" href="{rel}figma-plugin.zip" download>Get the Figma plugin</a></div>'
           f'<div class="side__out">'
           f'<a class="top__home" href="https://ganeshuxcraft.in/?w=2">{ico("back")}<span>All worlds</span></a>'
           f'<a class="top__home" href="{SITE["author_url"]}">{ico("back")}<span>Portfolio</span></a>'
           f'<a class="side__btn side__sheet" href="{SITE["repo"]}" rel="noopener" aria-label="Source on GitHub">{ico("github")}</a></div>')
    mine = side_own(rel, current, own)
    if current == "collection":   # what you save comes from the components, so they stand under it
        nav = f'<ul class="side__top side__only"><li><a href="./" aria-current="page"><span>Your collection</span></a></li></ul>' + nav
    return f'''<header class="nav nav--rail">
  <a class="nav__brand" href="{home}" aria-label="{esc(SITE["name"])}, home"><img class="nav__mark" src="{rel}assets/clay/world.webp" width="128" height="124" alt=""><span>{esc(SITE["name"])}</span></a>
  <nav class="tb" aria-label="Site sections"><ul>{"".join(f"<li>{seclink(k, n)}</li>" for k, n in SECTIONS)}{explore}</ul></nav>
  <button class="gs-open" type="button" data-gs-open aria-label="Search" aria-haspopup="dialog" aria-keyshortcuts="/ Control+K Meta+K">{ico("search")}<span class="gs-open__text">Search</span><kbd class="gs-open__key" aria-hidden="true">/</kbd></button>
  <div class="nav__tools">
    <a class="nav__worlds nav__wide" href="https://ganeshuxcraft.in/?w=2"><img src="{rel}assets/clay/worlds.webp" width="104" height="104" alt="">All worlds</a>
    <button class="side__btn" type="button" data-tp-open aria-expanded="false" aria-controls="ug-theme" aria-label="Customize theme" title="Customize theme">{ico("sliders")}</button>
    <button class="side__btn" type="button" data-theme-toggle aria-label="Switch to dark theme" title="Theme">{ico("sun", "ico ico--sun")}{ico("moon", "ico ico--moon")}</button>
    <a class="side__btn nav__wide" href="{SITE["repo"]}" rel="noopener" aria-label="Source on GitHub" title="Source on GitHub">{ico("github")}</a>
    <button class="nav__menu" type="button" aria-expanded="false" aria-controls="ug-side" data-menu>{ico("menu", "ico nav__open")}{ico("x", "ico nav__shut")}<span>Menu</span></button>
  </div>
</header>
<div class="shell">
<div class="side" id="ug-side">
  {menu}
  {f'''<nav class="side__nav side__own" aria-label="On this page and beside it" data-side-own>{mine}</nav>''' if mine else ""}
  <nav class="side__nav{" side__lib" if mine else ""}" aria-label="Components">{nav}</nav>
  {out}
</div>
<script>{SIDE_KEEP}</script>
<div class="nav__scrim" data-menu-scrim hidden></div>
<div class="shell__main">
{search_dialog(rel)}
{theme_panel(rel, comps)}
'''



ACCENTS = [("blue", "Blue", "#2f62e8"), ("violet", "Violet", "#6e56cf"), ("teal", "Teal", "#0b7a75"), ("green", "Green", "#18794e"),
           ("orange", "Orange", "#c2410c"), ("pink", "Pink", "#c2185b"), ("graphite", "Graphite", "#30333b")]
FONTS = [("", "Geist"), ("system", "System"), ("serif", "Serif"), ("rounded", "Rounded"), ("mono", "Mono")]
def theme_pick():
    """The Theme menu: the same choice as the Theme panel's, where the styles are browsed."""
    return ('<label class="ovt__sort"><span class="ovt__lab">Theme</span><select data-theme-pick>'
            + "".join(f'<option value="{k}">{esc(n)}</option>' for k, n in THEMES) + f'</select>{ico("down")}</label>')


# the themes: one set of tokens each (src/assets/js/theme.js holds the values). Every style is drawn in whichever is picked.
THEMES = [("current", "Default"), ("crisp", "Crisp"), ("soft", "Soft"), ("glass", "Glass"), ("warm", "Warm"), ("mono", "Mono")]


def theme_reach(comps):
    """How many looks follow each theme setting: said in the panel so nobody expects every look to change."""
    looks = [s for c in comps for s in c["styles"] if s.get("look")]
    return dict(n=len(looks), others=sum(len(c["styles"]) for c in comps) - len(looks), accent=sum("var(--accent" in s["css"] for s in looks),
                density=sum("var(--density" in s["css"] for s in looks),
                rounding=sum("var(--rounding" in s["css"] for s in looks),
                lift=sum("var(--lift" in s["css"] for s in looks),
                font=sum(not re.search(r"font-family\s*:\s*(?!inherit)|font\s*:[^;]*(mono|serif|sans|Geist|ui-)", s["css"]) for s in looks))


def theme_panel(rel, comps):
    r = theme_reach(comps)
    def picks(name, items, on):
        return "".join(f'<label class="pick"><input type="radio" name="{name}" value="{v}"{" checked" if v == on else ""}><span>{esc(t)}</span></label>' for v, t in items)
    sw = "".join(f'<label class="tp__sw" title="{esc(n)}"><input type="radio" name="tp-accent" value="{h}"{" checked" if i == "blue" else ""} aria-label="{esc(n)}"><span style="--sw: {h}"></span></label>' for i, n, h in ACCENTS)
    return f'''<section class="tp" id="ug-theme" aria-labelledby="tp-title" hidden data-tp data-tp-tokens="{rel}tokens/tokens.json?v={VER}">
  <div class="tp__head"><h2 class="tp__title" id="tp-title" tabindex="-1">Theme</h2><button class="side__btn" type="button" data-tp-close aria-label="Close theme panel">{ico("x")}</button></div>
  <fieldset class="tp__sec"><legend>Theme</legend><div class="insp__picks insp__picks--wrap">{picks("tp-style", THEMES, "current")}</div>
    <p class="tp__hint">One set of tokens for every style: colours, corners, density, depth and font. Change any of them below.</p></fieldset>
  <fieldset class="tp__sec"><legend>Accent</legend>
    <div class="tp__sws">{sw}<label class="tp__sw tp__sw--custom" title="Custom colour"><input type="color" value="#2f62e8" data-tp-custom aria-label="Custom accent colour"><span aria-hidden="true">+</span></label></div>
    <p class="tp__read" data-tp-read aria-live="polite"></p>
    <div class="tp__ramp" data-tp-ramp aria-label="Shades made from the accent"></div>
    <button class="act" type="button" data-tp-random>{ico("sliders")}<span>Random theme</span></button>
  </fieldset>
  <fieldset class="tp__sec"><legend>Mode</legend><div class="insp__picks">{picks("tp-mode", [("light", "Light"), ("dark", "Dark"), ("system", "System")], "")}</div></fieldset>
  <fieldset class="tp__sec"><legend>Density</legend><div class="insp__picks">{picks("tp-density", [("0.9", "Compact"), ("1", "Default"), ("1.1", "Comfortable")], "1")}</div></fieldset>
  <fieldset class="tp__sec"><legend>Corners</legend><div class="insp__picks">{picks("tp-rounding", [("0", "Sharp"), ("0.75", "Tight"), ("1", "Default"), ("1.5", "Round")], "1")}</div></fieldset>
  <fieldset class="tp__sec"><legend>Font</legend><div class="insp__picks">{picks("tp-font", FONTS, "")}</div></fieldset>
  <fieldset class="tp__sec"><legend>Direction</legend><div class="insp__picks">{picks("tp-dir", [("ltr", "Left to right"), ("rtl", "Right to left")], "ltr")}</div></fieldset>
  <fieldset class="tp__sec"><legend>Text length</legend><div class="insp__picks">{picks("tp-text", [("normal", "As written"), ("long", "Longer, +40%")], "normal")}</div>
    <p class="tp__hint">A pseudo-translation with accents, as long as German or Finnish run: see what wraps, truncates or overflows.</p></fieldset>
  <fieldset class="tp__sec"><legend>Vision</legend><div class="insp__picks insp__picks--wrap">{picks("tp-vision", [("", "Typical"), ("protan", "Protanopia"), ("deutan", "Deuteranopia"), ("tritan", "Tritanopia"), ("achroma", "No colour"), ("blur", "Blurred")], "")}</div>
    <p class="tp__hint">Simulates colour blindness and low vision on every preview, so you can see whether state is carried by colour alone.</p></fieldset>
  <fieldset class="tp__sec"><legend>Sound</legend><div class="insp__picks">{picks("tp-sound", [("off", "Off"), ("on", "On")], "off")}</div>
    <p class="tp__hint">A soft tick when you press or toggle something in a preview. Off unless you turn it on.</p></fieldset>
  <fieldset class="tp__sec"><legend>Motion</legend><div class="insp__picks">{picks("tp-motion", [("full", "Full"), ("reduced", "Reduced")], "full")}</div>
    <label class="tp__speed"><span>Speed</span><input type="range" min="0.25" max="2" step="0.25" value="1" data-tp-speed aria-describedby="tp-speed-out"><output id="tp-speed-out" data-tp-speed-out>1×</output></label>
    <p class="tp__hint">Reduced plays every style the way people who turn on reduce motion see it. Speed slows the previews down to study a motion, or speeds them up.</p></fieldset>
  <fieldset class="tp__sec"><legend>Mascot</legend><div class="insp__picks">{picks("tp-mascot", [("sunny", "Sunny"), ("puppy", "Puppy"), ("together", "Together"), ("off", "Off")], "sunny")}</div>
    <p class="tp__hint">Sunny, from the portfolio, in the corner of every page. Click it or press A to ask about the gallery.</p></fieldset>
  <p class="tp__note">Changes every preview in the gallery. Of the {r["n"]} core looks, {r["accent"]} follow the accent, {r["density"]} the density, {r["rounding"]} the corners, {r["lift"]} the style's edges and {r["font"]} the font; the rest keep a palette, spacing, shape or type of their own. The other {r["others"]:,} styles (patterns, Creative and Spotlight) aren't counted. Copied code keeps the defaults; export your tokens to carry this theme.</p>
  <div class="tp__acts"><button class="act act--code" type="button" data-tp-copy>{ico("copy")}<span>Copy tokens.css</span></button><button class="act" type="button" data-tp-download>{ico("download")}<span>Download</span></button><button class="act" type="button" data-tp-share>{ico("copy")}<span>Copy link</span></button><button class="act" type="button" data-tp-reset>Reset</button></div>
</section>'''


def search_dialog(rel):
    return f'''<dialog class="gs" aria-label="Search the gallery" data-gs data-gs-index="{rel}assets/search.json?v={VER}" data-gs-root="{rel}">
  <div class="gs__field">{ico("search")}
    <input class="gs__input" type="text" role="combobox" aria-expanded="true" aria-controls="gs-list" aria-autocomplete="list" aria-label="Search components, looks, states and edge cases" placeholder="Search components, looks, states, edge cases" autocomplete="off" spellcheck="false">
    <kbd class="gs__esc" aria-hidden="true">Esc</kbd>
  </div>
  <ul class="gs__list" id="gs-list" role="listbox" aria-label="Results"></ul>
  <p class="gs__status" role="status" aria-live="polite"></p>
  <a class="gs__ask" href="{rel}describe/" hidden>Describe it instead</a>
</dialog>'''


GUIDE_SECTIONS = [("a11y", "Accessibility at a glance"), ("overview", "When to use"), ("anatomy", "Anatomy"), ("dos", "Do and don't"),
                  ("keyboard", "Keyboard and screen readers"), ("responsive", "Responsive and environment")]


def changelog_page(comps):
    rel = "../"
    by_slug = {c["slug"]: c for c in comps}
    def entry_html(e):
        links = ["Every component"] if "*" in e.get("components", []) else [f'<a href="{rel}{x}/">{esc(by_slug[x]["name"])}</a>' for x in e.get("components", []) if x in by_slug]
        return f'<li>{esc(e["text"])}{(" <span class=" + chr(34) + "cl__comps" + chr(34) + ">" + ", ".join(links) + "</span>") if links else ""}</li>'
    rels = []
    for r in CHANGES:
        when = (f'<time datetime="{r["date"]}">{time.strftime("%-d %B %Y", time.strptime(r["date"], "%Y-%m-%d"))}</time>' if r["date"]
                else '<span class="cl__next">Not released yet</span>')
        groups = "".join(
            f'<h3 class="cl__type">{t}</h3><ul class="cl__list">{"".join(entry_html(e) for e in r["entries"] if e["type"] == t)}</ul>'
            for t in CHANGE_TYPES if any(e["type"] == t for e in r["entries"]))
        rels.append(f'''<section class="cl" id="{vid(r["version"])}" aria-labelledby="{vid(r["version"])}-h">
    <header class="cl__head"><h2 class="cl__v" id="{vid(r["version"])}-h"><a href="#{vid(r["version"])}">{r["version"]}</a></h2>{when}<p class="cl__title">{esc(r["title"])}</p></header>
    <div class="cl__body">{groups}</div>
  </section>''')
    desc = f"What changed in each release of {SITE['name']}."
    return head(f"Changelog · {SITE['name']}", desc, rel, "", SITE["url"] + "changelog/") + sidebar(rel, comps, "changelog", [(f'#{vid(r["version"])}', r["version"]) for r in CHANGES[:10]]) + f'''<main id="main" class="page page--doc page--cl">
  <section class="head">
    {page_crumbs(rel, "Explore")}
    <h1 class="head__title">Changelog</h1>
    <p class="head__blurb">What changed in each release. Copied styles don't update themselves: read Changed before you copy a style again. Versions follow semver: new components and features raise the middle number, fixes the last.</p>
  </section>
  {"".join(rels)}
</main>
{footer(rel)}
</div></div>
<script src="{rel}assets/js/gallery.js?v={VER}" defer></script>
<script src="{rel}assets/js/demos.js?v={VER}" defer></script>
</body>
</html>
'''


def search_index(comps):
    """Everything a visitor might look for, each with the page and anchor it lives at. Read by search.js."""
    group = {s: g for g, sl in GROUPS for s in sl}
    out = []
    def add(kind, title, comp, url, extra=""):
        out.append(dict(k=kind, t=title, c=comp["name"] if comp else "", u=url, x=extra))
    add("Page", "Components", None, "./", "all components library browse groups " + " ".join(g for g, _ in GROUPS))
    add("Page", "Design tokens", None, "design-tokens/", "tokens variables colours colors radius type scale shadow css json tailwind")
    add("Page", "Accessibility", None, "accessibility/", "accessibility a11y contrast keyboard focus forced colours reduced motion checks")
    add("Page", "Guidelines", None, "guidelines/", "guidelines when to use anatomy keyboard rules do dont")
    add("Page", "Changelog", None, "changelog/", "releases versions what changed new " + " ".join(r["version"] for r in CHANGES))
    add("Page", "Page templates", None, "templates/", "templates pages screens layouts starter " + " ".join(m["name"] for m in tpl.MODULES))
    add("Page", "Describe it", None, "describe/", "ai describe build generate ask screenshot match picture image find similar")
    for m in tpl.ordered():
        add("Template", m["name"], None, f"templates/{m['id']}/", " ".join([m["blurb"], m["group"], *(n for _k, n in m["steps"] + m["states"])]))
    add("Page", "Icons", None, "icons/", f"icons icon font svg png glyphs symbols {len(icons.icons())} thin light regular bold fill duotone phosphor")
    for i in icons.icons():
        add("Icon", i["n"], None, f"icons/#{i['n']}", " ".join(i["t"][:6]))
    add("Page", "Backgrounds", None, "backgrounds/", "backgrounds mesh gradient animated animation hero ground wallpaper " + " ".join(l["name"] for l in backgrounds.LOOKS))
    for l in backgrounds.LOOKS:
        add("Background", l["name"], None, f"backgrounds/#bg-{l['id']}", "mesh gradient animated background " + l["tags"])
    add("Page", "Your collection", None, "collection/", "saved starred favourites favorites share link bookmarks")
    add("Page", "Which component fits?", None, "quiz/", "quiz learn game which component select radio toggle checkbox toast dialog")
    for c in comps:
        slug, M = c["slug"], c.get("model")
        add("Component", c["name"], None, f"{slug}/", " ".join([short(c), group.get(slug, ""), c["blurb"]]))
        for s in c["styles"]:
            if s.get("look"):
                add("Look", s["name"], c, f"{slug}/#look-{s['id']}", " ".join([s["family"], *s.get("tags", [])]))
            else:
                add("Creative" if s["family"] == "Creative" else "Pattern", s["name"], c, f"{slug}/#pattern-{s['id']}", " ".join([s["family"], *s.get("tags", [])]))
        if M:
            for st in M.STATES:
                add("State", st["name"], c, f"{slug}/#states")
            for e in M.EDGES:
                add("Edge case", e["title"], c, f"{slug}/#edge-{e['id']}", e["rule"])
            for gid, gname in GUIDE_SECTIONS:
                add("Guideline", gname, c, f"{slug}/#{gid}")
    return out


def footer(rel):
    return f'''<footer class="foot">
  <p>{esc(SITE["name"])} is made by <a href="{SITE["author_url"]}" rel="author">{esc(SITE["author"])}</a>. Every style is plain HTML and CSS, MIT licensed. <a href="{SITE["repo"]}" rel="noopener">Source and issues on GitHub</a>. <a href="{rel}quiz/">Which component fits?</a> is a short quiz on choosing. <a href="{SITE["channel"]["url"]}" rel="noopener">WhatsApp channel</a> for new styles. <a href="{rel}privacy/">Privacy</a>. <a href="{rel}figma-plugin.zip" download>Figma plugin</a> for auto layout frames, component sets with every state, and the tokens as variables: unzip, then in Figma desktop choose Plugins › Development › Import plugin from manifest. <a href="{rel}tokens/tokens.css" download>Design tokens</a> (CSS, light and dark; <a href="{rel}tokens/tokens.json" download>JSON</a>; Tailwind <a href="{rel}tokens/tailwind.css" download>v4</a> and <a href="{rel}tokens/tailwind.preset.js" download>v3</a>) set the colours every style reads. <a href="{rel}ui-gallery-kit.zip" download>The whole kit</a> (tokens, every style's CSS, the scripts, page templates and the Figma plugin) is one zip. <a href="{SITE["repo"]}/issues/new?template=new-look.yml" rel="noopener">Suggest a look</a> or <a href="{SITE["repo"]}/blob/main/CONTRIBUTING.md" rel="noopener">help build it</a>.</p>
</footer>
<div class="toast" role="status" aria-live="polite"></div>
<script src="{rel}assets/sunny/sunny-site.js?v={VER}" defer></script>
'''


# ---------------------------------------------------------------- component page

ID_REFS = ("for", "aria-labelledby", "aria-describedby", "aria-controls", "aria-activedescendant", "aria-owns",
           "aria-errormessage", "aria-details", "aria-flowto", "list", "form", "headers", "popovertarget", "commandfor")


def scope_ids(html, tag):
    """Suffix every id a snippet defines, and every reference to it, so twenty cards of the same look don't share
    ids (a label in card 3 would focus card 1's field). Only the drawn copy changes; copied code keeps readable ids."""
    ids = set(re.findall(r'\sid="([^"]+)"', html))
    if not ids:
        return html
    new = lambda i: f"{i}--{tag}" if i in ids else i
    html = re.sub(r'(\sid=")([^"]+)(")', lambda m: m.group(1) + new(m.group(2)) + m.group(3), html)
    html = re.sub(r'(\s(?:' + "|".join(ID_REFS) + r')=")([^"]*)(")',
                  lambda m: m.group(1) + " ".join(new(x) for x in m.group(2).split()) + m.group(3), html)
    return re.sub(r'(\shref="#)([^"]+)(")', lambda m: m.group(1) + new(m.group(2)) + m.group(3), html)


def shown(s):
    """What the gallery draws for a style: its own specimen (show) when the copied code starts closed, else the code."""
    return s.get("show") or s["html"]


def demo(html, tag=""):
    """The specimen as drawn in the gallery: dialogs shown open in place (non-modal, so the page stays
    usable), and headings inside demos kept out of the page outline. Copied code keeps the original."""
    if tag:
        html = scope_ids(html, tag)
    html = re.sub(r"<dialog\b", "<dialog open", html)
    html = re.sub(r" autofocus(?=[\s>])", "", html)  # a specimen never takes the page's focus
    return re.sub(r"<h([1-6])\b", r'<h\1 role="presentation"', html)


def badge(comp, s):
    js = s.get("js", behaviour.needs_js(comp["slug"]))
    return f'<span class="card__js{" card__js--needs" if js else ""}">{"Needs JS" if js else "CSS only"}</span>'



def replay(s):
    """Creative styles mostly move once, when they arrive; this plays them again (demos.js)."""
    if s.get("family") != "Creative":
        return ""
    return (f'<button class="act act--play" type="button" data-play aria-label="Open {esc(s["name"])} in the playground" '
            f'title="Change its words, accent and size">{ico("sliders")}</button>\n      '
            f'<button class="act act--replay" type="button" data-replay aria-label="Replay {esc(s["name"])}" '
            f'title="Play the motion again">{ico("replay")}</button>\n      ')


def card(comp, s, open_href=""):
    """One style card. open_href makes the card open a detail view (the name is the link; the preview is its hit area)."""
    root = f'{comp["prefix"]}-{s["id"]}'
    wide = (" card--wide" if s.get("wide") else "") + (" card--open" if open_href else "")
    name = (f'<a class="card__open" href="{esc(open_href)}" data-open-look="{esc(s["id"])}">{esc(s["name"])}</a>' if open_href else esc(s["name"]))
    tags = " ".join(s.get("tags", []))
    anchor = "" if open_href else f' id="pattern-{esc(s["id"])}"'
    return f'''<li class="card{wide}"{anchor} data-id="{esc(s["id"])}" data-family="{esc(s["family"])}" data-search="{esc((s["name"] + " " + s["family"] + " " + tags).lower())}">
  <div class="canvas"><div class="specimen">{demo(shown(s), "c-" + s["id"])}</div></div>
  <div class="card__foot">
    <div class="card__id"><h3 class="card__name">{name}</h3><span class="card__meta"><span class="card__fam">{esc(s["family"])}</span>{badge(comp, s)}</span></div>
    <div class="card__act">
      <button class="act" type="button" data-copy="html" data-for="{esc(s["id"])}" aria-label="Copy HTML of {esc(s["name"])}">{ico("copy")}<span>HTML</span></button>
      <button class="act" type="button" data-copy="css" data-for="{esc(s["id"])}" aria-label="Copy CSS of {esc(s["name"])}">{ico("copy")}<span>CSS</span></button>
      <button class="act act--figma" type="button" data-figma="{esc(s["id"])}" aria-label="Copy {esc(s["name"])} as Figma layers" title="Copy as layers, then paste in Figma">{ico("figma")}<span>Figma</span></button>
      {replay(s)}<button class="act act--code" type="button" data-code="{esc(s["id"])}" aria-label="View code of {esc(s["name"])}">{ico("code")}<span>Code</span></button>
      <button class="act act--save" type="button" data-save="{esc(comp["slug"])}:{esc(s["id"])}" data-name="{esc(s["name"])}" aria-pressed="false" aria-label="Save {esc(s["name"])} to your collection" title="Save to your collection">{ico("star")}</button>
    </div>
  </div>
</li>'''


REL_DATE = {r["version"]: r.get("date") for r in CHANGES}


def date_components(comps):
    """Each component's `added`: the earlier of the first release whose build has its page (git) and the first Added
    entry in changelog.json that names it; today's date for one no release has yet; "" when there is nothing to ask.
    Read by the New badges, What's new and the Newest sort."""
    seen = history.first_seen(json.dumps([(r["version"], r.get("date")) for r in CHANGES]))
    named = {}  # the oldest Added entry that names it: not every release has a "Release X" commit to look inside
    for r in reversed(CHANGES):
        for e in r["entries"]:
            if e.get("type") == "Added":
                for x in e.get("components", []):
                    named.setdefault(x, r.get("date") or BUILD_DAY)
    for c in comps:
        got = [d for d in ((seen.get(c["slug"]) or (None, None))[1], named.get(c["slug"])) if d]
        c["added"] = min(got) if got else (BUILD_DAY if seen else "")
        c["seen_v"] = (seen.get(c["slug"]) or (None, None))[0]  # the first release that has its page


def style_added(comp, s):
    """The date a style was added, from the release it first appears in (tools/history.py). "" when it is not known,
    or when it came with its component: then the component's tile carries the date."""
    h = comp.get("hist", {}).get(s["id"]) or {}
    if not h.get("since"):
        return ""
    d = REL_DATE.get(h["since"]) or BUILD_DAY
    return "" if h["since"] == comp.get("seen_v") or d == comp.get("added") else d


def a11y_marks(s):
    """Keyboard, forced colours, reduced motion: one small mark for each check the style passes (tools/a11y.py)."""
    got = a11y.passed(s["html"], s["css"])
    if not got:
        return ""
    return (f'<span class="marks" role="img" aria-label="Checks passed: {esc(", ".join(n for _, _, n, _ in got))}">'
            + "".join(f'<span class="marks__i" title="{esc(t)}">{ico(i)}</span>' for _, i, _, t in got) + "</span>")


def tile(comp, s, open_href="", view_href=""):
    """One style on a complete page: a card with its name and actions on top, then the preview in a well.
    A look's name opens the Inspector (the preview is its hit area). A pattern, Creative or Spotlight style
    opens the same view from its name row (view_href); its preview stays live, so motion, menus and toggles
    can be tried in the grid, and it keeps Figma, Save and Replay beside Copy."""
    sid, nm = esc(s["id"]), esc(s["name"])
    cls = "card card--tile" + (" card--wide" if s.get("wide") else "") + (" card--open" if open_href else "") + (" card--view" if view_href else "")
    tags = " ".join(s.get("tags", []))
    anchor = "" if open_href else f' id="pattern-{sid}"'
    copy = (f'<button class="act" type="button" data-copy="both" data-for="{sid}" aria-label="Copy HTML and CSS of {nm}" '
            f'title="Copy HTML and CSS">{ico("copy")}</button>')
    if open_href:
        name = f'<button class="card__open" type="button" data-grow="{sid}" data-href="{esc(open_href)}" aria-expanded="false">{nm}</button>'
        acts = copy
    else:
        name = (f'<button class="card__view" type="button" data-grow="{sid}" data-href="{esc(view_href)}" aria-expanded="false">{nm}</button>' if view_href else
                f'<button class="card__code" type="button" data-code="{sid}" aria-label="View code of {nm}" title="View code">{nm}</button>')
        acts = (f'<button class="act act--figma" type="button" data-figma="{sid}" aria-label="Copy {nm} as Figma layers" '
                f'title="Copy as layers, then paste in Figma">{ico("figma")}</button>\n      {replay(s)}'
                f'<button class="act act--save" type="button" data-save="{esc(comp["slug"])}:{sid}" data-name="{nm}" aria-pressed="false" '
                f'aria-label="Save {nm} to your collection" title="Save to your collection">{ico("star")}</button>\n      ' + copy)
    note = f'<p class="card__note">{esc(s["note"])}</p>' if s.get("note") else ""
    added = style_added(comp, s)
    anchor += f' data-vibe="{vibes.vibe(comp["slug"], s)}"' + (f' data-added="{added}"' if added else "")
    return f'''<li class="{cls}"{anchor} data-id="{sid}" data-family="{esc(s["family"])}" data-search="{esc((s["name"] + " " + s["family"] + " " + tags).lower())}">
  <div class="card__head">
    <h3 class="card__name">{name}</h3>
    <div class="card__act">
      {acts}
    </div>
  </div>
  <div class="canvas"><div class="specimen">{demo(shown(s), "c-" + s["id"])}</div></div>{a11y_marks(s)}
  <div class="card__more">{note}<span class="card__meta"><span class="card__fam">{esc(s["family"])}</span>{badge(comp, s)}</span></div>
</li>'''


def component_css(comp):
    lines = [f"/* {SITE['name']} · {comp['name']} · {len(comp['styles'])} styles · {SITE['url']}{comp['slug']}/",
             "   Plain CSS, MIT licensed. Each block is one independent style; copy only what you use.",
             "   Theme variables (--bg, --fg, --muted, --line, --accent…) are optional: every value has a fallback. */", ""]
    for s in comp["styles"]:
        lines.append(f"/* {s['name']} · .{comp['prefix']}-{s['id']} */")
        lines.append(s["css"].strip())
        lines.append("")
    return "\n".join(lines)


def code_dialog():
    return f'''<dialog class="code" aria-labelledby="codeTitle">
  <div class="code__head">
    <h2 class="code__title" id="codeTitle">Code</h2>
    <div class="code__tabs" role="tablist" aria-label="Language">
      <button class="code__tab" type="button" role="tab" aria-selected="true" data-lang="html">HTML</button>
      <button class="code__tab" type="button" role="tab" aria-selected="false" data-lang="css">CSS</button>
      <button class="code__tab" type="button" role="tab" aria-selected="false" data-lang="tailwind">Tailwind</button>
      <button class="code__tab" type="button" role="tab" aria-selected="false" data-lang="react">React</button>
      <button class="code__tab" type="button" role="tab" aria-selected="false" data-lang="tsx">React TS</button>
      <button class="code__tab" type="button" role="tab" aria-selected="false" data-lang="vue">Vue</button>
      <button class="code__tab" type="button" role="tab" aria-selected="false" data-lang="svelte">Svelte</button>
      <button class="code__tab" type="button" role="tab" aria-selected="false" data-lang="angular">Angular</button>
      <button class="code__tab" type="button" role="tab" aria-selected="false" data-lang="wc">Web component</button>
      <button class="code__tab" type="button" role="tab" aria-selected="false" data-lang="prompt">Prompt</button>
      <button class="code__tab" type="button" role="tab" aria-selected="false" data-lang="embed">Embed</button>
    </div>
    <span class="code__size" data-code-size title="Size of the code shown"></span>
    <button class="act" type="button" data-copy-active>{ico("copy")}<span>Copy</span></button>
    <button class="side__btn" type="button" data-close aria-label="Close">{ico("x")}</button>
  </div>
  <p class="code__note" hidden></p>
  <p class="code__note" data-code-ids hidden></p>
  <pre class="code__pre" tabindex="0"><code></code></pre>
</dialog>'''


def component_page(comp, comps):
    if comp.get("model"):
        return complete.page(comp, comps, sys.modules[__name__])
    rel = "../"
    fams = []
    for s in comp["styles"]:
        if s["family"] not in fams:
            fams.append(s["family"])
    fams = [f for f in comp["families"] if f in fams] + [f for f in fams if f not in comp["families"]]
    counts = {f: sum(1 for s in comp["styles"] if s["family"] == f) for f in fams}
    chips = f'<button class="chip" type="button" data-family="" aria-pressed="true">All<span class="chip__n">{len(comp["styles"])}</span></button>' + "".join(
        f'<button class="chip" type="button" data-family="{esc(f)}" aria-pressed="false">{esc(f)}<span class="chip__n">{counts[f]}</span></button>' for f in fams)
    cards = "\n".join(card(comp, s) for s in comp["styles"])
    others = "".join(
        f'<a class="tile tile--sm" href="{rel}{c["slug"]}/"><span class="tile__name">{esc(c["name"])}</span><span class="tile__n">{len(c["styles"])}</span></a>'
        for c in comps if c["slug"] != comp["slug"])
    more = f'  <section class="more">\n    <h2 class="more__title">Other components</h2>\n    <div class="tiles tiles--sm">{others}</div>\n  </section>\n' if others else ""
    data = {s["id"]: dict(name=s["name"], html=s["html"].strip(), css=s["css"].strip(), note=s.get("note", "")) for s in comp["styles"]}
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    title = f'{comp["name"]} · {len(comp["styles"])} styles · {SITE["name"]}'
    desc = f'{comp["blurb"]} {len(comp["styles"])} copy-paste {comp["name"].lower()} styles in plain HTML and CSS.'
    return head(title, desc, rel, f'<link rel="stylesheet" href="styles.css?v={VER}">\n', SITE["url"] + comp["slug"] + "/") + sidebar(rel, comps, comp["slug"]) + f'''<main id="main" class="page" data-component="{esc(comp["slug"])}">
  <section class="head">
    <div class="head__row">{title_tile(comp["slug"])}<h1 class="head__title">{esc(comp["name"])} <span class="head__n">{len(comp["styles"])}</span></h1></div>
    <p class="head__blurb">{esc(comp["blurb"])}</p>
{behaviour_note(comp)}  </section>
  <div class="bar" role="region" aria-label="Filter styles">
    <div class="bar__chips" role="group" aria-label="Family">{chips}</div>
    <div class="bar__right">
      <label class="search">{ico("search")}<input type="search" placeholder="Filter by name or tag" aria-label="Filter styles by name or tag" autocomplete="off"></label>
      <a class="act act--dl" href="styles.css" download="{esc(comp["slug"])}-styles.css">{ico("download")}<span>styles.css</span></a>{script_link(comp, rel)}
    </div>
  </div>
  <p class="count" aria-live="polite"><span data-shown>{len(comp["styles"])}</span> of {len(comp["styles"])} styles</p>
  <ul class="grid{" grid--wide" if sum(1 for x in comp["styles"] if x.get("wide")) >= 0.5 * len(comp["styles"]) else ""}{" grid--xl" if comp.get("xl") else ""}" aria-label="{esc(comp["name"])} styles">
{cards}
  </ul>
  <p class="empty" hidden>No styles match. Clear the filter to see all {len(comp["styles"])}.</p>
{more}</main>
{footer(rel)}
</div></div>
{code_dialog()}
<script>window.UG = {{ component: "{esc(comp["slug"])}", styles: {payload} }};</script>
<script src="{rel}assets/js/figma.js?v={VER}" defer></script>
<script src="{rel}assets/js/formats.js?v={VER}" defer></script>
<script src="{rel}assets/js/gallery.js?v={VER}" defer></script>
<script src="{rel}assets/js/demos.js?v={VER}" defer></script>
{script_tag(comp, rel)}</body>
</html>
'''


def _js_file(comp):
    js = behaviour.BEHAVIOUR.get(comp["slug"], {}).get("js", "")
    return js if js.endswith(".js") else ""


def behaviour_note(comp):
    b = behaviour.BEHAVIOUR.get(comp["slug"], {})
    if not b:
        return ""
    if b.get("js"):
        what = (f'<strong>Needs JS.</strong> Add <code>{esc(b["js"])}</code> once per page (no dependencies).' if _js_file(comp)
                else "<strong>Needs JS.</strong>")
    else:
        what = "<strong>CSS only.</strong> Works without JavaScript."
    return f'    <p class="head__how">{what} {esc(b["keys"])}</p>\n'


def script_link(comp, rel):
    f = _js_file(comp)
    return f'<a class="act act--dl" href="{rel}assets/js/patterns/{f}" download="{f}">{ico("download")}<span>{f}</span></a>' if f else ""


def script_tag(comp, rel):
    f = _js_file(comp)
    return f'<script src="{rel}assets/js/patterns/{f}?v={VER}" defer></script>\n' if f else ""


# ---------------------------------------------------------------- entry

def entry(comps):
    """The component the site opens on: the first in the sidebar order."""
    slugs = {c["slug"] for c in comps}
    return next((x for _, sl in GROUPS for x in sl if x in slugs), comps[0]["slug"])


def entry_page(comps):
    """docs/index.html: no landing page; the site opens straight into the first component.
    Pages cannot redirect on the server, so a meta refresh does it, with a link as the fallback."""
    to = f"{entry(comps)}/"
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
{HTTPS_UP}
<title>{esc(SITE["name"])}</title>
<meta name="description" content="{esc(SITE["description"])}">
<meta property="og:title" content="{esc(SITE["name"])}">
<meta property="og:description" content="{esc(SITE["description"])}">
<meta property="og:type" content="website">
<meta property="og:image" content="{SITE["url"]}share.jpg">
<link rel="canonical" href="{SITE["url"]}{to}">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<meta http-equiv="refresh" content="0; url={to}">
<script>location.replace("{to}" + location.hash);</script>
</head>
<body>
<p><a href="{to}">Open {esc(SITE["name"])}</a></p>
</body>
</html>
'''


# ---------------------------------------------------------------- overview (the site's front page)

def picture(html):
    """A specimen drawn as a picture: no tab stops, so the tile's one link is its only stop (the frame is role="img")."""
    html = re.sub(r'\btabindex="0"', 'tabindex="-1"', html)
    html = re.sub(r'\srole="(tablist|tab|tabpanel)"', '', html)  # so no tab script ever binds to a picture
    return re.sub(r'<(button|input|select|textarea|summary|a)\b(?![^>]*\btabindex=)', r'<\1 tabindex="-1"', html)


OVERVIEW_LOOK = {"badge": "status-trio"}  # where the first look reads poorly at tile size


def overview_pick(comp):
    """The look a component is shown by on the overview: a chosen one, its hero look, else its first."""
    want = OVERVIEW_LOOK.get(comp["slug"])
    return (next((s for s in comp["styles"] if s["id"] == want), None) or next((s for s in comp["styles"] if s.get("hero")), None)
            or comp["styles"][0])


def overview_css(comps):
    """docs/assets/css/overview.css: the CSS of the one look each overview tile draws."""
    out = [f"/* {SITE['name']} overview: the look each component tile draws. Gallery only. */"]
    for c in comps:
        s = overview_pick(c)
        out += [f"/* {c['name']} · {s['name']} */", s["css"].strip()]
        if s.get("look") and c.get("model"):  # hover and press drawn on demand, for the cursor that plays a tile (demos.js)
            out.append(complete.forced_css(s["css"], getattr(c["model"], "FORCE_FIRST", None)))
    return "\n".join(out) + "\n"


def overview_tile(c, group, rel="", fav=False, i=0):
    """A component tile: its illustration (tools/illus.py), not a live look; its page shows the real ones."""
    if c["slug"] not in illus.D:
        sys.exit(f'build: {c["slug"]} has no home illustration; add one to tools/illus.py')
    tone = illus.TONE.get(c["slug"])
    star = (f'\n    <button class="ov__fav" type="button" data-fav="{c["slug"]}" data-name="{esc(short(c))}" aria-pressed="false" '
            f'aria-label="Add {esc(short(c))} to favourites">{ico("star")}</button>') if fav else ""
    data = f' data-slug="{c["slug"]}" data-name="{esc(short(c).lower())}" data-n="{len(c["styles"])}" data-i="{i}"' if fav else ""
    if fav:
        data += ' data-vibes="' + " ".join(f"{k}:{n}" for k, n in vibes.counts(c["slug"], c["styles"]).items()) + '"'
    if c.get("added"):
        data += f' data-added="{c["added"]}"'
    return (f'<li class="ov" data-group="{group}"{f' data-tone="{tone}"' if tone else ""}{data}>\n'
            f'    <div class="ov__canvas ov__canvas--il">{illus.svg(c["slug"])}</div>{star}\n'
            f'    <p class="ov__foot"><a class="ov__name" href="{rel}{c["slug"]}/">{esc(short(c))}</a>'
            f'<span class="ov__n">{len(c["styles"])}<span class="ov__unit"> styles</span></span></p>\n  </li>')


def today_list(order):
    """Candidates for Component of the day: each component with a Creative set, by its first creative style."""
    out = []
    for c in order:
        s = next((s for s in c["styles"] if s.get("family") == "Creative"), None)
        if s:
            out.append(dict(s=c["slug"], n=short(c), i=s["id"], t=s["name"]))
    return out


TODAY_BLOCK = '''  <section class="today" aria-label="Today" data-today="{today}" data-names="{names}">
    <div class="today__pick">
      <h2 class="today__h">Component of the day</h2>
      <div class="today__frame" data-today-frame></div>
      <p class="today__foot"><a data-today-link href="#">&nbsp;</a><span data-today-style></span></p>
    </div>
    <div class="usage" data-usage hidden>
      <h2 class="today__h">Your usage <span class="usage__where">this browser only</span></h2>
      <div class="usage__cols">
        <div><h3 class="usage__h">Opened most</h3><ol class="usage__list" data-usage-v></ol></div>
        <div><h3 class="usage__h">Copied from most</h3><ol class="usage__list" data-usage-c></ol></div>
      </div>
      <p class="usage__foot">Counted on this device, never sent. <button class="link" type="button" data-usage-clear>Clear</button></p>
    </div>
  </section>'''


def ordered(comps):
    group_of = {x: label for label, sl in GROUPS for x in sl}
    by = {c["slug"]: c for c in comps}
    return [by[x] for _, sl in GROUPS for x in sl if x in by] + [c for c in comps if c["slug"] not in group_of], group_of


def component_browser(comps):
    """The front page's list: every component as a tile, with a name filter, a sort and a view (overview.js).
    The groups stand in the left column; a link to one (#forms, from the breadcrumbs) still shows only that group."""
    rel = ""
    order, group_of = ordered(comps)
    tiles ="\n  ".join(overview_tile(c, group_of.get(c["slug"], "Other").lower(), rel, True, i) for i, c in enumerate(order))
    return f'''  <div class="bar" role="region" aria-label="Filter components">
    <div class="bar__right ovt">
      <label class="search ovt__q">{ico("search")}<input type="search" data-ov-q placeholder="Filter components and styles" aria-label="Filter components and styles by name" autocomplete="off" spellcheck="false"></label>
      <label class="ovt__sort"><span class="ovt__lab">Sort</span><select data-ov-sort>
        <option value="group">By group</option><option value="new">Newest</option><option value="az">A to Z</option><option value="styles">Most styles</option>
      </select>{ico("down")}</label>
      <label class="ovt__sort"><span class="ovt__lab">Vibe</span><select data-ov-vibe>
        <option value="">Any</option>{"".join(f'<option value="{k}" title="{esc(t)}">{esc(n)}</option>' for k, n, t in vibes.VIBES)}
      </select>{ico("down")}</label>
      {theme_pick()}
      <button class="chip chip--fav" type="button" data-ov-favs aria-pressed="false" title="Favourites" hidden>{ico("star")}<span class="chip__t">Favourites </span><span class="chip__n" data-ov-favn>0</span></button>
      <div class="ovt__view" role="group" aria-label="View">
        <button type="button" data-ov-view="grid" aria-pressed="true" aria-label="Grid view" title="Grid view">{ico("grid")}</button>
        <button type="button" data-ov-view="list" aria-pressed="false" aria-label="List view" title="List view">{ico("rows")}</button>
      </div>
    </div>
  </div>
  <p class="count" aria-live="polite"><span data-ov-shown>{len(order)}</span> of {len(order)} components<span data-ov-in hidden> in <span data-ov-group></span></span></p>
  <button class="link ov__all" type="button" data-ov-all hidden>Show all</button>
  <div class="ov__styles" data-ov-styles hidden role="region" aria-labelledby="ov-styles-h">
    <p class="ov__styles-h" id="ov-styles-h">Styles that match <span class="head__n" data-ov-styles-n></span></p>
    <ul></ul>
    <p class="ov__styles-more" data-ov-styles-more hidden></p>
  </div>
  <ul class="ov__grid" aria-label="Components" data-ov-grid data-index="{rel}assets/search.json">
  {tiles}
  </ul>
  <p class="ov__empty" data-ov-empty hidden>No components match. <button class="link" type="button" data-ov-reset>Clear filters</button></p>
'''


def moved_page():
    """docs/components/index.html: the component list stands on the front page now; old links keep their group (#forms)."""
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Components · {SITE["name"]}</title>
<link rel="canonical" href="{SITE["url"]}">
<script>location.replace("../" + location.hash);</script>
<noscript><meta http-equiv="refresh" content="0; url=../"></noscript>
</head>
<body><p><a href="../">All components</a></p></body>
</html>
'''




def hero(comps, total):
    """The banner over the list: the page's name with parts of the gallery standing in for its two o's. The toggle is the page's
    own theme switch, and the big button copies a real style (the button the overview draws)."""
    b = next(c for c in comps if c["slug"] == "button")
    k = overview_pick(b)
    code = json.dumps({"name": f'{k["name"]} button', "code": f'{k["html"]}\n\n<style>\n{k["css"]}\n</style>'}, ensure_ascii=False).replace("</", "<\\/")
    return f'''<div class="hm-w"><section class="hm" data-hero>
    <h1 class="sr">All components</h1>
    <div class="hm__big">
      <span class="hm__ln" aria-hidden="true">All</span>
      <span class="hm__ln"><span aria-hidden="true">c</span><button class="hm__sw" type="button" role="switch" aria-checked="true" aria-label="Light theme" title="Light or dark" data-hero-theme><i></i></button><span aria-hidden="true">mp<i class="hm__o"></i>nents</span></span>
    </div>
    <button class="hm__copy" type="button" data-hero-copy aria-label="Copy the {esc(k["name"])} button, HTML and CSS"><span class="hm__copy-in"><img src="assets/clay/copy.webp" width="900" height="462" alt=""><b aria-hidden="true">Copy</b></span></button>
    <script type="application/json" data-hero-code>{code}</script>
    <p class="hm__p">{total} styles in plain HTML and CSS. No install, no framework.</p>
    <button class="hm__sunny" type="button" data-hero-sunny aria-label="Ask Sunny" title="Ask Sunny"><img src="assets/clay/sunny.webp" width="300" height="348" alt=""></button>
  </section></div>'''


def discover_page(comps):
    """docs/index.html: the front page: a banner, then every component, filtered in place."""
    rel = ""
    total = sum(len(c["styles"]) for c in comps)
    order, group_of = ordered(comps)
    title = f'{SITE["name"]}: {total} copy-paste UI styles in plain HTML and CSS'
    extra = f'<meta property="og:image" content="{SITE["url"]}share.jpg">\n'
    names = esc(json.dumps({c["slug"]: short(c) for c in comps}, separators=(",", ":")))
    return head(title, SITE["description"], rel, extra, SITE["url"]) + sidebar(rel, comps, "home") + f'''<main id="main" class="page page--home">
  {hero(comps, total)}
  <section class="dv__sec hm__all" id="components" aria-label="List of components">
{component_browser(comps)}  </section>
  <section class="dv__sec dv__recent" data-recent data-names="{names}" hidden aria-labelledby="dv-recent">
    <div class="dv__h"><h2 id="dv-recent">Pick up where you left off</h2></div>
    <ul class="dv__chips" data-recent-list></ul>
  </section>
  <p class="hm__kit"><a class="dv__btn" href="ui-gallery-kit.zip" download>{ico("download")}Download the kit</a><span>Every style, the design tokens and the page templates in one zip. MIT licence.</span></p>
</main>
{footer(rel)}
</div></div>
<script src="assets/js/gallery.js?v={VER}" defer></script>
<script src="assets/js/overview.js?v={VER}" defer></script>
<script src="assets/js/demos.js?v={VER}" defer></script>
</body>
</html>
'''


# ---------------------------------------------------------------- figma plugin

def plugin_zip():
    """docs/figma-plugin.zip: the Kalai Kit Figma plugin, with fixed dates so rebuilds do not churn."""
    import zipfile
    src = ROOT / "figma-plugin"
    with zipfile.ZipFile(OUT / "figma-plugin.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(src.iterdir()):
            if f.is_file() and not f.name.startswith("."):
                info = zipfile.ZipInfo("ui-gallery-figma/" + f.name, date_time=(2026, 1, 1, 0, 0, 0))
                info.compress_type = zipfile.ZIP_DEFLATED
                data = f.read_bytes()
                if f.name == "code.js":  # the tokens go in at build time, so the plugin needs no network
                    t = {k: TOKENS[k] for k in ("names", "light", "dark", "alias", "description", "primitives", "type")}
                    data = data.replace(b"/*@TOKENS*/null", json.dumps(t, separators=(",", ":")).encode())
                z.writestr(info, data)


# ---------------------------------------------------------------- main

def write_tokens():
    """docs/tokens/: tokens.css (ready to link), tokens.json (resolved values) and the source files (W3C format)."""
    d = OUT / "tokens"
    if d.exists():
        shutil.rmtree(d)
    d.mkdir()
    (d / "tokens.css").write_text(tokens.public_css(TOKENS))
    (d / "tokens.json").write_text(tokens.resolved_json(TOKENS))
    (d / "tailwind.preset.js").write_text(tokens.tailwind_preset(TOKENS))
    (d / "tailwind.css").write_text(tokens.tailwind_theme(TOKENS))
    for f in sorted(tokens.DIR.glob("*.json")):
        shutil.copyfile(f, d / f.name)


def styles_json(comp):
    """<slug>/styles.json: what the collection page needs to draw and copy this component's styles."""
    out = {}
    for s in comp["styles"]:
        d = {"name": s["name"], "family": s["family"], "html": s["html"], "css": s["css"]}
        if s.get("note"):
            d["note"] = s["note"]
        if demo(shown(s)) != s["html"]:
            d["demo"] = demo(shown(s))
        d["look"] = bool(s.get("look"))
        out[s["id"]] = d
    js = ((getattr(comp.get("model"), "JS", None) or {}).get("file")) or _js_file(comp)
    return json.dumps({"name": comp["name"], "script": js or None, "styles": out}, ensure_ascii=False, separators=(",", ":"))


def info_page(rel, comps, key, title, eyebrow, blurb, body, desc):
    """A plain reading page inside the frame (design tokens, accessibility, guidelines)."""
    parts = [(f"#{i}", H.unescape(re.sub(r"<[^>]+>", "", t)).strip()) for i, t in re.findall(r'<h2 id="([^"]+)">(.*?)(?:<span|</h2>)', body)]
    return head(f"{title} · {SITE['name']}", desc, rel, "", SITE["url"] + key + "/") + sidebar(rel, comps, key, parts) + f"""<main id="main" class="page page--info">
  <section class="head">
    {page_crumbs(rel, "Explore")}
    <h1 class="head__title">{title}</h1>
    <p class="head__blurb">{blurb}</p>
  </section>
{body}
</main>
{footer(rel)}
</div></div>
<script src="{rel}assets/js/gallery.js?v={VER}" defer></script>
</body>
</html>
"""


# Design tokens page: the tokens the theme panel really drives, and the control that does it
TK_EDIT = {"--accent": ("tp-accent", "Accent"), "--on-accent": ("tp-accent", "Accent"),
           **{n: ("tp-mode", "Mode") for n in ("--bg", "--bg-2", "--fg", "--fg-hover", "--muted", "--line")},
           "--rounding": ("tp-rounding", "Corners"), "--density": ("tp-density", "Density"),
           "--lift": ("tp-style", "Style"), "--raise": ("tp-style", "Style")}


def tokens_page(comps):
    """docs/design-tokens/: every token the looks read, light and dark, from the same source as docs/tokens/."""
    rel, css = "../", tokens.public_css(TOKENS)
    def block(start):
        i = css.index(start); j = css.index("}", i)
        return dict(re.findall(r"(--[a-z0-9-]+):\s*([^;]+);", css[i:j]))
    light, dark = block(":root {"), block(':root[data-theme="dark"] {')
    def val(v):
        sw = f'<i class="tk__sw" style="background:{esc(v)}"></i>' if re.fullmatch(r"#[0-9a-fA-F]{3,8}", v.strip()) else ""
        return f'{sw}<code>{esc(v.strip())}</code>'
    kinds = [("Colour", lambda n: bool(re.fullmatch(r"#[0-9a-fA-F]{3,8}", light[n].strip()))), ("Radius", lambda n: n.startswith("--radius") or n == "--rounding"),
             ("Type", lambda n: n.startswith("--text") or n.startswith("--font")), ("Spacing", lambda n: n.startswith("--space")), ("Shadow", lambda n: n.startswith("--shadow")),
             ("Motion", lambda n: n.startswith("--duration") or n.startswith("--ease")), ("Other", lambda n: True)]
    left, secs = dict(light), ""
    for label, test in kinds:
        names = [n for n in left if test(n)]
        if not names:
            continue
        both = label == "Colour"
        def change(n):
            if n not in TK_EDIT:
                return "<td></td>"
            name, label = TK_EDIT[n]
            return f'<td><button class="tk__edit" type="button" data-tk-edit="{name}" aria-label="{label}: change {n} in the theme panel">{ico("sliders")}<span>{label}</span></button></td>'
        rows = "".join(f'<tr><th scope="row"><code>{n}</code></th><td>{val(left.pop(n))}</td>' + (f"<td>{val(dark.get(n, light[n]))}</td>" if both else "") + change(n) + "</tr>" for n in names)
        cols = ('<th scope="col">Light</th><th scope="col">Dark</th>' if both else '<th scope="col">Value</th>') + '<th scope="col">Change it</th>'
        secs += (f'  <section class="tk" aria-labelledby="tk-{label.lower()}"><h2 id="tk-{label.lower()}">{label} <span class="head__n">{len(names)}</span></h2>\n'
                 f'    <div class="tk__wrap" tabindex="0" role="region" aria-labelledby="tk-{label.lower()}"><table class="tk__table"><thead><tr><th scope="col">Token</th>{cols}</tr></thead><tbody>{rows}</tbody></table></div>\n  </section>\n')
    files = [("tokens.css", "CSS, light and dark"), ("tokens.json", "JSON, resolved values"), ("tailwind.css", "Tailwind v4 theme"), ("tailwind.preset.js", "Tailwind v3 preset")]
    dl = "".join(f'<a class="dv__tile" href="{rel}tokens/{f}" download>{ico("download")}<span class="dv__tile-h">{f}</span><span class="dv__tile-p">{d}</span></a>' for f, d in files)
    body = f'  <div class="tk__files">{dl}</div>\n{secs}'
    return info_page(rel, comps, "design-tokens", "Design tokens", "Foundations",
                     f"The {len(light)} variables every style reads. Change one and every look follows; the Theme panel changes them live.", body,
                     f"The {len(light)} design tokens behind {SITE['name']}: colours in light and dark, radius, type scale, spacing, shadows and motion, as CSS, JSON and Tailwind.")


def accessibility_page(comps):
    """docs/accessibility/: what is checked on every page and how to try it. Facts only; no claim of conformance."""
    rel = "../"
    ax = a11y.totals(comps)
    def card(h, items):
        return f'<section class="ax__card"><h2 id="ax-{re.sub(r'[^a-z]+', '-', h.lower())}">{h}</h2><ul>' + "".join(f"<li>{i}</li>" for i in items) + "</ul></section>"
    body = '  <div class="ax">\n' + "\n".join([
        card("Checked on every page", ["Each page is measured in four modes: light, dark, phone width and forced colours.",
             "Text contrast, text size, target size, names on controls, visible labels matching names, duplicate ids, broken references, image alternatives, heading order and sideways overflow are counted in each mode.",
             "A release may not make any count worse than the saved baseline."]),
        card("Checked by using it", ["Behaviour checks drive copied looks with a real keyboard and pointer, such as focus after an error, menus that reopen, toasts that pause and tooltips you can reach.",
             "Every state of every look is checked for contrast, including forced colours."]),
        card("The marks on a card", [
             "A style's card carries up to three marks: keyboard, forced colours and reduced motion. A mark is drawn only when the check applies to that style and the style passes it.",
             *[f"<b>{esc(n)}</b>: {esc(t.split(': ', 1)[1])}. Passed by {ax[k][1]} of the {ax[k][0]} styles it applies to." for k, _, n, t in a11y.MARKS],
             "These are checks on the HTML and CSS each style ships. A style with no mark either has nothing to check or did not pass."]),
        card("Try it yourself", ["Press <kbd>/</kbd> to search, <kbd>Esc</kbd> to close a panel or leave an open style.",
             f'Open <b>Customize theme</b> in the top bar to simulate colour vision, reduce motion, lengthen text by 40% or switch to right to left.',
             "Each component page has a Guidelines tab with its keyboard map and an accessibility card."]),
        card("What this does not cover", ["Automated checks are not a conformance claim. They do not replace testing with a screen reader or with the people who rely on one.",
             f'Found a problem? <a href="{esc(SITE["repo"])}/issues">Report it on GitHub</a>.']),
    ]) + "\n  </div>"
    return info_page(rel, comps, "accessibility", "Accessibility", "How it is checked",
                     "What is measured on every page before a release, what is not, and how to try the settings yourself.", body,
                     f"How {SITE['name']} checks accessibility: four modes on every page, behaviour checks with a real keyboard, and what automated checks do not cover.")


# Guidelines page: where two or more components could do the job. Written guidance, not measured; each line is the
# component's main reason to exist, in the gallery's own words.
CHOOSE = [
    ("One choice, several, or a switch", [
        ("checkbox", "Several options can be on at once, or one yes or no that is sent with a form."),
        ("radio", "Exactly one of a few options, all in view."),
        ("toggle", "A setting that takes effect the moment it is switched."),
        ("segmented", "The same content shown two to five ways. For a view, not a form value."),
    ]),
    ("Picking from a list", [
        ("radio", "Up to about five options worth seeing side by side."),
        ("select", "One choice from a longer list where space is tight."),
        ("tags", "Several values the person types or picks."),
        ("chips", "Quick filters that switch on and off."),
    ]),
    ("Something on top of the page", [
        ("modal", "A decision that has to be made before going on. It blocks the page."),
        ("drawer", "Detail or editing beside the page, with the page still in view."),
        ("popover", "A few controls tied to the thing that opened them."),
        ("tooltip", "A short name for a control. Never a place for controls or facts a person needs."),
    ]),
    ("Telling people something", [
        ("alert", "Stays in the page, next to what it is about, until it is dealt with."),
        ("toast", "Confirms what just happened, then leaves. Not for an error that needs an answer."),
        ("notifications", "What happened while the person was away, kept as a list."),
        ("badge", "A count or a status on one item."),
    ]),
    ("Splitting up a page", [
        ("tabs", "Peer sections of one page, one in view at a time."),
        ("accordion", "Sections that can be open together on a page people scan."),
        ("stepper", "Steps taken in order."),
        ("segmented", "One section, shown another way."),
    ]),
    ("Showing a set of things", [
        ("table", "Values compared across columns, sorted and selected."),
        ("list", "One main thing a row, read from the top."),
        ("card", "Items with a picture or mixed content, for browsing."),
        ("kanban", "Items that move through stages."),
    ]),
    ("Waiting and nothing", [
        ("loader", "A wait with no known length."),
        ("meter", "A measured value, or progress with a known end."),
        ("empty", "Nothing to show yet: say why and what to do next."),
    ]),
    ("Offering actions", [
        ("toolbar", "Actions for the view or the selection, always in view."),
        ("menu", "A list of actions behind one control."),
        ("split", "One main action with a few variants."),
        ("palette", "Many actions found by typing. A shortcut, never the only way."),
    ]),
]


def guidelines_page(comps):
    """docs/guidelines/: the way into each component's own Guidelines tab, by group."""
    rel = "../"
    order, group_of = ordered(comps)
    secs = ""
    for label, sl in GROUPS:
        items = [c for c in order if group_of.get(c["slug"]) == label and c.get("model")]
        if not items:
            continue
        links = "".join(f'<li><a href="{rel}{c["slug"]}/#guidelines">{comp_ico(c["slug"])}<span>{esc(short(c))}</span>{ico("chev")}</a></li>' for c in items)
        secs += f'  <section class="gd" aria-labelledby="gd-{label.lower()}"><h2 id="gd-{label.lower()}">{esc(label)} <span class="head__n">{len(items)}</span></h2><ul class="gd__list">{links}</ul></section>\n'
    by = {c["slug"]: c for c in comps}
    cards = ""
    for i, (title, rows) in enumerate(CHOOSE):
        items = "".join(f'<div><dt><a href="{rel}{sl}/{"#guidelines" if by[sl].get("model") else ""}">{comp_ico(sl)}<span>{esc(short(by[sl]))}</span></a></dt><dd>{esc(t)}</dd></div>'
                        for sl, t in rows if sl in by)
        cards += f'<section class="gdc" aria-labelledby="gdc-{i}"><h3 id="gdc-{i}">{esc(title)}</h3><dl>{items}</dl></section>'
    pick = (f'  <section class="gd gd--pick" aria-labelledby="gd-pick"><h2 id="gd-pick">Choosing between similar components <span class="head__n">{len(CHOOSE)}</span></h2>\n'
            f'    <div class="gdc__grid">{cards}</div>\n  </section>\n')
    secs = pick + secs
    return info_page(rel, comps, "guidelines", "Guidelines", "Using the components",
                     "Start with which component fits, then open a component's own guidelines: when to use it, its parts, keyboard map, do and don't.", secs,
                     f"Usage guidelines for every {SITE['name']} component: when to use it, anatomy, keyboard map and rules.")


def privacy_page(comps):
    """docs/privacy/: what the site keeps and where. The sign-in section is only written when sign in is switched on."""
    rel = "../"
    def sec(i, title, *ps):
        return f'  <section class="gd pv" aria-labelledby="{i}"><h2 id="{i}">{title}</h2>' + "".join(f"<p>{p}</p>" for p in ps) + "</section>\n"
    body = sec("pv-browser", "Kept in your browser",
               "Your theme, the styles you save, the components you mark as favourites and a few interface choices are kept in this browser's own storage. They stay on your device, and clearing the site's data in your browser removes them.",
               f"{esc(SITE['name'])} sets no cookies.")
    if SITE.get("signin"):
        body += sec("pv-account", "If you sign in",
                    "Signing in is optional. Every style, template and download works without an account.",
                    "When you sign in with Google we receive your name, your email address and an account id from Google. With them we keep two lists: the ids of the styles you saved and the ids of the components you marked as favourites. Nothing else is stored against your account.",
                    "The account and the lists are held in Google Firebase. Only you can read or change your lists. They are not sold, shared or used for advertising, and we don't send email to the address.",
                    "Sign out and the lists stay in the browser but stop following the account. <strong>Delete account</strong>, in the account menu, removes the account and both lists from the server straight away.")
    body += sec("pv-numbers", "Usage numbers",
                ("Page views and a few actions, such as which style was copied, are counted with GoatCounter. It uses no cookies and keeps nothing that identifies a person. Nothing is counted when your browser sends Do Not Track or Global Privacy Control."
                 if SITE.get("analytics") else f"{esc(SITE['name'])} does not count visits or actions."))
    body += sec("pv-others", "Other services the pages use",
                "The pages are served by GitHub Pages and the typeface is loaded from Google Fonts. Both see your IP address when your browser asks them for a file, as any web server does."
                + (" Opening the account menu loads Google's sign-in library; before that nothing is sent to it." if SITE.get("signin") else ""))
    body += sec("pv-ask", "Questions",
                f'Open an issue on <a href="{SITE["repo"]}/issues" rel="noopener">GitHub</a>.')
    return info_page(rel, comps, "privacy", "Privacy", "About",
                     "What this site keeps, where it keeps it, and how to remove it.", body,
                     f"What {SITE['name']} keeps about you and where: browser storage, the optional account, usage numbers.")


def collection_page(comps):
    rel = "../"
    desc = f"The styles you saved in {SITE['name']}, with their code. Kept in this browser; share it as a link."
    names = esc(json.dumps({c["slug"]: short(c) for c in comps}, separators=(",", ":")))
    return head(f"Your collection · {SITE['name']}", desc, rel, "", SITE["url"] + "collection/") + sidebar(rel, comps, "collection") + f'''<main id="main" class="page page--coll" data-coll data-root="{rel}">
  <section class="head">
    {page_crumbs(rel, "Collection")}
    <h1 class="head__title">Your collection <span class="head__n" data-coll-n></span></h1>
    <p class="head__blurb" data-coll-blurb>Styles you starred, from any component, side by side with their code. Kept in this browser only.</p>
  </section>
  <section class="favs" data-favs data-names="{names}" hidden aria-labelledby="favs-h">
    <h2 class="favs__h" id="favs-h">Favourite components <span class="head__n" data-favs-n></span></h2>
    <ul class="favs__list" data-favs-list></ul>
  </section>
  <div class="coll__bar" data-coll-bar hidden>
    <button class="act" type="button" data-coll-share>{ico("copy")}<span>Copy share link</span></button>
    <button class="act" type="button" data-coll-css>{ico("download")}<span>Download CSS</span></button>
    <button class="act" type="button" data-coll-zip>{ico("download")}<span>Download as a system</span></button>
    <button class="act" type="button" data-coll-keep hidden>{ico("star")}<span>Save all to my collection</span></button>
    <button class="act act--quiet" type="button" data-coll-clear>{ico("x")}<span>Clear</span></button>
    <p class="coll__undo" data-coll-undo hidden role="status"><span></span> <button class="act" type="button">Undo</button></p>
  </div>
  <p class="coll__note" data-coll-missing hidden></p>
  <div class="empty coll__empty" data-coll-empty hidden>
    <p>Nothing saved yet. Press {ico("star", "ico coll__ico")} on any style to keep it here.</p>
    <p><a href="{rel}{entry(comps)}/">Browse the styles</a></p>
  </div>
  <ul class="grid" data-coll-grid aria-label="Saved styles"></ul>
</main>
{footer(rel)}
</div></div>
{code_dialog()}
<script>window.UG = {{ styles: {{}}, collection: true }};</script>
<script src="{rel}assets/js/figma.js?v={VER}" defer></script>
<script src="{rel}assets/js/formats.js?v={VER}" defer></script>
<script src="{rel}assets/js/gallery.js?v={VER}" defer></script>
<script src="{rel}assets/js/demos.js?v={VER}" defer></script>
<script src="{rel}assets/js/collection.js?v={VER}" defer></script>
</body>
</html>
'''


def tpl_rows(rel, current=None):
    """The column's list on the template pages: every template, the open one marked."""
    return [(f"{rel}{m['id']}/", m["name"], "", ' aria-current="page"' if m["id"] == current else "") for m in tpl.ordered()]


def tpl_scripts(rel):
    return "".join(f'<script src="{rel}assets/js/{f}.js?v={VER}" defer></script>\n' for f in ("gallery", "demos", "templates"))


def templates_page(comps, made):
    rel = "../"
    def card(m):
        return f'''<li class="tplv" id="{m["id"]}"><a class="tplv__link" href="{m["id"]}/">
    <span class="tplv__frame"><iframe src="{m["id"]}.html" title="{esc(m["name"])} preview" loading="lazy" tabindex="-1" aria-hidden="true"></iframe></span>
    <span class="tplv__body"><span class="tplv__name">{esc(m["name"])}</span><span class="tplv__blurb">{esc(m["blurb"])}</span></span>
  </a></li>'''
    groups = "".join(f'''<section class="tplv__grp" aria-labelledby="tg-{g.lower()}">
    <h2 class="tplv__h" id="tg-{g.lower()}">{esc(g)}</h2>
    <ul class="tplv__list">{"".join(card(m) for m in ms)}</ul>
  </section>''' for g, ms in tpl.grouped())
    n = len(tpl.MODULES)
    desc = f"{n} working page templates made from {SITE['name']} components. Each one runs its whole flow, with its empty, loading and error states."
    return head(f"Page templates · {SITE['name']}", desc, rel, "", SITE["url"] + "templates/") + sidebar(rel, comps, "templates", tpl_rows("")) + f'''<main id="main" class="page">
  <section class="head">
    {page_crumbs(rel, "Templates")}
    <h1 class="head__title">Page templates <span class="head__n">{n}</span></h1>
    <p class="head__blurb">Open one and use it. Every template runs its whole flow, including the parts that go wrong.</p>
  </section>
  <div class="tplv__bar">{theme_pick()}</div>
  <div data-tpl-list>{groups}</div>
</main>
{footer(rel)}
</div></div>
{tpl_scripts(rel)}</body>
</html>
'''


def template_page(comps, m, made):
    """One template, in use: its steps and states beside the live page, each a link that goes straight there."""
    rel, by = "../../", {c["slug"]: c for c in comps}
    files = [(t["layout"], t["id"], dict(m["layouts"])[t["layout"]], t["uses"]) for t, _doc in made if t.get("module") == m["id"]]
    skip = m.get("skip") or {}
    def steps(rows, numbered):
        return "".join(f'''<li><a href="#{k}" data-step="{k}"{f' data-not="{" ".join(l for l, ks in skip.items() if k in ks)}"' if any(k in ks for ks in skip.values()) else ""}>{f'<span class="tpu__n" aria-hidden="true">{i + 1}</span>' if numbered else ""}<span>{esc(n)}</span></a></li>''' for i, (k, n) in enumerate(rows))
    opts = lambda rows: "".join(f'<option value="{k}">{esc(n)}</option>' for k, n in rows)
    layouts = "" if len(files) < 2 else '<div class="seg" role="group" aria-label="Layout">' + "".join(
        f'<button type="button" data-layout="{lid}" data-file="{fid}.html" aria-pressed="{"true" if not i else "false"}">{esc(n)}</button>' for i, (lid, fid, n, _u) in enumerate(files)) + "</div>"
    sizes = "".join(f'<button type="button" data-tpl-size="{k}" aria-pressed="{"true" if k == "desktop" else "false"}" aria-label="{n} preview" title="{n}">{ico("dev-" + k)}</button>' for k, n in (("desktop", "Desktop"), ("tablet", "Tablet"), ("phone", "Phone")))
    uses = {}
    for _l, _f, _n, us in files:
        for s, lid, nm in us:
            uses.setdefault(s, (lid, nm))
    chips = "".join(f'<li><a href="{rel}{s}/#look-{lid}">{comp_ico(s)}<span>{esc(short(by[s]))}</span></a></li>' for s, (lid, nm) in uses.items())
    order = tpl.ordered()
    at = [x["id"] for x in order].index(m["id"])
    near = lambda x, word, cls: f'<a class="tpu__near {cls}" href="../{x["id"]}/"><span>{word}</span><strong>{esc(x["name"])}</strong></a>'
    first = files[0][1]
    sunny = f'<script src="{rel}assets/sunny/sunny-site.js?v={VER}" defer></script>\n'   # stands where the template shows its own messages
    desc = f"{m['name']} template: {m['blurb']} {len(m['steps'])} steps and {len(m['states'])} states, in one HTML file."
    return head(f"{m['name']} template · {SITE['name']}", desc, rel, "", f"{SITE['url']}templates/{m['id']}/") + sidebar(rel, comps, "templates", tpl_rows("../", m["id"])) + f'''<main id="main" class="page page--tpu">
  <header class="tpu__head">
    <nav class="cph__crumbs" aria-label="Breadcrumb"><a href="{rel}">{esc(SITE["name"])}</a><span aria-hidden="true">/</span><a href="../">Templates</a><span aria-hidden="true">/</span><span aria-current="page">{esc(m["name"])}</span></nav>
    <div class="tpu__title"><div><h1>{esc(m["name"])}</h1><p>{esc(m["blurb"])}</p></div>
      <div class="tpu__get"><a class="act" href="../{first}.html" data-tpl-open>{ico("arrow")}<span>Open full page</span></a><button class="act" type="button" data-tpl-copy>{ico("copy")}<span>Copy code</span></button><a class="act act--code" href="../{first}.html" download="{first}.html">{ico("download")}<span>Download</span></a></div></div>
  </header>
  <section class="tpu" data-tpu="{m["id"]}" aria-label="{esc(m["name"])}, working">
    <div class="tpu__bar">{layouts}<label class="tpu__pick"><span>Show</span><select data-tpl-step><optgroup label="Flow">{opts(m["steps"])}</optgroup><optgroup label="States">{opts(m["states"])}</optgroup></select>{ico("down")}</label>
      <div class="tpu__tools">{theme_pick()}<div class="seg seg--dev" role="group" aria-label="Preview width">{sizes}</div></div></div>
    <nav class="tpu__rail" aria-label="Steps and states">
      <h2 id="tpu-flow">Flow</h2><ol aria-labelledby="tpu-flow">{steps(m["steps"], True)}</ol>
      <h2 id="tpu-states">States</h2><ul aria-labelledby="tpu-states">{steps(m["states"], False)}</ul>
    </nav>
    <div class="tpu__stage" data-size="desktop"><div class="tpu__frame"><iframe src="../{first}.html" title="{esc(m["name"])}, working template"></iframe></div></div>
  </section>
  <section class="tpu__uses" aria-labelledby="tpu-uses"><h2 id="tpu-uses">Built from</h2><ul>{chips}</ul></section>
  <nav class="tpu__more" aria-label="More templates">{near(order[at - 1], "Previous", "") if at else "<span></span>"}{near(order[at + 1], "Next", "tpu__near--next") if at + 1 < len(order) else ""}</nav>
</main>
{footer(rel).replace(sunny, "")}
</div></div>
{tpl_scripts(rel)}</body>
</html>
'''


def backgrounds_page(comps):
    """Backgrounds: grounds to copy, drawn live with a line of sample text on each so legibility can be judged."""
    rel = "../"
    B = backgrounds
    sample = ('<div class="bgx__copy"><p class="bgx__h">Ship the calm version</p>'
              '<p class="bgx__p">Sample text, to judge how it reads.</p></div>')
    def card(l):
        js = f'<button class="act" type="button" data-bg-copy="js" aria-label="Copy the JS of {esc(l["name"])}">{ico("copy")}<span>JS</span></button>' if l.get("js") else ""
        return f'''<li class="bgx" id="bg-{l["id"]}" data-bg="{l["id"]}">
    <div class="bgx__view">{B.markup(l, sample)}</div>
    <div class="bgx__body">
      <div class="bgx__txt"><h3 class="bgx__name">{esc(l["name"])}</h3><p class="bgx__blurb">{esc(l["blurb"])}</p></div>
      <div class="bgx__act">
        <button class="act" type="button" data-bg-copy="html" aria-label="Copy the HTML of {esc(l["name"])}">{ico("copy")}<span>HTML</span></button>
        <button class="act" type="button" data-bg-copy="css" aria-label="Copy the CSS of {esc(l["name"])}">{ico("copy")}<span>CSS</span></button>
        {js}
      </div>
    </div>
  </li>'''
    speeds = "".join(f'<button type="button" data-bg-speed="{v}" aria-pressed="{"true" if v == "1" else "false"}">{n}</button>' for v, n in (("0.5", "Slow"), ("1", "Normal"), ("2", "Fast")))
    sets = "".join(f'''<section class="bgx__set" aria-labelledby="bgs-{k}">
    <h2 class="bgx__set-h" id="bgs-{k}">{esc(n)} <span class="head__n">{len(B.LOOKS)}</span></h2>
    <p class="bgx__set-p">{esc(p)}</p>
    <ul class="bgx__list" aria-label="{esc(n)}" data-bg-list>
  {"".join(card(l) for l in B.LOOKS)}
    </ul>
  </section>''' for k, n, p in B.SETS)
    desc = f"Animated mesh gradient backgrounds in plain CSS: {len(B.LOOKS)} kinds of motion, each following your theme, pausable, and still under reduced motion."
    css = f'<link rel="stylesheet" href="styles.css?v={VER}">\n'
    return head(f"Backgrounds · {SITE['name']}", desc, rel, css, SITE["url"] + "backgrounds/") + sidebar(rel, comps, "backgrounds", [(f'#bg-{l["id"]}', l["name"]) for l in B.LOOKS]) + f'''<main id="main" class="page">
  <section class="head">
    {page_crumbs(rel, "Backgrounds")}
    <h1 class="head__title">Backgrounds <span class="head__n">{len(B.LOOKS)}</span></h1>
    <p class="head__blurb">Grounds for a page or a panel, in plain CSS that follows your theme. They stop under reduced motion, and each carries a pause.</p>
  </section>
  <div class="tplv__bar bgx__bar">
    <div class="bgx__ctl">
      <button class="act bgx__pause" type="button" data-bg-pause aria-pressed="false">{ico("pause")}<span>Pause motion</span></button>
      <div class="seg" role="group" aria-label="Speed">{speeds}</div>
    </div>
    {theme_pick()}
  </div>
  {sets}
</main>
{footer(rel)}
</div></div>
<script type="application/json" id="bg-data">{B.data_json()}</script>
<script src="{rel}assets/js/gallery.js?v={VER}" defer></script>
<script src="{rel}assets/js/backgrounds.js?v={VER}" defer></script>
</body>
</html>
'''


DESCRIBE_TRIES = ["Dark pricing cards, three plans, the middle one highlighted", "A sign-in form with a password field", "Stat cards for monthly revenue and open orders"]


def script_file(c):
    return ((getattr(c.get("model"), "JS", None) or {}).get("file")) or _js_file(c)


def describe_page(comps):
    """docs/describe/: say what you need, or show a screenshot, and get it from the gallery's own styles (assets/js/describe.js, ai/)."""
    rel = "../"
    ai = SITE.get("ai", "")
    n = sum(len(c["styles"]) for c in comps)
    desc = f"Say what you need and get it built from {SITE['name']}'s own components, or find the styles closest to it."
    tries = "".join(f'<li><button class="chip" type="button" data-ds-try>{esc(x)}</button></li>' for x in DESCRIBE_TRIES)
    return head(f"Describe it · {SITE['name']}", desc, rel, "", SITE["url"] + "describe/") + sidebar(rel, comps, "describe") + f'''<main id="main" class="page">
  <section class="head">
    {page_crumbs(rel, "Explore")}
    <h1 class="head__title">Describe it</h1>
    <p class="head__blurb">Say what you need and get it from the gallery's {n} styles.</p>
  </section>
  <div class="ds" data-ds data-v="{VER}" data-server="{esc(ai)}">
    <form class="ds__box" data-ds-form>
      <label class="ds__label" for="ds-ask">What do you need?</label>
      <textarea class="ds__ask" id="ds-ask" rows="3" maxlength="300" placeholder="Dark pricing cards, three plans, the middle one highlighted" aria-describedby="ds-say" data-ds-ask></textarea>
      <div class="ds__shot" data-ds-shot hidden><img class="ds__thumb" alt="Your screenshot" data-ds-thumb><span data-ds-shot-name></span><button class="act" type="button" data-ds-unshot>{ico("x")}<span>Remove</span></button></div>
      <div class="ds__row">
        <span class="ds__pic" data-ds-pic hidden><input class="ds__file" type="file" id="ds-file" accept="image/png,image/jpeg,image/webp" aria-describedby="ds-private" data-ds-file><label class="act ds__add" for="ds-file">{ico("g-icons")}<span>Match a screenshot</span></label></span>
        <button class="ds__go" type="submit" data-ds-go><span data-ds-go-text>{"Build it" if ai else "Find it"}</span></button>
      </div>
    </form>
    <p class="ds__private" id="ds-private" data-ds-private hidden>What you send goes to Claude, Anthropic's AI, through the gallery's server. The gallery doesn't keep it. Leave out private details.</p>
    <ul class="ds__tries" aria-label="Examples">{tries}</ul>
    <div class="ds__said" role="status"><p class="ds__say" id="ds-say" data-ds-say></p><p class="ds__note" data-ds-note hidden></p></div>
    <section class="ds__out" aria-label="Result" data-ds-out hidden>
      <div class="ds__bar">
        <p class="ds__used" data-ds-used></p>
        <div class="seg" role="group" aria-label="Preview background"><button type="button" data-ds-mode="light" aria-pressed="true">Light</button><button type="button" data-ds-mode="dark" aria-pressed="false">Dark</button></div>
        <button class="act" type="button" data-ds-html>{ico("copy")}<span>Copy HTML</span></button>
        <button class="act" type="button" data-ds-css>{ico("copy")}<span>Copy CSS</span></button>
        <button class="act" type="button" data-ds-down>{ico("download")}<span>Download HTML</span></button>
      </div>
      <iframe class="ds__frame" sandbox="allow-scripts" title="Preview" data-ds-frame></iframe>
    </section>
    <section class="ds__near" aria-labelledby="ds-near" data-ds-near hidden>
      <h2 class="ds__h" id="ds-near" data-ds-near-title>Closest styles</h2>
      <ul class="ds__grid" data-ds-grid></ul>
    </section>
    <noscript><p class="ds__note">This page needs JavaScript. <a href="{rel}">Browse all components</a> instead.</p></noscript>
  </div>
</main>
{footer(rel)}
</div></div>
<script src="{rel}assets/js/gallery.js?v={VER}" defer></script>
<script src="{rel}assets/js/demos.js?v={VER}" defer></script>
<script src="{rel}assets/js/describe.js?v={VER}" defer></script>
</body>
</html>
'''


PKG = ROOT / "package"
PKG_NAME = "ui-gallery-css"  # not yet checked on npm; publishing needs the owner's account


def write_package(comps):
    """package/: what an npm package would ship. Tokens, Tailwind files, every look's CSS (alone and per
    component) and the component scripts. Rebuilt from scratch each time; publish with `npm publish ./package`."""
    if PKG.exists():
        shutil.rmtree(PKG)
    (PKG / "css").mkdir(parents=True)
    (PKG / "js").mkdir()
    for f in ("tokens.css", "tokens.json", "tailwind.preset.js", "tailwind.css"):
        shutil.copyfile(OUT / "tokens" / f, PKG / f)
    rows = []
    for c in comps:
        (PKG / "css" / f"{c['slug']}.css").write_text(component_css(c))
        (PKG / "css" / c["slug"]).mkdir()
        for s in c["styles"]:
            (PKG / "css" / c["slug"] / f"{s['id']}.css").write_text(
                f"/* {SITE['name']} · {c['name']} · {s['name']} · {SITE['url']}{c['slug']}/#look-{s['id']} */\n{s['css'].strip()}\n")
        js = ((getattr(c.get("model"), "JS", None) or {}).get("file")) or _js_file(c)  # complete pages name it on the model
        if js:
            shutil.copyfile(SRC / "assets" / "js" / "patterns" / js, PKG / "js" / js)
        rows.append(f"| {c['name']} | `css/{c['slug']}.css` | {len(c['styles'])} | {('`js/' + js + '`') if js else '–'} |")
    shutil.copyfile(ROOT / "LICENSE", PKG / "LICENSE")
    pkg = {
        "name": PKG_NAME, "version": VERSION,
        "description": "Copy-paste UI styles as plain CSS: " + str(sum(len(c["styles"]) for c in comps)) + " styles for " + str(len(comps)) + " components, design tokens with light and dark, and Tailwind presets.",
        "license": "MIT", "author": SITE["author"], "homepage": SITE["url"],
        "repository": {"type": "git", "url": "git+" + SITE["repo"] + ".git"},
        "keywords": ["css", "ui", "components", "design-tokens", "tailwind", "dark-mode", "accessibility"],
        "sideEffects": ["*.css"],
        "exports": {
            "./tokens.css": "./tokens.css", "./tokens.json": "./tokens.json",
            "./tailwind.preset.js": "./tailwind.preset.js", "./tailwind.css": "./tailwind.css",
            "./css/*": "./css/*", "./js/*": "./js/*", "./package.json": "./package.json",
        },
        "files": ["tokens.css", "tokens.json", "tailwind.preset.js", "tailwind.css", "css", "js", "README.md", "LICENSE"],
    }
    (PKG / "package.json").write_text(json.dumps(pkg, indent=2) + "\n")
    (PKG / "README.md").write_text(f"""# {PKG_NAME}

The looks from [{SITE['name']}]({SITE['url']}) as plain CSS files. Version {VERSION}; see the [changelog]({SITE['url']}changelog/).

```sh
npm install {PKG_NAME}
```

## Use

Load the tokens once, then only the looks you use. The markup for each look is on its page in the gallery (HTML, React, Vue, Svelte, Angular or Web component tab).

```js
import "{PKG_NAME}/tokens.css";              // light and dark, optional: every look has fallbacks
import "{PKG_NAME}/css/button/solid.css";    // one look
import "{PKG_NAME}/css/input.css";           // or every look of a component
```

Dark mode follows the system, or set `data-theme="dark"` on `<html>`. `--density` (default 1) scales the spacing of most looks.

Some components need a small script for their behaviour (opening a list, arrow keys). Load it once per page:

```html
<script src="node_modules/{PKG_NAME}/js/select.js" defer></script>
```

## Tailwind

v4: `@import "tailwindcss"; @import "{PKG_NAME}/tokens.css"; @import "{PKG_NAME}/tailwind.css";`

v3: `presets: [require("{PKG_NAME}/tailwind.preset.js")]`, with tokens.css loaded.

Either gives `bg-accent`, `text-muted`, `border-line` and the other tokens as utilities.

## What's inside

| Component | All styles | Styles | Script |
|---|---|---|---|
""" + "\n".join(rows) + "\n\nMIT licensed.\n")


def write_kit(comps):
    """docs/ui-gallery-kit.zip: everything in one download. The package folder (tokens, Tailwind, CSS, scripts),
    the page templates and the Figma plugin with its tokens, with fixed dates so rebuilds don't churn."""
    import zipfile
    def put(z, arc, data):
        info = zipfile.ZipInfo("ui-gallery-kit/" + arc, date_time=(2026, 1, 1, 0, 0, 0))
        info.compress_type = zipfile.ZIP_DEFLATED
        z.writestr(info, data)
    with zipfile.ZipFile(OUT / "ui-gallery-kit.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(PKG.rglob("*")):
            if f.is_file() and f.name not in ("package.json", "README.md"):
                rel = f.relative_to(PKG).as_posix()
                put(z, ("tokens/" + rel) if f.parent == PKG and f.suffix in (".css", ".json", ".js") else rel, f.read_bytes())
        for f in sorted(tokens.DIR.glob("*.json")):
            put(z, "tokens/source/" + f.name, f.read_bytes())
        for t in templates.FILES:
            put(z, f"templates/{t['id']}.html", templates.standalone((OUT / "templates" / f"{t['id']}.html").read_text()).encode())
        with zipfile.ZipFile(OUT / "figma-plugin.zip") as fz:
            for n in sorted(fz.namelist()):
                if not n.endswith("/"):
                    put(z, "figma-plugin/" + n.split("/", 1)[1], fz.read(n))
        put(z, "README.md", f"""# {SITE['name']} kit · {VERSION}

Everything from {SITE['url']} in one folder. MIT licensed.

- tokens/          tokens.css (light and dark), tokens.json, tailwind.css (v4), tailwind.preset.js (v3), source/ (W3C format)
- css/             every style on its own (css/<component>/<style>.css) and per component (css/<component>.css)
- js/              the scripts some components need for their behaviour; load once per page
- templates/       whole pages built from the looks, one HTML file each: open them in a browser
- figma-plugin/    in Figma desktop: Plugins > Development > Import plugin from manifest, pick manifest.json

Start: link tokens/tokens.css, then the CSS of the looks you use, and copy their HTML from the gallery
(HTML, React, Vue, Svelte, Angular or Web component tab). What changed in each release: {SITE['url']}changelog/
""".encode())


# ---------------------------------------------------------------- quiz: which component fits?

QUIZ = [
    ("People pick a shipping speed: Standard, Express or Overnight. They should compare all three before choosing.",
     [("Radio buttons", "checkbox"), ("A select", "select"), ("Checkboxes", "checkbox")], 0,
     "A few options, only one allowed, and seeing them side by side helps the choice. A select hides the options until it's opened."),
    ("People pick their country from about 190.",
     [("Radio buttons", "checkbox"), ("A select with search", "select"), ("Tabs", "tabs")], 1,
     "190 radio buttons is a wall. A select keeps it to one line, and typing to filter is quicker than scrolling."),
    ("A setting turns email alerts on for everyone, the moment it's changed.",
     [("A checkbox", "checkbox"), ("A toggle switch", "toggle")], 1,
     "A switch acts at once, like a light switch. A checkbox reads as part of a form that does nothing until it's saved."),
    ("Before creating an account, people agree to the terms.",
     [("A toggle switch", "toggle"), ("A checkbox", "checkbox")], 1,
     "It's one answer inside a form, sent with the Create account button. Nothing happens the moment it's ticked."),
    ("Tell someone their changes were saved, without stopping what they're doing.",
     [("A dialog", "modal"), ("A toast", "toast"), ("An inline alert", "alert")], 1,
     "Saving worked and nothing needs a decision: a toast says so and leaves on its own, or when dismissed."),
    ("Someone is about to delete 240 invoices, and it can't be undone.",
     [("A toast with Undo", "toast"), ("A confirmation dialog", "modal")], 1,
     "There's no undo, so it needs a decision before it happens. Name what goes, and make the button say Delete 240 invoices."),
    ("Show one invoice's details next to the list, so people can step through invoices one by one.",
     [("A dialog", "modal"), ("A side sheet", "drawer"), ("A new page", None)], 1,
     "A side sheet keeps the list in view and in place. A dialog covers the very thing people are working through."),
    ("A payment failed and the page can't go on until the card is fixed.",
     [("A toast", "toast"), ("An inline alert", "alert")], 1,
     "It has to stay until it's fixed and sit by the problem. A toast leaves, and people can miss it."),
    ("Switch between Overview, Activity and Settings of one project.",
     [("Tabs", "tabs"), ("Breadcrumbs", "breadcrumb"), ("A dropdown menu", "menu")], 0,
     "Views of the same thing, side by side, one at a time: that's tabs. Breadcrumbs show where a page sits; a menu runs actions."),
    ("Show where the page sits: Workspace, then Billing, then Invoices.",
     [("Tabs", "tabs"), ("Breadcrumbs", "breadcrumb"), ("Side navigation", "sidenav")], 1,
     "Breadcrumbs trace the path down to this page, and each step is a way back up."),
    ("An icon-only button needs its name shown on hover and focus.",
     [("A tooltip", "tooltip"), ("A toast", "toast"), ("Text under every icon", None)], 0,
     "A tooltip shows the name where the pointer or focus is. The button still needs that name as its accessible name, and on touch screens there's no hover."),
    ("People choose how many seats to buy, from 1 to 500, and the exact number matters.",
     [("A slider", "slider"), ("A number input", "number")], 1,
     "An exact number is quicker to type than to drag to. Sliders suit rough values, like volume."),
    ("Rename, Duplicate, Move and Archive, for one file.",
     [("A dropdown menu", "menu"), ("A select", "select"), ("Tabs", "tabs")], 0,
     "They're actions that happen at once. A select picks a value for a form; tabs switch views."),
]


def quiz_page(comps):
    rel = "../"
    slugs = {c["slug"] for c in comps}
    qs = []
    for i, (q, opts, ans, why) in enumerate(QUIZ, 1):
        choices = "".join(
            f'<label class="qz__opt"><input type="radio" name="q{i}" value="{j}"{" data-right" if j == ans else ""}><span>{esc(t)}</span></label>'
            for j, (t, _) in enumerate(opts))
        right_slug = opts[ans][1]
        more = f' <a href="{rel}{right_slug}/">See {esc(opts[ans][0].lower())}</a>.' if right_slug in slugs else ""
        qs.append(f'''    <li class="qz__q">
      <fieldset class="qz__set"><legend class="qz__ask"><span class="qz__n">{i}</span>{esc(q)}</legend>
        <div class="qz__opts">{choices}</div>
        <p class="qz__why" data-why aria-live="polite" hidden><b data-verdict></b> {esc(why)}{more}</p>
      </fieldset>
    </li>''')
    desc = f"Which component fits? {len(QUIZ)} quick questions on picking the right control, with why."
    return head(f"Which component fits? · {SITE['name']}", desc, rel, "", SITE["url"] + "quiz/") + sidebar(rel, comps, "quiz") + f'''<main id="main" class="page page--doc">
  <section class="head">
    {page_crumbs(rel, "Explore")}
    <h1 class="head__title">Which component fits?</h1>
    <p class="head__blurb">{len(QUIZ)} situations from real products. Pick the component you'd use; each answer says why.</p>
    <p class="qz__score" aria-live="polite" data-qz-score>0 of {len(QUIZ)} answered</p>
  </section>
  <ol class="qz" data-qz>
{chr(10).join(qs)}
  </ol>
  <p><button class="act" type="button" data-qz-reset>Start again</button></p>
</main>
{footer(rel)}
</div></div>
<script src="{rel}assets/js/gallery.js?v={VER}" defer></script>
<script src="{rel}assets/js/quiz.js?v={VER}" defer></script>
</body>
</html>
'''


ICON_SWATCHES = [("text", "Text", ""), ("violet", "Violet", "#7c3aed"), ("red", "Red", "#dc2626"),
                 ("amber", "Amber", "#d97706"), ("green", "Green", "#16a34a"), ("blue", "Blue", "#2563eb")]


def icons_page(comps, sz):
    """Every icon of the set on one grid: search, a category filter, and style, colour and size for the whole grid.
    A pick opens its panel (beside the grid on wide screens, a sheet on narrow ones): every style of it, downloads
    (SVG, PNG, WebP, at any size) and code (font, SVG, React, Vue, CSS). The grid is drawn here, in the font;
    icons.js adds search, the panel and the downloads."""
    rel = "../"
    all_icons = icons.icons()
    n = len(all_icons)
    cats = list(icons.CAT_NAMES)
    count = {c: sum(c in i["c"] for i in all_icons) for c in cats}
    styles = "".join(f'<button type="button" data-icn-style="{s}" aria-pressed="{"true" if s == "regular" else "false"}">{icons.STYLE_NAMES[s]}</button>'
                     for s in icons.STYLES)
    swatches = "".join(f'<button class="icn__sw" type="button" data-icn-color="{k}" data-value="{v}" aria-pressed="{"true" if k == "text" else "false"}" '
                       f'title="{name}" style="--sw:{v or "var(--fg)"}"><span class="sr">{name}</span></button>' for k, name, v in ICON_SWATCHES)
    sizes = "".join(f'<button type="button" data-icn-size="{x}" aria-pressed="{"true" if x == 24 else "false"}">{x}</button>' for x in (20, 24, 32, 40))
    chips = (f'<button class="chip" type="button" data-icn-cat="" aria-pressed="true">All<span class="chip__n">{n:,}</span></button>'
             + "".join(f'<button class="chip" type="button" data-icn-cat="{cats.index(c)}" aria-pressed="false">{icons.CAT_NAMES[c]}<span class="chip__n">{count[c]}</span></button>'
                       for c in sorted(cats, key=lambda c: icons.CAT_NAMES[c])))
    side_cats = [(f"#cat/{c}", icons.CAT_NAMES[c], count[c], "", f' data-side-cat="{cats.index(c)}"') for c in sorted(cats, key=lambda c: icons.CAT_NAMES[c])]
    cells = "\n".join(f'<li><button type="button" data-icn="{i["n"]}" tabindex="{0 if k == 0 else -1}"><i class="ugi ugi-{i["n"]}" aria-hidden="true"></i><span>{i["n"]}</span></button></li>'
                      for k, i in enumerate(all_icons))
    rows = "".join(f'<tr><th scope="row">{icons.STYLE_NAMES[s]}</th><td><code>{icons.style_class(s)}</code></td>'
                   + "".join(f'<td><a href="fonts/ug-icons-{s}.{f}" download>{f.upper()}</a> <small>{sz["files"][(s, f)]}</small></td>' for f in icons.FORMATS)
                   + "</tr>" for s in icons.STYLES)
    style_row = "".join(f'<button type="button" data-icn-style="{s}" aria-pressed="false" title="{icons.STYLE_NAMES[s]}"><i class="{icons.style_class(s)}" aria-hidden="true"></i><span class="sr">{icons.STYLE_NAMES[s]}</span></button>'
                        for s in icons.STYLES)
    fmt_btns = "".join(f'<button type="button" data-icn-fmt="{f}" aria-pressed="{"true" if f == "svg" else "false"}">{label}</button>'
                       for f, label in (("svg", "SVG"), ("png", "PNG"), ("webp", "WebP")))
    code_tabs = "".join(f'<button type="button" role="tab" id="icn-tab-{k}" data-icn-lang="{k}" aria-selected="{"true" if k == "font" else "false"}" aria-controls="icn-code" tabindex="{0 if k == "font" else -1}">{name}</button>'
                        for k, name in (("font", "Font"), ("svg", "SVG"), ("react", "React"), ("vue", "Vue"), ("css", "CSS")))
    fmt_th = "".join(f'<th scope="col">{f.upper()}</th>' for f in icons.FORMATS)
    px = "".join(f'<option value="{x}"{" selected" if x == 256 else ""}>{x} px</option>' for x in (16, 20, 24, 32, 48, 64, 96, 128, 256, 512, 1024))
    desc = f"{n:,} icons in six styles: use them as a font, or download SVG, PNG or WebP in any colour and size."
    css = (f'<link rel="stylesheet" href="ug-icons.css?v={VER}">\n<link rel="stylesheet" href="{rel}assets/css/icons.css?v={VER}">\n'
           f'<link rel="preload" href="fonts/ug-icons-regular.woff2" as="font" type="font/woff2" crossorigin>\n')
    return head(f"Icons · {SITE['name']}", desc, rel, css, SITE["url"] + "icons/") + sidebar(rel, comps, "icons", side_cats) + f'''<main id="main" class="page icn" data-icn data-src="data/">
  <section class="head">
    {page_crumbs(rel, "Icons")}
    <h1 class="head__title">Icons <span class="head__n">{n:,}</span></h1>
    <p class="head__blurb">Every icon in six styles. Use them as a font, or download SVG, PNG or WebP in any colour and size.</p>
    <div class="icn__get">
      <a class="act" href="ug-icons-font.zip" download>{ico("download")}<span>Font kit</span><small>{sz["font"]}</small></a>
      <a class="act" href="ug-icons-svg.zip" download>{ico("download")}<span>All SVGs</span><small>{sz["svg"]}</small></a>
      <a class="act act--quiet" href="#use">How to use</a>
      <span class="icn__credit">Drawn by <a href="https://phosphoricons.com" rel="noopener">Phosphor Icons</a> · MIT</span>
    </div>
  </section>
  <div class="icn__bar" data-icn-bar>
    <label class="icn__find">{ico("search")}<input type="search" data-icn-q placeholder="Search {n:,} icons" aria-label="Search icons" autocomplete="off" spellcheck="false"></label>
    <div class="icn__ctl">
      <div class="seg" role="group" aria-label="Style">{styles}</div>
      <div class="icn__colors" role="group" aria-label="Colour">{swatches}<label class="icn__sw icn__sw--pick" title="Any colour"><input type="color" data-icn-pick value="#7c5cff" aria-label="Any colour"></label></div>
      <div class="seg" role="group" aria-label="Size">{sizes}</div>
    </div>
  </div>
  <div class="bar__chips icn__cats" role="group" aria-label="Category">{chips}</div>
  <p class="icn__count"><span data-icn-count>{n:,} icons</span></p>
  <p class="sr" aria-live="polite" data-icn-live></p>
  <div class="icn__body" data-icn-body>
    <div class="icn__main">
      <ul class="icn__grid" data-icn-grid aria-label="Icons" style="--isz:24px">
{cells}
      </ul>
      <div class="icn__empty" data-icn-empty hidden><p>No icons match <b data-icn-q-echo></b>.</p><button class="act" type="button" data-icn-clear>Clear search</button></div>
    </div>
    <dialog class="icn__panel" data-icn-panel aria-labelledby="icn-name">
      <div class="icn__ph"><h2 class="icn__name" id="icn-name" data-icn-name></h2><button class="act act--icon" type="button" data-icn-close aria-label="Close">{ico("x")}</button></div>
      <div class="icn__stage" data-icn-stage><i aria-hidden="true" data-icn-big></i></div>
      <div class="icn__styles" role="group" aria-label="Style" data-icn-styles>{style_row}</div>
      <p class="icn__tags" data-icn-tags></p>
      <div class="icn__dl">
        <div class="seg" role="group" aria-label="File type">{fmt_btns}</div>
        <label class="state" data-icn-px-wrap hidden><span class="sr">Size</span><select data-icn-px>{px}</select></label>
        <button class="act act--go" type="button" data-icn-download>{ico("download")}<span>Download</span></button>
      </div>
      <div class="icn__code">
        <div class="icn__codebar"><div class="insp__tabs" role="tablist" aria-label="Code">{code_tabs}</div>
          <button class="act" type="button" data-icn-copy>{ico("copy")}<span>Copy</span></button></div>
        <pre class="icn__pre" id="icn-code" role="tabpanel" aria-labelledby="icn-tab-font" tabindex="0"><code data-icn-code></code></pre>
      </div>
    </dialog>
  </div>
  <section class="icn__use" id="use">
    <h2 class="sub">Use as a font</h2>
    <pre class="icn__pre icn__pre--box" tabindex="0"><code>&lt;link rel="stylesheet" href="ug-icons.css"&gt;

&lt;i class="ugi ugi-house" aria-hidden="true"&gt;&lt;/i&gt;
&lt;i class="ugi-bold ugi-house" aria-hidden="true"&gt;&lt;/i&gt;</code></pre>
    <p class="icn__note">The first class picks the style, the second the icon. Colour follows <code>color</code>, size follows <code>font-size</code>. An icon with no text beside it needs a name: <code>role="img" aria-label="Delete"</code>.</p>
    <div class="icn__files"><table><thead><tr><th scope="col">Style</th><th scope="col">Class</th>{fmt_th}</tr></thead><tbody>{rows}</tbody></table></div>
    <p class="icn__note">The CSS: <a href="ug-icons.css" download>ug-icons.css</a>. The font kit has it with every font; All SVGs has every icon in every style as its own file.</p>
  </section>
  <noscript><p class="icn__note">Search, colours and downloads need JavaScript; the grid and the font files work without it.</p></noscript>
</main>
{footer(rel)}
</div></div>
<script src="{rel}assets/js/gallery.js?v={VER}" defer></script>
<script src="{rel}assets/js/icons.js?v={VER}" defer></script>
</body>
</html>
'''


def mascots_page(comps):
    """The two mascots, live: a stage that follows the pointer and answers taps, and a picker of every emotion and
    action. Everything is drawn by mascots.js (art and CSS copied from portfolio-motion)."""
    rel = "../"
    sunny = MASCOTS[0][3]
    modes = "".join(f'<button type="button" data-msc-mode="{k}" aria-pressed="{"true" if k == "sunny" else "false"}">{n}</button>'
                    for k, n in (("sunny", "Sunny"), ("puppy", "Puppy"), ("together", "Together")))
    desc = "Sunny and Puppy, live: every emotion and action, and how they answer a tap."
    css = f'<link rel="stylesheet" href="{rel}assets/css/mascots.css?v={VER}">\n'
    return head(f"Mascots · {SITE['name']}", desc, rel, css, SITE["url"] + "mascots/") + sidebar(rel, comps, "mascots") + f'''<main id="main" class="page page--doc msc" data-msc>
  <section class="head">
    {page_crumbs(rel, "Mascots")}
    <div class="head__row"><span class="head__tile" aria-hidden="true">{ico("g-mascots")}</span><h1 class="head__title">Mascots</h1></div>
    <p class="head__blurb">Sunny and Puppy from the portfolio, live. They watch your pointer, answer a tap, and play any emotion or action you pick.</p>
  </section>
  <div class="msc__bar">
    <div class="seg msc__modes" role="group" aria-label="On stage">{modes}</div>
    <button class="act msc__sound" type="button" data-msc-sound aria-pressed="false">{ico("sound")}<span>Sound</span></button>
  </div>
  <div class="msc__play">
    <div class="msc__left">
      <div class="msc__stage" data-msc-stage data-mode="sunny"><div class="msc__floor"></div></div>
      <div class="msc__status">
        <p class="msc__now" data-msc-now>Sunny, resting</p>
        <div class="msc__btns"><button class="act" type="button" data-msc-again>{ico("replay")}<span>Play again</span></button><button class="act" type="button" data-msc-rest>Rest</button></div>
      </div>
      <p class="msc__hint" id="msc-hint">Tap once, twice or three times. With a mouse, move slowly over it to pet it.</p>
      <p class="sr" data-msc-live aria-live="polite"></p>
    </div>
    <div class="msc__panel">
      <div class="ctabs msc__kinds"><div class="ctabs__list" role="tablist" aria-label="Pick from">
        <button class="ctab msc__tab" type="button" role="tab" id="msc-k-emotions" data-msc-kind="emotions" aria-selected="true" aria-controls="msc-grid">Emotions<span class="ctab__n">{len(sunny)}</span></button>
        <button class="ctab msc__tab" type="button" role="tab" id="msc-k-actions" data-msc-kind="actions" aria-selected="false" aria-controls="msc-grid" tabindex="-1">Actions<span class="ctab__n">21</span></button>
      </div></div>
      <div class="msc__scroll" role="tabpanel" id="msc-grid" aria-labelledby="msc-k-emotions" tabindex="0"><ul class="msc__grid" data-msc-grid></ul></div>
    </div>
  </div>
  <noscript><p class="msc__hint">The mascots are drawn by script; turn JavaScript on to see them.</p></noscript>
</main>
{footer(rel)}
</div></div>
<script src="{rel}assets/js/gallery.js?v={VER}" defer></script>
<script src="{rel}assets/js/mascots.js?v={VER}" defer></script>
</body>
</html>
'''


def embed_page():
    """docs/embed/: one style on its own, for an iframe in docs, a blog or a design review. ?c=<component>&s=<style id>,
    and &theme=dark or light (otherwise the reader's system). Draws the style from its component's styles.json with
    the tokens and the component's script; a small link back to the gallery is the only chrome."""
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
{HTTPS_UP}
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>Embedded style · {esc(SITE["name"])}</title>
<link rel="stylesheet" href="../tokens/tokens.css?v={VER}">
<style>
  html, body {{ height: 100%; margin: 0; }}
  body {{ display: grid; place-items: center; padding: 24px; box-sizing: border-box; background: var(--bg, #fff); color: var(--fg, #111318); font: 14px/1.45 system-ui, -apple-system, "Segoe UI", Roboto, sans-serif; }}
  .ue {{ max-width: 100%; }}
  .ue__by {{ position: fixed; right: 10px; bottom: 8px; color: var(--muted, #666e7b); font-size: 11px; text-decoration: none; }}
  .ue__by:hover, .ue__by:focus-visible {{ color: var(--fg, #111318); text-decoration: underline; }}
  .ue__msg {{ color: var(--muted, #666e7b); }}
</style>
<script>(function(){{var t=new URLSearchParams(location.search).get("theme");if(t==="dark"||t==="light")document.documentElement.dataset.theme=t;}})();</script>
</head>
<body>
<main class="ue" data-ue><p class="ue__msg">Loading…</p></main>
<a class="ue__by" data-ue-by href="../" target="_blank" rel="noopener">{esc(SITE["name"])}</a>
<script>
(function () {{
  var q = new URLSearchParams(location.search), c = (q.get("c") || "").replace(/[^a-z0-9-]/g, ""), id = q.get("s") || "", box = document.querySelector("[data-ue]");
  function fail(t) {{ box.innerHTML = '<p class="ue__msg"></p>'; box.firstChild.textContent = t; }}
  if (q.get("bare")) document.querySelector("[data-ue-by]").hidden = true;
  if (!c || !id) return fail("Add ?c=<component>&s=<style> to the address.");
  fetch("../" + c + "/styles.json?v={VER}").then(function (r) {{ if (!r.ok) throw 0; return r.json(); }}).then(function (d) {{
    var st = d.styles[id]; if (!st) return fail("That style isn't in the gallery any more.");
    var css = document.createElement("link"); css.rel = "stylesheet"; css.href = "../" + c + "/styles.css?v={VER}"; document.head.appendChild(css);
    box.innerHTML = st.html; document.title = st.name + " · " + d.name + " · {esc(SITE["name"])}";
    var by = document.querySelector("[data-ue-by]"); by.href = "../" + c + "/#" + (st.look ? "look-" + id : "styles"); by.textContent = st.name + " · {esc(SITE["name"])}";
    if (d.script) {{ var s = document.createElement("script"); s.src = "../assets/js/patterns/" + d.script + "?v={VER}"; document.body.appendChild(s); }}
    /* tell a parent page how tall the style is, so it can size the frame (the gallery's front page does) */
    /* a menu or popover that opens past the style (positioned, so it doesn't change the style's own height) grows
       the frame by its overflow, added as bottom padding so the centred style stays put; kept once grown, so the
       frame doesn't jump each time it opens and closes */
    var extra = 0;
    function reach() {{ var b = 0; box.querySelectorAll("*").forEach(function (el) {{ var r = el.getBoundingClientRect(); if (r.height && r.bottom > b && (el.checkVisibility ? el.checkVisibility({{ opacityProperty: true, visibilityProperty: true }}) : getComputedStyle(el).visibility !== "hidden")) b = r.bottom; }}); return b; }}
    function tell() {{
      if (parent === window) return;
      /* the frame is base + extra tall with extra as bottom padding, so the centred style never moves */
      var base = Math.max(160, Math.ceil(box.getBoundingClientRect().height) + 48), need = Math.ceil(reach() + 12) - base;
      if (need > extra) {{ extra = need; document.body.style.paddingBottom = (24 + extra) + "px"; }}
      parent.postMessage({{ ug: "embed-height", h: base + extra }}, "*");
    }}
    var raf; function soon() {{ cancelAnimationFrame(raf); raf = requestAnimationFrame(tell); }}
    css.addEventListener("load", tell); if (window.ResizeObserver) new ResizeObserver(tell).observe(box);
    new MutationObserver(soon).observe(box, {{ attributes: true, childList: true, subtree: true }});
    box.addEventListener("transitionend", soon, true); box.addEventListener("animationend", soon, true);
  }}).catch(function () {{ fail("Couldn't load this style."); }});
}})();
</script>
</body>
</html>
'''


def main(argv):
    only = set(argv) or None
    comps_all = load_components()
    comps = [c for c in comps_all if not only or c["slug"] in only]
    date_components(comps_all)
    OUT.mkdir(exist_ok=True)
    (OUT / ".nojekyll").write_text("")
    (OUT / "CNAME").write_text(SITE["url"].split("//")[1].strip("/") + "\n")  # GitHub Pages reads the custom domain from here
    if (OUT / "assets").exists():
        shutil.rmtree(OUT / "assets")
    shutil.copytree(SRC / "assets", OUT / "assets")
    facts = sunny_facts.build(SITE, GROUPS, comps_all, CHANGES, len(icons.icons()), icons.STYLES, [m["name"] for m in tpl.ordered()])
    sunny_facts.inject(OUT / "assets" / "sunny" / "knowledge.js", facts)
    (OUT / "assets" / "css" / "theme.css").write_text(tokens.gallery_css(TOKENS))
    (OUT / "assets" / "search.json").write_text(json.dumps(search_index(comps_all), ensure_ascii=False, separators=(",", ":")))
    write_tokens()
    plugin_zip()
    for c in comps:
        d = OUT / c["slug"]
        d.mkdir(exist_ok=True)
        c["hist"] = history.build(c, CHANGES)  # also dates each style for its New badge
        (d / "index.html").write_text(component_page(c, comps_all))
        (d / "styles.css").write_text(component_css(c))
        (d / "styles.json").write_text(styles_json(c))
        (d / "history.json").write_text(json.dumps(c["hist"], ensure_ascii=False, separators=(",", ":")))
        if c.get("model"):
            (d / "forced.css").write_text("/* Gallery only: hover and focus drawn on demand by the state switcher. Not part of the styles. */\n"
                                          + "\n".join(complete.forced_css(L["css"], getattr(c["model"], "FORCE_FIRST", None)) for L in c["styles"] if L.get("look"))
                                          # Creative styles too, so their hover and press can be drawn for Figma (gallery.js pointerStates)
                                          + "\n" + "\n".join(complete.forced_css(L["css"]) for L in c["styles"] if not L.get("look")) + "\n")
    (OUT / "index.html").write_text(discover_page(comps_all))
    for key, fn in (("design-tokens", tokens_page), ("accessibility", accessibility_page), ("guidelines", guidelines_page), ("privacy", privacy_page)):
        (OUT / key).mkdir(exist_ok=True)
        (OUT / key / "index.html").write_text(fn(comps_all))
    (OUT / "components").mkdir(exist_ok=True)
    (OUT / "components" / "index.html").write_text(moved_page())
    (OUT / "assets" / "css" / "overview.css").write_text(overview_css(comps_all))
    (OUT / "quiz").mkdir(exist_ok=True)
    (OUT / "quiz" / "index.html").write_text(quiz_page(comps_all))
    icons.write(OUT, VER)
    (OUT / "icons" / "index.html").write_text(icons_page(comps_all, icons.sizes(OUT)))
    (OUT / "mascots").mkdir(exist_ok=True)
    (OUT / "mascots" / "index.html").write_text(mascots_page(comps_all))
    (OUT / "embed").mkdir(exist_ok=True)
    (OUT / "embed" / "index.html").write_text(embed_page())
    (OUT / "changelog").mkdir(exist_ok=True)
    (OUT / "changelog" / "index.html").write_text(changelog_page(comps_all))
    tdir = OUT / "templates"
    tdir.mkdir(exist_ok=True)
    made = templates.make({c["slug"]: c for c in comps_all if c.get("model")}, tokens.public_css(TOKENS),
                          lambda f: (SRC / "assets" / "js" / "patterns" / f).read_text())
    for t, doc in made:
        (tdir / f"{t['id']}.html").write_text(doc)
    (tdir / "index.html").write_text(templates_page(comps_all, made))
    for m in tpl.MODULES:
        (tdir / m["id"]).mkdir(exist_ok=True)
        (tdir / m["id"] / "index.html").write_text(template_page(comps_all, m, made))
    (OUT / "backgrounds").mkdir(exist_ok=True)
    (OUT / "backgrounds" / "styles.css").write_text(backgrounds.css_all())
    (OUT / "backgrounds" / "index.html").write_text(backgrounds_page(comps_all))
    ai_catalog.write(OUT, comps_all, group_of, script_file)
    (OUT / "describe" / "index.html").write_text(describe_page(comps_all))
    (OUT / "collection").mkdir(exist_ok=True)
    (OUT / "collection" / "index.html").write_text(collection_page(comps_all))
    unknown = {x for r in CHANGES for e in r["entries"] for x in e.get("components", [])} - {c["slug"] for c in comps_all} - {"*"}
    if unknown:
        raise SystemExit(f"changelog.json names unknown components: {sorted(unknown)}")
    shutil.copyfile(SRC / "share.jpg", OUT / "share.jpg")
    if not only:
        write_package(comps_all)
        write_kit(comps_all)
        sunny_facts.write(OUT, facts)
    total = sum(len(c["styles"]) for c in comps_all)
    print(f"docs/: entry + {len(comps)} component page(s) built · {len(comps_all)} components · {total} styles")
    if not only:  # FG-36: the README and the Figma listing say what the build made (check.py fails if they drift)
        for f in doc_counts.sync(len(comps_all), total):
            print(f"{f}: counts updated to {len(comps_all)} components, {total:,} styles")
    drift = sync_sunny.stale()
    if drift:
        print("Sunny: the engine copies differ from portfolio-motion (" + ", ".join(drift) + "): run tools/sync_sunny.py, then build again")


if __name__ == "__main__":
    main(sys.argv[1:])
