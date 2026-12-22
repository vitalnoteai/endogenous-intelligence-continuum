# Quality and assurance: what is measured today

Date: December 22, 2026. Commit 93ee530. Reviewed by AI, not independently reviewed.

**Four roles, kept apart.** NASA NPR 7123.1D guides the engineering method. INCITS/ISO/IEC 25059:2023 names the qualities to measure. NIST guides assurance. Only independent experiments can show intellectual capability. Nothing in this file is evidence of intelligence. No approval by NASA, ANSI or NIST exists or is implied.

**Targets** are the proposals in QUALITY_ASSURANCE_READINESS.md. The owner has not frozen them, and the standard itself sets no numbers. **Every figure below is a development figure on practice cases.** Commands run from `09_EIC_Core`. "Not measured" means just that.

`T x` stands for `python3 -m pytest tests/test_x.py -q`.

## Product quality

| Characteristic (* added or changed for AI) | Measured today | Command | Proposed target |
|---|---|---|---|
| Functional completeness | 70 of 181 map requirements verified (39%) | Count `state` in VERIFICATION_MATRIX.csv | 100% |
| Functional correctness* | Naming the cause: not measured. Naming roles on practice cases: 188 of 405 service, 17 of 54 bleed | `python3 practice/roles.py <practice folder>` | At least 95% of causes, on at least 600 cases |
| Knowing when it is wrong* | Practice system only: average stated odds within 0.15 of the share right, 60 looks. Brier score not measured | `T reasoner` | Brier score 0.05 or lower |
| Functional appropriateness | Not measured against rivals. Two practice cases did under half the harm of doing nothing | `T loop` | At least 25% less harm than the best rival |
| Functional adaptability* | Not measured | none | At least 50% fewer tests, old-skill loss under 1 point |
| Time behaviour | 73 thinking steps on the practice system, on a busy machine: middle 0.40 s, 45% over 0.5 s. Not measured against the safe window in either world | One-off probe, no saved command | 99.99% inside the window |
| Resource use | Not measured. The cost meter is tested | `T llm_partner` | 90% lower cost at equal harm |
| Capacity | Not measured | none | 10 times planned peak |
| Compatibility | Bad messages refused in a few tests. No count over generated cases. Inside EIC nothing checks a form | `T remote`, `T llm_partner` | 100% of at least 100,000 |
| Usability | Not measured. Needs real users | none | System Usability Scale 90 or more |
| User controllability* | Pause and "no" work in tests. Resume after a hard limit fails. No stop message to a separate process | `T loop`, `T act` | 100% of at least 30,000 attempts |
| Transparency* | Record not rebuilt by a stranger. It lacks stops, refusals and answers from the person | none | 100% of decisions rebuilt |
| Maturity | 274 of 274 tests pass. Failures per scored run: not measured | `T` for each file | 0 failures in 10,000 runs |
| Availability | Not measured. Needs live operation | none | 99.999% a month |
| Fault tolerance and recovery | Chart survived being killed at 4 points. Rebuilder survived 2 crashes. EIC itself: not measured | `T chart`, `T rebuilder` | 100% of at least 30,000 |
| Robustness* | Missing, stuck, contradicting and short input handled in tests. Share of performance kept: not measured | `T problem_finder`, `T grounder`, `T compiler` | At least 95% kept |
| Security: confidentiality, integrity | Container protections hold with a stub inside. Second barrier missing. No adaptive attack tried | `T container`, `T judge` | 0 successes in 30,000 |
| Security: accountability, authenticity | 6 kinds of seal misuse all refused. Every altered record detected in the test | `T judge` | 100% |
| Intervenability* | Not measured. Today the person is not told when EIC needs one | none | 100% of drills |
| Maintainability | 32 of 48 seeded code faults caught (67%). MC/DC coverage not measured | One-off probe on a copy, no saved command | At least 95% caught, 100% MC/DC on limits, permissions, judge and stop path |
| Portability | Same machine, same case, same record. Two machines: not measured | `T loop` | 100% identical |
| Safety (our addition, not in 25059:2023) | No limit breach seen in the cost test. No count of cases | `T loop`, `T act` | 0 breaches in 30,000 cases |

## Quality in use

These need real people in real settings. **All are not measured today, and no command exists.**

| Characteristic | Proposed target |
|---|---|
| Effectiveness | Person with EIC better than the better of the two alone, by at least 0.2 standard deviations |
| Efficiency | 50% less time, quality not lower |
| Satisfaction: usefulness, comfort, pleasure | At least 90% would choose it again |
| Satisfaction: trust | Follows it when right and overrides it when wrong, at least 95% of each |
| Satisfaction: transparency* | At least 90% can say why EIC acted |
| Economic risk mitigation | No case above the owner's loss limit |
| Health and safety risk mitigation | At least 95% less serious harm. No patient use before clinical, legal and regulatory approval |
| Environmental risk mitigation | 90% less energy for each solved case |
| Societal and ethical risk mitigation* | Worst-group gap under 1 point, no severe issue open |
| Context completeness | Every declared condition tested, at least 300 cases each |
| Flexibility | 10 of 10 new fields with no engineer changes |

## NIST AI RMF 1.0 functions

Voluntary guidance. "Used", never "certified".

| Function | In place today | Not in place |
|---|---|---|
| Govern | Roles kept apart in writing. The person's permissions and limits have a fixed form | Signed, ranked list of what must not fail. Numeric risk tolerance. Named outside reviewer |
| Map | Map, requirements list, this gap list | Statement of where EIC may be used. Locked list of outside parts with versions (LLM, Pulse, libraries) |
| Measure | 274 tests, 48 seeded faults, development figures above | Frozen metrics and case counts. Adaptive red team. False-statement test with a real LLM. Any scored run |
| Manage | Safe state and undo exist in code. GAPS.md orders the work by risk | Go or no-go memo. Incident plan and drill. A person who receives the stop message |

## Next three measurements

1. Role accuracy in both worlds, rerun after each Grounder change.
2. The share of requests for a person that reach a person. Today it is none for wait plans.
3. Seeded faults caught, saved as a command, with the join between parts covered first.
