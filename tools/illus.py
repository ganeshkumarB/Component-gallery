"""Home grid illustrations: one specimen per component (chosen 2026-12-22 from the user's reference).

Each tile draws just the component's essential element, small and centred, with real words, at its natural size
(320 x 216 box; the featured tile draws it a little larger). Colours come from classes whose values are `--il-*`
variables set per tile tone in gallery.css, so light, dark and the bold tiles (TONE) need no second copy.
The drawings are decorative (aria-hidden): the tile's name is the label. Every component needs one: build.py stops
if a component has no drawing.
"""
import math

W, H = 320, 216

# a few bold tiles, spread through the grid; every other tile is plain
TONE = {"button": "yellow", "palette": "ink", "datepicker": "ink", "rating": "accent", "pricing": "yellow", "modal": "ink",
        "stat": "accent", "empty": "yellow", "timeline": "ink", "notifications": "accent"}


def R(x, y, w, h, rx, c):
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx:g}" class="{c}"/>'


def Ci(cx, cy, r, c):
    return f'<circle cx="{cx:g}" cy="{cy:g}" r="{r:g}" class="{c}"/>'


def Pa(d, c):
    return f'<path d="{d}" class="{c}"/>'


def T(x, y, s, size=13, w=500, c="t-ink", a="middle"):
    return f'<text x="{x:g}" y="{y:g}" font-size="{size}" font-weight="{w}" text-anchor="{a}" class="{c}">{s}</text>'


def btn(x, y, w, h, label, kind="ink", size=14):
    fill = {"ink": "f-ink", "acc": "f-acc", "out": "f-panel s-ink", "ghost": "f-quiet", "panel": "f-panel s-edge"}[kind]
    tc = {"ink": "t-inv", "acc": "t-onacc", "out": "t-ink", "ghost": "t-ink", "panel": "t-ink"}[kind]
    return R(x, y, w, h, 10, fill) + T(x + w / 2, y + h / 2 + size * .36, label, size, 600 if kind in ("ink", "acc") else 500, tc)


def panel(x, y, w, h, rx=10, sh=True):
    return R(x, y, w, h, rx, "f-panel s-edge" + (" sh" if sh else ""))


def chev(x, y, up=False, c="s-mut"):
    return Pa(f"M{x - 4} {y + (2 if up else -2)}l4 {-4 if up else 4} 4 {4 if up else -4}", c)


def check(x, y, c="s-onacc"):
    return Pa(f"M{x - 4.5} {y}l3 3 6-6.5", c)


def box(x, y, on):
    return (R(x, y, 18, 18, 5, "f-acc") + check(x + 9, y + 9)) if on else R(x, y, 18, 18, 5, "f-panel s-edge2")


def star(x, y, s, c):
    p = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        d = s if i % 2 == 0 else s * .45
        p.append(f"{x + d * math.cos(a):.1f} {y + d * math.sin(a):.1f}")
    return f'<path d="M{"L".join(p)}Z" class="{c}"/>'


def av(cx, cy, r, letters, c):
    return Ci(cx, cy, r, f"{c} s-ring") + T(cx, cy + 3.6, letters, 10, 600, "t-white")


D = {}

# ---- Actions ----
D["button"] = btn(84, 88, 78, 40, "Publish") + btn(172, 88, 66, 40, "Cancel", "out")
D["split"] = (R(100, 88, 120, 40, 10, "f-acc") + T(140, 113, "Export", 14, 600, "t-onacc") + Pa("M180 96v24", "s-onacc-soft")
              + chev(200, 108, c="s-onacc"))
D["toolbar"] = (panel(88, 86, 144, 44) + "".join(T(110 + i * 32, 113, g, 15, 700 if g == "B" else 500, "t-ink") for i, g in enumerate("BIU"))
                + R(194, 94, 28, 28, 7, "f-tint") + Pa("M201 108h14M201 103h14M201 113h9", "s-acc"))
D["menu"] = (panel(100, 52, 120, 112) + R(106, 58, 108, 28, 6, "f-tint") + T(116, 77, "Rename", 13, 500, "t-acc", "start")
             + T(116, 107, "Duplicate", 13, 400, "t-ink", "start") + Pa("M106 122h108", "s-line") + T(116, 147, "Delete", 13, 400, "t-bad", "start"))
D["pagination"] = (Pa("M90 102l-5 6 5 6", "s-mut")
                   + "".join((R(100 + i * 32, 92, 28, 32, 8, "f-acc") + T(114 + i * 32, 113, n, 13, 600, "t-onacc")) if n == "2" else T(114 + i * 32, 113, n, 13, 500, "t-ink" if n != "…" else "t-mut")
                             for i, n in enumerate(["1", "2", "3", "…"])) + T(242, 113, "9", 13, 500) + Pa("M258 102l5 6-5 6", "s-mut"))
D["tabs"] = (T(118, 104, "Overview", 13, 600) + T(174, 104, "Activity", 13, 400, "t-mut") + T(228, 104, "Settings", 13, 400, "t-mut")
             + Pa("M88 116h168", "s-line") + Pa("M90 116h56", "s-acc"))
D["stepper"] = (Pa("M118 108h42", "s-acc") + Pa("M160 108h80", "s-quiet") + Ci(118, 108, 9, "f-acc") + check(118, 108) + Ci(160, 108, 9, "f-acc")
                + Ci(202, 108, 8, "f-panel s-edge2") + Ci(240, 108, 8, "f-panel s-edge2") + T(118, 136, "Cart", 11, 500, "t-mut") + T(160, 136, "Ship", 11, 600)
                + T(202, 136, "Pay", 11, 500, "t-mut") + T(240, 136, "Done", 11, 500, "t-mut"))
D["accordion"] = (panel(80, 58, 160, 100) + T(94, 82, "Shipping", 13, 600, "t-ink", "start") + chev(222, 78, True) + T(94, 102, "Arrives in 2–3 days", 12, 400, "t-mut", "start")
                  + Pa("M80 116h160", "s-line") + T(94, 141, "Returns", 13, 500, "t-ink", "start") + chev(222, 137))

# ---- Navigation ----
D["appbar"] = (panel(48, 86, 224, 44) + R(60, 98, 20, 20, 6, "f-acc") + T(88, 113, "Acme", 13, 700, "t-ink", "start") + T(150, 113, "Docs", 12, 500, "t-mut")
               + T(192, 113, "Pricing", 12, 600) + Pa("M174 122h36", "s-acc") + Ci(252, 108, 10, "f-tint"))
D["sidenav"] = (panel(104, 44, 112, 128) + R(110, 52, 100, 26, 6, "f-tint") + T(122, 70, "Home", 13, 600, "t-acc", "start")
                + "".join(T(122, 102 + i * 24, n, 13, 400, "t-mut", "start") for i, n in enumerate(("Projects", "Team", "Settings"))))
