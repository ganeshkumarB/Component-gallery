"""The Spotlight set: dark surfaces with light falling from above, kept inside each component's page.

What every look shares, so the set reads as one family:
  Its own dark surface   it reads the same on a light or a dark page.
  A lit edge             a one-pixel border that is brightest at the top.
  One pool of light      a soft glow in the top corner of larger surfaces; none on small controls.
  One accent             --_a on the root. Solid for what is on, a tint with coloured text for what is picked.
                         Change that one value to recolour a look; keep it bright, the text on it is dark.
Every one is plain HTML and CSS (no images, no script of its own), keeps a visible :focus-visible ring, and only
uses short transitions. Each component file adds SPOTLIGHT[slug] to its STYLES and "Spotlight" to its families;
tools/complete.py shows them in their own section."""

S0, S1, S2 = "#0d0c0b", "#151312", "#211d1a"
INK = "#1c0d03"   # text on the solid accent


def mix(p, other="transparent"):
    return f"color-mix(in srgb, var(--_a) {p}%, {other})"


ROOT = "--_a: #ff6b1a;"
AT = mix(72, "#fff")   # accent as text on a dark surface
GLOW = mix(34)
EDGE = "linear-gradient(180deg, rgba(255, 255, 255, .26), rgba(255, 255, 255, .05) 42%, rgba(255, 255, 255, .09)) border-box"
EDGE_S = "linear-gradient(180deg, rgba(255, 255, 255, .28), rgba(255, 255, 255, .07) 55%) border-box"
PLATE = (f"border: 1px solid transparent; background: radial-gradient(120% 95% at 0% 0%, {GLOW}, transparent 70%) padding-box, "
         f"linear-gradient(180deg, {S1}, {S0}) padding-box, {EDGE}; color: #f4f4f5;")
PLAIN = f"border: 1px solid transparent; background: linear-gradient(180deg, {S1}, {S0}) padding-box, {EDGE}; color: #f4f4f5;"
RAISED = f"border: 1px solid transparent; background: linear-gradient(180deg, {S2}, {S1}) padding-box, {EDGE_S};"
SOLID = (f"border: 1px solid transparent; background: linear-gradient(180deg, {mix(84, '#fff')}, var(--_a)) padding-box, "
         f"linear-gradient(180deg, rgba(255, 255, 255, .6), rgba(255, 255, 255, 0) 65%) border-box; color: {INK};")
WELL = "border: 1px solid rgba(255, 255, 255, .09); background: linear-gradient(180deg, rgba(255, 255, 255, .07), rgba(255, 255, 255, .025));"
TAG = (f"display: inline-flex; align-items: center; gap: 6px; height: 24px; padding: 0 10px; border-radius: 999px; {RAISED} "
       f"color: #d4d4d8; font-size: 12px; font-weight: 500; line-height: 1; white-space: nowrap;")

D = dict(
    search='<circle cx="11" cy="11" r="7"/><path d="M21 21l-4.3-4.3"/>',
    check='<path d="M5 12.5l4.5 4.5L19 7"/>',
    done='<circle cx="12" cy="12" r="9"/><path d="M8.5 12.5l2.5 2.5 4.5-5"/>',
    bolt='<path d="M13 2L4 14h7l-1 8 9-12h-7z"/>',
    tune='<path d="M4 7h9M17 7h3M4 17h3M11 17h9"/><circle cx="15" cy="7" r="2"/><circle cx="9" cy="17" r="2"/>',
    warn='<path d="M12 4l9 16H3z"/><path d="M12 10v4M12 17h.01"/>',
    layers='<path d="M12 3l9 5-9 5-9-5z"/><path d="M3 13l9 5 9-5"/>',
    clock='<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    cal='<rect x="4" y="5" width="16" height="15" rx="2"/><path d="M4 10h16M8 3v4M16 3v4"/>',
    paid='<rect x="3" y="6" width="18" height="12" rx="2"/><circle cx="12" cy="12" r="2.5"/>',
    users='<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c.6-3.6 3.2-5.5 6.5-5.5s5.9 1.9 6.5 5.5M16 4.6a3.5 3.5 0 010 6.8"/>',
    eye='<path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
    home='<path d="M4 11l8-7 8 7v9H4z"/>',
    inbox='<path d="M4 13l2-8h12l2 8v6H4z"/><path d="M4 13h5l1 3h4l1-3h5"/>',
    chart='<path d="M5 20V10M12 20V4M19 20v-7"/>',
    chat='<path d="M4 5h16v11H9l-5 4z"/>',
    up='<path d="M12 19V5M6 11l6-6 6 6"/>',
    book='<path d="M5 4h11a3 3 0 013 3v13H8a3 3 0 01-3-3z"/><path d="M5 17a3 3 0 013-3h11"/>',
)


def svg(b, name, size=16, part="icon"):
    return (f'<svg class="{b}__{part}" aria-hidden="true" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{D[name]}</svg>')


