#!/usr/bin/env python3
"""Validate one or more style modules: python3 tools/check.py styles/button.py [styles/input.py ...]
Exit code 1 if any module has errors. Warnings do not fail the check."""
import importlib.util, re, sys
from pathlib import Path

import behaviour
import rounding
import rules
import tokens

TOKENS = tokens.load()
VAR = re.compile(r"var\(\s*--([\w-]+)\s*(?:,\s*([^()]*?(?:\([^()]*\))?[^()]*?))?\)")

REQUIRED_COMPONENT = ("slug", "name", "prefix", "blurb", "families")
REQUIRED_STYLE = ("id", "name", "family", "tags", "html", "css")
INTERACTIVE = {"button", "approval", "rules", "mapper", "datagrid", "chart", "input", "checkbox", "radio", "segmented", "chips", "searchbar", "rating", "carousel", "chat", "composer", "popover", "coachmark", "pricing", "lightbox", "colorpicker", "password", "countdown", "onboarding", "testimonial", "richtext", "compare", "diff", "video", "audio", "cropper", "cart", "invoice", "ticket", "consent", "settings", "signature", "megamenu", "files", "seats", "gantt", "orgchart", "mindmap", "weather", "mappins", "savebar", "toggle", "tabs", "menu", "pagination", "accordion", "modal", "flow"}


