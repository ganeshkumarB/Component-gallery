"""The complete component page: one component covered end to end (the completeness standard in
styles/SCHEMA.md). Used for modules that expose MODEL (see styles/_input_model.py).

Sections: overview, anatomy, styles (each card switches state and content), states matrix, edge cases
(shown in any look), keyboard and screen readers, responsive, do and don't, patterns.
build.py passes itself in as B for the shared shell (head, sidebar, footer, card, icons).
"""
import json
import re

FORCE = {"hover": (":hover",), "focus": (":focus-visible", ":focus-within", ":focus")}


def _split(sel):
    """Split a selector list on top-level commas (commas inside :has() and :is() stay)."""
    out, depth, cur = [], 0, ""
    for ch in sel:
        depth += ch == "("
        depth -= ch == ")"
        if ch == "," and depth == 0:
            out.append(cur.strip())
            cur = ""
        else:
            cur += ch
    return out + [cur.strip()] if cur.strip() else out


def forced_css(css):
    """Gallery-only copies of :hover / :focus rules, switched on by data-force on the specimen,
    so the state switcher and the matrix can show hover and focus without a pointer."""
    out = []
    for line in css.splitlines():
        m = re.match(r"^([^@{][^{]*)\{(.*)\}\s*$", line)
        if not m:
            continue
        sels, body = _split(m.group(1)), m.group(2)
        for state, pseudos in FORCE.items():
            hit = [s for s in sels if any(p in s for p in pseudos)]
            if not hit:
                continue
            new = []
            for s in hit:
                for p in pseudos:
                    s = s.replace(p, "")
                new.append(f'[data-force="{state}"] {s}')
            out.append(f"{', '.join(new)} {{{body}}}")
    return "\n".join(out)


class Ids:
    """Unique ids for the gallery page; copied code uses the readable default."""
    def __init__(self):
        self.n = 0

    def __call__(self):
        self.n += 1
        return f"f{self.n}"


