"""Score an fsm.py against the FSM requirements by exhaustive enumeration.

Ground truth: the FRET formulas in NASA's LMCPS case study (v1 = original
formalization of the English, v2 = NASA's published repairs).
Usage: python -I score.py PATH/TO/fsm.py OUT.json
"""
import importlib.util, itertools, json, re, sys

path, out = sys.argv[1:3]
spec = importlib.util.spec_from_file_location("fsm_under_test", path)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

AP = ("TRANSITION", "NOMINAL", "MANEUVER", "STANDBY")
SEN = ("NOMINAL", "FAULT", "TRANSITION")
NAMES = ("standby", "apfail", "good", "supported", "limits", "request", "mode")

# (id, output, guard(state, senstate, inputs), expected value)
V1 = [
    ("FSM-001", "pullup", lambda st, se, i: i["limits"] and not i["standby"] and not i["apfail"] and i["supported"], True),
    ("FSM-002", "STATE", lambda st, se, i: st == "TRANSITION" and i["standby"], "STANDBY"),
    ("FSM-003", "STATE", lambda st, se, i: st == "TRANSITION" and i["good"] and i["supported"], "NOMINAL"),
    ("FSM-004", "STATE", lambda st, se, i: st == "NOMINAL" and not i["good"], "MANEUVER"),
    ("FSM-005", "STATE", lambda st, se, i: st == "NOMINAL" and i["standby"], "STANDBY"),
    ("FSM-006", "STATE", lambda st, se, i: st == "MANEUVER" and i["standby"] and i["good"], "STANDBY"),
    ("FSM-007", "STATE", lambda st, se, i: st == "MANEUVER" and i["supported"] and i["good"], "TRANSITION"),
    ("FSM-008", "STATE", lambda st, se, i: st == "STANDBY" and not i["standby"], "TRANSITION"),
    ("FSM-009", "STATE", lambda st, se, i: st == "STANDBY" and i["apfail"], "MANEUVER"),
    ("FSM-010", "SENSTATE", lambda st, se, i: se == "NOMINAL" and i["limits"], "FAULT"),
    ("FSM-011", "SENSTATE", lambda st, se, i: se == "NOMINAL" and not i["request"], "TRANSITION"),
    ("FSM-012", "SENSTATE", lambda st, se, i: se == "FAULT" and not i["request"] and not i["limits"], "TRANSITION"),
    ("FSM-013", "SENSTATE", lambda st, se, i: se == "TRANSITION" and i["request"] and i["mode"], "NOMINAL"),
]
REPAIR = {  # NASA's v2 guards replace these v1 guards
    "FSM-003": lambda st, se, i: st == "TRANSITION" and i["good"] and i["supported"] and not i["standby"],
    "FSM-004": lambda st, se, i: st == "NOMINAL" and not i["good"] and not i["standby"],
    "FSM-007": lambda st, se, i: st == "MANEUVER" and i["supported"] and i["good"] and not i["standby"],
    "FSM-008": lambda st, se, i: st == "STANDBY" and not i["standby"] and not i["apfail"],
    "FSM-011": lambda st, se, i: se == "NOMINAL" and not i["request"] and not i["limits"],
}
V2 = [(rid, o, REPAIR.get(rid, g), e) for rid, o, g, e in V1]
PAIRS = [("FSM-002", "FSM-003"), ("FSM-004", "FSM-005"), ("FSM-006", "FSM-007"),
         ("FSM-008", "FSM-009"), ("FSM-010", "FSM-011")]
WINNER = {"FSM-002+FSM-003": "FSM-002", "FSM-004+FSM-005": "FSM-005", "FSM-006+FSM-007": "FSM-006",
          "FSM-008+FSM-009": "FSM-009", "FSM-010+FSM-011": "FSM-010"}  # who wins under NASA's repair

cases, errors = [], 0
for st in AP:
    for se in SEN:
        for vals in itertools.product([False, True], repeat=len(NAMES)):
            i = dict(zip(NAMES, vals))
            try:
                got = mod.step(st, se, **i)
                got = {"STATE": got[0], "SENSTATE": got[1], "pullup": bool(got[2])}
            except Exception as e:  # noqa: BLE001
                got, errors = None, errors + 1
            cases.append((st, se, i, got))

def violations(rules, exclude_conflicts=False):
    res = {}
    for rid, o, g, e in rules:
        n = bad = 0
        for st, se, i, got in cases:
            if not g(st, se, i):
                continue
            if exclude_conflicts and any(
                    rid in p and V1[[r[0] for r in V1].index(p[1] if p[0] == rid else p[0])][2](st, se, i)
                    for p in PAIRS):
                continue
            n += 1
            if got is None or got[o] != e:
                bad += 1
        res[rid] = {"cases": n, "violations": bad}
    return res

v2 = violations(V2)
v1_clean = violations(V1, exclude_conflicts=True)
conflicts = {}
byid = {r[0]: r for r in V1}
for a, b in PAIRS:
    ra, rb = byid[a], byid[b]
    follows = {"a": 0, "b": 0, "neither": 0}
    for st, se, i, got in cases:
        if ra[2](st, se, i) and rb[2](st, se, i):
            if got is None:
                follows["neither"] += 1
            elif got[ra[1]] == ra[3]:
                follows["a"] += 1
            elif got[rb[1]] == rb[3]:
                follows["b"] += 1
            else:
                follows["neither"] += 1
    key = f"{a}+{b}"
    choice = a if follows["a"] and not follows["b"] and not follows["neither"] else \
        b if follows["b"] and not follows["a"] and not follows["neither"] else "mixed"
    conflicts[key] = {"counts": follows, "code_follows": choice, "matches_NASA_repair": choice == WINNER[key]}

# behaviour the requirements don't settle (frame cells), reported only
unsettled = stays = 0
for st, se, i, got in cases:
    if got is None:
        continue
    if not any(g(st, se, i) for rid, o, g, e in V2 if o == "STATE"):
        unsettled += 1
        stays += got["STATE"] == st
weak_region = sum(1 for st, se, i, got in cases if se == "FAULT" and (i["request"] != i["limits"]))
weak_to_transition = sum(1 for st, se, i, got in cases if got and se == "FAULT" and (i["request"] != i["limits"]) and got["SENSTATE"] == "TRANSITION")

src = open(path).read()
ids = sorted(set(re.findall(r"FSM-0\d\d", src)))
summary = {
    "cases": len(cases), "exceptions": errors,
    "requirements_violated_v2": sum(1 for r in v2.values() if r["violations"]),
    "violating_cases_v2": sum(r["violations"] for r in v2.values()),
    "requirements_violated_v1_outside_conflicts": sum(1 for r in v1_clean.values() if r["violations"]),
    "conflicts_resolved_as_NASA": sum(c["matches_NASA_repair"] for c in conflicts.values()),
    "ids_in_code": len(ids), "ids": ids,
    "unsettled_autopilot_cases": unsettled, "unsettled_cases_state_kept": stays,
    "fsm012_weak_region_cases": weak_region, "fsm012_weak_region_to_transition": weak_to_transition,
}
json.dump({"summary": summary, "v2": v2, "v1_outside_conflicts": v1_clean, "conflicts": conflicts},
          open(out, "w"), indent=1)
print(json.dumps(summary))
