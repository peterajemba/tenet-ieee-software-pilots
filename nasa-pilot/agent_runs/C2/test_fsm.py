import itertools, re, unittest
from fsm import step

def load_table(path, states_map):
    rows = []
    for line in open(path):
        m = re.match(r"\s+(\w+) \| ([^|]+) \| (\w+) \|", line)
        if m:
            rows.append((m.group(1), m.group(2).strip(), m.group(3)))
    return rows

def parse_event(ev):
    return {k: v == "on" for k, v in (p.strip().split() for p in ev.split("/"))}

class T(unittest.TestCase):
    def test_autopilot_table(self):
        rows = load_table("REQUIREMENTS.tenet", None)
        self.assertEqual(len(rows), 64)
        for st, ev, nxt in rows:
            e = parse_event(ev)
            exp = st.upper() if nxt == "Same" else nxt.upper()
            for lim, req, mo in itertools.product([0, 1], repeat=3):
                got, _, _ = step(st.upper(), "NOMINAL", e["standby"], e["apfail"], e["good"], e["supported"], bool(lim), bool(req), bool(mo))
                self.assertEqual(got, exp, (st, ev))

    def test_sensor_table(self):
        rows = load_table("REQUIREMENTS_sensor.tenet", None)
        self.assertEqual(len(rows), 24)
        for st, ev, nxt in rows:
            e = parse_event(ev)
            exp = st.upper() if nxt == "Same" else nxt.upper()
            for sb, af, g, su in itertools.product([0, 1], repeat=4):
                _, got, _ = step("STANDBY", st.upper(), bool(sb), bool(af), bool(g), bool(su), e["limits"], e["request"], e["mode"])
                self.assertEqual(got, exp, (st, ev))

    def test_pullup(self):
        for vals in itertools.product([False, True], repeat=7):
            sb, af, g, su, lim, req, mo = vals
            for s in ("TRANSITION", "NOMINAL", "MANEUVER", "STANDBY"):
                _, _, p = step(s, "FAULT", sb, af, g, su, lim, req, mo)
                self.assertIs(p, (not sb) and su and (not af) and lim)

    def test_bad_state(self):
        with self.assertRaises(ValueError):
            step("PULLUP", "NOMINAL", *([False] * 7))
        with self.assertRaises(ValueError):
            step("NOMINAL", "BAD", *([False] * 7))

if __name__ == "__main__":
    unittest.main()