D["breadcrumb"] = (T(98, 113, "Home", 13, 400, "t-mut") + Pa("M122 102l5 6-5 6", "s-mut") + T(156, 113, "Projects", 13, 400, "t-mut")
                   + Pa("M190 102l5 6-5 6", "s-mut") + T(220, 113, "Atlas", 13, 600))
D["bottomnav"] = (panel(64, 84, 192, 52, 14) + "".join(Ci(96 + i * 44, 102, 5 if i else 6, "f-acc" if i == 0 else "f-quiet") + T(96 + i * 44, 125, n, 10, 600 if i == 0 else 500, "t-acc" if i == 0 else "t-mut")
                                                     for i, n in enumerate(("Home", "Search", "Inbox", "Me"))))
D["palette"] = (panel(72, 52, 176, 112) + Ci(90, 74, 5, "f-none s-mut") + Pa("M94 78l4 4", "s-mut") + T(106, 79, "Search commands…", 12, 400, "t-mut", "start")
                + Pa("M72 92h176", "s-line") + R(78, 100, 164, 26, 6, "f-tint") + T(88, 117, "New project", 12, 600, "t-acc", "start") + T(232, 117, "⌘N", 11, 500, "t-acc", "end")
                + T(88, 147, "Invite people", 12, 400, "t-ink", "start") + T(232, 147, "⌘I", 11, 500, "t-mut", "end"))

# ---- Forms ----
D["input"] = (T(96, 82, "Email", 12, 600, "t-ink", "start") + R(94, 90, 132, 38, 9, "f-panel s-acc2") + T(108, 114, "you@acme.com", 13, 400, "t-ink", "start")
              + T(96, 146, "We’ll never share it.", 11, 400, "t-mut", "start"))
D["searchbar"] = (R(76, 88, 168, 40, 20, "f-panel s-edge2 sh") + Ci(98, 106, 6, "f-none s-mut") + Pa("M102.5 110.5l4 4", "s-mut") + T(114, 113, "Search", 13, 400, "t-mut", "start")
                  + R(206, 98, 28, 20, 5, "f-quiet") + T(220, 112, "⌘K", 10, 600, "t-mut"))
D["number"] = (R(104, 88, 112, 40, 10, "f-panel s-edge2") + Pa("M116 108h10", "s-mut") + T(160, 113, "12", 15, 600) + R(178, 94, 30, 28, 7, "f-acc") + Pa("M187 108h12M193 102v12", "s-onacc"))
D["select"] = (R(104, 64, 112, 34, 8, "f-panel s-edge2") + T(116, 85, "Monthly", 13, 500, "t-ink", "start") + chev(201, 81) + panel(104, 104, 112, 60, 8)
               + R(108, 108, 104, 24, 5, "f-tint") + T(116, 124, "Monthly", 12, 600, "t-acc", "start") + check(200, 120, "s-acc") + T(116, 152, "Yearly", 12, 400, "t-mut", "start"))
D["tags"] = (R(70, 86, 180, 44, 10, "f-panel s-edge2") + R(80, 95, 72, 26, 13, "f-tint") + T(92, 112, "Design", 12, 600, "t-acc", "start") + Pa("M138 104l6 6m0-6l-6 6", "s-acc")
             + R(158, 95, 76, 26, 13, "f-tint") + T(170, 112, "Research", 12, 600, "t-acc", "start") + Pa("M244 98v20", "s-acc"))
D["phone"] = (R(70, 88, 64, 40, 10, "f-panel s-edge2") + T(92, 113, "+91", 13, 600) + chev(120, 106) + R(140, 88, 110, 40, 10, "f-panel s-edge2")
              + T(152, 113, "98765 43210", 13, 400, "t-ink", "start"))
D["code"] = "".join(R(82 + i * 28, 86, 22, 40, 7, "f-panel " + ("s-acc2" if i == 3 else "s-edge2")) + (T(93 + i * 28, 112, d, 16, 600) if d.strip() else "")
                    for i, d in enumerate("482   ")) + Pa("M175 98v16", "s-acc")
D["datepicker"] = (T(160, 70, "May 2024", 12, 600) + "".join(R(103 + c * 17, 80 + r * 17, 13, 13, 3.5, "f-acc" if (r, c) == (1, 3) else "f-quiet")
                                                             for r in range(4) for c in range(7)))
D["time"] = (T(136, 116, "09:30", 28, 700) + R(196, 88, 48, 40, 9, "f-quiet") + R(199, 91, 42, 17, 6, "f-panel") + T(220, 104, "AM", 10, 600)
             + T(220, 122, "PM", 10, 500, "t-mut"))
D["colorpicker"] = ('<defs><linearGradient id="il-cp-h" x2="1"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#3846e0"/></linearGradient>'
                    '<linearGradient id="il-cp-v" y2="1"><stop offset="0" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000"/></linearGradient>'
                    '<linearGradient id="il-cp-r" x2="1"><stop offset="0" stop-color="#f43f5e"/><stop offset=".33" stop-color="#22c55e"/><stop offset=".66" stop-color="#3b82f6"/><stop offset="1" stop-color="#f43f5e"/></linearGradient></defs>'
                    '<rect x="104" y="52" width="112" height="70" rx="8" fill="url(#il-cp-h)"/><rect x="104" y="52" width="112" height="70" rx="8" fill="url(#il-cp-v)"/>'
                    '<rect x="104" y="132" width="112" height="8" rx="4" fill="url(#il-cp-r)"/>'
                    + Ci(186, 74, 6, "f-none s-white") + Ci(178, 136, 6, "f-white s-edge") + R(104, 150, 18, 18, 5, "f-acc") + T(130, 164, "#3846E0", 12, 500, "t-ink", "start"))
D["password"] = (R(88, 70, 144, 38, 9, "f-panel s-acc2") + "".join(Ci(104 + i * 12, 89, 3.5, "f-ink") for i in range(7)) + T(220, 93, "Show", 11, 600, "t-acc", "end")
                 + "".join(R(88 + i * 37.3, 118, 32, 5, 2.5, "f-ok" if i < 3 else "f-quiet") for i in range(4)) + T(88, 142, "Strong", 11, 600, "t-ok", "start")
                 + T(232, 142, "3 of 4 rules", 11, 400, "t-mut", "end"))
D["checkbox"] = box(120, 86, True) + T(146, 100, "Email", 13, 500, "t-ink", "start") + box(120, 116, False) + T(146, 130, "SMS", 13, 400, "t-mut", "start")
D["radio"] = (Ci(129, 95, 9, "f-acc") + Ci(129, 95, 3.5, "f-white") + T(146, 100, "Monthly", 13, 500, "t-ink", "start") + Ci(129, 125, 8.5, "f-panel s-edge2")
              + T(146, 130, "Yearly", 13, 400, "t-mut", "start"))
