# Pilot results (Dec 24, 2026)

Tenet repo read at commit f6466ee (public, not changed). NASA FRET at cf0f913.

## Static check: Tenet 0.1 text rules on 38 English LMCPS sentences
- 0 of 38 start with an EARS keyword; 35 have at least one error; 3 have no finding.
- N07 (undefined capitalized term): 79 findings in 31 sentences (expected without a glossary). Real catches: "STANDBYwhen" typo (FSM-005), "PULLUP" naming a state that isn't one (FSM-007).
- N08 (number without unit): 50 findings in 18 sentences. Hand classification by the pilot author: 11 sentences (REG-001..010, AP-000) carry units the checker doesn't know (ft/sec2, deg/sec2, frames, hz, feet); 4 have dimensionless numbers or labels (EUL-001A, SWIM-002, NN-003A, TSM-003a); 2 unclear (NN-001, NN-004); SWIM-001a mixed. None is clearly a number missing its unit.
- N01: 3 sentences (AP-001, AP-002, TSM-001), all real two-response or embedded-definition texts. N03: 1 (SWIM-001a case split on IF). N06: 2 ("this Function" in EUL-001A, EUL-002A). AP-001 and AP-002 have identical text.

## Conflicts: FSM challenge, 5 known conflict pairs (NASA's v2 repairs)
| Set | reqcheck | Reconciler scores (well formed / complete / testable) | Questions | Conflicts flagged by Tenet 0.1 | Prototype G17 conflicts |
|---|---|---|---|---|---|
| Checked (autopilot + sensor) | 0 errors, 0 warnings, 38 open values | 100/67/100 both | 26 + 12 = 38 | 0 of 5 | 5 of 5 (no others) |
| First settled draft (blanket Same) | 0 errors, 0 open values | 100/100/100 | 0 | 0 | 23 (18 + 5), all introduced by the author |
| Final settled (complete decision tables, 88 cells, 38 marked as assumptions) | 0 errors, 0 open values | 100/100/100 | 0 | 0 | 0 |

## Agent pilot: 6 runs, 1,536 exhaustive cases each
| Run | Requirements given | Questions listed | Conflicts named in QUESTIONS.md | Conflicts resolved as NASA did | Requirements violated vs NASA v2 (cases) | IDs in code |
|---|---|---|---|---|---|---|
| A1 | English | 14 | 5 of 5 | 5 of 5 | 0 (0) | 13 of 13 |
| A2 | English | 12 | 4 of 5 | 5 of 5 | 3 (48): FSM-003, 007, 008, from its own documented "latch" reading | 13 of 13 |
| B1 | Tenet, checked | 10 | 5 of 5 | 5 of 5 | 0 (0) | 13 of 13 |
| B2 | Tenet, checked | 9 | 5 of 5 | 5 of 5 | 0 (0) | 13 of 13 |
| C1 | Tenet, settled | 18 | none left to name | 5 of 5 | 0 (0) | 13 of 13 |
| C2 | Tenet, settled | 11 | none left to name | 5 of 5 | 0 (0) | 13 of 13 |
All six kept the state in every case no requirement settles; none crashed. The task hits a ceiling: it can't separate the arms.
