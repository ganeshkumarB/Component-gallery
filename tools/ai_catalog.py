"""What "Describe it" (docs/describe/) and its server (ai/) know about the gallery.

    docs/describe/catalog.json       every component and style, one line each: what the AI picks from
    docs/describe/data/<slug>.json   what one component can change (its words, options and parts) and what its
                                     render-<slug>.js needs to draw it

The AI never writes HTML or CSS. It names a style from the catalogue and proposes values for fields that exist here;
ai/assemble.js refuses anything else. The shape of each field is worked out from the values the component's own
content cases, states, edge cases, options and parts already give it, so it can't drift from the models."""

import json
import re

TOKEN = re.compile(r"[a-z][a-z0-9]*(?:[-_][a-z0-9]+)*\Z")
COLOUR = re.compile(r"#?[0-9a-fA-F]{6}\Z")
SLOT = re.compile(r"\{[a-z_]+\}")
LINK = re.compile(r"(?:https?:|mailto:|tel:|data:|blob:|/|#|\.\.?/)")
LINK_KEY = re.compile(r"(?:^|_)(?:href|src|url|poster|action_url|base|lang|dir)\Z")
# Values the renderers print as they are (dates, shortcuts, currency signs, crop boxes): plain characters only, never
# quotes or markup. ai/worker.test.mjs renders every look with markup in every other text field, so one missing here fails.
PLAIN = {"iso", "date", "modified", "keys", "rates", "view", "pre", "post", "dec", "e", "natural", "box", "zoom", "pan",
         "turn", "now", "min", "max", "step", "dial", "trunk", "accept"}
MAX_TEXT = 240


def shape(samples, key=""):
    """One description that fits every sample: k = s text, e one of these, b on or off, n number, l list, t row of
    fixed places, o record, x fixed (links, markup, mixed kinds: never changed)."""
    given = [s for s in samples if s is not None]
    if given and len(given) < len(samples):
        return {**shape(given, key), "z": 1}  # z: may also be nothing
    if not given:
        return {"k": "x"}
    texts, records = [s for s in given if isinstance(s, str)], [s for s in given if isinstance(s, dict)]
    if texts and records and len(texts) + len(records) == len(given):
        return {"k": "u", "a": [shape(texts, key), shape(records, key)]}  # words with a mention or a link among them
    kinds = {bool if isinstance(s, bool) else float if isinstance(s, (int, float)) else str if isinstance(s, str)
             else list if isinstance(s, (list, tuple)) else dict if isinstance(s, dict) else None for s in given}
    if len(kinds) != 1 or None in kinds:
        return {"k": "x"}
    kind = kinds.pop()
    if kind is bool:
        return {"k": "b"}
    if kind is float:
        return {"k": "n", "min": min(0, *given), "max": max(100, *given)}
    if kind is str:
        text = [s for s in given if s]
        if not text or LINK_KEY.search(key) or any(LINK.match(s) or "<" in s for s in text):
            return {"k": "x"}
        if all(TOKEN.match(s) for s in text) and not all(COLOUR.match(s) for s in text):
            return {"k": "e", "v": sorted(set(given))}
        if all(COLOUR.match(s) for s in text):
            return {"k": "s", "max": 7, "c": 1, "hex": text[0][:-6]}
        longest = max(map(len, text))
        slots = sorted(set.intersection(*(set(SLOT.findall(s)) for s in text)))  # "Page {n}": the numbers go there
        return {"k": "s", "max": max(longest, min(MAX_TEXT, max(60, 2 * longest))), **({"c": 1} if key in PLAIN else {}), **({"has": slots} if slots else {})}
    if kind is dict:
        keys = list(dict.fromkeys(k for s in given for k in s))
        return {"k": "o", "p": {k: shape([s[k] for s in given if k in s], str(k)) for k in keys},
                "r": [k for k in keys if all(k in s for s in given)]}
    rows = [s for s in given if len(s)]
    if not rows:
        return {"k": "x"}
    items = [i for s in rows for i in s]
    if key != "rows" and len({len(s) for s in rows}) == 1 and len({type(i) for i in rows[0]}) > 1:
        return {"k": "t", "i": [shape([s[n] for s in rows]) for n in range(len(rows[0]))]}
    if all(isinstance(i, (list, tuple)) for i in items) and len({len(i) for i in items}) == 1 and len(items[0]) > 1:
        return {"k": "l", "max": max(8, max(map(len, rows))), "i": {"k": "t", "i": [shape([i[n] for i in items]) for n in range(len(items[0]))]}}
    return {"k": "l", "max": max(8, max(map(len, rows))), "i": shape(items, key if key in PLAIN else "")}


def icons_in(shapes, names):
    """An icon field takes any icon the component carries, not only the ones its examples happen to use."""
    for k, s in shapes.items():
        if k == "icon" and s["k"] == "e" and names and set(s["v"]) - {""} <= set(names):
            s["v"] = sorted(set(s["v"]) | set(names))
        icons_in(s.get("p", {}), names)
        inner = s.get("i")
        if isinstance(inner, dict):
            icons_in(inner.get("p", {}), names)
    return shapes