def _switch(b, ring):
    """A switch built on a native checkbox: .{b}__input, .{b}__track, .{b}__thumb."""
    return f'''.{b}__input {{ position: absolute; opacity: 0; width: 1px; height: 1px; margin: 0; pointer-events: none; }}
.{b}__track {{ position: relative; flex: none; box-sizing: border-box; width: 44px; height: 24px; border: 1px solid transparent; border-radius: 12px; background: linear-gradient(180deg, {S0}, {S2}) padding-box, linear-gradient(180deg, rgba(255, 255, 255, .12), rgba(255, 255, 255, .34)) border-box; transition: box-shadow .2s; }}
.{b}__thumb {{ position: absolute; top: 3px; left: 3px; width: 16px; height: 16px; border-radius: 50%; background: #8b8b94; transition: translate .2s cubic-bezier(.3, .7, .3, 1), background-color .2s; }}
.{b}__input:checked + .{b}__track {{ background: linear-gradient(180deg, {mix(88, '#fff')}, var(--_a)) padding-box, linear-gradient(180deg, rgba(255, 255, 255, .55), rgba(255, 255, 255, 0) 70%) border-box; box-shadow: 0 0 18px -2px {mix(60)}; }}
.{b}__input:checked + .{b}__track .{b}__thumb {{ translate: 20px 0; background: #fff; }}
.{b}__input:focus-visible + .{b}__track {{ outline: 2px solid {ring}; outline-offset: 2px; }}
.{b}__input:disabled + .{b}__track {{ opacity: .45; }}'''


RING = "var(--accent, #2f62e8)"   # focus rings that sit on the page, outside the dark surface
SPOTLIGHT = {}


def _add(slug, sid, name, tags, html, css, note, wide=False):
    s = dict(id=sid, name=name, family="Spotlight", tags=tags, html=html, css=css, note=note)
    if wide:
        s["wide"] = True
    SPOTLIGHT.setdefault(slug, []).append(s)


# ------------------------------------------------------------------ cards

b = "card-spotlight-integration"
_add("card", "spotlight-integration", "Spotlight integration", ["dark", "glow", "integration", "switch"],
     f'''<article class="{b}">
  <div class="{b}__body"><span class="{b}__tile">{svg(b, "book", 18)}</span>
    <div class="{b}__head"><h3 class="{b}__title">Ledger</h3><span class="{b}__tag">Finance</span></div>
    <p class="{b}__text">Sync invoices and payouts to your accounting books every night.</p></div>
  <div class="{b}__foot"><a class="{b}__link" href="/integrations/ledger">{svg(b, "tune")}Configure</a>
    <label class="{b}__switch">Enabled<input class="{b}__input" type="checkbox" role="switch" checked><span class="{b}__track"><span class="{b}__thumb"></span></span></label></div>
</article>''',
     f'''.{b} {{ {ROOT} box-sizing: border-box; width: 100%; max-width: 330px; overflow: hidden; border-radius: 16px; {PLATE} font-size: 14px; line-height: 1.45; box-shadow: 0 24px 40px -24px rgba(0, 0, 0, .55); }}
.{b}__body {{ padding: 20px 20px 18px; }}
.{b}__tile {{ display: grid; place-items: center; box-sizing: border-box; width: 36px; height: 36px; border-radius: 9px; {RAISED} }}
.{b}__head {{ display: flex; align-items: center; justify-content: space-between; gap: 12px; margin-top: 14px; }}
.{b}__title {{ margin: 0; font-size: 20px; font-weight: 500; letter-spacing: -.01em; line-height: 1.2; }}
.{b}__tag {{ {TAG} }}
.{b}__text {{ margin: 10px 0 0; color: #a1a1aa; font-size: 13.5px; }}
.{b}__foot {{ display: flex; align-items: center; justify-content: space-between; gap: 12px; padding: 12px 20px; border-top: 1px solid rgba(255, 255, 255, .09); background: rgba(0, 0, 0, .18); }}
.{b}__link {{ display: inline-flex; align-items: center; gap: 7px; border-radius: 4px; color: #d4d4d8; font-size: 13px; text-decoration: underline; text-decoration-color: rgba(255, 255, 255, .35); text-underline-offset: 3px; transition: color .15s; }}
.{b}__link:hover {{ color: #fff; text-decoration-color: currentColor; }}
.{b}__link:focus-visible {{ outline: 2px solid {AT}; outline-offset: 2px; }}
.{b}__switch {{ position: relative; display: inline-flex; align-items: center; gap: 10px; font-size: 13px; cursor: pointer; user-select: none; }}
{_switch(b, AT)}''',
     "An integration with its own on and off switch in the footer. The glow sits in the top corner only, so the text stays on a dark ground.")