def load(path):
    spec = importlib.util.spec_from_file_location(Path(path).stem, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def strip_comments(css):
    return re.sub(r"/\*.*?\*/", "", css, flags=re.S)


# The completeness standard: what a complete component's page must demonstrate.
COMPLETE = {
    "richtext": dict(
        states={"default", "hover", "focus", "pressed", "on", "mixed", "disabled", "readonly"},
        edges={"roving-tabindex", "aria-pressed", "mixed-selection", "text-style-select", "overflow-menu", "shortcuts", "disabled-in-code",
               "link-field", "undo-redo", "not-colour", "touch-size", "translation", "rtl", "forced-colors", "reduced-motion"},
    ),
    "compare": dict(
        states={"default", "hover", "focus", "pressed", "highlighted", "current", "loading"},
        edges={"table-semantics", "tick-with-text", "sticky-header", "sticky-first-column", "groups", "plan-switcher", "partial-value",
               "footnotes", "many-plans", "long-feature", "announce", "translation", "rtl", "narrow", "forced-colors"},
    ),
    "video": dict(
        states={"default", "hover", "focus", "playing", "paused", "buffering", "ended", "muted", "error"},
        edges={"native-fallback", "no-autoplay", "captions", "keyboard", "scrub", "announce", "fullscreen", "speed", "poster", "no-src",
               "touch-size", "controls-stay", "translation", "rtl", "forced-colors", "reduced-motion"},
    ),
    "audio": dict(
        states={"default", "hover", "focus", "playing", "paused", "buffering", "ended", "muted", "error"},
        edges={"native-fallback", "no-autoplay", "transcript", "keyboard", "scrub", "announce", "speed", "long-title", "no-src",
               "one-at-a-time", "touch-size", "translation", "rtl", "narrow", "forced-colors", "reduced-motion"},
    ),
    "chart": dict(
        states={"default", "hover", "focus", "partial", "loading", "empty", "error"},
        edges={"table", "from-zero", "missing", "partial", "zero", "one-value", "many-points", "big-numbers", "colour", "too-many", "keyboard",
               "touch", "loading", "empty", "error", "long-names", "translation", "rtl", "narrow", "print", "forced-colors"},
    ),
    "datagrid": dict(
        states={"default", "hover", "focus", "editing", "range", "saving", "saved", "invalid", "sorted", "loading", "empty", "error"},
        edges={"type-or-edit", "escape", "invalid", "saving", "failed", "undo", "range", "paste", "freeze", "width", "read-only", "blank", "keyboard",
               "many-rows", "touch", "empty", "loading", "translation", "rtl", "forced-colors"},
    ),
    "savebar": dict(
        states={"default", "hover", "focus", "pressed", "saving", "saved", "invalid", "failed", "conflict"},
        edges={"count", "changed-back", "discard", "validation", "never-disabled", "double-save", "saved", "failed", "conflict", "leaving",
               "covers", "keyboard", "announce", "long-text", "translation", "rtl", "narrow", "reduced-motion", "forced-colors"},
    ),
    "approval": dict(
        states={"default", "hover", "focus", "saving", "passed", "asking", "reason", "returned", "approved", "declined", "failed"},
        edges={"who-now", "reason", "where-back", "returned", "undo", "any-of", "both", "away", "same-person", "late", "reminded", "changed",
               "someone-first", "no-right", "failed", "many", "long-text", "translation", "rtl", "narrow", "forced-colors"},
    ),
    "rules": dict(
        states={"default", "hover", "focus", "group", "empty", "missing", "removed", "checking", "none"},
        edges={"all-any", "groups", "field-change", "no-value", "missing", "empty", "nothing", "impossible", "removed", "last-action", "two-actions",
               "gone", "many", "keyboard", "announce", "translation", "rtl", "narrow", "forced-colors"},
    ),
    "mapper": dict(
        states={"default", "hover", "focus", "reading", "fix", "need", "skipped", "importing", "done", "failed"},
        edges={"guess", "unknown", "need", "twice", "fix", "many-bad", "skip", "dates", "choice", "empty-file", "reading", "importing", "failed", "undo",
               "keyboard", "announce", "long-text", "translation", "rtl", "narrow", "forced-colors"},
    ),
    "cropper": dict(
        states={"default", "hover", "focus", "dragging", "zoomed", "locked-ratio", "loading", "error", "disabled"},
        edges={"keyboard", "no-drag-needed", "announce", "bounds", "min-size", "aspect-lock", "zoom", "rotate", "round-mask", "output",
               "no-src", "touch-size", "translation", "rtl", "forced-colors", "reduced-motion"},
    ),
    "signature": dict(
        states={"default", "hover", "focus", "drawing", "signed", "typed", "error", "disabled"},
        edges={"keyboard-alternative", "clear-and-undo", "empty-submit", "pointer-and-touch", "scroll-lock", "resize", "consent-text",
               "honest-record", "date-stamp", "long-name", "no-script", "touch-size", "translation", "rtl", "narrow", "forced-colors"},
    ),
    "megamenu": dict(
        states={"default", "hover", "focus", "open", "current", "stacked"},
        edges={"disclosure-not-menu", "escape-closes", "focus-return", "click-not-hover", "one-open", "outside-click", "current-page",
               "many-links", "long-label", "featured-card", "no-script", "touch-size", "translation", "rtl", "narrow", "forced-colors"},
    ),
    "files": dict(
        states={"default", "hover", "focus", "selected", "grid", "empty", "loading", "error"},
        edges={"row-semantics", "select-all", "bulk-actions", "sort", "folders-first", "type-not-colour", "sizes-and-dates", "long-name",
               "many-items", "open-with-keyboard", "no-script", "touch-size", "translation", "rtl", "narrow", "forced-colors"},
    ),
    "seats": dict(
        states={"default", "hover", "focus", "selected", "unavailable", "limit", "error", "loading"},
        edges={"seat-names", "status-not-colour", "selection-limit", "live-total", "accessible-seats", "price-tiers", "aisles-and-gaps",
               "many-seats", "keyboard-grid", "no-script", "touch-size", "translation", "rtl", "narrow", "forced-colors"},
    ),
    "gantt": dict(
        states={"default", "hover", "focus", "done", "late", "today", "empty", "loading"},
        edges={"table-semantics", "dates-as-text", "status-not-colour", "today-marker", "milestones", "dependencies", "groups",
               "long-task-name", "many-tasks", "scroll-region", "print", "narrow", "translation", "rtl", "forced-colors"},
    ),
    "diff": dict(
        states={"default", "hover", "focus", "selected", "collapsed", "identical", "error", "loading"},
        edges={"sign-not-colour", "ins-del-semantics", "table-semantics", "line-numbers", "unchanged-fold", "long-line", "many-changes", "whitespace-only",
               "new-file", "deleted", "moved-block", "layout-switch", "scroll-region", "print", "no-script", "touch-size", "translation", "rtl", "narrow",
               "forced-colors"},
    ),
    "orgchart": dict(
        states={"default", "hover", "focus", "selected", "collapsed", "vacant", "empty", "loading"},
        edges={"nested-lists", "reports-count", "collapse", "keyboard", "dotted-line", "vacancy", "many-reports", "deep-levels",
               "long-name", "no-photo", "scroll-region", "print", "no-script", "touch-size", "translation", "rtl", "narrow", "forced-colors"},
    ),
    "mindmap": dict(
        states={"default", "hover", "focus", "selected", "collapsed", "empty", "loading"},
        edges={"nested-lists", "reading-order", "two-sides", "branch-not-colour", "collapse", "keyboard", "long-topic", "many-branches",
               "deep-levels", "scroll-region", "no-script", "touch-size", "translation", "rtl", "narrow", "forced-colors"},
    ),
    "flow": dict(
        states={"default", "hover", "focus", "selected", "needs-setup", "error", "paused", "running", "empty", "loading"},
        edges={"nested-lists", "reading-order", "kind-not-colour", "status-not-colour", "branches", "joins-and-ends", "long-title", "many-steps", "deep-nesting",
               "add-button-names", "keyboard-reorder", "focus-return", "scroll-region", "no-script", "touch-size", "translation", "rtl", "narrow",
               "forced-colors", "print"},
    ),
    "weather": dict(
        states={"default", "hover", "focus", "night", "warning", "stale", "error", "loading"},
        edges={"units", "condition-as-text", "missing-data", "stale-data", "no-location", "extreme-values", "rain-chance", "time-zone",
               "hourly-scroll", "severe-warning", "long-place", "touch-size", "translation", "rtl", "narrow", "forced-colors"},
    ),
    "mappins": dict(
        states={"default", "hover", "focus", "selected", "cluster", "empty", "error", "loading"},
        edges={"list-alternative", "pin-names", "status-not-colour", "clusters", "overlap", "edge-of-map", "keyboard", "focus-return",
               "bring-your-map", "many-places", "contrast-on-map", "no-script", "touch-size", "translation", "rtl", "narrow", "forced-colors"},
    ),
    "cart": dict(
        states={"default", "hover", "focus", "updating", "removed", "empty", "error", "loading"},
        edges={"quantity", "remove-undo", "announce-total", "money-format", "out-of-stock", "max-quantity", "long-name", "many-items",
               "promo-code", "honest-total", "no-script", "touch-size", "translation", "rtl", "narrow", "forced-colors"},
    ),
    "invoice": dict(
        states={"default", "hover", "focus", "paid", "overdue", "draft", "loading"},
        edges={"table-semantics", "totals", "status-not-colour", "money-align", "dates", "long-description", "many-lines", "tax-and-discount",
               "part-paid", "print", "narrow", "currency", "translation", "rtl", "forced-colors"},
    ),
    "ticket": dict(
        states={"default", "hover", "focus", "pressed", "used", "expired", "cancelled", "loading"},
        edges={"code-as-text", "status-not-colour", "time-zone", "long-title", "long-name", "perforation", "stub-stacks", "several-tickets",
               "actions", "print", "translation", "rtl", "narrow", "forced-colors", "reduced-motion"},
    ),
    "consent": dict(
        states={"default", "hover", "focus", "pressed", "preferences", "on", "saved"},
        edges={"equal-weight", "nothing-preticked", "necessary-explained", "not-a-wall", "focus-order", "close-is-not-yes", "reopen",
               "announce", "long-text", "many-categories", "keyboard", "no-script", "translation", "rtl", "narrow", "forced-colors",
               "reduced-motion"},
    ),
    "settings": dict(
        states={"default", "hover", "focus", "on", "saving", "saved", "error", "disabled", "locked"},
        edges={"row-semantics", "save-status", "failed-save", "locked-by-admin", "dependent-setting", "danger-zone", "sections",
               "long-label", "no-script", "keyboard", "touch-size", "translation", "rtl", "narrow", "forced-colors", "reduced-motion"},
    ),
    "onboarding": dict(
        states={"default", "hover", "focus", "pressed", "done", "locked", "collapsed", "complete", "loading"},
        edges={"progress-text", "announce", "not-colour", "locked-step", "skip", "dismiss", "optional-step", "long-title", "many-steps",
               "resume", "no-script", "translation", "rtl", "forced-colors", "reduced-motion"},
    ),
    "testimonial": dict(
        states={"default", "hover", "focus", "pressed", "expanded", "featured", "loading"},
        edges={"quote-semantics", "long-quote", "short-quote", "no-avatar", "no-company", "rating", "logo", "source-link", "quote-language",
               "invented-people", "equal-height", "translation", "rtl", "narrow", "forced-colors"},
    ),
    "password": dict(
        states={"default", "hover", "focus", "weak", "fair", "strong", "shown", "error", "disabled"},
        edges={"rules-checklist", "announce", "not-colour", "show-hide", "paste", "password-manager", "long-password", "passphrase",
               "caps-lock", "confirm-field", "no-script", "translation", "rtl", "forced-colors", "reduced-motion"},
    ),
    "countdown": dict(
        states={"default", "hover", "focus", "pressed", "paused", "ending", "ended", "loading", "error"},
        edges={"no-per-second-announce", "announce", "pause", "honest-deadline", "absolute-date", "time-element", "days-overflow",
               "tabular-nums", "no-script", "long-label", "translation", "rtl", "narrow", "forced-colors", "reduced-motion"},
    ),
    "colorpicker": dict(
        states={"default", "empty", "filled", "hover", "focus", "disabled", "readonly", "error"},
        edges={"typing", "formats", "alpha", "presets", "recent", "eyedropper", "contrast-hint", "keyboard", "announce",
               "translation", "rtl", "invalid", "mobile", "no-js", "forced-colors", "reduced-motion"},
    ),
    "pricing": dict(
        states={"default", "hover", "focus", "pressed", "recommended", "current", "disabled"},
        edges={"billing-toggle", "announce", "long-name", "translation", "rtl", "currency", "tax-note", "many-features",
               "not-included", "contact-sales", "free-plan", "narrow", "equal-height", "forced-colors", "reduced-motion"},
    ),
    "lightbox": dict(
        states={"default", "hover", "focus", "open", "pressed", "loading", "error"},
        edges={"long-caption", "translation", "rtl", "single-image", "wrap", "keyboard", "swipe", "focus-return", "esc",
               "backdrop-dismiss", "alt-text", "announce", "small-screen", "forced-colors", "reduced-motion"},
    ),
    "popover": dict(
        states={"default", "hover", "focus", "open", "pressed", "disabled", "loading"},
        edges={"long-content", "translation", "rtl", "placement", "flip", "scroll-container", "nested", "focus-return",
               "light-dismiss", "esc", "mobile-sheet", "narrow", "announce", "forced-colors", "reduced-motion"},
    ),
    "coachmark": dict(
        states={"default", "hover", "focus", "first", "last", "single", "beacon"},
        edges={"translation", "rtl", "long-text", "progress", "skip", "keyboard", "focus-return", "target-offscreen",
               "target-missing", "small-screen", "spotlight", "dont-show-again", "announce", "forced-colors", "reduced-motion"},
    ),
    "chat": dict(
        states={"default", "hover", "focus", "sending", "sent", "read", "failed", "typing", "edited", "deleted"},
        edges={"long-word", "translation", "rtl", "emoji-only", "long-message", "code", "grouping", "day-divider",
               "unread", "attachment", "reply", "reactions", "announce", "forced-colors", "reduced-motion"},
    ),
    "composer": dict(
        states={"default", "hover", "focus", "filled", "sending", "disabled", "error"},
        edges={"translation", "rtl", "auto-grow", "max-lines", "enter-send", "ime", "empty-send", "counter",
               "attachments", "upload-progress", "mention", "reply", "safe-area", "forced-colors", "reduced-motion"},
    ),
    "input": dict(
        states={"default", "hover", "focus", "filled", "disabled", "readonly", "error", "success", "loading"},
        edges={"long-label", "translation", "rtl", "affix", "numbers", "required", "hint-error", "counter",
               "password", "clear", "readonly-disabled", "permission", "loading", "narrow", "empty"},
    ),
    "button": dict(
        states={"default", "hover", "focus", "pressed", "disabled", "loading"},
        edges={"long-label", "translation", "rtl", "icon-only", "loading-width", "double-submit", "disabled-why",
               "destructive", "link-vs-button", "form-submit", "hierarchy", "touch", "full-width", "forced-colors", "reduced-motion"},
    ),
    "checkbox": dict(
        states={"default", "hover", "focus", "pressed", "disabled", "error"},
        edges={"long-label", "translation", "rtl", "select-all", "single", "required-error", "disabled-option", "choose-control",
               "no-default", "many-options", "touch", "hit-area", "radio-keys", "forced-colors", "reduced-motion"},
    ),
    "empty": dict(
        states={"default", "hover", "focus", "pressed", "working"},
        edges={"long-text", "translation", "rtl", "one-action", "nothing-to-do", "search", "filters", "error", "access", "not-while-loading",
               "first-vs-later", "heading-level", "size", "working", "forced-colors"},
    ),
    "loader": dict(
        states={"default", "slow", "done", "error"},
        edges={"determinate", "long-label", "translation", "rtl", "reduced-motion", "delay", "announce", "slow", "done", "error",
               "busy", "skeleton", "cancel", "contrast", "forced-colors"},
    ),
    "tooltip": dict(
        states={"default", "hover", "focus", "disabled"},
        edges={"long-text", "translation", "rtl", "icon-name", "no-title", "description", "hoverable", "disabled", "touch", "placement",
               "no-links", "shortcut", "delay", "clipped", "forced-colors"},
    ),
    "avatar": dict(
        states={"default", "unnamed", "off", "loading"},
        edges={"long-name", "scripts", "rtl", "translation", "presence", "colour", "beside-name", "no-name", "photo", "teams",
               "sizes", "count", "deactivated", "loading", "forced-colors"},
    ),
    "filter": dict(
        states={"default", "hover", "focus", "pressed", "applied", "empty", "loading"},
        edges={"long-values", "translation", "rtl", "many-filters", "remove-focus", "announce", "no-results", "url-state",
               "narrow", "keyboard", "saved-views", "search-and-filters", "loading", "forced-colors", "reduced-motion"},
    ),
    "bulk": dict(
        states={"default", "hover", "focus", "pressed", "working", "all"},
        edges={"count-format", "select-all", "destructive", "disabled-why", "many-actions", "narrow", "sticky", "keyboard",
               "announce", "working", "clear", "translation", "rtl", "forced-colors", "reduced-motion"},
    ),
    "select": dict(
        states={"default", "hover", "focus", "open", "filled", "disabled", "error", "loading"},
        edges={"long-option", "translation", "rtl", "many-options", "no-results", "loading", "grouped", "disabled-option",
               "multi-overflow", "clearing", "required", "keyboard", "native", "few-options", "forced-colors", "reduced-motion"},
    ),
    "sidenav": dict(
        states={"default", "hover", "focus", "pressed", "current", "collapsed"},
        edges={"long-name", "translation", "rtl", "many-items", "nesting", "rail-names", "counts", "current-page", "current-hidden",
               "group-labels", "keyboard", "links-not-buttons", "mobile", "forced-colors", "reduced-motion"},
    ),
    "breadcrumb": dict(
        states={"default", "hover", "focus", "pressed", "collapsed"},
        edges={"long-label", "translation", "rtl", "deep-path", "current-page", "separators", "home-icon", "narrow", "hierarchy",
               "top-level", "touch", "placement", "overflow-menu", "forced-colors", "reduced-motion"},
    ),
    "palette": dict(
        states={"default", "hover", "focus", "active", "typed", "scoped", "empty", "loading"},
        edges={"long-label", "translation", "rtl", "scroll", "grouping", "matching", "shortcuts", "escape", "focus-return",
               "discoverability", "mobile", "announce", "empty", "loading", "scope", "forced-colors", "reduced-motion"},
    ),
    "datepicker": dict(
        states={"default", "empty", "filled", "hover", "focus", "disabled", "readonly", "error"},
        edges={"typing", "formats", "week-start", "translation", "rtl", "min-max", "unavailable", "range", "across-months",
               "today", "keyboard", "time-zones", "mobile", "invalid", "empty", "forced-colors", "reduced-motion"},
    ),
    "upload": dict(
        states={"default", "hover", "focus", "dragover", "uploading", "done", "error", "disabled"},
        edges={"long-name", "many-files", "wrong-type", "too-large", "partial-failure", "retry", "cancel", "translation", "rtl",
               "touch", "announce", "keyboard", "single", "disabled", "forced-colors", "reduced-motion"},
    ),
    "slider": dict(
        states={"default", "hover", "focus", "pressed", "disabled", "error"},
        edges={"formatted", "large-range", "steps", "range", "overlap", "typed", "touch", "translation", "rtl", "keyboard",
               "visible-value", "error", "disabled", "forced-colors", "reduced-motion"},
    ),
    "drawer": dict(
        states={"default", "hover", "focus", "pressed", "dirty", "loading", "saving", "error"},
        edges={"long-title", "translation", "rtl", "modal-or-beside", "focus-start", "focus-return", "escape", "unsaved",
               "sticky-footer", "narrow", "record-nav", "stacking", "loading", "error", "forced-colors", "reduced-motion"},
    ),
    "toast": dict(
        states={"default", "hover", "focus", "pressed", "working", "stacked"},
        edges={"long-text", "translation", "rtl", "live-region", "timing", "undo", "failures", "dismiss", "stacking",
               "placement", "narrow", "working", "not-colour", "forced-colors", "reduced-motion"},
    ),
    "tree": dict(
        states={"default", "collapsed", "hover", "focus", "pressed", "disabled", "loading", "empty"},
        edges={"long-name", "translation", "rtl", "deep", "many-children", "keyboard", "type-ahead", "lazy", "empty-folder", "multi",
               "disabled", "selection-focus", "tree-or-nav", "drag-drop", "forced-colors", "reduced-motion"},
    ),
    "description": dict(
        states={"default", "hover", "focus", "pressed", "copied", "empty", "loading"},
        edges={"long-label", "long-value", "translation", "rtl", "empty-values", "numbers", "dates", "narrow", "copy", "sensitive",
               "status", "edit", "headings", "list-or-table", "loading", "forced-colors", "reduced-motion"},
    ),
    "badge": dict(
        states={"default", "count", "overflow", "empty", "loading"},
        edges={"long-label", "translation", "rtl", "not-colour", "contrast", "counts", "zero", "context", "not-a-button", "in-tables",
               "inline-text", "few-tones", "empty", "loading", "forced-colors"},
    ),
    "alert": dict(
        states={"default", "hover", "focus", "pressed", "working"},
        edges={"long-text", "translation", "rtl", "not-colour", "live-region", "placement", "banner", "dismiss", "timing", "focus",
               "stacking", "narrow", "working", "forced-colors", "reduced-motion"},
    ),
    "modal": dict(
        states={"default", "hover", "focus", "pressed", "loading", "error"},
        edges={"long-title", "translation", "rtl", "focus-start", "focus-return", "escape", "destructive", "type-to-confirm",
               "close-button", "narrow", "loading", "error", "nesting", "forced-colors", "reduced-motion"},
    ),
    "table": dict(
        states={"default", "hover", "focus", "selected", "loading", "empty", "error"},
        edges={"long-text", "translation", "rtl", "numbers", "headers", "wide", "stack", "sticky", "sorting", "selection",
               "row-actions", "empty", "loading", "forced-colors", "reduced-motion"},
    ),
    "card": dict(
        states={"default", "hover", "focus", "pressed", "selected", "disabled", "loading", "error"},
        edges={"long-title", "translation", "rtl", "missing-data", "one-link", "nested-actions", "selectable", "disabled", "loading",
               "error", "equal-height", "media-alt", "narrow", "forced-colors", "reduced-motion"},
    ),
    "accordion": dict(
        states={"default", "closed", "all-open", "hover", "focus", "pressed", "disabled", "loading"},
        edges={"long-label", "translation", "rtl", "headings", "exclusive", "find-in-page", "deep-link", "locked", "loading",
               "nested", "accordion-or-tabs", "counts", "print", "forced-colors", "reduced-motion"},
    ),
    "stepper": dict(
        states={"default", "first", "complete", "error", "loading", "hover", "focus"},
        edges={"long-label", "translation", "rtl", "many-steps", "narrow", "current-step", "done-sr", "error", "optional",
               "links-back", "saving", "complete", "stepper-or-progress", "forced-colors", "reduced-motion"},
    ),
    "pagination": dict(
        states={"default", "first", "last", "hover", "focus", "pressed", "loading"},
        edges={"large-numbers", "translation", "rtl", "links-or-buttons", "not-colour", "ends", "ellipsis", "narrow",
               "touch", "loading", "focus-after", "unknown-total", "page-size", "forced-colors", "reduced-motion"},
    ),
    "menu": dict(
        states={"default", "closed", "hover", "focus", "pressed", "disabled"},
        edges={"long-label", "translation", "rtl", "keyboard", "focus-return", "closing", "menu-or-select", "menu-or-nav",
               "destructive", "disabled-item", "submenu", "clipping", "many-items", "forced-colors", "reduced-motion"},
    ),
    "tabs": dict(
        states={"default", "hover", "focus", "pressed", "disabled", "loading"},
        edges={"long-label", "translation", "rtl", "many-tabs", "keyboard", "activation", "tabs-or-links", "tabs-or-segmented",
               "disabled-tab", "loading", "deep-link", "not-colour", "touch", "forced-colors", "reduced-motion"},
    ),
    "radio": dict(
        states={"default", "none", "hover", "focus", "pressed", "disabled", "error"},
        edges={"long-label", "translation", "rtl", "arrow-keys", "no-default", "required", "disabled-option", "other",
               "choose-control", "many-options", "inline", "card-hit-area", "consequence", "forced-colors", "reduced-motion"},
    ),
    "segmented": dict(
        states={"default", "none", "hover", "focus", "pressed", "disabled"},
        edges={"long-label", "translation", "rtl", "arrow-keys", "segmented-or-tabs", "segmented-or-radios", "icon-only", "equal-width",
               "many-options", "narrow", "disabled-option", "applies-now", "not-colour", "forced-colors", "reduced-motion"},
    ),
    "searchbar": dict(
        states={"default", "filled", "hover", "focus", "disabled", "loading", "noresults"},
        edges={"long-label", "translation", "rtl", "label", "clear", "submit", "suggestions", "highlight", "announce",
               "loading", "no-results", "scope", "shortcut", "forced-colors", "reduced-motion"},
    ),
    "carousel": dict(
        states={"default", "hover", "focus", "pressed", "playing", "paused", "loading"},
        edges={"long-title", "translation", "rtl", "autoplay", "keyboard", "screen-reader", "announce", "swipe", "ends",
               "many-slides", "hidden-content", "loading", "narrow", "forced-colors", "reduced-motion"},
    ),
    "rating": dict(
        states={"default", "none", "hover", "focus", "pressed", "disabled", "error"},
        edges={"long-label", "translation", "rtl", "arrow-keys", "no-default", "required", "clear", "words", "half-points",
               "read-only", "count", "touch", "not-colour", "forced-colors", "reduced-motion"},
    ),
    "chips": dict(
        states={"default", "none", "hover", "focus", "pressed", "disabled"},
        edges={"long-label", "translation", "rtl", "chip-or-badge", "filter-or-choice", "chip-or-tag-input", "remove-name", "remove-focus",
               "clear-all", "overflow", "zero-count", "touch", "not-colour", "forced-colors", "reduced-motion"},
    ),
    "toggle": dict(
        states={"default", "off", "hover", "focus", "pressed", "disabled", "saving", "error"},
        edges={"long-label", "translation", "rtl", "switch-or-checkbox", "announce", "not-colour", "autosave", "save-failed",
               "locked", "hit-area", "dense", "high-impact", "label-wording", "forced-colors", "reduced-motion"},
    ),
    "time": dict(
        states={"default", "empty", "filled", "hover", "focus", "disabled", "readonly", "error"},
        edges={"typing", "clock", "ambiguous", "time-zones", "dst", "min-max", "steps", "range", "overnight",
               "conflicts", "keyboard", "translation", "rtl", "invalid", "forced-colors"},
    ),
    "tags": dict(
        states={"default", "hover", "focus", "filled", "disabled", "readonly", "error", "loading", "full"},
        edges={"long-value", "translation", "rtl", "paste", "duplicate", "invalid", "max", "overflow", "keyboard",
               "announce", "pending", "required", "locked", "readonly-disabled", "narrow"},
    ),
    "phone": dict(
        states={"default", "hover", "focus", "open", "filled", "disabled", "readonly", "error", "loading"},
        edges={"paste", "trunk-zero", "shared-code", "formatting", "length", "e164", "extension", "many-countries",
               "no-results", "translation", "rtl", "keyboard", "readonly-disabled", "mobile", "forced-colors"},
    ),
    "number": dict(
        states={"default", "hover", "focus", "empty", "limit", "disabled", "readonly", "error"},
        edges={"long-label", "translation", "rtl", "locale", "out-of-range", "not-a-number", "large", "negative",
               "precision", "limit", "keyboard", "type-number", "permission", "touch", "empty-zero"},
    ),
    "code": dict(
        states={"default", "hover", "focus", "partial", "complete", "verifying", "success", "error", "expired", "countdown", "locked"},
        edges={"paste", "autofill", "one-field", "backup", "wrong-code", "expired", "cooldown", "locked", "verifying",
               "auto-submit", "sent-to", "translation", "rtl", "narrow", "forced-colors"},
    ),
    "form": dict(
        states={"default", "hover", "focus", "dirty", "saving", "saved", "error", "disabled", "readonly"},
        edges={"long-text", "translation", "rtl", "error-summary", "inline-errors", "required", "group", "unsaved", "saving",
               "save-failed", "permission", "disabled-why", "narrow", "sticky-bar", "forced-colors"},
    ),
    "meter": dict(
        states={"default", "near", "over", "zero", "hover", "focus", "pressed", "loading", "error"},
        edges={"long-label", "translation", "rtl", "not-colour", "over", "unlimited", "zero", "large-numbers", "breakdown",
               "reset", "permission", "meter-or-progress", "loading", "error", "forced-colors"},
    ),
    "stat": dict(
        states={"default", "hover", "focus", "pressed", "loading", "empty", "error", "stale", "permission"},
        edges={"long-label", "translation", "rtl", "not-colour", "polarity", "large", "negative-zero", "locale", "period",
               "sparkline", "row", "one-link", "stale", "error", "permission"},
    ),
    "list": dict(
        states={"default", "hover", "focus", "pressed", "selected", "unread", "disabled", "loading", "empty", "error"},
        edges={"long-text", "translation", "rtl", "one-link", "nested-actions", "selection", "unread", "disabled", "density",
               "separation", "narrow", "empty", "loading", "load-more", "forced-colors"},
    ),
    "timeline": dict(
        states={"default", "hover", "focus", "pressed", "filtered", "expanded", "more", "end", "empty", "loading", "error"},
        edges={"long-text", "translation", "rtl", "narrow", "day-groups", "exact-time", "not-colour", "system-actor", "before-after",
               "restricted", "runs", "load-earlier", "filter", "empty", "forced-colors"},
    ),
    "calendar": dict(
        states={"default", "hover", "focus", "pressed", "selected", "loading", "empty", "error", "readonly"},
        edges={"overflow", "overlap", "multi-day", "all-day", "not-colour", "today", "week-start", "translation", "rtl",
               "narrow", "empty", "loading", "keyboard", "event-names", "forced-colors"},
    ),
    "split": dict(
        states={"default", "open", "hover", "focus", "pressed", "disabled", "options-off", "loading"},
        edges={"long-label", "translation", "rtl", "hierarchy", "toggle-name", "keyboard", "main-off", "options-off",
               "loading-width", "destructive", "remembered", "touch", "split-or-menu", "split-or-buttons", "forced-colors"},
    ),
    "bottomnav": dict(
        states={"default", "hover", "focus", "pressed", "inside", "overflow", "offline"},
        edges={"long-label", "translation", "rtl", "too-many", "current-page", "inside", "badges", "centre-action", "labels",
               "safe-area", "touch", "hide-on-scroll", "offline", "forced-colors", "reduced-motion"},
    ),
    "appbar": dict(
        states={"default", "hover", "focus", "pressed", "open", "loading", "signed-out"},
        edges={"long-name", "translation", "rtl", "narrow", "skip-link", "landmarks", "current-page", "counts", "shortcut",
               "environment", "signed-out", "loading", "sticky", "icon-names", "forced-colors"},
    ),
    "toolbar": dict(
        states={"default", "hover", "focus", "pressed", "disabled", "readonly", "loading", "error"},
        edges={"long-label", "translation", "rtl", "keyboard", "fields", "separators", "overflow", "disabled-item", "tooltips",
               "not-colour", "vertical", "sticky", "permission", "toolbar-or-buttons", "forced-colors"},
    ),
    "inline": dict(
        states={"default", "hover", "focus", "editing", "saving", "saved", "error", "failed", "conflict", "empty", "readonly"},
        edges={"long", "translation", "rtl", "keyboard", "focus-return", "saving", "saved", "validation", "failed", "conflict",
               "permission", "empty", "multiline", "click-away", "narrow"},
    ),
    "permissions": dict(
        states={"default", "hover", "focus", "dirty", "saving", "saved", "error", "readonly", "loading"},
        edges={"long-text", "translation", "rtl", "headers", "keyboard", "group-select", "locked", "inherited", "dependencies",
               "risk", "unsaved", "sticky", "narrow", "readonly", "forced-colors"},
    ),
    "notifications": dict(
        states={"default", "hover", "focus", "pressed", "unread", "marked", "arrived", "decided", "caught-up", "loading", "error"},
        edges={"long-text", "translation", "rtl", "unread", "mark-all", "needs-action", "grouped", "system", "failed", "settings",
               "caught-up", "loading", "load-error", "live-region", "keyboard"},
    ),
    "comments": dict(
        states={"default", "hover", "focus", "pressed", "replying", "actions", "error", "sending", "failed", "resolved", "empty", "readonly", "loading"},
        edges={"long-text", "translation", "rtl", "narrow", "formatting", "exact-time", "one-level", "resolve", "deleted", "sending",
               "internal", "permission", "announce", "empty", "limit"},
    ),
    "kanban": dict(
        states={"default", "hover", "focus", "pressed", "picked", "menu", "empty", "loading", "error"},
        edges={"long-title", "translation", "rtl", "no-drag", "keyboard", "wip-limit", "not-colour", "blocked", "permission",
               "empty-column", "collapsed", "many-cards", "loading", "error", "narrow"},
    ),
}
SPEC_KEYS = ("use", "avoid", "anatomy", "keys", "sr", "responsive", "dos")


def pairing(html):
    """Templated components may use ids: every for= and aria-describedby must point at an id in the same snippet."""
    ids, out = set(re.findall(r'\sid="([^"]+)"', html)), []
    for ref in re.findall(r'\sfor="([^"]+)"', html):
        if ref not in ids:
            out.append(f'label for="{ref}" has no matching id')
    for refs in re.findall(r'aria-(?:describedby|labelledby|controls)="([^"]+)"', html):
        out += [f'aria reference "{r}" has no matching id' for r in refs.split() if r not in ids]
    if len(ids) != len(re.findall(r'\sid="', html)):
        out.append("duplicate id")
    return out


def inspector_cases(M):
    """Models the Inspector can produce: every part combination in two states, every state and content
    case with no parts and with all of them, and every combination of the panel controls in every state."""
    if not hasattr(M, "compose"):
        return []
    import itertools
    ids = [p["id"] for p in M.PARTS]
    subsets = [[x for j, x in enumerate(ids) if n >> j & 1] for n in range(1 << len(ids))]
    by = {x["id"]: x["m"] for x in M.STATES}
    out = [M.compose(None, by[s], ps) for ps in subsets for s in getattr(M, "PARITY_STATES", ("default", "error"))]
    for c in [None] + [x["m"] for x in M.CONTENT]:
        for s in M.STATES:
            out += [M.compose(c, s["m"], []), M.compose(c, s["m"], ids)]
    for combo in itertools.product(*[k["options"] for k in getattr(M, "CONTROLS", [])]):
        ctl = {}
        for o in combo:
            ctl.update(o["m"])
        for s in M.STATES:
            out += [M.compose(None, s["m"], [], ctl), M.compose(None, s["m"], ids, ctl)]
    return out


def check_parity(M, js):
    """The browser renderer must produce exactly what render() produces."""
    import json, shutil, subprocess, tempfile
    if not js.exists():
        return [f"{js.name} missing"], []
    node = shutil.which("node")
    if not node:
        return [], [f"node not found: {js.name} was not compared with render()"]
    cases = [x["m"] for x in M.STATES + M.CONTENT] + [m for e in M.EDGES for m in e["ms"]] + inspector_cases(M)
    data = M.render_data()
    jobs = [dict(look=L, m=m) for L in data["looks"] for m in cases]
    looks = {L["id"]: L for L in M.LOOKS}
    want = [M.render(looks[j["look"]["id"]], j["m"]) for j in jobs]
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump(dict(D=data, jobs=jobs), f)
    run = ("const make=require(process.argv[1]);const {D,jobs}=JSON.parse(require('fs').readFileSync(process.argv[2],'utf8'));"
           "const r=make(D);process.stdout.write(JSON.stringify(jobs.map(j=>r.render(j.look,j.m))));")
    got = json.loads(subprocess.run([node, "-e", run, str(js), f.name], capture_output=True, text=True, check=True).stdout)
    Path(f.name).unlink()
    bad = [i for i, (a, b) in enumerate(zip(want, got)) if a != b]
    if bad:
        i = bad[0]
        return [f"{js.name} differs from render() in {len(bad)} of {len(jobs)} cases; first: look {jobs[i]['look']['id']} model {jobs[i]['m']}"], []
    return [], []


def check_complete(mod, slug, prefix):
    """Every look renders every state, content case and edge case, and the manifest covers the standard."""
    errors, M = [], mod.MODEL
    need = COMPLETE.get(slug)
    if need:
        have_s, have_e = {x["id"] for x in M.STATES}, {x["id"] for x in M.EDGES}
        errors += [f"state '{x}' missing (completeness standard)" for x in sorted(need["states"] - have_s)]
        errors += [f"edge case '{x}' missing (completeness standard)" for x in sorted(need["edges"] - have_e)]
    errors += [f"SPEC lacks '{k}'" for k in SPEC_KEYS if not M.SPEC.get(k)]
    for L in M.LOOKS:
        base = f"{prefix}-{L['id']}"
        cases = [x["m"] for x in M.STATES + M.CONTENT] + [m for e in M.EDGES for m in e["ms"]] + [d for pair in M.SPEC["dos"] for d in (pair[0], pair[2])]
        for i, m in enumerate(cases):
            html = M.render(L, m)
            for e in pairing(html):
                errors.append(f"look {L['id']} case {i}: {e}")
            for cls_attr in re.findall(r'class="([^"]*)"', html):
                for c in cls_attr.split():
                    if not (c == base or c.startswith(base + "__") or c.startswith(base + "--")):
                        errors.append(f"look {L['id']} case {i}: class '{c}' not under '{base}'")
            if not M.named(html):
                errors.append(f"look {L['id']} case {i}: no accessible name")
        for i, m in enumerate(inspector_cases(M)):
            for e in pairing(M.render(L, m)):
                errors.append(f"look {L['id']} inspector case {i}: {e}")
        css = M.look_css(L)
        for sel in M.REQUIRED_CSS:
            if sel not in css:
                errors.append(f"look {L['id']}: no rule for {sel}")
    return errors


def check(path):
    errors, warnings = [], []
    try:
        mod = load(path)
    except Exception as e:  # noqa: BLE001
        return [f"module failed to import: {e!r}"], []
    comp = getattr(mod, "COMPONENT", None)
    styles = getattr(mod, "STYLES", None)
    if not isinstance(comp, dict):
        return ["COMPONENT dict missing"], []
    if not isinstance(styles, list):
        return ["STYLES list missing"], []
    for k in REQUIRED_COMPONENT:
        if k not in comp:
            errors.append(f"COMPONENT lacks '{k}'")
    if errors:
        return errors, warnings
    styles = behaviour.apply(comp, styles)  # what the build publishes
    if hasattr(mod, "MODEL"):
        errors += check_complete(mod, comp["slug"], comp["prefix"])
        e, w = check_parity(mod.MODEL, Path(__file__).resolve().parent.parent / "src/assets/js" / f"render-{comp['slug']}.js")
        errors += e; warnings += w
    prefix, slug = comp["prefix"], comp["slug"]
    if not re.fullmatch(r"[a-z][a-z0-9]*", prefix):
        errors.append(f"prefix '{prefix}' must be lowercase letters/digits")
    if len(styles) < 18 and not hasattr(mod, "MODEL"):
        errors.append(f"only {len(styles)} styles; aim for 20 (minimum 18)")
    if len(styles) > 26:
        warnings.append(f"{len(styles)} styles; 20–24 is the target")
    ids, families_used = set(), {}
    for i, s in enumerate(styles):
        tag = f"style[{i}] {s.get('id', '?')}"
        for k in REQUIRED_STYLE:
            if k not in s:
                errors.append(f"{tag}: missing '{k}'")
        if any(k not in s for k in REQUIRED_STYLE):
            continue
        sid = s["id"]
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", sid):
            errors.append(f"{tag}: id must be kebab-case")
        if sid in ids:
            errors.append(f"{tag}: duplicate id")
        ids.add(sid)
        if s["family"] not in comp["families"]:
            errors.append(f"{tag}: family '{s['family']}' not in COMPONENT.families")
        families_used[s["family"]] = families_used.get(s["family"], 0) + 1
        if not isinstance(s["tags"], (list, tuple)) or not s["tags"]:
            errors.append(f"{tag}: tags must be a non-empty list")
        base = f"{prefix}-{sid}"
        html, css = s["html"], strip_comments(s["css"])
        # html rules
        if re.search(r"<script|javascript:|\son[a-z]+\s*=", html, re.I):
            errors.append(f"{tag}: html contains script or inline handlers")
        if s.get("look"):
            errors += [f"{tag}: {e}" for e in pairing(html)]
        elif re.search(r"\s(id|for)=", html):
            # FG-22: ids are allowed so a hint can be linked with aria-describedby. The build suffixes every id in each
            # drawn copy (build.scope_ids), so copies on a page never share one (the sweep's dupIds stays 0); here every
            # reference must resolve inside the snippet and no id may repeat, as for templated looks.
            errors += [f"{tag}: {e}" for e in pairing(html)]
        if "<style" in html:
            errors.append(f"{tag}: html contains a <style> tag; put CSS in 'css'")
        if re.search(r"https?://", html + css):
            errors.append(f"{tag}: external URL found; styles must be self-contained")
        if f'class="{base}' not in html and f"class='{base}" not in html:
            errors.append(f"{tag}: root element must carry class '{base}'")
        for cls_attr in re.findall(r'class="([^"]*)"', html):
            for c in cls_attr.split():
                if not (c == base or c.startswith(base + "__") or c.startswith(base + "--")):
                    errors.append(f"{tag}: html class '{c}' is not under '{base}' (use {base}__part / {base}--mod)")
        if "<svg" in html and 'aria-hidden="true"' not in html:
            warnings.append(f"{tag}: inline svg without aria-hidden=\"true\"")
        if re.search(r"<(input|textarea|select)\b", html) and "<label" not in html and "aria-label" not in html:
            errors.append(f"{tag}: form control without a <label> or aria-label")
        # design tokens: shared variables come from tokens/*.json, always with the light value as fallback
        for name, fb in VAR.findall(css):
            if name.startswith("_"):
                continue
            if name not in TOKENS["light"]:
                errors.append(f"{tag}: var(--{name}) is not a design token (tokens/*.json); use a private --_{name} or a token")
            elif not fb:
                errors.append(f"{tag}: var(--{name}) needs its light value as fallback: var(--{name}, {TOKENS['light'][name]})")
            elif TOKENS["type"][name] == "number":
                if not re.fullmatch(r"-?\d*\.?\d+", fb.strip()) or float(fb) != float(TOKENS["light"][name]):
                    errors.append(f"{tag}: var(--{name}, {fb.strip()}) must fall back to {TOKENS['light'][name]}")
            elif fb.strip().startswith("#") and tokens.norm(fb.strip()) != TOKENS["light"][name]:
                errors.append(f"{tag}: var(--{name}, {fb.strip()}) falls back to a different colour than the token ({TOKENS['light'][name]})")
        # css rules
        if css.count("{") != css.count("}"):
            errors.append(f"{tag}: css braces unbalanced")
        for kf in re.findall(r"@keyframes\s+([\w-]+)", css):
            if not kf.startswith(base):
                errors.append(f"{tag}: @keyframes '{kf}' must start with '{base}'")
        body = re.sub(r"@keyframes\s+[\w-]+\s*\{(?:[^{}]*\{[^{}]*\})*[^{}]*\}", "", css, flags=re.S)
        body = re.sub(r"@media[^{]*\{", "", body)  # unwrap media queries (closing braces are harmless here)
        for sel in re.findall(r"([^{}]+)\{", body):
            sel = sel.strip()
            if not sel or sel.startswith("@"):
                continue
            for part in sel.split(","):
                part = part.strip()
                if not part:
                    continue
                if f".{base}" not in part:
                    errors.append(f"{tag}: selector '{part}' is not scoped to .{base}")
                elif not re.match(r"^\.", part) and not part.startswith(":is(.") and not part.startswith(":where(."):
                    errors.append(f"{tag}: selector '{part}' must start with the scoped class")
        for c in re.findall(r"\.([a-zA-Z_][\w-]*)", body):
            if not (c == base or c.startswith(base + "__") or c.startswith(base + "--")):
                errors.append(f"{tag}: css class '.{c}' is not under '{base}'")
        # behaviour (see tools/behaviour.py): roles must come with what they promise
        if slug == "modal" and (not re.match(r"\s*<(dialog|div)\b", html) or "<dialog" not in html or "aria-modal" in html or 'role="dialog"' in html):
            errors.append(f"{tag}: dialogs use a native <dialog> (no role=\"dialog\" / aria-modal; showModal() makes it modal)")
        if html.count('role="tab"') != html.count('role="tabpanel"'):
            errors.append(f"{tag}: every role=\"tab\" needs a role=\"tabpanel\"")
        if 'role="menu"' in html and 'data-ug="menu"' not in html:
            errors.append(f"{tag}: role=\"menu\" without data-ug=\"menu\" (menu.js wires the keyboard)")
        if 'role="tooltip"' in html and 'data-ug="tip"' not in html:
            errors.append(f"{tag}: role=\"tooltip\" without data-ug=\"tip\" (tooltip.js adds aria-describedby and Esc)")
        if slug in ("button", "menu", "tabs") and ":disabled" not in css and "aria-disabled" not in css:
            errors.append(f"{tag}: no disabled state")
        if slug in INTERACTIVE and "focus-visible" not in css:
            errors.append(f"{tag}: interactive component without a :focus-visible style")
        if re.search(r"animation\s*:", css) and "prefers-reduced-motion" not in css:
            errors.append(f"{tag}: continuous animation without a prefers-reduced-motion rule")
        if "!important" in css:
            warnings.append(f"{tag}: !important used")
        lines = css.strip().count("\n") + 1
        if lines > 80:
            warnings.append(f"{tag}: css is {lines} lines; keep styles compact (≤ 60 preferred)")
        if "px" not in css and "em" not in css:
            warnings.append(f"{tag}: css has no sizing at all; is it complete?")
    # audit rules R1–R10 (tools/rules.py) on what the build ships: behaviour, then rounding, depth and motion
    model_ids = {L["id"] for L in mod.MODEL.LOOKS} if hasattr(mod, "MODEL") else set()
    e, w, _ = rules.report(slug, [dict(s, css=rounding.apply(s.get("css", ""))) for s in styles], model_ids)
    errors += e; warnings += w
    for fam in comp["families"]:
        if fam not in families_used:
            warnings.append(f"family '{fam}' has no styles")
    return errors, warnings


if __name__ == "__main__":
    paths = sys.argv[1:] or sorted(str(p) for p in Path("styles").glob("*.py") if not p.stem.startswith("_"))
    failed = False
    for p in paths:
        errors, warnings = check(p)
        mod = load(p) if not errors or "import" not in errors[0] else None
        n = len(getattr(mod, "STYLES", [])) if mod else 0
        print(f"== {p}: {n} styles · {len(errors)} errors · {len(warnings)} warnings")
        for e in errors:
            print("  ERROR  ", e)
        for w in warnings:
            print("  warn   ", w)
        failed |= bool(errors)
    if not sys.argv[1:]:  # FG-36: the README and the Figma listing say the counts the build makes
        import doc_counts
        mods = [load(p) for p in paths]
        drift = doc_counts.stale(len(mods), sum(len(getattr(m, "STYLES", [])) for m in mods))
        print(f"== docs: README.md and LISTING.md counts · {len(drift)} errors")
        for d in drift:
            print("  ERROR  ", d)
        failed |= bool(drift)
    sys.exit(1 if failed else 0)
