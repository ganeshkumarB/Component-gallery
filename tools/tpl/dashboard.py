"""Dashboard: the first empty day, then figures you can narrow, open and trust."""
from .kit import btn, empty, events, grid, keyed, note, part, toasts

VISITS = [  # today's round, in the order it is driven; x and y are percentages of the map
    dict(key="halcyon", name="Halcyon Health", tag="1", addr="2 Gate Road", status="Done 08:50", kind="done", x=22, y=34),
    dict(key="northwind", name="Northwind Traders", tag="2", addr="4 Dock Street", status="Done 10:05", kind="done", x=17, y=66),
    dict(key="bluebird", name="Bluebird Studio", tag="3", addr="Market Square", status="On site now", kind="now", x=46, y=52),
    dict(key="juniper", name="Juniper Foods", tag="4", addr="21 Garden Row", status="Due 14:30", kind="due", x=69, y=24),
    dict(key="meridian", name="Meridian Labs", tag="5", addr="8 Mill Lane", status="Due 16:00", kind="due", x=80, y=70),
]


def body(look, layout, app):
    pick = look("segmented", "classic", (), legend="Dates", checked="week", options=[dict(value="week", label="7 days"), dict(value="month", label="30 days"), dict(value="quarter", label="12 weeks")])
    stat = lambda **m: look("stat", "outline", ("delta",) if "loading" not in m and "error" not in m and "empty" not in m else (), uid="s-{{id}}", label="{{label}}", foot_on=False, **m)
    good, bad = (stat(value="{{value}}", trend="up", better=b, change_up="{{change}}", period="{{period}}") for b in ("up", "down"))
    # the arrow follows the direction; the colour, whether that direction is good
    stats = [part("stat-up-good", keyed(good)), part("stat-up-bad", keyed(bad)),
             part("stat-down-good", keyed(stat(value="{{value}}", trend="down", better="down", change_down="{{change}}", period="{{period}}"))),
             part("stat-down-bad", keyed(stat(value="{{value}}", trend="down", better="up", change_down="{{change}}", period="{{period}}"))),
             part("stat-loading", keyed(stat(loading=True))), part("stat-empty", keyed(stat(empty=True, empty_text="{{help}}"))),
             part("stat-error", keyed(stat(error=True, error_text="Couldn't load. The rest of the page is up to date.")).replace('type="button"', 'type="button" data-act="retry-figure"'))]
    table, row = grid(look, "Visits", ["Visit", "Customer", "Status", "Crew", "Time"], ['<strong class="tpl-id">{{id}}</strong>', "{{name}}", "<span data-status></span>", '<span data-crew>{{crew}}</span>', "{{time}}"])
    crew = '<span class="tpl-crew"><label class="tpl-sr" for="crew-{{id}}">Crew for {{name}}</label><select class="tpl-pick tpl-pick--ask" data-assign id="crew-{{id}}"><option value="">Choose a crew</option><option>Marcus Lee</option><option>Aiko Tanaka</option><option>Sam Ortiz</option></select></span>'
    tags = [part(f"tag-{k}", look("badge", "soft", (), tone=t, labels={t: w})) for k, t, w in (("done", "success", "Done"), ("now", "info", "On site"), ("late", "danger", "Late"), ("due", "neutral", "Planned"), ("open", "warning", "No crew"))]
    feed, moves = events(look, create="{actor} added a visit", said=dict(type="comment", text="{{text}}"), changed=dict(type="change", field="{{field}}", old="{{old}}", new="{{new}}"), made=dict(type="create"))
    if layout == "map":
        visits = look("mappins", "numbered", (), title="Aiko's round", title_on=False, map_label="Map of Aiko's round", list_label="Aiko's round, in order", places=VISITS,
                      words=dict(done="done", now="on site", due="due"), off=["due"], base="#visit-", go="Open visit").replace('href="#visit-', 'data-map href="#visit-')
        sky = look("weather", "week", (), place="Port Linden", units_on=False, temp=9, high=11, low=6, updated_iso="2026-03-17T09:40+01:00", days=[
            ["Wed", "2026-03-18", "rain", "Light rain", 60, 6, 11], ["Thu", "2026-03-19", "partly", "Sunny spells", 10, 5, 13],
            ["Fri", "2026-03-20", "sun", "Sunny", 0, 6, 15], ["Sat", "2026-03-21", "storm", "Storms", 80, 8, 12], ["Sun", "2026-03-22", "cloud", "Cloudy", 20, 5, 10]])
        side = f'<section aria-labelledby="d-round"><h2 class="tpl-h2" id="d-round">Aiko\'s round</h2>{visits}</section>'
        last = f'<section aria-labelledby="d-sky"><h2 class="tpl-h2" id="d-sky">Weather</h2>{sky}</section>'
    else:
        side, last = f'<div class="tpl-feed">{feed}</div>', ""
    chart = f"""<section class="tpl-chartbox" aria-labelledby="d-chart" data-states="chart"><header class="tpl-chartbox__head"><div><h2 class="tpl-h2" id="d-chart">Visits</h2><p class="tpl-sub" data-total></p></div><span data-when="ready">{btn(look, "Show as table", "table", "ghost", size="s", attrs='aria-pressed="false"')}</span></header>
      <div data-when="ready"><div class="tpl-chart" data-chart role="group" aria-labelledby="d-chart"></div><div class="tpl-tip" data-tip hidden></div><div data-numbers hidden></div></div>
      <div data-when="loading"><div class="tpl-chart tpl-chart--wait" aria-hidden="true"></div></div>
      <div data-when="error" class="tpl-empty">{empty(look, "error", "Couldn’t load visits", "The other figures are up to date.", "Try again", "retry-chart")}</div></section>"""
    first = f"""<div class="tpl-empty tpl-first">{empty(look, "first", "Your first day starts here", "Add a visit and give it to a crew. Figures appear as soon as one is done.", "Add your first visit", "start")}</div>"""
    # with a map, two columns that each keep their own height; else the table runs under both
    cols = (f"<div class=\"tpl-col\">{chart}", f"</div><div class=\"tpl-col\">{side}{last}</div>") if layout == "map" else (f"<div>{chart}</div>{side}", "")
    page = f"""<main class="tpl-main" id="main" tabindex="-1" data-layout="{layout}"><div class="tpl-wrap tpl-dash">
  <section data-view="home"><header class="tpl-head"><div><h1 class="tpl-title" data-title>Today</h1><p class="tpl-sub" data-when-is>Tuesday 17 March</p></div><div data-range>{pick}</div></header>
    {note(look, "stale", "warning", "These figures are from 06:00. New ones haven't arrived.", "Refresh", "refresh")}
    <div data-states="page"><div data-when="ready"><div class="tpl-figures" data-figures></div>
      <div class="tpl-cols">{cols[0]}<section aria-labelledby="d-attn"><h2 class="tpl-h2" id="d-attn">Needs attention</h2><div data-states="attn"><div data-when="some">{table.replace("data-rows", "data-attn")}</div><div data-when="clear" class="tpl-clear">{empty(look, "done", "All set", "Every visit today has a crew and is on time.")}</div></div></section>{cols[1]}</div></div>
      <div data-when="first">{first}</div></div></section>
  <section data-view="day" hidden><a class="tpl-crumb" href="#home"><span aria-hidden="true">←</span> Dashboard</a><header class="tpl-head"><div><h1 class="tpl-title" data-day></h1><p class="tpl-sub" data-daysum></p></div></header>
    {table.replace("data-rows", "data-visits")}</section>
</div></main>"""
    return "\n".join([app(look, "dashboard.html", page), toasts(look), part("row", keyed(row)), part("assign", crew), moves, *stats, *tags])


MODULE = dict(
    id="dashboard", name="Dashboard", group="Work", blurb="From an empty first day to figures you can narrow, open and trust.",
    layouts=[("chart", "Overview"), ("map", "With a map")],
    steps=[("first", "The first day"), ("today", "A working day"), ("range", "Change the dates"), ("point", "Point at a bar"), ("day", "Open that day"), ("assign", "Give a visit a crew")],
    states=[("part", "One part didn't load"), ("stale", "Old figures"), ("clear", "Nothing needs you"), ("loading", "Loading")],
    home="today", body=body)
