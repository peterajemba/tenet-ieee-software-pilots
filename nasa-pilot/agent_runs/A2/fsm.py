"""Flight-control mode logic: one step of the autopilot and sensor state machines.

Requirement IDs are given in comments where each requirement is carried out.
Choices made where the requirements are unclear are listed in QUESTIONS.md.
"""

AP_STATES = ("TRANSITION", "NOMINAL", "MANEUVER", "STANDBY")
SEN_STATES = ("NOMINAL", "FAULT", "TRANSITION")


def _check(state, senstate, flags):
    if state not in AP_STATES:
        raise ValueError("unknown autopilot state: %r" % (state,))
    if senstate not in SEN_STATES:
        raise ValueError("unknown sensor state: %r" % (senstate,))
    for name, value in flags.items():
        if not isinstance(value, bool):
            raise TypeError("%s must be a bool, got %r" % (name, value))


def _autopilot_next(state, standby, apfail, good, supported, latch):
    """Next autopilot state. At most one transition per step; earlier checks win."""
    if state == "TRANSITION":
        if standby:                      # FSM-002
            return "STANDBY"
        if latch:                        # FSM-001 (pullup latched; see QUESTIONS Q2/Q3)
            return "MANEUVER"
        if supported and good:           # FSM-003
            return "NOMINAL"
        return "TRANSITION"

    if state == "NOMINAL":
        if standby:                      # FSM-005 (wins over FSM-004, see QUESTIONS Q5)
            return "STANDBY"
        if latch:                        # FSM-001
            return "MANEUVER"
        if not good:                     # FSM-004
            return "MANEUVER"
        return "NOMINAL"

    if state == "MANEUVER":              # MANEUVER is the PULLUP state (QUESTIONS Q1)
        if standby and good:             # FSM-006
            return "STANDBY"
        if latch:                        # FSM-001: latch holds while its condition holds
            return "MANEUVER"
        if supported and good:           # FSM-007
            return "TRANSITION"
        return "MANEUVER"

    # state == "STANDBY"
    if apfail:                           # FSM-009 (wins over FSM-008, see QUESTIONS Q6)
        return "MANEUVER"
    if not standby:                      # FSM-008
        # FSM-001 condition implies not standby; latch sends the autopilot to the
        # pullup state rather than TRANSITION.
        if latch:                        # FSM-001
            return "MANEUVER"
        return "TRANSITION"
    return "STANDBY"


def _sensor_next(senstate, limits, request, mode):
    """Next sensor state. At most one transition per step; earlier checks win."""
    if senstate == "NOMINAL":
        if limits:                       # FSM-010 (wins over FSM-011, see QUESTIONS Q7)
            return "FAULT"
        if not request:                  # FSM-011
            return "TRANSITION"
        return "NOMINAL"

    if senstate == "FAULT":
        if not request and not limits:   # FSM-012
            return "TRANSITION"
        return "FAULT"

    # senstate == "TRANSITION"
    if request and mode:                 # FSM-013
        return "NOMINAL"
    return "TRANSITION"


def step(state, senstate, standby, apfail, good, supported, limits, request, mode):
    """One step of the mode logic.

    Returns (next_state, next_senstate, pullup), where pullup is a bool.
    """
    _check(state, senstate, {
        "standby": standby, "apfail": apfail, "good": good,
        "supported": supported, "limits": limits, "request": request,
        "mode": mode,
    })

    # FSM-001: the condition that latches a pullup.
    latch = limits and not standby and supported and not apfail

    next_state = _autopilot_next(state, standby, apfail, good, supported, latch)
    next_senstate = _sensor_next(senstate, limits, request, mode)

    # FSM-001 / FSM-007: the latch is held by the MANEUVER (pullup) state, so the
    # pullup output is on whenever the autopilot is in that state after this step,
    # and always on in a step where the FSM-001 condition holds.
    pullup = bool(latch or next_state == "MANEUVER")

    return next_state, next_senstate, pullup