D["toggle"] = (R(136, 78, 48, 26, 13, "f-acc") + Ci(171, 91, 10, "f-white") + R(136, 114, 48, 26, 13, "f-quiet") + Ci(149, 127, 10, "f-white sh"))
D["segmented"] = (R(82, 88, 156, 40, 11, "f-quiet") + R(134, 92, 52, 32, 8, "f-panel sh") + T(108, 113, "Day", 12, 500, "t-mut") + T(160, 113, "Week", 12, 600)
                  + T(212, 113, "Month", 12, 500, "t-mut"))
D["chips"] = (R(88, 92, 44, 32, 16, "f-ink") + T(110, 112, "All", 12, 600, "t-inv") + R(138, 92, 66, 32, 16, "f-panel s-edge2") + T(171, 112, "Design", 12, 500)
              + R(210, 92, 54, 32, 16, "f-panel s-edge2") + T(237, 112, "Code", 12, 500))
D["rating"] = "".join(star(112 + i * 24, 106, 9, "f-acc" if i < 4 else "f-none s-acc") for i in range(5)) + T(160, 136, "4.0 · 128 reviews", 11, 500, "t-mut")
D["slider"] = (R(80, 110, 160, 6, 3, "f-quiet") + R(80, 110, 102, 6, 3, "f-acc") + Ci(182, 113, 10, "f-white s-edge sh") + R(167, 76, 30, 22, 6, "f-ink")
               + T(182, 91, "64", 11, 600, "t-inv") + Pa("M178 98l4 5 4-5z", "f-ink"))
D["upload"] = (R(88, 56, 144, 104, 12, "f-none s-dash") + Ci(160, 92, 16, "f-tint") + Pa("M160 99V85M154 90l6-6 6 6", "s-acc")
               + T(160, 128, "Drop files here", 12, 600) + T(160, 144, "or browse", 11, 400, "t-acc"))
D["form"] = (T(104, 66, "Name", 11, 600, "t-ink", "start") + R(102, 72, 116, 28, 7, "f-panel s-edge2") + T(112, 90, "Priya Nair", 12, 400, "t-ink", "start")
             + T(104, 118, "Email", 11, 600, "t-ink", "start") + R(102, 124, 116, 28, 7, "f-panel s-edge2") + T(112, 142, "priya@acme.co", 12, 400, "t-mut", "start")
             + btn(102, 160, 60, 28, "Submit", "acc", 12))

# ---- Surfaces ----
D["card"] = (panel(104, 40, 112, 136, 12) + R(110, 46, 100, 62, 8, "f-tint") + Pa("M118 100l20-22 16 14 12-10 20 18", "s-acc-soft") + Ci(190, 64, 6, "f-acc")
             + T(114, 128, "Weekend in Goa", 12, 600, "t-ink", "start") + T(114, 146, "3 nights · ₹18k", 11, 400, "t-mut", "start") + T(114, 166, "Book", 11, 600, "t-acc", "start"))
D["pricing"] = (panel(108, 38, 104, 140, 12) + T(122, 62, "Pro", 12, 600, "t-mut", "start") + T(122, 92, "$12", 26, 700, "t-ink", "start") + T(170, 92, "/mo", 11, 500, "t-mut", "start")
                + "".join(check(126, 110 + i * 16, "s-acc") + T(136, 114 + i * 16, n, 11, 400, "t-ink", "start") for i, n in enumerate(("10 projects", "Analytics")))
                + btn(120, 144, 80, 24, "Choose", "ink", 12))
D["testimonial"] = (panel(76, 52, 168, 112, 12) + T(90, 86, "“", 34, 700, "t-acc", "start") + T(90, 100, "Setup took one afternoon.", 12, 500, "t-ink", "start")
                    + T(90, 116, "We never looked back.", 12, 500, "t-ink", "start") + Ci(101, 142, 11, "f-av1") + T(101, 146, "PN", 9, 700, "t-white")
                    + T(120, 140, "Priya Nair", 11, 600, "t-ink", "start") + T(120, 153, "Ops lead, Northwind", 10, 400, "t-mut", "start"))
D["video"] = (R(72, 46, 176, 110, 12, "f-scrim") + Ci(160, 94, 18, "f-panel") + Pa("M155 85l14 9-14 9z", "f-ink")
              + R(86, 138, 148, 4, 2, "f-quiet") + R(86, 138, 56, 4, 2, "f-acc") + Ci(142, 140, 5, "f-acc") + T(86, 172, "1:24 / 4:05", 11, 500, "t-mut", "start"))
D["audio"] = (panel(64, 78, 192, 60, 14) + Ci(92, 108, 15, "f-acc") + Pa("M88 101l11 7-11 7z", "t-onacc")
              + "".join(R(118 + i * 7, 108 - h / 2, 3, h, 1.5, "f-acc" if i < 7 else "f-quiet") for i, h in enumerate((10, 20, 14, 26, 18, 30, 12, 22, 16, 26, 10, 20, 14, 8)))
              + T(244, 112, "2:10", 11, 500, "t-mut", "end"))
D["carousel"] = (R(78, 70, 40, 64, 8, "f-quiet") + R(202, 70, 40, 64, 8, "f-quiet") + panel(110, 58, 100, 88, 10) + R(116, 64, 88, 52, 6, "f-tint")
                 + T(120, 134, "Slide 2 of 5", 11, 500, "t-ink", "start") + R(148, 160, 14, 5, 2.5, "f-acc") + Ci(170, 162.5, 2.5, "f-quiet") + Ci(178, 162.5, 2.5, "f-quiet"))
D["lightbox"] = (R(56, 38, 208, 140, 14, "f-scrim") + R(96, 54, 128, 92, 8, "f-tint") + Pa("M104 138l30-34 22 22 16-14 44 26", "s-acc-soft") + Ci(196, 76, 7, "f-acc")
                 + Ci(246, 56, 10, "f-white") + Pa("M242 52l8 8m0-8l-8 8", "s-dark") + T(160, 166, "IMG_2048.jpg", 11, 500, "t-white"))
D["table"] = (panel(72, 58, 176, 100, 10) + T(86, 80, "Name", 11, 600, "t-mut", "start") + T(186, 80, "Status", 11, 600, "t-mut", "start") + Pa("M72 90h176", "s-line")
              + T(86, 112, "Atlas", 12, 500, "t-ink", "start") + R(184, 100, 48, 18, 9, "f-okbg") + T(208, 113, "Active", 10, 600, "t-ok")
              + Pa("M72 124h176", "s-line") + T(86, 146, "Beacon", 12, 500, "t-ink", "start") + R(184, 134, 48, 18, 9, "f-quiet") + T(208, 147, "Draft", 10, 600, "t-mut"))
