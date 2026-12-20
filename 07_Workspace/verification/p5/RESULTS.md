# Transfer results on three new task sets

**P5 passed for these offline models on the corrected release `362aabb`.** The [custodian](author/WITNESS.md) verified all 66 workers. The [independent grader](review/README.md) passed all 156 comparisons, 220 mapping controls and 19 withdrawal controls after the repair. The supplemental 512 duplicate-library tests passed. The original preparation meter was elapsed time. The [replay measurements](preparation-replay.json) distinguish later CPU measurements from the unknown original CPU charge. Each arm was charged for the same full preparation.

[Design](README.md) · [A service equations](author/A/protocol.md) · [B service equations](author/B/README.md) · [C service equations](author/C/protocol.md) · [Family outcomes](assessment.json)

The twelve source programs came from P4. Each new group required two different programs. EIC had to identify which program selected an instrument bank and which could interpret the chosen reading. Both calibrations could be reversed. A trusted mapping required agreement with every calibration observation, including four validation readings at each stage. These conditions let the examiner disprove a proposed match. They also make the test easier than open-world transfer.

| Set | Service families | Full errors | Errors with reset | Errors in fresh search | Errors with no adaptation | Excluded contributor |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| A | Reservoir, data center, port, support | 0 | 1,536 | 1,517 | 1,148 | Port |
| B | Materials, supplies, transit, network | 0 | 1,536 | 1,469 | 1,164 | Materials |
| C | Reporting, power, shipping, agriculture | 0 | 1,536 | 1,551 | 1,172 | Power |

All 12 families were scored before dropping the largest normalized median gain against reset in each set. All nine remaining families cleared the required margins. Removing either member of the pair produced 4,608 errors. Rebuilding the pair in a fresh process returned to zero. No matter how often a case was presented, the independent unit remained the group (1,152 total). The comparison is for binary choices in offline service models. It does not establish that the system can infer an arbitrary new law.

### Cost and limitations

All arms were charged for the same earlier learning. Each transfer stage tested 12 candidate bodies on 16 observations. The two stages used 442,368 calibration evaluations across all three sets and 18,432 applications for the complete method. Testing the opposite calibration direction required a second comparison with each observed bit and no additional program execution. Without that adaptation only 281 of 1,152 groups could use both methods. The other groups fell back to the lower expected cost plan. The full method had zero measured negative transfer in this sample. The conventional solver can also use this finite library.

The original grading check flagged a repeated candidate in the fresh search control. In 228 groups that control independently guessed the same body twice. The [precommitted design](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/530d74d576a3181dbbeaaa6957083b2b0dfd8307/07_Workspace/verification/p5/README.md) allowed tentative empirical guesses only in that arm. All 228 were marked untrusted. No repeated body was accepted as a transfer. The original decisions remain in the record. Even giving that control perfect predictions on every flagged group leaves at least 71 of 96 wins per family, above the threshold of 68.

### What failed and what changed

The initial T51 check found a duplicate program in a deliberately malformed source library. The duplicate did not match the target. The original code filtered for matches before checking for a duplicate, so the bad input went unnoticed. [The repair](https://github.com/vitalnoteai/endogenous-intelligence-continuum/commit/362aabb0eda6a0c43d9cc77b6d6f6450f3071a12) validates the entire pool first. This issue is distinct from a fresh-search guess using one candidate twice. The library for all official cases already had twelve distinct entries. Replaying the original observations checks equivalence and does not count as another blind trial.

The independent conventional solver also made zero errors. It needed at most 106 calibration program runs per group, compared with EIC's 384. The experiment shows that a learned library can help at the same budget. It establishes no efficiency advantage over a specialized solver with the same library.

To replay each deployment from the original P4 sources, run `python -IB 07_Workspace/verification/p5/replay.py` in the workspace environment with the registered Git revision available locally. To inspect a mapping, open **Combine learned methods** and run the example. The workspace keeps test predictions separate from measured scores.
