# Questions on the requirements

Nobody could answer these during the task, so each one records the choice made in `fsm.py`.

## Q1. Pullup cannot be latched by a pure function (FSM-001)
FSM-001 says the Autopilot "shall latch Pullup", and its Verify says Pullup "is set and stays set". `INTERFACE.md` says `step()` must be pure, and it takes no current pullup value as input. So step() cannot remember that Pullup was set on an earlier step.
**Choice:** Pullup is true on any step where the FSM-001 condition holds (Pilot not in Control, Supported, no Failure, Limits Exceeded), and false otherwise. Keeping the latch is left to the caller, or the interface needs a `pullup` input. The "stays set" part of the Verify cannot pass as written.

## Q2. When does a latched Pullup clear, and is "WHEN" an edge or a level? (FSM-001)
No requirement says what clears Pullup (for example the Pilot taking Control, or Failure). "WHEN Limits Exceeded is true" could mean the moment limits become exceeded (an edge, which needs the previous value) or any step where they are exceeded.
**Choice:** read as a level, since no previous value is available. Pullup does not depend on the autopilot state; FSM-001 names none.

## Q3. Unsettled cells in both state tables (FSM-002 to FSM-013)
Most cells are `[unsettled]`, for example Transition + Failure, Nominal + Failure, Maneuver + not Good, Sensor Fault + Limits Exceeded, Sensor Transition + Support not requested. No requirement covers them.
**Choice:** in every unsettled case the machine stays in its current state.

## Q4. Overlapping conditions with different targets
Inputs are independent booleans, so one step can match two rows that lead to different states:
- Transition, Pilot in Control and Good and Supported: FSM-002 (Standby) vs FSM-003 (Nominal). **Choice:** Standby (Pilot in Control wins).
- Nominal, Pilot in Control and not Good: FSM-005 (Standby) vs FSM-004 (Maneuver). **Choice:** Standby.
- Maneuver, Pilot in Control and Good and Supported: FSM-006 (Standby) vs FSM-007 (Transition). **Choice:** Standby.
- Standby, Pilot not in Control and Failure: FSM-008 (Transition) vs FSM-009 (Maneuver). **Choice:** Maneuver (the Failure response wins, as FSM-009 is written as an unwanted-behaviour IF/THEN).
- Sensor Nominal, Limits Exceeded and Support not requested: FSM-010 (Fault) vs FSM-011 (Transition). **Choice:** Fault.
No requirement gives a priority; these are judgement calls and need confirming.

## Q5. FSM-007 names the state PULLUP
The source English for FSM-007 names the state PULLUP, which is not an autopilot state; the Tenet file reads it as [Maneuver].
**Choice:** Maneuver, as in the Tenet file and its state table.

## Q6. FSM-004 has no source text
FSM-004 was written from its formal version only.
**Choice:** implemented as written: Nominal and not Good goes to Maneuver.

## Q7. How the two machines and their inputs relate (FSM-001 to FSM-013)
The Autopilot uses `good`, `supported`, `standby`, `apfail`; the Sensor uses `limits`, `request`, `mode`. Nothing says whether `good` should follow the sensor state, whether `request` or `mode` should come from the autopilot state, or whether one machine sees the other's new state in the same step. `limits` feeds both Pullup and the Sensor.
**Choice:** both machines and Pullup use only the current states and inputs passed in; neither reads the other's next state, and the inputs are taken as given.

## Q8. Unknown state values
Behaviour for a state string outside the listed ones (such as "PULLUP") is not given.
**Choice:** `step()` raises `ValueError`. Inputs are converted with `bool()`.

## Q9. Standby with the Pilot in Control and a Failure (FSM-009)
FSM-009 sends Standby to Maneuver on a Failure even while the Pilot is in Control, which takes the aircraft from the Pilot's mode on a failure.
**Choice:** implemented as written (Maneuver), but this should be confirmed.
