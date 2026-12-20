# Testing a learning rule locally

Open **Test a learning rule** and choose a recorded attempt. EIC reconstructs the proposed change from that attempt's development data. The charts show the original scored trajectories. A replay adds no new evidence of improvement.

A rule controls which measurements must match before two cases share a query result. It also chooses which group to investigate first. The screen counts columns from 1. Saved JSON uses indices from 0. An observation tells the learner which action is better in one case. The number of credits includes the cost of developing the rule.

## Use new histories

Export a starter file by running these lines with the workspace Python interpreter from `07_Workspace`. Replace its observations and upload the JSON in the **Histories** field.

```python
import json
from pathlib import Path
from bridge.continuum.adaptation import RESULTS, recorded

packet, _ = recorded(RESULTS / "1")
Path("histories.json").write_text(json.dumps(packet, indent=2), encoding="utf8")
```

Use the parent rule from an earlier run or the initial rule returned by `bridge.continuum.generations.ancestor()`. The other three keys each hold a pair of independent tables.

| Key | Purpose |
| --- | --- |
| `proposal` | Discover and compare possible changes. |
| `validation` | Test the chosen change with no stored answers. |
| `audit` | Check it again on a separate source of evidence. |

For each table supply 256 `rows`, each comprising twelve integers from 0 to 255. The corresponding `winners` contain 256 zeros or ones identifying the less costly action. The `regret` array contains 256 positive integer cost differences up to 65,535. Each index describes the same case in the three arrays. Use independent sources and separate any later assessment data. Reordering a table does not make it independent.

The project saves the proposed rule, reversal, evidence, choices, rejected alternatives and checks. A veto leaves the parent in effect for that experiment. Local experiments have no authority to alter the reviewed lineage or install code. Independent confirmation requires new held-out tasks and both reviews.

## Try a rule on a new table

In **Observations**, enter a JSON object with a `rows` array of up to 3,072 twelve-integer measurements and an empty `observations` array. Leave out any scores or answer keys. The preview identifies a row to query, counting from zero. Append the pair `[row_index, observed_action]` to `observations` and run again. Only requested measurements in order are accepted. Unmeasured groups show `null`. A prediction may be wrong when unrelated cases happen to share the same retained measurements. These results remain separate from the archived scores.
