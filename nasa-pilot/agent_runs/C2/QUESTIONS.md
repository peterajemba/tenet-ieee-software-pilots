# Questions on the requirements

Each item names the requirement IDs it concerns and the choice made in `fsm.py`.
Nobody could be asked during the task, so every choice below is an assumption.

## Q-1. Cells no requirement settles (all FSM-002..FSM-013)
Both state tables mark many state/input cells "Same", and say Same is an
assumption, not a requirement. Autopilot examples: Transition with pilot not in
Control and the system not Supported or data not Good; Nominal with pilot not
in Control and data Good; Standby with pilot in Control and no Failure. Sensor
examples: Nominal with a Support request and limits not exceeded; Fault with a
request or limits exceeded; Transition without both request and Mode.
**Choice:** the state stays the same in every such cell, matching the tables.

## Q-2. FSM-001: "WHEN Limits Exceeded is true" — edge or level, and Pullup otherwise
"WHEN" can mean the moment limits become exceeded (an edge). `step()` must be
pure with no saved state, so it cannot see the previous value of `limits`. Also,
nothing says what Pullup is when the conditions do not hold, or whether it stays
set once set (latched).
**Choice:** level-triggered on this step's inputs: `pullup = (not standby) and
supported and (not apfail) and limits`; False in every other case; not latched.

## Q-3. FSM-009 vs pilot Control (FSM-009, FSM-008)
FSM-009 sends Standby to Maneuver on any Failure, even when the pilot is in
Control. Leaving pilot-held Standby for Maneuver on a failure is unusual and may
not be intended; FSM-008 by contrast only acts when the pilot is not in Control.
**Choice:** followed the text and the table: Failure in Standby always goes to
Maneuver, whatever `standby` is.

## Q-4. Maneuver with pilot in Control and bad data (FSM-006, FSM-007)
FSM-006 only moves Maneuver to Standby when the data is Good. With the pilot in
Control but data not Good, no requirement acts, so the autopilot stays in
Maneuver while the pilot has control. This looks like a gap.
**Choice:** stays in Maneuver (table's "Same").

## Q-5. Failure ignored in Transition and Maneuver (FSM-003, FSM-007)
FSM-003 (Transition to Nominal) and FSM-007 (Maneuver to Transition) do not
mention Failure, so the autopilot can move toward Nominal with `apfail` true.
FSM-008 does guard on no Failure. Possibly an omission.
**Choice:** followed the text: `apfail` is not a condition for FSM-003 or FSM-007.

## Q-6. FSM-007 names the state PULLUP in the source
The source English for FSM-007 names a state PULLUP, which is not one of the
autopilot states; the requirements file settled it as Maneuver. Pullup is also
the name of an output (FSM-001), so the source may have meant something else.
**Choice:** Maneuver, as written in REQUIREMENTS.tenet. An unknown state string
such as "PULLUP" passed to `step()` raises ValueError (see Q-10).

## Q-7. FSM-004 has no source text
FSM-004 was written from its formal version only; the English was reconstructed.
Note it does not mention Supported or Failure.
**Choice:** implemented as written: Nominal, pilot not in Control, data not
Good -> Maneuver, regardless of `supported` and `apfail`.

## Q-8. Sensor: Limits Exceeded ignored in FSM-013; Nominal with a request (FSM-010, FSM-011, FSM-013)
FSM-013 moves Transition to Nominal with a Support request and correct Mode
even while limits are exceeded; the next step FSM-010 would then send it to
Fault. Also, a Nominal sensor with a request and limits not exceeded stays
Nominal (no requirement) — probably intended but unstated.
**Choice:** followed the text and the table: `limits` is not a condition for
FSM-013; Nominal with a request and no limits stays Nominal. FSM-010 is checked
before FSM-011 in Nominal; they cannot both apply, so order does not matter.

## Q-9. How the two machines and the inputs relate (FSM-001..FSM-013)
The requirements treat `good`, `supported`, `request` and `mode` as independent
inputs. Nothing says whether "sensor data is Good" should follow the sensor
state (e.g. sensor Nominal), whether the autopilot's request for support
relates to `supported`, or whether `mode` should follow the autopilot state.
Likewise Pullup depends on the `standby` input, not the autopilot state, so it
can be set while the autopilot is in Standby if `standby` is false.
**Choice:** the two machines are computed independently from the given inputs
in the same step; neither reads the other's state; `limits` is shared by
FSM-001 and FSM-010/FSM-012 as given. Pullup does not depend on either state.

## Q-10. Invalid inputs (interface, not a requirement ID)
Nothing says what to do with a state string outside the listed values or with
non-bool inputs.
**Choice:** an unknown `state` or `senstate` raises ValueError; boolean inputs
are converted with `bool()`.

## Q-11. Timing of outputs (FSM-001..FSM-013)
"one step later" in the Verify lines says states change on the next step. It is
not said whether Pullup applies on the same step or the next, or whether it
uses the current or next autopilot state.
**Choice:** Pullup is returned in the same call as the next states and is
computed from the current step's inputs only.
