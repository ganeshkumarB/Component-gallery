"""Which looks a change touched: the built docs/<slug>/styles.json now, against the same files at a git ref.

    python3 tools/lookdiff.py e04870e                      list every look whose shipped HTML or CSS changed
    python3 tools/lookdiff.py e04870e --show               ... with the line diff of each
    python3 tools/lookdiff.py e04870e --build              rebuild docs/ first (tools/build.py)
    python3 tools/lookdiff.py e04870e --expect list,table/dark,"*/brutalist"
                                                           fail (exit 1) if anything outside the list changed

Every fix commit declares what it meant to change (--expect) and pastes this output into its body, so a shared edit
can't spread further than intended. A look that disappeared is always an error: copied code, saved lists, share
links and #anchors depend on look ids. The build is deterministic apart from cache-busting stamps, which live in
index.html, not styles.json, so an unchanged tree prints nothing."""
import argparse
import fnmatch
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import history  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout


def current(slug):
    p = ROOT / "docs" / slug / "styles.json"
    if not p.exists():
        return None
    return {k: (v.get("html", ""), v.get("css", "")) for k, v in json.loads(p.read_text())["styles"].items()}


def counts(rows):
    plus = sum(1 for r in rows if r.startswith("+"))
    minus = sum(1 for r in rows if r.startswith("-"))
    return f"+{plus} −{minus}"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("base", help="git ref to compare against, e.g. e04870e")
    ap.add_argument("--show", action="store_true", help="print each look's line diff")
    ap.add_argument("--build", action="store_true", help="run tools/build.py first")
    ap.add_argument("--expect", default=None, help="comma list of slug, slug/look or glob patterns allowed to change")
    a = ap.parse_args()

    if a.build:
        subprocess.run([sys.executable, "tools/build.py"], cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
    sha = git("rev-parse", a.base).strip()
    base_slugs = {p.split("/")[1] for p in git("ls-tree", "-r", "--name-only", sha, "docs").split() if p.endswith("/styles.json") and p.count("/") == 2}
    now_slugs = {p.parent.name for p in (ROOT / "docs").glob("*/styles.json")}

    changed, removed, added = [], [], []
    for slug in sorted(base_slugs | now_slugs):
        old = history._snapshot(sha, slug) or {}
        new = current(slug) or {}
        for sid in old:
            if sid not in new:
                removed.append(f"{slug}/{sid}")
        for sid in new:
            if sid not in old:
                added.append(f"{slug}/{sid}")
                continue
            h = history._diff(old[sid][0], new[sid][0])
            c = history._diff(old[sid][1], new[sid][1], css=True)
            if h or c:
                changed.append((f"{slug}/{sid}", h, c))

    assets = [f for f in git("diff", "--name-only", sha, "--", "docs/assets", "src/assets").split() if f]

    pats = [p.strip() for p in a.expect.split(",")] if a.expect else None

    def allowed(key):
        return pats is None or any(fnmatch.fnmatch(key, p) or fnmatch.fnmatch(key, p + "/*") for p in pats)

    unexpected = [k for k, _, _ in changed if not allowed(k)] + [k for k in added if not allowed(k)]
    width = max([len(k) for k, _, _ in changed] + [10])
    for key, h, c in changed:
        flag = "" if allowed(key) else "   UNEXPECTED"
        print(f"{key:<{width}}  html {counts(h) if h else '·':<8} css {counts(c) if c else '·'}{flag}")
        if a.show:
            for row in (h or []):
                print("    html " + row)
            for row in (c or []):
                print("    css  " + row)
    for key in added:
        print(f"{key:<{width}}  added{'' if allowed(key) else '   UNEXPECTED'}")
    for key in removed:
        print(f"{key:<{width}}  REMOVED (look ids must never disappear)")
    if assets:
        print("scripts and frame files changed: " + ", ".join(assets))
    comps = sorted({k.split("/")[0] for k, _, _ in changed})
    print(f"== {len(changed)} look(s) changed in {len(comps)} component(s), {len(added)} added, {len(removed)} removed"
          + (f", {len(unexpected)} outside --expect" if pats else ""))
    if pats:
        quiet = [p for p in pats if not any(fnmatch.fnmatch(k, p) or fnmatch.fnmatch(k, p + "/*") for k, _, _ in changed)]
        if quiet:
            print("expected but unchanged: " + ", ".join(quiet))
    sys.exit(1 if removed or unexpected else 0)


if __name__ == "__main__":
    main()
