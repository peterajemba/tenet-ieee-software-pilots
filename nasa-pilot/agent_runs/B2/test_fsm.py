import itertools, unittest
from fsm import step, AP_STATES, SEN_STATES

def s(state="TRANSITION", sen="NOMINAL", standby=False, apfail=False, good=False,
      supported=False, limits=False, request=True, mode=False):
    return step(state, sen, standby, apfail, good, supported, limits, request, mode)

class T(unittest.TestCase):
    def test_fsm001(self):
        self.assertTrue(s(supported=True, limits=True)[2])
        self.assertFalse(s(supported=True, limits=True, standby=True)[2])
        self.assertFalse(s(supported=True, limits=True, apfail=True)[2])
        self.assertFalse(s(supported=False, limits=True)[2])
    def test_ap(self):
        self.assertEqual(s("TRANSITION", standby=True)[0], "STANDBY")
        self.assertEqual(s("TRANSITION", supported=True, good=True)[0], "NOMINAL")
        self.assertEqual(s("NOMINAL", good=False)[0], "MANEUVER")
        self.assertEqual(s("NOMINAL", standby=True, good=True)[0], "STANDBY")
        self.assertEqual(s("MANEUVER", standby=True, good=True)[0], "STANDBY")
        self.assertEqual(s("MANEUVER", supported=True, good=True)[0], "TRANSITION")
        self.assertEqual(s("STANDBY", standby=False)[0], "TRANSITION")
        self.assertEqual(s("STANDBY", standby=True, apfail=True)[0], "MANEUVER")
        self.assertEqual(s("STANDBY", standby=False, apfail=True)[0], "MANEUVER")
    def test_sen(self):
        self.assertEqual(s(sen="NOMINAL", limits=True)[1], "FAULT")
        self.assertEqual(s(sen="NOMINAL", request=False)[1], "TRANSITION")
        self.assertEqual(s(sen="FAULT", request=False, limits=False)[1], "TRANSITION")
        self.assertEqual(s(sen="TRANSITION", request=True, mode=True)[1], "NOMINAL")
    def test_total(self):
        for st, se in itertools.product(AP_STATES, SEN_STATES):
            for b in itertools.product([False, True], repeat=7):
                r = step(st, se, *b)
                self.assertIn(r[0], AP_STATES); self.assertIn(r[1], SEN_STATES)
                self.assertIsInstance(r[2], bool)
    def test_bad(self):
        with self.assertRaises(ValueError): s("PULLUP")
        with self.assertRaises(ValueError): s(sen="X")

unittest.main()
