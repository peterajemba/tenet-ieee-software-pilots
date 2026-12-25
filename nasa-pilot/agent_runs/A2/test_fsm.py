import itertools
import unittest
from fsm import step, AP_STATES, SEN_STATES

F, T = False, True

def run(state="TRANSITION", senstate="NOMINAL", standby=F, apfail=F, good=F,
        supported=F, limits=F, request=T, mode=F):
    return step(state, senstate, standby, apfail, good, supported, limits, request, mode)

class Tests(unittest.TestCase):
    def test_fsm002(self): self.assertEqual(run("TRANSITION", standby=T)[0], "STANDBY")
    def test_fsm003(self): self.assertEqual(run("TRANSITION", supported=T, good=T)[0], "NOMINAL")
    def test_fsm004(self): self.assertEqual(run("NOMINAL", good=F)[0], "MANEUVER")
    def test_fsm005(self): self.assertEqual(run("NOMINAL", standby=T, good=T)[0], "STANDBY")
    def test_fsm006(self):
        self.assertEqual(run("MANEUVER", standby=T, good=T)[0], "STANDBY")
        self.assertEqual(run("MANEUVER", standby=T, good=F)[0], "MANEUVER")
    def test_fsm007(self): self.assertEqual(run("MANEUVER", supported=T, good=T)[0], "TRANSITION")
    def test_fsm008(self): self.assertEqual(run("STANDBY", standby=F)[0], "TRANSITION")
    def test_fsm009(self): self.assertEqual(run("STANDBY", standby=T, apfail=T)[0], "MANEUVER")
    def test_stay(self):
        self.assertEqual(run("NOMINAL", good=T)[0], "NOMINAL")
        self.assertEqual(run("STANDBY", standby=T)[0], "STANDBY")
    def test_fsm001(self):
        for s in AP_STATES:
            ns, _, p = run(s, limits=T, supported=T, good=T)
            self.assertTrue(p); self.assertEqual(ns, "MANEUVER")
        # latch holds in MANEUVER even though FSM-007 condition holds
        self.assertEqual(run("MANEUVER", limits=T, supported=T, good=T)[0], "MANEUVER")
        # condition off -> released by FSM-007
        self.assertEqual(run("MANEUVER", limits=F, supported=T, good=T), ("TRANSITION", "NOMINAL", False))
    def test_sensor(self):
        self.assertEqual(run(senstate="NOMINAL", limits=T)[1], "FAULT")
        self.assertEqual(run(senstate="NOMINAL", request=F)[1], "TRANSITION")
        self.assertEqual(run(senstate="NOMINAL", request=F, limits=T)[1], "FAULT")
        self.assertEqual(run(senstate="FAULT", request=F)[1], "TRANSITION")
        self.assertEqual(run(senstate="FAULT", request=F, limits=T)[1], "FAULT")
        self.assertEqual(run(senstate="TRANSITION", request=T, mode=T)[1], "NOMINAL")
        self.assertEqual(run(senstate="TRANSITION", request=T, mode=F)[1], "TRANSITION")
    def test_exhaustive_invariants(self):
        for s, ss in itertools.product(AP_STATES, SEN_STATES):
            for b in itertools.product([F, T], repeat=7):
                ns, nss, p = step(s, ss, *b)
                self.assertIn(ns, AP_STATES); self.assertIn(nss, SEN_STATES)
                self.assertIsInstance(p, bool)
                standby, apfail, good, supported, limits, request, mode = b
                if limits and not standby and supported and not apfail:
                    self.assertTrue(p)
    def test_bad_input(self):
        with self.assertRaises(ValueError): run("PULLUP")
        with self.assertRaises(TypeError): step("NOMINAL", "NOMINAL", 1, F, F, F, F, F, F)

if __name__ == "__main__":
    unittest.main()
