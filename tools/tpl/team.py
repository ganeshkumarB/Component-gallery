"""Team and access: bring people in, say what they can do, and take access away again."""
from .kit import btn, dialog, drawer, empty, grid, keyed, note, part, toasts

ROLES = [("admin", "Admin"), ("member", "Member"), ("guest", "Guest")]


def body(look, layout, app):
    can = 'data-can="edit"'
    invite = f'<span {can}>' + btn(look, "Invite people", "invite", "solid", ("icon",), tone="accent", icon="plus") + "</span>"
    face = look("avatar", "soft", (), name="{{name}}", initials="{{initials}}", status_on=False)
    who = f'<div class="tpl-person">{face}<div><strong>{{{{name}}}}</strong><small>{{{{email}}}}</small></div></div>'
    role = '<label class="tpl-sr" for="role-{{id}}">Role of {{name}}</label><select class="tpl-pick" data-role id="role-{{id}}">' + "".join(f'<option value="{k}">{n}</option>' for k, n in ROLES) + "</select>"
    tag = lambda tone, word: look("badge", "soft", (), tone=tone, labels={tone: word})
    acts = {
        "active": f'<div class="tpl-actions tpl-actions--end" {can}>{btn(look, "Remove", "remove", "ghost", size="s", attrs=chr(97) + "ria-label=" + chr(34) + "Remove {{name}}" + chr(34))}</div>',
        "invited": f'<div class="tpl-actions tpl-actions--end" {can}>{btn(look, "Resend", "resend", "ghost", size="s")}{btn(look, "Cancel invite", "cancel", "ghost", size="s")}</div>'}
    acts["expired"] = acts["invited"]
    words = dict(active=tag("success", "Active"), invited=tag("neutral", "Invited"), expired=tag("warning", "Invite expired"))
    out = []
    if layout == "cards":
        for k in words:
            out.append(part(f"row-{k}", keyed(f'<li class="tpl-pcard">{who}<div class="tpl-pcard__row">{role}{words[k]}</div>{acts[k]}</li>')))
        ready = '<ul class="tpl-pcards" data-rows aria-label="People"></ul>'
    else:
        for k in words:
            ready, row = grid(look, "People", ["Person", "Role", "Status", ""], [who, role, words[k], acts[k]])
            out.append(part(f"row-{k}", keyed(row)))
    search = look("input", "outline", (), label="Search people", placeholder="Search people", hint="", icon="search", type="search")
    seats = '<p class="tpl-seats"><span data-seats></span><a class="tpl-link" href="billing.html">Get more seats</a></p>'
    view = f"""<section data-view="people"><header class="tpl-head"><div><h1 class="tpl-title">Team</h1>{seats}</div><div class="tpl-actions">{btn(look, "What each role can do", "roles", "ghost")}{invite}</div></header>
    {note(look, "viewer", "info", "You can see who is here. Only admins can invite people or change what they can do.")}
    {note(look, "alone", "info", "It's just you so far. Invite someone and hand over the first visit.")}
    {note(look, "full", "warning", "All 10 seats are taken. Remove someone or get more seats to invite the next person.")}
    <div data-states="people" class="tpl-stack"><div class="tpl-find">{search}</div>
      <div data-when="ready">{ready}</div><div data-when="none" class="tpl-empty">{empty(look, "search", "No one by that name", "Check the spelling, or clear the search.", "Clear search", "clear")}</div></div>
  </section>"""
    rolepage = f"""<section data-view="roles" hidden><a class="tpl-crumb" href="#to/people"><span aria-hidden="true">←</span> Team</a><header class="tpl-head"><div><h1 class="tpl-title">What each role can do</h1></div></header>
    {look("permissions", "ruled", ("bar", "risk"), title="Permissions", uid="perm")}</section>"""
    form = drawer(look, "invite", "Invite people", [("email", "Email", "email", 'autocomplete="off" placeholder="name@company.com"'), ("role", "Role", "select", [("member", "Member: works on visits and invoices"), ("admin", "Admin: manages people and settings"), ("guest", "Guest: sees what you share")]), ("say", "Message (optional)", "area", 'maxlength="200"')], "Send invite")
    drop = dialog("remove", look("modal", "classic", (), tone="danger", uid="rem", d_title="Remove this person?", d_text="…", d_primary="Remove"))
    last = dialog("last", look("modal", "classic", (), uid="last", title="You're the only admin", text="Someone has to be able to manage this workspace. Make another person an admin first, then change your own role.", primary="OK, got it", cancel="Close"))
    main = f'<main class="tpl-main" id="main" tabindex="-1" data-layout="{layout}"><div class="tpl-wrap">{view}{rolepage}</div></main>'
    return "\n".join([app(look, "team.html", main), form, drop, last, toasts(look), *out])


MODULE = dict(
    id="team", name="Team & access", group="People", blurb="Invite people, set what they can do, take access away.",
    layouts=[("table", "Table"), ("cards", "Cards")],
    steps=[("alone", "Just you"), ("invite", "Invite someone"), ("pending", "Waiting to join"), ("list", "The team"), ("role", "Change a role"), ("roles", "What roles can do"), ("remove", "Remove someone")],
    states=[("last", "Last admin"), ("expired", "Invite expired"), ("full", "No seats left"), ("exists", "Already on the team"), ("unsent", "Invite not sent"), ("none", "Nobody found"), ("viewer", "View only")],
    body=body)