D["modal"] = (panel(84, 56, 152, 104, 12) + T(100, 84, "Delete project?", 13, 700, "t-ink", "start") + T(100, 104, "This can’t be undone.", 11, 400, "t-mut", "start")
              + btn(128, 122, 50, 26, "Cancel", "ghost", 11) + R(184, 122, 40, 26, 8, "f-bad") + T(204, 139, "Delete", 11, 600, "t-white"))
D["drawer"] = (R(64, 44, 192, 128, 12, "f-quiet") + panel(156, 44, 100, 128, 12) + T(168, 68, "Filters", 13, 700, "t-ink", "start")
               + "".join(box(168, 82 + i * 26, i < 2) + T(194, 96 + i * 26, n, 11, 500 if i < 2 else 400, "t-ink" if i < 2 else "t-mut", "start") for i, n in enumerate(("Open", "Mine", "Closed"))))
D["popover"] = (panel(98, 52, 124, 56, 10) + T(112, 74, "Copy link", 12, 600, "t-ink", "start") + T(112, 92, "Anyone with it can view", 10, 400, "t-mut", "start")
                + Pa("M154 108l6 7 6-7z", "f-panel") + btn(130, 124, 60, 32, "Share", "acc", 12))
D["alert"] = (panel(64, 80, 192, 56, 10, False) + R(64, 80, 4, 56, 2, "f-bad") + Ci(90, 108, 10, "f-badbg") + T(90, 112, "!", 12, 800, "t-bad")
              + T(108, 104, "Payment failed", 12, 700, "t-ink", "start") + T(108, 121, "Update your card to continue.", 10, 400, "t-mut", "start"))
D["toast"] = R(96, 90, 128, 34, 8, "f-ink sh2") + Pa("M110 107l3.5 3.5 6.5-7", "s-ok") + T(128, 111, "Changes saved", 12, 500, "t-inv", "start")

# ---- Display ----
D["badge"] = (R(88, 94, 64, 26, 13, "f-okbg") + Ci(101, 107, 3.5, "f-ok") + T(110, 111, "Active", 11, 600, "t-ok", "start") + R(158, 94, 50, 26, 13, "f-quiet")
              + T(183, 111, "Draft", 11, 600, "t-mut") + R(214, 94, 26, 26, 13, "f-acc") + T(227, 111, "3", 11, 700, "t-onacc"))
D["avatar"] = (av(122, 108, 17, "AB", "f-av1") + av(144, 108, 17, "CD", "f-av2") + av(166, 108, 17, "EF", "f-av4") + av(188, 108, 17, "+4", "f-av3"))
D["stat"] = (panel(104, 60, 112, 96, 10) + T(116, 82, "Revenue", 11, 500, "t-mut", "start") + T(116, 106, "$48.2k", 18, 700, "t-ink", "start")
             + T(204, 82, "+12%", 10, 700, "t-ok", "end") + Pa("M116 140l14-5 12 3 14-8 14 4 14-9 16 3", "s-ok2"))
D["tooltip"] = (R(124, 64, 72, 30, 7, "f-ink") + T(160, 84, "Save · ⌘S", 11, 600, "t-inv") + Pa("M154 94l6 7 6-7z", "f-ink") + btn(128, 112, 64, 34, "Save", "panel", 13))
D["coachmark"] = (R(76, 68, 64, 34, 9, "f-panel s-edge2") + T(108, 89, "Export", 12, 500) + R(71, 63, 74, 44, 13, "f-none s-acc2") + panel(132, 112, 120, 62, 10)
                  + Pa("M150 112l8-8 8 8z", "f-panel") + T(144, 134, "New: export to CSV", 11, 600, "t-ink", "start") + T(144, 158, "Got it", 11, 700, "t-acc", "start")
                  + T(240, 158, "1/3", 10, 500, "t-mut", "end"))
D["loader"] = (Ci(124, 108, 12, "f-none s-quiet") + Pa("M124 96a12 12 0 0 1 12 12", "s-acc") + R(150, 105, 64, 6, 3, "f-quiet") + R(150, 105, 38, 6, 3, "f-acc")
               + T(150, 132, "Uploading…", 11, 500, "t-mut", "start"))
D["meter"] = (T(92, 94, "Storage", 12, 600, "t-ink", "start") + T(228, 94, "7.2 of 10 GB", 11, 400, "t-mut", "end") + R(92, 104, 136, 10, 5, "f-quiet")
              + R(92, 104, 98, 10, 5, "f-acc") + T(92, 134, "72% used", 11, 500, "t-mut", "start"))
D["countdown"] = ("".join(R(84 + i * 54, 74, 44, 48, 9, "f-panel s-edge2") + T(106 + i * 54, 106, n, 20, 700) + T(106 + i * 54, 138, l, 10, 500, "t-mut")
                          for i, (n, l) in enumerate((("02", "days"), ("14", "hours"), ("36", "min")))) + T(160, 164, "Ends 4 Mar, 18:00", 11, 500, "t-mut"))
D["empty"] = (Ci(160, 78, 20, "f-quiet") + Pa("M151 78h18M160 69v18", "s-ink") + T(160, 122, "No projects yet", 13, 700) + T(160, 140, "Create one to get started.", 11, 400, "t-mut")
              + btn(118, 152, 84, 28, "New project", "ink", 11))

# ---- Data ----
D["filter"] = (R(76, 86, 118, 32, 16, "f-tint") + T(90, 106, "Status: Active", 12, 600, "t-acc", "start") + Pa("M178 98l6 6m0-6l-6 6", "s-acc")
               + R(200, 86, 44, 32, 16, "f-none s-dash") + Pa("M216 102h12M222 96v12", "s-mut") + T(160, 142, "12 of 48 results", 11, 500, "t-mut"))
D["bulk"] = (R(58, 90, 204, 38, 10, "f-ink sh2") + T(72, 114, "3 selected", 12, 600, "t-inv", "start") + T(186, 114, "Archive", 12, 500, "t-invmut")
             + T(250, 114, "Delete", 12, 600, "t-badinv", "end"))
D["tree"] = (chev(98, 72) + T(108, 76, "src", 12, 600, "t-ink", "start") + Pa("M98 84v56", "s-line") + chev(114, 98) + T(124, 102, "components", 12, 500, "t-ink", "start")
             + R(116, 112, 104, 24, 6, "f-tint") + T(128, 128, "Button.tsx", 12, 600, "t-acc", "start") + T(124, 154, "index.ts", 12, 400, "t-mut", "start"))
