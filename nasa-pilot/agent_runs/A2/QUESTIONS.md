# Questions on the requirements

Nobody could answer these during the task, so each records the choice made in `fsm.py`.

## Q1. There is no PULLUP state (FSM-007, FSM-001)
FSM-007 says "from PULLUP to TRANSITION", but the autopilot states are only TRANSITION, NOMINAL, MANEUVER and STANDBY, and `INTERFACE.md` lists the same four.
**Choice:** PULLUP is taken to mean MANEUVER (the state in which the aircraft pulls up). FSM-007 is coded as MANEUVER → TRANSITION when `supported and good`. A `state` of "PULLUP" raises `ValueError`.

## Q2. What "latch a pullup" means, and what releases it (FSM-001)
"Latch" means the pullup stays on after its cause ends, but FSM-001 does not say what ends it, and `step` must be pure, so the only memory is the state passed back in. FSM-001 also does not say whether it changes the autopilot state or only the `pullup` output.
**Choice:** the latch is held by the MANEUVER (pullup) state. When the FSM-001 condition (`limits and not standby and supported and not apfail`) holds, `pullup` is True and the autopilot goes to (or stays in) MANEUVER. `pullup` is True whenever the next state is MANEUVER. The latch is released only by leaving MANEUVER: FSM-006 (`standby and good`) or FSM-007 (`supported and good`, once the FSM-001 condition no longer holds). So the code adds transitions not in the FSM-002..009 list: TRANSITION/NOMINAL/STANDBY → MANEUVER on the FSM-001 condition.

## Q3. FSM-001 against other transitions in the same step (FSM-001, FSM-003, FSM-007, FSM-008)
With limits exceeded, the FSM-003 condition (TRANSITION → NOMINAL), the FSM-007 condition (MANEUVER → TRANSITION) or the FSM-008 condition (STANDBY → TRANSITION) can hold at the same time.
**Choice:** FSM-001 wins over each of them: the autopilot goes to / stays in MANEUVER. It cannot clash with FSM-002, FSM-005 or FSM-006 (they need `standby`, FSM-001 needs `not standby`) or FSM-009 (needs `apfail`, FSM-001 needs `not apfail`).

## Q4. TRANSITION with standby and supported-and-good (FSM-002, FSM-003)
Both can hold at once. **Choice:** FSM-002 (pilot in control → STANDBY) wins.

## Q5. NOMINAL with standby and not good (FSM-004, FSM-005)
Both can hold at once. **Choice:** FSM-005 (→ STANDBY) wins: the pilot is in control. Also, FSM-004 has no English text in the source; it was written from its formal version and was implemented as written ("not good" → MANEUVER).

## Q6. STANDBY with not standby and apfail (FSM-008, FSM-009)
Both can hold at once. **Choice:** FSM-009 (failure → MANEUVER) wins over FSM-008 (→ TRANSITION). FSM-009 also fires while the pilot is still in control (`standby` True); the requirement sets no condition on `standby`, so none was added, though moving to a pullup state while the pilot is in control may not be what was meant.

## Q7. Sensor NOMINAL with limits and not request (FSM-010, FSM-011)
Both can hold at once. **Choice:** FSM-010 (→ FAULT) wins over FSM-011 (→ TRANSITION).

## Q8. "When a failure occurs" (FSM-009)
"Occurs" could mean the moment the failure appears (an edge) or while it is present (a level). The interface gives only the current `apfail`, with no earlier value. **Choice:** level: `apfail` True.

## Q9. Staying put, one transition per step (all)
The requirements list only the transitions; they do not say a state holds when no condition is met, nor whether several transitions can chain in one step. **Choice:** each machine makes at most one transition per step and otherwise keeps its state.

## Q10. How the two machines relate (FSM-010..013, FSM-001..009)
No requirement links the sensor state to the autopilot state, or the autopilot's `request` / `mode` to its own state; and `good` / `limits` are separate inputs, not derived from the sensor state. It is also unclear whether `supported` and `request` are meant to be the same signal seen from two sides. **Choice:** the two machines are independent; each uses only the current inputs and its own current state (the autopilot does not see the new sensor state).

## Q11. Typos and missing text (FSM-005, FSM-006, FSM-007, FSM-008, FSM-009)
"STANDBYwhen" in FSM-005 is read as "STANDBY when". FSM-006 to FSM-009 lack a closing full stop; no meaning was taken from that.

## Q12. Bad inputs (interface)
Nothing says what to do with an unknown state name or a non-bool input. **Choice:** `ValueError` for an unknown state, `TypeError` for a non-bool flag.
