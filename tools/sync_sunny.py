#!/usr/bin/env python3
"""Sunny, the portfolio's mascot, lives in the corner of every gallery page. Its engine is the portfolio's own,
copied here unchanged from portfolio-motion/assets/sunny/ (the source of truth; never edit the copies):

  sunny.js  puppy.js  sunny.css  sunny-ai.js  knowledge.js  3d/   →   src/assets/sunny/

src/assets/sunny/sunny-site.js and sunny-gallery.css are the gallery's own: what Sunny says here, where it docks,
the Mascot setting, and the loader. The build writes the gallery's current facts into the docs/ copy of
knowledge.js (tools/sunny_facts.py), so Sunny on the gallery always knows the release it is standing in.

  python3 tools/sync_sunny.py           # copy the portfolio's current engine
  python3 tools/sync_sunny.py --check   # exit 1 if the copies differ from the portfolio's; copies nothing
"""
import argparse
import filecmp
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HERE = ROOT / "src" / "assets" / "sunny"
GITHUB = Path.home() / "Documents" / "GitHub"
# the live Studio site is built from the studio-clay worktree; the main checkout is the fallback
PORTFOLIO = next((p for p in (GITHUB / d / "assets" / "sunny" for d in ("portfolio-motion-studio-clay", "portfolio-motion")) if p.is_dir()),
                 GITHUB / "portfolio-motion" / "assets" / "sunny")
FILES = ["sunny.js", "puppy.js", "sunny.css", "sunny-ai.js", "knowledge.js"]
FOLDER = "3d"  # the live 3D mascots and the pictures that stand in for them


def files(src):
    return FILES + sorted(str(p.relative_to(src)) for p in (src / FOLDER).rglob("*") if p.is_file() and p.name != ".DS_Store")


def stale(src=PORTFOLIO):
    """The copies that differ from the portfolio's, or None when the portfolio is not on this machine."""
    if not src.is_dir():
        return None
    return [f for f in files(src) if not (HERE / f).exists() or not filecmp.cmp(src / f, HERE / f, shallow=False)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--from", dest="src", default=str(PORTFOLIO))
    a = ap.parse_args()
    src = Path(a.src).expanduser()
    diff = stale(src)
    if diff is None:
        raise SystemExit(f"{src} not found: point --from at portfolio-motion/assets/sunny")
    if not diff:
        print("Sunny: the copies match the portfolio's engine.")
        return 0
    if a.check:
        print("Sunny: out of step with the portfolio: " + ", ".join(diff) + ". Run tools/sync_sunny.py.")
        return 1
    HERE.mkdir(parents=True, exist_ok=True)
    for f in diff:
        (HERE / f).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src / f, HERE / f)
    print("Sunny: copied " + ", ".join(diff) + " from the portfolio.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
