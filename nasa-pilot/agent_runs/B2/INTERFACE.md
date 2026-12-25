# Interface

Write a Python 3 module `fsm.py` with this function:

```python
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
```

`step` is called once per step with the current states and inputs, and must be a pure function: no global or saved state between calls. Use only the Python standard library.
