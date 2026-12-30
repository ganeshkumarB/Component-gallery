"""Map pins, covered end to end: one anatomy (a named box for the map holding a stand-in drawing, a pin per place and
one place card; then the same places as a list), six looks, every state and the edge cases of putting places on a map.
Rendered by render() here and, in the browser, by src/assets/js/render-mappins.js (a line-for-line port;
tools/check.py compares the two).

This is not a map engine. The ground is a small invented drawing that stands in for your own map: no tiles, no
coordinates, no real streets. What you take is what sits on top of it: pins, clusters, the card and the list.

Anatomy:  <section class="pin-{look}" aria-labelledby="{uid}-title" [lang] [dir] data-ug="mappins">
            [<h3 __title id>Pick-up points</h3>]   (left out: the section takes aria-label)
            [<form __find action method="get"> <label __field> <span __label></span> <input __input type="search" name="near"> </label> <button __button></button> </form>]
            <div __body [aria-busy]>
              <div __plan role="group" aria-label="Map of pick-up points" [data-open style="--_x: 46%; --_y: 54%"]>
                <!-- the drawing stands in for your map -->
                <svg __ground aria-hidden viewBox="0 0 100 100" preserveAspectRatio="none"> … </svg>
                [<span __axis __axis--x aria-hidden> A … F </span> <span __axis __axis--y aria-hidden> 1 … 4 </span>]
                <a __pin [__pin--off] href="#{uid}-market" data-place="market" style="--_x: 46%; --_y: 54%" aria-label="Old Market, open" [aria-current="true" data-open]> <span __face aria-hidden></span> </a> …
                <a __pin __pin--many href="#{uid}-market" data-places="market mill" data-title="2 places near Old Market" data-names="Old Market, Mill Lane" …> <span __face aria-hidden>2</span> </a> …
                <div __card id="{uid}-card" role="group" aria-labelledby="{uid}-card-name" data-side="top" data-go data-see hidden>
                  <p __cname id></p> <p __caddr></p> <p __state></p> <a __go href></a> <button __close type="button" aria-label="Close"></button> </div>
              </div>
              <div __side [role="region" aria-label tabindex="0"]> <ul __list role="list">
                <li __place id="{uid}-market" data-place="market" [aria-current="true"]> [<span __key aria-hidden>3</span>]
                  <div __text> <a __name href="/places/market">Old Market</a> <p __line> <span __addr></span> <span __state [__state--off]>Open until 18:00</span> </p> </div>
                  [<button __show type="button" aria-label="Show Old Market on the map" hidden></button>] </li> … </ul> </div>
            </div>
            <p __status role="status"></p>
          </section>
The markup alone is honest: every pin is a link to its own entry in the list, the entry is marked with :target, and
the card is hidden. mappins.js turns each pin into a <button> with aria-expanded, fills the one card from the list,
keeps it inside the map, shows the Show on map buttons, and fires ug:select and ug:cluster. A pin's place is two
percentages from the left and the top of the map: geography doesn't mirror, so the inset below is physical on purpose
and the same in right-to-left pages. Every place, address and price here is invented.
"""
import html as _h
import re as _re

SVG = '<svg{c} aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICONS = {"alert": '<circle cx="12" cy="12" r="9"/><path d="M12 8v4.5M12 16h.01"/>',
         "close": '<path d="M6 6l12 12M18 6 6 18"/>',
         "show": '<circle cx="12" cy="12" r="6"/><path d="M12 2.5V6M12 18v3.5M2.5 12H6M18 12h3.5"/>'}


def icon(name, cls="", size=18):
    return SVG.replace("{c}", f' class="{cls}"' if cls else "").replace("{s}", str(size)).replace("{p}", ICONS[name])


# ------------------------------------------------------------------ the ground: invented plans on a 100 by 100 field, so a
# drawing's units are the pins' percentages and a street corner stays under its pin at any size. [part, path data]
ART = {
    "streets": [["water", "M-2 84H8C20 88 32 90 42 102H-2z"], ["park", "M50 33L64 31L60 51L49 49z"],
                ["lane", "M-2 48L22 50L46 54M8-2L2 34M48-2L46 54M27 30L46 54M84-2L88 22M68 26L60 56M58 84L102 92M17 70L58 84M70 58L64 87M76 43L102 40M30 63L36 77"],
                ["road", "M-2 34L27 30L68 26L102 18M-2 64L17 70L46 54L84 60L102 66M34-2L27 30L17 70L12 102M60-2L68 26L84 60L92 102M46 54L58 84L62 102"]],
    "coast": [["water", "M-2-2H46C40 10 22 8 14 24C8 36 10 48-2 56zM102 78C92 80 84 92 70 94C66 97 66 100 66 102H102z"], ["park", "M52 34C60 30 70 34 72 44S58 54 53 48z"],
              ["lane", "M-2 88C14 84 24 90 34 102M17 70C26 78 42 82 58 84M34 27C36 40 40 48 46 54M68 26C78 36 80 48 84 60M74-2C76 8 72 18 68 26M88 32C92 20 94 10 94-2M58 84C68 78 78 72 84 60"],
              ["road", "M-2 72L17 70C24 56 18 42 27 30S50 18 54-2M17 70C30 62 40 56 46 54S72 64 84 60L102 52M27 30C42 34 54 24 68 26S92 34 102 30M46 54C50 66 52 76 58 84L60 102"]],
    "rings": [["park", "M46 42A12 12 0 1 1 45.9 42z"], ["lane", "M46 34A20 20 0 1 1 45.9 34zM46 16A38 38 0 1 1 45.9 16zM46-4A58 58 0 1 1 45.9-4z"],
              ["road", "M3 0L27 30L46 54L58 84L65 102M-2 80L17 70L46 54L68 26L90-2M46 54L84 60L102 63M46 54L44-2M46 54L30 102M46 54L-2 48"]],
    "blocks": [["park", "M52.4 27.5L68 26L70.6 51.6L55 53.1z"],
               ["lane", "M-2 12L102 2M-2 33L102 23M-2 46L102 36M-2 59L102 49M-2 71L102 61M-2 90L102 80M10-2L20 102M24-2L34 102M32-2L42 102M41-2L51 102M50-2L60 102M58-2L68 102M65-2L75 102M78-2L88 102M90-2L100 102"],
               ["road", "M-2 98L36 41L66-2M-2 71L102 61M65-2L75 102"]],
    "river": [["water", "M-2 38C20 46 30 38 40 42S66 42 74 44S90 38 102 34V41C90 45 84 50 74 51S52 48 40 49S20 53-2 45z"],
              ["lane", "M-2 12L102 8M46-2L48 28M86-2L88 23M6 27L10 72M36 60L42 102M58 84L102 82M17 70L58 84M70 57L74 83M-2 88L20 91"],
              ["road", "M-2 26L27 30L68 26L102 22M-2 74L17 70L46 54L84 60L102 58M27 30L46 54L58 84L64 102M68 26L84 60L88 102M27 30L20-2M68 26L64-2M17 70L22 102"]],
    "survey": [["lane", "M62 34C70 28 80 34 78 44S64 54 58 46S56 38 62 34zM58 26C72 16 90 26 88 44S66 66 52 54S46 34 58 26zM52 16C72 2 100 14 98 46S64 82 42 62S38 26 52 16zM18 66C26 60 34 68 30 78S14 86 12 78S12 70 18 66zM14 56C30 46 46 62 40 82S8 100 2 82S4 62 14 56z"],
               ["road", "M16.67 0V100M33.33 0V100M50 0V100M66.67 0V100M83.33 0V100M0 25H100M0 50H100M0 75H100"]],
    "isles": [["water", "M-2-2H102V102H-2z"], ["land", "M30 14C44 6 58 12 62 24S74 34 72 48S60 64 52 76S34 92 26 84S30 62 22 52S18 22 30 14zM82 58C90 54 98 62 95 72S82 84 77 76S76 62 82 58zM10 66C15 64 18 70 15 76S6 80 5 74S6 68 10 66z"],
              ["lane", "M34 26C44 32 52 40 50 54S40 70 34 78M50 54L66 42M34 26L56 20"]],
}

