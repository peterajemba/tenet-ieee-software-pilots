"""Autopilot and sensor mode logic, implemented from REQUIREMENTS.tenet
(System: Autopilot, FSM-001..FSM-009) and REQUIREMENTS_sensor.tenet
(System: Sensor, FSM-010..FSM-013).

Both machines are evaluated from the *current* states and inputs and their
next states are returned together. Where no requirement settles a cell the
machine keeps its state ("Same"), as the requirements' state tables assume;
see QUESTIONS.md for every such choice.
"""

AP_STATES = ("TRANSITION", "NOMINAL", "MANEUVER", "STANDBY")
SEN_STATES = ("NOMINAL", "FAULT", "TRANSITION")


def _next_autopilot(state, standby, apfail, good, supported):
    """Next autopilot state (FSM-002..FSM-009)."""
    if state == "TRANSITION":
        if standby:
            # FSM-002: Transition and Pilot in Control -> Standby.
            return "STANDBY"
        if supported and good:
            # FSM-003: Transition, Pilot not in Control, Supported, Good -> Nominal.
            # (apfail is not a condition of FSM-003; see QUESTIONS.md.)
            return "NOMINAL"
        return state  # no requirement settles this cell: Same (QUESTIONS.md)

    if state == "NOMINAL":
        if standby:
            # FSM-005: Nominal and Pilot in Control -> Standby.
            return "STANDBY"
        if not good:
            # FSM-004: Nominal, Pilot not in Control, data not Good -> Maneuver.
            return "MANEUVER"
        return state  # no requirement settles this cell: Same (QUESTIONS.md)

    if state == "MANEUVER":
        if standby and good:
            # FSM-006: Maneuver, Pilot in Control, data Good -> Standby.
            return "STANDBY"
        if not standby and supported and good:
            # FSM-007: Maneuver, Pilot not in Control, Supported, Good -> Transition.
            return "TRANSITION"
        return state  # no requirement settles this cell: Same (QUESTIONS.md)

    if state == "STANDBY":
        if apfail:
            # FSM-009: Standby, IF Failure THEN -> Maneuver (whatever standby is).
            return "MANEUVER"
        if not standby:
            # FSM-008: Standby, Pilot not in Control, no Failure -> Transition.
            return "TRANSITION"
        return state  # no requirement settles this cell: Same (QUESTIONS.md)

    raise ValueError("unknown autopilot state: %r" % (state,))


def _next_sensor(senstate, request, limits, mode):
    """Next sensor state (FSM-010..FSM-013)."""
    if senstate == "NOMINAL":
        if limits:
            # FSM-010: Nominal, IF Limits Exceeded THEN -> Fault.
            return "FAULT"
        if not request:
            # FSM-011: Nominal, no Support request, limits not exceeded -> Transition.
            return "TRANSITION"
        return senstate  # no requirement settles this cell: Same (QUESTIONS.md)

    if senstate == "FAULT":
        if not request and not limits:
            # FSM-012: Fault, no Support request, limits not exceeded -> Transition.
            return "TRANSITION"
        return senstate  # no requirement settles this cell: Same (QUESTIONS.md)

    if senstate == "TRANSITION":
        if request and mode:
            # FSM-013: Transition, Support requested, correct Mode -> Nominal.
            # (limits is not a condition of FSM-013; see QUESTIONS.md.)
            return "NOMINAL"
        return senstate  # no requirement settles this cell: Same (QUESTIONS.md)

    raise ValueError("unknown sensor state: %r" % (senstate,))


def _pullup(standby, apfail, supported, limits):
    """Pullup output (FSM-001)."""
    # FSM-001: WHILE Pilot not in Control and Supported and no Failure,
    # WHEN Limits Exceeded, set Pullup. Read as a level condition on the
    # current inputs; False whenever FSM-001 does not call for it
    # (see QUESTIONS.md).
    return bool((not standby) and supported and (not apfail) and limits)


def step(state, senstate, standby, apfail, good, supported, limits, request, mode):
    """One step of the mode logic.

    state:    the autopilot's current state, one of "TRANSITION", "NOMINAL", "MANEUVER", "STANDBY"
    senstate: the sensor's current state, one of "NOMINAL", "FAULT", "TRANSITION"
    standby:  True when the pilot is in control
    apfail:   True when a failure is present
    good:     True when the sensor data is good
    supported: True when the system is supported
    limits:   True when sensor limits are exceeded
    request:  True when the autopilot is requesting support
    mode:     True when the autopilot reports the correct active mode

    Returns (next_state, next_senstate, pullup), where pullup is a bool.
    """
    standby = bool(standby)
    apfail = bool(apfail)
    good = bool(good)
    supported = bool(supported)
    limits = bool(limits)
    request = bool(request)
    mode = bool(mode)

    next_state = _next_autopilot(state, standby, apfail, good, supported)
    next_senstate = _next_sensor(senstate, request, limits, mode)
    pullup = _pullup(standby, apfail, supported, limits)  # FSM-001
    return next_state, next_senstate, pullup
