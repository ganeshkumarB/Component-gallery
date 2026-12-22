"""FG-36: the counts written in the README and the Figma Community listing come from the build.

build.py calls sync() with the real numbers and rewrites any "N components" or "N styles" that differ; check.py calls
stale() and fails when a file disagrees, so a count can't drift between builds."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILES = [ROOT / "README.md", ROOT / "figma-plugin" / "community" / "LISTING.md"]
PHRASE = re.compile(r"\b(\d[\d,]*)( components| styles)\b")


def _want(n_components, n_styles):
    return {" components": f"{n_components:,}", " styles": f"{n_styles:,}"}


def stale(n_components, n_styles):
    """Each count in the files that differs from the build, as 'FILE: "31 components", the build has 57'."""
    want, out = _want(n_components, n_styles), []
    for f in FILES:
        text = f.read_text()
        kinds = {m.group(2) for m in PHRASE.finditer(text)}
        out += [f'{f.relative_to(ROOT)}: "{m.group(0)}", the build has {want[m.group(2)]}'
                for m in PHRASE.finditer(text) if m.group(1) != want[m.group(2)]]
        out += [f"{f.relative_to(ROOT)}: no count of{k}" for k in want if k not in kinds]
    return out


def sync(n_components, n_styles):
    """Rewrite the counts to the build's; returns the files changed."""
    want, changed = _want(n_components, n_styles), []
    for f in FILES:
        text = f.read_text()
        new = PHRASE.sub(lambda m: want[m.group(2)] + m.group(2), text)
        if new != text:
            f.write_text(new)
            changed.append(f.relative_to(ROOT).as_posix())
    return changed