# ------------------------------------------------------------------ looks (the skin over the anatomy)
# face: what a pin shows. drop, dot, pole and cross are drawn in CSS and hold no text; label holds the place's tag (a
#   short name or a price); number holds its place in the list, and the list carries the same number (a cluster there
#   says "3 places", so its number is never read as a place's own).
# art: the stand-in ground. ol: the list is an ordered one. grid: letters and numbers along the map's edges, and each
#   entry in the list carries its square (B3).
# root: the look's variables and surface: --_w width, --_h the map's height (--_hn in a narrow container), --_rise and
#   --_fall the room a card leaves above and under the point, --_pick / --_pickh a pin's fill, --_halo the opaque edge
#   around it, --_land / --_road / --_lane / --_park / --_water the ground, --_sheet an opaque surface over the ground.
# rules: its own CSS, {c} = the look.
MONO = "font-family: ui-monospace, SFMono-Regular, Menlo, monospace;"
CENTRE = "translate: -50% -50%;"
FACE = {
    # a teardrop: a square with three round corners, turned so the fourth is the tip
    "drop": [".{c}__pin { height: 44px; translate: -50% -100%; } .{c}__face { position: absolute; inset: auto auto 6px calc(50% - 14px); box-sizing: border-box; width: 28px; height: 28px; border: 2px solid var(--_halo); border-radius: 50% 50% 0 50%; background: var(--_pick); rotate: 45deg; }",
             '.{c}__face::after { content: ""; position: absolute; inset: 8px; border-radius: 50%; background: var(--_halo); }',
             ".{c}__pin--off .{c}__face { border: 3px solid var(--_pick); background: var(--_halo); }"],
    # a pill whose tail is on the point: it slides along the tail near the map's sides, so it never leaves the map
    "label": [".{c}__pin { display: flex; align-items: flex-end; box-sizing: border-box; width: max-content; min-width: var(--_hit); height: 44px; padding-block-end: 7px; translate: calc(-1 * var(--_x)) -100%; }",
              '.{c}__pin::after { content: ""; position: absolute; inset: auto auto 3px calc(var(--_x) - 5px); z-index: -1; box-sizing: border-box; width: 10px; height: 10px; border: 1.5px solid var(--_edge); background: var(--_sheet); rotate: 45deg; }',
              ".{c}__face { box-sizing: border-box; max-width: 150px; height: 30px; padding: 0 11px; overflow: hidden; border: 1.5px solid var(--_edge); border-radius: 999px; background: var(--_sheet); color: var(--_fg); font-size: 13px; font-weight: 600; line-height: 27px; text-overflow: ellipsis; white-space: nowrap; font-variant-numeric: tabular-nums; }",
              '.{c}__face::before { content: ""; display: inline-block; box-sizing: border-box; width: 8px; height: 8px; margin-inline-end: 6px; border: 2px solid var(--_dot, var(--_pick)); border-radius: 50%; background: var(--_dot, var(--_pick)); } .{c}__pin--off .{c}__face::before { background: transparent; }',
              '.{c}__pin[data-open] { --_dot: var(--_onsel); } .{c}__pin[data-open] .{c}__face, .{c}__pin[data-open]::after { border-color: var(--_sel); background: var(--_sel); box-shadow: none; color: var(--_onsel); }',
              ".{c}__pin:hover .{c}__face { translate: none; border-color: var(--_fg); } .{c}__pin:hover::after { border-color: var(--_fg); }"],
    "dot": [".{c}__pin { height: var(--_hit); " + CENTRE + " } .{c}__face { position: absolute; inset: calc(50% - 8px) auto auto calc(50% - 8px); box-sizing: border-box; width: 16px; height: 16px; border: 2px solid var(--_halo); border-radius: 50%; background: var(--_pick); }",
            ".{c}__pin--off .{c}__face { border: 3px solid var(--_pick); background: var(--_halo); }"],
    "number": [".{c}__pin { --_mpad: 0 12px; height: var(--_hit); " + CENTRE + " } .{c}__face, .{c}__key { box-sizing: border-box; display: grid; place-items: center; width: 26px; height: 26px; border: 2px solid var(--_halo); border-radius: 8px; background: var(--_pick); color: var(--_halo); font-size: 13px; font-weight: 700; line-height: 1; font-variant-numeric: tabular-nums; }",
               ".{c}__face { position: absolute; inset: calc(50% - 13px) auto auto calc(50% - 13px); } .{c}__pin--off .{c}__face, .{c}__place:has(.{c}__state--off) .{c}__key { border-color: var(--_pick); background: var(--_halo); color: var(--_pick); }"],
    # a round head on a stem that stands on the point
    "pole": [".{c}__pin { height: 44px; translate: -50% -100%; } .{c}__face { position: absolute; inset: auto auto 20px calc(50% - 9px); box-sizing: border-box; width: 18px; height: 18px; border: 2px solid var(--_halo); border-radius: 50%; background: var(--_pick); }",
             '.{c}__pin::after { content: ""; position: absolute; inset: auto auto 0 calc(50% - 2px); z-index: -1; box-sizing: border-box; width: 4px; height: 24px; border: solid var(--_halo); border-width: 0 1px; background: var(--_pick); }',
             ".{c}__pin--off .{c}__face { border: 3px solid var(--_pick); background: var(--_halo); } .{c}__pin:hover .{c}__face { translate: none; }"],
    # a surveyor's mark: a square on two hairlines, which run the whole map while the place is open
    "cross": [".{c}__pin { height: var(--_hit); " + CENTRE + " } .{c}__face { position: absolute; inset: calc(50% - 7px) auto auto calc(50% - 7px); box-sizing: border-box; width: 14px; height: 14px; border: 2px solid var(--_halo); background: var(--_pick); }",
              '.{c}__pin::before, .{c}__pin::after { content: ""; position: absolute; z-index: -1; inset: calc(50% - 14px) auto auto calc(50% - 1px); width: 2px; height: 28px; background: var(--_pick); } .{c}__pin::after { rotate: 90deg; }',
              ".{c}__pin--off .{c}__face { border: 3px solid var(--_pick); background: var(--_halo); }",
              '.{c}__plan[data-open]::before, .{c}__plan[data-open]::after { content: ""; position: absolute; grid-area: 1 / 1 / 2 / 2; inset: 0 auto 0 calc(var(--_x) - .5px); width: 1px; background: var(--_fg); } .{c}__plan[data-open]::after { inset: calc(var(--_y) - .5px) 0 auto 0; width: auto; height: 1px; }'],
}
# the ground as thin lines on a plain field, in place of light streets between blocks
LINES = "--_land: var(--bg-2, #f4f5f7); --_road: color-mix(in srgb, var(--fg, #111318) 24%, var(--bg-2, #f4f5f7)); --_lane: color-mix(in srgb, var(--fg, #111318) 13%, var(--bg-2, #f4f5f7)); --_rw: 1.5px; --_lw: 1px; "
LOOKS = [
    dict(id="drop", name="Drop pins", family="Classic", face="drop", art="streets",
         root="--_w: 520px; --_rise: 50px; --_fall: 10px;", rules=[],
         note="The reference: teardrop pins on light streets, a small card that opens at the pin, and the places in two columns between hairlines. A closed place is a hollow pin, and its status is a word in the list and the card."),
    dict(id="label", name="Name labels", family="Pill", face="label", art="coast",
         root=("--_w: 520px; --_h: 356px; --_rise: 50px; --_fall: 10px; --_mr: 14px; --_row: var(--bg, #ffffff); --_rule: transparent; "
               "padding: 8px; border-radius: 22px; background: var(--bg-2, #f4f5f7);"),
         rules=[".{c}__title { padding: 10px 10px 0; } .{c}__list { gap: 8px; } .{c}__place { padding: 4px 6px 10px; padding-inline-start: 14px; border: 0; border-radius: 14px; background: var(--_row); } .{c}__empty { padding: 20px 12px; } .{c}__side[tabindex] { border-radius: 14px; }",
                ".{c}__go { justify-content: center; margin-block: 6px 4px; padding: 0 14px; border-radius: 999px; background: var(--_pick); color: var(--_onpick); text-decoration: none; } .{c}__go:hover { background: var(--_pickh); }",
                "@media (forced-colors: active) { .{c}, .{c}__place { border: 1px solid CanvasText; } .{c}__go { border: 1px solid ButtonText; background: Canvas; } }"],
         note="Every pin says its place: a pill with a short name and a tail on the point, so the map reads without opening anything. Near the map's sides the pill slides along its tail and stays inside. The map and the list tiles share one soft tray. The same pill takes a price."),
    dict(id="dots", name="Quiet dots", family="Minimal", face="dot", art="rings",
         root="--_w: 640px; --_h: 280px; --_hn: 220px; --_rise: 16px; --_fall: 16px; --_rule: transparent; --_mr: 0px; --_pick: var(--fg, #111318); --_pickh: var(--accent, #2f62e8); " + LINES,
         rules=[".{c}__place { padding-block: 2px 6px; } .{c}__state { padding: 0; border-radius: 0; background: none; color: var(--_mut); font-size: 13px; font-weight: 400; }",
                # the card is a bar along one side of the map: the side the open place is not on
                "@container (min-width: 420px) { .{c}__card:not([data-side=\"under\"]) { inset: 10px 10px auto; grid-template-columns: minmax(0, 1fr) auto; align-items: center; column-gap: 16px; width: auto; padding-block: 8px; padding-inline-end: 54px; } .{c}__card[data-side=\"bottom\"] { inset: auto 10px 10px; } "
                ".{c}__card:not([data-side=\"under\"]) .{c}__go { grid-area: 1 / 2 / span 3 / auto; } .{c}__cname, .{c}__caddr, .{c}__card > .{c}__state { grid-column: 1; } }",
                "@container (min-width: 580px) { .{c}__list { grid-template-columns: repeat(3, minmax(0, 1fr)); } }"],
         note="A wide, thin-lined map with small ink dots and nothing else on it. The open place gets a ring, and its card is a bar along the far side of the map, so it never covers the dot. The list has no rules at all. For a map that supports a page instead of leading it."),
    dict(id="numbered", name="Numbered list", family="Ledger", face="number", art="blocks", ol=True,
         root="--_w: 600px; --_h: 300px; --_rise: 22px; --_fall: 22px; --_pick: var(--fg, #111318); --_pickh: var(--fg-hover, #2a2d36); --_pin-on: var(--accent, #2f62e8);",
         rules=['.{c}__pin[data-open], .{c}__place[aria-current="true"] { --_pick: var(--_pin-on); } .{c}__key { flex: none; border-color: var(--_pick); }',
                ".{c}__place { gap: 10px; padding-inline-start: 10px; } .{c}__line { flex-direction: column; }",
                # with room, the map stands beside the list it numbers
                "@container (min-width: 460px) { .{c}__body { grid-template-columns: minmax(0, 1.15fr) minmax(0, 1fr); align-items: start; gap: 20px; } .{c}__ground, .{c}__fail { height: 480px; } .{c}__list { grid-template-columns: minmax(0, 1fr); } .{c}__side[tabindex] { max-height: 480px; } }"],
         note="Each marker carries its number and the ordered list beside the map carries the same one, so the two are read together at a glance. The map stands tall next to the list and drops above it when there is no room. For a short set of places worth comparing."),
    dict(id="night", name="Night map", family="Dark", face="pole", art="river",
         root=("--_w: 520px; --_rise: 46px; --_fall: 10px; --_mr: 0px; --_bg: #15171c; --_fg: #f4f5f7; --_mut: #b6bbc6; --_rule: #353a45; --_edge: #8d93a0; --_ring: #ffffff; --_link: #ffc53d; --_pick: #ffc53d; --_pickh: #ffd97a; --_onpick: #15171c; "
               "--_halo: #15171c; --_many: #f4f5f7; --_sheet: #262a33; --_land: #1b1e25; --_road: #474d5a; --_lane: #30353f; --_park: #232731; --_water: #0f1115; --_rw: 2px; --_lw: 1px; "
               "border: 1px solid transparent; border-radius: 20px; background: var(--_bg); overflow: clip;"),
         rules=[".{c} { gap: 0; } .{c}__title { order: 1; padding: 18px 20px 0; } .{c}__body { display: contents; } .{c}__plan { order: 0; } .{c}__side { order: 2; padding: 8px 20px 14px; } .{c}__empty { padding: 8px 0; }",
                ".{c}__plan > .{c}__card { border: 1px solid #474d5a; } @container (max-width: 419.98px) { .{c}__card { margin-inline: 12px; } }",
                "@media (forced-colors: active) { .{c} { border-color: CanvasText; } }"],
         note="Its own dark surface with fixed light inks, so it reads the same on a light or a dark page: the map runs to the panel's edges, streets are fine lines, and amber heads stand on stems at each point. For media, events and dashboards that are already dark."),
    dict(id="grid", name="Grid reference", family="Mono", face="cross", art="survey", grid=True,
         root=("--_w: 560px; --_rise: 22px; --_fall: 22px; --_mr: 0px; --_pick: var(--fg, #111318); --_pickh: var(--accent, #2f62e8); " + LINES + MONO),
         rules=[".{c}__ground { border: 1px solid var(--_edge); box-sizing: border-box; } .{c}__title { font-size: 14px; letter-spacing: .04em; text-transform: uppercase; } .{c}__name { font-size: 14px; } .{c}__card { border-radius: 0; } .{c}__state { padding: 0; border-radius: 0; background: none; color: var(--_mut); font-size: 13px; font-weight: 400; }",
                ".{c}__axis { position: absolute; grid-area: 1 / 1 / 2 / 2; inset: 4px 0 auto; display: grid; grid-auto-flow: column; grid-auto-columns: 1fr; justify-items: center; direction: ltr; color: var(--_mut); font-size: 11px; line-height: 14px; } .{c}__axis--y { inset: 0 auto 0 5px; grid-auto-flow: row; grid-auto-rows: 1fr; align-items: center; }",
                ".{c}__place { padding-block: 0 8px; } .{c}__key { flex: none; width: 24px; color: var(--_mut); font-size: 13px; font-weight: 600; }",
                "@container (min-width: 420px) { .{c}__list { grid-template-columns: minmax(0, 1fr); } }",
                # one line per place once its three columns fit
                "@container (min-width: 540px) { .{c}__place { padding-block: 0; } .{c}__text { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1.7fr); align-items: center; column-gap: 12px; } .{c}__line { margin: 0; } .{c}__addr { flex: 1 1 40%; } .{c}__line > .{c}__state { flex: 1 1 45%; } }"],
         note="A survey sheet: lettered columns, numbered rows and contour lines, with a crosshair on each place. The open place's hairlines run to the edges of the map, and the list is a ledger where every line starts with its square, such as C3, so a place can be named over the phone."),
]
FAMILIES = ["Classic", "Pill", "Minimal", "Ledger", "Dark", "Mono"]

