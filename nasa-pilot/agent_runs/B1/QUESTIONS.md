# Open questions and the choices made in `fsm.py`

**Q1. Two requirements files, not one** (all IDs).
TASK.md says the folder holds one requirements file, but there are two: `REQUIREMENTS.tenet` (autopilot, FSM-001 to FSM-009) and `REQUIREMENTS_sensor.tenet` (sensor, FSM-010 to FSM-013).
*Choice:* `INTERFACE.md` asks for `senstate`, `request` and `mode`, which only the sensor file uses, so both files are implemented.

**Q2. Pullup cannot be latched in a pure function** (FSM-001).
FSM-001 says the Autopilot shall *latch* Pullup, and its test says Pullup "is set and stays set". `INTERFACE.md` requires a pure function with no saved state and gives no input for the previous Pullup value, so a latch can't be built. FSM-001 also never says what clears the latch, or whether it stays set once the WHILE conditions stop holding.
*Choice:* `pullup = not standby and supported and not apfail and limits`, from this step's inputs only. Pullup "stays set" only while the inputs keep it set. To get a real latch, the interface would need a previous-Pullup input (or Pullup would need to be tied to a state), plus a requirement saying what releases it.

**Q3. Several transitions can fire at once, and no priority is given** (FSM-002/003, FSM-004/005, FSM-006/007, FSM-008/009, FSM-010/011).
- Transition with standby, good and supported: FSM-002 says Standby, FSM-003 says Nominal. *Choice:* Standby (the pilot's control wins).
- Nominal with standby and not good: FSM-005 says Standby, FSM-004 says Maneuver. *Choice:* Standby (the pilot's control wins).
- Maneuver with standby, good and supported: FSM-006 says Standby, FSM-007 says Transition. *Choice:* Standby (the pilot's control wins).
- Standby with apfail and not standby: FSM-009 says Maneuver, FSM-008 says Transition. *Choice:* Maneuver (the failure wins).
- Sensor Nominal with limits and no request: FSM-010 says Fault, FSM-011 says Transition. *Choice:* Fault (the fault wins).

**Q4. Many state/event pairs are marked `[unsettled]`, with nothing said about any other input combination** (every state table row marked `[unsettled]`; FSM-002 to FSM-013).
For example, nothing covers Transition with not good, any state with Failure except Standby, Standby with Pilot in Control, or sensor Fault with limits exceeded.
*Choice:* whenever no requirement fires, the machine stays in its current state. This also means a Failure in Transition, Nominal or Maneuver causes no transition.

**Q5. WHILE wording for a one-off transition** (FSM-002 to FSM-008, FSM-011 to FSM-013).
These say "WHILE in X and C, shall change to Y", which reads as a continuing condition, not a single event.
*Choice:* treated as "on any step where the state is X and C holds, the next state is Y", which is what each Verify line tests.

**Q6. FSM-007's source state** (FSM-007).
The original English names the source state PULLUP, which is neither an autopilot state nor in the state list. The Tenet text writes `[Maneuver]`, and the state table puts the row under Maneuver.
*Choice:* Maneuver.

**Q7. Pullup and the autopilot state** (FSM-001, FSM-004, FSM-009).
FSM-001 does not say whether Pullup depends on the autopilot state (for example, only in Maneuver), or how it relates to the Maneuver state.
*Choice:* Pullup depends only on the inputs that FSM-001 names, and not on `state` or `senstate`.

**Q8. Inputs outside the allowed values** (interface; no requirement ID).
Nothing says what happens with an unknown state string.
*Choice:* `step` raises `ValueError`. Boolean inputs are converted with `bool()`.

**Q9. FSM-004 has no source text** (FSM-004).
The source gives FSM-004 only in formal form, and the English was reconstructed.
*Choice:* implemented as the reconstructed text and the state table say (Nominal and not good gives Maneuver).

**Q10. The autopilot and sensor are not linked** (FSM-001 to FSM-013).
The `good`, `request` and `mode` inputs are independent, and nothing ties them to `senstate` or `state` (for example, `good` is not derived from the sensor being Nominal).
*Choice:* the two machines step independently on the same call, with no coupling beyond the shared `limits` input (FSM-001 and FSM-010/012).
