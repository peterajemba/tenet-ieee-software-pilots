# Questions on the requirements

Each point says which requirements it concerns and the choice made in `fsm.py`.

## Q1. "PULLUP" is not an autopilot state — FSM-007
FSM-007 says "from PULLUP to TRANSITION", but the listed autopilot states are TRANSITION, NOMINAL, MANEUVER and STANDBY, and PULLUP is otherwise only an output (FSM-001).
**Choice:** read PULLUP as MANEUVER (the pull-up manoeuvre state), so MANEUVER → TRANSITION when supported and good.

## Q2. "Latch" a pullup without saved state — FSM-001, INTERFACE.md
FSM-001 asks to *latch* a pullup, but `step()` must be pure and `pullup` is not an input, so a latch cannot be held across steps. It is also unclear whether a latched pullup should ever clear, and whether it should change the autopilot state.
**Choice:** `pullup` is computed each step from the current inputs: `limits and not standby and supported and not apfail`. It does not change any state. A caller wanting a true latch must hold it outside `step()`.

## Q3. TRANSITION with both pilot in control and supported+good — FSM-002 vs FSM-003
Both can be true at once and give different next states.
**Choice:** FSM-002 wins → STANDBY (pilot in control takes priority).

## Q4. NOMINAL with both pilot in control and data not good — FSM-005 vs FSM-004
**Choice:** FSM-005 wins → STANDBY.

## Q5. MANEUVER with pilot in control, data good and system supported — FSM-006 vs FSM-007
**Choice:** FSM-006 wins → STANDBY.

## Q6. STANDBY with failure and pilot not in control — FSM-009 vs FSM-008
**Choice:** FSM-009 wins → MANEUVER (failure handling first). FSM-009 has no standby condition, so a failure also moves STANDBY → MANEUVER while the pilot is still in control.

## Q7. Sensor NOMINAL with limits exceeded and no support request — FSM-010 vs FSM-011
**Choice:** FSM-010 wins → FAULT.

## Q8. FSM-004 has no source English text
The requirement notes its sentence was written from a formal version, so its exact intent (e.g. extra conditions) cannot be checked.
**Choice:** implemented as written: NOMINAL → MANEUVER when not good (subject to Q4).

## Q9. What happens when no requirement applies — all transition requirements
The requirements give only transitions, not what to do otherwise (e.g. MANEUVER with pilot in control but data not good, FSM-006; sensor FAULT while limits are still exceeded, FSM-012).
**Choice:** each machine stays in its current state.

## Q10. Timing: one transition per step or chained — all transition requirements
Unclear whether a new state's exits are checked in the same step, and whether the autopilot and sensor update from the same inputs at the same time.
**Choice:** synchronous, one transition per machine per step, decided from the current states and current inputs only. `pullup` uses the current inputs too.

## Q11. Input handling — INTERFACE.md
Unknown state names and non-bool inputs are not covered.
**Choice:** unknown state names raise `ValueError`; boolean inputs are read by truthiness.

## Q12. Meaning of conditions — FSM-001, FSM-010
"Exceeding sensor limits" could mean the `limits` input or the sensor being in FAULT; "supported without failures" could be one condition or two.
**Choice:** use the `limits` input directly; treat "supported" and "not apfail" as two separate conditions.

## Q13. Coupling between the two machines — FSM-001 to FSM-013
The sensor state does not appear in any autopilot requirement, and `good`, `request`, `mode` are given as independent inputs, so it is unclear whether `senstate` should affect the autopilot or `good`.
**Choice:** no coupling; each machine uses only the inputs its requirements name.

## Q14. Typos — FSM-005, FSM-006
"STANDBYwhen" (FSM-005) and a missing full stop (FSM-006).
**Choice:** read as "STANDBY when"; no effect on behaviour.