FOCUS = "outline: 2px solid var(--_ring); outline-offset: 2px;"
_HIDE = "position: absolute; inset-block-end: 0; inset-inline-start: 0; width: 1px; height: 1px; margin: 0; overflow: hidden; clip-path: inset(50%); white-space: nowrap;"
ON = "[data-open]"   # on the open pin and on the map's box, beside the aria state: one hook for the link and the button
# every look and every pattern starts from these rules; {c} = the block, {root} = the look's own root declarations
BASE_CSS = [
    ".{c} { --_k: var(--density, 1); --_bg: var(--bg, #ffffff); --_fg: var(--fg, #111318); --_mut: var(--muted, #666e7b); --_rule: var(--line, #e5e7eb); --_edge: var(--muted, #666e7b); --_ring: var(--accent, #2f62e8); --_link: var(--accent, #2f62e8); "
    "--_pick: var(--accent, #2f62e8); --_pickh: color-mix(in srgb, var(--accent, #2f62e8) 82%, var(--fg, #111318)); --_onpick: var(--on-accent, #ffffff); --_halo: var(--bg-2, #f4f5f7); --_many: var(--fg, #111318); --_sel: var(--fg, #111318); --_onsel: var(--bg-2, #f4f5f7); "
    "--_land: color-mix(in srgb, var(--fg, #111318) 6%, var(--bg-2, #f4f5f7)); --_park: color-mix(in srgb, var(--fg, #111318) 10%, var(--bg-2, #f4f5f7)); --_water: color-mix(in srgb, var(--fg, #111318) 14%, var(--bg-2, #f4f5f7)); --_road: var(--bg, #ffffff); --_lane: var(--bg, #ffffff); "
    # an opaque surface even where a theme makes --bg translucent: the ground never shows through a label or the card
    "--_sheet: linear-gradient(var(--bg, #ffffff), var(--bg, #ffffff)) var(--bg-2, #f4f5f7); --_hit: 36px; "
    "container-type: inline-size; position: relative; box-sizing: border-box; display: grid; grid-template-columns: minmax(0, 1fr); gap: calc(14px * var(--_k)); width: var(--_w, 520px); max-width: 100%; margin: 0; color: var(--_fg); font-size: 14px; line-height: 20px; text-align: start; {root} }",
    ".{c}__title { margin: 0; font-size: 18px; font-weight: 650; line-height: 24px; letter-spacing: -.01em; overflow-wrap: anywhere; } .{c}__body { display: grid; grid-template-columns: minmax(0, 1fr); gap: calc(12px * var(--_k)); }",
    # the map: one grid cell. Pins and the card are placed against that cell, so a card under the map takes its own row
    ".{c}__plan { position: relative; isolation: isolate; display: grid; grid-template: auto auto / minmax(0, 1fr); min-width: 0; }",
    ".{c}__ground { grid-area: 1 / 1; display: block; width: 100%; height: var(--_hn, 250px); border-radius: var(--_mr, 14px); background: var(--_land); } .{c}__ground path { fill: none; vector-effect: non-scaling-stroke; }",
    ".{c}__ground .{c}__water { fill: var(--_water); } .{c}__ground .{c}__park { fill: var(--_park); } .{c}__ground .{c}__land { fill: var(--_land); } .{c}__road { stroke: var(--_road); stroke-width: var(--_rw, 9px); } .{c}__lane { stroke: var(--_lane); stroke-width: var(--_lw, 4px); }",
    # a pin: its place is physical (from the left and the top of the map) in every writing direction
    ".{c}__pin { position: absolute; grid-area: 1 / 1 / 2 / 2; inset: var(--_y) auto auto var(--_x); z-index: 1; width: var(--_hit); margin: 0; padding: 0; border: 0; border-radius: 8px; background: none; color: inherit; font: inherit; text-decoration: none; cursor: pointer; -webkit-tap-highlight-color: transparent; }",
    ".{c}__face { line-height: 1; transition: translate .15s, background-color .15s, box-shadow .15s; }",
    ".{c}__pin:hover { z-index: 2; --_pick: var(--_pickh); } .{c}__pin:hover .{c}__face { translate: 0 -2px; }",
    ".{c}__pin:active .{c}__face { translate: 0 1px; }",
    ".{c}__pin:focus-visible { z-index: 3; " + FOCUS + " }",
    # the open place: a ring in the page's ink around the pin's own edge
    ".{c}__pin" + ON + " { z-index: 2; } .{c}__pin" + ON + " .{c}__face { box-shadow: 0 0 0 3px var(--_fg); }",
    "{face}",
    # several places as one: a larger round marker, centred on the point, with their number
    ".{c}__pin.{c}__pin--many { display: grid; place-items: center; width: max-content; min-width: 40px; height: 40px; padding: 0; " + CENTRE + " } .{c}__pin--many::before, .{c}__pin--many::after, .{c}__pin--many .{c}__face::before, .{c}__pin--many .{c}__face::after { display: none; }",
    ".{c}__pin.{c}__pin--many .{c}__face { position: static; display: grid; place-items: center; width: auto; min-width: 36px; max-width: none; height: 36px; padding: var(--_mpad, 0); border: 2px solid var(--_halo); border-radius: 999px; background: var(--_many); color: var(--_halo); font-size: 14px; font-weight: 700; line-height: 1; rotate: none; } .{c}__pin--many" + ON + " .{c}__face { box-shadow: 0 0 0 3px var(--_fg); }",
    ".{c}__pin--many:hover { --_many: color-mix(in srgb, var(--_fg) 82%, var(--_halo)); }",
    # the card: a panel under the map in a narrow container, beside its pin where there is room
    ".{c}__card { position: relative; z-index: 4; grid-row: 2; box-sizing: border-box; display: grid; gap: 4px; margin-block-start: 10px; padding: 14px 16px 8px; border: 1px solid var(--line, #e5e7eb); border-radius: 14px; background: var(--_sheet); }",
    ".{c}__card[hidden], .{c}__show[hidden], .{c}__retry[hidden] { display: none; }",
    ".{c}__cname { margin: 0; padding-inline-end: 32px; font-size: 15px; font-weight: 650; line-height: 20px; letter-spacing: -.01em; overflow-wrap: anywhere; } .{c}__caddr { margin: 0; color: var(--_mut); font-size: 13px; line-height: 18px; overflow-wrap: anywhere; }",
    ".{c}__state { width: fit-content; margin: 0; padding: 1px 8px; border-radius: 999px; background: color-mix(in srgb, var(--_fg) 7%, transparent); color: var(--_fg); font-size: 12px; font-weight: 600; line-height: 18px; } .{c}__state::before { content: \"\"; display: inline-block; box-sizing: border-box; width: 8px; height: 8px; margin-inline-end: 6px; border: 2px solid currentColor; border-radius: 50%; background: currentColor; } .{c}__state--off::before { background: transparent; } .{c}__state:empty { display: none; }",
    ".{c}__go { justify-self: start; display: inline-flex; align-items: center; min-height: 36px; border-radius: 6px; color: var(--_link); font-weight: 600; text-underline-offset: 3px; } .{c}__go:hover { text-decoration-thickness: 2px; }",
    ".{c}__close, .{c}__show { flex: none; display: grid; place-items: center; box-sizing: border-box; width: 36px; height: 36px; margin: 0; padding: 0; border: 0; border-radius: 8px; background: transparent; color: var(--_mut); cursor: pointer; transition: background-color .15s, color .15s; } .{c}__close { position: absolute; inset-block-start: 4px; inset-inline-end: 4px; }",
    ".{c}__close:hover, .{c}__show:hover { background: color-mix(in srgb, var(--_fg) 9%, transparent); color: var(--_fg); }",
    # the list: the same places, in the same order, each with its own link
    ".{c}__side { min-width: 0; } .{c}__side[tabindex] { position: relative; max-height: 300px; overflow-y: auto; overscroll-behavior-y: contain; } .{c}__list { display: grid; grid-template-columns: minmax(0, 1fr); column-gap: 20px; margin: 0; padding: 0; list-style: none; }",
    ".{c}__place { position: relative; display: flex; align-items: center; gap: 8px; box-sizing: border-box; min-width: 0; padding: calc(4px * var(--_k)) 0 calc(10px * var(--_k)); padding-inline-start: 12px; border-block-start: 1px solid var(--_rule); scroll-margin-block: 16px; }",
    '.{c}__place[aria-current="true"]::before, .{c}__place:target::before { content: ""; position: absolute; inset-block: 10px; inset-inline-start: 0; border-inline-start: 3px solid var(--_fg); }',
    ".{c}__text { flex: 1 1 0; min-width: 0; } .{c}__name { display: inline-flex; align-items: center; box-sizing: border-box; min-height: 36px; padding-block: 6px; border-radius: 6px; color: var(--_fg); font-size: 15px; font-weight: 600; overflow-wrap: anywhere; text-decoration-color: color-mix(in srgb, var(--_fg) 32%, transparent); text-underline-offset: 4px; }",
    ".{c}__name:hover { text-decoration-color: currentColor; } .{c}__line { display: flex; flex-wrap: wrap; gap: 0 12px; margin: -5px 0 0; color: var(--_mut); font-size: 13px; line-height: 18px; } .{c}__addr { overflow-wrap: anywhere; }",
    ".{c}__empty { display: grid; justify-items: start; gap: 10px; padding: 4px 0; } .{c}__lead, .{c}__error { margin: 0; overflow-wrap: anywhere; }",
    ".{c}__fail { grid-area: 1 / 1; display: grid; place-content: center; justify-items: center; gap: 10px; box-sizing: border-box; height: var(--_hn, 250px); padding: 20px; border-radius: var(--_mr, 14px); background: var(--_land); text-align: center; }",
    ".{c}__button { display: inline-flex; align-items: center; justify-content: center; box-sizing: border-box; min-height: 36px; margin: 0; padding: 0 14px; border: 1px solid var(--_edge); border-radius: 8px; background: transparent; color: var(--_fg); font: inherit; font-size: 13px; font-weight: 600; text-decoration: none; cursor: pointer; transition: border-color .15s, background-color .15s; }",
    ".{c}__button:hover { border-color: var(--_fg); background: color-mix(in srgb, var(--_fg) 8%, transparent); }",
    ":is(.{c}__go, .{c}__close, .{c}__show, .{c}__name, .{c}__button, .{c}__side):focus-visible { " + FOCUS + " } .{c}__side:focus-visible { outline-offset: -2px; }",
    ".{c}__status { " + _HIDE + " } .{c}__bone { display: block; width: 72%; height: 12px; margin-block: 8px; border-radius: 6px; background: color-mix(in srgb, var(--_fg) 14%, var(--_land)); } .{c}__bone--s { width: 46%; } .{c}__bone--pin { position: absolute; grid-area: 1 / 1 / 2 / 2; inset: var(--_y) auto auto var(--_x); width: 20px; height: 20px; margin: 0; border-radius: 50%; translate: -50% -50%; }",
    # beside its pin: centred on the point, held 8px inside the map. data-side is under when neither side has the height
    "@container (min-width: 420px) { .{c}__ground, .{c}__fail { height: var(--_h, 340px); } .{c}__list { grid-template-columns: repeat(2, minmax(0, 1fr)); } "
    '.{c}__card:not([data-side="under"]) { --_cw: min(248px, 100% - 16px); position: absolute; grid-area: 1 / 1 / 2 / 2; inset: auto auto calc(100% - var(--_y) + var(--_rise)) clamp(8px, var(--_x) - var(--_cw) / 2, 100% - var(--_cw) - 8px); width: var(--_cw); margin: 0; box-shadow: 0 10px 28px -10px rgb(16 24 40 / .35); } '
    '.{c}__card[data-side="bottom"] { inset-block: calc(var(--_y) + var(--_fall)) auto; } }',
]
TAIL_CSS = [
    "@media (pointer: coarse) { .{c} { --_hit: 44px; } .{c}__pin.{c}__pin--many { min-width: 44px; height: 44px; } .{c}__close, .{c}__show { width: 44px; height: 44px; } .{c}__go, .{c}__name, .{c}__button { min-height: 44px; } }",
    "@media (prefers-reduced-motion: reduce) { .{c}__face, .{c}__close, .{c}__show, .{c}__button { transition: none; } .{c}__pin .{c}__face, .{c}__pin:hover .{c}__face { translate: none; } }",
    "@media (forced-colors: active) { .{c} { --_fg: CanvasText; --_bg: Canvas; --_mut: CanvasText; --_rule: CanvasText; --_edge: CanvasText; --_ring: Highlight; --_link: LinkText; --_pick: CanvasText; --_pickh: Highlight; --_halo: Canvas; --_many: CanvasText; --_pin-on: Highlight; --_sel: Highlight; --_onsel: HighlightText; --_sheet: Canvas; "
    "--_land: Canvas; --_park: Canvas; --_water: Canvas; --_road: GrayText; --_lane: GrayText; } .{c}__ground, .{c}__fail { box-sizing: border-box; border: 1px solid CanvasText; } .{c}__pin" + ON + " { --_pick: Highlight; --_many: Highlight; } "
    ".{c}__state { border: 1px solid CanvasText; } .{c}__state:not(.{c}__state--off)::before { background: CanvasText; } .{c}__bone { background: GrayText; } }",
]


