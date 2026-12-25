import itertools, re, unittest
from fsm import step

NAME = {"Transition": "TRANSITION", "Nominal": "NOMINAL", "Maneuver": "MANEUVER",
        "Standby": "STANDBY", "Fault": "FAULT"}

def rows(path):
    with open(path) as f:
      for line in f:
          m = re.match(r"\s+(\w+) \| ([^|]+) \| (\w+) \|", line)
          if m:
              ev = dict(re.findall(r"(\w+) (on|off)", m.group(2)))
              yield m.group(1), {k: v == "on" for k, v in ev.items()}, m.group(3)

class T(unittest.TestCase):
    def test_autopilot_table(self):
        n = 0
        for s, ev, nxt in rows("REQUIREMENTS.tenet"):
            for lim, req, mode in itertools.product([False, True], repeat=3):
                got = step(NAME[s], "NOMINAL", ev["standby"], ev["apfail"], ev["good"],
                           ev["supported"], lim, req, mode)[0]
                self.assertEqual(got, NAME[s] if nxt == "Same" else NAME[nxt], (s, ev))
            n += 1
        self.assertEqual(n, 64)

    def test_sensor_table(self):
        n = 0
        for s, ev, nxt in rows("REQUIREMENTS_sensor.tenet"):
            for b in itertools.product([False, True], repeat=4):
                got = step("STANDBY", NAME[s], *b, ev["limits"], ev["request"], ev["mode"])[1]
                self.assertEqual(got, NAME[s] if nxt == "Same" else NAME[nxt], (s, ev))
            n += 1
        self.assertEqual(n, 24)

    def test_pullup(self):
        for st in ["TRANSITION", "NOMINAL", "MANEUVER", "STANDBY"]:
            for sb, af, g, sup, lim, req, mo in itertools.product([False, True], repeat=7):
                p = step(st, "FAULT", sb, af, g, sup, lim, req, mo)[2]
                self.assertIs(p, (not sb) and sup and (not af) and lim)

    def test_bad_state(self):
        with self.assertRaises(ValueError):
            step("PULLUP", "NOMINAL", *[False]*7)
        with self.assertRaises(ValueError):
            step("NOMINAL", "BAD", *[False]*7)

if __name__ == "__main__":
    unittest.main()
