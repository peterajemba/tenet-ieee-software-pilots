"""Flight-control mode logic: one synchronous step of the autopilot and sensor FSMs.

Implements REQUIREMENTS.md (FSM-001 .. FSM-013) behind the interface in INTERFACE.md.
Choices made where the requirements are unclear or conflict are listed in QUESTIONS.md
(referred to below as Q1, Q2, ...).

General rules (see QUESTIONS.md):
- Next states are computed from the current states and the current inputs only; a
  transition taken in this step does not enable another transition in the same step (Q10).
- When no requirement applies, a machine stays in its current state (Q9).
- When two requirements apply to the same state at once, the priority given in the
  comments is used (Q3-Q7).
"""

AP_STATES = ("TRANSITION", "NOMINAL", "MANEUVER", "STANDBY")
SEN_STATES = ("NOMINAL", "FAULT", "TRANSITION")


def _next_autopilot(state, standby, apfail, good, supported):
    if state == "TRANSITION":
        # Q3: FSM-002 (pilot in control) has priority over FSM-003.
        if standby:
            return "STANDBY"  # FSM-002
        if supported and good:
            return "NOMINAL"  # FSM-003
        return "TRANSITION"

    if state == "NOMINAL":
        # Q4: FSM-005 (pilot in control) has priority over FSM-004.
        if standby:
            return "STANDBY"  # FSM-005
        if not good:
            return "MANEUVER"  # FSM-004
        return "NOMINAL"

    if state == "MANEUVER":
        # Q1: "PULLUP" in FSM-007 is read as the MANEUVER state.
        # Q5: FSM-006 (pilot in control) has priority over FSM-007.
        if standby and good:
            return "STANDBY"  # FSM-006
        if supported and good:
            return "TRANSITION"  # FSM-007
        return "MANEUVER"

    if state == "STANDBY":
        # Q6: FSM-009 (failure) has priority over FSM-008.
        if apfail:
            return "MANEUVER"  # FSM-009
        if not standby:
            return "TRANSITION"  # FSM-008
        return "STANDBY"

    raise ValueError("unknown autopilot state: %r" % (state,))


def _next_sensor(senstate, limits, request, mode):
    if senstate == "NOMINAL":
        # Q7: FSM-010 (limits exceeded) has priority over FSM-011.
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
    # FSM-001: limits exceeded, pilot not in control, system supported, no failure.
    # Q2: computed from the current inputs on every step; "latch" cannot be kept across
    # steps because step() must be pure and pullup is not an input.
    return limits and not standby and supported and not apfail


def step(state, senstate, standby, apfail, good, supported, limits, request, mode):
    """One step of the mode logic.

    Returns (next_state, next_senstate, pullup), where pullup is a bool.
    """
    # Q11: inputs are read by truthiness; states must be one of the listed names.
    standby = bool(standby)
    apfail = bool(apfail)
    good = bool(good)
    supported = bool(supported)
    limits = bool(limits)
    request = bool(request)
    mode = bool(mode)

    if state not in AP_STATES:
        raise ValueError("unknown autopilot state: %r" % (state,))
    if senstate not in SEN_STATES:
        raise ValueError("unknown sensor state: %r" % (senstate,))

    next_state = _next_autopilot(state, standby, apfail, good, supported)
    next_senstate = _next_sensor(senstate, limits, request, mode)
    pullup = _pullup(standby, apfail, supported, limits)  # FSM-001
    return next_state, next_senstate, bool(pullup)