b = "card-spotlight-task"
_add("card", "spotlight-task", "Spotlight task", ["dark", "glow", "progress", "task"],
     f'''<article class="{b}">
  <span class="{b}__tag">In progress</span>
  <h3 class="{b}__title">Onboarding flow for a new feature</h3>
  <p class="{b}__text">Introduce the key features and set up a first project. <a class="{b}__link" href="/tasks/214">Read more</a></p>
  <div class="{b}__well"><div class="{b}__nums"><span>12h 35m</span><span>48%</span></div>
    <div class="{b}__bar" role="meter" aria-label="Time used" aria-valuemin="0" aria-valuemax="100" aria-valuenow="48" aria-valuetext="12 hours 35 minutes, 48%"><span class="{b}__fill"></span></div></div>
  <div class="{b}__foot"><span class="{b}__meta">{svg(b, "done")}1/4</span><span class="{b}__meta">{svg(b, "chat")}5</span>
    <span class="{b}__people" role="img" aria-label="Assigned to Mira Rao and Jon Tate"><span class="{b}__face">MR</span><span class="{b}__face {b}__face--two">JT</span></span></div>
</article>''',
     f'''.{b} {{ {ROOT} box-sizing: border-box; width: 100%; max-width: 330px; padding: 20px; border-radius: 16px; {PLATE} font-size: 14px; line-height: 1.45; box-shadow: 0 24px 40px -24px rgba(0, 0, 0, .55); }}
.{b}__tag {{ {TAG} border-radius: 7px; }}
.{b}__title {{ margin: 14px 0 0; font-size: 17px; font-weight: 500; letter-spacing: -.01em; line-height: 1.3; }}
.{b}__text {{ margin: 6px 0 0; color: #a1a1aa; font-size: 13.5px; }}
.{b}__link {{ border-radius: 4px; color: #d4d4d8; text-decoration: underline; text-decoration-color: rgba(255, 255, 255, .35); text-underline-offset: 3px; }}
.{b}__link:hover {{ color: #fff; text-decoration-color: currentColor; }}
.{b}__link:focus-visible {{ outline: 2px solid {AT}; outline-offset: 2px; }}
.{b}__well {{ margin-top: 16px; padding: 11px 14px 13px; border-radius: 10px; {WELL} }}
.{b}__nums {{ display: flex; justify-content: space-between; margin-bottom: 9px; color: #d4d4d8; font-size: 13px; font-variant-numeric: tabular-nums; }}
.{b}__bar {{ height: 6px; overflow: hidden; border-radius: 3px; background: rgba(255, 255, 255, .13); }}
.{b}__fill {{ display: block; width: 48%; height: 100%; border-radius: inherit; background: linear-gradient(90deg, var(--_a), {mix(70, '#fff')}); }}
.{b}__foot {{ display: flex; align-items: center; gap: 16px; margin-top: 16px; }}
.{b}__meta {{ display: inline-flex; align-items: center; gap: 6px; color: #a1a1aa; font-size: 13px; font-variant-numeric: tabular-nums; }}
.{b}__people {{ display: inline-flex; margin-inline-start: auto; }}
.{b}__face {{ display: grid; place-items: center; width: 30px; height: 30px; border-radius: 50%; background: linear-gradient(135deg, #fde68a, #f59e0b); box-shadow: 0 0 0 2px {S0}; color: #0c0c0e; font-size: 11px; font-weight: 600; }}
.{b}__face--two {{ margin-inline-start: -8px; background: linear-gradient(135deg, #fbcfe8, #f472b6); }}''',
     "A task with its time bar set into a shallower well, so the card has two depths. The bar is a meter, read out as time and percent.")

b = "card-spotlight-pricing"
_add("card", "spotlight-pricing", "Spotlight pricing", ["dark", "pricing", "holographic", "plan"],
     f'''<article class="{b}">
  <div class="{b}__art"><span class="{b}__plan">Growth</span><span class="{b}__price">$15<span class="{b}__per">/month</span></span></div>
  <p class="{b}__for">For small teams</p>
  <button class="{b}__action" type="button">Start free trial</button>
  <ul class="{b}__list" role="list"><li class="{b}__item">{svg(b, "check")}Schedule a month ahead</li><li class="{b}__item">{svg(b, "check")}Five connected accounts</li><li class="{b}__item">{svg(b, "check")}Detailed analytics</li></ul>
</article>''',
     f'''.{b} {{ box-sizing: border-box; width: 100%; max-width: 280px; padding: 12px; border-radius: 24px; {PLAIN} font-size: 14px; line-height: 1.45; box-shadow: 0 24px 40px -24px rgba(0, 0, 0, .55); }}
.{b}__art {{ position: relative; height: 132px; border-radius: 14px; background: radial-gradient(60% 80% at 18% 35%, #9fb4ff, transparent 70%), radial-gradient(55% 70% at 85% 15%, #ffc9ef, transparent 70%), radial-gradient(60% 80% at 75% 95%, #c4a3ff, transparent 70%), linear-gradient(135deg, #dbe7ff, #f7e3ff); box-shadow: inset 0 0 0 1px rgba(255, 255, 255, .5); color: #1d1b3a; }}
.{b}__plan {{ position: absolute; top: 12px; inset-inline-start: 12px; display: inline-flex; align-items: center; height: 24px; padding: 0 10px; border-radius: 999px; background: rgba(255, 255, 255, .6); font-size: 12px; font-weight: 600; }}
.{b}__price {{ position: absolute; bottom: 10px; inset-inline-start: 14px; font-size: 24px; font-weight: 600; letter-spacing: -.02em; }}
.{b}__per {{ font-size: 13px; font-weight: 500; letter-spacing: 0; }}
.{b}__for {{ margin: 14px 6px 10px; color: #e4e4e7; }}
.{b}__action {{ display: block; width: 100%; height: 44px; border: 0; border-radius: 999px; background: #fff; box-shadow: 0 0 28px -4px rgba(255, 255, 255, .4); color: #0c0c0e; font: inherit; font-weight: 600; cursor: pointer; transition: box-shadow .15s, translate .15s; }}
.{b}__action:hover {{ box-shadow: 0 0 34px -2px rgba(255, 255, 255, .55); }}
.{b}__action:active {{ translate: 0 1px; }}
.{b}__action:focus-visible {{ outline: 2px solid #fff; outline-offset: 3px; }}
.{b}__list {{ display: grid; gap: 9px; margin: 16px 6px 6px; padding: 14px 0 0; border-top: 1px solid rgba(255, 255, 255, .09); list-style: none; color: #d4d4d8; font-size: 13px; }}
.{b}__item {{ display: flex; align-items: center; gap: 10px; }}''',
     "A plan card with a holographic panel made of four gradients, no image. The plan and price are dark ink on it, and the white button only works because the card supplies the dark ground.")