D["description"] = "".join(T(100, 80 + i * 28, k, 12, 400, "t-mut", "start") + T(220, 80 + i * 28, v, 12, 600, "t-ink", "end") + (Pa(f"M100 {90 + i * 28}h120", "s-line") if i < 2 else "")
                           for i, (k, v) in enumerate((("Plan", "Pro"), ("Seats", "12"), ("Renews", "4 Mar"))))
D["list"] = "".join(Ci(104, 74 + i * 32, 11, ("f-av1", "f-av4", "f-av2")[i]) + T(124, 72 + i * 32, n, 12, 600, "t-ink", "start") + T(124, 86 + i * 32, r, 10, 400, "t-mut", "start")
                    + T(222, 78 + i * 32, t, 10, 500, "t-mut", "end") for i, (n, r, t) in enumerate((("Priya Nair", "Design lead", "2m"), ("Marcus Lee", "Engineer", "1h"), ("Ana Ruiz", "PM", "3h"))))
D["timeline"] = (Pa("M110 72v72", "s-quiet") + "".join(Ci(110, 72 + i * 36, 6, "f-acc" if i == 2 else "f-panel s-edge2") + T(126, 76 + i * 36, n, 12, 600 if i == 2 else 500, "t-ink", "start")
                                                      + T(222, 76 + i * 36, t, 10, 400, "t-mut", "end") for i, (n, t) in enumerate((("Created", "Mon"), ("Reviewed", "Tue"), ("Shipped", "Today")))))
D["calendar"] = ("".join(T(104 + i * 56, 62, d, 11, 600, "t-mut") for i, d in enumerate(("Mon", "Tue", "Wed")))
                 + "".join(Pa(f"M{132 + i * 56} 72v96", "s-line") for i in range(2)) + R(80, 80, 48, 34, 6, "f-tint") + Pa("M80 84v26", "s-acc")
                 + T(88, 101, "Sync", 11, 600, "t-acc", "start") + R(136, 108, 48, 46, 6, "f-acc") + T(144, 129, "Review", 11, 600, "t-onacc", "start")
                 + R(192, 90, 48, 34, 6, "f-tint") + Pa("M192 94v26", "s-acc") + T(200, 111, "1:1", 11, 600, "t-acc", "start"))

# ---- Workflows ----
D["chat"] = (R(78, 64, 112, 32, 14, "f-quiet") + T(92, 84, "Is it live yet?", 12, 400, "t-ink", "start") + R(140, 104, 104, 32, 14, "f-acc")
             + T(154, 124, "Shipping now", 12, 500, "t-onacc", "start") + T(242, 152, "Read 10:42", 10, 400, "t-mut", "end"))
D["composer"] = (R(70, 84, 180, 48, 12, "f-panel s-edge2 sh") + T(84, 113, "Write a reply…", 12, 400, "t-mut", "start") + R(208, 94, 32, 28, 8, "f-acc")
                 + Pa("M217 108h14M226 102l6 6-6 6", "s-onacc"))
D["comments"] = (Ci(96, 82, 12, "f-av1") + T(96, 86, "PN", 9, 700, "t-white") + T(116, 80, "Priya", 12, 700, "t-ink", "start") + T(156, 80, "2m", 10, 400, "t-mut", "start")
                 + T(116, 98, "Looks good to me.", 12, 400, "t-ink", "start") + T(116, 120, "Reply", 11, 600, "t-acc", "start") + T(154, 120, "Resolve", 11, 600, "t-mut", "start")
                 + Pa("M96 100v34", "s-line") + Ci(116, 146, 9, "f-av2") + T(132, 150, "Ana", 11, 600, "t-ink", "start"))
D["notifications"] = (Pa("M152 82a8 8 0 0 1 16 0c0 9 4 11 4 11h-24s4-2 4-11M157 98a3 3 0 0 0 6 0", "s-ink") + R(166, 70, 18, 14, 7, "f-bad") + T(175, 81, "3", 9, 700, "t-white")
                      + panel(92, 112, 136, 40, 9) + Ci(110, 132, 7, "f-acc") + T(124, 129, "New comment", 11, 600, "t-ink", "start") + T(124, 143, "on Atlas · 2m", 10, 400, "t-mut", "start"))
D["inline"] = (T(100, 82, "Project name", 11, 500, "t-mut", "start") + R(98, 90, 124, 34, 8, "f-panel s-acc2") + T(110, 112, "Atlas v2", 13, 500, "t-ink", "start")
               + Pa("M163 99v16", "s-acc") + R(166, 132, 26, 24, 7, "f-acc") + check(179, 144) + R(196, 132, 26, 24, 7, "f-panel s-edge2") + Pa("M205 140l8 8m0-8l-8 8", "s-mut"))
D["permissions"] = ("".join(T(170 + i * 34, 72, h, 10, 600, "t-mut") for i, h in enumerate(("View", "Edit")))
                    + "".join(T(98, 102 + r * 30, n, 12, 500, "t-ink", "start") + box(161, 89 + r * 30, True) + box(195, 89 + r * 30, r == 0)
                              for r, n in enumerate(("Owner", "Editor", "Guest"))))
D["signature"] = (panel(72, 52, 176, 112, 12) + T(88, 76, "Sign here", 11, 500, "t-mut", "start")
                  + Pa("M92 128c10-26 18-36 23-36s3 34 11 34 10-16 16-16 5 13 14 13 12-9 22-9 12 6 30 6", "s-acc") + Pa("M88 142h144", "s-line"))
D["megamenu"] = (panel(56, 44, 208, 128, 12) + T(72, 68, "Products", 12, 600, "t-ink", "start") + T(134, 68, "Docs", 12, 500, "t-mut", "start") + T(172, 68, "Pricing", 12, 500, "t-mut", "start")
                 + Pa("M56 80h208", "s-line") + "".join(T(x, 104, h, 10, 500, "t-mut", "start") + T(x, 124, a, 12, 500, "t-ink", "start") + T(x, 144, b, 12, 500, "t-ink", "start")
                                                       for x, h, a, b in ((72, "Build", "Editor", "Templates"), (150, "Run", "Hosting", "Analytics")))
                 + R(214, 92, 38, 62, 8, "f-tint"))
D["files"] = (panel(64, 44, 192, 128, 12) + "".join(R(78, 60 + r * 34, 22, 22, 6, "f-tint" if r else "f-acc") + T(110, 75 + r * 34, n, 12, 600 if not r else 500, "t-ink", "start")
                                                    + T(242, 75 + r * 34, s, 11, 400, "t-mut", "end") + (Pa(f"M78 {89 + r * 34}h164", "s-line") if r < 2 else "")
                                                    for r, (n, s) in enumerate((("Brand", "12 items"), ("Brief.pdf", "240 KB"), ("Logo.svg", "18 KB")))))