def look_css(L):
    c = f"pin-{L['id']}"
    lines = []
    for x in BASE_CSS:
        lines += FACE[L["face"]] if x == "{face}" else [x]
    lines += L["rules"] + TAIL_CSS
    return "\n".join(x.replace("{root}", L["root"]).replace("{c}", c) for x in lines)


# ------------------------------------------------------------------ the content model and its renderer
# A place: key (its id), name, tag (what a label says: a short name or a price), addr, status (as a sentence), kind (the
# word said with the pin's name, from words; the kinds in off are drawn hollow) and x, y: percentages from the left and
# the top of the map, where the pin's tip stands. A cluster: near (what it is beside), x, y and the keys it stands for.
PLACES = [
    dict(key="harbour", name="Harbour Kiosk", tag="Harbour", addr="4 Dock Street", status="Open until 18:00", kind="open", x=17, y=70),
    dict(key="garden", name="Garden Row", tag="Garden Row", addr="21 Garden Row", status="Open until 20:00", kind="open", x=27, y=30),
    dict(key="market", name="Old Market", tag="Old Market", addr="Market Square", status="Open until 17:30", kind="open", x=46, y=54),
    dict(key="mill", name="Mill Lane", tag="Mill Lane", addr="8 Mill Lane", status="Closed today", kind="closed", x=58, y=84),
    dict(key="north", name="North Gate", tag="North Gate", addr="2 Gate Road", status="Open until 22:00", kind="open", x=68, y=26),
    dict(key="station", name="Station Arcade", tag="Station", addr="Platform Way", status="Opens at 14:00", kind="closed", x=84, y=60),
]
NEAR = [dict(near="Old Market", x=60, y=64, keys=["market", "mill", "station"])]
_MORE = [("quay", "Quayside", "Quayside", "1 Quay Walk", "Open until 18:00", "open", 10, 88), ("orchard", "Orchard House", "Orchard", "30 Orchard Hill", "Open until 19:00", "open", 12, 20),
         ("chapel", "Chapel Yard", "Chapel Yard", "Chapel Yard", "Closed today", "closed", 36, 40), ("bridge", "Bridge End", "Bridge End", "66 River Road", "Open until 18:00", "open", 34, 80),
         ("canal", "Canal Store", "Canal", "5 Towpath", "Open until 21:00", "open", 88, 86), ("tower", "Tower Lane", "Tower Lane", "17 Tower Lane", "Open until 17:00", "open", 52, 17),
         ("park", "Park Corner", "Park Corner", "90 Park Road", "Opens at 12:00", "closed", 76, 36), ("college", "College Green", "College", "College Green", "Open until 18:30", "open", 92, 22)]
