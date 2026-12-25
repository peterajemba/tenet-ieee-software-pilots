"""Write complete decision tables for the settled sets from NASA's repaired
(LMCPS v2) FRET formulas. A cell that no requirement settles is 'Same', an
assumption of the pilot author, marked in the note."""
import itertools, re, sys

AP_RULES = [  # (id, state, guard, next) from LMCPS FSM-002, 003v2, 004v2, 005, 006, 007v2, 008v2, 009
    ("FSM-002", "Transition", lambda s, a, g, u: s, "Standby"),
    ("FSM-003", "Transition", lambda s, a, g, u: g and u and not s, "Nominal"),
    ("FSM-004", "Nominal", lambda s, a, g, u: not g and not s, "Maneuver"),
    ("FSM-005", "Nominal", lambda s, a, g, u: s, "Standby"),
    ("FSM-006", "Maneuver", lambda s, a, g, u: s and g, "Standby"),
    ("FSM-007", "Maneuver", lambda s, a, g, u: u and g and not s, "Transition"),
    ("FSM-008", "Standby", lambda s, a, g, u: not s and not a, "Transition"),
    ("FSM-009", "Standby", lambda s, a, g, u: a, "Maneuver"),
]
SEN_RULES = [  # FSM-010, 011v2, 012, 013
    ("FSM-010", "Nominal", lambda r, l, m: l, "Fault"),
    ("FSM-011", "Nominal", lambda r, l, m: not r and not l, "Transition"),
    ("FSM-012", "Fault", lambda r, l, m: not r and not l, "Transition"),
    ("FSM-013", "Transition", lambda r, l, m: r and m, "Nominal"),
]

def table(states, names, rules):
    events, rows = [], []
    for vals in itertools.product([False, True], repeat=len(names)):
        events.append(" / ".join(f"{n} {'on' if v else 'off'}" for n, v in zip(names, vals)))
    for st in states:
        for vals, ev in zip(itertools.product([False, True], repeat=len(names)), events):
            hits = [(rid, nxt) for rid, s, g, nxt in rules if s == st and g(*vals)]
            nexts = {n for _, n in hits}
            if len(nexts) > 1:
                sys.exit(f"conflict left in {st} {ev}: {hits}")
            if hits:
                rows.append(f"  {st} | {ev} | {hits[0][1]} | {', '.join(r for r, _ in hits)}")
            else:
                rows.append(f"  {st} | {ev} | Same | | no requirement settles this cell; Same is the pilot author's assumption")
    return events, rows

for name, states, names, rules in (
        ("autopilot", ["Transition", "Nominal", "Maneuver", "Standby"], ["standby", "apfail", "good", "supported"], AP_RULES),
        ("sensor", ["Nominal", "Fault", "Transition"], ["request", "limits", "mode"], SEN_RULES)):
    text = open(f"{name}_settled.tenet").read()
    events, rows = table(states, names, rules)
    head, rest = text.split("Events:", 1)
    after_table = rest.split("\nID:", 1)[1]
    new = head + "Events: " + ", ".join(events) + "\n\nState table:\n" + "\n".join(rows) + "\n\nID:" + after_table
    new = new.replace("cells no source settles are set to Same by the pilot author.",
                      "the state table lists every combination of the inputs, and cells no source settles are set to Same by the pilot author.")
    open(f"{name}_settled.tenet", "w").write(new)
    g = open(f"{name}.guards").read().split("\n")
    inputs = [l for l in g if l.startswith("Inputs:")][0]
    with open(f"{name}_settled.guards", "w") as f:
        f.write(inputs + "\n")
        for ev in events:
            expr = " and ".join(("" if part.endswith("on") else "not ") + part.split()[0] for part in ev.split(" / "))
            f.write(f"{ev}: {expr}\n")