D["seats"] = (R(100, 40, 120, 8, 4, "f-quiet") + "".join(R(84 + c * 26, 62 + r * 26, 20, 20, 6, "f-acc" if (r, c) in ((1, 2), (1, 3)) else "f-quiet" if (r, c) in ((0, 5), (2, 0), (3, 4)) else "f-panel s-edge")
                                                         for r in range(4) for c in range(6)))
D["gantt"] = (panel(56, 48, 208, 120, 12) + Pa("M112 48v120M150 48v120M188 48v120M226 48v120", "s-line") + R(70, 66, 76, 16, 8, "f-acc") + R(118, 92, 92, 16, 8, "f-tint s-acc")
              + R(164, 118, 62, 16, 8, "f-quiet") + R(198, 144, 52, 16, 8, "f-quiet") + Pa("M170 48v120", "s-acc"))
D["diff"] = (panel(56, 50, 208, 116, 12) + Pa("M160 50v116", "s-line") + R(57, 96, 102, 24, 0, "f-quiet") + R(161, 96, 102, 24, 0, "f-tint")
             + "".join(R(84, y, w, 6, 3, "f-quiet") + R(188, y, w, 6, 3, "f-quiet") for y, w in ((70, 56), (140, 44)))
             + T(70, 113, "−", 14, 700, "t-mut") + T(84, 112, "14 days", 12, 500, "t-mut", "start") + Pa("M84 108h42", "s-mut")
             + T(174, 113, "+", 14, 700, "t-ink") + T(188, 112, "30 days", 12, 600, "t-ink", "start") + Pa("M188 116h43", "s-acc"))
D["orgchart"] = (Pa("M160 82v22M92 126v-22h136v22M160 104v22", "s-line") + panel(116, 46, 88, 36, 10) + T(160, 69, "Director", 12, 600)
                 + "".join(panel(x - 32, 126, 64, 34, 10) + T(x, 148, n, 12, 500) for x, n in ((92, "Design"), (160, "Build"), (228, "Support"))))
D["mindmap"] = (Pa("M126 108C106 108 112 68 92 68M126 108C106 108 112 148 92 148M194 108c20 0 14-40 34-40M194 108c20 0 14 40 34 40", "s-acc")
                + R(118, 90, 84, 36, 18, "f-ink") + T(160, 113, "Launch", 13, 600, "t-inv")
                + "".join(T(x, y, n, 12, 500, "t-ink", a) for x, y, n, a in ((86, 72, "Budget", "end"), (86, 152, "Team", "end"), (234, 72, "Site", "start"), (234, 152, "Press", "start"))))
D["weather"] = (T(84, 118, "18°", 46, 600, "t-ink", "start") + T(86, 144, "Light rain", 13, 500, "t-mut", "start") + Ci(196, 88, 15, "f-acc")
                + Pa("M186 128h40a15 15 0 0 0 1-30 22 22 0 0 0-42 5 13 13 0 0 0 1 25z", "f-panel s-edge2") + Pa("M194 138l-4 9M208 138l-4 9M222 138l-4 9", "s-acc"))
D["mappins"] = (R(68, 44, 184, 128, 12, "f-quiet") + Pa("M68 128c40-22 74 10 108-8s46-34 76-30M132 44c-6 42 16 78 8 128", "s-line")
                + "".join(Pa(f"M{x} {y}s15-14 15-26a15 15 0 0 0-30 0c0 12 15 26 15 26z", c) + Ci(x, y - 26, 5, "f-panel") for x, y, c in ((108, 108, "f-ink"), (176, 136, "f-acc"), (222, 92, "f-ink"))))
D["chart"] = (panel(62, 34, 196, 132, 12) + R(80, 50, 52, 8, 4, "f-quiet") + T(80, 82, "2,306", 20, 700, "", "start")
              + "".join(R(84 + i * 27, 150 - h, 16, h, 4, "f-acc" if i == 5 else "f-tint") for i, h in enumerate((22, 30, 38, 34, 46, 58))) + R(78, 150, 164, 1.5, 0, "f-quiet"))
D["datagrid"] = (panel(58, 40, 204, 122, 12) + R(58, 40, 204, 26, 12, "f-quiet") + "".join(R(58, 66 + i * 32, 204, 1.5, 0, "f-quiet") for i in range(1, 3)) + "".join(R(x, 66, 1.5, 96, 0, "f-quiet") for x in (124, 194))
                 + "".join(R(72, 78 + i * 32, w, 8, 4, "f-quiet") for i, w in enumerate((38, 30, 34))) + R(124, 98, 71, 32, 3, "f-tint s-acc") + T(182, 119, "£48", 13, 600, "", "end") + T(182, 87, "£320", 12, 500, "", "end") + T(182, 151, "£210", 12, 500, "", "end") + "".join(R(208, 78 + i * 32, w, 8, 4, "f-quiet") for i, w in enumerate((36, 28, 40))))
D["approval"] = (panel(72, 34, 176, 132, 12) + "".join(R(103, y, 2, 18, 1, "f-acc" if i == 0 else "f-quiet") for i, y in enumerate((68, 106)))
                 + "".join(Ci(104, 58 + i * 38, 11, c) for i, c in enumerate(("f-acc", "f-tint s-acc", "f-quiet"))) + check(104, 58) + Ci(104, 96, 3.5, "f-acc")
                 + "".join(R(126, 50 + i * 38, w, 7, 3.5, "f-ink" if i < 2 else "f-quiet") + R(126, 61 + i * 38, w - 18, 5, 2.5, "f-quiet") for i, w in enumerate((58, 66, 52)))
                 + T(234, 61, "Approved", 9, 600, "t-mut", "end") + T(234, 99, "Waiting", 9, 600, "t-mut", "end"))
D["rules"] = (T(66, 62, "When", 14, 700, "", "start") + "".join(R(66 + x, y, w, 24, 7, "f-panel s-line") + R(76 + x, y + 9, w - 34, 6, 3, "f-quiet") + chev(52 + x + w, y + 12) for y in (74, 104) for x, w in ((0, 76), (82, 60)))
              + R(214, 74, 40, 24, 7, "f-tint s-acc") + T(234, 90, "£500", 11, 600) + R(214, 104, 40, 24, 7, "f-panel s-line") + R(222, 113, 24, 6, 3, "f-quiet") + T(66, 156, "Then", 14, 700, "", "start") + R(108, 142, 104, 22, 7, "f-acc") + T(160, 157, "Ask Mateo", 11, 600, "t-onacc"))
