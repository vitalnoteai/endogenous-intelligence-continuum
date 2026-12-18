# Verification of the 30 studies

[Series index](../README.md) · [Study-by-study results](Results.csv) · [Output log](check.log) · [Literature index](Source_index.csv)

Scientific Research Series II  
Cody B. Burgamy MSN, M.Sc., RN, NREMT-P

## What was checked

This is an internal computational replication with separate numerical methods. The first pass used the author research environment to replay the original studies. The second pass used saved observations, explicit mathematical invariants and newly written controls. It also introduced new cases. Both passes had access to the prior findings. They establish what the recorded implementations and comparisons did under the conditions described. External replication by another laboratory remains a distinct question.

The original inputs are pinned to repository commit `9220a8e4e2e5b2fb964a5573a10d9562156ec682`. The public scripts check their Git blob identifiers before proceeding. [Native replay](Native_replay.txt) lists the experiments and the timing exceptions. The original 90 table files remain summarized in [Tables.csv](../Data/Tables.csv). The articles use distinct endpoints. Adding counts across them would be misleading.

## Reproduce the calculations

Use an unmodified checkout, including the compressed observations. Run in this directory with ordinary CPython 3.12 and assertions enabled. Use the listed versions because the Day 29 test checks the exact upstream test fixture in the SciPy wheel.

~~~sh
python -m pip install -r requirements.txt
python run.py
~~~

[run.py](run.py) checks the three design documents and reruns six programs. It regenerates [results.json](results.json) and verifies agreement with its previous contents. The other results are printed. The archived console output is [check.log](check.log). Run in a writable copy of the repository. Captured timings come from one host and are analyzed as data. Rerunning [sample3.py](sample3.py) in a separate directory generates new timings.

| Evidence | Interpretation |
| --- | --- |
| [Protocol](Protocol.md), [second panel](Followup.md), [extra controls](Extensions.md) | Design sequence, assumptions, comparisons and follow-up rules. Hashes record the local versions, without an external timestamp or preregistration. |
| [verify.py](verify.py) | Separate calculations for Days 1 through 30, including new cases, boundary checks and reference optimizers. |
| [precision.py](precision.py) | Exhaustive two-reading optimum, role validity, timing and reserve checks. |
| [followup.py](followup.py) | Checks the second replacement panel, minimum bills and assignment decisions. |
| [loss.py](loss.py) and [forecast observations](loss.json) | Recomputes every synthetic observation, admissible model and projected least-squares estimate. The saved predictions came from native execution. |
| [sensitivity.py](sensitivity.py) | Residual-matched control for Day 1, calibration-only cutoff for Day 11 and paired factorial for Day 13. |
| [follow30.py](follow30.py) and [pulse.json](pulse.json) | Separating designs and simulated readings with and without the assumed error bound. |

## Where each comparison applies

* **Day 1.** With up to two inspections, the exact safe-completion optimum was 1,040 with a minimum repair bill of 1,272. Both adaptive controllers achieved it. In a separate experiment a supplied interval test filtered 45 probe designs to eleven. S10 selected a cheapest test. The constructor used four supplied operations. Nine signed flow and loss laws and nine error pairs yielded 81 identifications, 324 correct forecasts and another 27 deferrals for the omitted rate. A conventional fit with the same projection and tolerance tied the decisions. The independent calculation does not award speed or accuracy advantages against that control.
* **Days 2 to 5.** At one price the two designs cost the same. The 48 separate-source selections include four ties. For Day 3 the new fit uses equal calibration data and [1,408 timings](matrix.csv). For Day 5 the generic policy label says adaptive in both traces. Ordered batch and sequential executions were recovered from generator order and checked against paired work and cost. The original traces remain unchanged.
* **Days 11 and 13.** On five held-out digit folds, distance ranking made two errors against ten at equal coverage. With a cutoff calibrated without the test batch, the figures were four errors among 1,657 releases against eleven among 1,628. In the delay experiment, waiting for pending commands reduced surplus. Combining long delays and high losses raised shortage. The paired factorial changes those factors separately.
* **Day 25.** [Two archived panels](panel25.zip) contain 96 profiles apiece. Each was tested on five held-out disturbances across three loads. After one screened loss on the first panel, an added capacity constraint cost 95 successful changes on the second. Both rules avoided losses on that second panel. These are grouped observations on the same four model families.
* **Days 28 and 29.** [Candidate plans and refusals](planner.jsonl) contain 120 catalog decisions followed by 4,096 rectangular assignments in binary mask order. Four catalog requests became impossible. The empty rectangular mask was rejected by the adapter before planner execution.
* **Day 30.** A ninth law exposed an ambiguity. The supplied separation filter left exactly one eligible probe. The result tests discrimination inside a specified model family, with 1,000 random draws per law at each error level. S10 approved the only eligible probe.

[Results.csv](Results.csv) includes the methods, observations and limits for all 30 articles. [Source_index.csv](Source_index.csv) records bibliographic checks of external literature. Those checks establish identity and traceability. They do not establish the computational outcomes.

## Replaying the originating systems

The public calculations use the recorded inputs and do not require the author engine. Some upstream generators and the native BCSO and UBSRL runtime remain private. With that runtime installed, [native_check.py](native_check.py), [generate25.py](generate25.py), [follow25.py](follow25.py), and the native modes of [loss.py](loss.py) and [follow30.py](follow30.py) document how the new records were generated. The two generators use EIC_COMPILER. Check the complete cost and feasibility records in the archive before replacing any reference output. Use a separate working copy for regeneration.
