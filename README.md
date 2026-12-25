# Tenet pilots for "Introduction to Tenet" (IEEE Software)

Files and scripts behind the NASA pilot results in the article *Introduction to Tenet: a checkable requirements language that grew from its failures*. Tenet itself is at https://github.com/peterajemba/tenet.

Everything here runs on standard Python 3 with nothing to install. Use `python -I` so nothing is imported from the current folder.

## What is here

| Folder | What it holds | Article section |
| --- | --- | --- |
| `nasa-pilot/data/` | Two files copied unchanged from NASA's FRET repository (Apache License 2.0, commit cf0f913): the LMCPS English requirements with their FRET formalizations, and the finite-state-machine (FSM) challenge. See `SOURCE.md`. | Results |
| `nasa-pilot/scripts/static_check.py` | Wraps each of the 38 English sentences as a one-requirement Tenet set and runs Tenet 0.1's text rules. | Tenet 0.1 on 38 English requirements |
| `nasa-pilot/tenet_sets/` | The FSM challenge written as Tenet sets: checked (with open values) and settled, each with a `.guards` file. | Conflicts that form cannot show (Table 1) |
| `nasa-pilot/scripts/guard_overlap.py` | The prototype of the clash rule that became N17 in Tenet 0.2 (printed here as G17). | Table 1 |
| `nasa-pilot/scripts/make_settled_tables.py` | Writes the settled sets' complete decision tables. | Table 1 |
| `nasa-pilot/agent_runs/` | The six agent builds of the FSM step function (A = English, B = checked Tenet, C = settled Tenet), each with the task, the requirements it was given, its questions file, its code and its tests. | Six builds and a ceiling |
| `nasa-pilot/oracle/` | A reference FSM and `score.py`, which scores a build on all 1,536 combinations of state and inputs against NASA's original and repaired formulas. | Six builds and a ceiling |
| `nasa-pilot/results/` | The outputs reported in the article, with a summary in `SUMMARY.md`. | Results |
| `figure/` | Figure 1 as SVG and PDF. | How Tenet evolved |

## Reproduce

The NASA pilot used Tenet at commit `f6466ee`. Check it out next to this folder:

```
git clone https://github.com/peterajemba/tenet
git -C tenet checkout f6466ee

python -I nasa-pilot/scripts/static_check.py tenet nasa-pilot/data/LMCPS_LM_requirements.json static_check.json
python -I nasa-pilot/scripts/guard_overlap.py tenet nasa-pilot/tenet_sets/autopilot_checked.tenet nasa-pilot/tenet_sets/autopilot.guards
python -I nasa-pilot/scripts/guard_overlap.py tenet nasa-pilot/tenet_sets/sensor_checked.tenet nasa-pilot/tenet_sets/sensor.guards
python -I nasa-pilot/oracle/score.py nasa-pilot/agent_runs/A2/fsm.py score_A2.json
```

The first command gives 38 sentences, 35 with a finding and none starting with an EARS keyword. The two clash runs give 4 and 1 conflicts, NASA's five repaired pairs. From Tenet 0.2 on, the same check is rule N17 in `notation/reqcheck.py`.

## Not here yet

The five sets of the 150-build pilot (parking barrier, traffic light, elevator, vending machine and library loans), their owner answers and the build scores are kept back for now, because the companion paper's experiment uses the same sets.

## Licences

Code in this repository is under the MIT License (`LICENSE`). The Tenet sets, questions files, results and figure are under CC BY 4.0 (`LICENSE-DATA.md`). The two NASA files in `nasa-pilot/data/` keep NASA's Apache License 2.0; see `NOTICE`.