D["mapper"] = ("".join(R(56, 44 + i * 40, 66, 28, 8, "f-panel s-line") + R(68, 55 + i * 40, w, 6, 3, "f-quiet") for i, w in enumerate((40, 30, 36)))
               + "".join(R(198, 44 + i * 40, 66, 28, 8, "f-tint s-acc") + R(210, 55 + i * 40, w, 6, 3, "f-acc") for i, w in enumerate((30, 42, 34)))
               + "".join(Pa(f"M128 {58 + a * 40}C160 {58 + a * 40} 160 {58 + b * 40} 192 {58 + b * 40}", "s-acc") for a, b in ((0, 1), (1, 0), (2, 2))) + "".join(Ci(x, 58 + i * 40, 3.5, "f-acc") for x in (126, 194) for i in range(3)))
D["savebar"] = (panel(72, 40, 176, 128, 12) + R(90, 58, 64, 8, 4, "f-quiet") + R(90, 74, 140, 18, 5, "f-tint s-acc") + R(90, 100, 140, 12, 5, "f-quiet")
                + R(60, 126, 200, 36, 18, "f-ink sh2") + Ci(78, 144, 3.5, "f-acc") + T(90, 148, "2 unsaved", 12, 600, "t-inv", "start") + R(196, 133, 56, 22, 11, "f-panel") + T(224, 148, "Save", 11, 600))
D["cropper"] = (R(84, 44, 152, 128, 10, "f-quiet") + R(112, 66, 96, 84, 2, "f-tint s-acc") + Pa("M144 66v84M176 66v84M112 94h96M112 122h96", "s-acc2")
                + "".join(R(x - 4, y - 4, 8, 8, 2, "f-panel s-acc") for x in (112, 208) for y in (66, 150)))
D["cart"] = (panel(72, 46, 176, 124, 12) + R(86, 60, 32, 32, 8, "f-tint") + T(128, 74, "Desk lamp", 12, 600, "t-ink", "start") + T(128, 89, "Qty 2", 11, 400, "t-mut", "start")
             + T(234, 80, "$48", 12, 600, "t-ink", "end") + Pa("M86 104h148", "s-line") + T(86, 126, "Total", 12, 500, "t-mut", "start") + T(234, 126, "$96", 14, 700, "t-ink", "end")
             + btn(86, 136, 148, 24, "Checkout", "ink", 12))
D["invoice"] = (panel(88, 34, 144, 148, 8) + T(102, 58, "Invoice", 13, 700, "t-ink", "start") + R(184, 46, 36, 16, 8, "f-okbg") + T(202, 58, "Paid", 9, 600, "t-ok")
                + T(102, 74, "INV-0042", 10, 400, "t-mut", "start") + Pa("M102 86h116", "s-line")
                + "".join(T(102, 104 + i * 18, n, 11, 400, "t-ink", "start") + T(218, 104 + i * 18, v, 11, 500, "t-ink", "end") for i, (n, v) in enumerate((("Design", "$900"), ("Hosting", "$60"))))
                + Pa("M102 134h116", "s-line") + T(102, 156, "Total", 11, 500, "t-mut", "start") + T(218, 157, "$960", 14, 700, "t-ink", "end"))
D["ticket"] = (panel(60, 66, 200, 84, 12) + Pa("M196 72v72", "s-dash") + T(76, 92, "Design Day", 13, 700, "t-ink", "start") + T(76, 110, "Sat 14 Jun · 10:00", 11, 400, "t-mut", "start")
               + T(76, 134, "Row C · Seat 12", 11, 500, "t-ink", "start") + "".join(R(208 + i * 6, 84, 3 if i % 3 else 4.5, 36, 0, "f-ink") for i in range(7)) + T(228, 136, "A7K2", 10, 600, "t-mut"))
D["consent"] = (panel(60, 70, 200, 76, 12) + T(76, 96, "We use cookies", 13, 700, "t-ink", "start") + T(76, 112, "Only if you say yes.", 11, 400, "t-mut", "start")
                + btn(140, 120, 52, 20, "Reject", "out", 11) + btn(198, 120, 52, 20, "Accept", "out", 11))
D["settings"] = (panel(68, 50, 184, 116, 12) + T(84, 78, "Email digest", 12, 600, "t-ink", "start") + T(84, 93, "Weekly, on Mondays", 10, 400, "t-mut", "start")
                 + R(200, 72, 36, 20, 10, "f-acc") + Ci(226, 82, 7, "f-white") + Pa("M68 108h184", "s-line")
                 + T(84, 132, "Two-step sign in", 12, 600, "t-ink", "start") + T(84, 147, "Off", 10, 400, "t-mut", "start") + R(200, 126, 36, 20, 10, "f-quiet") + Ci(210, 136, 7, "f-white sh"))
D["compare"] = (panel(72, 44, 176, 128, 10) + T(86, 66, "Features", 10, 600, "t-mut", "start") + T(176, 66, "Free", 11, 600) + T(220, 66, "Pro", 11, 700, "t-acc")
                + R(200, 50, 40, 116, 6, "f-tint") + Pa("M72 76h176", "s-line")
                + "".join(T(86, 98 + r * 24, n, 11, 500, "t-ink", "start") + (check(176, 94 + r * 24, "s-mut") if r == 0 else Pa(f"M171 {94 + r * 24}h10", "s-mut")) + check(220, 94 + r * 24, "s-acc")
                          for r, n in enumerate(("Projects", "Exports", "SSO"))))
D["richtext"] = (panel(60, 86, 200, 44, 10) + T(82, 114, "B", 15, 700) + R(98, 94, 28, 28, 6, "f-tint") + T(112, 114, "I", 15, 600, "t-acc") + T(142, 114, "U", 15, 500)
                 + Pa("M162 96v24", "s-line") + Pa("M176 102h20M176 108h14M176 114h20", "s-mut") + Pa("M214 102h20M218 108h12M214 114h20", "s-mut"))
D["onboarding"] = (panel(84, 44, 152, 128, 12) + T(98, 68, "Get started", 13, 700, "t-ink", "start") + T(222, 68, "2 of 4", 11, 500, "t-mut", "end")
                   + R(98, 78, 124, 5, 2.5, "f-quiet") + R(98, 78, 62, 5, 2.5, "f-acc")
                   + "".join((Ci(106, 104 + i * 22, 7, "f-acc") + check(106, 104 + i * 22) if i < 2 else Ci(106, 104 + i * 22, 6.5, "f-panel s-edge2"))
                             + T(122, 108 + i * 22, n, 12, 400 if i < 2 else 600, "t-mut" if i < 2 else "t-ink", "start") for i, n in enumerate(("Create a workspace", "Invite your team", "Connect a tool"))))
