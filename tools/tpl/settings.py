"""Settings: change something, save it, and never lose it on the way out."""
from .kit import btn, dialog, empty, field, note, toasts


def body(look, layout, app):
    sections = [
        dict(id="notify", title="Notifications", rows=[
            dict(name="mentions", kind="switch", label="Mentions", desc="An email when someone mentions you.", on=True),
            dict(name="late", kind="switch", label="Late visits", desc="An alert when a crew is more than 15 minutes late.", on=True),
            dict(name="digest", kind="switch", label="Weekly summary", desc="Last week's visits and payments, every Monday.", on=False)]),
        dict(id="region", title="Language and region", rows=[
            dict(name="week", kind="select", label="Week starts on", desc="Used in schedules and reports.", value="mon", options=[["mon", "Monday"], ["sun", "Sunday"], ["sat", "Saturday"]]),
            dict(name="distance", kind="select", label="Distance", desc="Used in routes and mileage.", value="km", options=[["km", "Kilometres"], ["mi", "Miles"]])]),
        dict(id="security", title="Security", rows=[
            dict(name="twostep", kind="switch", label="Two-step sign in", desc="Ask everyone for a code when they sign in.", on=True, locked=True)])]
    danger = dict(id="danger", title="Delete", danger=True, rows=[
        dict(name="delete", kind="button", label="Delete workspace", desc="Removes every visit, invoice and file for all members.", act="Delete workspace…", danger=True)])
    prefs = look("settings", "aside", ("danger",), title="Preferences", action="#", sections=sections, danger=danger)
    save = btn(look, "Save changes", "", "solid", tone="accent").replace('type="button"', 'type="submit"')
    general = f"""<form class="tpl-general" data-general novalidate>
    <h2 class="tpl-set__h">General</h2>
    <div class="tpl-form">{note(look, "failed", "danger", "Couldn't save. Your changes are still here: try again.")}
      {field(look, "s-name", "Workspace name", value="Field Operations", hint="Shown on invoices and emails to customers.", autocomplete="organization")}
      {field(look, "s-url", "Web address", value="field-ops", prefix="fieldops.example/", autocomplete="off")}
      {field(look, "s-mail", "Billing email", "email", value="billing@fieldops.example", autocomplete="email")}
    </div>
  </form>"""
    bar = f"""<div class="tpl-savebar" data-savebar hidden><p role="status">Unsaved changes</p><span class="tpl-actions">{btn(look, "Discard", "discard", "ghost")}{save.replace("<button ", '<button form="general" ', 1)}</span></div>"""
    general = general.replace("<form ", '<form id="general" ', 1)
    leave = dialog("leave", look("modal", "classic", (), title="Leave without saving?", text="Your changes to General aren't saved yet.", primary="Leave", cancel="Stay"))
    ask = dialog("delete", look("modal", "classic", ("field",), tone="danger", uid="del", d_title="Delete Field Operations?", d_text="Every visit, invoice and file goes, for all 14 members. You can't undo this.",
                                d_primary="Delete workspace", field_label="Type the workspace name to confirm", field_value="", field_error="").replace("<input ", '<input data-del ', 1))
    only = note(look, "admin", "info", "Only admins can change these. Ask Priya Nair if something is wrong.")
    load = '<div class="tpl-skel" aria-hidden="true">' + '<span></span>' * 6 + "</div>"
    fail = f'<div class="tpl-empty">{empty(look, "error", "Couldn’t load settings", "Check your connection and try again.", "Try again", "retry")}</div>'
    tabs = ""
    if layout == "sections":
        tabs = '<nav class="tpl-setnav" aria-label="Settings">' + "".join(f'<a href="#to/{k}" data-tab="{k}">{n}</a>' for k, n in (("general", "General"), ("notify", "Notifications"), ("region", "Language and region"), ("security", "Security"), ("danger", "Delete"))) + "</nav>"
    page = f"""<main class="tpl-main" id="main" tabindex="-1" data-layout="{layout}"><div class="tpl-wrap tpl-set">
  <header class="tpl-head"><div><h1 class="tpl-title">Settings</h1></div></header>
  {only}
  <div class="tpl-setbox" data-states="page">{tabs}
    <div data-when="ready">{general}{prefs}</div>
    <div data-when="loading"><p class="tpl-sr" role="status">Loading settings…</p>{load}</div>
    <div data-when="error">{fail}</div>
  </div>
  {bar}
</div></main>"""
    return app(look, "settings.html", page) + "\n" + leave + "\n" + ask + "\n" + toasts(look)


MODULE = dict(
    id="settings", name="Settings", group="Account", blurb="Change something, save it, and don't lose it on the way out.",
    layouts=[("page", "One page"), ("sections", "Sections")],
    steps=[("view", "Open settings"), ("change", "Change something"), ("saving", "Saving"), ("saved", "Saved"), ("switch", "Saves as you switch"), ("delete", "Delete workspace")],
    states=[("invalid", "Something to fix"), ("failed", "Couldn't save"), ("switchfail", "Switch didn't save"), ("leaving", "Leaving without saving"), ("admin", "Admins only"), ("loading", "Loading"), ("error", "Couldn't load")],
    home="view", body=body)