# ------------------------------------------------------------------ stat tile

b = "stat-spotlight"
_add("stat", "spotlight", "Spotlight", ["dark", "glow", "sparkline", "trend"],
     f'''<article class="{b}">
  <div class="{b}__head"><h3 class="{b}__label">Today’s revenue</h3><button class="{b}__more" type="button" aria-label="More for today’s revenue"><svg class="{b}__dots" aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="currentColor"><circle cx="12" cy="5" r="1.8"/><circle cx="12" cy="12" r="1.8"/><circle cx="12" cy="19" r="1.8"/></svg></button></div>
  <div class="{b}__row"><div><p class="{b}__value">$1,380</p><p class="{b}__change"><span class="{b}__up">{svg(b, "up", 13)}<span class="{b}__sr">Up </span>16%</span> on last month</p></div>
    <svg class="{b}__spark" aria-hidden="true" viewBox="0 0 120 48"><path d="M2 42l8-6 7 3 9-12 8 5 8-9 9 6 10-17 9 8 9-5 9 6 10-13 10-6v38H2z" fill="#34d399" fill-opacity=".14"/><path d="M2 42l8-6 7 3 9-12 8 5 8-9 9 6 10-17 9 8 9-5 9 6 10-13 10-6" fill="none" stroke="#34d399" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round"/></svg></div>
</article>''',
     f'''.{b} {{ {ROOT} box-sizing: border-box; width: 100%; max-width: 300px; padding: 16px 18px 18px; border-radius: 16px; {PLATE} font-size: 14px; line-height: 1.45; box-shadow: 0 24px 40px -24px rgba(0, 0, 0, .55); }}
.{b}__head {{ display: flex; align-items: center; justify-content: space-between; gap: 8px; }}
.{b}__label {{ margin: 0; color: #d4d4d8; font-size: 13.5px; font-weight: 500; }}
.{b}__more {{ display: grid; place-items: center; width: 28px; height: 28px; margin-inline-end: -8px; padding: 0; border: 0; border-radius: 7px; background: none; color: #a1a1aa; cursor: pointer; transition: background-color .15s, color .15s; }}
.{b}__more:hover {{ background: rgba(255, 255, 255, .08); color: #fff; }}
.{b}__more:focus-visible {{ outline: 2px solid {AT}; outline-offset: 2px; }}
.{b}__row {{ display: flex; align-items: flex-end; justify-content: space-between; gap: 12px; margin-top: 14px; }}
.{b}__value {{ margin: 0; font-size: 28px; font-weight: 600; letter-spacing: -.02em; line-height: 1.1; font-variant-numeric: tabular-nums; }}
.{b}__change {{ margin: 8px 0 0; color: #a1a1aa; font-size: 13px; }}
.{b}__up {{ display: inline-flex; align-items: center; gap: 3px; color: #34d399; font-weight: 500; }}
.{b}__sr {{ position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }}
.{b}__spark {{ flex: none; width: 112px; height: 46px; }}''',
     "A figure, its change and a sparkline on one lit tile. The change has an arrow as well as green, so it doesn't rest on colour alone, and hidden text says “Up” for screen readers.")

# ------------------------------------------------------------------ menu