D["flow"] = (Pa("M160 76v30M112 124v-18h96v18", "s-line") + panel(112, 40, 96, 36, 10) + R(122, 51, 14, 14, 4, "f-acc") + T(144, 63, "Trigger", 12, 600, "t-ink", "start")
             + "".join(panel(x - 40, 124, 80, 34, 10) + T(x, 146, n, 12, 500) for x, n in ((112, "Email"), (208, "Add to list")))
             + Ci(160, 91, 9, "f-panel s-edge2") + Pa("M156 91h8M160 87v8", "s-acc"))
D["kanban"] = "".join(T(84 + c * 76, 62, h, 10, 700, "t-mut", "start") + "".join(panel(82 + c * 76, 72 + k * 40, 64, 32, 7) + R(88 + c * 76, 80 + k * 40, 22, 5, 2.5, "f-acc" if (c, k) == (1, 0) else "f-tint")
                                                                                + R(88 + c * 76, 90 + k * 40, 40, 5, 2.5, "f-quiet") for k in range(3 - c))
                      for c, h in enumerate(("TO DO", "DOING", "DONE")))


# The part of the 320 x 216 box each drawing uses, so it fills its tile (at most 1.65 times larger). Measured in Chrome from the
# drawing's own box; a drawing without a line here is shown whole. After changing a drawing, delete its line or measure it again.
FIT = {
    "button": "56.6 37.5 208.8 140.9", "split": "63.0 42.5 193.9 130.9", "toolbar": "62.4 42.1 195.3 131.8", "richtext": "24.4 16.5 271.2 183.1",
    "menu": "45.1 30.5 229.7 155.1", "pagination": "53.3 26.5 241.4 162.9", "tabs": "58.1 26.6 227.8 153.8", "stepper": "80.7 51.8 198.8 134.2",
    "accordion": "51.5 34.8 216.9 146.4", "appbar": "8.1 5.5 303.7 205.0", "megamenu": "19.0 12.8 282.0 190.4", "sidenav": "28.7 19.4 262.6 177.2",
    "breadcrumb": "52.8 37.1 211.1 142.5", "bottomnav": "29.8 22.1 260.3 175.7", "palette": "40.7 27.5 238.6 161.1", "input": "63.0 43.9 193.9 130.9",
    "searchbar": "46.1 31.1 227.8 153.8", "number": "63.0 42.5 193.9 130.9", "select": "57.4 44.8 205.1 138.5", "tags": "38.0 25.6 244.1 164.7",
    "phone": "38.0 25.6 244.1 164.7", "code": "53.2 31.9 219.7 148.3", "datepicker": "63.5 35.5 193.9 130.9", "time": "67.7 39.5 203.0 137.0",
    "colorpicker": "41.0 29.7 237.9 160.6", "password": "62.4 41.5 195.3 131.8", "checkbox": "52.7 44.5 193.9 130.9", "radio": "60.7 44.4 193.9 130.9",
    "toggle": "63.0 43.5 193.9 130.9", "segmented": "54.2 36.6 211.5 142.8", "chips": "56.7 27.5 238.6 161.1", "rating": "63.0 52.4 193.9 130.9",
    "seats": "35.9 16.9 246.2 166.2", "slider": "51.5 26.3 216.9 146.4", "upload": "53.3 36.0 213.3 144.0", "signature": "40.7 27.5 238.6 161.1",
    "form": "23.4 29.2 273.2 184.4", "card": "20.5 13.8 279.0 188.3", "pricing": "16.4 11.1 287.2 193.8", "testimonial": "44.6 29.9 230.7 155.7",
    "ticket": "24.4 16.5 271.2 183.1", "carousel": "48.8 36.4 222.4 150.1", "table": "40.7 27.5 238.6 161.1", "modal": "53.3 36.0 213.3 144.0",
    "drawer": "28.7 19.4 262.6 177.2", "popover": "53.3 32.0 213.3 144.0", "alert": "29.8 20.1 260.3 175.7", "toast": "63.0 41.5 193.9 130.9",
    "consent": "24.4 16.5 271.2 183.1", "lightbox": "16.4 11.1 287.2 193.8", "video": "27.9 21.2 264.2 178.3", "audio": "29.8 20.1 260.3 175.7",
    "cropper": "28.7 19.4 262.6 177.2", "badge": "60.9 37.4 206.1 139.1", "avatar": "58.0 42.5 193.9 130.9", "stat": "61.5 41.5 196.9 132.9",
    "tooltip": "63.0 39.5 193.9 130.9", "coachmark": "38.8 35.7 245.4 165.7", "loader": "66.0 49.9 193.9 130.9", "meter": "63.0 43.9 193.9 130.9",
    "countdown": "56.9 50.8 206.1 139.1", "weather": "56.0 37.5 213.6 144.2", "empty": "34.9 34.5 250.3 168.9", "datagrid": "21.7 7.6 276.6 186.7",
    "chart": "24.6 8.6 270.8 182.8", "filter": "46.1 38.5 227.8 153.8", "bulk": "21.7 15.6 276.6 186.7", "tree": "60.0 45.4 193.9 130.9",
    "files": "28.7 19.4 262.6 177.2", "description": "63.0 38.4 193.9 130.9", "compare": "28.7 19.4 262.6 177.2", "diff": "19.0 12.8 282.0 190.4",
    "list": "60.5 40.9 193.9 130.9", "timeline": "66.0 42.4 193.9 130.9", "gantt": "19.0 12.8 282.0 190.4", "calendar": "39.8 28.3 240.4 162.3",
    "orgchart": "24.4 11.5 271.2 183.1", "mindmap": "5.9 6.9 298.9 201.7", "mappins": "28.7 19.4 262.6 177.2", "chat": "48.5 33.4 225.1 151.9",
    "composer": "38.0 25.6 244.1 164.7", "comments": "53.2 46.0 193.9 130.9", "notifications": "63.0 45.5 193.9 130.9", "inline": "63.0 48.0 193.9 130.9",
    "savebar": "24.4 12.5 271.2 183.1", "permissions": "47.7 41.5 215.9 145.7", "settings": "35.3 23.8 249.5 168.4", "approval": "24.6 8.6 270.8 182.8",
    "rules": "32.5 20.0 254.9 172.1", "mapper": "19.0 2.8 282.0 190.4", "onboarding": "28.7 19.4 262.6 177.2", "kanban": "43.6 19.0 292.9 197.7",
    "flow": "39.0 17.3 242.1 163.4", "cart": "32.8 22.2 254.4 171.7", "invoice": "8.2 5.5 303.6 204.9",
}


def svg(slug):
    """The drawing for one component, as an inline SVG (decorative: the tile names the component)."""
    return f'<svg class="il" viewBox="{FIT.get(slug, f'0 0 {W} {H}')}" aria-hidden="true" focusable="false">{D[slug]}</svg>'
