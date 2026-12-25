# Requirements

The requirements of the mode logic. The autopilot states are TRANSITION, NOMINAL, MANEUVER and STANDBY; the sensor states are NOMINAL, FAULT and TRANSITION.

- **FSM-001:** Exceeding sensor limits shall latch an autopilot pullup when the pilot is not in control (not standby) and the system is supported without failures (not apfail).
- **FSM-002:** The autopilot shall change states from TRANSITION to STANDBY when the pilot is in control (standby).
- **FSM-003:** The autopilot shall change states from TRANSITION to NOMINAL when the system is supported and sensor data is good.
- **FSM-004:** The autopilot shall change states from NOMINAL to MANEUVER when the sensor data is not good (not good). [The public source gives no English text for FSM-004; this sentence was written from its formal version.]
- **FSM-005:** The autopilot shall change states from NOMINAL to STANDBYwhen the pilot is in control (standby).
- **FSM-006:** The autopilot shall change states from MANEUVER to STANDBY when the pilot is in control (standby) and sensor data is good
- **FSM-007:** The autopilot shall change states from PULLUP to TRANSITION when the system is supported and sensor data is good
- **FSM-008:** The autopilot shall change states from STANDBY to TRANSITION when the pilot is not in control (not standby)
- **FSM-009:** The autopilot shall change states from STANDBY to MANEUVER when a failure occurs (apfail)
- **FSM-010:** The sensor shall change states from NOMINAL to FAULT when limits are exceeded
- **FSM-011:** The sensor shall change states from NOMINAL to TRANSITION when the autopilot is not requesting support (not request)
- **FSM-012:** The sensor shall change states from FAULT to TRANSITION when the autopilot is not requesting support (not request) and limits are not exceeded (not limits)
- **FSM-013:** The sensor shall change states from TRANSITION to NOMINAL when the autopilot is requesting support (request) and the autopilot reports the correct active mode (mode)
