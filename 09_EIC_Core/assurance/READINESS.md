# Technology readiness, December 22, 2026

Definitions: NASA NPR 7123.1D, Appendix E, as quoted in QUALITY_ASSURANCE_READINESS.md section 6. This is the project's own rating, made by AI. NASA has not reviewed or approved it. **A readiness level says how mature the engineering is. It is not evidence of intelligence.**

**Whole system: 2.** The lowest part sets the level. It was 1 before the code existed.

## How strict this is

| Level | NASA's words | What we required here |
|---|---|---|
| 2 | Technology concept and/or application formulated | Coded, and tried on made-up data |
| 3 | Analytical and experimental proof-of-concept of critical function and/or characteristics | The part's key function shown on something other than our own made-up system. If the function does not depend on a field, such as detecting an altered file, a direct test of it counts |
| 4 | Component and/or breadboard validation in a laboratory environment | Key pieces joined and working together, in the two test worlds, with results on file |

No part reaches 4. No stage has been scored and no joined run in the two worlds is on file.

All levels are provisional. The exit from level 1 asks for peer-reviewed documentation of the principles, and none was found.

## By mechanism

| # | Mechanism | Level | Evidence that allows it | What the next level needs |
|---|---|---|---|---|
| 1 | Problem finder | 3 | 10 tests. On saved service practice cases, before any repair was tried: all 9 healthy cases quiet, 43 faults found, 4 missed, 1 early alarm. 33 more were cut off too soon to tell. In progress | Its answers read by other parts. The same check on enough bleed cases. After random repairs it raised alarms in all 5 healthy cases looked at, so own effects must be handled |
| 2 | Grounder | 2 | 11 tests on the practice system. In the real worlds, 46% and 31% of roles right, so the key function is not shown. In progress | 90% right on fresh cases in both worlds, scrambled roles at chance |
| 3 | Compiler | 2 | 10 tests on the practice system, with the true roles given | Link change and forecast results in the real worlds, with roles from the Grounder |
| 4 | Reasoner | 2 | 11 tests on the practice system | Odds that match results in the real worlds |
| 5 | LLM partner | 2 | 45 tests with hand-written replies and a local server | Real LLM replies on file, checked and used by the Planner |
| 6 | Planner | 2 | 16 tests, including whole practice cases | Less harm than simple rules in the real worlds |
| 7 | Act and recheck | 2 | 11 tests on the practice system. 45 of 58 acts could not be judged | Most acts judged, in the real worlds |
| 8 | Real world (test worlds) | 3 | Both run. 90 service and 10 bleed practice cases on file. One measured run for each service fault and repair | Tests of every box 8 step. Truth beats the best blind controller by 25%. "evict" made a fair fault. Readiness levels fit a test facility loosely |
| 9 | Outside judge | 3 | 12 custody, 5 scoring and 9 container tests on the real functions: altered records, misused seals, blocked network | One joined scored run, a second barrier, and the final hash kept outside |
| 10 | Cause finder | 2 | 6 tests on a stand-in pipeline | Planted faults named in the real Controller, in reasonable time |
| 11 | Evidence gate | 3 | 11 tests. The error limit rests on a known proof and held in 300 empty claims and 2,000 simulated runs | Claims from real EIC cases with a real trial |
| 12 | Living chart | 3 | 12 tests on real files: killed while writing, damaged, 40 random graphs of beliefs | The slow loop using links, overturns, rechecks and retirement |
| 13 | Inventor | 2 | 29 tests on made-up problems | One invention that fixes a case EIC got stuck on |
| 14 | Rebuilder | 2 | 22 tests with a made-up scorer. A release has no effect on EIC | Old and new EIC compared on whole cases |
| 15 | Regulator | 2 | 30 tests. Limits work alone. Tuning was fitted on a stand-in and is off in the loop | All limits set in a run, and tuning shown in the loop |
| | **Whole system** | **2** | Boxes 1 to 7 joined, 9 loop tests on the practice system | Every part at 3 first |

## Fastest honest way up

1. The Grounder. Boxes 3 to 7 cannot be shown in the real worlds until roles are right.
2. A runner that joins EIC, the gate, the container and both worlds, and keeps the results.
3. The slow loop runner. Boxes 10, 13 and 14 stay at 2 without it.

Levels 7 to 9 need real operation, real users and outside people. No work in a sandbox can supply them. Each new version from the Rebuilder must be rated again.