def models(M):
    """Every set of values the component is shown with."""
    out = [M.BASE]
    out += [x.get("m") or {} for x in M.CONTENT + M.STATES]
    out += [m for e in M.EDGES for m in e.get("ms", [])]
    out += [o.get("m") or {} for c in getattr(M, "CONTROLS", []) for o in c["options"]]
    out += [p[k] for p in M.PARTS for k in ("m", "off") if p.get(k)]
    return out


def words(html):
    """The visible words of a style with one fixed design, in order: the same ones find.js can replace."""
    html = re.sub(r"<(svg|script|style|template)\b.*?</\1>", "", html, flags=re.S)
    out = []
    for t in re.findall(r">([^<]+)<", html):
        t = " ".join(re.sub(r"&(?:[a-z]+|#x?[0-9a-f]+);", " ", t).split()) if "&" in t else " ".join(t.split())
        if re.search(r"[^\W\d_]", t) and t not in out:
            out.append(t)
    return out[:12]


def component(c, script):
    M = c["model"]
    seen = models(M)
    keys = list(dict.fromkeys(k for m in seen for k in m))
    first = {k: next(m[k] for m in seen if k in m and m[k] is not None) for k in keys if any(m.get(k) is not None for m in seen)}
    on = [p["id"] for p in M.PARTS if p.get("on")]
    now = {**M.BASE, **M.compose(None, None, on, {})}
    return dict(
        name=c["name"], script=script, model=M.render_data(),
        parts=[dict(id=p["id"], name=p["name"], on=bool(p.get("on"))) for p in M.PARTS],
        now=now,                                                        # what it says before anything is changed
        also={k: v for k, v in first.items() if k not in now},           # fields it has but leaves out by default
        shape=icons_in({k: shape([m[k] for m in seen if k in m], k) for k in keys}, sorted((M.render_data().get("icons") or {}))),
        words={s["id"]: words(s["html"]) for s in c["styles"] if not s.get("look")},
    )


# Words people use for a component that its name and blurb don't say: only for finding it without the AI.
ALSO = dict(
    pricing="price plan plans tier subscription", modal="popup dialog overlay confirm", select="dropdown combobox picker autocomplete pick choose option country", menu="dropdown actions",
    appbar="navbar header topbar navigation", sidenav="sidebar navigation", bottomnav="tabbar mobile navigation", toggle="switch", drawer="sheet panel sidebar",
    form="login signin signup sign register contact checkout", password="login signin sign", toast="snackbar notification message", alert="message warning error notice",
    stat="kpi metric number revenue dashboard figure", table="grid datatable rows invoice", loader="spinner loading progress", meter="progress usage bar",
    datepicker="date calendar", upload="uploader dropzone file attachment", stepper="wizard progress steps", tags="multiselect tokens", palette="command search",
    avatar="profile user photo", chat="message conversation assistant", composer="prompt message input", lightbox="gallery photo image", carousel="slider gallery slideshow",
    accordion="faq collapse expand", cart="checkout basket shopping order", testimonial="review quote", tooltip="hint", popover="popup", badge="label status pill",
    onboarding="tour welcome setup", timeline="activity history feed log", kanban="board task", flow="automation workflow builder steps trigger condition branch", gantt="schedule project plan roadmap", mappins="map location", chart="graph bar column line donut pie sparkline trend statistics analytics", datagrid="spreadsheet excel sheet editable cells grid paste", savebar="unsaved changes save discard sticky bar", approval="approve reject sign off request review chain", rules="rule condition if then automation filter logic segment criteria router", mapper="import csv columns spreadsheet mapping fields upload data", diff="changes revision history redline before after track",
    settings="preferences account", files="folder document manager", audio="music player podcast", video="player movie", empty="nothing zero state",
    code="otp verification pin", quiz="survey question", input="textfield email field", searchbar="search find")


def catalog(comps, group_of):
    out = []
    for c in comps:
        out.append(dict(s=c["slug"], n=c["name"], g=group_of(c["slug"]) or "", b=c["blurb"], **({"w": ALSO[c["slug"]]} if ALSO.get(c["slug"]) else {}),
                        l=[dict(i=s["id"], n=s["name"], t=" ".join(t for t in s.get("tags", [])[:4]), **({"o": 1} if s.get("look") else {})) for s in c["styles"]]))
    return out


def write(out, comps, group_of, script_of):
    d = out / "describe"
    (d / "data").mkdir(parents=True, exist_ok=True)
    dump = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":"))
    comps = [c for c in comps if c.get("model")]
    (d / "catalog.json").write_text(dump(catalog(comps, group_of)))
    keep = {f"{c['slug']}.json" for c in comps}
    for f in (d / "data").glob("*.json"):
        if f.name not in keep:
            f.unlink()
    for c in comps:
        (d / "data" / f"{c['slug']}.json").write_text(dump(component(c, script_of(c))))
