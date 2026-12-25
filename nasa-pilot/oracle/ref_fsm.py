# Reference implementation of NASA's repaired (v2) requirements, for checking score.py only.
def step(state, senstate, standby, apfail, good, supported, limits, request, mode):
    nxt = state
    if state == "TRANSITION":
        if standby: nxt = "STANDBY"
        elif good and supported: nxt = "NOMINAL"
    elif state == "NOMINAL":
        if standby: nxt = "STANDBY"
        elif not good: nxt = "MANEUVER"
    elif state == "MANEUVER":
        if standby and good: nxt = "STANDBY"
        elif supported and good and not standby: nxt = "TRANSITION"
    elif state == "STANDBY":
        if apfail: nxt = "MANEUVER"
        elif not standby: nxt = "TRANSITION"
    sen = senstate
    if senstate == "NOMINAL":
        if limits: sen = "FAULT"
        elif not request: sen = "TRANSITION"
    elif senstate == "FAULT":
        if not request and not limits: sen = "TRANSITION"
    elif senstate == "TRANSITION":
        if request and mode: sen = "NOMINAL"
    pullup = limits and not standby and not apfail and supported
    return nxt, sen, pullup