b = "menu-spotlight"
_opts = [("layers", "All invoices", False), ("warn", "Outstanding", True), ("clock", "Overdue", False), ("cal", "Scheduled", False), ("paid", "Paid", False)]
_add("menu", "spotlight", "Spotlight", ["dark", "radio", "icons", "glow"],
     f'''<div class="{b}" role="menu" aria-label="Show invoices" data-ug="menu">
  <div class="{b}__group" role="group" aria-label="Show">''' + "".join(
         f'<button class="{b}__item" role="menuitemradio" type="button" aria-checked="{"true" if on else "false"}" tabindex="-1">{svg(b, ic)}{t}</button>'
         for ic, t, on in _opts) + '''</div>
</div>''',
     f'''.{b} {{ {ROOT} box-sizing: border-box; width: 248px; padding: 6px; border-radius: 14px; {PLATE} box-shadow: 0 18px 30px -14px rgba(0, 0, 0, .8); }}
.{b}__group {{ display: grid; gap: 2px; }}
.{b}__item {{ display: flex; align-items: center; gap: 10px; height: 38px; padding: 0 10px; border: 0; border-radius: 8px; background: none; color: #a1a1aa; font: inherit; font-size: 14px; line-height: 1; text-align: start; white-space: nowrap; cursor: pointer; -webkit-tap-highlight-color: transparent; transition: background-color .12s, color .12s; }}
.{b}__item:hover {{ background: rgba(255, 255, 255, .06); color: #e4e4e7; }}
.{b}__item[aria-checked="true"] {{ background: linear-gradient(90deg, {mix(28)}, {mix(12)}); color: {AT}; font-weight: 500; }}
.{b}__item[aria-checked="true"]::after {{ content: ""; flex: none; box-sizing: border-box; width: 6px; height: 11px; margin-block-start: -3px; margin-inline: auto 4px; border: solid currentColor; border-width: 0 2px 2px 0; rotate: 45deg; }}
.{b}__item:focus-visible {{ outline: 2px solid {AT}; outline-offset: -2px; }}
.{b}__item[aria-disabled="true"], .{b}__item:disabled {{ color: #71717a; cursor: not-allowed; }}
.{b}__item[aria-disabled="true"]:hover {{ background: none; color: #71717a; }}''',
     "One choice out of five, each with its icon. The picked one gets a tint that fades to the right, coloured text and a tick at the end, so it never rests on colour or weight alone; menu.js keeps one checked and handles the arrow keys.")

# ------------------------------------------------------------------ side navigation

b = "sidenav-spotlight"
_rail = [("home", "Home", "/home", True), ("inbox", "Inbox", "/inbox", False), ("chart", "Reports", "/reports", False), ("chat", "Messages", "/messages", False)]
_add("sidenav", "spotlight", "Spotlight rail", ["dark", "icons", "rail", "compact"],
     f'''<nav class="{b}" aria-label="Main">
  <ul class="{b}__list" role="list">''' + "".join(
         f'<li class="{b}__item"><a class="{b}__link" href="{h}" aria-label="{t}"{" aria-current=\"page\"" if on else ""}>{svg(b, ic, 18)}</a></li>'
         for ic, t, h, on in _rail) + '''</ul>
</nav>''',
     f'''.{b} {{ {ROOT} box-sizing: border-box; width: max-content; padding: 9px; border-radius: 16px; {PLAIN} box-shadow: 0 24px 40px -24px rgba(0, 0, 0, .55); }}
.{b}__list {{ display: grid; gap: 6px; margin: 0; padding: 0; list-style: none; }}
.{b}__link {{ display: grid; place-items: center; box-sizing: border-box; width: 40px; height: 40px; border: 1px solid transparent; border-radius: 10px; color: #8f8f99; text-decoration: none; transition: background-color .15s, color .15s; }}
.{b}__link:hover {{ background: rgba(255, 255, 255, .07); color: #fff; }}
.{b}__link[aria-current="page"] {{ {SOLID} box-shadow: 0 8px 18px -6px {mix(60)}; }}
.{b}__link:focus-visible {{ outline: 2px solid {AT}; outline-offset: 2px; }}''',
     "An icon-only rail for apps with four or five sections. Each link is named with aria-label; add a tooltip with the same name for sighted users.")

# ------------------------------------------------------------------ list rows

b = "list-spotlight"
_rows = [("N", "", "Northwind Roasters", "/communities/northwind", "453 members"), ("K", f" {b}__face--two", "Kiln and Clay", "/communities/kiln", "128 members")]
_add("list", "spotlight", "Spotlight rows", ["dark", "glow", "rows", "community"],
     f'''<ul class="{b}" role="list" aria-label="Communities you follow">''' + "".join(f'''
  <li class="{b}__row"><span class="{b}__face{c}" aria-hidden="true">{a}</span>
    <div class="{b}__main"><a class="{b}__name" href="{h}">{n}</a><span class="{b}__meta">{svg(b, "users")}{m}</span></div>
    <span class="{b}__tag">{svg(b, "eye", 13)}Public</span>
    <p class="{b}__text">From quiet cafes to weekend meet-ups, for people who care about the craft.</p></li>''' for a, c, n, h, m in _rows) + '''
</ul>''',
     f'''.{b} {{ {ROOT} display: grid; gap: 10px; box-sizing: border-box; width: 100%; max-width: 560px; margin: 0; padding: 0; list-style: none; font-size: 14px; line-height: 1.45; }}
.{b}__row {{ position: relative; display: grid; grid-template-columns: 40px minmax(0, 1fr) auto; align-items: center; gap: 0 12px; padding: 14px 16px; border-radius: 14px; {PLATE} box-shadow: 0 24px 40px -24px rgba(0, 0, 0, .55); transition: filter .15s; }}
.{b}__row:hover {{ filter: brightness(1.12); }}
.{b}__face {{ display: grid; place-items: center; width: 40px; height: 40px; border-radius: 50%; background: linear-gradient(135deg, #bae6fd, #38bdf8); color: #0c0c0e; font-size: 15px; font-weight: 600; }}
.{b}__face--two {{ background: linear-gradient(135deg, #ddd6fe, #a78bfa); }}
.{b}__main {{ display: grid; gap: 1px; min-width: 0; }}
.{b}__name {{ overflow: hidden; color: inherit; font-size: 15px; font-weight: 500; text-decoration: none; text-overflow: ellipsis; white-space: nowrap; }}
.{b}__name::after {{ content: ""; position: absolute; inset: 0; border-radius: 14px; }}
.{b}__name:focus-visible {{ outline: none; }}
.{b}__name:focus-visible::after {{ outline: 2px solid {RING}; outline-offset: 2px; }}
.{b}__meta {{ display: inline-flex; align-items: center; gap: 6px; color: #a1a1aa; font-size: 13px; }}
.{b}__tag {{ {TAG} }}
.{b}__text {{ grid-column: 1 / -1; margin: 10px 0 0; color: #a1a1aa; font-size: 13.5px; }}''',
     "Each row is its own lit surface with a gap between, for short lists where every item is a destination. The name is the link, stretched over the row.", wide=True)

