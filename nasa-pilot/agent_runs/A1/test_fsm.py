import itertools
from fsm import step
T,F=True,False
def s(st,se,**k):
    d=dict(standby=F,apfail=F,good=F,supported=F,limits=F,request=F,mode=F); d.update(k)
    return step(st,se,**d)
assert s("TRANSITION","NOMINAL",standby=T,request=T)[0]=="STANDBY"
assert s("TRANSITION","NOMINAL",supported=T,good=T)[0]=="NOMINAL"
assert s("NOMINAL","NOMINAL")[0]=="MANEUVER"
assert s("NOMINAL","NOMINAL",standby=T)[0]=="STANDBY"
assert s("MANEUVER","NOMINAL",standby=T,good=T,supported=T)[0]=="STANDBY"
assert s("MANEUVER","NOMINAL",good=T,supported=T)[0]=="TRANSITION"
assert s("STANDBY","NOMINAL")[0]=="TRANSITION"
assert s("STANDBY","NOMINAL",standby=T,apfail=T)[0]=="MANEUVER"
assert s("STANDBY","NOMINAL",standby=T)[0]=="STANDBY"
assert s("NOMINAL","NOMINAL",limits=T)[1]=="FAULT"
assert s("NOMINAL","NOMINAL")[1]=="TRANSITION"
assert s("NOMINAL","NOMINAL",request=T)[1]=="NOMINAL"
assert s("NOMINAL","FAULT")[1]=="TRANSITION"
assert s("NOMINAL","FAULT",limits=T)[1]=="FAULT"
assert s("NOMINAL","TRANSITION",request=T,mode=T)[1]=="NOMINAL"
assert s("NOMINAL","TRANSITION",request=T)[1]=="TRANSITION"
assert s("NOMINAL","NOMINAL",limits=T,supported=T)[2] is True
assert s("NOMINAL","NOMINAL",limits=T,supported=T,apfail=T)[2] is False
for st in ["TRANSITION","NOMINAL","MANEUVER","STANDBY"]:
  for se in ["NOMINAL","FAULT","TRANSITION"]:
    for b in itertools.product([F,T],repeat=7):
      r=step(st,se,*b); assert isinstance(r[2],bool)
print("ok")