MANY = PLACES + [dict(key=k, name=n, tag=t, addr=a, status=s, kind=d, x=x, y=y) for k, n, t, a, s, d, x, y in _MORE]
MANY_NEAR = [dict(near="Old Market", x=45, y=54, keys=["market", "chapel", "mill", "bridge"]), dict(near="Harbour Kiosk", x=14, y=76, keys=["harbour", "quay"]), dict(near="North Gate", x=78, y=28, keys=["north", "park", "college"])]
BASE = dict(
    title="Pick-up points", title_on=True, map_label="Map of pick-up points", list_label="Pick-up points", find=None,
    places=PLACES, clusters=[], open="", art="", route=False, words=dict(open="open", closed="closed"), off=["closed"],
    base="/places/", go="View details", close="Close", show="Show {name} on the map", show_on=True, addr_on=True,
    near="{n} places near {near}", many="{n} places", see="See them in the list", join=", ",
    empty="No pick-up points match these filters.", empty_link="Clear filters", empty_href="/places",
    error="The map didn't load. Every place is in the list.", retry="Try again", loading="Loading pick-up points",
    state="", nojs=False,
)
NOTE = "<!-- This drawing stands in for your own map: put your map here and keep the pins after it -->"


def esc(s):
    return _h.escape(str(s))


def markers(m):
    """The pins in the list's order, a cluster standing where its first place would be. A place that is in the list but
    has only itself left in its cluster keeps its own pin."""
    have = {}
    for i, p in enumerate(m["places"]):
        have[p["key"]] = i
    groups, member = [], {}
    for g in m["clusters"]:
        keys = [k for k in g["keys"] if k in have]
        if len(keys) < 2:
            continue
        title = str(m["near"]).replace("{n}", str(len(keys))).replace("{near}", str(g["near"]))
        names = m["join"].join(m["places"][have[k]]["name"] for k in keys)
        groups.append(dict(x=g["x"], y=g["y"], keys=keys, title=title, names=names, short=str(m["many"]).replace("{n}", str(len(keys)))))
        for k in keys:
            member[k] = len(groups) - 1
    out, seen = [], []
    for i, p in enumerate(m["places"]):
        if p["key"] not in member:
            out.append(dict(i=i, p=p, g=None))
        elif member[p["key"]] not in seen:
            seen.append(member[p["key"]])
            out.append(dict(i=i, p=p, g=groups[member[p["key"]]]))
    return out


