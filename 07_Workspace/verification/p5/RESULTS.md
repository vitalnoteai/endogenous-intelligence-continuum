# Transfer results on three new task sets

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

To replay each deployment from the original P4 sources, run `python -IB 07_Workspace/verification/p5/replay.py` in the workspace environment. To inspect a mapping, open **Combine learned methods** and run the example. The workspace keeps test predictions separate from measured scores.
