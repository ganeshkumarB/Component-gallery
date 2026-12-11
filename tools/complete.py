"""The complete component page: one component covered end to end (the completeness standard in
styles/SCHEMA.md). Used for modules that expose MODEL (see styles/_input_model.py, styles/_button_model.py).
The model may also set: CONTROLS (extra panel choices, such as tone and size), INSPECT_CONTENT, INLINE,
TILE_BOX, WIDTH_LABEL, LOCKED, ANATOMY_DEMO / _BOX / _SIDES and JS (a helper script some parts need).

Sections: overview, anatomy, styles (each card switches state and content), states matrix, edge cases
(shown in any look), keyboard and screen readers, responsive, do and don't, patterns.
build.py passes itself in as B for the shared shell (head, sidebar, footer, card, icons).
"""
import json
import re

FORCE = {"hover": (":hover",), "focus": (":focus-visible", ":focus-within", ":focus"), "active": (":active",)}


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


def forced_css(css, first=None):
    """Gallery-only copies of :hover / :focus rules, switched on by data-force on the specimen,
    so the state switcher and the matrix can show hover and focus without a pointer.
    first = (item, inner), such as ("__option", "__input"): in a group, show the state on the first item only.
    A third entry picks another item, for every state (":nth-child(2)") or per state ({"hover": ":nth-child(2)"})."""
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
                if first:
                    item, inner = first[:2]
                    at = first[2] if len(first) > 2 else ":first-child"
                    at = at.get(state, ":first-child") if isinstance(at, dict) else at
                    if re.search(re.escape(item) + r"(?![\w-])", s):
                        s = re.sub(re.escape(item) + r"(?![\w-])", item + at, s, count=1)
                    elif not re.search(re.escape(inner) + r"(?![\w-])", s):
                        continue  # a rule for another part (a tab panel's own focus ring): not this state's item
                    else:
                        s = re.sub(r"(\.[\w-]+?)" + re.escape(inner) + r"(?![\w-])", r"\1" + item + at + r" \1" + inner, s, count=1)
                new.append(f'[data-force="{state}"] {s}')
            if new:
                out.append(f"{', '.join(new)} {{{body}}}")
    return "\n".join(out)


class Ids:
    """Unique ids for the gallery page; copied code uses the readable default."""
    def __init__(self):
        self.n = 0

    def __call__(self):
        self.n += 1
        return f"f{self.n}"


LOOK_FILTER_AT = 8  # the look list grows a filter field past this many looks


