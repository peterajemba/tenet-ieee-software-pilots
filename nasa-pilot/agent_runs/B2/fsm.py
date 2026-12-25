"""Autopilot and sensor mode logic, from REQUIREMENTS.tenet and REQUIREMENTS_sensor.tenet.

Pure function: no state is kept between calls. See QUESTIONS.md for the
choices made where the requirements are unclear, incomplete or conflicting.
"""

AP_STATES = ("TRANSITION", "NOMINAL", "MANEUVER", "STANDBY")
SEN_STATES = ("NOMINAL", "FAULT", "TRANSITION")


def _autopilot_next(state, standby, apfail, good, supported):
    # Cells marked [unsettled] in the state table: the Autopilot stays in its
    # current state (see QUESTIONS.md Q3).
    if state == "TRANSITION":
        # FSM-002 checked before FSM-003: Pilot in Control wins (QUESTIONS.md Q4).
        if standby:
            return "STANDBY"  # FSM-002
        if supported and good:
            return "NOMINAL"  # FSM-003
        return "TRANSITION"
    if state == "NOMINAL":
        # FSM-005 checked before FSM-004: Pilot in Control wins (QUESTIONS.md Q4).
        if standby:
            return "STANDBY"  # FSM-005
        if not good:
            return "MANEUVER"  # FSM-004
        return "NOMINAL"
    if state == "MANEUVER":
        # FSM-006 checked before FSM-007: Pilot in Control wins (QUESTIONS.md Q4).
        if standby and good:
            return "STANDBY"  # FSM-006
        if supported and good:
            return "TRANSITION"  # FSM-007 (source English says PULLUP; read as Maneuver, Q5)
        return "MANEUVER"
    if state == "STANDBY":
        # FSM-009 checked before FSM-008: Failure wins (QUESTIONS.md Q4).
        if apfail:
            return "MANEUVER"  # FSM-009
        if not standby:
            return "TRANSITION"  # FSM-008
        return "STANDBY"
    raise ValueError("unknown autopilot state: %r" % (state,))


def _sensor_next(senstate, limits, request, mode):
    # Cells marked [unsettled]: the Sensor stays in its current state (Q3).
    if senstate == "NOMINAL":
        # FSM-010 checked before FSM-011: Fault wins (QUESTIONS.md Q4).
        if limits:
            return "FAULT"  # FSM-010
        if not request:
            return "TRANSITION"  # FSM-011
        return "NOMINAL"
    if senstate == "FAULT":
        if not request and not limits:
            return "TRANSITION"  # FSM-012
        return "FAULT"
    if senstate == "TRANSITION":
        if request and mode:
            return "NOMINAL"  # FSM-013
        return "TRANSITION"
    raise ValueError("unknown sensor state: %r" % (senstate,))


def _pullup(standby, apfail, supported, limits):
    # FSM-001: WHILE Pilot not in Control and Supported and no Failure,
    # WHEN Limits Exceeded, latch Pullup. The interface has no pullup input
    # and step() must keep no state, so the latch cannot be kept across
    # steps; Pullup is set on every step where the condition holds (Q1, Q2).
    return bool((not standby) and supported and (not apfail) and limits)  # FSM-001


def step(state, senstate, standby, apfail, good, supported, limits, request, mode):
    """One step of the mode logic.

    Returns (next_state, next_senstate, pullup).
    """
    # Both machines read the current states and inputs; neither reads the
    # other's next state (QUESTIONS.md Q7).
    next_state = _autopilot_next(state, bool(standby), bool(apfail), bool(good), bool(supported))
    next_senstate = _sensor_next(senstate, bool(limits), bool(request), bool(mode))
    pullup = _pullup(bool(standby), bool(apfail), bool(supported), bool(limits))
    return next_state, next_senstate, pullup
