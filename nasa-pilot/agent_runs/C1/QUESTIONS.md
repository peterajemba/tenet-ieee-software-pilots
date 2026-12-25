# Questions on the requirements

Nobody could answer these during the task, so each records the choice made in `fsm.py`.

## Pullup output (FSM-001)

1. **When is Pullup false?** (FSM-001) FSM-001 only says when Pullup is *set*; nothing says when it is cleared or what it is otherwise.
   *Choice:* Pullup is `True` exactly when FSM-001's conditions hold on the current inputs, and `False` in every other case.

2. **"WHEN Limits Exceeded is true": edge or level?** (FSM-001) "WHEN" can mean the moment limits becomes true (a rising edge). `step` must be pure and gets no previous inputs, so an edge cannot be detected.
   *Choice:* level-triggered: Pullup is set on every step where limits is true and the WHILE conditions hold.

3. **Does Pullup depend on the autopilot or sensor state?** (FSM-001, FSM-007, FSM-010) FSM-001 names no state. It reads the standby *input*, not the Standby *state*, so Pullup can be set while the autopilot is in Standby, Transition or Nominal, and whatever the sensor state (even Nominal, before FSM-010 moves it to Fault). FSM-007's source names a state "PULLUP", which hints Pullup may once have been tied to Maneuver.
   *Choice:* Pullup depends only on the inputs standby, supported, apfail and limits, not on any state; it is computed from the current step's inputs, not the next states.

4. **Does Pullup need Good data?** (FSM-001) FSM-001 doesn't mention good.
   *Choice:* good is ignored for Pullup.

## Autopilot (FSM-002 to FSM-009)

5. **FSM-007 names a state PULLUP that doesn't exist.** (FSM-007) The requirements file says the source's English names the state PULLUP and it was "settled as Maneuver".
   *Choice:* followed the settled text: Maneuver -> Transition. A `PULLUP` state passed to `step` raises `ValueError`.

6. **FSM-004 has no source text.** (FSM-004) It was written from the formal version only.
   *Choice:* implemented as written (Nominal, Pilot not in Control, data not Good -> Maneuver).

7. **Cells no requirement settles are held in the same state.** (FSM-002 to FSM-009; the "Same" rows of the state table) The table marks Same as an assumption, not a requirement. Cells concerned:
   - Transition, Pilot not in Control, not (Supported and Good): stays Transition with no time-out or other exit (FSM-002, FSM-003).
   - Nominal, Pilot not in Control, Good: stays Nominal (FSM-004, FSM-005).
   - Maneuver, Pilot not in Control, not (Supported and Good): stays Maneuver (FSM-007).
   - Maneuver, Pilot **in** Control, data not Good: stays Maneuver although the Pilot has Control (FSM-006). This looks risky: the autopilot keeps maneuvering while the Pilot is in control.
   - Standby, Pilot in Control, no Failure: stays Standby (FSM-008, FSM-009).
   *Choice:* keep the current state in all these cells, as the table assumes.

8. **Failure is ignored outside Standby.** (FSM-003, FSM-004, FSM-005, FSM-006, FSM-007, FSM-009) Only FSM-009 reacts to apfail. A Failure in Transition still allows FSM-003 to go to Nominal, and a Failure in Nominal with Good data keeps Nominal.
   *Choice:* implemented as written: apfail affects the autopilot only in Standby (and Pullup, FSM-001).

9. **FSM-009 overrides the Pilot being in Control.** (FSM-008, FSM-009) In Standby with a Failure, FSM-009 goes to Maneuver even when the Pilot is in Control; the state table agrees. It is odd that a failure takes the aircraft from the pilot into Maneuver.
   *Choice:* followed FSM-009 and the table: Standby + Failure -> Maneuver whatever standby is. FSM-008 and FSM-009 never both apply (FSM-008 needs no Failure), so there is no priority conflict.

10. **Priority between requirements in the same state.** (FSM-002/FSM-003, FSM-004/FSM-005, FSM-006/FSM-007) Each pair is mutually exclusive on standby, so no conflict arises.
    *Choice:* no priority was needed; the code checks the standby-on requirement first.

## Sensor (FSM-010 to FSM-013)

11. **Sensor leaves Nominal whenever support isn't requested.** (FSM-011) In Nominal with no request and limits not exceeded the sensor goes to Transition, so it only stays Nominal while the autopilot keeps requesting support. This may be intended, but it is unusual.
    *Choice:* implemented as written.

12. **FSM-013 ignores limits.** (FSM-010, FSM-013) Transition with request and correct mode goes to Nominal even when limits are exceeded; FSM-010 then moves it to Fault on the next step, so the sensor briefly reports Nominal while limits are exceeded.
    *Choice:* implemented as written (Transition -> Nominal regardless of limits).

13. **Cells no requirement settles are held in the same state.** (FSM-010 to FSM-013; the "Same" rows)
    - Nominal with request on and limits off: stays Nominal (FSM-011).
    - Fault with request on or limits on: stays Fault; there is no direct Fault -> Nominal path (FSM-012).
    - Transition without (request and mode): stays Transition; no Transition -> Fault even when limits are exceeded (FSM-010, FSM-013).
    *Choice:* keep the current state, as the table assumes.

## Both machines

14. **How the two machines relate.** (FSM-001 to FSM-013) The autopilot reads `good`, the sensor reads `request` and `mode`, but no requirement ties these inputs to the other machine's state (for example good to sensor Nominal, or request/mode to autopilot state). senstate is never read by the autopilot logic, and the autopilot state is never read by the sensor logic.
    *Choice:* treat all inputs as independent values given by the caller; the two machines don't read each other's state.

15. **One `limits` input for two systems.** (FSM-001, FSM-010, FSM-011, FSM-012) Both files define "Limits Exceeded" as the limits input.
    *Choice:* the single `limits` argument feeds both Pullup and the sensor.

16. **Order of update.** (all) Nothing says whether the autopilot and sensor update together or one after the other.
    *Choice:* both next states and Pullup are computed from the current states and inputs only (simultaneous update).

17. **Invalid inputs.** (INTERFACE.md) Nothing says what to do with an unknown state string or a non-bool input.
    *Choice:* unknown states raise `ValueError`; inputs are converted with `bool()`.

18. **Initial state.** (all) No requirement gives the start state of either machine.
    *Choice:* not needed by `step`, which always receives the current states; none is assumed.
