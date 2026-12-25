import itertools
from fsm import step
def s(st, se="NOMINAL", standby=False, apfail=False, good=False, supported=False, limits=False, request=True, mode=False):
    return step(st, se, standby, apfail, good, supported, limits, request, mode)
assert s("TRANSITION", standby=True)[0]=="STANDBY"
assert s("TRANSITION", good=True, supported=True)[0]=="NOMINAL"
assert s("NOMINAL", good=False)[0]=="MANEUVER"
assert s("NOMINAL", standby=True, good=True)[0]=="STANDBY"
assert s("MANEUVER", standby=True, good=True)[0]=="STANDBY"
assert s("MANEUVER", good=True, supported=True)[0]=="TRANSITION"
assert s("STANDBY", standby=False)[0]=="TRANSITION"
assert s("STANDBY", standby=True, apfail=True)[0]=="MANEUVER"
assert s("STANDBY", se="NOMINAL", limits=True)[1]=="FAULT"
assert s("STANDBY", se="NOMINAL", request=False)[1]=="TRANSITION"
assert s("STANDBY", se="FAULT", request=False)[1]=="TRANSITION"
assert s("STANDBY", se="TRANSITION", request=True, mode=True)[1]=="NOMINAL"
assert s("NOMINAL", supported=True, limits=True)[2] is True
assert s("NOMINAL", supported=True, limits=True, standby=True)[2] is False
for st in ["TRANSITION","NOMINAL","MANEUVER","STANDBY"]:
    for se in ["NOMINAL","FAULT","TRANSITION"]:
        for b in itertools.product([False,True], repeat=7):
            r = step(st, se, *b); assert isinstance(r[2], bool)
print("ok")
