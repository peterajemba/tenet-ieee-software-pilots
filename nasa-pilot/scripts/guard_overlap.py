"""Prototype of a proposed Tenet rule: overlapping event guards.

Tenet 0.1 treats each state table cell as one state and one event, so two
events that can be true on the same step, from the same state, with different
next states, pass every rule. This prototype reads a .tenet file and a sidecar
.guards file (event -> boolean expression over declared inputs), enumerates
every input assignment, and reports each pair of rows from one state whose
guards can hold together and whose next states differ. 'Same' means the state
does not change. Open values in brackets are reported separately.

Usage: python -I guard_overlap.py TENET_REPO SET.tenet SET.guards [--json]
Exit code 1 when a conflict is found.
"""
import itertools, json, sys

repo, set_path, guard_path = sys.argv[1:4]
sys.path.insert(0, f"{repo}/notation")
import reqcheck  # noqa: E402

rs = reqcheck.parse(open(set_path).read())
inputs, guards = [], {}
for line in open(guard_path):
    line = line.strip()
    if not line or line.startswith("#"):
        continue
    name, expr = line.split(":", 1)
    if name == "Inputs":
        inputs = [x.strip() for x in expr.split(",")]
    else:
        guards[name.strip()] = compile(expr.strip(), name, "eval")

missing = [e for e in rs.events if e not in guards]
assignments = [dict(zip(inputs, v)) for v in itertools.product([False, True], repeat=len(inputs))]


def target(row):
    return row.state if row.next == "Same" else row.next


conflicts, open_overlaps = [], []
for state in rs.states:
    rows = [r for r in rs.table if r.state == state and r.event in guards]
    for a, b in itertools.combinations(rows, 2):
        both = [v for v in assignments if eval(guards[a.event], {}, v) and eval(guards[b.event], {}, v)]
        if not both:
            continue
        item = {"state": state, "a": [a.event, a.next, a.refs], "b": [b.event, b.next, b.refs],
                "witness": both[0], "assignments": len(both)}
        if reqcheck.BRACKET.fullmatch(a.next) or reqcheck.BRACKET.fullmatch(b.next):
            open_overlaps.append(item)
        elif target(a) != target(b):
            conflicts.append(item)

result = {"set": set_path, "events_without_guard": missing,
          "conflicts": conflicts, "overlaps_with_open_cells": len(open_overlaps)}
if "--json" in sys.argv:
    print(json.dumps(result, indent=1))
else:
    for c in conflicts:
        print(f"G17 error {c['state']}: '{c['a'][0]}' -> {c['a'][1]} {c['a'][2]} and "
              f"'{c['b'][0]}' -> {c['b'][1]} {c['b'][2]} can hold on the same step "
              f"({c['assignments']} of {len(assignments)} input assignments), e.g. {c['witness']}")
    print(f"{len(conflicts)} conflicts; {len(open_overlaps)} overlaps with open cells; "
          f"events without a guard: {missing or 'none'}")
sys.exit(1 if conflicts else 0)
