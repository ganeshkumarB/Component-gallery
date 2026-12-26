"""Getting started: a new workspace, the people in it, and the first task."""
from .kit import btn, field, note, toasts

STEPS = [("workspace", "Workspace"), ("team", "Team"), ("task", "First task")]


def body(look, layout, app):
    nxt = lambda label: btn(look, label, "", "solid", (), tone="accent").replace('type="button"', 'type="submit"')
    step = lambda i: look("stepper", "bars" if layout == "one" else "classic", (), current=i, aria="Setup progress", steps=[dict(id=k, label=n, desc="") for k, n in STEPS])
    page = lambda name, title, sub, inside, acts, hidden=True: f"""<section data-view="{name}"{" hidden" if hidden else ""} aria-labelledby="h-{name}"><form class="tpl-form" data-form="{name}" method="post" novalidate>
      <div><h1 class="tpl-title" id="h-{name}">{title}</h1><p class="tpl-sub">{sub}</p></div>
      {inside}
      <div class="tpl-next">{acts}</div>
    </form></section>"""
    back = lambda to: f'<a class="tpl-crumb" href="#to/{to}"><span aria-hidden="true">←</span> Back</a>'
    skip = btn(look, "Skip for now", "skip", "ghost")
    who = "".join(f'<div class="tpl-who" data-field>{look("input", "outline", (), uid=f"mate-{i}", label=f"Email {i + 1}", value="", placeholder="name@company.com", hint="", type="email", autocomplete="off")}</div>' for i in range(3))
    kinds = look("radio", "card", (), legend="How big is your team?", checked="small", options=[dict(value="solo", label="Just me"), dict(value="small", label="2 to 20"), dict(value="big", label="More than 20")])
    views = "\n".join([
        page("workspace", "Name your workspace", "Your team will see this name.", note(look, "workspace", "danger") + field(look, "ws-name", "Workspace name", autocomplete="organization", placeholder="Harbour Crew")
             + field(look, "ws-url", "Web address", prefix="fieldops.example/", autocomplete="off", placeholder="harbour-crew") + kinds, nxt("Continue"), False),
        page("team", "Who works with you?", "They get an email with a link to join.", note(look, "team", "danger") + f'<div class="tpl-mates">{who}</div>' + btn(look, "Add another", "more", "ghost", ("icon",), icon="plus"), back("workspace") + skip + nxt("Send invites")),
        page("task", "Add the first task", "Something small you can finish today.", note(look, "task", "danger") + field(look, "tk-name", "Task", placeholder="Check the pump at dock 3")
             + field(look, "tk-due", "Due date", "date"), back("team") + skip + nxt("Finish")),
        f"""<section data-view="done" hidden aria-labelledby="h-done"><div class="tpl-form">
      <span class="tpl-tick" aria-hidden="true"><svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m5 12.5 4.5 4.5L19 7.5"/></svg></span>
      <div><h1 class="tpl-title" id="h-done"><span data-ws></span> is ready</h1><p class="tpl-sub" data-recap></p></div>
      <div class="tpl-next">{btn(look, "Open your workspace", "enter", "solid", (), tone="accent")}</div></div></section>""",
        f"""<section data-view="later" hidden aria-labelledby="h-later"><div class="tpl-form">
      <div><h1 class="tpl-title" id="h-later">Welcome back</h1><p class="tpl-sub" data-left></p></div>
      <div class="tpl-next">{btn(look, "Carry on", "resume", "solid", (), tone="accent")}{btn(look, "Start again", "again", "ghost")}</div></div></section>""",
    ])
    top = f"""<header class="tpl-top"><div class="tpl-brand"><span class="tpl-mark" aria-hidden="true">FO</span>Field Operations</div>{btn(look, "Finish later", "later", "ghost")}</header>"""
    bars = "".join(f'<div data-bar="{i}"{"" if i == 1 else " hidden"}>{step(i)}</div>' for i in range(1, 5))
    if layout == "two":
        see = f"""<aside class="tpl-see" aria-label="Your workspace so far"><div class="tpl-see__card">
      <div class="tpl-see__top"><span class="tpl-mark" data-ini aria-hidden="true"></span><div><p class="tpl-see__name" data-ws></p><p class="tpl-see__url" data-url></p></div></div>
      <p class="tpl-see__h">Team</p><ul class="tpl-see__team" data-team></ul>
      <p class="tpl-see__h">Tasks</p><p class="tpl-see__task" data-task></p></div></aside>"""
        main = f'<main class="tpl-set2" id="main" data-layout="two"><div class="tpl-set2__left">{top}<div class="tpl-set2__box"><div class="tpl-bars">{bars}</div>{views}</div></div>{see}</main>'
    else:
        main = f'<main class="tpl-setup" id="main" data-layout="one">{top}<div class="tpl-setup__box"><div class="tpl-bars">{bars}</div>{views}</div></main>'
    return main + "\n" + toasts(look)


MODULE = dict(
    id="start", name="Getting started", group="Account", blurb="Set up a workspace, invite the team, add the first task.",
    layouts=[("one", "One column"), ("two", "With preview")],
    steps=[("workspace", "Name the workspace"), ("team", "Invite the team"), ("task", "First task"), ("done", "Ready")],
    states=[("taken", "Address taken"), ("badmail", "Wrong email"), ("unsent", "Invites not sent"), ("skipped", "Skipped steps"), ("later", "Coming back later")],
    home="workspace", body=body)