def render(look, m, uid="mappins"):
    """HTML for one look in one state. m is BASE updated with the content, the Places choice, the state and the parts.
    uid starts every id the markup has: two maps on a page need two uids."""
    m = {**BASE, **m}
    c = f"pin-{look['id']}"
    face = look["face"]
    state = m["state"] or ""
    loading, failed, none = state == "loading", state == "error", state == "empty"
    places = [] if none else m["places"]
    pins = [] if none or failed or loading else markers(m)
    attrs = [f'class="{c}"', f'aria-labelledby="{uid}-title"' if m["title_on"] else f'aria-label="{esc(m["title"])}"']
    if m.get("lang"):
        attrs.append(f'lang="{m["lang"]}"')
    if m.get("dir"):
        attrs.append(f'dir="{m["dir"]}"')
    if not m["nojs"]:
        attrs.append('data-ug="mappins"')
    out = [f'<section {" ".join(attrs)}>']
    if m["title_on"]:
        out.append(f'  <h3 class="{c}__title" id="{uid}-title">{esc(m["title"])}</h3>')
    if m["find"]:
        f = m["find"]
        out.append(f'  <form class="{c}__find" action="{esc(f["action"])}" method="get"><label class="{c}__field"><span class="{c}__label">{esc(f["label"])}</span>'
                   f'<input class="{c}__input" type="search" name="near" value="{esc(f["value"])}"></label><button class="{c}__button" type="submit">{esc(f["button"])}</button></form>')
    out.append(f'  <div class="{c}__body"{" aria-busy=\"true\"" if loading else ""}>')
    # the open place: the pin that stands for it, and what the card says
    now = None
    for k in pins:
        if m["open"] and (m["open"] in k["g"]["keys"] if k["g"] else m["open"] == k["p"]["key"]):
            now = k
    at = ""
    if now:
        spot = now["g"] or now["p"]
        at = f' data-open style="--_x: {spot["x"]}%; --_y: {spot["y"]}%"'
    out.append(f'    <div class="{c}__plan" role="group" aria-label="{esc(m["map_label"])}"{at}>')
    if failed:
        out.append(f'      <div class="{c}__fail" role="alert">{icon("alert", c + "__warn", 20)}<p class="{c}__error" id="{uid}-error">{esc(m["error"])}</p>'
                   f'<button class="{c}__button {c}__retry" type="button" aria-describedby="{uid}-error" hidden>{esc(m["retry"])}</button></div>')
    elif loading:
        dots = "".join(f'<span class="{c}__bone {c}__bone--pin" style="--_x: {p["x"]}%; --_y: {p["y"]}%"></span>' for p in places)
        out.append(f'      <div class="{c}__ground"></div>{dots}')
    else:
        art = "".join(f'<path class="{c}__{part}" d="{d}"/>' for part, d in ART[m["art"] or look["art"]])
        if m["route"]:
            art += f'<path class="{c}__route" d="M{"L".join(str(p["x"]) + " " + str(p["y"]) for p in places)}"/>'
        out.append(f"      {NOTE}")
        out.append(f'      <svg class="{c}__ground" aria-hidden="true" viewBox="0 0 100 100" preserveAspectRatio="none">{art}</svg>')
        for k in pins:
            p, g = k["p"], k["g"]
            on = ' aria-current="true" data-open' if k is now else ""
            if g:
                out.append(f'      <a class="{c}__pin {c}__pin--many" href="#{uid}-{g["keys"][0]}" data-places="{" ".join(g["keys"])}" data-title="{esc(g["title"])}" data-names="{esc(g["names"])}" '
                           f'style="--_x: {g["x"]}%; --_y: {g["y"]}%" aria-label="{esc(g["title"])}"{on}><span class="{c}__face" aria-hidden="true">{esc(g["short"]) if face == "number" else len(g["keys"])}</span></a>')
                continue
            off = f" {c}__pin--off" if p["kind"] in m["off"] else ""
            said = [str(k["i"] + 1)] if face == "number" else []
            said.append(p["name"])
            if face == "label" and p["tag"] not in p["name"]:
                said.append(p["tag"])
            said.append(m["words"][p["kind"]])
            text = esc(p["tag"]) if face == "label" else str(k["i"] + 1) if face == "number" else ""
            out.append(f'      <a class="{c}__pin{off}" href="#{uid}-{p["key"]}" data-place="{p["key"]}" style="--_x: {p["x"]}%; --_y: {p["y"]}%" aria-label="{esc(m["join"].join(said))}"{on}>'
                       f'<span class="{c}__face" aria-hidden="true">{text}</span></a>')
        if look.get("grid"):
            out.append(f'      <span class="{c}__axis" aria-hidden="true">{"".join(f"<span>{x}</span>" for x in "ABCDEF")}</span><span class="{c}__axis {c}__axis--y" aria-hidden="true">{"".join(f"<span>{x}</span>" for x in "1234")}</span>')
        if pins:
            side, name, addr, status, off, go, href = "top", "", "", "", "", m["go"], "#" + uid + "-" + places[0]["key"]
            if now:
                p, g = now["p"], now["g"]
                side = "top" if (g or p)["y"] >= 52 else "bottom"
                if g:
                    name, addr, go, href = g["title"], g["names"], m["see"], "#" + uid + "-" + g["keys"][0]
                else:
                    name, addr, status, href = p["name"], p["addr"] if m["addr_on"] else "", p["status"], m["base"] + p["key"]
                    off = f" {c}__state--off" if p["kind"] in m["off"] else ""
            out.append(f'      <div class="{c}__card" id="{uid}-card" role="group" aria-labelledby="{uid}-card-name" data-side="{side}" data-go="{esc(m["go"])}" data-see="{esc(m["see"])}"{"" if now else " hidden"}>'
                       f'<p class="{c}__cname" id="{uid}-card-name">{esc(name)}</p><p class="{c}__caddr">{esc(addr)}</p><p class="{c}__state{off}">{esc(status)}</p>'
                       f'<a class="{c}__go" href="{esc(href)}">{esc(go)}</a><button class="{c}__close" type="button" aria-label="{esc(m["close"])}">{icon("close")}</button></div>')
    out.append("    </div>")
    region = f' role="region" aria-label="{esc(m["list_label"])}" tabindex="0"' if len(places) > 8 and not loading else ""
    out.append(f'    <div class="{c}__side"{region}>')
    if none:
        out.append(f'      <div class="{c}__empty" role="status"><p class="{c}__lead">{esc(m["empty"])}</p><a class="{c}__button" href="{esc(m["empty_href"])}">{esc(m["empty_link"])}</a></div>')
    elif loading:
        row = f'<li class="{c}__place"><div class="{c}__text"><span class="{c}__bone"></span><span class="{c}__bone {c}__bone--s"></span></div></li>'
        out.append(f'      <ul class="{c}__list" aria-hidden="true">{row * len(places)}</ul>')
    else:
        tag = "ol" if look.get("ol") else "ul"
        out.append(f'      <{tag} class="{c}__list" role="list">')
        for i, p in enumerate(places):
            here = now and (p["key"] in now["g"]["keys"] if now["g"] else p["key"] == now["p"]["key"])
            key = str(i + 1) if face == "number" else ""
            if look.get("grid"):
                key = "ABCDEF"[min(5, int(p["x"] * 6 // 100))] + str(min(4, int(p["y"] // 25) + 1))
            off = f" {c}__state--off" if p["kind"] in m["off"] else ""
            out.append(f'        <li class="{c}__place" id="{uid}-{p["key"]}" data-place="{p["key"]}"{" aria-current=\"true\"" if here else ""}>'
                       + (f'<span class="{c}__key" aria-hidden="true">{key}</span>' if key else "")
                       + f'<div class="{c}__text"><a class="{c}__name" href="{esc(m["base"] + p["key"])}">{esc(p["name"])}</a><p class="{c}__line">'
                       + (f'<span class="{c}__addr">{esc(p["addr"])}</span>' if m["addr_on"] else "")
                       + f'<span class="{c}__state{off}">{esc(p["status"])}</span></p></div>'
                       + (f'<button class="{c}__show" type="button" aria-label="{esc(str(m["show"]).replace("{name}", p["name"]))}" hidden>{icon("show")}</button>' if m["show_on"] else "")
                       + "</li>")
        out.append(f"      </{tag}>")
    out.append("    </div>")
    out.append("  </div>")
    out.append(f'  <p class="{c}__status" role="status">{esc(m["loading"]) if loading else ""}</p>')
    out.append("</section>")
    return "\n".join(out)


def named(html):
    """The section has a name and the map is a named group; every pin is a link with a name that leads to an entry that
    is really in the list; the pins come in the list's order; every entry has a link with text and a status in words;
    every button has a name; and at most one pin is open, with its card shown."""
    if not _re.match(r'<section class="[^"]+" aria-(?:labelledby|label)="[^"]+"', html) or not _re.search(r'__plan" role="group" aria-label="[^"]*[^"\s]', html):
        return False
    ids = _re.findall(r'<li class="[^"]*__place" id="([^"]+)"', html)
    pins = _re.findall(r'<a class="[^"]*__pin[^"]*" href="#([^"]+)"[^>]*? aria-label="([^"]*)"', html)
    if len(pins) != len(_re.findall(r'<a class="[^"]*__pin\b', html)) or any(h not in ids or not n.strip() for h, n in pins):
        return False
    order = [ids.index(h) for h, _ in pins]
    if order != sorted(order) and "__pin--many" not in html:
        return False
    if len(_re.findall(r'<a class="[^"]*__name" href="[^"]+">[^<\s]', html)) != len(ids) or (ids and len(_re.findall(r'<span class="[^"]*__state[^"]*">[^<\s]', html)) != len(ids)):
        return False
    for tag, inner in _re.findall(r"(<button\b[^>]*>)(.*?)</button>", html, flags=_re.S):
        if not _re.sub(r"<[^>]+>", "", inner).strip() and not _re.search(r'aria-label="[^"]*[^"\s]', tag):
            return False
    shown = len(_re.findall(r'<a class="[^"]*__pin[^"]*"[^>]* aria-current="true"', html))
    return shown == len(_re.findall(r'__card"[^>]*(?<! hidden)>', html)) and shown <= 1 and html.count('role="status"') == 1 + ("__empty" in html)


# What every look's CSS must cover (tools/check.py)
REQUIRED_CSS = ("__pin[data-open]", '__place[aria-current="true"]', ':target', "__pin--off", "__pin--many", "__state--off", "__card[hidden]", 'data-side="bottom"', 'data-side="under"', "__fail", "__empty", "__bone", "container-type",
                "@container", ":hover", ":active", "focus-visible", "pointer: coarse", "prefers-reduced-motion", "forced-colors")

# ------------------------------------------------------------------ the Inspector
STATES = [
    dict(id="default", name="Default", m={}),
    dict(id="hover", name="Hover", m={}, force="hover"),
    dict(id="focus", name="Focus", m={}, force="focus"),
    dict(id="selected", name="Place open", m=dict(open="market")),
    dict(id="cluster", name="Cluster", m=dict(clusters=NEAR)),
    dict(id="empty", name="No matches", m=dict(state="empty")),
    dict(id="error", name="Map failed", m=dict(state="error")),
    dict(id="loading", name="Loading", m=dict(state="loading")),
]
PARITY_STATES = ("default", "selected", "cluster", "empty", "error", "loading")
# Hover and Focus are drawn on one pin, the first: it follows the drawing
FORCE_FIRST = ("__pin", "__face", ":nth-child(2)")


def _said(rows):
    """The same six places in another language: (key, name, tag, address, status) over their positions and kinds."""
    by = {p["key"]: p for p in PLACES}
    return [dict(by[k], name=n, tag=t, addr=a, status=s) for k, n, t, a, s in rows]


CONTENT = [
    dict(id="long", name="Long text", m=dict(
        title="Pick-up points for large and bulky orders in the city and the harbour district",
        places=_said([("harbour", "Harbour Kiosk at the Old Customs House, lower ground floor", "Customs House, lower floor", "4 Dock Street, entrance on the water side", "Open until 18:00, last pick-up at 17:45"),
                      ("garden", "Garden Row Community Centre", "Garden Row Centre", "21 Garden Row, behind the greenhouse", "Open until 20:00"),
                      ("market", "Old Market Hall and Covered Arcade", "Market Hall and Arcade", "Market Square, north entrance, stall 14", "Open until 17:30, closed for lunch from 12:00"),
                      ("mill", "Mill Lane", "Mill Lane", "8 Mill Lane", "Closed today for a staff training day"), ("north", "North Gate", "North Gate", "2 Gate Road", "Open until 22:00"),
                      ("station", "Station Arcade", "Station", "Platform Way", "Opens at 14:00")]),
        go="View opening hours and directions")),
    dict(id="translated", name="Translated (German)", m=dict(
        lang="de", title="Abholstationen", map_label="Karte der Abholstationen", list_label="Abholstationen", words=dict(open="geöffnet", closed="geschlossen"),
        places=_said([("harbour", "Hafenkiosk", "Hafen", "Dockstraße 4", "Geöffnet bis 18:00 Uhr"), ("garden", "Gartenzeile", "Gartenzeile", "Gartenzeile 21", "Geöffnet bis 20:00 Uhr"),
                      ("market", "Alte Markthalle", "Markthalle", "Marktplatz", "Geöffnet bis 17:30 Uhr"), ("mill", "Mühlengasse", "Mühlengasse", "Mühlengasse 8", "Heute geschlossen"),
                      ("north", "Nordtor", "Nordtor", "Torstraße 2", "Geöffnet bis 22:00 Uhr"), ("station", "Bahnhofspassage", "Bahnhof", "Gleisweg", "Öffnet um 14:00 Uhr")]),
        go="Einzelheiten ansehen", close="Schließen", show="{name} auf der Karte zeigen", near="{n} Stationen nahe {near}", many="{n} Stationen", see="In der Liste ansehen",
        empty="Keine Abholstation passt zu diesen Filtern.", empty_link="Filter zurücksetzen", error="Die Karte wurde nicht geladen. Alle Stationen stehen in der Liste.", retry="Erneut versuchen", loading="Abholstationen werden geladen")),
    dict(id="rtl", name="Right to left (Arabic)", m=dict(
        lang="ar", dir="rtl", title="نقاط الاستلام", map_label="خريطة نقاط الاستلام", list_label="نقاط الاستلام", words=dict(open="مفتوح", closed="مغلق"), join="، ",
        places=_said([("harbour", "كشك الميناء", "الميناء", "4 شارع الرصيف", "مفتوح حتى 18:00"), ("garden", "صف الحدائق", "الحدائق", "21 صف الحدائق", "مفتوح حتى 20:00"),
                      ("market", "السوق القديم", "السوق القديم", "ساحة السوق", "مفتوح حتى 17:30"), ("mill", "درب الطاحونة", "الطاحونة", "8 درب الطاحونة", "مغلق اليوم"),
                      ("north", "البوابة الشمالية", "البوابة", "2 طريق البوابة", "مفتوح حتى 22:00"), ("station", "ممر المحطة", "المحطة", "طريق الرصيف", "يفتح الساعة 14:00")]),
        go="عرض التفاصيل", close="إغلاق", show="عرض {name} على الخريطة", near="{n} نقاط قرب {near}", many="{n} نقاط", see="عرضها في القائمة",
        empty="لا توجد نقاط استلام تطابق عوامل التصفية.", empty_link="مسح عوامل التصفية", error="تعذّر تحميل الخريطة. كل النقاط موجودة في القائمة.", retry="إعادة المحاولة", loading="جارٍ تحميل نقاط الاستلام")),
]

CONTROLS = [
    dict(id="places", name="Places", default="six", options=[
        dict(id="six", name="Six", m={}),
        dict(id="many", name="Fourteen", m=dict(places=MANY, clusters=MANY_NEAR))]),
]

PARTS = [
    dict(id="title", name="Title", on=True, m=dict(title_on=True), off=dict(title_on=False)),
    dict(id="address", name="Address", on=True, m=dict(addr_on=True), off=dict(addr_on=False)),
    dict(id="show", name="Show on map buttons", on=True, m=dict(show_on=True), off=dict(show_on=False)),
]

# Page settings read by tools/complete.py and tools/build.py
LOCKED = ("Map, pins and list", "the same places twice: on the map and as text")
WIDTH_LABEL = "Container width"
ANATOMY_DEMO = dict(open="garden", clusters=NEAR)   # a card and a cluster on screen with every other part
ANATOMY_BOX = "__none"   # every part gets its number at its own edge
ANATOMY_SIDES = {"__title": "left", "__ground": "right", "__pin": "left", "__pin--many": "right", "__card": "right", "__go": "left", "__close": "right", "__place": "left", "__name": "top", "__state": "right", "__show": "right"}
ANATOMY_PICK = {"__pin": 0, "__place": 2, "__name": 1, "__state": 3, "__show": 5}   # one of each, not all six
JS = dict(file="mappins.js", parts=["*"], required=True,
          note="Without the script every pin is a link to its entry in the list. The place card, Show on map and the ug:select and ug:cluster events need",
          facts="turns each pin into a button that opens one place card, keeps the card inside the map, marks the same place in the list, returns focus on Esc, and fires ug:select and ug:cluster")


def compose(content=None, state=None, parts=(), controls=None):
    """The model the Inspector shows: content, then the Places choice, then state, then the parts switched on.
    The page's render-mappins.js composes the same way; tools/check.py compares the two."""
    m = {}
    for x in (content or {}, controls or {}, state or {}):
        m.update(x)
    for p in PARTS:
        if p["id"] in parts:
            m.update(p.get("m", {}))
        elif "off" in p:
            m.update(p["off"])
    return m


def render_data():
    """What render-mappins.js needs to render exactly as render() does."""
    return dict(base=BASE, icons=ICONS, svg=SVG, art=ART, note=NOTE,
                parts=[{k: p[k] for k in ("id", "m", "off") if k in p} for p in PARTS],
                looks=[dict(id=L["id"], face=L["face"], art=L["art"], ol=bool(L.get("ol")), grid=bool(L.get("grid"))) for L in LOOKS])


# ------------------------------------------------------------------ edge cases (shown once, in any look)
_LONG, _DE, _AR = CONTENT[0]["m"], CONTENT[1]["m"], CONTENT[2]["m"]


def _moved(**at):
    """The six places with some of them somewhere else: market=(48, 50)."""
    return [dict(p, x=at[p["key"]][0], y=at[p["key"]][1]) if p["key"] in at else p for p in PLACES]


EDGES = [
    dict(id="list-alternative", title="The list is the whole map", why="A map is a picture of positions. Someone using a screen reader, a keyboard, a slow phone or a 400% zoom can't be asked to search it.",
         rule="Every place on the map is also in the list, in the same order, with its name, address, status and its own link. Nothing is said or done only on the map: the card repeats the list entry and leads to the same page. The list is there from the start, not behind a “List view” switch.",
         ms=[{}]),
    dict(id="pin-names", title="A pin has a name", why="Six buttons called “marker” are six times nothing.",
         rule="Each pin is named with its place and its status in words: “Old Market, open”. A label's price and a marker's number are part of the name too, so what is seen can also be said to voice control. The shape itself is hidden from screen readers.",
         ms=[dict(open="market")]),
    dict(id="status-not-colour", title="Status is a shape and a word", why="A green pin and a red pin are the same pin to about one man in twelve, and to anyone on a phone in the sun.",
         rule="A place that is open is a filled pin, one that is closed is hollow, both in the same colour. The list and the card use the same filled and hollow dot beside the words, “Open until 18:00” or “Closed today”, so the list works as the key.",
         ms=[dict(open="mill")]),
    dict(id="clusters", title="Several places as one marker", why="Pins that share a corner hide each other, and a bare number doesn't say what it counts.",
         rule="A cluster is a button with a number, named “3 places near Old Market”. It fires ug:cluster with the places it stands for: zoom your own map there and call preventDefault(). If nothing does, it opens the card with their names and a link that leads to them in the list, so it is never a dead button.",
         ms=[dict(clusters=NEAR, open="market")]),
    dict(id="overlap", title="Pins that touch", why="Two shops on one corner put one pin over the other, and the one underneath can't be pressed.",
         rule="Each pin has an opaque edge that keeps it apart from its neighbour, and the one under the pointer, in focus or open comes to the front. Every pin can also be reached with Tab and from the list. When less than half a pin is free, group them: that is your map's job, because it depends on the zoom.",
         ms=[dict(places=_moved(garden=(43, 50), market=(48, 54)))]),
    dict(id="edge-of-map", title="Places at the edge", why="A card centred over a pin in the corner is cut off by the map, and the way out of it goes with it.",
         rule="The card opens above its pin, or under it when there isn't room, and slides sideways to stay 8px inside the map. When neither side has the height it becomes a panel under the map and never covers its own pin. A label slides along its tail in the same way.",
         ms=[dict(places=_moved(garden=(4, 17), station=(96, 88)), open="garden"), dict(places=_moved(garden=(4, 17), station=(96, 88)), open="station")]),
    dict(id="keyboard", title="Every pin by keyboard", why="Pins on a canvas can't be reached with Tab, and pins added in the order the data arrived jump all over the map.",
         rule="Pins are real buttons in the list's order. Tab moves between them, Enter or Space opens the card, which follows its pin in the page, so the next Tab is View details, then Close, then the next pin. There are no arrow keys to learn, and none are taken from your map.",
         ms=[dict(open="garden")]),
    dict(id="focus-return", title="Esc goes back to the pin", why="A card that closes and drops focus sends a keyboard user back to the top of the page.",
         rule="Esc or Close hides the card and puts focus on the pin that opened it. When the card was opened with Show on map, focus goes to the pin first and Esc returns it to that button in the list. A press on the empty map closes the card too.",
         ms=[dict(open="north")]),
    dict(id="bring-your-map", title="Bring your own map", why="A library can't choose your map provider, its price or what it does with your visitors' data.",
         rule="The ground is an invented drawing, there so the pins have something to stand on: replace the element with class __ground. Give each pin --_x and --_y as percentages from the left and the top (your map's own point-to-pixel function gives them), then call UGMappins.place(section) after a pan or a zoom.",
         ms=[dict(art="isles", places=_moved(harbour=(30, 74), garden=(34, 26), market=(50, 54), mill=(86, 70), north=(56, 20), station=(66, 42)), open="market")]),
    dict(id="many-places", title="Many places", why="Fourteen pins on a phone are a smear, and fourteen rows push the rest of the page away.",
         rule="Neighbours are grouped before they collide, so there are never more than a dozen markers to tab through. Past eight places the list scrolls in its own region, which is named and takes focus. Hundreds of places need a search first: show the nearest twenty.",
         ms=[dict(places=MANY, clusters=MANY_NEAR)], wide=True),
    dict(id="contrast-on-map", title="Contrast on any ground", why="A blue pin on a blue lake, or a white label on a white street, is gone.",
         rule="Pins never rely on the ground: each has an opaque edge in the page's surface colour, and its fill, or its outline when it is hollow, stands at 3:1 or more against the ground drawn here. Labels and the card are opaque, even in a theme with translucent surfaces. On a photo or a busy map keep the edge.",
         ms=[dict(places=_moved(harbour=(12, 92), garden=(27, 19), mill=(80, 92)))]),
    dict(id="no-script", title="Without the script", why="If the script is blocked or fails, a pin that only answers to JavaScript does nothing at all.",
         rule="In the markup each pin is a link to its own entry in the list, which the page scrolls to and marks with :target. The card stays hidden and the Show on map buttons aren't there. The script turns the links into buttons when it runs.",
         ms=[dict(nojs=True)]),
    dict(id="touch-size", title="Touch targets", why="A 14px dot is drawn small so it doesn't hide the map; a thumb is 40px wide.",
         rule="What is drawn and what can be pressed are different sizes: every pin is at least 36px, and 44px where the pointer is coarse. The card's link, Close and the list's links and buttons are 44px there too.",
         ms=[{}]),
    dict(id="translation", title="30% longer when translated", why="A pin named by joining English words in code can't be translated, and German names are long.",
         rule="Every word comes from the markup: the pins' names, the cluster's data-title and the card's data-go and data-see. The card is filled from the list entry, so it is in the same language. Labels take a short name, up to 150px; the full one is in the list. Rows and the card wrap.",
         ms=[dict(_DE, open="market")]),
    dict(id="rtl", title="Right-to-left", why="Text mirrors in Arabic and Hebrew. Streets don't: a harbour in the west stays in the west.",
         rule="A pin's place is measured from the left of the map in every language: a physical offset on purpose, the one exception to logical properties here. Everything that is text does mirror: the title, the card with its Close, and the list with its marks and buttons.",
         ms=[dict(_AR, open="market")]),
    dict(id="narrow", title="Narrow columns", why="On a phone a floating card covers most of the map, its own pin included.",
         rule="Under 420px of container the card is a panel between the map and the list, the map is 250px tall, and the list is one column. It is a container query, so a sidebar gets it too. Nothing scrolls sideways.",
         ms=[dict(width="narrow", open="market")]),
    dict(id="forced-colors", title="Windows high contrast", why="Forced colours remove tints and shadows, so a filled pin, a hollow one and an open one can turn into the same circle.",
         rule="Filled pins use CanvasText, hollow ones are an outline, and the open pin turns Highlight. The place in the list keeps its bar, focus rings use Highlight, and the ground is thin GrayText lines in a frame.",
         ms=[dict(open="market")]),
]

SPEC = dict(
    use=["A handful of places where position helps people choose: shops, offices, pick-up points, stays, stops on a route.",
         "On top of the map you already have. This is the pins, the clusters, the card and the list, not a map: the drawing under them is a stand-in to replace."],
    avoid=[("One address", "the address as text with a link to directions; a picture of a map adds nothing"),
           ("Places people pick by name, price or date", "a list or a table with filters; add the map second"),
           ("Values by region, such as sales per county", "a table or a chart: a pin marks a point, not an area"),
           ("Panning, zooming, routes or live positions", "your map library; put these pins in its overlay")],
    anatomy=[("Title", "__title", "Optional", "Names the section. Without it the section takes the name as aria-label."),
             ("Ground", "__ground", "Required", "A drawing that stands in for your map. Hidden from screen readers. Replace it."),
             ("Pin", "__pin", "Required", "A button named with its place and status. Its tip, or its centre, is the point. Hollow means not open."),
             ("Cluster", "__pin--many", "Optional", "Several places as one marker: a number, named “3 places near Old Market”."),
             ("Place card", "__card", "Required", "One card for the whole map, filled from the list: name, address, status, one link."),
             ("Card link", "__go", "Required", "The one action: the same page the list entry leads to."),
             ("Close", "__close", "Required", "Hides the card and returns focus. Esc does the same."),
             ("List entry", "__place", "Required", "The same place as text. Marked with a bar while its card is open."),
             ("Name", "__name", "Required", "The link to the place's own page: the full way without a map."),
             ("Status", "__state", "Required", "A sentence with a filled or hollow dot, the same mark as the pin."),
             ("Show on map", "__show", "Optional", "Opens the place on the map. Appears only when the script runs.")],
    keys=[("Tab / Shift+Tab", "Moves through the pins in the list's order. With a card open it goes from the pin to View details, Close, then the next pin; after the map, the list: each name, then its Show on map button."),
          ("Enter / Space", "On a pin: opens its card, or closes it when it is open. On a cluster: fires ug:cluster, and opens the card with its places if your map doesn't zoom. On Show on map: opens the card and moves focus to the pin."),
          ("Enter", "On View details or a name in the list: follows the link."),
          ("Esc", "Closes the card and returns focus to the pin, or to the Show on map button that opened it.")],
    sr=[("The map", "“Map of pick-up points, group.”"),
        ("A pin", "“Old Market, open, button, collapsed.” Opening a card is a disclosure, so the state is aria-expanded, not aria-pressed."),
        ("When a card opens", "“Expanded”, then politely, once: “Old Market. Market Square. Open until 17:30”. Focus stays on the pin."),
        ("The card", "“Old Market, group. Market Square. Open until 17:30. View details, link. Close, button.”"),
        ("A cluster", "“3 places near Old Market, button, collapsed.”"),
        ("The list", "“List, 6 items. Old Market, link. Market Square. Open until 17:30. Show Old Market on the map, button.” The open place adds “current”."),
        ("Map failed", "“The map didn't load. Every place is in the list.” Try again is described by the same sentence.")],
    responsive=[("Width", "Each look has its own width, from 520 to 640px, and never exceeds its container."),
                ("From 420px", "The map is 280 to 356px tall (480px beside a list), the card floats beside its pin and the list takes two columns. Numbered list puts the map beside the list from 460px."),
                ("Under 420px", "The card is a panel under the map, the map is lower and the list is one column."),
                ("Touch", "Pins, the card's link, Close, names and Show on map are 44px targets."),
                ("Zoom 200%", "Counts as a narrower container: the card moves under the map and text wraps."),
                ("High contrast", "System colours for pins, marks and focus; the open pin is Highlight; the ground is thin lines."),
                ("Reduced motion", "Pins don't lift on hover and colours change at once. The card never animates.")],
    dos=[(dict(show_on=False, addr_on=False, places=[dict(p, name="Location " + str(i + 1), tag="Location " + str(i + 1), status="See map") for i, p in enumerate(PLACES)]), "Don't make people open the map to learn what a place is.",
          {}, "Do write the name, address and hours in the list. The map only adds where."),
         (dict(places=_moved(garden=(43, 48), market=(46, 54), mill=(49, 59), north=(50, 49), station=(53, 55))), "Don't stack pins until only the top one can be pressed.",
          dict(places=_moved(garden=(43, 48), market=(46, 54), mill=(49, 59), north=(50, 49), station=(53, 55)), clusters=[dict(near="Old Market", x=48, y=54, keys=["garden", "market", "mill", "north", "station"])]), "Do group them into one marker that says how many and where."),
         (dict(places=[dict(p, kind="open", status=p["status"] if p["kind"] == "open" else "Closed") for p in PLACES]), "Don't draw a closed place like an open one.",
          {}, "Do make it hollow, and say when it opens.")],
)