def page(comp, comps, B):
    M = comp["model"]
    rel, esc, ico = "../", B.esc, B.ico
    uid = Ids()
    looks, states, content, edges, spec = M.LOOKS, M.STATES, M.CONTENT, M.EDGES, M.SPEC
    outline = looks[0]
    prefix = comp["prefix"]

    def spec_html(L, m, force=""):
        f = f' data-force="{force}"' if force else ""
        return f'<div class="specimen"{f}>{B.demo(M.render(L, m, uid()))}</div>'

    def force_attr(x):
        return f' data-force="{x["force"]}"' if x.get("force") else ""

    # --- styles: the Inspector. One field on a canvas, a properties panel beside it; every switch
    # re-renders the field in the browser (render-input.js, checked against render() by check.py)
    keep = getattr(M, "INSPECT_CONTENT", None)
    inspect_content = [x for x in content if keep is None or x["id"] in keep]
    controls = getattr(M, "CONTROLS", [])
    js = getattr(M, "JS", None)
    tile_box = getattr(M, "TILE_BOX", "__control")
    own_tile = getattr(M, "tile", None)
    locked_name, locked_note = getattr(M, "LOCKED", ("Label", "always on"))

    def radios(name, items, checked, label=lambda x: esc(x["name"])):
        return "".join(
            f'<label class="pick"><input type="radio" name="{name}" value="{x["id"]}"{" checked" if x["id"] == checked else ""}><span>{label(x)}</span></label>'
            for x in items)

    def look_row(L):
        """A tile: the look's real box on a canvas-coloured surface, with a grey bar for text so it reads as a
        choice rather than a field, and the name underneath in the panel's own type."""
        c = f"{prefix}-{L['id']}"
        bar = '<span class="lk__bar"></span>'
        if own_tile:  # the model draws its own tile (groups: one checked option); inert keeps it out of focus and the a11y tree
            pv = f'<span class="lk__pv lk__pv--own" aria-hidden="true" inert>{own_tile(L)}</span>'
        else:
            box = f'<span class="{c}">' + (f'<span class="{c}{tile_box}">{bar}</span>' if tile_box else bar) + "</span>"
            pv = f'<span class="lk__pv{"" if tile_box else " lk__pv--root"}" aria-hidden="true">{box}</span>'
        return (f'<label class="lk" data-q="{esc((L["name"] + " " + L["family"]).lower())}">'
                f'<input type="radio" name="insp-look" value="{L["id"]}"{" checked" if L is outline else ""}>'
                f'{pv}<span class="lk__name">{esc(L["name"])}</span></label>')
    look_rows = "".join(look_row(L) for L in looks)

    def switch(p):
        note = f' <small>{esc(js["file"])}</small>' if p.get("js") and js else ""
        return (f'<label class="sw"><input type="checkbox" name="insp-part" value="{p["id"]}"{" checked" if p.get("on") else ""}>'
                f'<span class="sw__track" aria-hidden="true"></span><span>{esc(p["name"])}{note}</span></label>')

    def seg(attr, items, on):
        return "".join(f'<button type="button" {attr}="{v}" aria-pressed="{"true" if v == on else "false"}">{esc(t)}</button>' for v, t in items)

    def control(k):
        opts = "".join(f'<label class="pick"><input type="radio" name="insp-ctl-{k["id"]}" value="{o["id"]}"{" checked" if o["id"] == k["default"] else ""}><span>{esc(o["name"])}</span></label>'
                       for o in k["options"])
        return f'<fieldset class="insp__sec"><legend>{esc(k["name"])}</legend><div class="insp__picks">{opts}</div></fieldset>'

    def ctl_default():
        m = {}
        for k in controls:
            m.update(next(o["m"] for o in k["options"] if o["id"] == k["default"]))
        return m

    first = M.render(outline, M.compose(None, None, [p["id"] for p in M.PARTS if p.get("on")], ctl_default()))
    js_note = (f'<p class="insp__note" data-insp-note hidden>{esc(js["note"])} <a href="{rel}assets/js/patterns/{js["file"]}" download="{js["file"]}">{esc(js["file"])}</a>.</p>'
               if js else "")
    inspector = f'''<div class="insp-back"><a class="insp-back__link" href="#styles" data-insp-back>{ico("arrow", "ico ico--back")}<span>All styles</span></a><span class="insp-back__hint">Esc</span></div>
    <div class="insp{" insp--inline" if getattr(M, "INLINE", False) else ""}" data-insp>
      <div class="insp__work">
        <div class="insp__bar">
          <p class="insp__name" tabindex="-1" data-insp-title><b data-insp-name>{esc(outline["name"])}</b><span data-insp-fam hidden>{esc(outline["family"])}</span></p>
          <div class="insp__view">
            <div class="seg" role="group" aria-label="Canvas theme">{seg("data-canvas-theme", [("light", "Light"), ("dark", "Dark")], "")}</div>
            <div class="seg" role="group" aria-label="{esc(getattr(M, "WIDTH_LABEL", "Field width"))}">{seg("data-canvas-width", [("narrow", "Narrow"), ("default", "Default"), ("wide", "Wide")], "default")}</div>
          </div>
          <div class="insp__act">
            <button class="act" type="button" data-copy="html" data-for="insp-{outline["id"]}" data-label="Copy HTML of %s" aria-label="Copy HTML of {esc(outline["name"])}">{ico("copy")}<span>HTML</span></button>
            <button class="act" type="button" data-copy="css" data-for="insp-{outline["id"]}" data-label="Copy CSS of %s" aria-label="Copy CSS of {esc(outline["name"])}">{ico("copy")}<span>CSS</span></button>
            <button class="act act--figma" type="button" data-figma="insp-{outline["id"]}" data-label="Copy %s as Figma layers" aria-label="Copy {esc(outline["name"])} as Figma layers" title="Copy as layers, then paste in Figma">{ico("figma")}<span>Figma</span></button>
          </div>
        </div>
        <div class="insp__canvas canvas" data-width="default">
          <div class="specimen insp__spec" aria-live="off">{first}</div>
          <fieldset class="insp__dock"><legend class="sr">State</legend>{radios("insp-state", states, "default")}</fieldset>
        </div>
        <div class="insp__code">
          <div class="insp__codebar">
            <div class="insp__tabs" role="tablist" aria-label="Code">
              <button type="button" role="tab" id="insp-tab-html" aria-selected="true" aria-controls="insp-code" data-lang="html">HTML</button>
              <button type="button" role="tab" id="insp-tab-css" aria-selected="false" aria-controls="insp-code" data-lang="css" tabindex="-1">CSS</button>
            </div>
            {js_note}
          </div>
          <pre class="insp__pre" id="insp-code" role="tabpanel" aria-labelledby="insp-tab-html" tabindex="0"><code data-insp-code>{esc(first)}</code></pre>
        </div>
      </div>
      <div class="insp__panel">
        <fieldset class="insp__sec insp__sec--looks"><legend>Look <span class="insp__count">{len(looks)}</span></legend>
          <input class="insp__filter" type="search" placeholder="Filter looks" aria-label="Filter looks" autocomplete="off" data-look-filter{"" if len(looks) > LOOK_FILTER_AT else " hidden"}>
          <div class="insp__looks">{look_rows}</div>
          <p class="insp__none" data-look-none hidden>No look matches.</p>
        </fieldset>
        {"".join(control(k) for k in controls)}
        <div class="insp__sec"><label class="insp__h" for="insp-content">Content</label>
          <select id="insp-content" class="insp__select"><option value="">Plain</option>{"".join(f'<option value="{x["id"]}">{esc(x["name"])}</option>' for x in inspect_content)}</select></div>
        <fieldset class="insp__sec"><legend>Parts</legend>
          <label class="sw sw--locked"><input type="checkbox" checked disabled><span class="sw__track" aria-hidden="true"></span><span>{esc(locked_name)} <small>{esc(locked_note)}</small></span></label>
          {"".join(switch(p) for p in M.PARTS)}
        </fieldset>
      </div>
    </div>'''

    # --- states matrix
    head_row = "".join(f'<th scope="col">{esc(x["name"])}</th>' for x in states)
    rows = "".join(
        f'<tr><th scope="row">{esc(L["name"])}</th>' + "".join(
            f'<td><div class="canvas canvas--cell">{spec_html(L, x["m"], x.get("force", ""))}</div></td>' for x in states) + "</tr>"
        for L in looks)

    # --- edge cases: the demo and the rule; the reason folds away
    look_opts = "".join(f'<option value="{L["id"]}">{esc(L["name"])}</option>' for L in looks)
    edge_items = []
    for e in edges:
        narrow = " edge__demo--narrow" if any(m.get("width") for m in e["ms"]) else ""
        def stack(L):
            return "".join(B.demo(M.render(L, m, uid())) for m in e["ms"])
        tpls = "".join(f'<template data-look="{L["id"]}">{stack(L)}</template>' for L in looks)
        span = " edge--wide" if e.get("wide") else ""  # demos that need the full row, like an open submenu
        edge_items.append(f'''<li class="edge{span}" id="edge-{e["id"]}">
  <div class="canvas edge__demo{narrow}"><div class="specimen specimen--stack">{stack(outline)}</div>{tpls}</div>
  <div class="edge__body">
    <h3 class="edge__title">{esc(e["title"])}</h3>
    <p class="edge__rule">{esc(e["rule"])}</p>
    <details class="edge__why"><summary>Why it matters</summary><p>{esc(e["why"])}</p></details>
  </div>
</li>''')

    # --- guidelines
    use = "".join(f"<li>{esc(x)}</li>" for x in spec["use"])
    avoid = "".join(f'<li>{esc(a)} <span class="ov__alt">→ {esc(b)}</span></li>' for a, b in spec["avoid"])
    full = M.ANATOMY_DEMO
    anat_attrs = (f'data-box="{esc(getattr(M, "ANATOMY_BOX", "__control"))}" data-sides="{esc(json.dumps(getattr(M, "ANATOMY_SIDES", {})))}"'
                  f' data-pick="{esc(json.dumps(getattr(M, "ANATOMY_PICK", {})))}"')
    def opt_tag(req):
        return "" if req == "Required" else '<span class="tag">Optional</span>'
    anat = "".join(
        f'<li data-part="{esc(part)}"><span class="anat__n" aria-hidden="true">{i}</span><span class="anat__name">{esc(n)}{opt_tag(req)}</span>'
        f'<code>{esc(part)}</code><span class="anat__desc">{esc(d)}</span></li>'
        for i, (n, part, req, d) in enumerate(spec["anatomy"], 1))
    keys = "".join(f'<tr><th scope="row"><kbd>{esc(k)}</kbd></th><td>{esc(v)}</td></tr>' for k, v in spec["keys"])
    sr = "".join(f'<tr><th scope="row">{esc(k)}</th><td>{esc(v)}</td></tr>' for k, v in spec["sr"])
    resp = "".join(f"<div><dt>{esc(k)}</dt><dd>{esc(v)}</dd></div>" for k, v in spec["responsive"])
    dos = "".join(f'''<li class="dd">
  <figure class="dd__item dd__item--dont"><div class="canvas canvas--cell">{spec_html(outline, a)}</div><figcaption>{ico("x")}<span>{esc(at)}</span></figcaption></figure>
  <figure class="dd__item dd__item--do"><div class="canvas canvas--cell">{spec_html(outline, b)}</div><figcaption>{ico("check")}<span>{esc(bt)}</span></figcaption></figure>
</li>''' for a, at, b, bt in spec["dos"])

    patterns = [s for s in comp["styles"] if not s.get("look")]
    pat_cards = "\n".join(B.card(comp, s) for s in patterns)
    look_styles = [s for s in comp["styles"] if s.get("look")]
    look_cards = "\n".join(B.card(comp, s, f"#look-{s['id']}") for s in look_styles)

    def grid_cls(items):  # mostly wide items: two equal columns, as on the classic pages
        return "grid grid--wide" if items and sum(1 for x in items if x.get("wide")) >= 0.5 * len(items) else "grid"

    data = {L["id"]: dict(name=L["name"], html=M.render(L, {}), css=M.look_css(L), note=L["note"]) for L in looks}
    data.update({f"insp-{L['id']}": dict(name=L["name"], html=first if L is outline else M.render(L, {}), css=M.look_css(L), note=L["note"]) for L in looks})
    data.update({s["id"]: dict(name=s["name"], html=s["html"].strip(), css=s["css"].strip(), note=s.get("note", "")) for s in patterns})
    inspect = dict(model=M.render_data(), looks={L["id"]: dict(name=L["name"], family=L["family"]) for L in looks},
                   states={x["id"]: dict(m=x["m"], force=x.get("force", "")) for x in states},
                   content={x["id"]: x["m"] for x in inspect_content},
                   controls={k["id"]: {o["id"]: o["m"] for o in k["options"]} for k in controls},
                   jsParts=js["parts"] if js else [])
    payload = json.dumps(dict(styles=data, inspect=inspect), ensure_ascii=False).replace("</", "<\\/")
    n = len(comp["styles"])
    tabs = [("styles", "Styles", n), ("states", "States", len(states)), ("edges", "Edge cases", len(edges)), ("guidelines", "Guidelines", None)]
    def count(k):
        return f'<span class="ctab__n">{k}</span>' if k else ""
    tablist = "".join(
        f'<a class="ctab" href="#{t}" id="tab-{t}" data-tab="{t}">{esc(label)}{count(k)}</a>'
        for t, label, k in tabs)
    title = f'{comp["name"]} · {len(looks)} looks, {len(states)} states, {len(edges)} edge cases · {B.SITE["name"]}'
    desc = f'{comp["blurb"]} Plain HTML and CSS, light and dark.'
    css_links = f'<link rel="stylesheet" href="styles.css?v={B.VER}">\n<link rel="stylesheet" href="forced.css?v={B.VER}">\n'
    return B.head(title, desc, rel, css_links, B.SITE["url"] + comp["slug"] + "/") + B.sidebar(rel, comps, comp["slug"]) + f'''<main id="main" class="page page--complete" data-component="{esc(comp["slug"])}">
  <section class="head head--complete">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="{rel}">Gallery</a><span aria-hidden="true">/</span><span aria-current="page">{esc(comp["name"])}</span></nav>
    <h1 class="head__title">{esc(comp["name"])}</h1>
    <p class="head__blurb">{esc(comp["blurb"])}</p>
    <ul class="facts" aria-label="Coverage">
      <li><b>{len(looks)}</b> looks</li><li><b>{len(states)}</b> states</li><li><b>{len(edges)}</b> edge cases</li><li><b>{len(patterns)}</b> patterns</li>
      <li class="facts__js">{"" if js and js.get("required") else "CSS only"}{f'{"" if js.get("required") else " · "}<a href="{rel}assets/js/patterns/{js["file"]}" download="{js["file"]}">{esc(js["file"])}</a> {esc(js["facts"])}' if js else ""}</li>
    </ul>
  </section>

  <nav class="ctabs" aria-label="{esc(comp["name"])} sections">
    <div class="ctabs__list">{tablist}</div>
    <a class="act act--dl" href="styles.css" download="{esc(comp["slug"])}-styles.css">{ico("download")}<span>styles.css</span></a>
  </nav>

  <section class="panel" id="styles" aria-labelledby="tab-styles">
    <h2 class="panel__title">Styles</h2>
    <div class="styles-grid" data-styles-grid>
    <h3 class="sub" id="looks">Looks <span class="sub__note">Open one to set its state, size and parts, and copy the result.</span></h3>
    <ul class="{grid_cls(look_styles)}" aria-label="{esc(comp["name"])} looks">
{look_cards}
    </ul>
    <h3 class="sub" id="patterns">Patterns <span class="sub__note">Hand-built for one job, copied as they are.</span></h3>
    <ul class="{grid_cls(patterns)}" aria-label="{esc(comp["name"])} patterns">
{pat_cards}
    </ul>
    </div>
    <div class="insp-view" id="inspect" data-insp-view>
    {inspector}
    </div>
  </section>

  <section class="panel" id="states" aria-labelledby="tab-states">
    <h2 class="panel__title">States</h2>
    <p class="panel__lead">Every look in every state, side by side.</p>
    <div class="matrix" role="region" aria-label="Looks by state" tabindex="0"><table><thead><tr><th scope="col">Look</th>{head_row}</tr></thead><tbody>{rows}</tbody></table></div>
  </section>

  <section class="panel" id="edges" aria-labelledby="tab-edges">
    <h2 class="panel__title">Edge cases</h2>
    <div class="panel__bar"><p class="panel__lead">Real content, data and environments, and the rule each one follows.</p>
      <label class="state"><span>Show in</span><select data-edge-look>{look_opts}</select></label></div>
    <ul class="edges">{"".join(edge_items)}</ul>
  </section>

  <section class="panel" id="guidelines" aria-labelledby="tab-guidelines">
    <h2 class="panel__title">Guidelines</h2>
    <div class="gl" id="overview">
      <h3 class="sub">When to use</h3>
      <div class="ov">
        <ul class="ov__list">{use}</ul>
        <ul class="ov__list ov__list--no">{avoid}</ul>
      </div>
    </div>
    <div class="gl" id="anatomy">
      <h3 class="sub">Anatomy <span class="sub__note">Point at a part to find it.</span></h3>
      <div class="anat">
        <div class="canvas anat__demo" data-prefix="{prefix}-{outline["id"]}" {anat_attrs}>{spec_html(outline, full)}<div class="anat__mark" aria-hidden="true" hidden></div><div class="anat__pins" aria-hidden="true"></div></div>
        <ol class="anat__list">{anat}</ol>
      </div>
    </div>
    <div class="gl" id="dos">
      <h3 class="sub">Do and don't</h3>
      <ul class="dds">{dos}</ul>
    </div>
    <div class="gl" id="keyboard">
      <h3 class="sub">Keyboard and screen readers</h3>
      <div class="kv2">
        <table class="kv"><caption class="sr">Keyboard</caption><tbody>{keys}</tbody></table>
        <table class="kv"><caption class="sr">What a screen reader says</caption><tbody>{sr}</tbody></table>
      </div>
    </div>
    <div class="gl" id="responsive">
      <h3 class="sub">Responsive and environment</h3>
      <dl class="rules">{resp}</dl>
    </div>
  </section>
</main>
{B.footer(rel)}
</div></div>
{B.code_dialog()}
<script>window.UG = Object.assign({{ component: "{esc(comp["slug"])}" }}, {payload});</script>
<script src="{rel}assets/js/figma.js?v={B.VER}" defer></script>
<script src="{rel}assets/js/gallery.js?v={B.VER}" defer></script>
<script src="{rel}assets/js/render-{esc(comp["slug"])}.js?v={B.VER}" defer></script>
<script src="{rel}assets/js/complete.js?v={B.VER}" defer></script>
{f'<script src="{rel}assets/js/patterns/{js["file"]}?v={B.VER}" defer></script>' if js else ""}
</body>
</html>
'''
