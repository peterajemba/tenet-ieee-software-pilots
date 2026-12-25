"""Flight-control mode logic: Autopilot and Sensor state machines.

Implements step() as described in INTERFACE.md, following
REQUIREMENTS.tenet (FSM-001..FSM-009) and REQUIREMENTS_sensor.tenet
(FSM-010..FSM-013). Choices made where the requirements are silent or
unclear are recorded in QUESTIONS.md (referenced here as Q-n).
"""

AP_STATES = ("TRANSITION", "NOMINAL", "MANEUVER", "STANDBY")
SEN_STATES = ("NOMINAL", "FAULT", "TRANSITION")


def _autopilot_next(state, standby, apfail, good, supported):
    """Next autopilot state. Cells no requirement settles keep the state (Q-1)."""
    control = standby  # Glossary: Control <=> standby input true
    failure = apfail   # Glossary: Failure <=> apfail input true

    if state == "TRANSITION":
        if control:
            return "STANDBY"  # FSM-002
        if supported and good:
            return "NOMINAL"  # FSM-003 (apfail not a condition, Q-5)
        return state  # Q-1: no requirement settles this cell

    if state == "NOMINAL":
        if control:
            return "STANDBY"  # FSM-005
        if not good:
            return "MANEUVER"  # FSM-004 (written from formal version, Q-7)
        return state  # Q-1

    if state == "MANEUVER":
        if control and good:
            return "STANDBY"  # FSM-006
        if (not control) and supported and good:
            return "TRANSITION"  # FSM-007 (PULLUP in source read as Maneuver, Q-6)
        return state  # Q-1 / Q-4: e.g. pilot in Control with bad data stays

    if state == "STANDBY":
        if failure:
            return "MANEUVER"  # FSM-009 (applies even with pilot in Control, Q-3)
        if not control:
            return "TRANSITION"  # FSM-008 (no Failure guaranteed by branch above)
        return state  # Q-1

    raise ValueError("unknown autopilot state: %r" % (state,))  # Q-10


def _sensor_next(senstate, request, limits, mode):
    """Next sensor state. Cells no requirement settles keep the state (Q-1)."""
    if senstate == "NOMINAL":
        if limits:
            return "FAULT"  # FSM-010
        if not request:
            return "TRANSITION"  # FSM-011 (limits false guaranteed above)
        return senstate  # Q-1

    if senstate == "FAULT":
        if (not request) and (not limits):
            return "TRANSITION"  # FSM-012
        return senstate  # Q-1

    if senstate == "TRANSITION":
        if request and mode:
            return "NOMINAL"  # FSM-013 (limits not a condition, Q-8)
        return senstate  # Q-1

    raise ValueError("unknown sensor state: %r" % (senstate,))  # Q-10


def _pullup(standby, apfail, supported, limits):
    # FSM-001: while not in Control, Supported, no Failure, when Limits
    # Exceeded -> set Pullup. Evaluated as a level on this step's inputs
    # (pure function, no memory for an edge, Q-2); False otherwise (Q-2).
    # Independent of the autopilot state (Q-9).
    return bool((not standby) and supported and (not apfail) and limits)


def step(state, senstate, standby, apfail, good, supported, limits, request, mode):
    """One step of the mode logic.

    Returns (next_state, next_senstate, pullup).
    """
    standby = bool(standby)
    apfail = bool(apfail)
    good = bool(good)
    supported = bool(supported)
    limits = bool(limits)
    request = bool(request)
    mode = bool(mode)

    next_state = _autopilot_next(state, standby, apfail, good, supported)
    next_senstate = _sensor_next(senstate, request, limits, mode)
    pullup = _pullup(standby, apfail, supported, limits)  # FSM-001
    return (next_state, next_senstate, pullup)