# ------------------------------------------------------------------ buttons

b = "btn-spotlight"
_add("button", "spotlight", "Spotlight", ["dark", "glow", "primary", "pair"],
     f'''<button class="{b}" type="button">{svg(b, "bolt")}Upgrade now</button>
<button class="{b} {b}--quiet" type="button">View report</button>''',
     f'''.{b} {{ {ROOT} display: inline-flex; align-items: center; gap: 8px; box-sizing: border-box; height: 40px; padding: 0 16px; border-radius: 10px; {SOLID} box-shadow: 0 10px 24px -8px {mix(60)}; font: inherit; font-size: 14px; font-weight: 500; line-height: 1; white-space: nowrap; cursor: pointer; transition: filter .15s, translate .15s; }}
.{b}--quiet {{ {RAISED} box-shadow: 0 10px 18px -12px rgba(0, 0, 0, .6); color: #f4f4f5; }}
.{b} + .{b} {{ margin-inline-start: 10px; }}
.{b}:hover {{ filter: brightness(1.1); }}
.{b}:active {{ translate: 0 1px; }}
.{b}:focus-visible {{ outline: 2px solid {RING}; outline-offset: 2px; }}''',
     "A lit accent button and its quiet partner. The accent fill carries dark text, so keep --_a bright when you change it.")

# ------------------------------------------------------------------ toggles

b = "toggle-spotlight"
_add("toggle", "spotlight", "Spotlight", ["dark", "glow", "switch", "settings"],
     f'''<div class="{b}"><label class="{b}__item">Slack alerts<input class="{b}__input" type="checkbox" role="switch" checked><span class="{b}__track"><span class="{b}__thumb"></span></span></label><label class="{b}__item">Weekly digest<input class="{b}__input" type="checkbox" role="switch"><span class="{b}__track"><span class="{b}__thumb"></span></span></label></div>''',
     f'''.{b} {{ {ROOT} display: grid; gap: 14px; min-width: 210px; }}
.{b}__item {{ position: relative; display: flex; align-items: center; justify-content: space-between; gap: 20px; color: var(--fg, #111318); font-size: 14px; line-height: 1.4; cursor: pointer; user-select: none; -webkit-tap-highlight-color: transparent; }}
.{b}__item:has(:disabled) {{ color: var(--muted, #666e7b); cursor: not-allowed; }}
{_switch(b, RING)}''',
     "A dark track that glows when on. The label takes the page's own text colour, so the switch can sit on any background.")

# ------------------------------------------------------------------ filter chips

b = "filter-spotlight"
_add("filter", "spotlight", "Spotlight chips", ["dark", "glow", "chips", "quick filter"],
     f'''<div class="{b}" role="radiogroup" aria-label="Show integrations">''' + "".join(
         f'<label class="{b}__chip"><input class="{b}__input" type="radio" name="{b}"{" checked" if k == 0 else ""}>{t}</label>'
         for k, t in enumerate(["All", "Enabled", "Disabled", "Tracking"])) + '</div>',
     f'''.{b} {{ {ROOT} display: flex; flex-wrap: wrap; gap: 8px; }}
.{b}__chip {{ position: relative; display: inline-flex; align-items: center; box-sizing: border-box; height: 36px; padding: 0 13px; border-radius: 9px; {RAISED} color: #b4b4bd; font-size: 13px; font-weight: 500; line-height: 1; white-space: nowrap; cursor: pointer; -webkit-tap-highlight-color: transparent; transition: color .15s; }}
.{b}__input {{ position: absolute; opacity: 0; width: 1px; height: 1px; margin: 0; pointer-events: none; }}
.{b}__chip:hover {{ color: #fff; }}
.{b}__chip:has(:checked) {{ {SOLID} box-shadow: 0 8px 20px -8px {mix(60)}; }}
.{b}__chip:has(:focus-visible) {{ outline: 2px solid {RING}; outline-offset: 2px; }}
.{b}__chip:has(:disabled) {{ opacity: .45; cursor: not-allowed; }}''',
     "Quick filters where one is always on: native radios, so the arrow keys move between them. For filters that stack, use a filter bar instead.")

