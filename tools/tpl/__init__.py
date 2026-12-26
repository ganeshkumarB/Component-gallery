"""The template modules: whole flows, each with every state it can be in. See kit.py for how one is put together."""
from . import approvals, billing, booking, chat, dashboard, files, kit, planning, records, settings, sign_in, start, team

MODULES = [m.MODULE for m in (dashboard, chat, records, planning, files, sign_in, start, settings, billing, team, approvals, booking)]

# the Templates page, category by category; Previous and Next follow the same order
GROUPS = [("Work", ["dashboard", "records", "planning", "files"]), ("People", ["chat", "team", "approvals"]),
          ("Account", ["sign-in", "start", "settings", "billing"]), ("Customers", ["booking"])]


def grouped():
    by = {m["id"]: m for m in MODULES}
    return [(g, [by[i] for i in ids if i in by]) for g, ids in GROUPS if any(i in by for i in ids)]


def ordered():
    return [m for _g, ms in grouped() for m in ms]
