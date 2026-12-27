"""What changed in each look: <slug>/history.json, for the Inspector's Changes tab.

Each released version's build is in git (the "Release X.Y.Z" commit, docs/<slug>/styles.json). This compares a
style's HTML and CSS release by release, and the current build against the newest release, and keeps a short
line diff wherever they differ. Without git (a downloaded zip), every look simply has no recorded changes."""
import difflib
import json
import re
import subprocess
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAX_LINES = 60
# releases dated in one commit with a later one: the commit that holds that version's own build
BUILT_IN = {"0.42.0": "f8c3c3c1",
            # the feature commit's message names the release too; the dated commit on main holds the build that went out
            "0.57.0": "4c29949a", "0.58.0": "19b295ae"}


def _git(*args):
    try:
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return None


@lru_cache(maxsize=None)
def releases(changes_key):
    """[(version, date, commit)] oldest first, for dated releases whose build has a commit. Four subjects have been
    used for it: "Release X", "Build: docs for X", "X dated" and "Date release X"; the first that finds a commit wins."""
    out = []
    for version, date in json.loads(changes_key):
        if not date:
            continue
        for subject in (f"Release {version}", f"Build: docs for {version}", f"{version} dated", f"Date release {version}"):
            found = (_git("rev-parse", "--verify", BUILT_IN[version] + "^{commit}") if version in BUILT_IN
                     else _git("log", "--all", "-1", "--format=%H", "--fixed-strings", f"--grep={subject}"))
            sha = (found or "").strip()  # nothing in a shallow clone (CI) or a downloaded zip
            if sha:
                out.append((version, date, sha))
                break
    return list(reversed(out))


@lru_cache(maxsize=None)
def first_seen(changes_key):
    """{slug: (version, date)}: the first dated release whose build has docs/<slug>/. Empty without git."""
    out = {}
    for v, d, sha in releases(changes_key):
        for line in (_git("ls-tree", "-d", "--name-only", sha, "docs/") or "").splitlines():
            out.setdefault(line.rsplit("/", 1)[-1], (v, d))
    return out


@lru_cache(maxsize=None)
def _snapshot(sha, slug):
    raw = _git("show", f"{sha}:docs/{slug}/styles.json")
    if not raw:
        return None
    try:
        return {k: (v.get("html", ""), v.get("css", "")) for k, v in json.loads(raw)["styles"].items()}
    except (ValueError, KeyError):
        return None


def _lines(s):
    return [ln.rstrip() for ln in (s or "").strip().splitlines()]


def _css_lines(css):
    """One line per declaration, prefixed by its selector (and any @media around it): "sel { prop: value }"."""
    out, stack, buf = [], [], ""
    for ch in re.sub(r"/\*.*?\*/", "", css or "", flags=re.S):
        if ch == "{":
            stack.append(" ".join(buf.split())); buf = ""
        elif ch in ";}":
            decl = " ".join(buf.split()); buf = ""
            if decl and stack:
                out.append(" ".join(stack) + " { " + decl + " }")
            if ch == "}" and stack:
                stack.pop()
        else:
            buf += ch
    return out


def _diff(a, b, css=False):
    la, lb = (_css_lines(a), _css_lines(b)) if css else (_lines(a), _lines(b))
    if la == lb:
        return None
    rows = [ln for ln in difflib.unified_diff(la, lb, n=0 if css else 1, lineterm="") if not ln.startswith(("---", "+++"))]
    rows = ["…" if ln.startswith("@@") else ln for ln in rows]
    if len(rows) > MAX_LINES:
        rows = rows[:MAX_LINES] + [f"… {len(rows) - MAX_LINES} more lines"]
    return rows


def build(comp, changes):
    """{style_id: {"since": first recorded version or None, "changes": [{"v", "date", "html", "css", "added"}] newest first}}"""
    key = json.dumps([(r["version"], r.get("date")) for r in changes])
    rels = releases(key)
    if not rels:
        return {}
    current = {s["id"]: (s["html"], s["css"]) for s in comp["styles"]}
    top = changes[0]
    steps = [(v, d, _snapshot(sha, comp["slug"])) for v, d, sha in rels]
    if not top.get("date") or top["version"] != rels[-1][0]:  # the build in progress is the next version
        steps.append((top["version"], top.get("date"), current))
    else:  # the newest release is this build: compare it as built now
        steps[-1] = (steps[-1][0], steps[-1][1], current)
    out = {}
    for sid in current:
        changes_for, prev, since = [], None, None
        for v, d, snap in steps:
            if snap is None or sid not in snap:
                prev = None if snap is not None else prev
                continue
            if prev is None:
                if since is None:
                    since = v
                    if v != steps[0][0]:
                        changes_for.append({"v": v, "date": d, "added": True})
            else:
                h, c = _diff(prev[0], snap[sid][0]), _diff(prev[1], snap[sid][1], css=True)
                if h or c:
                    changes_for.append({"v": v, "date": d, **({"html": h} if h else {}), **({"css": c} if c else {})})
            prev = snap[sid]
        out[sid] = {"since": since, "first": steps[0][0], "changes": list(reversed(changes_for))}
    return out