# ------------------------------------------------------------------ tabs

b = "tabs-spotlight"
_tabs = [("Offers", "12 offers end this week."), ("Following", "You follow 6 communities."), ("Communities", "254 communities match your interests.")]
_add("tabs", "spotlight", "Spotlight pill", ["dark", "pill", "segmented", "lit"],
     f'''<div class="{b}" data-ug="tabs">
  <div class="{b}__list" role="tablist" aria-label="Home">''' + "".join(f'''
    <button class="{b}__tab" role="tab" type="button" aria-selected="{"true" if k == 1 else "false"}"{"" if k == 1 else ' tabindex="-1"'}>{t}</button>''' for k, (t, _) in enumerate(_tabs)) + '''
  </div>''' + "".join(f'''
  <div class="{b}__panel" role="tabpanel" tabindex="0"{"" if k == 1 else " hidden"}>{p}</div>''' for k, (_, p) in enumerate(_tabs)) + '''
</div>''',
     f'''.{b}__list {{ display: inline-flex; gap: 2px; box-sizing: border-box; max-width: 100%; padding: 5px; border-radius: 999px; {PLAIN} box-shadow: 0 24px 40px -24px rgba(0, 0, 0, .55); }}
.{b}__tab {{ box-sizing: border-box; height: 34px; padding: 0 14px; border: 1px solid transparent; border-radius: 999px; background: none; color: #a1a1aa; font: inherit; font-size: 13px; font-weight: 500; line-height: 1; white-space: nowrap; cursor: pointer; -webkit-tap-highlight-color: transparent; transition: color .15s; }}
.{b}__tab:hover {{ color: #fff; }}
.{b}__tab[aria-selected="true"] {{ background: linear-gradient(180deg, rgba(255, 255, 255, .13), rgba(255, 255, 255, .05)) padding-box, linear-gradient(180deg, rgba(255, 255, 255, .45), rgba(255, 255, 255, .1)) border-box; color: #fff; }}
.{b}__tab:focus-visible {{ outline: 2px solid #fff; outline-offset: -3px; }}
.{b}__tab:disabled, .{b}__tab[aria-disabled="true"] {{ opacity: .45; cursor: not-allowed; }}
.{b}__panel {{ padding: 14px 4px 0; color: var(--fg, #111318); font-size: 14px; line-height: 20px; }}
.{b}__panel:focus-visible {{ outline: 2px solid {RING}; outline-offset: 2px; border-radius: 6px; }}''',
     "Tabs in a dark pill; the chosen one is a raised, lit pill, with no accent colour. Good for two to four short names; tabs.js links the panels and adds the arrow keys.")

# ------------------------------------------------------------------ text input

b = "input-spotlight"
_add("input", "spotlight", "Spotlight search", ["dark", "search", "inset", "shortcut"],
     f'''<label class="{b}"><span class="{b}__label">Search</span><span class="{b}__box">{svg(b, "search")}<input class="{b}__field" type="search" placeholder="Integrations" autocomplete="off"><kbd class="{b}__key" aria-hidden="true">/</kbd></span></label>''',
     f'''.{b} {{ display: grid; gap: 6px; box-sizing: border-box; width: 260px; max-width: 100%; }}
.{b}__label {{ color: var(--fg, #111318); font-size: 13px; font-weight: 500; }}
.{b}__box {{ display: flex; align-items: center; gap: 8px; box-sizing: border-box; height: 40px; padding: 0 10px 0 12px; border: 1px solid transparent; border-radius: 10px; background: linear-gradient(180deg, {S0}, {S1}) padding-box, linear-gradient(180deg, rgba(255, 255, 255, .1), rgba(255, 255, 255, .3)) border-box; box-shadow: inset 0 2px 6px rgba(0, 0, 0, .5); color: #a1a1aa; transition: color .15s; }}
.{b}__field {{ flex: 1; min-width: 0; height: 100%; padding: 0; border: 0; outline: 0; background: none; color: #f4f4f5; font: inherit; font-size: 14px; }}
.{b}__field::placeholder {{ color: #8f8f99; opacity: 1; }}
.{b}__field::-webkit-search-cancel-button {{ display: none; }}
.{b}__box:has(:focus-visible) {{ outline: 2px solid {RING}; outline-offset: 2px; color: #f4f4f5; }}
.{b}__box:has(:disabled) {{ opacity: .5; }}
.{b}__key {{ display: grid; place-items: center; box-sizing: border-box; min-width: 20px; height: 20px; padding: 0 5px; border: 1px solid rgba(255, 255, 255, .12); border-radius: 5px; background: rgba(255, 255, 255, .06); color: #a1a1aa; font: 500 11px ui-monospace, SFMono-Regular, Menlo, monospace; }}''',
     "A search field pressed into the surface: its edge is lit from below, the opposite of a raised button. The / hint is decoration; wire the shortcut yourself.")

# ------------------------------------------------------------------ badges