def page(comp, comps, B):
    M = comp["model"]
    rel, esc, ico = "../", B.esc, B.ico
    uid = Ids()
    looks, states, content, edges, spec = M.LOOKS, M.STATES, M.CONTENT, M.EDGES, M.SPEC
    outline = looks[0]
    cases = {x["id"]: x for x in states + content}

    def spec_html(L, m, force=""):
        f = f' data-force="{force}"' if force else ""
        return f'<div class="specimen"{f}>{B.demo(M.render(L, m, uid()))}</div>'

    # --- styles: one card per look, with a state and content switcher
    copies = {L["id"]: {x["id"]: M.render(L, x["m"]) for x in states + content} for L in looks}
    opts = ('<optgroup label="States">' + "".join(f'<option value="{x["id"]}">{esc(x["name"])}</option>' for x in states)
            + '</optgroup><optgroup label="Content">' + "".join(f'<option value="{x["id"]}">{esc(x["name"])}</option>' for x in content) + "</optgroup>")
    cards = []
    for L in looks:
        tpls = "".join(f'<template data-state="{x["id"]}"{f" data-force=" + chr(34) + x["force"] + chr(34) if x.get("force") else ""}>{B.demo(M.render(L, x["m"], uid()))}</template>' for x in states + content)
        cards.append(f'''<li class="card" data-id="{L["id"]}" data-family="{esc(L["family"])}" data-search="{esc(L["name"].lower())}">
  <div class="canvas">{spec_html(L, {})}{tpls}</div>
  <div class="card__foot">
    <div class="card__id"><h3 class="card__name">{esc(L["name"])}</h3><span class="card__meta"><span class="card__fam">{esc(L["family"])}</span>{B.badge(comp, L)}</span></div>
    <label class="state"><span class="sr">State of {esc(L["name"])}</span><select data-state-for="{L["id"]}">{opts}</select></label>
    <div class="card__act">
      <button class="act" type="button" data-copy="html" data-for="{L["id"]}" aria-label="Copy HTML of {esc(L["name"])}">{ico("copy")}<span>HTML</span></button>
      <button class="act" type="button" data-copy="css" data-for="{L["id"]}" aria-label="Copy CSS of {esc(L["name"])}">{ico("copy")}<span>CSS</span></button>
      <button class="act act--figma" type="button" data-figma="{L["id"]}" aria-label="Copy {esc(L["name"])} as Figma layers" title="Copy as layers, then paste in Figma">{ico("figma")}<span>Figma</span></button>
      <button class="act act--code" type="button" data-code="{L["id"]}" aria-label="View code of {esc(L["name"])}">{ico("code")}<span>Code</span></button>
    </div>
  </div>
</li>''')

    # --- states matrix
    head_row = "".join(f'<th scope="col">{esc(x["name"])}</th>' for x in states)
    rows = "".join(
        f'<tr><th scope="row">{esc(L["name"])}</th>' + "".join(
            f'<td><div class="canvas canvas--cell">{spec_html(L, x["m"], x.get("force", ""))}</div></td>' for x in states) + "</tr>"
        for L in looks)

    # --- edge cases, each shown in the chosen look
    look_opts = "".join(f'<option value="{L["id"]}">{esc(L["name"])}</option>' for L in looks)
    edge_items = []
    for e in edges:
        narrow = " edge__demo--narrow" if any(m.get("width") for m in e["ms"]) else ""
        def stack(L):
            return "".join(B.demo(M.render(L, m, uid())) for m in e["ms"])
        tpls = "".join(f'<template data-look="{L["id"]}">{stack(L)}</template>' for L in looks)
        edge_items.append(f'''<li class="edge" id="edge-{e["id"]}">
  <h3 class="edge__title">{esc(e["title"])}</h3>
  <div class="canvas edge__demo{narrow}"><div class="specimen specimen--stack">{stack(outline)}</div>{tpls}</div>
  <p class="edge__why">{esc(e["why"])}</p>
  <p class="edge__rule"><strong>Rule.</strong> {esc(e["rule"])}</p>
</li>''')

    # --- overview, anatomy, keyboard, responsive, do and don't
    use = "".join(f"<li>{esc(x)}</li>" for x in spec["use"])
    avoid = "".join(f"<li>{esc(a)} <span class=\"ov__alt\">→ {esc(b)}</span></li>" for a, b in spec["avoid"])
    full = dict(label="Workspace address", optional=True, icon="mail", prefix="https://", suffix=".acme.app", value="acme-design",
                success=True, success_msg="acme-design is available.", action="clear")
    anat = "".join(
        f'<li><span class="anat__name">{esc(n)}</span><code>{esc(part)}</code><span class="tag{" tag--req" if req == "Required" else ""}">{esc(req)}</span><span class="anat__desc">{esc(d)}</span></li>'
        for n, part, req, d in spec["anatomy"])
    keys = "".join(f"<tr><th scope=\"row\"><kbd>{esc(k)}</kbd></th><td>{esc(v)}</td></tr>" for k, v in spec["keys"])
    sr = "".join(f"<tr><th scope=\"row\">{esc(k)}</th><td>{esc(v)}</td></tr>" for k, v in spec["sr"])
    resp = "".join(f"<div><dt>{esc(k)}</dt><dd>{esc(v)}</dd></div>" for k, v in spec["responsive"])
    dos = "".join(f'''<li class="dd">
  <figure class="dd__item dd__item--dont"><div class="canvas canvas--cell">{spec_html(outline, a)}</div><figcaption><strong>Don't.</strong> {esc(at)}</figcaption></figure>
  <figure class="dd__item dd__item--do"><div class="canvas canvas--cell">{spec_html(outline, b)}</div><figcaption><strong>Do.</strong> {esc(bt)}</figcaption></figure>
</li>''' for a, at, b, bt in spec["dos"])

    # --- patterns: hand-built cards, as on every other page
    patterns = [s for s in comp["styles"] if not s.get("look")]
    pat_cards = "\n".join(B.card(comp, s) for s in patterns)

    data = {L["id"]: dict(name=L["name"], html=M.render(L, {}), css=M.look_css(L), note=L["note"]) for L in looks}
    data.update({s["id"]: dict(name=s["name"], html=s["html"].strip(), css=s["css"].strip(), note=s.get("note", "")) for s in patterns})
    payload = json.dumps(dict(styles=data, states=copies), ensure_ascii=False).replace("</", "<\\/")
    n = len(comp["styles"])
    toc = [("overview", "Overview"), ("anatomy", "Anatomy"), ("styles", "Styles"), ("states", "States"), ("edges", "Edge cases"),
           ("keyboard", "Keyboard"), ("responsive", "Responsive"), ("dos", "Do and don't"), ("patterns", "Patterns")]
    title = f'{comp["name"]} · {len(looks)} looks, {len(states)} states, {len(edges)} edge cases · {B.SITE["name"]}'
    desc = f'{comp["blurb"]} Plain HTML and CSS, light and dark.'
    css_links = f'<link rel="stylesheet" href="styles.css?v={B.VER}">\n<link rel="stylesheet" href="forced.css?v={B.VER}">\n'
    return B.head(title, desc, rel, css_links, B.SITE["url"] + comp["slug"] + "/") + B.sidebar(rel, comps, comp["slug"]) + f'''<main id="main" class="page page--complete" data-component="{esc(comp["slug"])}">
  <section class="head">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="{rel}">Gallery</a><span aria-hidden="true">/</span><span aria-current="page">{esc(comp["name"])}</span></nav>
    <h1 class="head__title">{esc(comp["name"])} <span class="head__n">{n}</span></h1>
    <p class="head__blurb">{esc(comp["blurb"])}</p>
    <p class="head__how"><strong>CSS only.</strong> Every look and state works without JavaScript. The clear button, password reveal and live counter need <code>input.js</code> (no dependencies).</p>
    <ul class="head__stats" aria-label="Coverage"><li><b>{len(looks)}</b> looks</li><li><b>{len(states)}</b> states each</li><li><b>{len(edges)}</b> edge cases</li><li><b>{len(patterns)}</b> patterns</li></ul>
  </section>
  <nav class="toc" aria-label="On this page"><ul>{"".join(f'<li><a href="#{a}">{esc(b)}</a></li>' for a, b in toc)}</ul>
    <span class="toc__dl"><a class="act act--dl" href="styles.css" download="{esc(comp["slug"])}-styles.css">{ico("download")}<span>styles.css</span></a><a class="act act--dl" href="{rel}assets/js/patterns/input.js" download="input.js">{ico("download")}<span>input.js</span></a></span></nav>

  <section class="sec" id="overview" aria-labelledby="h-overview">
    <h2 class="sec__title" id="h-overview">Overview</h2>
    <div class="ov">
      <div><h3 class="ov__h">Use it for</h3><ul class="ov__list">{use}</ul></div>
      <div><h3 class="ov__h">Don't use it for</h3><ul class="ov__list ov__list--no">{avoid}</ul></div>
    </div>
  </section>

  <section class="sec" id="anatomy" aria-labelledby="h-anatomy">
    <h2 class="sec__title" id="h-anatomy">Anatomy</h2>
    <div class="anat">
      <div class="canvas anat__demo">{spec_html(outline, full)}</div>
      <ol class="anat__list">{anat}</ol>
    </div>
  </section>

  <section class="sec" id="styles" aria-labelledby="h-styles">
    <h2 class="sec__title" id="h-styles">Styles</h2>
    <p class="sec__lead">Every look shares one structure and covers every state. Switch a card to a state or to harder content; HTML, CSS and Figma copy exactly what the card shows.</p>
    <ul class="grid" aria-label="{esc(comp["name"])} looks">
{"".join(cards)}
    </ul>
  </section>

  <section class="sec" id="states" aria-labelledby="h-states">
    <h2 class="sec__title" id="h-states">States</h2>
    <p class="sec__lead">{len(looks)} looks × {len(states)} states. Hover and focus are drawn as they appear; the rest are real attributes (disabled, readonly, aria-invalid).</p>
    <div class="matrix" role="region" aria-labelledby="h-states" tabindex="0"><table><thead><tr><th scope="col">Look</th>{head_row}</tr></thead><tbody>{rows}</tbody></table></div>
  </section>

  <section class="sec" id="edges" aria-labelledby="h-edges">
    <div class="sec__row"><h2 class="sec__title" id="h-edges">Edge cases</h2>
      <label class="state state--wide"><span>Show in</span><select data-edge-look>{look_opts}</select></label></div>
    <p class="sec__lead">Content, data and environment extremes, each with the rule it follows. Pick a look to see every case in it.</p>
    <ul class="edges">{"".join(edge_items)}</ul>
  </section>

  <section class="sec" id="keyboard" aria-labelledby="h-keyboard">
    <h2 class="sec__title" id="h-keyboard">Keyboard and screen readers</h2>
    <div class="kv2">
      <table class="kv"><caption>Keyboard</caption><tbody>{keys}</tbody></table>
      <table class="kv"><caption>What a screen reader says</caption><tbody>{sr}</tbody></table>
    </div>
  </section>

  <section class="sec" id="responsive" aria-labelledby="h-responsive">
    <h2 class="sec__title" id="h-responsive">Responsive and environment</h2>
    <dl class="rules">{resp}</dl>
  </section>

  <section class="sec" id="dos" aria-labelledby="h-dos">
    <h2 class="sec__title" id="h-dos">Do and don't</h2>
    <ul class="dds">{dos}</ul>
  </section>

  <section class="sec" id="patterns" aria-labelledby="h-patterns">
    <h2 class="sec__title" id="h-patterns">Patterns</h2>
    <p class="sec__lead">Specialised inputs, hand-built for one job. They are copied as they are.</p>
    <ul class="grid" aria-label="Input patterns">
{pat_cards}
    </ul>
  </section>
</main>
{B.footer(rel)}
</div></div>
{B.code_dialog()}
<script>window.UG = Object.assign({{ component: "{esc(comp["slug"])}" }}, {payload});</script>
<script src="{rel}assets/js/figma.js?v={B.VER}" defer></script>
<script src="{rel}assets/js/gallery.js?v={B.VER}" defer></script>
<script src="{rel}assets/js/complete.js?v={B.VER}" defer></script>
<script src="{rel}assets/js/patterns/input.js?v={B.VER}" defer></script>
</body>
</html>
'''
