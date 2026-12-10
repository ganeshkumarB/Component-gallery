#!/usr/bin/env python3
"""Validate one or more style modules: python3 tools/check.py styles/button.py [styles/input.py ...]
Exit code 1 if any module has errors. Warnings do not fail the check."""
import importlib.util, re, sys
from pathlib import Path

import behaviour

REQUIRED_COMPONENT = ("slug", "name", "prefix", "blurb", "families")
REQUIRED_STYLE = ("id", "name", "family", "tags", "html", "css")
INTERACTIVE = {"button", "input", "checkbox", "toggle", "tabs", "menu", "pagination", "accordion", "modal"}


def load(path):
    spec = importlib.util.spec_from_file_location(Path(path).stem, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def strip_comments(css):
    return re.sub(r"/\*.*?\*/", "", css, flags=re.S)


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
    prefix, slug = comp["prefix"], comp["slug"]
    if not re.fullmatch(r"[a-z][a-z0-9]*", prefix):
        errors.append(f"prefix '{prefix}' must be lowercase letters/digits")
    if len(styles) < 18:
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
        if re.search(r"\s(id|for)=", html):
            errors.append(f"{tag}: html uses id/for (would collide in the grid); wrap inputs in <label> instead")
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
    for fam in comp["families"]:
        if fam not in families_used:
            warnings.append(f"family '{fam}' has no styles")
    return errors, warnings


if __name__ == "__main__":
    paths = sys.argv[1:] or sorted(str(p) for p in Path("styles").glob("*.py") if p.stem not in ("__init__",))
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
    sys.exit(1 if failed else 0)
