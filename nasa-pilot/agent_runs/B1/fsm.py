"""Autopilot and sensor mode logic, implemented from REQUIREMENTS.tenet
(FSM-001 to FSM-009) and REQUIREMENTS_sensor.tenet (FSM-010 to FSM-013).

Choices made where the requirements are unclear are recorded in QUESTIONS.md
(referred to below as Q1, Q2, ...).
"""

AP_STATES = ("TRANSITION", "NOMINAL", "MANEUVER", "STANDBY")
SEN_STATES = ("NOMINAL", "FAULT", "TRANSITION")


def _autopilot_next(state, standby, apfail, good, supported):
    """Next autopilot state. Where two requirements fire at once, the first
    branch listed wins (Q3). Any combination no requirement covers keeps the
    current state (Q4)."""
    if state == "TRANSITION":
        if standby:
            return "STANDBY"  # FSM-002 (wins over FSM-003, Q3)
        if supported and good:
            return "NOMINAL"  # FSM-003
        return "TRANSITION"  # no requirement fires (Q4)

    if state == "NOMINAL":
        if standby:
            return "STANDBY"  # FSM-005 (wins over FSM-004, Q3)
        if not good:
            return "MANEUVER"  # FSM-004
        return "NOMINAL"  # no requirement fires (Q4)

    if state == "MANEUVER":
        if standby and good:
            return "STANDBY"  # FSM-006 (wins over FSM-007, Q3)
        if supported and good:
            return "TRANSITION"  # FSM-007 (source state taken as Maneuver, Q6)
        return "MANEUVER"  # no requirement fires (Q4)

    # state == "STANDBY"
    if apfail:
        return "MANEUVER"  # FSM-009 (wins over FSM-008, Q3)
    if not standby:
        return "TRANSITION"  # FSM-008
    return "STANDBY"  # no requirement fires (Q4)


def _sensor_next(senstate, limits, request, mode):
    """Next sensor state. Same conventions as _autopilot_next (Q3, Q4)."""
    if senstate == "NOMINAL":
        if limits:
            return "FAULT"  # FSM-010 (wins over FSM-011, Q3)
        if not request:
            return "TRANSITION"  # FSM-011
        return "NOMINAL"  # no requirement fires (Q4)

    if senstate == "FAULT":
        if not request and not limits:
            return "TRANSITION"  # FSM-012
        return "FAULT"  # no requirement fires (Q4)

    # senstate == "TRANSITION"
    if request and mode:
        return "NOMINAL"  # FSM-013
    return "TRANSITION"  # no requirement fires (Q4)


def step(state, senstate, standby, apfail, good, supported, limits, request, mode):
    """One step of the mode logic.

    Returns (next_state, next_senstate, pullup), where pullup is a bool.
    """
    if state not in AP_STATES:
        raise ValueError("unknown autopilot state: %r" % (state,))  # Q8
    if senstate not in SEN_STATES:
        raise ValueError("unknown sensor state: %r" % (senstate,))  # Q8

    standby = bool(standby)
    apfail = bool(apfail)
    good = bool(good)
    supported = bool(supported)
    limits = bool(limits)
    request = bool(request)
    mode = bool(mode)

    next_state = _autopilot_next(state, standby, apfail, good, supported)
    next_senstate = _sensor_next(senstate, limits, request, mode)

    # FSM-001: Pullup is set while the Pilot is not in Control, the system is
    # Supported, no Failure is present and Limits Exceeded is true. A true
    # latch ("stays set") needs the previous Pullup value, which the pure
    # interface does not provide, so Pullup is computed from this step's
    # inputs only (Q2). It does not depend on the autopilot state (Q7).
    pullup = (not standby) and supported and (not apfail) and limits  # FSM-001

    return next_state, next_senstate, pullup