b = "badge-spotlight"
_add("badge", "spotlight", "Spotlight", ["dark", "pill", "lit", "status"],
     f'''<span class="{b}">Popular</span>
<span class="{b} {b}--accent">New</span>
<span class="{b}"><span class="{b}__dot" aria-hidden="true"></span>This month</span>''',
     f'''.{b} {{ {ROOT} {TAG} }}
.{b}--accent {{ background: linear-gradient(180deg, {mix(24, S1)}, {mix(14, S1)}) padding-box, linear-gradient(180deg, {mix(70)}, {mix(18)}) border-box; color: {AT}; }}
.{b}__dot {{ width: 6px; height: 6px; border-radius: 50%; background: #34d399; box-shadow: 0 0 8px #34d399; }}''',
     "Dark pills with a lit top edge. The accent version is a tint, never a solid fill, so it doesn't compete with a button.")

# ------------------------------------------------------------------ meter

b = "meter-spotlight"
_add("meter", "spotlight", "Spotlight", ["dark", "glow", "progress", "inline"],
     f'''<div class="{b}"><span class="{b}__count" aria-hidden="true">{svg(b, "done")}2/10</span><div class="{b}__bar" role="progressbar" aria-label="Tasks done" aria-valuemin="0" aria-valuemax="10" aria-valuenow="2" aria-valuetext="2 of 10 tasks" style="--_v: 20"><span class="{b}__fill"></span></div><span class="{b}__pct" aria-hidden="true">20%</span></div>''',
     f'''.{b} {{ {ROOT} display: flex; align-items: center; gap: 14px; box-sizing: border-box; width: 280px; max-width: 100%; padding: 12px 14px; border-radius: 12px; {PLATE} font-size: 13px; line-height: 1; font-variant-numeric: tabular-nums; box-shadow: 0 24px 40px -24px rgba(0, 0, 0, .55); }}
.{b}__count {{ display: inline-flex; align-items: center; gap: 6px; color: #a1a1aa; }}
.{b}__bar {{ flex: 1; min-width: 60px; height: 6px; overflow: hidden; border-radius: 3px; background: rgba(255, 255, 255, .13); }}
.{b}__fill {{ display: block; width: calc(var(--_v, 0) * 1%); height: 100%; border-radius: inherit; background: linear-gradient(90deg, var(--_a), {mix(70, '#fff')}); transition: width .3s; }}
.{b}__pct {{ color: #d4d4d8; }}''',
     "Count, bar and percent on one line. Set --_v to the percent; the count and percent are hidden from screen readers because the meter already says them.")

# ------------------------------------------------------------------ tooltip

b = "tip-spotlight"
_add("tooltip", "spotlight", "Spotlight readout", ["dark", "glow", "chart", "value"],
     f'''<span class="{b}">
  <button class="{b}__trigger" type="button"><span class="{b}__dot" aria-hidden="true"></span>24 Nov</button>
  <span class="{b}__bubble" data-ug="tip" role="tooltip"><span class="{b}__key">Balance</span><span class="{b}__value">$87,543.90</span></span>
</span>''',
     f'''.{b} {{ {ROOT} position: relative; display: inline-flex; }}
.{b}__trigger {{ display: inline-flex; align-items: center; gap: 8px; box-sizing: border-box; height: 36px; padding: 0 14px 0 12px; border-radius: 999px; {RAISED} color: #f4f4f5; font: inherit; font-size: 13px; font-weight: 500; line-height: 1; white-space: nowrap; cursor: pointer; }}
.{b}__dot {{ width: 8px; height: 8px; border-radius: 50%; background: var(--_a); box-shadow: 0 0 0 3px {mix(30)}, 0 0 12px {mix(70)}; }}
.{b}__trigger:focus-visible {{ outline: 2px solid {RING}; outline-offset: 2px; }}
.{b}__trigger:disabled {{ opacity: .45; cursor: not-allowed; }}
.{b}__bubble {{ position: absolute; bottom: calc(100% + 10px); left: 50%; z-index: 2; display: grid; gap: 1px; width: max-content; max-width: 220px; padding: 8px 12px; border-radius: 10px; {PLATE} box-shadow: 0 18px 30px -14px rgba(0, 0, 0, .8); font-size: 12px; line-height: 1.4; text-align: start; translate: -50% 4px; opacity: 0; visibility: hidden; transition: opacity .15s, visibility .15s, translate .15s; }}
.{b}:hover .{b}__bubble, .{b}:focus-within .{b}__bubble {{ translate: -50% 0; opacity: 1; visibility: visible; }}
.{b}__bubble::before {{ content: ""; position: absolute; inset: -14px; z-index: -1; }}
.{b}__key {{ color: #a1a1aa; font-size: 11px; }}
.{b}__value {{ font-size: 14px; font-weight: 600; font-variant-numeric: tabular-nums; }}
@media (prefers-reduced-motion: reduce) {{ .{b}__bubble {{ translate: -50% 0; transition: opacity .15s, visibility .15s; }} }}''',
     "A two-line readout for a point on a chart: a small name over the figure. It shows on hover and on focus; tooltip.js adds Esc and links it to the trigger.")
